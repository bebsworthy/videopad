#!/usr/bin/env python3
"""List the PCB's parts as simple boxes for the SolidCraft assembly.

Reads the board file and prints JSON: [name, cx, cy, size_x, size_y, z_bottom, height] in the case frame
(X = layout x, Y = -layout y, Z = 0 at the PCB top; the board is 1.6 mm thick).

  python3 pcb_parts.py ../../pcb/videopad.kicad_pcb > pcb_parts.json
"""
import json, math, re, sys

OX, OY, T = 114.525, 135.525, 1.6
# footprint-name fragment -> (size along footprint x, along y, height), nominal package sizes incl. leads
SIZES = {
    "C_0603": (1.6, 0.8, 0.8), "R_0603": (1.6, 0.8, 0.5), "C_0805": (2.0, 1.25, 1.25),
    "Fuse_1206": (3.2, 1.6, 1.0), "D_SOD-123": (3.7, 1.6, 1.15),
    "SOT-23-5": (2.8, 2.9, 1.1), "SOIC-8": (6.0, 4.9, 1.75),
}
src = open(sys.argv[1]).read()
out = []
for m in re.finditer(r'\(footprint "([^"]+)"\s+\(layer "([^"]+)"\)\s+\(uuid "[^"]+"\)\s+\(at ([^)]+)\)'
                     r'(?:.|\n)*?\(property "Reference" "([^"]+)"', src):
    fp, layer, at, ref = m.group(1), m.group(2), m.group(3).split(), m.group(4)
    kx, ky = float(at[0]), float(at[1]); rot = float(at[2]) if len(at) > 2 else 0.0
    x, y = kx - OX, OY - ky
    quarter = round(rot / 90) % 2 == 1
    top = layer == "F.Cu"
    def box(name, cx, cy, sx, sy, h, z0=None):
        if z0 is None: z0 = 0.0 if top else -T - h
        out.append([name, round(cx, 4), round(cy, 4), sx, sy, round(z0, 4), h])
    if ref.startswith("SW"):
        # Kailh hot-swap socket under the board, on the pin side of the switch (footprints are turned 180 deg)
        s = -1 if round(rot / 90) % 4 == 2 else 1
        box("Socket_" + ref, x - s * 0.635, y + s * 3.81, 11.0, 6.0, 1.85, -T - 1.85)
    elif ref.startswith("LED"):
        # reverse-mount LED: soldered underneath, body up inside the board cut-out
        box(ref, x, y, 2.8 if quarter else 3.2, 3.2 if quarter else 2.8, 1.78, -T - 1.0)
    elif ref == "U1":
        # Pico 2 under the board, long side along X, USB at the left end
        box("Pico2", x, y, 51.0, 21.0, 1.0, -T - 1.0)
        box("Pico2_USB", x - 25.5 + 1.5, y, 5.6, 7.5, 2.6, -T - 1.0 - 2.6)
    else:
        for key, (sx, sy, h) in SIZES.items():
            if key in fp:
                box(ref, x, y, sy if quarter else sx, sx if quarter else sy, h)
                break
json.dump(out, sys.stdout)
