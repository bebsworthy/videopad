"""Post-process the assembly files written by `kelvin pcb fab` (run after every export).
usage: fix_fab.py fab/jlcpcb [fab/pcbway ...]

1. Hot-swap sockets: the key footprint is a top-side part (the switch) whose origin is the switch centre, so the
   exporter lists every SW row as Top at the switch centre. The socket is soldered on the BOTTOM and its body centre
   is the midpoint of the two contact holes. Footprint holes are at (2.54,-5.08) and (-3.81,-2.54); the keys are
   placed at 180 deg, so on the board the socket centre is switch centre + (0.635, +3.81) mm (y down).
   JLCPCB file only: the rotation becomes 180 - switch rotation (0 here). Pads and holes look the same after half a
   turn, the plastic body does not: its notched side must face the switch centre hole. At 180 the straight side
   covers part of that hole and the switch cannot be pushed in (seen in JLCPCB's placement preview, 2026-12-25).
2. Hand-soldered parts (Pico 2, optional headers) are removed from the BOM and the placement file.
3. Order notes: the inner copper is 15.2 um finished, which is JLCPCB's standard "0.5 oz" inner layer (stackup
   JLC04161H-7628). The exporter converts the thickness and prints "0.4 oz", an option no order form offers.
"""
import csv, glob, io, os, sys

HAND = {"U1", "J2", "J3"}
DX, DY = 0.635, 3.81          # board frame, y down


def fix_cpl(path):
    rows = list(csv.reader(io.open(path, encoding="utf-8-sig")))
    head = [h.strip().lower() for h in rows[0]]
    col = lambda *names: next(i for i, h in enumerate(head) if h in names)
    rot = col("rotation", "rot")
    jlc = "jlcpcb" in os.path.basename(path)
    ref, x, y, layer = col("designator", "ref"), col("mid x", "posx", "x"), col("mid y", "posy", "y"), col("layer", "side")
    out, moved = [rows[0]], 0
    for r in rows[1:]:
        if not r or r[ref] in HAND:
            continue
        if r[ref].startswith("SW") and r[layer].lower() == "top":      # only once: safe to re-run
            yv = float(r[y])
            sign = -1.0 if yv < 0 else 1.0        # exporters write board y negated
            r[x] = f"{float(r[x]) + DX:.4f}".rstrip("0").rstrip(".")
            r[y] = f"{yv + sign * DY:.4f}".rstrip("0").rstrip(".")
            r[layer] = "Bottom" if r[layer][:1].isupper() else "bottom"
            if jlc:
                r[rot] = f"{(180 - float(r[rot])) % 360:g}"
            moved += 1
        out.append(r)
    csv.writer(io.open(path, "w", encoding="utf-8", newline="")).writerows(out)
    return moved, len(rows) - len(out)


def fix_bom(path):
    rows = list(csv.reader(io.open(path, encoding="utf-8-sig")))
    head = [h.strip().lower().lstrip("*") for h in rows[0]]
    d = next(i for i, h in enumerate(head) if h.startswith("designator") or h in ("ref", "references"))
    out = [rows[0]]
    for r in rows[1:]:
        refs = [t.strip() for t in r[d].split(",") if t.strip() not in HAND]
        if refs:
            r[d] = ",".join(refs)
            out.append(r)
    csv.writer(io.open(path, "w", encoding="utf-8", newline="")).writerows(out)
    return len(rows) - len(out)


def fix_order(path):
    text = io.open(path, encoding="utf-8").read()
    new = text.replace("0.4 oz inner", "0.5 oz inner").replace("0.4 oz (15.2 um) inner", "0.5 oz (15.2 um finished) inner")
    io.open(path, "w", encoding="utf-8").write(new)
    return int(new != text)


for folder in sys.argv[1:]:
    for f in glob.glob(os.path.join(folder, "*cpl*.csv")) + glob.glob(os.path.join(folder, "*pos*.csv")) + glob.glob(os.path.join(folder, "*place*.csv")):
        print(f, "sockets moved to bottom: %d, hand-soldered rows removed: %d" % fix_cpl(f))
    for f in glob.glob(os.path.join(folder, "*bom*.csv")):
        print(f, "hand-soldered lines removed: %d" % fix_bom(f))
    for f in glob.glob(os.path.join(folder, "*order*.txt")) + glob.glob(os.path.join(folder, "*report*.json")):
        print(f, "inner copper label corrected: %d" % fix_order(f))
