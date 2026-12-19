# VideoPad — Ordering guide (rev A)

## PCB and assembly: JLCPCB (ships to France with DHL/FedEx; import VAT is charged at checkout)

1. Upload `hardware/pcb/fab/jlcpcb/videopad-jlcpcb-gerbers.zip`.
   - **4 layers** (stackup JLC04161H-7628: In1 = GND plane, In2 = +5 V plane), 1.6 mm, 220.5 × 155.3 mm.
   - Min track/space 0.2/0.15 mm, smallest via 0.5/0.25 mm: standard JLC capability, no extra fee.
   - Choose ENIG (or HASL lead-free) and any mask colour; black or white looks best with RGB.
2. Turn on **PCB Assembly**:
   - Assembly side: Bottom, or Both if JLC should also fit U3/C45/C46 (see `bom.md` §1).
   - Upload `videopad-jlcpcb-bom.csv` and `videopad-jlcpcb-cpl.csv` from the same folder (LCSC numbers included; J2/J3 are DNP).
   - Check the placement preview for every polarized part: LED pin 1, diodes (SOD-123 rotation is not in Kelvin's table, so check D1–D44), U1–U3.
3. Order 5 boards; assembly can be 2 boards, the minimum.
4. **Not orderable from JLC:** switches, keycaps, stabilizer, bearings, pin, magnet, screws (see `bom.md` §2).

**PCBWay alternative:** the files are in `hardware/pcb/fab/pcbway/`. PCBWay sources parts itself, and its quote takes about 1–2 days. Its preflight passes; vias have a 0.125 mm annular ring (PCBWay minimum 0.1016 mm).

## Case: MJF PA12

- **Sculpteo** (Villejuif, FR): upload `hardware/case/videopad_case.3mf` (4 parts). Material "PA12 (MJF)", finish "Black dyed" or "Vapor smoothed black". Expect about 5–7 working days plus shipping inside France.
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
