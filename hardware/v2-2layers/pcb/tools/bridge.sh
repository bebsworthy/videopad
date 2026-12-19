#!/bin/sh
# v2: after tools/patch.sh and tools/stitch.sh. Ground tracks that tie the pour regions the signal tracks cut off
# (the left key block and a patch under the Pico) to the main ground. End points are existing stitching vias.
B=videopad.kicad_pcb
python3 tools/patch_route.py $B GND '149.911,137.51,*' '147.03,137.947,*' width=0.3
python3 tools/patch_route.py $B GND '169.776,127.166,*' '167.21,123.951,*' width=0.3
python3 tools/patch_route.py $B GND '115.02,119.91,*' '111.141,118.227,*' width=0.3 margin=8
# capacitor ground pads (C23, C13, C24) whose pour piece has no room for a stitching via clear of the pads
python3 tools/patch_route.py $B GND '206.025,179.25,B' '208.679,178.945,*' width=0.3 margin=6
python3 tools/patch_route.py $B GND '186.975,150.2,B' '190.484,149.776,*' width=0.3 margin=6
python3 tools/patch_route.py $B GND '225.075,179.25,B' '223.017,180.546,*' width=0.3 margin=6
# two stitching vias whose pour piece disappeared
python3 tools/rm_via.py $B 117.76,125.85 122.96,125.85
