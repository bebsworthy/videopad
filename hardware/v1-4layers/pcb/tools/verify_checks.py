#!/usr/bin/env python3
"""Helper checks for tools/verify.sh (VideoPad PCB). Each sub-command prints PASS/FAIL lines and exits 1 on a finding.

  netcmp A.net B.net             two exported netlists are the same, part by part and pin by pin
  zones SAVED.kicad_pcb REFILLED.kicad_pcb   copper fill saved in the board equals a fresh refill
  reports ERC.json DRC.json      no errors; every warning is on the explained list below
  fab BOARD KICAD_OUT_DIR FAB_DIR   fab/ Gerbers, drill, zip, placement and BOM match the board and KiCad's own export
  pads BOARD GERBER_DIR          (needs the gerbonara package) every pad in the Gerbers matches the board

Uses only the Python standard library, except `pads`.
"""
import collections
import csv
import io
import json
import math
import os
import re
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_netlist import parse, kids, kid, val  # noqa: E402

FAILS = []


def check(name, ok, detail=""):
    if not ok:
        FAILS.append(name)
    print(("PASS  " if ok else "FAIL  ") + name + ((" : " + detail) if detail else ""))


# ------------------------------------------------------------------ netcmp
def load_net(path):
    t = parse(open(path, encoding="utf-8").read())
    comps = {val(c, "ref"): (val(c, "value"), val(c, "footprint")) for c in kids(kid(t, "components"), "comp")}
    nets = {val(n, "name"): sorted((val(x, "ref"), val(x, "pin")) for x in kids(n, "node")) for n in kids(kid(t, "nets"), "net")}
    return comps, nets


def netcmp(a, b):
    (ca, na), (cb, nb) = load_net(a), load_net(b)
    dc = sorted(k for k in set(ca) | set(cb) if ca.get(k) != cb.get(k))
    dn = sorted(k for k in set(na) | set(nb) if na.get(k) != nb.get(k))
    check("KiCad and Kelvin read the same parts", not dc, "%d parts%s" % (len(ca), ("; differ: " + ", ".join(dc[:8])) if dc else ""))
    check("KiCad and Kelvin read the same nets, pin by pin", not dn,
          "%d nets, %d pins%s" % (len(na), sum(map(len, na.values())), ("; differ: " + ", ".join(dn[:8])) if dn else ""))


# ------------------------------------------------------------------ zones
def zone_fills(path):
    t = parse(open(path, encoding="utf-8").read())
    out = []
    for z in kids(t, "zone"):
        for fp in kids(z, "filled_polygon"):
            pts = [(float(p[1]), float(p[2])) for p in kid(fp, "pts")[1:] if p[0] == "xy"]
            area = abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))) / 2
            out.append((val(fp, "layer"), len(pts), round(area, 3), pts))
    return sorted(out, key=lambda f: f[:3])


def zones(saved, refilled):
    a, b = zone_fills(saved), zone_fills(refilled)
    same_shape = len(a) == len(b) and all(x[:2] == y[:2] for x, y in zip(a, b))
    worst = max((abs(p[0] - q[0]) + abs(p[1] - q[1]) for x, y in zip(a, b) for p, q in zip(x[3], y[3])), default=0.0) if same_shape else None
    area = collections.Counter()
    for f in a:
        area[f[0]] += f[2]
    check("saved copper fill equals KiCad's refill", same_shape and worst <= 0.01,
          "%d filled areas; largest point shift %s mm; mm2 per layer: %s" %
          (len(a), "n/a" if worst is None else "%.4f" % worst, ", ".join("%s %.0f" % kv for kv in sorted(area.items()))))


# ------------------------------------------------------------------ reports
# Warnings that are understood and accepted. Anything else fails. See docs/pcb-verification.md, step 2.
# 4th field: JLCPCB's published hard limit in mm. A margin warning below it fails.
EXPLAINED = [
    ("lib_footprint_mismatch", r"Footprint U1", "U1 differs from the library copy only in non-copper items; pads are identical", None),
    ("footprint_filter", r"F1", "library polyfuse symbol expects a '*PTC*' footprint name; 1206 is what the part is", None),
    ("footprint_filters_mismatch", r"Fuse_1206", "same as above, seen from the board side", None),
    ("hole_clearance", r"rule 'margin ", "under the 0.3 mm comfort margin; JLCPCB limit 0.2 mm (hole to track)", 0.2),
    ("copper_edge_clearance", r"rule 'margin ", "under the 0.3 mm comfort margin; JLCPCB limit 0.2 mm (copper to routed edge / LED window)", 0.2),
    ("hole_to_hole", r"rule 'margin ", "under the 0.5 mm comfort margin; JLCPCB limit 0.2 mm (via to via). MX socket/peg holes are 0.465 mm apart by design", 0.2),
]


def reports(erc_path, drc_path):
    erc = json.load(open(erc_path))
    items = [("ERC", v) for s in erc.get("sheets", []) for v in s.get("violations", [])]
    drc = json.load(open(drc_path))
    for key in ("violations", "unconnected_items", "schematic_parity"):
        items += [("DRC " + key, v) for v in drc.get(key, [])]
    errors, unexplained, counts, minima = [], [], collections.Counter(), {}
    for src, v in items:
        text = v["description"] + " | " + " ; ".join(i["description"] for i in v.get("items", []))
        if v["severity"] == "error":
            errors.append("%s %s: %s" % (src, v["type"], text))
            continue
        hit = next((e for e in EXPLAINED if e[0] == v["type"] and re.search(e[1], text)), None)
        if hit is None:
            unexplained.append("%s %s: %s" % (src, v["type"], text))
            continue
        counts[hit] += 1
        m = re.search(r"actual ([\d.]+)", v["description"])
        if m:
            minima[hit] = min(minima.get(hit, 9e9), float(m.group(1)))
    check("ERC and DRC: no errors, nothing unconnected", not errors, "; ".join(errors[:5]) or "%d items read" % len(items))
    check("every warning is on the explained list", not unexplained, "; ".join(unexplained[:5]))
    low = ["%s: smallest %.4f mm, limit %.2f mm" % (h[0], minima[h], h[3]) for h in minima if h[3] and minima[h] < h[3] - 1e-6]
    check("margin warnings all stay at or above JLCPCB's hard limits", not low, "; ".join(low))
    for hit, n in sorted(counts.items(), key=lambda kv: kv[0][0]):
        print("      warning x%-3d %-26s %s%s" % (n, hit[0], hit[2], ("; smallest %.4f mm" % minima[hit]) if hit in minima else ""))


# ------------------------------------------------------------------ board reading shared by fab / pads
def load_board(path):
    t = parse(open(path, encoding="utf-8").read())
    fps = []
    for f in kids(t, "footprint"):
        at = kid(f, "at")
        x, y, rot = float(at[1]), float(at[2]), (float(at[3]) if len(at) > 3 else 0.0)
        a = math.radians(rot)
        props = {p[1]: p[2] for p in kids(f, "property")}
        pads = []
        for p in kids(f, "pad"):
            pa = kid(p, "at")
            px, py = float(pa[1]), float(pa[2])
            dr = kid(p, "drill")
            sz = kid(p, "size")
            pads.append({"num": p[1], "type": p[2], "shape": p[3], "x": x + px * math.cos(a) + py * math.sin(a),
                         "y": y - px * math.sin(a) + py * math.cos(a), "rot": float(pa[3]) if len(pa) > 3 else 0.0,
                         "size": (float(sz[1]), float(sz[2])), "drill": float(dr[1]) if dr and dr[1] != "oval" else None,
                         "layers": kid(p, "layers")[1:]})
        fps.append({"ref": props.get("Reference"), "value": props.get("Value"), "lcsc": props.get("LCSC"), "lib": f[1],
                    "name": f[1].split(":")[-1], "layer": val(f, "layer"), "x": x, "y": y, "rot": rot % 360,
                    "attr": (kid(f, "attr") or [])[1:], "pads": pads})
    vias = []
    for v in kids(t, "via"):
        at = kid(v, "at")
        vias.append((float(at[1]), float(at[2]), float(val(v, "drill"))))
    return fps, vias


def drill_hits(path):
    tools, cur, out = {}, None, []
    for line in open(path):
        line = line.strip()
        m = re.match(r"T(\d+)C([\d.]+)", line)
        if m:
            tools[m.group(1)] = float(m.group(2))
            continue
        m = re.match(r"T(\d+)$", line)
        if m:
            cur = tools.get(m.group(1))
            continue
        m = re.match(r"X(-?[\d.]+)Y(-?[\d.]+)", line)
        if m:
            out.append((float(m.group(1)), -float(m.group(2)), cur))
    return out


def geometry(path, drop_attributes):
    """Gerber/drill text without dates and tool names; with drop_attributes also without X2 attribute lines."""
    skip = re.compile(r"CreationDate|GenerationSoftware|Created by|DRILL file")
    attr = re.compile(r"^(%T[FAOD]|G04)")
    return [ln for ln in open(path, encoding="utf-8", errors="replace").read().splitlines()
            if not skip.search(ln) and not (drop_attributes and attr.search(ln))]


# JLCPCB's own footprints (EasyEDA library, read 2026-12-19) compared with the KiCad footprints, pad 1 to pad 1:
# degrees to add so that KiCad's 0 deg equals JLCPCB's 0 deg. Same values as the community rotation tables.
JLC_OFFSET = [(r"^SOT-23", 180), (r"^SOIC-", 270)]
# value -> (LCSC number, text the footprint name must contain)
BOM_EXPECT = {"100nF": ("C14663", "0603"), "1uF": ("C15849", "0603"), "4.7uF": ("C1779", "0805"), "1N4148W": ("C81598", "SOD-123"),
              "PTC 0.75A 6V": ("C883127", "1206"), "SK6812MINI-E": ("C5149201", "SK6812MINI-E"), "33": ("C23140", "0603"),
              "4.7k": ("C23162", "0603"), "74AHCT1G125": ("C12494", "SOT-23-5"), "AS5600-ASOT": ("C55240803", "SOIC-8")}
SOCKET_LCSC = "C41430893"


def read_csv(path):
    return list(csv.DictReader(io.open(path, encoding="utf-8-sig")))


def fab(board, kdir, fabdir):
    fps, vias = load_board(board)
    byref = {f["ref"]: f for f in fps}
    jl, pw = os.path.join(fabdir, "jlcpcb"), os.path.join(fabdir, "pcbway")

    # --- Gerbers and drill files: KiCad's export against fab/jlcpcb, then fab/pcbway against fab/jlcpcb
    diff, n = [], 0
    for name in sorted(os.listdir(kdir)):
        if not re.search(r"\.(g..?|drl)$", name) or name.endswith(".gbrjob"):
            continue
        n += 1
        other = os.path.join(jl, "gerbers", name)
        if not os.path.exists(other) or geometry(os.path.join(kdir, name), False) != geometry(other, False):
            diff.append(name)
    check("JLCPCB Gerber and drill files equal KiCad's own export of this board", n == 13 and not diff,
          "%d files compared line by line%s" % (n, ("; differ: " + ", ".join(diff)) if diff else ""))
    diff = []
    for name in sorted(os.listdir(os.path.join(jl, "gerbers"))):
        if name.endswith((".drl", ".gbrjob")):
            continue
        other = os.path.join(pw, "gerbers", re.sub(r"\.[a-z0-9]+$", ".gbr", name))
        if not os.path.exists(other) or geometry(os.path.join(jl, "gerbers", name), True) != geometry(other, True):
            diff.append(name)
    jh = collections.Counter(drill_hits(os.path.join(jl, "gerbers", "videopad-PTH.drl")) + drill_hits(os.path.join(jl, "gerbers", "videopad-NPTH.drl")))
    ph = collections.Counter(drill_hits(os.path.join(pw, "gerbers", "videopad.drl")))
    check("PCBWay files carry the same geometry and drill hits as the JLCPCB files", not diff and jh == ph,
          "11 layers, %d holes%s" % (sum(jh.values()), ("; differ: " + ", ".join(diff)) if diff else ""))
    for house, folder in (("jlcpcb", jl), ("pcbway", pw)):
        z = zipfile.ZipFile(os.path.join(folder, "videopad-%s-gerbers.zip" % house))
        bad = [i.filename for i in z.infolist()
               if not os.path.exists(os.path.join(folder, "gerbers", os.path.basename(i.filename)))
               or z.read(i) != open(os.path.join(folder, "gerbers", os.path.basename(i.filename)), "rb").read()]
        missing = set(os.listdir(os.path.join(folder, "gerbers"))) - {os.path.basename(i.filename) for i in z.infolist()}
        check("%s zip holds exactly the files in its gerbers folder" % house, not bad and not missing, "%d files" % len(z.infolist()))

    # --- drill hits against the board (own parser, no KiCad code)
    want = [(p["x"], p["y"], p["drill"]) for f in fps for p in f["pads"] if p["drill"]] + list(vias)
    grid = collections.defaultdict(list)
    for (x, y, d), c in jh.items():
        grid[(round(x * 100), round(y * 100))] += [d] * c
    unmatched = []
    for x, y, d in want:                       # match within 0.01 mm
        cx, cy = round(x * 100), round(y * 100)
        cell = next((k for k in ((cx + i, cy + j) for i in (-1, 0, 1) for j in (-1, 0, 1)) if d in grid.get(k, [])), None)
        if cell is None:
            unmatched.append("%.3f,%.3f d%.2f" % (x, y, d))
        else:
            grid[cell].remove(d)
    extra = sum(len(v) for v in grid.values())
    sizes = collections.Counter(d for (_, _, d), c in jh.items() for _ in range(c))
    check("every drill hit is a hole on the board and every board hole is drilled", not unmatched and not extra,
          "%d holes: %s%s" % (sum(jh.values()), ", ".join("%dx%.2f" % (c, d) for d, c in sorted(sizes.items())),
                              ("; board holes not drilled: %s; extra hits: %d" % (unmatched[:5], extra)) if unmatched or extra else ""))

    # --- placement files
    kpos = {r["Ref"]: r for r in read_csv(os.path.join(kdir, "pos.csv"))}
    fitted = sorted(f["ref"] for f in fps if "dnp" not in f["attr"] and "exclude_from_bom" not in f["attr"])
    for house, folder, cols in (("jlcpcb", jl, ("Designator", "Mid X", "Mid Y", "Layer", "Rotation")),
                                ("pcbway", pw, ("Ref", "PosX", "PosY", "Side", "Rot"))):
        rows = {r[cols[0]]: r for r in read_csv(os.path.join(folder, "videopad-%s-cpl.csv" % house))}
        errs = []
        if sorted(rows) != fitted:
            errs.append("rows differ from fitted parts: %s" % sorted(set(rows) ^ set(fitted))[:8])
        worst = 0.0
        for ref, r in rows.items():
            f = byref.get(ref)
            if f is None:
                continue
            x, y, side, rot = float(r[cols[1]]), -float(r[cols[2]]), r[cols[3]].lower(), float(r[cols[4]]) % 360
            if ref.startswith("SW"):
                # the footprint is the switch (top); the assembled part is the socket on the bottom,
                # centred between its two 3.0 mm holes. Pads and holes are the same after half a turn, the body is not:
                # only one way round leaves the switch centre hole free (JLCPCB footprint C41430893, Kailh outline).
                # PCBWay has no library zero for this part, so there both values pass.
                holes = [p for p in f["pads"] if p["type"] == "np_thru_hole" and p["drill"] == 3.0]
                ex, ey, eside = sum(p["x"] for p in holes) / 2, sum(p["y"] for p in holes) / 2, "bottom"
                ok_rot = {(180 - f["rot"]) % 360}
                if house != "jlcpcb":
                    ok_rot.add((-f["rot"]) % 360)
            else:
                ex, ey, eside = f["x"], f["y"], ("bottom" if f["layer"] == "B.Cu" else "top")
                k = kpos[ref]
                if abs(float(k["PosX"]) - ex) > 0.001 or abs(-float(k["PosY"]) - ey) > 0.001 or k["Side"] != eside:
                    errs.append("%s: KiCad's own placement export disagrees with the board file" % ref)
                if house == "jlcpcb":
                    off = next((o for pat, o in JLC_OFFSET if re.search(pat, f["name"])), 0)
                    ok_rot = {((180 - f["rot"]) if eside == "bottom" else f["rot"]) % 360}
                    ok_rot = {(a + off) % 360 for a in ok_rot}
                    if len(f["pads"]) == 2 and not re.search(r"^(D_|LED|CP_)", f["name"]):
                        ok_rot |= {(a + 180) % 360 for a in ok_rot}        # unpolarised two-pad part
                else:
                    ok_rot = {float(k["Rot"]) % 360}
            d = math.hypot(x - ex, y - ey)
            worst = max(worst, d)
            if d > 0.01:
                errs.append("%s at (%.3f, %.3f), expected (%.3f, %.3f)" % (ref, x, y, ex, ey))
            if side != eside:
                errs.append("%s on %s, expected %s" % (ref, side, eside))
            if rot not in ok_rot:
                errs.append("%s rotation %g, expected %s" % (ref, rot, sorted(ok_rot)))
        check("%s placement file: every fitted part once, right side, position and rotation" % house, not errs,
              "; ".join(errs[:6]) or "%d rows, largest position offset %.4f mm" % (len(rows), worst))

    # --- BOM
    for house, folder, cols in (("jlcpcb", jl, ("Designator", "LCSC Part #")), ("pcbway", pw, ("*Designator", None))):
        seen, errs = collections.Counter(), []
        for r in read_csv(os.path.join(folder, "videopad-%s-bom.csv" % house)):
            for ref in [t.strip() for t in r[cols[0]].split(",") if t.strip()]:
                seen[ref] += 1
                f = byref.get(ref)
                if f is None:
                    errs.append("%s is not on the board" % ref)
                    continue
                if cols[1]:
                    want_lcsc, pkg = (SOCKET_LCSC, "Hotswap") if ref.startswith("SW") else BOM_EXPECT.get(f["value"], (None, ""))
                    if r[cols[1]] != want_lcsc or f["lcsc"] != want_lcsc:
                        errs.append("%s: LCSC %s in BOM, %s on board, expected %s" % (ref, r[cols[1]], f["lcsc"], want_lcsc))
                    if pkg not in f["name"]:
                        errs.append("%s: footprint %s does not suit %s" % (ref, f["name"], want_lcsc))
        if sorted(seen) != fitted or any(c != 1 for c in seen.values()):
            errs.append("references differ from fitted parts: %s" % sorted(set(seen) ^ set(fitted))[:8])
        check("%s BOM: every fitted part exactly once, U1/J2/J3 absent%s" % (house, ", LCSC number matches value and footprint" if cols[1] else ""),
              not errs, "; ".join(errs[:6]) or "%d parts" % len(seen))


# ------------------------------------------------------------------ pads (optional, gerbonara)
def pads(board, gdir):
    from gerbonara import GerberFile
    from gerbonara.graphic_objects import Flash
    from gerbonara.utils import MM
    fps, _ = load_board(board)
    names = {"F.Cu": "F_Cu.gtl", "B.Cu": "B_Cu.gbl", "F.Paste": "F_Paste.gtp", "B.Paste": "B_Paste.gbp"}
    grid = {}
    for layer, name in names.items():
        g = grid[layer] = {}
        for o in GerberFile.open(os.path.join(gdir, "videopad-" + name)).objects:
            if isinstance(o, Flash):
                (x0, y0), (x1, y1) = o.bounding_box(MM)
                g.setdefault((round((x0 + x1) * 50), round(-(y0 + y1) * 50)), []).append((x1 - x0, y1 - y0))
    n, bad = 0, []
    for f in fps:
        for p in f["pads"]:
            w, h = p["size"] if p["rot"] % 180 == 0 else p["size"][::-1]
            for layer in p["layers"]:
                for lay in (["F.Cu", "B.Cu"] if layer == "*.Cu" else [layer]):
                    if lay not in grid or (p["type"] == "np_thru_hole" and lay.endswith("Cu")):
                        continue
                    n += 1
                    cx, cy = round(p["x"] * 100), round(p["y"] * 100)
                    found = [s for dx in (-1, 0, 1) for dy in (-1, 0, 1) for s in grid[lay].get((cx + dx, cy + dy), [])]
                    if not any(p["shape"] == "custom" or (abs(s[0] - w) < 0.011 and abs(s[1] - h) < 0.011) for s in found):
                        bad.append("%s pad %s on %s" % (f["ref"], p["num"], lay))
    check("every pad on the board is in the Gerbers at the same place and size (read with gerbonara)", not bad,
          "; ".join(bad[:6]) or "%d pad/layer pairs" % n)


if __name__ == "__main__":
    cmds = {"netcmp": netcmp, "zones": zones, "reports": reports, "fab": fab, "pads": pads}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        sys.exit(__doc__)
    cmds[sys.argv[1]](*sys.argv[2:])
    sys.exit(1 if FAILS else 0)
