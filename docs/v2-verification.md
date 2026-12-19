# VideoPad v2 (2 layers) — verification report (2026-12-19)

Same plan as v1 (`pcb-verification-plan.md`), run on `hardware/v2-2layers/pcb`. The v1 report is `pcb-verification.md`;
this one gives the v2 result for each step and says where v1's evidence carries over.

**Verdict: go for a minimum order, with the same conditions as v1 (JLCPCB's own checks at upload).** One fault was found
and fixed during this run (ground vias inside solder pads). Three notes are specific to v2; none blocks the order.

## Summary

| Step | What | v2 result |
|---|---|---|
| 1 | Real KiCad reads the project the same way | pass |
| 2 | ERC and DRC in KiCad, stricter rules | pass: 0 errors, 492 warnings, all on the explained list |
| 3 | Manufacturing files produced twice | pass: identical |
| 4 | Circuit logic by script | pass: 18 of 18 |
| 5 | Footprints against datasheets | pass, carried over from v1 (proof below) |
| 6 | Electrical numbers | pass, with 3 notes (V1 to V3) |
| 7 | Assembly data | pass offline; BOM and placement files are byte-for-byte v1's |
| 8 | Mechanical against the case | pass, carried over from v1 (outline and holes identical) |
| 9 | JLCPCB's own checks | **not checked** (needs your login) |
| 10 | Guard script | `tools/verify.sh` exits 0, 35 checks passed |

## Fault found and fixed: ground vias in solder pads

My stitching script (`stitch_gnd.py`) had placed 13 ground vias with their hole inside or touching a solder pad: 11 LED
capacitors (C8, C11, C13, C16, C17, C20, C22, C23, C24, C25, C37) and the ground pads of LED2 and LED42. During assembly
the solder can run down such a hole and leave the part badly soldered. v1 has none.

- The 13 vias are removed. Both tools now keep any new via 0.2 mm away from every surface-mount pad.
- Stitching was rerun (3 new vias, clear of pads). Three capacitor ground pads (C13, C23, C24) that lost their link got a
  short 0.3 mm ground track to a nearby via; recorded in `tools/bridge.sh`.
- After the fix: KiCad DRC 0 errors, 0 open, parity clean; ground is one connected net; 697 vias (was 704), 321 on ground.
- Fab files regenerated; `kelvin fab check` on `fab/jlcpcb` flags nothing.

Left as it is: three signal vias sit against Pico pads (U1 pads 10, 17, 30) and Kelvin reports one via in U1 pad 18.
The Pico is soldered by hand, where this does no harm.

## Notes specific to v2 (none blocking)

| # | Severity | Note | Proposed action |
|---|---|---|---|
| V1 | low | Without a plane under it, the LED data track rings more. Simulated overshoot at LED1: 0.96 V for about 2 ns (v1: 0.11 V). The LED's input protection absorbs this; R1 limits the current to about 10 mA. | None needed. If you want margin, fit 100 Ω instead of 33 Ω at R1 (same footprint). |
| V2 | low | Ground is two stitched pours instead of a plane. Estimated rise from LED ground to the Pico at 0.4 A: about 2 mV worst (v1: about 1 mV), so the thin links I worried about do not matter for current. The pours are still cut up by tracks, which is what V3 is about. | None. |
| V3 | info | No plane means more radio noise emitted and picked up. Nothing here is fast enough to stop it working (800 kHz LED data, 400 kHz I²C, 1 kHz key scan), and most hobby keyboards are 2-layer boards with the same LEDs. It was not measured and cannot be without a built board. | None. |

All v1 notes N2 to N8 apply unchanged (same parts, same footprints, same placement). N1 was closed by the 0.3 mm vias.

## Step 1 — Real KiCad reads the project **Pass**

- Schematic file is byte-identical to v1's. Netlist from KiCad and from Kelvin: 200 parts, 127 nets, 518 pins, identical.
- Zones refilled in KiCad: 213 filled areas, 0.0000 mm largest point shift. Copper: F.Cu 28,323 mm², B.Cu 26,310 mm².
- No load warnings.

## Step 2 — ERC and DRC **Pass**

Project settings: 0 errors, 0 unconnected, parity clean, 1 known warning (U1 library copy).
Strict settings with `tools/videopad_verify.kicad_dru`: 0 errors, 0 unconnected.

| Count | Warning | Smallest value | JLCPCB limit |
|---|---|---|---|
| 199 | Copper nearer than 0.3 mm to an edge | 0.200 mm (LED windows) | 0.2 mm |
| 199 | Copper nearer than 0.3 mm to a hole | 0.250 mm | 0.2 mm |
| 91 | Holes nearer than 0.5 mm to each other | 0.351 mm (v1: 0.30 mm) | 0.2 mm |
| 3 | U1 library copy, F1 footprint filter (twice) | — | same as v1 |

## Step 3 — Manufacturing files, produced twice **Pass**

- KiCad's own export equals `fab/jlcpcb/gerbers` line for line (11 files). PCBWay folder carries the same geometry.
- Drill: 985 holes, each one a hole on the board: 697 × 0.30, 49 × 1.00, 88 × 1.75, 2 × 1.85, 2 × 2.20, 88 × 3.00,
  2 × 3.05, 11 × 3.20, 46 × 4.00 mm.
- Read independently with gerbonara: all 1,076 pad/layer pairs match the board in position and size.
- `fab/pcbway` still fails PCBWay's preset on the via ring (0.1 mm, they want 0.1016 mm). Not for ordering, as in v1.

## Step 4 — Circuit logic **Pass (18 of 18)**

Same script as v1 (`tools/check_netlist.py`), on the v2 board: key matrix, diode direction, LED chain order, power rails,
AS5600 wiring, Pico pin functions. Board pad nets equal schematic nets on all 518 pads.

## Step 5 — Footprints **Pass, carried over**

Not repeated against the datasheets, because nothing that step measured has changed. Proof: these v2 fab files are
identical to v1's apart from the date line: both solder-paste layers, both solder-mask layers, both silkscreens, the
board outline with the LED windows, and the non-plated drill file. Every pad, hole, window and marking is where v1 has it.

## Step 6 — Electrical numbers **Pass, 3 notes**

Only the items that depend on the copper layers were redone. LED current, logic levels, AS5600 magnet, key matrix
timing and the 3.3 V load are as in v1.

| Item | v2 numbers | v1 | Result |
|---|---|---|---|
| 5 V drop, fuse to LED (`tools/vdrop.py`) | worst 69 mV (LED22), median 51 mV at 0.4 A; 130 mV at 0.75 A | about 1 mV | Pass. LEDs need 3.7 V. |
| Ground rise, LED to Pico (`tools/gnd_drop.py`) | about 2 mV worst (LED15), 1.5 mV median at 0.4 A on a 0.5 mm grid; 0.5 mV on a 1 mm grid, which misses the cuts | about 1 mV | Pass. The fine run stopped at its 6,000-step limit, so read it as "a few mV". |
| 5 V track current | 0.5 mm track carries 1.45 A (IPC-2221, 10 °C rise), feed is 0.4 mm: 1.2 A; firmware cap 0.4 A | plane | Pass |
| LED data edge at LED1 (ngspice, `review/verification/led_data.cir`) | track about 140 Ω instead of 67 Ω: 0.96 V overshoot, settles in 5 ns | 0.11 V | Pass (V1) |
| LED to LED, longest hop 240 mm | 0.4 to 0.65 V overshoot for 10–20 ns edges; 2.8 V only if the LED output were as fast as 3 ns | 0.2 to 0.4 V | Pass, same assumption as v1 |
| I²C | same 208 mm tracks, less capacitance without the plane (about 25 pF): rise about 100 ns, 300 ns allowed | 160 ns | Pass |
| Crosstalk | Longest side-by-side runs: SCL next to the 3.3 V LED data for 15 mm, LED_D10 next to COL6 for 23 mm. Estimated under 0.1 V, a few ns wide; I²C inputs ignore spikes under 50 ns. | negligible | Pass (estimate) |

Signal tracks are v1's, except K1, K4 and the two tracks moved for them (ROW0, COL0): 8,668 mm against 8,642 mm.

## Step 7 — Assembly data **Pass offline**

- `videopad-jlcpcb-bom.csv` and `videopad-jlcpcb-cpl.csv` are byte-identical to v1's, so v1's rotation and part-number
  checks apply as they are. The guard script rechecked them against the v2 board: 186 parts, 0.0000 mm offset.
- Visual aids for v2 in `hardware/v2-2layers/pcb/review/verification/`: `videopad-ibom.html`, `kicad-3d-top.png`,
  `kicad-3d-bottom.png`.
- Stock and prices: see the v1 report, read the same day.

## Step 8 — Mechanical **Pass, carried over**

Outline, LED windows, all non-plated holes and every part position are identical to v1 (step 5 proof), so the case fit
and the 1:1 print `hardware/v1-4layers/pcb/review/verification/videopad-1to1.pdf` hold for v2. The print shows pads and
holes only, no tracks.

## Step 9 — JLCPCB's own checks **Not checked: needs your login**

As the v1 list, with these differences:

1. Upload `hardware/v2-2layers/pcb/fab/jlcpcb/videopad-jlcpcb-gerbers.zip`. The viewer must detect **2 layers**.
2. Order form: 1.6 mm, 1 oz, via covering **tented** (not plugged), no small-via surcharge shown.
3. DFM: send me anything it flags, in particular about vias near pads.
4. Assembly and placement preview: exactly as v1.

## Step 10 — Guard script **Done**

`bash hardware/v2-2layers/pcb/tools/verify.sh`: 35 checks passed, exit 0. Output in
`hardware/v2-2layers/pcb/review/verification/verify-output.txt`.

## What could not be verified

- Everything on v1's list (JLCPCB's DFM and preview, nothing powered, no firmware).
- Radio noise and real signal shape on a board with no plane (V3). The simulation uses an estimated track impedance.
- The ground figure is a grid estimate, not a field solve.
- The v2 build scripts were run step by step, not as one clean rebuild from the v1 board.
