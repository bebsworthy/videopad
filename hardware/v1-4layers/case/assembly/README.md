# Assembly fit check

`videopad_assembly.sc` (SolidCraft) puts the case, the PCB, 44 MX switches and 44 DSA keycaps together to check the fit.
Frame: X = layout x, Y = -layout y, Z = 0 at the PCB top (same as `../case.ts`).

## Third-party models (`models/`, MIT licence)

| File | Source |
|---|---|
| `DSA_1u.step`, `DSA_1.25u.step`, `DSA_1.5u.step`, `DSA_2.75u.step` | https://github.com/anhthang/dsa-keycap |
| `mx_switch.step` | https://github.com/ConstantinoSchillebeeckx/cherry-mx-switch |

The PCB is the bare board from `kelvin pcb export step videopad.kicad_pcb --board-only`. Its parts are plain boxes built in
SolidCraft at nominal package sizes (188 boxes: sockets, LEDs, diodes, capacitors, resistors, fuse, U2, U3, Pico 2 and its USB
socket); `pcb_parts.py` lists them from the board file into `pcb_parts.json`. KiCad's own part models are not used: SolidCraft
flags them as needing repair (open shells).

## Placement

- PCB: translated by (-114.525, 135.525, -1.558); the exported body is the 1.516 mm core, without copper and solder mask.
- Switch: stood up (Y up to Z up), turned 180 degrees, housing bottom on the PCB, centre pin on the key centre.
- Keycap: base 11.6 mm above the PCB when not pressed (assumed seat height; the cap and switch models do not define it).

## Results

| Check | Result |
|---|---|
| Anything overlapping the top shell | none (772 pairs checked) |
| Switch body in the 14.0 mm plate cut-out | exact fit: the model body is 14.0 mm, as the MX standard |
| Keycap to top shell, not pressed | more than 1.5 mm |
| Keycap to top shell, pressed 4 mm | 0.92 mm at the sides of the key opening |
| Gap between neighbouring keycaps | 0.85 mm (18.2 mm cap on 19.05 mm pitch) |

Model limits: the switch model's flange underside is 4.73 mm above the PCB, 0.27 mm lower than the 5.0 mm MX standard the case
plate is built to, so the model shows a 0.27 mm overlap with the plate top that a real switch does not have. The switch stem is
fixed in the model, so cap-to-switch contact during travel is not meaningful. Stabilizers are not modelled.

## Jog wheel stack

Modelled in the assembly at the wheel centre (172.4, -76.675):

- Pin: Ø6 × 18 (z 6.0 to 24.0).
- Magnet: Ø6 × 2.5 (z 2.5 to 5.0).
- Two MR126ZZ bearings (6 × 12 × 4 mm, z 9.6 to 13.6 and 13.6 to 17.6), built here from dimensions: inner ring Ø6 / Ø8,
  outer ring Ø10 / Ø12, two shields Ø8.2 / Ø10 × 0.3 set 0.1 mm in from each face. Balls are left out.

The ring sizes were confirmed against a third-party MR126ZZ model (`MR126-EA018.stp` in
https://github.com/tom-ilan/cycloidal_gearbox). That repo has no licence, so the file is not stored here.

Case change from this check: the magnet cap and knob collars went from Ø7.6 to Ø7.0. At Ø7.6 they cleared the bearing
shield by only 0.10 mm.

| Check | Result |
|---|---|
| Pin in magnet cap bore (Ø5.95) | press fit: 0.05 mm on diameter over 3.6 mm (1.69 mm³ overlap, intended) |
| Pin in knob bore (Ø5.95) | press fit: 0.05 mm on diameter over 6.4 mm (3.28 mm³ overlap, intended) |
| Outer rings in the Ø12.0 bore and on the ledge | touching, no overlap |
| Inner rings on the pin | touching, no overlap |
| Magnet cap collar on lower bearing, knob collar on upper bearing | touch the inner ring only |
| Collars (Ø7.0) to the bearing shields | 0.6 mm here; about 0.4 mm against the third-party model, whose shield reaches further in |
| Ledge to lower shield | 0.22 mm |
| Magnet in its Ø6.1 pocket | 0.05 mm radial clearance |
| Magnet to AS5600 package top | 0.75 mm with the magnet flush with the cap bottom |
| Magnet cap to top shell (Ø10.4 bore) | 0.40 mm |
| Knob to top shell | 0.50 mm |

Notes: the magnet pocket is 2.75 mm deep for a 2.5 mm magnet, so a magnet pushed fully home sits 1.0 mm from the sensor instead
of 0.75 mm (the AS5600 accepts 0.5 to 3 mm). The Ø12.0 and Ø5.95 holes are nominal; printed holes usually come out smaller, so
expect to ream them or print a test piece first.

## PCB parts check

| Check | Result |
|---|---|
| 188 part boxes against TopShell, Tray, MagnetCap, Knob, Magnet | no overlap |
| Board against TopShell, Tray, MagnetCap | no overlap |
| U3 (AS5600) top to magnet | 0.75 mm |
| U3 top to MagnetCap | 0.75 mm |
| C45 to MagnetCap | 1.88 mm |
| Pico 2 board to Tray | 1.78 mm |
| Pico 2 USB socket to Tray | 3.0 mm |

Remaining import warnings: the downloaded DSA 1u, 1.5u and 2.75u keycap models have small surface gaps ("needs repair").
The fit checks still run on them.

## Case changes after this check (2026-12-25)

`videopad_assembly.sc` still holds the earlier case. `../case.ts` and the exported files changed since:

| Change | Why | Rechecked on the new files |
|---|---|---|
| Tray standoffs Ø8 to Ø10 | wall round the Ø6.5 screw counterbore was 0.75 mm, now 1.75 mm | no overlap with the 188 part boxes; nearest part is 2.7 mm away |
| Knob cavity Ø53 to Ø50.6, hub Ø14 to Ø16.6 | keeps the 17 × 50 mm washers centred, clear of the Ø16 bearing boss | 5 washers fit (even at 3.3 mm thick) without touching knob or shell |

All four parts are still watertight and do not overlap each other.
