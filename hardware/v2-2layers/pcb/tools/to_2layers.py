"""v2: strip what depended on the two inner planes, ready for 2-layer routing (run once on the copy of the 4-layer board).
usage: to_2layers.py videopad.kicad_pcb
Sets two copper layers (layer table and stackup). Removes: all four copper zones, every track on In1.Cu / In2.Cu, and every +5V and GND track and via
(they were short stubs down to the planes). Signal routing on the outer layers is kept.
Then run tools/route2.js in Kelvin (routes +5V, pours ground); see docs/v2-2layers.md for the full sequence.
"""
import re, sys
p = sys.argv[1]; s = open(p).read()
out, depth, i, start, instr, last = [], 0, 0, None, False, 0
n = {"zone": 0, "inner": 0, "power_track": 0, "power_via": 0}
while i < len(s):
    c = s[i]
    if instr:
        if c == "\\": i += 1
        elif c == '"': instr = False
    elif c == '"': instr = True
    elif c == "(":
        depth += 1
        if depth == 2: start = i
    elif c == ")":
        if depth == 2:
            t = s[start:i + 1]; kind = re.match(r"\((\w+)", t).group(1); drop = None
            net = re.search(r'\(net "([^"]*)"\)', t); net = net.group(1) if net else ""
            if kind == "zone": drop = "zone"
            elif kind == "segment" and re.search(r'\(layer "In[12]\.Cu"\)', t): drop = "inner"
            elif kind == "segment" and net in ("+5V", "GND"): drop = "power_track"
            elif kind == "via" and net in ("+5V", "GND"): drop = "power_via"
            if drop:
                n[drop] += 1
                ws = start
                while ws > 0 and s[ws - 1] in "\t ": ws -= 1
                out.append(s[last:ws]); last = i + 1
                if s[last:last + 1] == "\n": last += 1
        depth -= 1
    i += 1
out.append(s[last:])
s = "".join(out)
# two copper layers: drop In1/In2 from the layer table and replace the inner stackup by one 1.5 mm FR4 core (JLCPCB 2-layer, 1.6 mm)
s = re.sub(r'\t\t\(\d+ "In[12]\.Cu" signal\)\n', "", s)
core = '\t\t\t(layer "dielectric 1"\n\t\t\t\t(type "core")\n\t\t\t\t(thickness 1.5)\n\t\t\t\t(material "FR4")\n\t\t\t\t(epsilon_r 4.5)\n\t\t\t\t(loss_tangent 0.02)\n\t\t\t)\n'
s, k = re.subn(r'\t\t\t\(layer "dielectric 1".*?(?=\t\t\t\(layer "B\.Cu")', core, s, flags=re.S); n["stackup"] = k
s = re.sub(r"\(thickness 1\.61668\)", "(thickness 1.6)", s, count=1)
open(p, "w").write(s); print(n)
