"""v2: join the pieces of the ground pours with stitching vias.
usage: stitch_gnd.py videopad.kicad_pcb [max_per_island]
On two layers the tracks cut each ground pour into pieces. For every filled piece of the B.Cu pour this adds up to
`max_per_island` GND vias (0.5/0.3 mm) at points where the piece overlaps copper of the F.Cu pour, and the same from the
small F.Cu pieces down to B.Cu. A point is used only if a 0.45 mm circle around it lies inside both pours, so the via
keeps 0.2 mm from other copper. Before running it, fill the pours with island removal off (island_removal_mode 1), otherwise front copper that no
ground pad touches yet is missing and nothing overlaps; tools/stitch.sh does the whole cycle.
"""
import math, re, sys, uuid

pcb = sys.argv[1]; per = int(sys.argv[2]) if len(sys.argv) > 2 else 2
s = open(pcb).read()
R, STEP, APART, BIN = 0.45, 0.4, 4.0, 0.5

class Poly:
    def __init__(self, pts):
        self.pts = pts
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        self.bb = (min(xs), min(ys), max(xs), max(ys))
        self.rows = {}
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            if a[1] == b[1]: continue
            lo, hi = sorted((a[1], b[1]))
            for k in range(int(lo // BIN), int(hi // BIN) + 1): self.rows.setdefault(k, []).append((a, b))
        self.area = abs(sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))) / 2
    def has(self, x, y):
        if not (self.bb[0] <= x <= self.bb[2] and self.bb[1] <= y <= self.bb[3]): return False
        c = False
        for (x1, y1), (x2, y2) in self.rows.get(int(y // BIN), ()):
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): c = not c
        return c
    def disc(self, x, y):
        return self.has(x, y) and all(self.has(x + R * math.cos(a * math.pi / 6), y + R * math.sin(a * math.pi / 6)) for a in range(12))

polys = {"F.Cu": [], "B.Cu": []}
for m in re.finditer(r'\(filled_polygon\s*\(layer "([FB]\.Cu)"\)(?:\s*\(island(?: yes)?\))?\s*\(pts(.*?)\)\s*\)\s*\)', s, re.S):
    pts = [(float(a), float(b)) for a, b in re.findall(r"\(xy ([-\d.]+) ([-\d.]+)\)", m.group(2))]
    if len(pts) >= 3: polys[m.group(1)].append(Poly(pts))
for l in polys: polys[l].sort(key=lambda p: -p.area)
print({l: len(v) for l, v in polys.items()})

# drilled holes already on the board (pads, mounting holes, vias): a new via hole stays 0.3 mm clear of each
holes = []
for fm in re.finditer(r'\n\t\(footprint .*?\n\t\)(?=\n)', s, re.S):
    ft = fm.group(0); at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', ft)
    fx, fy, rot = float(at.group(1)), float(at.group(2)), math.radians(float(at.group(3) or 0))
    for pm in re.finditer(r'\(pad "[^"]*" \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+)[^)]*\)\s*\(size [^)]*\)\s*\(drill (?:oval )?([-\d.]+)(?: ([-\d.]+))?', ft):
        px, py = float(pm.group(1)), float(pm.group(2)); d = max(float(pm.group(3)), float(pm.group(4) or 0))
        holes.append((fx + px * math.cos(rot) + py * math.sin(rot), fy - px * math.sin(rot) + py * math.cos(rot), d / 2))
smd_pads = []                                       # (x, y, w, h): a via in a solder pad drains the solder at reflow
for fm in re.finditer(r'\n\t\(footprint .*?\n\t\)(?=\n)', s, re.S):
    ft = fm.group(0); at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', ft)
    fx, fy, rot = float(at.group(1)), float(at.group(2)), math.radians(float(at.group(3) or 0))
    for pm in re.finditer(r'\(pad "[^"]*" smd \w+\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)\s*\(size ([-\d.]+) ([-\d.]+)\)', ft):
        px, py = float(pm.group(1)), float(pm.group(2)); w, h = float(pm.group(4)), float(pm.group(5))
        if round(float(pm.group(3) or 0)) % 180 == 90: w, h = h, w
        smd_pads.append((fx + px * math.cos(rot) + py * math.sin(rot), fy - px * math.sin(rot) + py * math.cos(rot), w, h))
for vm in re.finditer(r'\n\t\(via\s*\(at ([-\d.]+) ([-\d.]+)\)\s*\(size [-\d.]+\)\s*\(drill ([-\d.]+)\)', s):
    holes.append((float(vm.group(1)), float(vm.group(2)), float(vm.group(3)) / 2))
print("holes:", len(holes))
hgrid = {}
for h in holes: hgrid.setdefault((int(h[0] // 5), int(h[1] // 5)), []).append(h)
pgrid = {}
for pd in smd_pads:
    for i in range(int((pd[0] - pd[2] / 2 - 0.5) // 5), int((pd[0] + pd[2] / 2 + 0.5) // 5) + 1):
        for j in range(int((pd[1] - pd[3] / 2 - 0.5) // 5), int((pd[1] + pd[3] / 2 + 0.5) // 5) + 1): pgrid.setdefault((i, j), []).append(pd)
def clear_of_holes(x, y):
    gx, gy = int(x // 5), int(y // 5)
    if any(abs(x - px) < w / 2 + 0.45 and abs(y - py) < h / 2 + 0.45 for px, py, w, h in pgrid.get((gx, gy), ())): return False
    return all(math.hypot(x - hx, y - hy) >= hr + 0.15 + 0.3 for i in (-1, 0, 1) for j in (-1, 0, 1) for hx, hy, hr in hgrid.get((gx + i, gy + j), ()))

def frange(a, b):
    v = a
    while v <= b: yield v; v += STEP

gndvias = [(float(a), float(b)) for a, b in re.findall(r'\n\t\(via\s*\(at ([-\d.]+) ([-\d.]+)\)\s*\(size [-\d.]+\)\s*\(drill [-\d.]+\)\s*\(layers "F.Cu" "B.Cu"\)\s*\(net "GND"\)', s)]
vias, missed = [], []
def stitch(islands, others, label):
    for isl in islands:
        if isl.area < 2: continue                          # slivers: left to island removal
        if any(isl.has(vx, vy) for vx, vy in gndvias): continue   # already tied to the other side
        got = []
        for o in others:                                   # biggest piece of the other layer first
            if o.bb[0] > isl.bb[2] or o.bb[2] < isl.bb[0] or o.bb[1] > isl.bb[3] or o.bb[3] < isl.bb[1]: continue
            x0, y0, x1, y1 = max(isl.bb[0], o.bb[0]), max(isl.bb[1], o.bb[1]), min(isl.bb[2], o.bb[2]), min(isl.bb[3], o.bb[3])
            for y in frange(y0 + R, y1 - R):
                for x in frange(x0 + R, x1 - R):
                    if len(got) >= per: break
                    if any(math.hypot(x - vx, y - vy) < APART for vx, vy in got + vias): continue
                    if clear_of_holes(x, y) and isl.disc(x, y) and o.disc(x, y): got.append((round(x, 3), round(y, 3)))
                if len(got) >= per: break
            if got: break
        vias.extend(got)
        if not got: missed.append((label, round(isl.area, 1), [round(v, 1) for v in isl.bb]))

stitch(polys["B.Cu"][1:], polys["F.Cu"], "B.Cu piece")
stitch(polys["F.Cu"][1:], polys["B.Cu"], "F.Cu piece")
txt = "".join('\t(via\n\t\t(at %g %g)\n\t\t(size 0.5)\n\t\t(drill 0.3)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "GND")\n\t\t(uuid "%s")\n\t)\n'
              % (x, y, uuid.uuid5(uuid.NAMESPACE_DNS, "videopad-v2-stitch-%g-%g" % (x, y))) for x, y in vias)
k = s.find("\n\t(zone") + 1
open(pcb, "w").write(s[:k] + txt + s[k:])
print("vias added:", len(vias)); print("pieces with no overlap (need hand work):", len(missed))
for m in missed: print("  ", m)
