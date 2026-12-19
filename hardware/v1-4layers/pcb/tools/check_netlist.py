#!/usr/bin/env python3
"""Circuit-logic check for VideoPad rev A, from the schematic netlist and the board file.

usage: check_netlist.py NETLIST.net BOARD.kicad_pcb
  NETLIST.net: `kicad-cli sch export netlist --format kicadsexpr -o NETLIST.net videopad.kicad_sch`

Shares no code with KiCad or Kelvin: it reads both files with its own small parser and tests the
design intent written down in docs/spec.md. Prints one line per check, exits 1 if any check fails.
Normally run through tools/verify.sh.
"""
import math
import re
import sys

# ---------------------------------------------------------------- reference data (docs/spec.md, datasheets)
# Pico 2 module pin -> name (Raspberry Pi Pico 2 datasheet, pinout diagram). GND pins: 3 8 13 18 23 28 38.
PICO = {1: "GP0", 2: "GP1", 4: "GP2", 5: "GP3", 6: "GP4", 7: "GP5", 9: "GP6", 10: "GP7", 11: "GP8", 12: "GP9",
        14: "GP10", 15: "GP11", 16: "GP12", 17: "GP13", 19: "GP14", 20: "GP15", 21: "GP16", 22: "GP17",
        24: "GP18", 25: "GP19", 26: "GP20", 27: "GP21", 29: "GP22", 30: "RUN", 31: "GP26", 32: "GP27",
        33: "AGND", 34: "GP28", 35: "ADC_VREF", 36: "3V3", 37: "3V3_EN", 39: "VSYS", 40: "VBUS"}
PICO_GND = {3, 8, 13, 18, 23, 28, 38}
# RP2350 datasheet, GPIO function table (F2 = UART, F3 = I2C): which GPIO may carry which signal.
I2C0_SDA = {0, 4, 8, 12, 16, 20}
I2C0_SCL = {1, 5, 9, 13, 17, 21}
UART0_TX = {0, 12, 16, 28}
UART0_RX = {1, 13, 17}
ROW_GP = [2, 3, 4, 5, 6, 7]                 # spec 3.3: rows R0..R5
COL_GP = [8, 9, 10, 11, 12, 13, 14, 15]     # spec 3.3: columns C0..C7
# spec 3.2: the legend expected at each (row, column)
MATRIX = [
    ["SMART INSRT", "APPND", "RIPL O/WR", "CLOSE UP", "PLACE ON TOP", "SRC O/WR", "IN", "OUT"],
    ["TRIM IN", "TRIM OUT", "ROLL", "SLIP SRC", "SLIP DEST", "TRANS DUR", "CUT", "DIS"],
    ["SMTH CUT", "ESC", "SYNC BIN", "AUDIO LEVEL", "FULL VIEW", "TRANS", "SPLIT", "SNAP"],
    ["RIPL DEL", "CAM 7", "CAM 8", "CAM 9", "LIVE O/WR", "CAM 4", "CAM 5", "CAM 6"],
    ["VIDEO ONLY", "CAM 1", "CAM 2", "CAM 3", "AUDIO ONLY", "STOP/PLAY", "SOURCE", "TIMELINE"],
    ["SHTL", "JOG", "SCRL", "FN"],
]
N_KEYS = 44
LED_PINS = {"1": "VSS", "2": "DIN", "3": "VDD", "4": "DOUT"}     # SK6812MINI-E as numbered by the footprint
MAX_CAP_LED_MM = 4.0      # 100 nF pad to LED VDD pad, centre to centre
MAX_CAP_IC_MM = 5.0       # decoupling cap pad to chip supply pad
USB_CAP_LIMIT_UF = 10.0   # USB 2.0: at most 10 uF visible on VBUS at plug-in

# ---------------------------------------------------------------- tiny s-expression reader
TOK = re.compile(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()"]+')


def parse(text):
    stack = [[]]
    for m in TOK.finditer(text):
        t = m.group(0)
        if t == "(":
            n = []
            stack[-1].append(n)
            stack.append(n)
        elif t == ")":
            stack.pop()
        elif t[0] == '"':
            stack[-1].append(t[1:-1].replace('\\"', '"').replace("\\\\", "\\"))
        else:
            stack[-1].append(t)
    return stack[0][0]


def kids(n, name):
    return [c for c in n if isinstance(c, list) and c and c[0] == name]


def kid(n, name):
    k = kids(n, name)
    return k[0] if k else None


def val(n, name, default=None):
    k = kid(n, name)
    return k[1] if k and len(k) > 1 else default


def load_netlist(path):
    t = parse(open(path, encoding="utf-8").read())
    comps = {}
    for c in kids(kid(t, "components"), "comp"):
        props = {val(p, "name"): val(p, "value") for p in kids(c, "property")}
        comps[val(c, "ref")] = {"value": val(c, "value"), "footprint": val(c, "footprint"),
                                "dnp": "dnp" in props, "lcsc": props.get("LCSC")}
    nets, pin_net = {}, {}
    for n in kids(kid(t, "nets"), "net"):
        name = val(n, "name")
        nodes = [(val(x, "ref"), val(x, "pin")) for x in kids(n, "node")]
        nets[name] = nodes
        for node in nodes:
            pin_net[node] = name
    return comps, nets, pin_net


def load_board(path):
    t = parse(open(path, encoding="utf-8").read())
    fps = {}
    for f in kids(t, "footprint"):
        at = kid(f, "at")
        x, y = float(at[1]), float(at[2])
        rot = math.radians(float(at[3]) if len(at) > 3 else 0.0)
        props = {p[1]: p[2] for p in kids(f, "property")}
        pads = []
        for p in kids(f, "pad"):
            pa = kid(p, "at")
            px, py = float(pa[1]), float(pa[2])
            net = kid(p, "net")
            pads.append({"num": p[1], "x": x + px * math.cos(rot) + py * math.sin(rot),
                         "y": y - px * math.sin(rot) + py * math.cos(rot), "net": net[-1] if net else None})
        fps[props.get("Reference")] = {"layer": val(f, "layer"), "x": x, "y": y, "pads": pads,
                                       "attr": (kid(f, "attr") or [])[1:], "lib": f[1]}
    return fps


# ---------------------------------------------------------------- checks
results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(("PASS  " if ok else "FAIL  ") + name + ((" : " + detail) if detail else ""))


def numbered(prefix, comps):
    return sorted((r for r in comps if re.fullmatch(prefix + r"\d+", r)), key=lambda r: int(r[len(prefix):]))


def main(netlist_path, board_path):
    comps, nets, pin_net = load_netlist(netlist_path)
    fps = load_board(board_path)

    def net(ref, pin):
        return pin_net.get((ref, str(pin)))

    def pad(ref, num):
        return next(p for p in fps[ref]["pads"] if p["num"] == str(num))

    def dist(a, b):
        return math.hypot(a["x"] - b["x"], a["y"] - b["y"])

    # ---- 0. board and schematic agree (own comparison, independent of the DRC parity test)
    bad = []
    for ref, fp in fps.items():
        for p in fp["pads"]:
            if not p["num"]:
                continue
            want, have = net(ref, p["num"]), p["net"]
            # a pin with nothing on it gets a private "unconnected-(...)" net; its exact name does not matter
            if want and len(nets[want]) == 1 and (have or "").startswith("unconnected-"):
                continue
            if (want or have) and want != have:
                bad.append("%s.%s board=%s schematic=%s" % (ref, p["num"], p["net"], want))
    missing = sorted(set(comps) - set(fps)) + sorted(r for r in set(fps) - set(comps) if r)
    check("board pad nets equal schematic nets", not bad and not missing,
          "%d parts, %d pad/net pairs compared%s" % (len(comps), sum(len(v) for v in nets.values()),
                                                     ("; " + "; ".join((bad + missing)[:8])) if bad or missing else ""))

    # ---- 1. key matrix
    sws, diodes = numbered("SW", comps), numbered("D", comps)
    check("44 switches and 44 diodes", len(sws) == N_KEYS and len(diodes) == N_KEYS, "%d / %d" % (len(sws), len(diodes)))
    rows = {"/ROW%d" % i: i for i in range(6)}
    cols = {"/COL%d" % i: i for i in range(8)}
    pos, errs = {}, []
    for sw in sws:
        n = sw[2:]
        a, b = net(sw, 1), net(sw, 2)
        row_net = a if a in rows else b if b in rows else None
        k_net = b if row_net == a else a
        if row_net is None:
            errs.append(sw + " has no pin on a row")
            continue
        members = set(nets.get(k_net, []))
        diode = [r for r, _ in members if r.startswith("D")]
        if len(members) != 2 or len(diode) != 1:
            errs.append("%s: net %s should hold exactly the switch and one diode, holds %s" % (sw, k_net, sorted(members)))
            continue
        d = diode[0]
        if d != "D" + n:
            errs.append("%s is paired with %s, expected D%s" % (sw, d, n))
        if net(d, 2) != k_net:          # pin 2 = anode
            errs.append("%s anode (pin 2) is not on the switch side" % d)
        if net(d, 1) not in cols:       # pin 1 = cathode
            errs.append("%s cathode (pin 1) is on %s, not a column" % (d, net(d, 1)))
            continue
        pos[sw] = (rows[row_net], cols[net(d, 1)])
    check("every key: row -> switch -> diode anode, cathode -> column", not errs and len(pos) == N_KEYS,
          "; ".join(errs[:6]) or "44 keys, one diode each")
    check("44 unique row/column positions", len(set(pos.values())) == N_KEYS == len(pos), "%d distinct" % len(set(pos.values())))
    wrong = []
    for sw, (r, c) in pos.items():
        want = MATRIX[r][c] if c < len(MATRIX[r]) else None
        if comps[sw]["value"] != want:
            wrong.append("%s '%s' at R%dC%d, spec says '%s'" % (sw, comps[sw]["value"], r, c, want))
    check("each legend sits at the row/column the spec gives", not wrong, "; ".join(wrong[:6]) or "matches spec 3.2")
    for name, table in (("row", ROW_GP), ("column", COL_GP)):
        bad = []
        for i, gp in enumerate(table):
            pin = next(p for p, g in PICO.items() if g == "GP%d" % gp)
            netname = "/%s%d" % ("ROW" if name == "row" else "COL", i)
            if net("U1", pin) != netname:
                bad.append("%s is on %s, expected Pico pin %d (GP%d)" % (netname, net("U1", pin), pin, gp))
            extra = [r for r, _ in nets.get(netname, []) if r[0] not in ("S", "D") and r != "U1"]
            if extra:
                bad.append("%s also touches %s" % (netname, extra))
        check("%ss reach the Pico pins in the spec" % name, not bad, "; ".join(bad) or
              ", ".join("GP%d" % g for g in table))

    # ---- 2. LED chain
    leds = numbered("LED", comps)
    errs = []
    if len(leds) != N_KEYS:
        errs.append("%d LEDs" % len(leds))
    for i, led in enumerate(leds, 1):
        if net(led, 1) != "GND":
            errs.append("%s VSS on %s" % (led, net(led, 1)))
        if net(led, 3) != "+5V":
            errs.append("%s VDD on %s" % (led, net(led, 3)))
        din, dout = net(led, 2), net(led, 4)
        want_in = set([(led, "2"), ("R1", "2")] if i == 1 else [(led, "2"), ("LED%d" % (i - 1), "4")])
        if set(nets.get(din, [])) != want_in:
            errs.append("%s DIN net %s holds %s" % (led, din, sorted(nets.get(din, []))))
        if i == len(leds) and len(nets.get(dout, [])) != 1:
            errs.append("last LED DOUT should be open, holds %s" % nets.get(dout))
    check("LED chain: R1 -> LED1 -> ... -> LED44, no break, fork or loop; each on +5V and GND", not errs,
          "; ".join(errs[:6]) or "44 LEDs in order, LED44 DOUT open")
    drv = []
    if set(nets.get("/LED_DATA_3V3", [])) != {("U1", "24"), ("U2", "2")}:
        drv.append("LED_DATA_3V3 holds %s" % nets.get("/LED_DATA_3V3"))
    if set(nets.get("/LED_DATA_5V", [])) != {("U2", "4"), ("R1", "1")}:
        drv.append("LED_DATA_5V holds %s" % nets.get("/LED_DATA_5V"))
    if PICO[24] != "GP18":
        drv.append("pin table")
    if (net("U2", 1), net("U2", 3), net("U2", 5)) != ("GND", "GND", "+5V"):
        drv.append("U2 OE/GND/VCC on %s" % ((net("U2", 1), net("U2", 3), net("U2", 5)),))
    if comps["R1"]["value"] != "33":
        drv.append("R1 is %s" % comps["R1"]["value"])
    check("LED data: GP18 -> U2 pin 2 (A), U2 pin 4 (Y) -> R1 33R -> LED1; U2 OE low, supply +5V", not drv, "; ".join(drv))

    caps5 = [r for r in comps if r.startswith("C") and {net(r, 1), net(r, 2)} == {"+5V", "GND"}]
    far, worst = [], 0.0
    for led in leds:
        vdd = pad(led, 3)
        d = min(dist(vdd, p) for c in caps5 for p in fps[c]["pads"] if p["net"] == "+5V")
        worst = max(worst, d)
        if d > MAX_CAP_LED_MM:
            far.append("%s %.2f mm" % (led, d))
    check("each LED has a +5V/GND capacitor within %.1f mm of its VDD pad" % MAX_CAP_LED_MM, not far,
          "; ".join(far[:6]) or "farthest %.2f mm" % worst)

    # ---- 3. power
    errs = []
    if set(nets.get("/VBUS", [])) != {("U1", "40"), ("F1", "1")}:
        errs.append("VBUS holds %s" % nets.get("/VBUS"))
    if net("F1", 2) != "+5V":
        errs.append("F1 pin 2 on %s" % net("F1", 2))
    if net("U1", 36) != "+3V3":
        errs.append("Pico pin 36 on %s" % net("U1", 36))
    for p in PICO_GND:
        if net("U1", p) != "GND":
            errs.append("Pico pin %d on %s" % (p, net("U1", p)))
    on5 = sorted({r for r, _ in nets["+5V"] if not r.startswith(("C", "LED"))})
    if on5 != ["F1", "U2"]:
        errs.append("+5V also feeds %s" % on5)
    on3 = sorted({r for r, _ in nets["+3V3"]})
    if on3 != ["C45", "C46", "J3", "R2", "R3", "U1", "U3"]:
        errs.append("+3V3 holds %s" % on3)
    check("power: VBUS -> F1 -> +5V (LEDs, U2 only); 3V3 from Pico pin 36; all 7 Pico grounds tied", not errs, "; ".join(errs))

    as5600 = {1: "+3V3", 2: "+3V3", 4: "GND", 6: "/I2C_SDA", 7: "/I2C_SCL", 8: "GND"}
    errs = ["U3 pin %d on %s, expected %s" % (p, net("U3", p), n) for p, n in as5600.items() if net("U3", p) != n]
    for p in (3, 5):
        if len(nets.get(net("U3", p), [])) != 1:
            errs.append("U3 pin %d should be open" % p)
    for r, sig in (("R2", "/I2C_SDA"), ("R3", "/I2C_SCL")):
        if {net(r, 1), net(r, 2)} != {"+3V3", sig} or comps[r]["value"] != "4.7k":
            errs.append("%s pull-up wrong" % r)
    check("AS5600: VDD5V+VDD3V3 on 3.3 V, GND, DIR low, OUT/PGO open, 4.7k pull-ups on SDA and SCL", not errs, "; ".join(errs))

    errs, near = [], []
    for ref, pin, rail in (("U2", 5, "+5V"), ("U3", 1, "+3V3"), ("U3", 2, "+3V3")):
        supply = pad(ref, pin)
        d = min((dist(supply, p), c) for c in comps if c.startswith("C") for p in fps[c]["pads"]
                if p["net"] == rail and {q["net"] for q in fps[c]["pads"]} == {rail, "GND"})
        if d[0] > MAX_CAP_IC_MM:
            errs.append("%s pin %d: nearest cap %s at %.2f mm" % (ref, pin, d[1], d[0]))
        else:
            near.append("%s.%d %s %.2f mm" % (ref, pin, d[1], d[0]))
    check("decoupling capacitor within %.1f mm of U2 and U3 supply pins" % MAX_CAP_IC_MM, not errs, "; ".join(errs or near))

    def uf(v):
        m = re.fullmatch(r"([\d.]+)\s*(n|u|µ)F", v)
        return float(m.group(1)) * (0.001 if m.group(2) == "n" else 1.0)
    total = sum(uf(comps[c]["value"]) for c in caps5)
    check("capacitance on the USB 5 V supply is under %.0f uF" % USB_CAP_LIMIT_UF, total <= USB_CAP_LIMIT_UF,
          "%.1f uF in %d capacitors" % (total, len(caps5)))

    # ---- 4. Pico pin functions
    def gp(netname):
        pins = [int(p) for r, p in nets[netname] if r == "U1"]
        return int(PICO[pins[0]][2:]) if len(pins) == 1 and PICO[pins[0]].startswith("GP") else None
    errs = []
    for netname, allowed, what in (("/I2C_SDA", I2C0_SDA, "I2C0 SDA"), ("/I2C_SCL", I2C0_SCL, "I2C0 SCL"),
                                   ("/UART_TX", UART0_TX, "UART0 TX"), ("/UART_RX", UART0_RX, "UART0 RX")):
        g = gp(netname)
        if g not in allowed:
            errs.append("%s is on GP%s, allowed: %s" % (what, g, sorted(allowed)))
    for netname, g in (("/I2C_SDA", 16), ("/I2C_SCL", 17), ("/UART_TX", 0), ("/UART_RX", 1), ("/LED_DATA_3V3", 18),
                       ("/GP22", 22), ("/GP27", 27), ("/GP28", 28)):
        if gp(netname) != g:
            errs.append("%s is on GP%s, spec says GP%d" % (netname, gp(netname), g))
    if net("U1", 30) != "/RUN" or ("J3", "6") not in nets["/RUN"]:
        errs.append("RUN not on J3 pin 6")
    check("Pico pins: I2C0 on GP16/17, UART0 on GP0/1, LED data on GP18 (PIO, any pin), J3 as in the spec", not errs, "; ".join(errs))
    used = {p for r, p in pin_net if r == "U1" and len(nets[pin_net[(r, p)]]) > 1}
    open_pins = sorted(PICO[int(p)] for r, p in pin_net if r == "U1" and p not in used)
    check("unused Pico pins are only ones allowed to float", set(open_pins) <= {"GP19", "GP20", "GP21", "GP26", "AGND",
          "ADC_VREF", "3V3_EN", "VSYS"}, ", ".join(open_pins))

    # ---- 5. fitted / not fitted
    dnp = sorted(r for r, c in comps.items() if c["dnp"])
    check("not fitted by the assembler: U1, J2, J3 only", dnp == ["J2", "J3", "U1"], ", ".join(dnp))
    no_lcsc = sorted(r for r, c in comps.items() if not c["dnp"] and not c["lcsc"] and not r.startswith("H"))
    check("every fitted part has an LCSC number", not no_lcsc, ", ".join(no_lcsc[:10]))

    print("\n%d checks, %d failed" % (len(results), results.count(False)))
    return 0 if all(results) else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
