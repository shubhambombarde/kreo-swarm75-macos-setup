# Rebuild the Swarm 75 Apple-style top row after a reset

This is the layout tested on macOS with the Swarm 75 in **Windows mode** over the
**2.4 GHz USB receiver**. Tapping F1–F12 sends a system or media action. Holding
Fn sends standard F1–F12. The wired USB-C connection has its own keymap.

## Swap Command and Option in macOS

Use this swap with the stock modifier assignments in Windows mode. It puts
Command on the Alt key beside the space bar and Option on the Windows key.

1. Connect the Swarm in the mode you plan to use. On your Mac, open **System Settings → Keyboard → Keyboard Shortcuts → Modifier Keys**.
2. In **Select keyboard**, choose the Swarm. Over 2.4 GHz it may appear as **2.4G Wireless Receiver**.
3. Set **Option Key** to **Command** and **Command Key** to **Option**, then click **Done**.
4. Press the physical **Alt+Tab** to confirm it switches Mac apps.

macOS saves the swap for the selected keyboard on this Mac. Check the setting
again when switching between the receiver and USB-C or setting up another Mac.
[Apple’s Modifier Keys guide](https://support.apple.com/en-tm/guide/mac-help/mchlp1011/mac)

## Where the settings live

| Location | Contents |
| --- | --- |
| Keyboard onboard memory | The active base and Fn keymaps. A factory reset restores the factory assignments. |
| macOS Modifier Keys settings | The Command and Option swap for the selected keyboard on this Mac. |
| [`.kreo-kontrol-state/profiles.json`](../.kreo-kontrol-state/profiles.json) | Desktop app snapshots. **Apple-style macOS (2.4 GHz)** applies both key layers and static white lighting at the lowest lit setting. |
| `captures/swarm75-wireless-*-trial.json` and `captures/swarm75-wireless-direct-f*.json` | Local before-and-after tables from the original trials. Git ignores these JSON files. |

The commands below recreate the layout from factory settings using
[`kreo-kontrol-fn-trial`](../src/kreo_kontrol/tools/fn_trial.py) and save fresh
backups. They cover the top row. The last wireless capture also has a separate
base-layer assignment from **Right Control** to **Right Command**
(`0x00800000`). With the macOS swap active, that Command assignment acts as
Option. The Apple-style profile includes this assignment.

## Reapply on 2.4 GHz

In the desktop app, apply **Apple-style macOS (2.4 GHz)** with the receiver
connected. To rebuild the top row manually, use the steps below.

1. Connect the receiver and put the keyboard in 2.4 GHz mode. Use Windows mode. Holding Fn+Q for about three seconds toggles the keyboard between Windows and Mac modes.
2. From the project root, run `uv run kreo-kontrol-fn-trial --wireless inspect`. After a factory reset, the base row shows standard F1–F12 and the Fn row shows the factory shortcuts. Start from that layout. Running `swap` again on an already swapped key reverses it.
3. Run the block below. It programs Fn+F1 through Fn+F5 first, then swaps the base and Fn assignments on each top-row key.

```sh
(
  set -e
  mkdir -p captures
  backup="captures/apple-row-$(date +%Y%m%d-%H%M%S)"

  uv run kreo-kontrol-fn-trial --wireless action f1 brightness-down --backup "${backup}-action-f1.json"
  uv run kreo-kontrol-fn-trial --wireless action f2 brightness-up --backup "${backup}-action-f2.json"
  uv run kreo-kontrol-fn-trial --wireless action f3 mission-control --backup "${backup}-action-f3.json"
  uv run kreo-kontrol-fn-trial --wireless action f4 spotlight --backup "${backup}-action-f4.json"
  uv run kreo-kontrol-fn-trial --wireless action f5 dictation --backup "${backup}-action-f5.json"

  for key in f1 f2 f3 f4 f5 f6 f7 f8 f9 f10 f11 f12; do
    uv run kreo-kontrol-fn-trial --wireless swap "$key" --backup "${backup}-swap-${key}.json"
  done

  uv run kreo-kontrol-fn-trial --wireless inspect
)
```

If a write stops after the tool prints a backup path, run
`uv run kreo-kontrol-fn-trial resume --backup <path>` for that file. Continue
with the remaining keys after the tool verifies the tables. To undo a run,
use `restore --backup <path>` on its backups in reverse application order.

## Expected behavior

| Tap | Action |
| --- | --- |
| F1 / F2 | Display brightness down / up |
| F3 | Mission Control via Control–Up Arrow |
| F4 | Spotlight |
| F5 | Dictation when enabled in macOS |
| F6 | Stop |
| F7 / F8 / F9 | Previous track / play-pause / next track |
| F10 / F11 / F12 | Mute / volume down / volume up |

Confirm that tapping F1 dims the screen and Fn+F1 sends standard F1. In VS Code,
standard F1 opens the Command Palette by default.
