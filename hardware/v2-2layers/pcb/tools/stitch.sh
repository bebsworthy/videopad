#!/bin/sh
# v2: stitch the two ground pours together. Run from hardware/v2-2layers/pcb:  sh tools/stitch.sh
# 1 fill both pours keeping unconnected pieces, 2 add vias where pieces overlap, 3 fill again dropping what is still unconnected.
KC=${KICAD_CLI:-/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}
B=videopad.kicad_pcb
perl -pi -e 's/^\t\t\t\(island_removal_mode 0\)/\t\t\t(island_removal_mode 1)/' $B   # board pours only (3 tabs), not footprint keepouts
"$KC" pcb drc $B --refill-zones --save-board --severity-error -o /tmp/videopad-stitch-drc.rpt >/dev/null 2>&1
python3 tools/stitch_gnd.py $B ${1:-2}
perl -pi -e 's/^\t\t\t\(island_removal_mode 1\)/\t\t\t(island_removal_mode 0)/' $B
"$KC" pcb drc $B --refill-zones --save-board --severity-error -o /tmp/videopad-stitch-drc.rpt >/dev/null 2>&1
