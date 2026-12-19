"""v2: voltage drop on the +5V tracks from the fuse (F1 pad 2) to every LED (there is no 5 V plane on two layers).
usage: vdrop.py videopad.kicad_pcb [total_amps=0.4]
Builds a resistor network from the +5V tracks (1 oz copper: 0.49 mOhm per square) and vias (1 mOhm), draws the same
current at every LED pad 3 and solves it. Ground returns through the pours and is not included.
"""
import math, re, sys, collections
pcb = sys.argv[1]; ITOT = float(sys.argv[2]) if len(sys.argv) > 2 else 0.4
s = open(pcb).read(); RSQ, RVIA = 0.000491, 0.001
q = lambda x, y: (round(x * 100), round(y * 100))
segs = [(float(a), float(b), float(c), float(d), float(w), l) for a, b, c, d, w, l in
        re.findall(r'\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*\(width ([\d.]+)\)\s*\(layer "([FB])\.Cu"\)\s*\(net "\+5V"\)', s)]
vias = [(float(a), float(b)) for a, b in re.findall(r'\n\t\(via\s*\(at ([-\d.]+) ([-\d.]+)\)\s*\(size [\d.]+\)\s*\(drill [\d.]+\)\s*\(layers "F.Cu" "B.Cu"\)\s*\(net "\+5V"\)', s)]
pads = []
for fm in re.finditer(r'\n\t\(footprint .*?\n\t\)(?=\n)', s, re.S):
    ft = fm.group(0); at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', ft)
    fx, fy, rot = float(at.group(1)), float(at.group(2)), math.radians(float(at.group(3) or 0))
    ref = re.search(r'\(property "Reference" "([^"]*)"', ft).group(1)
    for pm in re.finditer(r'\(pad "([^"]*)" \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)\s*\(size ([-\d.]+) ([-\d.]+)\)((?:(?!\(pad ).)*)', ft, re.S):
        if '(net "+5V")' not in pm.group(7): continue
        px, py = float(pm.group(2)), float(pm.group(3)); w, h = float(pm.group(5)), float(pm.group(6))
        if round(float(pm.group(4) or 0)) % 180 == 90: w, h = h, w
        lay = re.search(r'\(layers ([^)]*)\)', pm.group(7)).group(1)
        pads.append((ref, pm.group(1), fx + px * math.cos(rot) + py * math.sin(rot), fy - px * math.sin(rot) + py * math.cos(rot), w, h,
                     "FB" if "*.Cu" in lay else ("F" if "F.Cu" in lay else "B")))
# nodes: (layer, qx, qy); split tracks where another track end, via or pad centre lies on them
pts = collections.defaultdict(set)
for a, b, c, d, w, l in segs: pts[l].add((a, b)); pts[l].add((c, d))
for x, y in vias: pts["F"].add((x, y)); pts["B"].add((x, y))
for ref, num, x, y, w, h, ls in pads:
    for l in ls: pts[l].add((x, y))
G = collections.defaultdict(dict)
def link(n1, n2, r):
    if n1 == n2: return
    g = 1.0 / max(r, 1e-7); G[n1][n2] = G[n1].get(n2, 0) + g; G[n2][n1] = G[n2].get(n1, 0) + g
for a, b, c, d, w, l in segs:
    L = math.hypot(c - a, d - b); on = [(0.0, (a, b)), (L, (c, d))]
    if L > 0:
        ux, uy = (c - a) / L, (d - b) / L
        for (x, y) in pts[l]:
            t = (x - a) * ux + (y - b) * uy
            if 0.02 < t < L - 0.02 and abs((x - a) * uy - (y - b) * ux) < 0.03: on.append((t, (x, y)))
    on.sort()
    for (t1, p1), (t2, p2) in zip(on, on[1:]): link((l,) + q(*p1), (l,) + q(*p2), RSQ * (t2 - t1) / w)
for x, y in vias: link(("F",) + q(x, y), ("B",) + q(x, y), RVIA)
for ref, num, x, y, w, h, ls in pads:                         # track ends that land on a pad join its centre
    for l in ls:
        for (px, py) in pts[l]:
            if abs(px - x) <= w / 2 + 0.05 and abs(py - y) <= h / 2 + 0.05: link((l,) + q(px, py), (l,) + q(x, y), 1e-5)
    if ls == "FB": link(("F",) + q(x, y), ("B",) + q(x, y), 1e-5)
src = next(("B",) + q(x, y) if "B" in ls else ("F",) + q(x, y) for ref, num, x, y, w, h, ls in pads if ref == "F1")
leds = {ref: (ls[0],) + q(x, y) for ref, num, x, y, w, h, ls in pads if ref.startswith("LED")}
# reachability, then solve G v = i with v(src) = 0 by conjugate gradient
seen, st = {src}, [src]
while st:
    for m in G[st.pop()]:
        if m not in seen: seen.add(m); st.append(m)
lost = [r for r, n in leds.items() if n not in seen]
nodes = [n for n in seen if n != src]; idx = {n: i for i, n in enumerate(nodes)}
I = [0.0] * len(nodes); per = ITOT / len(leds)
for r, n in leds.items():
    if n in idx: I[idx[n]] -= per
def mul(v):
    out = [0.0] * len(v)
    for n, i in idx.items():
        acc = 0.0
        for m, g in G[n].items(): acc += g * (v[i] - (v[idx[m]] if m in idx else 0.0))
        out[i] = acc
    return out
x = [0.0] * len(nodes); r = I[:]; p = r[:]; rr = sum(a * a for a in r)
for it in range(20000):
    Ap = mul(p); al = rr / sum(a * b for a, b in zip(p, Ap))
    x = [a + al * b for a, b in zip(x, p)]; r = [a - al * b for a, b in zip(r, Ap)]
    rn = sum(a * a for a in r)
    if rn < 1e-22: break
    p = [a + (rn / rr) * b for a, b in zip(r, p)]; rr = rn
drop = sorted(((-x[idx[n]] * 1000, ref) for ref, n in leds.items() if n in idx), reverse=True)
print("+5V: %d tracks, %d vias, %d LEDs fed, not reached: %s" % (len(segs), len(vias), len(drop), lost or "none"))
print("at %.2f A total: worst drop %.0f mV at %s, median %.0f mV, best %.0f mV at %s" % (ITOT, drop[0][0], drop[0][1], drop[len(drop) // 2][0], drop[-1][0], drop[-1][1]))
