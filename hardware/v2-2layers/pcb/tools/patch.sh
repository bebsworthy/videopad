#!/bin/sh
# v2: the hand fixes after tools/route2.js + tools/stitch.sh, in order. Run from hardware/v2-2layers/pcb.
B=videopad.kicad_pcb
set -e
# main 5 V feed: fuse F1 pad 2 -> C1 pad 1 (next to LED1); 0.5 mm does not fit past the LED1 window, 0.4 mm does
python3 tools/patch_route.py $B +5V '105.9,127.2,B' '119.83,132.7,B' width=0.4 margin=22
# K1 used an inner layer in v1: lift the ROW0 track in its way, lay K1, lay ROW0 again around it
python3 tools/rip.py $B B 110.69,122.81 110.69,138.598
python3 tools/patch_route.py $B /K1 '107.075,133.025,*' '111.625,133.025,*'
python3 tools/patch_route.py $B /ROW0 '110.69,122.81,B' '110.69,138.598,B' margin=12
