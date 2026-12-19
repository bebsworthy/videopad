"""v2: estimate the voltage drop in the ground return, from every LED ground pad back to the Pico ground pins.
usage: gnd_drop.py videopad.kicad_pcb [total_amps] [cell_mm]
The two ground pours are cut into 0.5 mm squares (a resistor grid), joined by the GND vias, GND through-hole pads and
GND tracks. Each LED pushes total/44 into its ground pad; the Pico ground pins are held at 0 V. Solved with conjugate
gradients in plain Python (a few minutes). 1 oz copper: 0.49 mOhm per square; a 0.3 mm via: 1.4 mOhm.
An estimate: copper necks narrower than one cell are either missed or counted one cell wide.
"""
import math, re, sys

pcb = sys.argv[1]; total = float(sys.argv[2]) if len(sys.argv) > 2 else 0.4; H = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
RS, RVIA, RPTH = 0.49e-3, 1.4e-3, 0.3e-3
s = open(pcb).read()

# pour cells by scanline fill of every filled polygon (KiCad writes holes as slits, so even-odd works)
cell = {}                                           # (layer, i, j) -> node
def node(k):
    if k not in cell: cell[k] = len(cell)
    return cell[k]
for m in re.finditer(r'\(filled_polygon\s*\(layer "([FB])\.Cu"\)(?:\s*\(island(?: yes)?\))?\s*\(pts(.*?)\)\s*\)\s*\)', s, re.S):
    L = m.group(1); pts = [(float(a), float(b)) for a, b in re.findall(r"\(xy ([-\d.]+) ([-\d.]+)\)", m.group(2))]
    if len(pts) < 3: continue
    ys = [p[1] for p in pts]; n = len(pts)
    for j in range(int(math.ceil(min(ys) / H - 0.5)), int(math.floor(max(ys) / H - 0.5)) + 1):
        y = (j + 0.5) * H; xs = []
        for i in range(n):
            (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
            if (y1 > y) != (y2 > y): xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for a, b in zip(xs[0::2], xs[1::2]):
            for i in range(int(math.ceil(a / H - 0.5)), int(math.floor(b / H - 0.5)) + 1): node((L, i, j))
ncell = len(cell)
adj = {}
def link(a, b, r):
    if a == b: return
    adj.setdefault(a, {}); adj.setdefault(b, {})
    adj[a][b] = adj[a].get(b, 0) + 1 / r; adj[b][a] = adj[b].get(a, 0) + 1 / r
for (L, i, j), a in list(cell.items()):
    for k in ((L, i + 1, j), (L, i, j + 1)):
        if k in cell: link(a, cell[k], RS)

def at(L, x, y):
    """Node for a point on a layer: the pour cell under it, else a node of its own (a track end or pad off the pour)."""
    k = (L, int(math.floor(x / H)), int(math.floor(y / H)))
    return cell[k] if k in cell else node((L, round(x, 2), round(y, 2), "pt"))

for x1, y1, x2, y2, w, L in re.findall(r'\n\t\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*\(width ([\d.]+)\)\s*\(layer "([FB])\.Cu"\)\s*\(net "GND"\)', s):
    x1, y1, x2, y2, w = map(float, (x1, y1, x2, y2, w))
    link(at(L, x1, y1), at(L, x2, y2), RS * max(math.hypot(x2 - x1, y2 - y1), 0.01) / w)
nv = 0
for x, y in re.findall(r'\n\t\(via\s*\(at ([-\d.]+) ([-\d.]+)\)\s*\(size [-\d.]+\)\s*\(drill [-\d.]+\)\s*\(layers "F.Cu" "B.Cu"\)\s*\(net "GND"\)', s):
    x, y = float(x), float(y); nv += 1; f, b = at("F", x, y), at("B", x, y); link(f, b, RVIA)
    for L, c in (("F", f), ("B", b)):                 # a via off a cell centre still touches the pour around it
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                k = (L, int(math.floor(x / H)) + dx, int(math.floor(y / H)) + dy)
                if k in cell: link(c, cell[k], RS)

leds, sinks = {}, []
for fm in re.finditer(r'\n\t\(footprint .*?\n\t\)(?=\n)', s, re.S):
    ft = fm.group(0); a = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', ft)
    fx, fy, rot = float(a.group(1)), float(a.group(2)), math.radians(float(a.group(3) or 0))
    ref = re.search(r'\(property "Reference" "([^"]*)"', ft).group(1)
    side = "B" if re.search(r'\n\t\t\(layer "B\.Cu"\)', ft) else "F"
    for pm in re.finditer(r'\(pad "[^"]*" (smd|thru_hole) \w+\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)\s*\(size ([-\d.]+) ([-\d.]+)\)((?:(?!\(pad ).)*)', ft, re.S):
        if '(net "GND")' not in pm.group(7): continue
        px, py = float(pm.group(2)), float(pm.group(3)); w, h = float(pm.group(5)), float(pm.group(6))
        if round(float(pm.group(4) or 0) - math.degrees(rot)) % 180 == 90: w, h = h, w
        x = fx + px * math.cos(rot) + py * math.sin(rot); y = fy - px * math.sin(rot) + py * math.cos(rot)
        layers = ("F", "B") if pm.group(1) == "thru_hole" else (side,)
        ns = []
        for L in layers:
            p = node((L, round(x, 2), round(y, 2), "pt")) if (L, round(x, 2), round(y, 2), "pt") in cell else at(L, x, y)
            ns.append(p)
            for i in range(int(math.floor((x - w / 2 - 0.6) / H)), int(math.floor((x + w / 2 + 0.6) / H)) + 1):
                for j in range(int(math.floor((y - h / 2 - 0.6) / H)), int(math.floor((y + h / 2 + 0.6) / H)) + 1):
                    if (L, i, j) in cell: link(p, cell[(L, i, j)], RS)       # stands in for the thermal spokes
        if len(ns) == 2: link(ns[0], ns[1], RPTH)
        if ref == "U1" and pm.group(1) == "thru_hole": sinks += ns
        if ref.startswith("LED"): leds[ref] = ns[0]

N = len(cell); fixed = set(sinks)
b = [0.0] * N
for r, p in leds.items(): b[p] += total / len(leds)
nbr = [list(adj.get(i, {}).items()) for i in range(N)]
diag = [sum(g for _, g in nbr[i]) or 1.0 for i in range(N)]
free = [i for i in range(N) if i not in fixed and nbr[i]]
def mul(v, out):
    for i in free:
        t = diag[i] * v[i]
        for j, g in nbr[i]: t -= g * v[j]
        out[i] = t
x = [0.0] * N; r = b[:]
for i in fixed: r[i] = 0.0
z = [0.0] * N; p = [0.0] * N; q = [0.0] * N
for i in free: z[i] = r[i] / diag[i]; p[i] = z[i]
rz = sum(r[i] * z[i] for i in free); r0 = math.sqrt(sum(r[i] ** 2 for i in free)); it = 0
while it < 6000:
    mul(p, q); a = rz / sum(p[i] * q[i] for i in free)
    for i in free: x[i] += a * p[i]; r[i] -= a * q[i]
    it += 1
    if it % 25 == 0 and math.sqrt(sum(r[i] ** 2 for i in free)) < 1e-6 * r0: break
    for i in free: z[i] = r[i] / diag[i]
    rz2 = sum(r[i] * z[i] for i in free); be = rz2 / rz; rz = rz2
    for i in free: p[i] = z[i] + be * p[i]
v = sorted((x[p_] * 1000, r_) for r_, p_ in leds.items())
print("ground: %d pour cells of %.2f mm, %d GND vias, %d LED pads, %d Pico ground nodes, %d iterations" % (ncell, H, nv, len(leds), len(sinks), it))
print("at %.2f A total: worst ground rise %.1f mV at %s, median %.1f mV, best %.1f mV at %s" % (total, v[-1][0], v[-1][1], v[len(v) // 2][0], v[0][0], v[0][1]))
print("highest five:", ", ".join("%s %.1f" % (r_, mv) for mv, r_ in v[-5:]))
