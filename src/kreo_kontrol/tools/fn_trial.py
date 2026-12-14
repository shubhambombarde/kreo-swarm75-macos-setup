"""Run a one-key base and Fn keymap trial on the Swarm 75."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from kreo_kontrol.device.bytech_lighting import (
    BytechLightingController,
    LightingHardwareUnavailableError,
    LightingProtocolError,
    decode_key_action,
    load_swarm75_led_map,
)

FUNCTION_KEYS = tuple(f"f{number}" for number in range(1, 13))
MAC_ACTIONS = {
    "brightness-down": 0x02000070,
    "brightness-up": 0x0200006F,
    "mission-control": 0x00015200,  # macOS default Control–Up Arrow shortcut
    "spotlight": 0x02000221,
    "dictation": 0x020000CF,
}


def write_trial(
    controller: BytechLightingController,
    *,
    current: tuple[bytes, bytes],
    desired: tuple[bytes, bytes],
    wireless: bool,
) -> None:
    if current[1] != desired[1]:
        controller.write_keymap_trial(
            baseline=current, replacement=desired[1], layer=1, wireless=wireless
        )
        current = (current[0], desired[1])
    if current[0] != desired[0]:
        controller.write_keymap_trial(
            baseline=current, replacement=desired[0], layer=0, wireless=wireless
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wireless", action="store_true", help="Use the 2.4 GHz receiver")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("inspect", help="Read the base and Fn top rows")
    copy = commands.add_parser("copy", help="Copy one existing Fn media assignment")
    copy.add_argument("target", choices=FUNCTION_KEYS)
    copy.add_argument("source", choices=FUNCTION_KEYS)
    copy.add_argument("--backup", required=True, type=Path)
    action = commands.add_parser("action", help="Try one macOS action")
    action.add_argument("target", choices=FUNCTION_KEYS)
    action.add_argument("action", choices=MAC_ACTIONS)
    action.add_argument("--backup", required=True, type=Path)
    swap = commands.add_parser("swap", help="Swap one top-row key's base and Fn actions")
    swap.add_argument("target", choices=FUNCTION_KEYS)
    swap.add_argument("--backup", required=True, type=Path)
    restore = commands.add_parser("restore", help="Restore a verified trial from its backup")
    restore.add_argument("--backup", required=True, type=Path)
    resume = commands.add_parser("resume", help="Complete an interrupted trial from its backup")
    resume.add_argument("--backup", required=True, type=Path)
    args = parser.parse_args(argv)
    controller = BytechLightingController()

    try:
        if args.command in ("restore", "resume"):
            backup = json.loads(args.backup.read_text())
            base = bytes.fromhex(backup["base"])
            original = bytes.fromhex(backup["original_fn"])
            trial_base = bytes.fromhex(backup.get("trial_base", backup["base"]))
            trial_fn = bytes.fromhex(backup["trial_fn"])
            wireless = backup.get("wireless", False)
            if not isinstance(wireless, bool) or (args.wireless and not wireless):
                raise LightingProtocolError("the backup records a different transport")
            current = controller.read_keymap_tables(wireless=wireless)
            if current[0] not in (base, trial_base) or current[1] not in (original, trial_fn):
                raise LightingProtocolError("keymap differs from the trial backup")
            desired = (base, original) if args.command == "restore" else (trial_base, trial_fn)
            write_trial(controller, current=current, desired=desired, wireless=wireless)
            result = "Original" if args.command == "restore" else "Trial"
            print(f"{result} tables verified.")
            return 0

        offsets = {key.ui_key: key.protocol_pos - 8 for key in load_swarm75_led_map()}
        base, fn = controller.read_keymap_tables(wireless=args.wireless)
        if args.command == "inspect":
            for key in FUNCTION_KEYS:
                offset = offsets[key]
                values = (int.from_bytes(table[offset : offset + 4], "big") for table in (base, fn))
                actions = [f"{decode_key_action(value).label} (0x{value:08X})" for value in values]
                print(f"{key.upper():>3}  base {actions[0]:<27}  Fn {actions[1]}")
            print(f"Complete tables are {'identical' if base == fn else 'distinct'}.")
            return 0

        target = offsets[args.target]
        base_value = base[target : target + 4]
        fn_value = fn[target : target + 4]
        replacement_base = base
        if args.command == "copy":
            source = offsets[args.source]
            value = fn[source : source + 4]
            if decode_key_action(int.from_bytes(value, "big")).category != "Media":
                raise LightingProtocolError("the source must have an existing Fn media action")
        elif args.command == "action":
            value = MAC_ACTIONS[args.action].to_bytes(4, "big")
        else:
            value = base_value
            replacement_base = base[:target] + fn_value + base[target + 4 :]
        fn_action = decode_key_action(int.from_bytes(value, "big"))
        if fn_value == value:
            raise LightingProtocolError("the Fn key already has that assignment")
        replacement = fn[:target] + value + fn[target + 4 :]
        args.backup.parent.mkdir(parents=True, exist_ok=True)
        with args.backup.open("x", encoding="utf-8") as backup_file:
            json.dump(
                {
                    "wireless": args.wireless,
                    "base": base.hex(),
                    "original_fn": fn.hex(),
                    "trial_base": replacement_base.hex(),
                    "trial_fn": replacement.hex(),
                },
                backup_file,
                indent=2,
            )
            backup_file.write("\n")
        print(f"Saved the original tables to {args.backup}.", flush=True)
        write_trial(
            controller, current=(base, fn), desired=(replacement_base, replacement),
            wireless=args.wireless,
        )
        key = args.target.upper()
        if args.command == "swap":
            base_action = decode_key_action(int.from_bytes(fn_value, "big"))
            print(f"Verified {key} → {base_action.label}, Fn+{key} → {fn_action.label}.")
        else:
            print(f"Verified Fn+{key} → {fn_action.label} and the complete base table.")
    except (
        LightingProtocolError, LightingHardwareUnavailableError, OSError, ValueError,
        KeyError, TypeError,
    ) as error:
        parser.exit(1, f"{error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
