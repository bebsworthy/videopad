# VideoPad PCB rev A — design review (2026-12-19)

**Status: the four blocking faults below were fixed the same day and the board was re-routed.** After the fix: 0 open connections, 0 DRC errors, 0 ERC errors, schematic and board match, Gerbers re-read independently (825 holes, outline closed). Items 8, 9 and 10 of "Should fix or decide" were fixed in a second re-route (see below). Still open: items 6 and 7, which are order-time checks listed in `ordering.md`.

| # | Fix applied | Verified by |
|---|---|---|
| 1 | LEDs use the `LED:SK6812MINI-E` symbol and are turned 180°. Each 100 nF cap now sits beside its LED's VDD pad. | Pad nets on the board: pad 1 GND, pad 2 DIN, pad 3 +5V, pad 4 DOUT, matching the datasheet. Seen through the board: GND top-left, DIN bottom-left, DOUT top-right, VDD bottom-right, which is the datasheet's emitting-face view turned 180°. |
| 2 | Pico turned 180° and moved 0.6 mm inboard, so its USB peg holes sit 1.0 mm from the board edge. | Pin 1 and pin 40 are now at x = 102.0 mm, at the left edge where the case opening is. |
| 3 | `tools/fix_fab.py` moves the 44 socket rows to the bottom side at the socket body centre. | Both placement files: 44 `SW` rows on `Bottom`, e.g. SW1 at (115.16, 139.335). |
| 4 | U1, J2 and J3 are marked "do not populate". | They no longer appear in either BOM or placement file. |

Second re-route (items 8–10), verified the same way (0 open connections, 0 DRC errors, 0 ERC errors, both fab checks pass):

| # | Fix applied | Verified by |
|---|---|---|
| 8 | C48 removed and C47 reduced to 4.7 µF (C1779). | Total on the USB supply: 4.7 µF + 45 × 100 nF = 9.2 µF, under the 10 µF limit. |
| 9 | F1 added: 0.75 A hold / 1.5 A trip resettable fuse (C883127) between Pico pin 40 and the +5V net. | Board nets: U1.40 and F1.1 on `VBUS`; F1.2 on `+5V`. Nothing else is on `VBUS`. |
| 10 | Three 0.6/0.3 mm vias from F1's output pad into the +5V plane. | Vias at (105.0, 128.9), (105.9, 128.9), (106.8, 128.9), all on `+5V`. |

JLC's stock of the fuse C883127 could not be read from its page; check it at order time. Any 1206 PTC rated 6 V or more, 0.75 A hold, is a drop-in substitute.

Original verdict, kept for the record: do not order rev A as it stood. The automated checks passed, but the review found four faults those checks cannot see.

## Blocking faults found (now fixed)

| # | Fault | Evidence | Fix |
|---|---|---|---|
| 1 | **All 44 LEDs are wired to the wrong pins.** The schematic uses the `LED:SK6812MINI` symbol (1 DOUT, 2 VSS, 3 DIN, 4 VDD) with the SK6812MINI-E footprint, whose pads are 1 VSS, 2 DIN, 3 VDD, 4 DOUT. | On the board, LED1 pad 1 (the GND lead) carries `LED_D2`, pad 2 (DIN lead) carries GND, pad 3 (VDD lead) carries `LED_D1`, pad 4 (DOUT lead) carries +5V. Checked against the OPSCO datasheet and the KiCad footprint. No LED would light, and 5 V would sit on every DOUT lead. | Change the pin mapping in `tools/gen_build.py` (VSS→1, DIN→2, VDD→3, DOUT→4). DIN then lands on the right-hand pad, so turn the LEDs 180° to keep the left-to-right chain. Re-route the LED nets. |
| 2 | **The Pico's USB port points into the board, not at the case opening.** | Pico pin 1 (USB end) is at x = 149.6 mm; pin 20 is at the board's left edge (x = 101.4). The case cuts its USB opening in the left wall and the BOOTSEL hole 12 mm from it (`case.ts` `UsbOpening`, `BootselAccess`). | Turn U1 by 180° (rotation 270) and re-route its 26 connections. |
| 3 | **The placement file puts the hot-swap sockets on the wrong side and in the wrong spot.** | All 44 `SW` rows in `videopad-jlcpcb-cpl.csv` say `Top` at the switch centre. The sockets sit on the bottom, and their body centre is 3.8 mm off the switch centre. | Post-process the CPL: layer `Bottom`, position = switch centre + (0.635, 3.81) mm, then confirm rotation in JLC's preview. |
| 4 | **The Pico pads have no solder paste, yet U1 is in the BOM and CPL for assembly.** | The footprint is the hand-solder variant: its SMD pads are on `B.Cu` and `B.Mask` only. `B_Paste` has 457 openings, none under U1. | Recommended: mark U1 as not fitted and hand-solder it (40 castellations, easy). This also avoids JLC's stock of only 66 and the X-ray fee. Otherwise add paste to the pads. |

## Should fix or decide

| # | Item | Detail |
|---|---|---|
| 5 | Assembly cost is higher than `ordering.md` says | The SK6812MINI-E (and the Pico 2) are "Standard PCBA only" at JLCPCB. Economic assembly is not available, and the "bottom-side only, cheapest" option still pays the Standard setup fee. |
| 6 | Surface finish is not set | `videopad-jlcpcb-order.txt` says "Surface finish: None". Choose lead-free HASL or ENIG on the order form. |
| 7 | Diode and LED rotation at JLC is unverified | SOD-123 and the LED are not in the rotation table. Check D1 (cathode towards the column side, the pad nearer the right board edge seen from the top, so the left-hand pad in a bottom-side preview) and one LED in JLC's placement preview. A wrong diode rotation kills the whole key matrix. |
| 8 | 24.6 µF sits directly on VBUS | C47 + C48 (2 × 10 µF) plus 46 × 100 nF. USB allows 10 µF at plug-in. Most hosts tolerate it; to be safe, drop C48 or fit 2.2 µF parts. |
| 9 | No fuse on the LED supply | A firmware bug could ask for 1.6 A (44 × 36 mA) from the USB port. The host port's own limit is the only protection. A 750 mA resettable fuse between pin 40 and the +5V plane would be cheap insurance while the board is being re-routed anyway. |
| 10 | Single 0.5/0.25 mm via feeds the +5V plane | From U1 pin 40. The plated pin-40 hole also touches the plane, so it works at 0.5 A; add two more vias for margin. |
| 11 | Spec over-states LED current | `spec.md` says 2.6 A at full white. This LED is the 12 mA-per-colour version: 1.6 A. The 400 mA cap still applies. |

## Minor

- LED decoupling: each 100 nF cap is 8.1 mm from its LED's VDD pad (it sits on the other side of the LED). Fine with a +5V plane; fix for free when the LEDs are turned (item 1).
- Silkscreen: fixed. `tools/silk.js` (Kelvin's silkscreen tidy, run after routing) moved every reference label off pads and solder-mask openings; DRC now reports no silkscreen warnings. `tools/upright_labels.py` then turns the LED and switch labels upright (both are mounted turned 180°, which had left their labels upside-down).
- U1 footprint differs from the library copy (1 warning). Harmless.
- `bom.md` calls C41430893 a "Kailh-style" clone: correct, it is HanElectricity CPG151101S11-16. Genuine Kailh is C5184526 if preferred.
- No fab drawing. The order form carries thickness (1.6 mm), copper (1 oz outer, 0.5 oz inner), stackup JLC04161H-7628, no impedance control. IPC class 2 (JLC default).
- Jog sensor: use an austenitic (A2/A4) stainless pin. A hardened steel dowel is magnetic and will distort the field the AS5600 reads.

## What was checked and passed

**1. Schematic and electrical**
- ERC: 0 errors, 0 warnings. Schematic and board netlists match (200 parts, 134 nets).
- Pico 2: all 26 used pins match the spec's GPIO table (rows GP2–7, columns GP8–15, I²C0 on GP16/17, LED data GP18, UART0 GP0/1). Power from VBUS (pin 40) and 3V3 OUT (pin 36). VSYS, ADC_VREF, 3V3_EN, AGND left open, which the datasheet allows.
- 74AHCT1G125 (Nexperia, SOT753): pinout 1 OE, 2 A, 3 GND, 4 Y, 5 VCC matches. OE tied low. Input threshold 2.0 V at 5 V supply, so the 3.3 V GPIO drives it. 33 Ω series resistor and 100 nF present.
- AS5600: pinout matches. Pins 1 and 2 tied to 3.3 V as the datasheet requires for 3.3 V use; 100 nF + 1 µF fitted; DIR to GND; PGO and OUT open (allowed). 4.7 kΩ pull-ups on both I²C lines.
- Key matrix: row → switch → diode anode, cathode → column on all 44 keys; 44 unique row/column positions.
- Simulation: not run. Nothing here needs it (no analog front end, no switching supply; fastest edge is the 800 kHz LED data line).

**2. Layout, DRC, DFM, DFA**
- DRC with JLCPCB 4-layer limits: 0 errors, 0 unconnected, planes refilled. Track ≥ 0.2 mm, via 0.5/0.25 mm, clearance 0.15 mm, copper to edge 0.2 mm, mask web 0.1 mm.
- Current: +5V 0.5 mm tracks into a full inner plane, GND 0.4 mm into a full inner plane and two outer pours. Ample for the 0.4 A LED budget. No part dissipates meaningful heat.
- Return paths: unbroken GND plane on layer 2 under the top signals. Bottom signals run over the +5V plane, tied to ground by 46 caps spread across the board. Acceptable at these speeds.
- Hot-swap footprint: pad and hole positions match the socket drawing (Ø3.0 holes, 2.55 × 2.5 pads, 6.35 / 2.54 mm offsets), Ø4.0 centre and Ø1.75 peg holes.
- Vias are tented. Smallest plated hole 0.25 mm; smallest slot 3.4 × 3.0 mm (LED windows).

**3. Manufacturing files**
- Gerbers and drill files re-read with an independent parser (gerbonara), not Kelvin: 11 layers recognised, outline 220.5 × 155.3 mm and closed, 44 LED windows, copper 0.2 mm inside the edge on all four layers.
- Drill count matches the design exactly: 597 plated (300 × 0.25, 248 × 0.30, 49 × 1.0) and 239 non-plated (88 × 1.75, 88 × 3.0, 46 × 4.0, 11 × 3.2, 2 × 3.05, 2 × 2.2, 2 × 1.85).
- Mask openings: 300 top, 745 bottom, equal to the pad and hole counts. Top paste has only U3, C45, C46.
- Not done: a look in JLC's own online viewer. Do it at upload.

**4. BOM and supply (LCSC / JLCPCB, 2026-12-19)**

| Part | LCSC | Identity | JLC stock |
|---|---|---|---|
| SK6812MINI-E | C5149201 | OPSCO, correct | 234,261 |
| Pico 2 | C41407547 | correct | **66** |
| AS5600-ASOT | C55240803 | correct (now sold under Infineon) | 2,480 |
| 74AHCT1G125GV | C12494 | Nexperia, correct | 2,088 |
| Hot-swap socket | C41430893 | HanElectricity CPG151101S11-16 | 114,736 |
| 1N4148W | C81598 | correct | 3.0 M |
| 100 nF / 1 µF / 10 µF / 33 Ω / 4.7 kΩ | C14663 / C15849 / C15850 / C23140 / C23162 | all correct | > 4 M each |

## Limits of this review

- Rotations in JLC's own part library can only be confirmed in their placement preview.
- Nothing has been built or powered, so the bring-up plan still applies.
