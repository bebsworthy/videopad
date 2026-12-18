# Handover — VideoPad

Written 2026-12-18. Read this first, then `docs/spec.md`, which is the source of truth.

## What this is
A DIY control surface with the same layout as the DaVinci Resolve Speed Editor: 43 keys, a jog wheel and 21 LEDs. It has two USB modes, chosen at plug-in:
- **Resolve mode:** pretends to be a Speed Editor (VID 0x1EDB, PID 0xDA0E) and completes the authentication handshake, so Resolve controls it natively.
- **Keyboard mode:** a standard keyboard, media keys and mouse, with remappable profiles for any app.

## Decisions made (don't reopen)
- **Board:** Raspberry Pi Pico 2 (RP2350), USB only. The user turned down nice!nano/ZMK/Bluetooth because ZMK can't do the custom HID messages and the Speed Editor's Bluetooth authentication is undocumented.
- **Firmware:** C, Pico SDK 2.x with TinyUSB, built with CMake.
- **Licence:** AGPL-3.0, because the device-side authentication (`kbd_solve`) is ported from KipJM/blackmacro-lib.
- **Identification:** the device must stay recognisable as DIY. The serial starts with `DIY-`, there's no firmware-update support, and the product string doesn't claim to be a real Speed Editor.

## Current state
- Git repo on `main`. One commit, `54cf0c5`: `docs/spec.md` and `.gitignore`. No remote.
- **Untracked:** `.mcp.json`. The user added a `kelvin` MCP server at project scope, using an absolute path under their home folder. Don't commit it without asking.
- No firmware code yet. The local toolchain (`arm-none-eabi-gcc`, pico-sdk, picotool) has **not been checked**.
- No hardware built yet.

## Next step: M0 (spec §10)
The user said "not now" to starting M0 in the last session. Ask before starting it.
1. Check for or install the toolchain: arm-none-eabi-gcc, CMake, pico-sdk 2.x (`PICO_BOARD=pico2`), picotool.
2. Create the `firmware/` skeleton following spec §4: `main.c`, `board.h`, the module stubs, `encoder.pio`.
3. Done when it builds a UF2 and prints a boot log on UART0 (GP0/GP1, 115200 baud).

Then M1: a breadboard with about 6 keys, the encoder and one 74HC595, working in keyboard mode on macOS.

## Protocol facts already checked (details in spec §6)
- **Keys:** input report 4 lists up to 6 held keys as 16-bit codes. Report 3 carries jog values: mode byte, signed 32-bit value, one unknown byte.
- **LEDs:** output report 2 sets the 18 key LEDs (32-bit field). Output report 4 sets the 3 jog LEDs. Output report 3 sets the jog mode.
- **Authentication:** feature report 6, 10 bytes, `06 <stage> <8-byte LE value>`. Stages: 0 reset/challenge, 1 host challenge, 2 device answer, 3 host answer, 4 status (`58 02` = 600 s). Resolve re-authenticates about every 10 minutes.
- **Other feature reports:**
  - Report 1: init. Reply with the captured `01 4D 02 25 7B 01 05 02`.
  - Report 8: serial number.
  - Report 7: battery, polled about every 3 minutes. Any value is accepted.
- **HID descriptor:** the captured 308-byte descriptor in `blackmacro-lib/notebooks/hid_report_descriptor.txt`, used byte for byte.
- **Host-side answer:** `bmd_kbd_auth` in smunaut/blackmagic-misc (Apache-2.0).
- **Device-side answer:** `kbd_solve_challenge` in blackmacro-lib `notebooks/auth.py`. Port it with credit; don't copy its tables into the docs.

## Reference repos (all confirmed to exist)
| Repo | Use |
|---|---|
| KipJM/blackmacro-lib | Device emulation. MicroPython on Pico, confirmed working with Resolve. AGPL |
| smunaut/blackmagic-misc | `bmd.py`: key codes, LED bits, report layouts. Apache-2.0 |
| shaise/DiSE | Hardware reference: parts list, 100 PPR encoder with detent removed, 3D-printed case |
| davidgiven/bmdkey | Host-side C driver |
| PuzzleEmptyM/blackmagic-speed-editor-customizer | Computer-side remapping; ideas for keyboard-mode profiles |

## Open questions (spec §9)
- Does Resolve check the device's name or serial strings?
- What scale does Resolve expect for relative jog (mode 2) values?
- What do feature reports 1 and 5 mean, and what is the trailing byte of report 3?
- Optical encoder or AS5600 magnetic sensor? Decide on the M1 breadboard.
- Is the encoder's output open-collector? Measure before wiring it to 3.3 V pins.

## User preferences seen
- Wants concise answers.
- Wants specs and docs as markdown in `docs/`.
- Decides direction themselves: ask before starting a new milestone.
