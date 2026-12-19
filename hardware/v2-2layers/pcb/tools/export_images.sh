#!/bin/sh
# Export flat pictures of the board traces/layout (both sides) and the schematic into images/.
# Run from hardware/v2-2layers/pcb:  sh tools/export_images.sh      (takes a few seconds)
K=${KELVIN:-/Users/boyd/kelvin-build/target/debug/kelvin}
mkdir -p images
OPTS="--mode-single --fit-page-to-board --exclude-drawing-sheet --check-zones"
"$K" pcb export svg videopad.kicad_pcb $OPTS -l F.Cu,F.SilkS,Edge.Cuts -o images/pcb-top.svg || exit 1
"$K" pcb export svg videopad.kicad_pcb $OPTS --mirror -l B.Cu,B.SilkS,Edge.Cuts -o images/pcb-bottom.svg || exit 1
"$K" sch export svg videopad.kicad_sch --exclude-drawing-sheet -o images || exit 1
mv images/videopad.svg images/schematic.svg
rm -rf .history
ls -l images
