# VideoPad — Ordering guide (rev A)

After every `kelvin pcb fab` export, run `python3 hardware/v1-4layers/pcb/tools/fix_fab.py hardware/v1-4layers/pcb/fab/jlcpcb hardware/v1-4layers/pcb/fab/pcbway`. It moves the hot-swap sockets to the bottom side in the placement files. The files in the repo already have it applied.

## PCB and assembly: JLCPCB (ships to France with DHL/FedEx; import VAT is charged at checkout)

1. Upload `hardware/v1-4layers/pcb/fab/jlcpcb/videopad-jlcpcb-gerbers.zip`.
   - **4 layers** (stackup JLC04161H-7628: In1 = GND plane, In2 = +5 V plane), 1.6 mm, 220.5 × 155.3 mm.
   - Min track/space 0.2/0.15 mm, smallest via 0.5/0.3 mm. On the form choose "Min via hole size/diameter: 0.3mm/(0.4/0.45mm)"; the 0.25 mm option adds about $42 (surcharge, forced Kelvin test and TG155 material).
   - Surface finish: **ENIG**, as the order notes now say (lead-free HASL also works and costs less). Any mask colour; black or white looks best with RGB.
2. Turn on **PCB Assembly**, type **Standard** (the SK6812MINI-E LEDs are not available on Economic):
   - Assembly side, two options. Prices are the JLCONE quote of 2026-12-19 for the 2-layer board (`hardware/v2-2layers`), 5 boards with 2 assembled, lead-free HASL, before shipping and VAT:

     | Option | Total | JLC fits | Left to hand-solder |
     |---|---|---|---|
     | **Bottom Side** | $87.39 | everything on the bottom (9 parts) | Pico 2, U3 (AS5600, SOIC-8), C45 (100 nF 0603), C46 (1 µF 0603) |
     | **Both Sides** | $128.68 | bottom plus U3, C45, C46 (11 parts) | Pico 2 only |

     The $41 difference is a second setup fee ($25.75) and a second stencil ($8.27), plus the U3 part and its feeder fee. With Bottom Side the form warns that the files hold parts on both sides; answer "Assemble Bottom side only". U3, C45 and C46 sit on the top side beside the jog wheel; U3 pin 1 goes at the silkscreen triangle. Buy them separately (see `bom.md` §1).
   - In the parts list, the LED, socket and U2 lines arrive unticked with a warning (footprint name differs from JLC's; many lines match one part). Both warnings are harmless: tick the lines. With Both Sides, check that U3 is in the list (last row).
   - When saving, JLC asks for **baking** of the SK6812MINI-E LEDs (moisture-sensitive, about $8). Accept it.
   - Upload `videopad-jlcpcb-bom.csv` and `videopad-jlcpcb-cpl.csv` from the same folder (LCSC numbers included).
   - **The Pico 2 (U1) and the headers J2/J3 are not in these files.** Buy a Pico 2 separately and hand-solder it to the bottom side, USB socket at the board's left edge.
   - Check the placement preview before paying. These cannot be verified offline:
     - hot-swap sockets SW1–SW44: on the bottom, body over the two large holes of each key;
     - diodes D1–D44: cathode bar on the **left-hand pad in the bottom-side preview** (the right-hand pad seen from the top of the board);
     - LEDs: the chamfered corner at the GND pad (pad 1);
     - U2 and U3 pin 1.
3. Order 5 boards; assembly can be 2 boards, the minimum.
4. **Not orderable from JLC:** switches, keycaps, stabilizer, bearings, pin, magnet, screws (see `bom.md` §2).

**PCBWay alternative:** the files are in `hardware/v1-4layers/pcb/fab/pcbway/`. PCBWay sources parts itself, and its quote takes about 1–2 days. Its preflight passes; vias have a 0.125 mm annular ring (PCBWay minimum 0.1016 mm).

## Case: MJF PA12

- **Sculpteo** (Villejuif, FR): upload `hardware/v1-4layers/case/videopad_case.3mf` (4 parts). Material "PA12 (MJF)", finish "Black dyed" or "Vapor smoothed black". Expect about 5–7 working days plus shipping inside France.
- **JLC3DP**: same file, "MJF PA12-HP Nylon", black dyeing. It can ship in the same box as the PCBs.

## Timeline from today (2026-12-18)

| Step | Typical time |
|---|---|
| JLC PCB + assembly | 4–6 working days |
| DHL China → France | 3–5 working days (holiday season: more) |
| Sculpteo MJF | 5–7 working days |
| Firmware (M0–M2) | not started |

A finished, working unit for **25 December is not realistic.** Practical options:
- Give a "gift card" version on the day: the case render and a printed layout, with the device to follow in January.
- Order everything now, so that only the build and firmware remain afterwards.
