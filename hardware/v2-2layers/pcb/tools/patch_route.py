"""v2: small two-layer maze router for the few connections Kelvin's autorouter gave up on.
usage: patch_route.py BOARD NET X1,Y1,L X2,Y2,L [width=0.2] [clr=0.15] [margin=10] [via=1]
  L is F, B or * (a via or through pad: either side). Coordinates in board mm.
Searches a 0.05 mm grid in a window around the two points, treats every pad, track, via and hole of other nets as an
obstacle (ground pours are ignored: they refill around the new track), and appends the found tracks and vias (0.5/0.3 mm)
to the board. It is deliberately conservative (pads as rectangles, 0.03 mm extra); real KiCad DRC is the judge afterwards.
"""
import heapq, math, re, sys, uuid

pcb, net = sys.argv[1], sys.argv[2]
def pt(a): x, y, l = a.split(","); return float(x), float(y), l
A, B = pt(sys.argv[3]), pt(sys.argv[4])
opt = dict(a.split("=") for a in sys.argv[5:])
W, CLR, MARGIN, VIAS = float(opt.get("width", 0.2)), float(opt.get("clr", 0.15)), float(opt.get("margin", 10)), int(opt.get("via", 1))
G, EXTRA, VR, VD = 0.05, 0.08, 0.25, 0.15
s = open(pcb).read()
x0, y0 = min(A[0], B[0]) - MARGIN, min(A[1], B[1]) - MARGIN
x1, y1 = max(A[0], B[0]) + MARGIN, max(A[1], B[1]) + MARGIN
m = re.search(r'\(gr_rect\s*\(start ([\d.]+) ([\d.]+)\)\s*\(end ([\d.]+) ([\d.]+)\)', s)
ex0, ey0, ex1, ey1 = map(float, m.groups())
x0, y0, x1, y1 = max(x0, ex0 + 0.4), max(y0, ey0 + 0.4), min(x1, ex1 - 0.4), min(y1, ey1 - 0.4)
NX, NY = int((x1 - x0) / G) + 1, int((y1 - y0) / G) + 1
trk = [bytearray(NX * NY), bytearray(NX * NY)]      # blocked for a track centre, per layer (0 = F, 1 = B)
vblk = bytearray(NX * NY)                           # blocked for a via centre

def disc(grid, cx, cy, r):
    if cx + r < x0 or cx - r > x1 or cy + r < y0 or cy - r > y1: return
    for j in range(max(0, int((cy - r - y0) / G)), min(NY - 1, int((cy + r - y0) / G) + 1) + 1):
        yy = y0 + j * G; dy = yy - cy
        if abs(dy) > r: continue
        h = math.sqrt(r * r - dy * dy)
        i0, i1 = max(0, math.ceil((cx - h - x0) / G)), min(NX - 1, int((cx + h - x0) / G))
        if i1 >= i0: grid[j * NX + i0: j * NX + i1 + 1] = b"\x01" * (i1 - i0 + 1)
def capsule(grid, ax, ay, bx, by, r):
    n = max(1, int(math.hypot(bx - ax, by - ay) / (G * 0.7)))
    for k in range(n + 1): disc(grid, ax + (bx - ax) * k / n, ay + (by - ay) * k / n, r)
def rect(grid, cx, cy, w, h, r):                     # rectangle grown by r (square corners: conservative)
    i0, i1 = max(0, math.ceil((cx - w / 2 - r - x0) / G)), min(NX - 1, int((cx + w / 2 + r - x0) / G))
    for j in range(max(0, math.ceil((cy - h / 2 - r - y0) / G)), min(NY - 1, int((cy + h / 2 + r - y0) / G)) + 1):
        if i1 >= i0: grid[j * NX + i0: j * NX + i1 + 1] = b"\x01" * (i1 - i0 + 1)

RT, RV = W / 2 + CLR + EXTRA, VR + CLR + EXTRA
for mm in re.finditer(r'\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*\(width ([\d.]+)\)\s*\(layer "([^"]+)"\)\s*\(net "([^"]*)"\)', s):
    if mm.group(7) == net: continue
    a, b, c, d, w = map(float, mm.groups()[:5]); li = 0 if mm.group(6) == "F.Cu" else 1
    capsule(trk[li], a, b, c, d, w / 2 + RT); capsule(vblk, a, b, c, d, w / 2 + RV)
for mm in re.finditer(r'\n\t\(via\s*\(at ([-\d.]+) ([-\d.]+)\)\s*\(size ([\d.]+)\)\s*\(drill ([\d.]+)\)\s*\(layers "F.Cu" "B.Cu"\)\s*\(net "([^"]*)"\)', s):
    x, y, sz, dr = map(float, mm.groups()[:4])
    disc(vblk, x, y, dr / 2 + VD + 0.25 + EXTRA)     # hole to hole, also for the same net
    if mm.group(5) == net: continue
    disc(trk[0], x, y, sz / 2 + RT); disc(trk[1], x, y, sz / 2 + RT); disc(vblk, x, y, sz / 2 + RV)
for fm in re.finditer(r'\n\t\(footprint .*?\n\t\)(?=\n)', s, re.S):
    ft = fm.group(0); at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', ft)
    fx, fy, rot = float(at.group(1)), float(at.group(2)), math.radians(float(at.group(3) or 0))
    # cut-outs drawn in the footprint (the LED windows): keep copper 0.3 mm away from their bounding box
    ec = [(float(u), float(v)) for g in re.finditer(r'\(fp_(?:line|arc|rect|circle|poly)((?:(?!\(fp_|\(pad ).)*?)\(layer "Edge\.Cuts"\)', ft, re.S)
          for u, v in re.findall(r'\((?:start|mid|end|center|xy) ([-\d.]+) ([-\d.]+)\)', g.group(1))]
    if ec:
        P = [(fx + u * math.cos(rot) + v * math.sin(rot), fy - u * math.sin(rot) + v * math.cos(rot)) for u, v in ec]
        cx0, cx1, cy0, cy1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
        for g in trk: rect(g, (cx0 + cx1) / 2, (cy0 + cy1) / 2, cx1 - cx0, cy1 - cy0, W / 2 + 0.3 + EXTRA)
        rect(vblk, (cx0 + cx1) / 2, (cy0 + cy1) / 2, cx1 - cx0, cy1 - cy0, VR + 0.3 + EXTRA)
    for pm in re.finditer(r'\(pad "[^"]*" (\w+) \w+\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)\s*\(size ([-\d.]+) ([-\d.]+)\)(?:\s*\(drill (?:oval )?([-\d.]+)(?: ([-\d.]+))?)?((?:(?!\(pad ).)*)', ft, re.S):
        typ = pm.group(1); px, py = float(pm.group(2)), float(pm.group(3)); w, h = float(pm.group(5)), float(pm.group(6))
        if round(float(pm.group(4) or 0)) % 180 == 90: w, h = h, w
        x, y = fx + px * math.cos(rot) + py * math.sin(rot), fy - px * math.sin(rot) + py * math.cos(rot)
        rest = pm.group(9); pn = re.search(r'\(net "([^"]*)"\)', rest); pn = pn.group(1) if pn else ""
        lay = re.search(r'\(layers ([^)]*)\)', rest); lay = lay.group(1) if lay else ""
        if pm.group(7):
            d = max(float(pm.group(7)), float(pm.group(8) or 0))
            disc(vblk, x, y, d / 2 + VD + 0.25 + EXTRA)
            if typ == "np_thru_hole":
                for g in trk: disc(g, x, y, d / 2 + W / 2 + 0.25 + EXTRA)
                disc(vblk, x, y, d / 2 + VR + 0.25 + EXTRA); continue
        if typ == "smd": rect(vblk, x, y, w, h, VR + 0.2)       # no via in or against a solder pad, own net included
        if pn == net: continue
        for li, name in ((0, "F.Cu"), (1, "B.Cu")):
            if "*.Cu" in lay or name in lay: rect(trk[li], x, y, w, h, RT); rect(vblk, x, y, w, h, RV)

def cell(p): return int(round((p[0] - x0) / G)), int(round((p[1] - y0) / G))
def layers(l): return (0, 1) if l == "*" else ((0,) if l == "F" else (1,))
(ai, aj), (bi, bj) = cell(A), cell(B)
goal = {(bi, bj, l) for l in layers(B[2])}
def free_near(i, j, l):                              # the end points sit on their own copper: open a small disc there
    for dj in range(-6, 7):
        for di in range(-6, 7):
            if di * di + dj * dj <= 36 and 0 <= i + di < NX and 0 <= j + dj < NY: trk[l][(j + dj) * NX + i + di] = 0
for (i, j), ls in (((ai, aj), layers(A[2])), ((bi, bj), layers(B[2]))):
    for l in ls: free_near(i, j, l)
VIA_COST, pq, best, prev = 40.0, [], {}, {}
for l in layers(A[2]): best[(ai, aj, l)] = 0.0; heapq.heappush(pq, (0.0, ai, aj, l))
MOV = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]
hx = lambda i, j: math.hypot(i - bi, j - bj)
end = None
while pq:
    f, i, j, l = heapq.heappop(pq)
    if (i, j, l) in goal: end = (i, j, l); break
    g = best[(i, j, l)]
    if f > g + hx(i, j) + 1e-6: continue
    for di, dj, c in MOV:
        ni, nj = i + di, j + dj
        if not (0 <= ni < NX and 0 <= nj < NY) or trk[l][nj * NX + ni]: continue
        k = (ni, nj, l)
        if g + c < best.get(k, 1e18): best[k] = g + c; prev[k] = (i, j, l); heapq.heappush(pq, (g + c + hx(ni, nj), ni, nj, l))
    if VIAS and not vblk[j * NX + i] and not trk[1 - l][j * NX + i]:
        k = (i, j, 1 - l)
        if g + VIA_COST < best.get(k, 1e18): best[k] = g + VIA_COST; prev[k] = (i, j, l); heapq.heappush(pq, (g + VIA_COST + hx(i, j), i, j, 1 - l))
if not end: sys.exit("NO PATH for %s at width %.3f clearance %.3f" % (net, W, CLR))
path = [end]
while path[-1] in prev: path.append(prev[path[-1]])
path.reverse()
XY = lambda i, j: (round(x0 + i * G, 4), round(y0 + j * G, 4))
out, segs, vias, run = [], 0, 0, [path[0]]
def flush(a, b):
    global segs
    (ax, ay), (bx, by) = XY(a[0], a[1]), XY(b[0], b[1])
    if (ax, ay) == (bx, by): return
    segs += 1
    out.append('\t(segment\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(width %g)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n'
               % (ax, ay, bx, by, W, ("F.Cu", "B.Cu")[a[2]], net, uuid.uuid4()))
start = path[0]
for k in range(1, len(path)):
    p, q = path[k - 1], path[k]
    if q[2] != p[2]:                                 # layer change
        flush(start, p); x, y = XY(p[0], p[1]); vias += 1
        out.append('\t(via\n\t\t(at %g %g)\n\t\t(size 0.5)\n\t\t(drill 0.3)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (x, y, net, uuid.uuid4()))
        start = q
    elif k >= 2 and path[k - 2][2] == p[2] and (p[0] - path[k - 2][0], p[1] - path[k - 2][1]) != (q[0] - p[0], q[1] - p[1]):
        flush(start, p); start = p
flush(start, path[-1])
# snap the two ends exactly onto the given points
ex = lambda P, c: '\t(segment\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(width %g)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (P[0], P[1], *XY(c[0], c[1]), W, ("F.Cu", "B.Cu")[c[2]], net, uuid.uuid4())
if XY(path[0][0], path[0][1]) != (A[0], A[1]): out.append(ex(A, path[0]))
if XY(path[-1][0], path[-1][1]) != (B[0], B[1]): out.append(ex(B, path[-1]))
k = s.find("\n\t(zone") + 1
open(pcb, "w").write(s[:k] + "".join(out) + s[k:])
print("%s: routed, %d tracks, %d vias, length %.1f mm" % (net, segs, vias, best[end] * G))
