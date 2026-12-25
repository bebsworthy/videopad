"""v2: thermal relief on the ground pads. Run once, after every other routing step, then refill and check.
usage: thermal_relief.py videopad.kicad_pcb
Both ground pours joined their pads with solid copper (connect_pads yes). A GND pad then loses its heat into the pour: hard
to hand-solder (Pico 2, U3, C45, C46) and a tombstoning risk for the 0603 capacitors at reflow. This sets thermal relief
(0.25 mm gap, 0.35 mm spokes) on the two board pours and adds short 0.35 mm GND tracks as extra spokes where the
surrounding tracks leave a pad fewer than two. It also removes one stitching via whose pour pieces no longer reach a pad.
"""
import re, sys, uuid

GAP, SPOKE = 0.25, 0.35
SPOKES = [                                  # pad, layer, start (inside the pad), end (in the pour)
    ("C11.2", "B.Cu", (138.875, 150.2), (139.9, 149.3)),
    ("C14.2", "B.Cu", (206.025, 150.2), (205.2, 149.0)),
    ("C14.2", "B.Cu", (206.025, 150.2), (204.8, 149.2)),
    ("C47.2", "B.Cu", (182.15, 104.5), (183.1, 105.5)),
    ("J2.3", "F.Cu", (196.18, 114.0), (195.75, 112.75)),
    ("U1.28", "F.Cu", (132.45, 122.89), (131.25, 122.89)),
    ("U1.38", "F.Cu", (107.05, 122.89), (107.4, 121.5)),
    ("U1.23", "B.Cu", (145.15, 122.7), (143.95, 122.7)),
]
DEAD_VIAS = [(155.239, 220.375)]

pcb = sys.argv[1]
s = open(pcb).read()
pour = re.compile(r'(\n\t\(zone(?:(?!\n\t\)).)*?\n\t\t)\(connect_pads yes(\s*\(clearance [\d.]+\)\s*\)(?:(?!\n\t\)).)*?\(thermal_gap )[\d.]+(\)\s*\(thermal_bridge_width )[\d.]+', re.S)
s, n = pour.subn(lambda m: "%s(connect_pads%s%g%s%g" % (m[1], m[2], GAP, m[3], SPOKE), s)
if n != 2: sys.exit("expected 2 solid ground pours, found %d (already converted?): nothing written" % n)
for x, y in DEAD_VIAS:
    s, k = re.subn(r'\t\(via\n\t\t\(at %s %s\)\n(?:(?!\n\t\)).)*\n\t\)\n' % (re.escape("%g" % x), re.escape("%g" % y)), "", s, flags=re.S)
    if k != 1: sys.exit("via at %g,%g not found: nothing written" % (x, y))
txt = "".join('\t(segment\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(width %g)\n\t\t(layer "%s")\n\t\t(net "GND")\n\t\t(uuid "%s")\n\t)\n'
              % (*a, *b, SPOKE, l, uuid.uuid5(uuid.NAMESPACE_DNS, "videopad-v2-spoke-%s-%g-%g" % (p, *b))) for p, l, a, b in SPOKES)
i = s.find("\n\t(zone") + 1
open(pcb, "w").write(s[:i] + txt + s[i:])
print("pours set to thermal relief: %d, spoke tracks added: %d, vias removed: %d" % (n, len(SPOKES), len(DEAD_VIAS)))
