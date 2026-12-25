# VideoPad PCB rev A — verification report (2026-12-19)

Plan: `pcb-verification-plan.md`. Earlier review: `pcb-review.md`. Everything below was run on a scratch copy; the board, schematic and `fab/` files in the repo were not changed.

**Verdict: go for a minimum order (5 boards, 2 assembled), after the step 9 checks in JLCPCB's own tools** (done 2026-12-25; only U3's rotation is open). No fault was found that needs a board change. Eight low-severity notes are listed below; none blocks the order.

## Summary

| Step | What | Result |
|---|---|---|
| 1 | Real KiCad reads the project the same way | pass |
| 2 | ERC and DRC in KiCad, stricter rules | pass: 0 errors, 498 warnings, all explained |
| 3 | Manufacturing files produced twice | pass: identical |
| 4 | Circuit logic by script | pass: 18 of 18 checks |
| 5 | Footprints against datasheets | pass, with 2 notes (pad lengths) |
| 6 | Electrical numbers | pass, with 3 notes |
| 7 | Assembly data | pass; rotations confirmed in JLCPCB's preview 2026-12-25, except U3 |
| 8 | Mechanical against the case | pass: every position matches; 1:1 print made |
| 9 | JLCPCB's own checks | done 2026-12-25, see the update below; U3's rotation is still open |
| 10 | Report and guard script | done: `hardware/v1-4layers/pcb/tools/verify.sh` exits 0 |

One thing to know about the evidence: **Kelvin is a fork of KiCad** (its Gerbers are signed `KiCad Pcbnew 10.0.8-kelvin`). So "KiCad agrees with Kelvin" in steps 1 to 3 proves the files are not corrupt and that Kelvin did not drift from KiCad, but it is not a fully independent opinion. The independent evidence in this report is: my own parser and scripts (step 4, drill and placement checks), gerbonara reading the Gerbers, the manufacturers' datasheets, and JLCPCB's own library footprints.

## Update 2026-12-25: thermal relief, socket rotation and a second review

**Fault.** All ground pads (105 solder joints, 112 pads as v2 counts them because each Pico pin has two; 123 joints when plated
pins are counted on each layer) joined the copper solidly on F.Cu, B.Cu
and the In1 ground plane. KiCad does not report this, and the 2026-12-19 run missed it. It makes the Pico 2, J2, J3, U3, C45 and
C46 hard to hand-solder and can lift 0603 capacitors at reflow.

**Fix.** `tools/thermal_relief.py` sets 0.25 mm gaps and 0.35 mm spokes on all four planes and pours and adds 15 short 0.35 mm
ground tracks where a pad had fewer than two spokes. No part, via, hole or other track moved.

| | Before | After |
|---|---|---|
| Pad rim in copper, all ground joints | 11–100 %, median 70 % | 5–51 %, median 25 % |
| Ground pins of U1, J2, J3 on the In1 plane | 100 % | 11–23 %, two to four spokes each |
| Filled areas | 105 | 123 |
| Copper B.Cu / F.Cu / In1 / In2, mm² | 21,729 / 25,338 / 30,224 / 30,171 | 20,865 / 25,300 / 30,194 / 30,171 |
| Ground rise in In1, LED vias to the Pico, 0.4 A (0.25 mm grid) | 0.62 mV worst | 0.68 mV worst |

Pads that do not have two spokes, and why that is fine:

- **+5V pads (92, all surface-mount on the bottom):** none touches the +5V plane. They reach it through 0.5 mm tracks and vias. No
  plated pin is on +5V (Pico pin 40 is `VBUS`, before the fuse), so In2 has no pad to relieve.
- **LED21, C21, U2 pin 3 (bottom) and U1 pin 23 (bottom):** they no longer touch the pour. One 0.4 mm track links each to ground.
- **U1 pin 38 (top):** one spoke into a narrow strip of pour. Its ground path is four spokes on In1 and the bottom pour.
- **U1 pins 18 (bottom), 23 and 28 (top), J3 pin 2 (top):** no copper joins them on that side. They are grounded on In1 by two to
  four spokes.

**Rerun on the corrected files**

- KiCad DRC: 0 errors, 0 unconnected, parity clean, 1 known warning (U1 library copy).
- `tools/verify.sh`: exit 0, 35 checks passed, including the gerbonara pad check. Strict run: 0 errors, 501 DRC warnings, all on the
  explained list (199 edge, 199 hole, 102 hole to hole, 1 U1). Smallest hole to hole 0.30 mm.
- 817 holes, 529 vias, unchanged. Only the B.Cu, F.Cu and In1 Gerbers changed; mask, paste, silkscreen, outline, drill, In2 and
  BOM files are the same apart from dates. The placement file changed only in the socket rotation (next section).
- `fab/jlcpcb` passes its preflight. `fab/pcbway` still fails on the 0.1 mm via ring (minimum 0.1016 mm): do not order there with it.

**Second fault: hot-swap socket rotation in the JLCPCB placement file.** Found the same day in JLCPCB's placement preview of the
2-layer board; this review had missed it too. All 44 sockets were listed at 180 and are now at 0 (see N3).

- Checked against JLCPCB's own footprint for C41430893: at 0 the notch goes round the switch centre hole, at 180 the straight side
  covers part of it.
- `tools/fix_fab.py` now sets the rotation and `tools/verify_checks.py` accepts only 0 for JLCPCB. `verify.sh` fails on the old file
  and passes on the new one (35 checks). A fresh Kelvin export followed by `fix_fab.py` gives the same file as the repo.
- JLCPCB's preview of this board confirms it (below). The PCBWay file still says 180: PCBWay has no published
  zero position for this part, and those files are not for ordering.

**JLCPCB quote form and DFM check (2026-12-25, on the current Gerbers).** Read correctly: 4 layers, 220.5 × 155.3 mm, LED windows cut,
inner layers in the right order. Settings: 1.6 mm, 1 oz outer / 0.5 oz inner, JLC04161H-7628, via option "0.3mm/(0.4/0.45mm)", no
small-via surcharge.

- **Vias: "Tented" is greyed out for this board; the form sets "Plugged" at no charge.** Plugged fills the hole with solder mask, so it
  protects the vias beside pads at least as well.
- Bare board, 5 pieces, before parts, shipping and VAT: ENIG €62.36, lead-free HASL €48.64, leaded HASL €43.13. With assembly
  switched on JLCPCB adds two 5 mm rails (220.5 × 165.3 mm) and the ENIG board part becomes €63.76.
- The DFM check shows no unconnected trace or via and no missing hole. Its red items, checked against the board file:

| JLCDFM item (red) | What it is |
|---|---|
| Annular ring 0.1 mm (200 shown, 50 per layer) | The 516 small vias: 0.5 mm pad, 0.3 mm hole, the size chosen on the order form |
| Trace to board edge 0.15 mm (7) | Copper beside the LED windows, not the outer edge. JLCPCB measures from the edge of the 0.12 mm outline stroke; to the cut line itself the smallest distance is 0.200 mm |
| Pad spacing 0 to 0.1 mm (15) | A via beside a pad of the **same net** (13 bottom, 1 top at U3 pin 6) and one pair of +5V vias. Copper of different nets is at least 0.15 mm apart on every layer |
| Mask opening near trace 0.01 to 0.05 mm (14) | The same vias. No copper of another net is within 0.15 mm of a bottom pad |
| Silkscreen to hole (51) | Silkscreen lines over small vias, cosmetic |
| Via to plated hole 0.38 mm (3) | Switch holes, which are not plated. The rule only matters for resin-filled vias |

Orange items are also harmless: "via in pad" (9) is the Pico's own pin holes, "negative mask" (45) is a 0.008 mm rounding on
the pin pads, and the 0.12 mm silkscreen lines are thinner than JLCPCB's preferred 0.15 mm.

**JLCPCB part matching, placement preview and price (2026-12-25, Standard, both sides, 5 boards with 2 assembled, ENIG).** Quote
only: nothing was put in the cart or ordered.

- **Parts:** all 54 BOM lines matched the intended LCSC parts, none short of stock. JLCPCB marks the LED (C5149201) "processing is
  difficult": it reviews this after the order and may add a fee. The sockets carry a harmless "many lines match one part" note. LED
  and socket lines arrive unticked: tick them.
- **Sockets:** correct. All 44 centre holes are free and the notch follows the hole (SW8, SW36 and SW38 seen close up).
- **Diodes, LEDs, U2:** correct. Cathode bar on pad 1 (D8), GND mark at pad 1 (LED21), pin 1 dot at the board's mark (U2). All
  diodes share one rotation and so do all LEDs.
- **C45, C46 (top):** on their pads; no polarity.
- **U3 (top): not confirmed.** JLCPCB has no model for C55240803, so the preview shows only a square at the right position, without
  pin 1. The file says 270, which fits the usual SOIC convention. If JLCPCB fits U3, set "Confirm Parts Placement" to Yes and add
  the remark "U3 pin 1 is at the white triangle", then check JLCPCB's placement picture before production.

| Price, EUR | |
|---|---|
| Boards (engineering 23.34, ENIG 19.42, board 21.00) | 63.76 |
| Assembly (setup 48.08, stencils 15.44, parts 16.35, feeders 15.92, soldering 1.93, packaging 0.49) | 98.20 |
| **Total, both sides** | **161.96** |
| Bottom side only, U3, C45 and C46 by hand (estimate, not quoted) | about 124 |

Before shipping (about €28 was shown before the parts were added; it will be more), VAT, LED baking and rail removal.

**Second review of the rest of the board: no other fault that needs a change.** Notes:

- No via hole is inside a solder pad. The nearest hole edge is 0.097 mm from a pad, so the vias must be closed with solder mask:
  tented, or plugged, which is the only one JLCPCB offers for this board (see the quote form result above).
- The ground via beside C15 (223.875, 149.35) touches the In1 plane over only about 0.18 mm, because the holes cut for its
  neighbours nearly surround it. C15 also reaches ground by tracks on both outer layers.
- Signals and +5V links cut slots in both planes: K1, K4, ROW5 and +5V in In1; ROW3 and a ground link in In2. Each plane is still
  one piece.
- Screw-in stabilizer: tracks and ground pour run under where its screws and washers sit, so use the insulating washers.
- The silkscreen has only part references: no board name or version, and no pin names at J2 and J3. Adding them is optional.
- The strict DRC in `verify.sh` refills the copper with a 0.09 mm clearance instead of the board's 0.5 mm, so it judges a slightly
  different pour. That is why U1 pin 38 needed a spoke on top.
- Not regenerated: `videopad-ibom.html`, `videopad-1to1.pdf` and the 3D pictures in `review/verification/` (older copper and via
  holes, same parts and positions). `review/place_*.png` show the layout before the Pico and LEDs were turned; ignore them.

The numbers in the steps below are from the 2026-12-19 run.

## Change after this verification (2026-12-19): via holes 0.25 → 0.3 mm

JLCPCB's order form charges about $42 extra for 0.25 mm via holes (surcharge, forced 4-wire Kelvin test, forced TG155 material).
All 516 small vias now have a 0.3 mm hole; the pad stays 0.5 mm, so the copper ring is 0.1 mm (JLCPCB standard tier: 0.3 mm hole,
0.4/0.45 mm pad). Where this report says 0.25 mm vias or a 0.125 mm ring (N1, steps 2, 3 and 6), read 0.3 mm and 0.1 mm.

- One +5V via moved 0.1 mm (223.075 → 223.175, 149.6) with its two track ends: after enlarging, its hole was 0.2 mm from the
  neighbouring +5V via's hole. Zones refilled in KiCad.
- KiCad DRC after the change: 0 errors, 0 unconnected, schematic parity clean, 1 known warning (U1 library footprint).
- Smallest hole to hole 0.30 mm, smallest copper to hole 0.25 mm (JLCPCB limits 0.2 mm). N2's via-to-switch-hole gaps are 0.025 mm smaller.
- Drill file: 529 × 0.30 (all vias), 49 × 1.00 plated; non-plated holes unchanged. `verify.sh`: all checks passed.
- Fab files regenerated. `fab/jlcpcb` passes `kelvin fab check`. **`fab/pcbway` now fails PCBWay's preset**: ring 0.1 mm is under
  its 0.1016 mm (4 mil) minimum. A 0.51 mm pad was tried and breaks 22 clearances, so the PCBWay files are not for ordering as they are.

## Notes found (none blocking)

| # | Severity | Note | Proposed action |
|---|---|---|---|
| N1 | low | Vias are 0.5 mm with a 0.25 mm hole, so the copper ring is 0.125 mm. JLCPCB's page gives 0.25 mm / 0.15 mm as the smallest via and no surcharge for a 0.25 mm hole when the via is 0.45 mm or larger, but the same page also quotes "annular ring 0.15 mm minimum", which I read as being for component holes. | None now. If JLCPCB's DFM flags the vias, tell me and I will enlarge them (needs a re-route). |
| N2 | low | 12 places have a via 0.38 to 0.45 mm from a switch hole (hole edge to hole edge). JLCPCB publishes 0.2 mm for via-to-via and 0.45 mm for component-hole pairs; it does not say which applies to via-to-unplated-hole. The tightest via pair is 0.2507 mm (limit 0.2 mm). | Watch for it in JLCPCB's DFM result. |
| N3 | **fault, fixed 2026-12-25** | The hot-swap sockets were listed at rotation 180 on the bottom in the JLCPCB placement file; the correct value is 0. This note first said that 0 and 180 place the socket identically. That is wrong: holes and pads look the same after half a turn, the plastic body does not. At 180 its straight side covers about 1.1 mm of the 4 mm switch centre hole, so a switch cannot be pushed in. | Fixed in `fix_fab.py` and `fab/jlcpcb`; `verify.sh` now rejects 180. Confirmed in JLCPCB's placement preview, 2026-12-25. |
| N4 | low | The fuse holds 0.75 A, more than the 0.5 A a USB port must supply. It protects against a short or a runaway (1.6 A possible), not against drawing 0.5 to 0.75 A. | No board change. The firmware brightness cap (400 mA) is the real limit; keep it mandatory. |
| N5 | low | JLCPCB lists C55240803 as "Infineon AS5600-ASOT-SOIC8". The AS5600 is an ams OSRAM part, so this is a relabelled or third-party listing. Pinout and package are the standard ones. | Open the datasheet on the JLCPCB part page before paying. Risk is limited to the jog sensor. |
| N6 | fixed | The order notes file said "Surface finish: None" and "0.4 oz inner". | Fixed 2026-12-19: the board now carries ENIG as its finish, and `fix_fab.py` corrects the inner copper label to 0.5 oz (15.2 µm finished, JLCPCB's standard inner layer). Fab files regenerated; Gerbers differ only in their date. |
| N7 | info | The AS5600 wants the magnet within 0.25 mm of the chip centre. Board position, M3 hole play (3.2 mm holes) and print tolerance can add up to about 0.3 to 0.4 mm. Effect: a small angle non-linearity, which a jog wheel does not notice. | Centre the board before tightening the screws. No change. |
| N8 | info | The board file points at `3d/kailh_socket.step`, which is not in the repo, so sockets are missing from 3D renders. Cosmetic. | None. |

Also checked and fine, but worth knowing: ROW5 runs 158 mm inside the ground-plane layer (In1), which cuts a slot in that plane. At these speeds (800 kHz LED data, 400 kHz I²C, 1 kHz key scan) it does not matter.

## Step 1 — Does real KiCad read the project the same way? **Pass**

- KiCad 10.0.9 loaded schematic and board with no warnings (only macOS font-configuration messages, unrelated to the board).
- Netlist exported from KiCad and from Kelvin: 200 parts, 127 nets, 518 pins, identical part by part and pin by pin. (The plan said 134 nets. The board file names 135 because each unconnected Pico pad gets its own net name; the schematic netlist has 127. Same circuit.)
- Zones refilled in KiCad and saved to the scratch copy: 105 filled areas, 0.0000 mm largest point shift. Copper area per layer: F.Cu 25,338 mm², In1 30,224, In2 30,171, B.Cu 21,729. The only file differences after KiCad's save were 88 lines of number formatting (`(at 0 -8.2)` became `(at 0 -8.2 0)`).

## Step 2 — ERC and DRC in KiCad **Pass**

With the project's own settings: ERC 0 violations; DRC 0 errors, 0 unconnected, 0 schematic-parity issues, 1 warning (U1, below).

With strict settings (every ignored test switched on, pin conflicts as errors) and the rule file `tools/videopad_verify.kicad_dru`: ERC 1 warning; DRC 0 errors, 0 unconnected, 496 warnings, 1 parity warning. All explained:

| Count | Warning | Explanation |
|---|---|---|
| 1 | U1 footprint differs from library copy | Pads and holes are identical to the library (checked pad by pad). Only drawing layers differ, because the footprint was flipped to the bottom. |
| 2 | F1 footprint filter (ERC and parity) | The library fuse symbol expects a footprint with "PTC" in its name. A 1206 footprint is what the part is. |
| 199 | Copper nearer than 0.3 mm to an edge | Comfort-margin rule. Smallest 0.200 mm, at the LED windows. JLCPCB limit 0.2 mm. |
| 199 | Copper nearer than 0.3 mm to a hole | Comfort-margin rule. Smallest 0.250 mm. JLCPCB limit 0.2 mm. |
| 97 | Holes nearer than 0.5 mm to each other | Comfort-margin rule. 44 are the MX socket hole and switch peg hole, 0.465 mm apart by design of every MX hot-swap board. Smallest overall 0.2507 mm (two +5V vias). See N2. |

No silkscreen-over-pad, text-size, courtyard-overlap, track-width or clearance warnings. Tracks are 0.2 to 0.5 mm wide; vias 516 × 0.5/0.25 mm and 13 × 0.6/0.3 mm.

## Step 3 — Manufacturing files, produced twice **Pass**

- Gerbers and drill files exported by real KiCad from the same board: all 13 files are line-for-line identical to `fab/jlcpcb/gerbers/` (ignoring date and program-name lines). No difference at all, so no 0.01 mm threshold was needed.
- `fab/pcbway` carries the same geometry on all 11 layers and the same 817 drill hits; only the metadata format differs.
- Both zip files hold exactly the files in their folders.
- Read independently with gerbonara: all 1,076 pad/layer pairs in the Gerbers match the board in position and size, and all 817 drill hits match a board hole (516 × 0.25, 13 × 0.30, 49 × 1.00, 88 × 1.75, 2 × 1.85, 2 × 2.20, 88 × 3.00, 2 × 3.05, 11 × 3.20, 46 × 4.00 mm). The review's older count of 836 predates the last re-route.
- `fix_fab.py` confirmed as the only edit: I regenerated both packages with Kelvin in scratch, ran `fix_fab.py`, and got files identical to the repo. Its changes are exactly the 44 socket rows (moved to the bottom, to the midpoint of the two socket holes) and nothing else.

## Step 4 — Circuit logic by script **Pass (18 of 18)**

Script: `hardware/v1-4layers/pcb/tools/check_netlist.py` (own parser, no KiCad or Kelvin code).

- Board pad nets equal schematic nets: 518 pad/net pairs.
- Key matrix: 44 switches, 44 diodes, each key is row → switch → diode anode, cathode → column; 44 unique positions; every legend sits at the row and column the spec gives; rows on GP2–7, columns on GP8–15.
- LED chain: GP18 → U2 → R1 (33 Ω) → LED1 → … → LED44, no break, fork or loop; LED44's output is open; every LED on +5V and GND; nearest capacitor to each LED supply pad is 2.98 mm or less.
- Power: VBUS → F1 → +5V, which feeds only the LEDs and U2; 3.3 V from Pico pin 36; all 7 Pico ground pins tied; 9.2 µF on the USB supply (limit 10 µF).
- AS5600 wired for 3.3 V, direction pin low, 4.7 kΩ pull-ups; capacitors 3.2 to 4.7 mm from U2 and U3 supply pins.
- Pico pin functions against the RP2350 function table: I²C0 on GP16/17 and UART0 on GP0/1 are allowed; LED data on GP18 uses PIO, which works on any pin. Open pins are only GP19–21, GP26, AGND, ADC_VREF, 3V3_EN and VSYS.
- The script was proven to fail: with one diode reversed in a test netlist it reported 3 failures.

## Step 5 — Footprints against datasheets **Pass, 2 notes**

Every board footprint has the same pads as its library source (KiCad's stock library, or `VideoPad.pretty` for the keys), and the Gerbers match the board (step 3), so the numbers below are what will be made.

| Part | Checked against | Measured on the board | Datasheet | Result |
|---|---|---|---|---|
| SK6812MINI-E | OPSCO datasheet rev 02; JLCPCB's own footprint | Pads 1.35 × 0.82 mm, 1.5 mm pitch, outer span 6.8 mm; window 3.4 × 3.0 mm | Pads 1.80 × 0.82, pitch 1.5, span 6.8; body 3.2 × 2.8; leads 5.88 tip to tip | Pass. Pads are 0.45 mm shorter on the inside than the datasheet's (KiCad's stock footprint keeps copper back from the window). The lead still rests on 0.89 mm of pad. |
| SK6812MINI-E pin order | Same | Seen on the pad side: GND bottom-left (marked corner), DIN top-left, VDD top-right, DOUT bottom-right | Datasheet back view: GND bottom-left (chamfered lead), DIN top-left, VDD top-right, DOUT bottom-right | **Pass.** Three sources agree: datasheet, KiCad library, JLCPCB library. Board nets: GND, LED_Dn, +5V, LED_Dn+1 on those pads. |
| Hot-swap socket | Kailh and HanElectricity drawings | Holes 3.00 mm, 6.35 mm apart in x and 2.54 mm in y; pads 2.55 × 2.5 mm | HanElectricity (the part ordered): 3.00 ± 0.05; same offsets; pads 2.55 × 2.5 | Pass. Pad centres are about 0.3 mm further in than the drawing (the usual keyboard footprint). |
| MX switch | Cherry drawing | Pins at (−3.81, −2.54) and (2.54, −5.08) from centre, pegs at ±5.08, centre hole 4.0, pegs 1.75; LED 5.08 mm on the far side from the pins | Same positions. Hole diameters are not printed in the drawing found (not verified; they are the values every MX board uses). | Pass |
| 2.75u stabilizer | Cherry convention | Holes at ±11.938 mm; 3.05 mm at −6.985 and 4.0 mm at +8.255 | 23.876 mm spacing | Pass (not checked against a manufacturer drawing) |
| Pico 2 | Pico 2 datasheet | Rows 17.78 mm apart, 2.54 mm pitch, pin 1 to pin 20 48.26 mm, holes 1.0 mm; relief holes under the USB shell legs at the datasheet's coordinates | Same | Pass. Pin 1 and pin 40 at the left edge; handedness checked for a bottom-mounted module (pin 1 towards the back). USB connector overhangs the board edge by about 0.7 mm. |
| AS5600 (SOIC-8) | ams datasheet | Standard SOIC-8, pin 1 marked | 1 VDD5V, 2 VDD3V3, 3 OUT, 4 GND, 5 PGO, 6 SDA, 7 SCL, 8 DIR | Pass |
| 74AHCT1G125GV (SOT753) | Nexperia datasheet | SOT-23-5 pattern, 0.95 mm pitch | 1 OE, 2 A, 3 GND, 4 Y, 5 VCC | Pass |
| 1N4148W (SOD-123) | Semtech datasheet | Pads 0.9 × 1.2 mm at ±1.65 mm; pad 1 = cathode | Lead span 3.55–3.85 mm; pin 1 = cathode (band) | Pass, all 44: cathode on the column |
| Fuse, R, C | Standard 1206, 0603, 0805 | Stock KiCad patterns | — | Pass (not polarised) |

Not verified: the SK6812MINI-E datasheet draws the board cutout but gives no dimension for it. 3.4 × 3.0 mm is KiCad's value and leaves 0.1 mm around the 3.2 × 2.8 mm body.

## Step 6 — Electrical numbers **Pass, 3 notes**

| Item | Numbers | Result |
|---|---|---|
| LED current | 12 mA per colour, 36 mA per LED, 44 LEDs: 1.58 A at full white, plus about 44 mA idle. USB allows 0.5 A; firmware cap 0.4 A; fuse holds 0.75 A and trips at 1.5 A. | Pass, relies on the firmware cap (N4) |
| Voltage drop | Fuse 0.09 to 0.5 Ω: 0.04 to 0.2 V at 0.4 A. +5V plane (0.5 oz, 1.13 mΩ per square): about 1 mV. LEDs need 3.7 V or more. | Pass |
| Track and via current (IPC-2221, 10 °C rise) | 0.5 mm outer track: 1.45 A. One 0.25 mm via: about 1.2 A; F1 feeds the plane through three 0.3 mm vias. | Pass |
| LED data levels | Pico drives 2.62 V or more; U2 needs 2.0 V. U2 drives 3.94 V or more at 5 V; the LED needs 0.7 × VDD = 3.5 V. | Pass |
| LED data edge (ngspice, `review/verification/led_data.cir`) | U2 → 33 Ω → 82 mm track → LED1: 2.1 ns rise, 0.11 V overshoot. Longest LED-to-LED hop is 240 mm with no resistor: 0.2 to 0.4 V overshoot for 10–20 ns edges; 1.6 V only if the LED output were as fast as 3 ns, which is not expected. LED output speed is not in the datasheet (assumption). | Pass |
| I²C | 4.7 kΩ, about 200 mm of track: roughly 40 pF, 160 ns rise. 400 kHz allows 300 ns (75 pF). | Pass |
| AS5600 magnet | Gap from the case model: 0.75 to 1.2 mm; datasheet 0.5 to 3 mm. Off-centre limit 0.25 mm (N7). | Pass |
| Key matrix | Row reads diode drop plus column low: about 0.5 to 0.6 V at the 40–100 µA pull-up current; the Pico reads low below 0.8 V. Settling about 3 µs; a 1 kHz scan gives 125 µs per column. RP2350 erratum E9 does not affect inputs with pull-ups. | Pass |
| 3.3 V load | AS5600 6.5 mA plus pull-ups; the Pico allows 300 mA. | Pass |

Not needed, as planned: USB impedance (no USB tracks on this board), field solver (nothing above 800 kHz), Saturn (IPC formulas scripted).

## Step 7 — Assembly data **Pass; U3's rotation not confirmed**

- BOM: 186 fitted parts, each exactly once; U1, J2, J3 and the mounting holes absent; every LCSC number matches value and footprint.
- Placement files: 186 rows; side and position match the board to 0.0000 mm for every part. Sockets are on the bottom at the midpoint of their two holes.
- Rotations: the two community tables downloaded (Fabrication-Toolkit, JLCKicadTools) only cover SOT-23 (+180°) and SOIC (+270°), which Kelvin applied to U2 and U3. For the rest I compared JLCPCB's own library footprint for each part number with the KiCad footprint, pad 1 to pad 1:

| Part | JLCPCB footprint vs KiCad | Rotation in the file | Result |
|---|---|---|---|
| 1N4148W (C81598) | Same: cathode pad on the left | 0 (bottom) | Correct |
| SK6812MINI-E (C5149201) | Same pad order and functions | 180 (bottom) | Correct |
| 74AHCT1G125 (C12494) | Turned 180° | 180 (bottom) | Correct |
| Socket (C41430893) | Centre between holes; notched side faces the switch centre hole at 0 | 0 (bottom); was 180 until 2026-12-25 | Corrected (N3) |
| R, C, fuse | Not polarised | — | Correct |
| AS5600 (C55240803) | JLCPCB footprint could not be read | 270 (top) | Per the table only; **JLCPCB's preview has no model for it, still open** |

- Visual aids, in `hardware/v1-4layers/pcb/review/verification/`: `videopad-ibom.html` (InteractiveHtmlBom, open in a browser), `kicad-3d-top.png`, `kicad-3d-bottom.png`.
- Stock and price at JLCPCB, read 2026-12-19:

| Part | LCSC | JLCPCB stock | Price (USD, qty 1) | Class |
|---|---|---|---|---|
| 100 nF | C14663 | 29.4 M | 0.0045 | Basic |
| 1 µF | C15849 | 12.9 M | 0.0087 | Basic |
| 4.7 µF | C1779 | 1.58 M | 0.0194 | Basic |
| 1N4148W | C81598 | 2.98 M | 0.0122 | Basic |
| Fuse BSMD1206-075-6V | C883127 | 11,731 | 0.0473 | Extended |
| SK6812MINI-E | C5149201 | 233,741 | 0.0802 | Extended |
| 33 Ω | C23140 | 4.1 M | 0.0018 | Basic |
| 4.7 kΩ | C23162 | 23.9 M | 0.0016 | Basic |
| Hot-swap socket | C41430893 | 114,282 | 0.0447 | Extended |
| 74AHCT1G125GV | C12494 | 2,088 | 0.2171 | Extended |
| AS5600-ASOT | C55240803 | 2,470 | 1.8675 | Extended (N5) |
| Pico 2 (bought separately) | C41407547 | 66 | 9.2459 | Extended |

## Step 8 — Mechanical **Pass**

Compared with `hardware/v1-4layers/case/case.ts`, using SW1 as the common origin:

- Board outline 220.5 × 155.3 mm; case cavity 221.5 × 156.3 mm, centred on the board (0.5 mm gap all round).
- 44 switch positions: largest difference 0.00005 mm.
- 11 mounting holes: exact.
- Wheel centre: exactly on U3 (286.925, 212.2).
- USB opening: on the Pico's centre line. BOOTSEL access hole: 11.8 mm from the Pico's USB end; the datasheet puts the button about 12 mm from that end (not dimensioned there).
- Every LED window is 5.08 mm from its switch centre, on the side away from the pins, where MX switches have their LED slot.
- 1:1 print: `hardware/v1-4layers/pcb/review/verification/videopad-1to1.pdf` (page 1 top, page 2 bottom as seen from the bottom). Print on A4 landscape at 100 % and check the 100 mm bar with a ruler before laying parts on it.

## Step 9 — JLCPCB's own checks **Done 2026-12-25, except U3's rotation and the C55240803 datasheet**

Results are in the 2026-12-25 update above. The list is kept for the next order.

1. **Gerber viewer** after uploading `videopad-jlcpcb-gerbers.zip`: 4 layers detected; size 220.5 × 155.3 mm; 44 rectangular LED windows cut through the board (not just drawn); the inner layers shown as solid planes.
2. **Order form**: 1.6 mm; surface finish chosen (ENIG or lead-free HASL); inner copper 0.5 oz; stackup JLC04161H-7628; no impedance control. Check that the price shows no surcharge for small vias (N1).
3. **DFM analysis**: note anything about annular ring (N1), hole-to-hole spacing (N2), or copper to board edge at the LED windows (0.2 mm). Send me whatever it flags.
4. **Assembly**: type Standard, both sides (or bottom only if you hand-solder U3, C45, C46). Every BOM line matched to a part, none "unmatched" or out of stock.
5. **Placement preview, bottom side**:
   - Sockets SW1–SW44: body over the two large holes of each key, metal tabs on the square pads, and the notched side towards the 4 mm
     centre hole, which must be completely free.
   - Diodes: the cathode bar on the pad furthest from the board's Pico corner side, i.e. on the left-hand pad in the bottom view. Check D1 and one in another cluster; all 44 share one rotation.
   - LEDs: the cut corner at the GND pad, which is the pad nearest the small capacitor's GND end; in the bottom view it is the top-right pad of each LED. Check LED1 and one other.
   - U2: pin 1 dot matches the silkscreen mark.
6. **Placement preview, top side**: U3 pin 1 dot matches the silkscreen mark (this is the one rotation I could not confirm from JLCPCB's library).
7. **Part N5**: open the datasheet link on C55240803 and confirm it is an AS5600 in SOIC-8.
8. Do not add the Pico 2 to the assembly; buy it separately.

## Step 10 — Guard script **Done**

`sh hardware/v1-4layers/pcb/tools/verify.sh` reruns steps 1 to 4 and 7 on a temporary copy in about a minute and exits non-zero on any finding. Last run: 35 checks passed, exit code 0; output saved in `review/verification/verify-output.txt`. It was also shown to fail on a planted fault (a diode rotation changed in a copy of the placement file).

Files added:

- `hardware/v1-4layers/pcb/tools/verify.sh`: the one command.
- `hardware/v1-4layers/pcb/tools/check_netlist.py`: step 4.
- `hardware/v1-4layers/pcb/tools/verify_checks.py`: netlist, zone, report, fab and placement comparisons.
- `hardware/v1-4layers/pcb/tools/videopad_verify.kicad_dru`: the stricter DRC rules (copied next to the scratch board only, so Kelvin never sees it).

The pad-by-pad Gerber reading needs the `gerbonara` Python package; without it that one check is skipped and says so.

## What could not be verified

- The AS5600 rotation: JLCPCB has no footprint or preview model for it. Whether C55240803 is a genuine ams part (N5) is open too.
- LED output edge speed, MX hole diameters and the LED cutout size are not printed in the datasheets found; the values used are the common ones.
- The AS5600 and 74AHCT1G125 datasheets were read from mirror copies (the makers' sites refused the download).
- Nothing was powered. Firmware does not exist yet. The bring-up plan still applies.

## Downloads made (all approved, kept in the session's temporary folder only)

InteractiveHtmlBom (GitHub zip, 205 KB); two rotation tables (Fabrication-Toolkit `transformations.csv`, JLCKicadTools `cpl_rotations_db.csv`, about 1 KB each; the first address tried gave a 404); datasheets for the LED, sockets, diode, fuse series, Pico 2, RP2350, AS5600, 74AHCT1G125; JLCPCB capability pages. Under "part pages" I also read JLCPCB's footprint data for the 11 part numbers (EasyEDA, about 15 KB each), JLCPCB/LCSC stock data, and one source file of the Fabrication-Toolkit plugin to confirm its bottom-side rotation formula.
