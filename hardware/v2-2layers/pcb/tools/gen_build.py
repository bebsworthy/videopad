"""Emit build.js: kelvin.build spec for the VideoPad board (parts, nets, anchors)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from layout import *

parts, nets, anchors, bottom = [], {}, {}, []
def net(n, *pins): nets.setdefault(n, []).extend(pins)

FP_SW = {1: "VideoPad:VP_MX_Hotswap_1.00u", 1.25: "VideoPad:VP_MX_Hotswap_1.25u", 1.5: "VideoPad:VP_MX_Hotswap_1.50u", 2.75: "VideoPad:VP_MX_Hotswap_2.75u_Stab"}
order = led_order()
for i, (name, x, y, w, r, c) in enumerate(KEYS):
    n = i + 1
    parts += [
        {"ref": f"SW{n}", "symbol": "Switch:SW_Push", "footprint": FP_SW[w], "value": name},
        {"ref": f"D{n}", "symbol": "Device:D", "footprint": "Diode_SMD:D_SOD-123", "value": "1N4148W"},
    ]
    net(f"ROW{r}", f"SW{n}.1")
    net(f"K{n}", f"SW{n}.2", f"D{n}.A")
    net(f"COL{c}", f"D{n}.K")
    X, Y = A(x, y)
    anchors[f"SW{n}"] = [X, Y, 180]
    anchors[f"D{n}"] = [round(X-6.7, 4), round(Y-2.5, 4), 0]
    bottom.append(f"D{n}")
# LEDs in chain order
for j, i in enumerate(order):
    n = j + 1
    name, x, y, w, r, c = KEYS[i]
    parts += [
        {"ref": f"LED{n}", "symbol": "LED:SK6812MINI-E", "footprint": "LED_SMD:LED_SK6812MINI-E_3.2x2.8mm_P1.5mm_ReverseMount", "value": "SK6812MINI-E"},
        {"ref": f"C{n}", "symbol": "Device:C", "footprint": "Capacitor_SMD:C_0603_1608Metric", "value": "100nF"},
    ]
    net("+5V", f"LED{n}.VDD", f"C{n}.1"); net("GND", f"LED{n}.VSS", f"C{n}.2")
    net(f"LED_D{n}", f"LED{n}.DIN")
    if n < 44: net(f"LED_D{n+1}", f"LED{n}.DOUT")
    X, Y = A(x, y)
    anchors[f"LED{n}"] = [X, round(Y-5.08, 4), 180]   # DIN on the left, DOUT on the right
    anchors[f"C{n}"] = [round(X+5.3, 4), round(Y-3.6, 4), 90]     # beside the VDD pad
    bottom += [f"LED{n}", f"C{n}"]

# Pico 2 and support
pico_X, pico_Y = A(BOARD[0] + 25.5 + 0.6, PICO_Y)   # USB end at the left board edge (case opening)
parts += [
    {"ref": "U1", "symbol": "MCU_Module:RaspberryPi_Pico", "footprint": "Module:RaspberryPi_Pico_Common_Unspecified", "value": "Raspberry Pi Pico 2"},
    {"ref": "U2", "symbol": "74xGxx:74AHCT1G125", "footprint": "Package_TO_SOT_SMD:SOT-23-5", "value": "74AHCT1G125"},
    {"ref": "R1", "symbol": "Device:R", "footprint": "Resistor_SMD:R_0603_1608Metric", "value": "33"},
    {"ref": "R2", "symbol": "Device:R", "footprint": "Resistor_SMD:R_0603_1608Metric", "value": "4.7k"},
    {"ref": "R3", "symbol": "Device:R", "footprint": "Resistor_SMD:R_0603_1608Metric", "value": "4.7k"},
    {"ref": "U3", "symbol": "kelvin-parts:AS5600", "footprint": "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "value": "AS5600-ASOT"},
    {"ref": "C45", "symbol": "Device:C", "footprint": "Capacitor_SMD:C_0603_1608Metric", "value": "100nF"},
    {"ref": "C46", "symbol": "Device:C", "footprint": "Capacitor_SMD:C_0603_1608Metric", "value": "1uF"},
    {"ref": "C47", "symbol": "Device:C", "footprint": "Capacitor_SMD:C_0805_2012Metric", "value": "4.7uF"},   # total on USB power stays under 10 uF
    {"ref": "F1", "symbol": "Device:Polyfuse", "footprint": "Fuse:Fuse_1206_3216Metric", "value": "PTC 0.75A 6V"},
    {"ref": "C49", "symbol": "Device:C", "footprint": "Capacitor_SMD:C_0603_1608Metric", "value": "100nF"},
    {"ref": "J2", "symbol": "Connector_Generic:Conn_01x03", "footprint": "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical", "value": "UART_DEBUG"},
    {"ref": "J3", "symbol": "Connector_Generic:Conn_01x06", "footprint": "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical", "value": "EXPANSION"},
]
rows_gp = [4, 5, 6, 7, 9, 10]; cols_gp = [11, 12, 14, 15, 16, 17, 19, 20]
for r, p in enumerate(rows_gp): net(f"ROW{r}", f"U1.{p}")
for c, p in enumerate(cols_gp): net(f"COL{c}", f"U1.{p}")
net("VBUS", "U1.40", "F1.1")          # USB power, before the resettable fuse
net("+5V", "F1.2", "U2.5", "C47.1", "C49.1")
net("+3V3", "U1.36", "R2.1", "R3.1", "J3.1", "U3.1", "U3.2", "C45.1", "C46.1")
net("GND", "U1.GND[*]", "U2.3", "U2.1", "C45.2", "C46.2", "C47.2", "C49.2", "J2.3", "J3.2", "U3.4", "U3.8")
net("I2C_SDA", "U1.21", "R2.2", "U3.6")
net("I2C_SCL", "U1.22", "R3.2", "U3.7")
net("LED_DATA_3V3", "U1.24", "U2.2")
net("LED_DATA_5V", "U2.4", "R1.1")
net("LED_D1", "R1.2")
net("UART_TX", "U1.1", "J2.1"); net("UART_RX", "U1.2", "J2.2")
net("GP27", "U1.32", "J3.3"); net("GP28", "U1.34", "J3.4"); net("GP22", "U1.29", "J3.5"); net("RUN", "U1.30", "J3.6")

anchors["U1"] = [pico_X, pico_Y, 270]
bx = pico_X + 25.5 + 23.5       # east of the Pico footprint's (Pico W) antenna keep-out
hx = A(COLX_GAP[0], PICO_Y)[0]    # H1 x
anchors.update({
    "U2": [round(bx+3, 3), round(pico_Y-6, 3), 0], "C49": [round(bx+3, 3), round(pico_Y-9.5, 3), 0], "R1": [round(bx+8.5, 3), round(pico_Y-6, 3), 0],
    "R2": [round(bx+3, 3), round(pico_Y+3, 3), 0], "R3": [round(bx+3, 3), round(pico_Y+6, 3), 0],
    "C47": [round(bx+8, 3), round(pico_Y-9.5, 3), 0],
    "J2": [round(bx+16, 3), round(pico_Y, 3), 90], "J3": [round(bx+28, 3), round(pico_Y, 3), 90],
})
anchors["F1"] = [round(pico_X-21.6, 3), round(pico_Y+13.2, 3), 180]   # just below Pico pin 40 (VBUS)
wx_, wy_ = A(*WHEEL); anchors["U3"] = [wx_, wy_, 0]
anchors["C45"] = [round(wx_-6.2, 3), round(wy_-1.9, 3), 0]; anchors["C46"] = [round(wx_-6.2, 3), round(wy_+0.6, 3), 0]
bottom += ["U1", "U2", "R1", "R2", "R3", "C47", "C49", "F1"]
for k, (hx, hy) in enumerate(HOLES):
    ref = f"H{k+1}"
    parts.append({"ref": ref, "symbol": "Mechanical:MountingHole", "footprint": "MountingHole:MountingHole_3.2mm_M3", "value": "M3"})
    X, Y = A(hx, hy); anchors[ref] = [X, Y, 0]

spec = {"parts": parts, "nets": nets, "rails": ["+5V", "+3V3", "GND"],
        "ignore": ["U1.39", "U1.35", "U1.33", "U3.5", "U3.3"],
        "board": {"size_mm": [round(BOARD[2]-BOARD[0], 3), round(BOARD[3]-BOARD[1], 3)], "anchors_mm": anchors}}
out = os.path.join(os.path.dirname(__file__), "build_spec.json")
json.dump({"spec": spec, "bottom": bottom, "wheel_abs": A(*WHEEL)}, open(out, "w"))
print(len(parts), "parts", len(nets), "nets", len(bottom), "bottom")
