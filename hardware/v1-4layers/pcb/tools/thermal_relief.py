"""v1: thermal relief on the ground pads. Run once, after every other routing step, then refill and check.
usage: thermal_relief.py videopad.kicad_pcb
All four planes and pours joined their pads with solid copper (connect_pads yes). A GND pad then loses its heat into the
copper: hard to hand-solder (Pico 2, J2, J3, U3, C45, C46) and a tombstoning risk for the 0603 capacitors at reflow. This
sets thermal relief (0.25 mm gap, 0.35 mm spokes) on the GND pours (F.Cu, B.Cu), the GND plane (In1.Cu) and the +5V plane
(In2.Cu; no +5V pad reaches it directly today, only vias do, so there it is a safeguard). It also adds short 0.35 mm GND
tracks as extra spokes where the surrounding tracks leave a pad only one spoke into the pour.
"""
import re, sys, uuid

GAP, SPOKE = 0.25, 0.35
ZONES = ["+5V In2.Cu", "GND B.Cu", "GND F.Cu", "GND In1.Cu"]
SPOKES = [                                  # pad, layer, start (inside the pad), end (in the pour)
    ("C5.2", "B.Cu", (206.342, 131.0), (206.84, 130.51)),
    ("C7.2", "B.Cu", (243.808, 131.15), (243.24, 131.72)),
    ("C8.2", "B.Cu", (278.254, 131.0), (278.75, 130.51)),
    ("C15.2", "B.Cu", (224.758, 150.35), (224.06, 150.35)),
    ("C16.2", "B.Cu", (244.442, 150.05), (244.94, 149.56)),
    ("C23.2", "B.Cu", (206.025, 179.4), (207.09, 179.68)),
    ("C27.2", "B.Cu", (139.192, 198.15), (139.69, 197.66)),
    ("C36.2", "B.Cu", (187.292, 217.2), (187.79, 216.71)),
    ("C38.2", "B.Cu", (225.392, 217.5), (226.09, 217.5)),
    ("C42.2", "B.Cu", (158.242, 236.25), (158.74, 235.76)),
    ("LED8.1", "B.Cu", (269.462, 129.558), (269.46, 128.76)),
    ("LED9.1", "B.Cu", (298.038, 129.558), (298.04, 128.76)),
    ("J2.3", "F.Cu", (195.897, 114.565), (196.85, 115.12)),
    ("J3.2", "B.Cu", (205.923, 114.565), (205.92, 115.27)),
    ("U1.38", "F.Cu", (107.05, 122.2), (107.6, 121.65)),
]

pcb = sys.argv[1]
s = open(pcb, encoding="utf-8").read()
pour = re.compile(r'(\n\t\(zone(?:(?!\n\t\)).)*?\n\t\t)\(connect_pads yes(\s*\(clearance [\d.]+\)\s*\)(?:(?!\n\t\)).)*?\(thermal_gap )[\d.]+(\)\s*\(thermal_bridge_width )[\d.]+', re.S)
found = sorted("%s %s" % re.search(r'\(net "([^"]+)"\)\s*\(layer "([^"]+)"\)', m[1]).groups() for m in pour.finditer(s))
if found != ZONES: sys.exit("expected solid zones %s, found %s (already converted?): nothing written" % (ZONES, found))
s = pour.sub(lambda m: "%s(connect_pads%s%g%s%g" % (m[1], m[2], GAP, m[3], SPOKE), s)
txt = "".join('\t(segment\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(width %g)\n\t\t(layer "%s")\n\t\t(net "GND")\n\t\t(uuid "%s")\n\t)\n'
              % (*a, *b, SPOKE, l, uuid.uuid5(uuid.NAMESPACE_DNS, "videopad-v1-spoke-%s-%g-%g" % (p, *b))) for p, l, a, b in SPOKES)
i = s.find("\n\t(zone") + 1
open(pcb, "w", encoding="utf-8").write(s[:i] + txt + s[i:])
print("zones set to thermal relief: %d, spoke tracks added: %d" % (len(found), len(SPOKES)))
