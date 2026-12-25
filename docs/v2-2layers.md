# v2: the board on 2 layers

An experiment to cut the PCB price. `hardware/v1-4layers/` is the verified 4-layer design and is unchanged.
`hardware/v2-2layers/pcb/` is the same schematic, the same part positions and the same outline on 2 copper layers.
The case is not copied: it fits both (see `hardware/v1-4layers/case/`).

## Result (2026-12-19)

| Check | v2 result |
|---|---|
| Real KiCad 10.0.9 DRC, project rules | 0 errors, 0 open connections, schematic parity clean, 1 known warning (U1 library copy) |
| `tools/verify.sh` (ERC, strict DRC, Gerber compare, drill, BOM/CPL, netlist logic) | exit 0, 35 pass, netlist checks 18/18 |
| `kelvin pcb fab --preset jlcpcb` | no failed row |
| `kelvin pcb fab --preset pcbway` | fails on via ring (0.1 mm under their 0.1016 mm), same as v1 |
| 5 V drop, fuse to LED, at the 0.4 A firmware cap | worst 69 mV (LED22), median 51 mV |
| 5 V drop at the fuse's 0.75 A hold current | worst 130 mV |
| Ground | one connected net: two pours tied by 320 vias and 6 short tracks |
| Ground pads | thermal relief on all 112 (0.25 mm gap, 0.35 mm spokes), added 2026-12-25 |

JLCPCB price seen in the JLCONE app for 5 bare boards: 2 layers $20.50, 4 layers $46.20.

## What changed from v1

- The two inner planes are gone. Ground is a pour on both sides. 5 V is routed as 0.5 mm tracks
  (0.4 mm for the feed from the fuse to LED1, 57 mm long, because 0.5 mm does not fit past the LED1 window).
- Signals that used an inner layer in v1 (K1, K4, parts of ROW3 and ROW5) now run on the outer layers.
  K1 and K4 cross the row/column bundle on the left edge; ROW0 and COL0 were re-laid around them.
- Ground pads join the pours through thermal spokes. v1 had the same fault (solid copper) and was fixed the same
  way on 2026-12-25: see the update in `pcb-verification.md`.
- 696 vias (v1: 529), all 0.5/0.3 mm. Smallest hole-to-hole distance 0.35 mm.
- Parts, BOM and placement file are the same as v1.

## Weaker than v1

- Ground is not a solid plane. The pour under the left key block reaches the rest through two 0.3 mm tracks
  and the Pico-side patch through one. The estimated ground rise is about 2 mV at 0.4 A, so current is not the issue, but it gives less shielding and a
  worse return path than v1. The LED data line is slow enough (800 kHz) that it should work; it is not measured.
- The tracks laid by `patch_route.py` are made of many short steps. It is cosmetic.
- The full verification was repeated for v2: `docs/v2-verification.md`. It found and fixed 13 ground vias placed in
  solder pads.

## How it was built

Run from `hardware/v2-2layers/pcb`, on a copy of the v1 board:

1. `python3 tools/to_2layers.py videopad.kicad_pcb` removes the planes, inner tracks and power stubs and sets 2 layers.
2. `python3 tools/kmcp.py videopad.kicad_pro CALLS.json` with `tools/route2.js`: Kelvin routes 5 V and pours ground.
   Kelvin will not save a board with open connections, so the result is taken from its autosave
   `.history/videopad.kicad_pcb`. Set the pour clearance to 0.2 mm.
3. `sh tools/stitch.sh` ties the pieces of the two pours together with vias (`stitch_gnd.py`).
4. `sh tools/patch.sh` lays the 5 V feed, K1 and ROW0 with `patch_route.py`, a small grid router written for this.
5. `sh tools/stitch.sh`, then `sh tools/bridge.sh` for the ground pieces vias cannot reach.
6. `sh tools/patch_k4.sh` lays K4 and re-lays COL0 and ROW0.
7. `python3 tools/thermal_relief.py videopad.kicad_pcb` gives the ground pads thermal relief and adds 8 short spoke tracks
   where the surrounding tracks leave a pad fewer than two spokes. Run it once.
8. Refill and check: `kicad-cli pcb drc videopad.kicad_pcb --schematic-parity --severity-all --refill-zones --save-board`.
9. `kelvin pcb fab videopad.kicad_pcb --preset jlcpcb --no-refill` (same for `pcbway`; without `--no-refill` Kelvin's own
   refill moves one point by 1 nm and `verify.sh` reports a difference), `python3 tools/fix_fab.py fab/jlcpcb fab/pcbway`,
   `bash tools/verify.sh`, `python3 tools/vdrop.py videopad.kicad_pcb`, `python3 tools/gnd_drop.py videopad.kicad_pcb`,
   `sh tools/export_images.sh`.

The sequence was run once by hand. The scripts record each step, but a rerun from step 1 is not tested end to end:
the coordinates in `patch.sh`, `bridge.sh` and `patch_k4.sh` depend on what the router did in step 2.

## Ordering v2

Upload `hardware/v2-2layers/pcb/fab/jlcpcb/videopad-jlcpcb-gerbers.zip`. Layers 2, thickness 1.6 mm,
via option "0.3mm/(0.4/0.45mm)", vias tented (not plugged). BOM and CPL are in the same folder.
The board file still says ENIG; choose the finish in the order form.
