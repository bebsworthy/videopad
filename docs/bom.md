# VideoPad — Bill of Materials

Board to order: **v2, 2 layers**, 220.5 × 155.3 mm, 1.6 mm. Fab files: `hardware/v2-2layers/pcb/fab/jlcpcb/`. Source: `hardware/v2-2layers/pcb/`.
The 4-layer v1 (`hardware/v1-4layers/pcb/`) takes the same parts; its ground pads have had thermal relief since 2026-12-25 (see `pcb-verification.md`).
Case, for both boards: `hardware/v1-4layers/case/` (STEP / 3MF / SolidCraft `.scd`, generated from `case.ts`).

LCSC stock below was checked on 2026-12-18. Re-check it on the day you order.

## 1. On-board parts (JLCPCB assembly, LCSC numbers)

| Ref | Qty | Part | Package | LCSC | JLC class | Side |
|---|---|---|---|---|---|---|
| U1 | 1 | Raspberry Pi Pico 2 (RP2350) | module, castellated | **hand-soldered**, not in the JLC files (C41407547 if bought from LCSC) | — | bottom |
| U2 | 1 | 74AHCT1G125 (3.3→5 V LED data buffer) | SOT-23-5 | C12494 | extended | bottom |
| U3 | 1 | AS5600-ASOT magnetic angle sensor (jog wheel) | SOIC-8 | C55240803 | extended | **top** |
| LED1–44 | 44 | SK6812MINI-E RGB, reverse mount | 3.2×2.8 | C5149201 | extended | bottom |
| D1–44 | 44 | 1N4148W | SOD-123 | C81598 | basic | bottom |
| SW1–44 (sockets) | 44 | MX hot-swap socket, HanElectricity CPG151101S11-16 (Kailh-compatible) | SMD | C41430893 | extended | bottom |
| C1–44, C45, C49 | 46 | 100 nF X7R | 0603 | C14663 | basic | bottom (C45 top) |
| C46 | 1 | 1 µF | 0603 | C15849 | basic | top |
| C47 | 1 | 4.7 µF 25 V X5R (Samsung CL21A475KAQNNNE) | 0805 | C1779 | basic | bottom |
| F1 | 1 | Resettable fuse 0.75 A hold / 1.5 A trip, 6 V (BHFUSE BSMD1206-075-6V) | 1206 | C883127 | extended | bottom |
| R1 | 1 | 33 Ω | 0603 | C23140 | basic | bottom |
| R2, R3 | 2 | 4.7 kΩ (I²C pull-ups) | 0603 | C23162 | basic | bottom |
| J2 | 1 | 1×3 2.54 mm header (UART debug) | THT | DNP (optional) | — | — |
| J3 | 1 | 1×6 2.54 mm header (expansion) | THT | DNP (optional) | — | — |
| H1–11 | 11 | M3 mounting holes (NPTH) | — | — | — | — |

Assembly options:
JLC assembly must be the **Standard** type: the LEDs are not offered on Economic.
- **Cheapest: bottom-side assembly only.** Mark U3, C45 and C46 as DNP, then hand-solder them (SOIC-8 + two 0603 parts). Order them from LCSC with the board.
- **Simplest: two-sided assembly.** JLC fits everything; it costs more (a second side setup).

The genuine Kailh socket (C2803348) is out of stock; the clone has the same footprint. The AS5600-ASOM (C79815) is out of stock; ASOT is the same chip and pinout.

### LCSC order (bottom-only assembly of 2 boards, plus parts for the 3 bare boards)

One LCSC order, chosen on 2026-12-19. It covers the parts JLC does not fit on the 2 assembled boards (Pico 2, U3, C45, C46) and a full hand-solder set for the 3 spare boards, with spares. Only 2 Pico 2 are ordered: add one per spare board actually built.

| Part | LCSC | Needed | Order |
|---|---|---|---|
| Raspberry Pi Pico 2 (U1) | C41407547 | 2 | 2 |
| AS5600-ASOT (U3) | C55240803 | 5 | 6 |
| 74AHCT1G125 (U2) | C12494 | 3 | 5 |
| SK6812MINI-E LED | C5149201 | 132 | 150 |
| Hot-swap socket | C41430893 | 132 | 140 |
| 1N4148W diode | C81598 | 132 | 150 |
| 100 nF 0603 capacitor | C14663 | 140 | 200 |
| 1 µF 0603 capacitor | C15849 | 5 | 20 |
| 4.7 µF 0805 capacitor | C1779 | 3 | 10 |
| 4.7 kΩ 0603 resistor | C23162 | 6 | 20 |
| 33 Ω 0603 resistor | C23140 | 3 | 10 |
| 0.75 A fuse, 1206 | C883127 | 3 | 5 |

About $43 before shipping and VAT, estimated from the unit prices in the JLCPCB quote. LCSC's own prices and minimum order quantities were not checked. Keep the LEDs in their sealed bag until use (moisture-sensitive).

## 2. Off-board parts

| Item | Qty | Spec | Notes / where |
|---|---|---|---|
| MX switches | 44 (+2 spare) | 5-pin or 3-pin MX, **transparent / SMD-friendly housing** for the under-key RGB | e.g. Gateron Milky/Clear, Akko, Outemu. Amazon.fr, keyboard shops in FR/EU |
| Keycaps 1u | 38 | MX stem, shine-through or translucent, DSA/XDA profile | blanks + legend stickers, or relegendable caps |
| Keycap 1.25u | 1 | FN | |
| Keycaps 1.5u | 4 | IN, OUT, SOURCE, TIMELINE | |
| Keycap 2.75u | 1 | STOP/PLAY | |
| Stabilizer 2.75u | 1 | **PCB-mount** MX stab (screw-in or clip-in), 2u wire (23.876 mm spacing; 2.75u keys use the 2u size) | Durock/Everglide/Cherry PCB-mount. **Not plate-mount:** the plate cut-outs are 7.2 × 16.5 mm, too large for it to clip into. If screw-in, use the insulating washers: a track runs 2.3 mm from one hole centre |
| Bearings | 2 | MR126ZZ, 6 × 12 × 4 mm | Amazon.fr packs of 10 |
| Shaft | 1 | Ø6 × 18 mm dowel pin, **austenitic stainless A2 or A4** (ISO 2338). Not hardened steel: it is magnetic and disturbs the AS5600. Tolerance h8 slides into the bearings; m6 must be pressed in | Amazon.fr, Würth, Bossard |
| Magnet | 1 | Ø6 × 2 mm **diametrically magnetised** NdFeB (design size Ø6 × 2.5; Ø6 × 3 leaves no clearance to U3) | **Ordered 2026-12-19:** AliExpress pack of 10, "6X2MM", sold as radial magnets for AS5600 encoders. Glue it flush with the pocket opening (the pocket is 2.75 mm deep), centred |
| Heat-set inserts | 11 | M3, **OD 4.4–4.6 mm, 4–5 mm long** | for the Ø4.0 × 6 mm holes. OD 4.0 has no grip; 5.7 mm long leaves almost no room for displaced plastic |
| Screws | 11 | M3 × 10 mm socket head cap (DIN 912) or button head; head under 6.5 mm wide, **not countersunk** | the tray has flat Ø6.5 mm counterbores |
| Knob weight | 5 | M16 large washers, DIN 9021 / ISO 7093 (17 × 50 × 3 mm), A2 stainless preferred | Stack is 15 mm in a 17.2 mm cavity; a 6th does not fit. ID under 17 mm hits the bearing boss. The knob hub centres the first washer; line the others up with it, glue, and check that the knob turns without rubbing |
| Rubber feet | 4 | Ø10 mm self-adhesive | |
| USB cable | 1 | micro-USB to USB-C/A, **slim overmold ≤ 11 × 8 mm** | the Pico 2 uses micro-USB |

## 3. Printed parts (`hardware/v1-4layers/case/videopad_case.3mf`)

| Part | Size | Notes |
|---|---|---|
| TopShell | 227.5 × 162.3 × 21.6 mm | integrated 1.5 mm switch plate, bearing boss, jog dish |
| Tray | 227.5 × 162.3 × 22.7 mm (10 mm front, 24 mm back, 5° tilt) | 11 standoffs (Ø10), USB and BOOTSEL openings |
| Knob | Ø58 × 21.2 mm | weight cavity Ø50.6 × 17.2 mm for 5 washers, finger dimple |
| MagnetCap | Ø9.6 × 7.1 mm | holds the magnet 0.75 mm above the AS5600 |

Material: **MJF PA12, dyed black** (Sculpteo in Villejuif, or JLC3DP). For a softer look, add vapour smoothing (Sculpteo "Glossy" or JLC "Vapor Smoothing"). Bearing and shaft bores are sized for MJF press fits: Ø12.0 bore for the bearings, Ø5.95 for the shaft. Check the fit on the first print.
