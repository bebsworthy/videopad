#!/bin/sh
# v2: last hand fix, after tools/bridge.sh. K4 used an inner layer in v1 to cross the row/column bundle on the left edge.
# Lift the two back-side tracks of the bundle (COL0, ROW0), lay K4, then lay COL0 and ROW0 again around it.
B=videopad.kicad_pcb
set -e
python3 tools/rip.py $B B 107.125,136.075 107.125,197.825
python3 tools/rip.py $B B 108.683,140.605 108.683,153.555
python3 tools/patch_route.py $B /K4 '106.175,153.075,*' '115.075,157.775,*' margin=14
python3 tools/patch_route.py $B /COL0 '107.125,136.075,B' '107.125,197.825,B' margin=8
python3 tools/patch_route.py $B /ROW0 '108.683,140.605,B' '108.683,153.555,B' margin=8
# vias left over from v1's inner-layer hops, now used on one side only
python3 tools/rm_via.py $B 106.175,153.075 175.36,187.16 111.625,133.025 107.075,133.025
