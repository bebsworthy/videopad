# VideoPad PCB rev A — final verification plan

Goal: find anything that would make the manufactured board fail, before paying for it.
The earlier review (`pcb-review.md`) was done almost entirely with Kelvin. This plan repeats the key checks with tools that
share no code with Kelvin, and adds the checks the review did not cover.

Every step works on a copy of the project in a scratch folder. The repo files change only if a step finds a fault to fix.

## Tools

| Tool | Status | Used for |
|---|---|---|
| KiCad 10.0.9 with `kicad-cli` | already installed in /Applications | second opinion on ERC, DRC, netlist, Gerbers, 3D |
| gerbonara (Python) | already in the scratch environment | reading and comparing Gerber and drill files |
| ngspice | already installed | one small simulation (LED data line) |
| InteractiveHtmlBom | to download (GitHub, MIT, a few MB) | a web page showing every part on the board, for a visual check |
| JLCPCB rotation table | to download (one small CSV from a community plugin) | checking part rotations in the placement file |
| JLCPCB online Gerber viewer and DFM | needs your JLCPCB login, at upload | the manufacturer's own checks |

No KiCad MCP server is needed: `kicad-cli` runs every check below from the command line.

## Context for the session that runs this

- Project: `hardware/v1-4layers/pcb/videopad.kicad_pro`, `.kicad_sch`, `.kicad_pcb` (KiCad 10 format, written by Kelvin, a KiCad clone).
  4 layers, 220.5 x 155.3 mm, 200 parts, 134 nets. Design intent: `docs/spec.md`; parts: `docs/bom.md`; earlier review:
  `docs/pcb-review.md`; ordering notes: `docs/ordering.md`.
- Fab output: `hardware/v1-4layers/pcb/fab/jlcpcb` and `fab/pcbway`, made by Kelvin then patched by `tools/fix_fab.py`.
- KiCad CLI: `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli` (10.0.9).
  Kelvin CLI: `/Users/boyd/kelvin-build/target/debug/kelvin` (`pcb fab BOARD --preset jlcpcb|pcbway`, `fab check PROJECT FOLDER`,
  `pcb export svg|step`, `sch export svg`). Headless Kelvin scripting: `python3 tools/kmcp.py videopad.kicad_pro CALLS.json`
  from `hardware/v1-4layers/pcb` (delete `.history` first). The Kelvin MCP server may fail to connect; the CLI is enough.
- Stale lock files `~videopad.*.lck` sit in `hardware/v1-4layers/pcb`; no KiCad or Kelvin process was running when this was written.
- After any board change: `tools/silk.js`, then `python3 tools/upright_labels.py videopad.kicad_pcb`, regenerate fab for both
  presets, `python3 tools/fix_fab.py fab/jlcpcb fab/pcbway`, `kelvin fab check` on both, `tools/export_images.sh`.
- Fitted parts: 44 MX hot-swap sockets, 44 1N4148W, 44 SK6812MINI-E (reverse mount, chained GP18 -> 74AHCT1G125 -> 33 ohm ->
  LED1..LED44), Pico 2 on the bottom (hand-soldered), AS5600 (U3) on top under the jog wheel, F1 polyfuse. J2 and J3 not fitted.
- Rules: work on a copy; do not let KiCad save over the repo files. Ask before downloading anything (name, source, size).
  Do not commit or push unless asked. Do not reopen the platform choice (Pico 2 over USB). Never place orders or enter payment
  details. The owner is new to PCB design: report in plain words. Docs are markdown in `docs/`.

## Steps

### 1. Does real KiCad read the project the same way?
- Load schematic and board in KiCad 10; record every load warning.
- Export the netlist from KiCad and from Kelvin and compare them part by part, pin by pin.
- Refill the copper zones in KiCad and compare the result with the saved fill.
- Pass: no load warnings that change meaning, identical netlists (200 parts, 134 nets), same zone fill.

### 2. ERC and DRC in KiCad
- ERC with the strict pin conflict map (power pins must be driven, unconnected pins must carry a no-connect flag).
- DRC with JLCPCB 4-layer limits, including "schematic parity" (board matches schematic) and all warnings shown.
- Add a custom rule file (`videopad.kicad_dru`): JLCPCB limits, silkscreen over pads, courtyard overlap, hole to hole, copper to
  the LED windows and board edge.
- Pass: 0 errors. Every warning is listed and either fixed or explained.

### 3. Manufacturing files, produced twice
- Generate Gerbers, drill files and the placement file with KiCad; compare them with the Kelvin ones in `fab/`: each layer as an
  image difference, drill hits by position and size, placement by position, rotation and side.
- Pass: no difference above 0.01 mm, or each difference explained. `fix_fab.py` edits are confirmed to be the only changes.

### 4. Circuit logic, checked by script from the netlist
- Key matrix: 44 unique row/column pairs, every diode the right way round, no key without a diode.
- LED chain: data runs LED1 → LED44 with no break, fork or loop; each LED has 5 V, ground and a capacitor nearby.
- Power: every chip supply pin on the right rail, every decoupling capacitor within a set distance of its pin.
- Pico 2 pins: each function (I²C0, PIO data out, UART0) is allowed on that pin per the RP2350 datasheet.
- Pass: all assertions hold. The script stays in `tools/` so it can be rerun after any change.

### 5. Footprints against datasheets (the usual reason first boards fail)
For each of the 16 distinct footprints (the four key sizes share one pad pattern): pad size, pad pitch, pin numbering and pin 1 or polarity mark against the
manufacturer's drawing, measured from the Gerbers, not from the editor.
Highest risk, checked first:
- SK6812MINI-E, mounted upside down through a window: pin order is mirrored compared with a normal mount.
- Kailh hot-swap socket and switch holes.
- Pico 2 pad pattern and USB end direction.
- AS5600 and 74AHCT1G125 pin 1.
- Diode cathode marks, 44 times.
- Pass: every dimension inside the datasheet's tolerance, every polarity confirmed.

### 6. Electrical numbers
- LED current: worst case (44 LEDs, full white) against the USB 500 mA limit, the fuse hold current and the firmware brightness cap.
- Voltage drop on 5 V and ground from the USB pin to the farthest LED; track and via current against IPC-2221.
- LED data line: 3.3 V → 5 V level shifter thresholds, 33 Ω resistor, track length; one ngspice run for edge shape.
- I²C: pull-up value against bus capacitance at 400 kHz.
- AS5600: magnet distance and off-centre error against the datasheet window, with print tolerances.
- Key matrix: scan timing, diode voltage drop against the Pico input thresholds.
- Not needed, with the reason recorded: USB impedance control (USB lives on the Pico module, no USB tracks on this board),
  field solver (nothing faster than 800 kHz), Saturn toolkit (the IPC formulas are scripted instead).

### 7. Assembly data
- BOM against the board: every fitted reference appears once, LCSC number matches value and footprint, J2/J3 excluded.
- Placement file: side and rotation of each part type against the JLCPCB rotation table.
- InteractiveHtmlBom page for a visual walk-through, and KiCad 3D renders of both sides.
- Stock and price re-checked on the day (the Pico 2 had only 66 in stock).

### 8. Mechanical
- Board outline, mounting holes, switch positions, USB end and LED windows exported from KiCad and compared with `case.ts`.
- 1:1 paper print of both sides, so you can lay a real switch, socket and Pico 2 on it if you have them.

### 9. Manufacturer's own check (you, at upload)
- Upload the Gerbers to JLCPCB: look at their viewer, run their DFM analysis, and check the placement preview for rotations.
- I will give you a short list of exactly what to look at.

### 10. Report and guard
- `docs/pcb-verification.md`: each step with result, evidence and any fix made.
- `tools/verify.sh`: reruns steps 1 to 4 and 7 in one command and fails on any finding, to run before every future order.

## What this cannot prove

- That the assembler places each part as the preview shows.
- That the firmware works. Nothing here is powered.
- Mitigation: order the minimum quantity (5 boards, 2 assembled) and follow a bring-up plan before fitting switches.

## Order of work

Steps 1 to 3 first: if KiCad disagrees with Kelvin, everything else depends on the answer. Then 5 (highest risk), 4, 6, 7, 8.
Any fault found is fixed in the board, the fab files are regenerated, and steps 1 to 3 are rerun.
