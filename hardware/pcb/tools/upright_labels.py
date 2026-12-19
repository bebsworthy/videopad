#!/usr/bin/env python3
"""Turn LED reference labels upright. Run after tools/silk.js.

The LEDs sit rotated 180 degrees, so their labels come out upside-down.
A label is centred on its anchor, so turning it in place moves nothing.

  python3 tools/upright_labels.py videopad.kicad_pcb
"""
import re
import sys

path = sys.argv[1]
src = open(path).read()
pat = re.compile(r'(\(property "Reference" "LED\d+"\s+\(at \S+ \S+) 180\)')
out, n = pat.subn(r"\1)", src)
open(path, "w").write(out)
print(f"{n} LED labels turned upright")
