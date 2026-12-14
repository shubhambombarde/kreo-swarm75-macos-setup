# Kreo Keyboard Lab

Apple-style key mapping for the entire Kreo Swarm 75 on macOS, with customizable modifiers, navigation keys, media shortcuts, and Fn layers.

## Set up on macOS

Leave the Swarm 75 in **Windows mode**. In macOS, go to **System Settings →
Keyboard → Keyboard Shortcuts → Modifier Keys** and select your Swarm or its
receiver. Set **Option Key → Command** and **Command Key → Option**. This puts
Command on the Alt key beside the space bar and Option on the Windows key.
[Modifier setup and top-row guide](docs/restore-apple-top-row.md#swap-command-and-option-in-macos)

## Upstream and credits

This project is a fork of Kreo Keyboard Lab. Thanks to `shreyasvinaya` for the
original desktop configurator and Bytech HID integration. [Upstream repository](https://github.com/shreyasvinaya/kreo-macos)

This fork adds verified onboard Fn-layer writes over USB-C and 2.4 GHz, a
key-swapping tool for Apple-style behavior, and a
[factory-reset guide for the 2.4 GHz layout](docs/restore-apple-top-row.md).

## Configurator Foundation

The Python side owns HID access, supported-device discovery, transport helpers, and a loopback-only FastAPI app. The frontend is a Bun + React + Vite UI with a hardware-centric diagnostics surface that can grow into profile, macro, keymap, and RGB editors.

### Launch the desktop shell

```sh
uv run kreo-kontrol
```

### Capture modifier evidence

Run:

```sh
uv run kreo-kontrol-capture-modifiers
```

The script guides you through the confusing modifier/remap keys and writes a JSON results file under `captures/`.

### Try an onboard Fn-layer assignment

The Swarm 75 exposes separate stored keymaps for wired USB and 2.4 GHz. In
Windows mode, each editable Fn table controls shortcuts on its own connection.
Use Fn+Q held for about three seconds to toggle modes. Mac mode uses different
shortcut behavior even when a custom Fn assignment is stored.

Select the transport you normally type on. The tool uses wired USB by default.
Pass `--wireless` before the subcommand for the 2.4 GHz receiver. Use a fresh
backup path for each trial and close other keyboard configurators before writing.

```sh
uv run kreo-kontrol-fn-trial inspect
uv run kreo-kontrol-fn-trial action f1 brightness-down --backup captures/f1-trial.json
uv run kreo-kontrol-fn-trial restore --backup captures/f1-trial.json
uv run kreo-kontrol-fn-trial --wireless inspect
uv run kreo-kontrol-fn-trial --wireless swap f1 --backup captures/wireless-f1-swap.json
```

Each trial saves both original tables and reads back both complete tables after
writing. `swap` makes the key's current Fn action work on a tap and puts the
original action behind Fn. Use it once per key after assigning the actions you
want. Keep the backup until you have tested the key. Use `resume --backup`
after an interrupted write. Restore trials in reverse order if you make several.
Backups created over 2.4 GHz are restored over the receiver. The keyboard's
factory reset is Fn+Esc held for about three seconds. It also resets RGB and other onboard
settings. [Kreo Swarm 75 product support](https://kreo-tech.com/products/swarm-75-phantom-black-wireless-gaming-keyboard)

Use `action` with `f1 brightness-down`, `f2 brightness-up`, `f3 mission-control`,
`f4 spotlight`, or `f5 dictation` for the Apple-style assignments. Mission
Control uses the default Control–Up Arrow shortcut and Dictation uses the
macOS Dictation setting. The factory Fn+F7 through Fn+F12 assignments already
cover playback and volume.

### Saved profiles

Saved profiles are app-side snapshots. They currently replay:

- lighting state
- base-layer key remaps

The app stores its snapshots in [`.kreo-kontrol-state/profiles.json`](.kreo-kontrol-state/profiles.json).
For the onboard Apple-style top row, see
[how to rebuild the wireless keymap after a factory reset](docs/restore-apple-top-row.md).

### Backend verification

```sh
uv run --group dev pytest
uv run --group dev ruff check .
uv run --group dev ty check
```

### Frontend verification

```sh
cd frontend
bun install
bun test
bun run typecheck
bun run build
```

### Current source layout

- `src/kreo_kontrol/` Python package scaffold for the desktop app, API, and device protocol layers
- `tests/` backend tests for package import, device discovery, transport helpers, API health, and shell URL building
- `frontend/` web UI, Bun test, and Vite build output
- `docs/superpowers/specs/` approved design spec
- `docs/superpowers/plans/` implementation plan for the current foundation milestone
