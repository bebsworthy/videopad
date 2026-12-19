"""v2: delete the via nearest to each given point (within 0.05 mm).  usage: rm_via.py BOARD X,Y [X,Y ...]"""
import math, re, sys
pcb = sys.argv[1]; s = open(pcb).read()
for a in sys.argv[2:]:
    x, y = map(float, a.split(",")); hit = None
    for m in re.finditer(r'\t\(via\s*\(at ([-\d.]+) ([-\d.]+)\)(?:(?!\n\t\)).)*\n\t\)\n', s, re.S):
        if math.hypot(float(m.group(1)) - x, float(m.group(2)) - y) < 0.05: hit = m; break
    if hit: s = s[:hit.start()] + s[hit.end():]
    print("removed" if hit else "NOT FOUND", a)
open(pcb, "w").write(s)
