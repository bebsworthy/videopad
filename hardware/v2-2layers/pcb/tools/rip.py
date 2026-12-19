"""v2: delete one track, given its layer and both ends (mm).  usage: rip.py BOARD F|B X1,Y1 X2,Y2"""
import re, sys
pcb, l, a, b = sys.argv[1:5]; s = open(pcb).read()
f = lambda p: r"\s+".join(re.escape(v) for v in p.split(","))
pat = r'\t\(segment\s*\(start %s\)\s*\(end %s\)\s*\(width [\d.]+\)\s*\(layer "%s\.Cu"\)\s*\(net "[^"]*"\)\s*\(uuid "[^"]*"\)\s*\)\n'
s2, n = re.subn(pat % (f(a), f(b), l), "", s)
if n != 1: s2, n = re.subn(pat % (f(b), f(a), l), "", s)
if n != 1: sys.exit("track not found (%d matches)" % n)
open(pcb, "w").write(s2); print("removed", l, a, b)
