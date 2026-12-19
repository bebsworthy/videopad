"""VideoPad key layout: single source of truth for PCB placement and the case.
Coordinates in mm, key centres, relative: left cluster col0 x=0, top key row y=0. y grows toward the user.
"""
import json
U = 19.05
GAP = 10.0                    # extra gap between clusters and between key row B and row C
LX = [0, U, 2*U]
MX0 = LX[2] + U + GAP
MX = [MX0 + i*U for i in range(4)]
RX0 = MX[3] + U + GAP
RX = [RX0 + i*U for i in range(3)]
RY = [0, U, 2*U+GAP, 3*U+GAP, 4*U+GAP, 5*U+GAP]

def span(x_left_col, units, start_u=0.0):
    """centre of a key `units` wide whose left edge is start_u units right of col's left edge"""
    left = x_left_col - U/2 + start_u*U
    return left + units*U/2

# name, x, y, width_u, row, col
KEYS = [
 ("SMART INSRT", LX[0], RY[0], 1, 0, 0), ("APPND", LX[1], RY[0], 1, 0, 1), ("RIPL O/WR", LX[2], RY[0], 1, 0, 2),
 ("CLOSE UP", LX[0], RY[1], 1, 0, 3), ("PLACE ON TOP", LX[1], RY[1], 1, 0, 4), ("SRC O/WR", LX[2], RY[1], 1, 0, 5),
 ("IN", span(LX[0],1.5), RY[2], 1.5, 0, 6), ("OUT", span(LX[0],1.5,1.5), RY[2], 1.5, 0, 7),
 ("TRIM IN", LX[0], RY[3], 1, 1, 0), ("TRIM OUT", LX[1], RY[3], 1, 1, 1), ("ROLL", LX[2], RY[3], 1, 1, 2),
 ("SLIP SRC", LX[0], RY[4], 1, 1, 3), ("SLIP DEST", LX[1], RY[4], 1, 1, 4), ("TRANS DUR", LX[2], RY[4], 1, 1, 5),
 ("CUT", LX[0], RY[5], 1, 1, 6), ("DIS", LX[1], RY[5], 1, 1, 7), ("SMTH CUT", LX[2], RY[5], 1, 2, 0),
 ("ESC", MX[0], RY[0], 1, 2, 1), ("SYNC BIN", MX[1], RY[0], 1, 2, 2), ("AUDIO LEVEL", MX[2], RY[0], 1, 2, 3), ("FULL VIEW", MX[3], RY[0], 1, 2, 4),
 ("TRANS", MX[0], RY[1], 1, 2, 5), ("SPLIT", MX[1], RY[1], 1, 2, 6), ("SNAP", MX[2], RY[1], 1, 2, 7), ("RIPL DEL", MX[3], RY[1], 1, 3, 0),
 ("CAM 7", MX[0], RY[2], 1, 3, 1), ("CAM 8", MX[1], RY[2], 1, 3, 2), ("CAM 9", MX[2], RY[2], 1, 3, 3), ("LIVE O/WR", MX[3], RY[2], 1, 3, 4),
 ("CAM 4", MX[0], RY[3], 1, 3, 5), ("CAM 5", MX[1], RY[3], 1, 3, 6), ("CAM 6", MX[2], RY[3], 1, 3, 7), ("VIDEO ONLY", MX[3], RY[3], 1, 4, 0),
 ("CAM 1", MX[0], RY[4], 1, 4, 1), ("CAM 2", MX[1], RY[4], 1, 4, 2), ("CAM 3", MX[2], RY[4], 1, 4, 3), ("AUDIO ONLY", MX[3], RY[4], 1, 4, 4),
 ("STOP/PLAY", span(MX[0],2.75), RY[5], 2.75, 4, 5), ("FN", span(MX[0],1.25,2.75), RY[5], 1.25, 5, 3),
 ("SOURCE", span(RX[0],1.5), RY[0], 1.5, 4, 6), ("TIMELINE", span(RX[0],1.5,1.5), RY[0], 1.5, 4, 7),
 ("SHTL", RX[0], RY[1], 1, 5, 0), ("JOG", RX[1], RY[1], 1, 5, 1), ("SCRL", RX[2], RY[1], 1, 5, 2),
]
assert len(KEYS) == 44
assert len({(k[4],k[5]) for k in KEYS}) == 44

WHEEL = (RX[1], (RY[2]+RY[5])/2)       # jog wheel centre
WHEEL_D = 58.0
ENC_HOLE_D = 42.0                      # PCB clearance hole for the encoder body (LPD3806: 38 mm)

KEY_MIN_X = min(k[1]-k[3]*U/2 for k in KEYS); KEY_MAX_X = max(k[1]+k[3]*U/2 for k in KEYS)
KEY_MIN_Y = RY[0]-U/2; KEY_MAX_Y = RY[5]+U/2
MARGIN = 5.0
BACK_STRIP = 26.0                      # behind the keys: Pico 2 lives here (bottom side)
BOARD = (KEY_MIN_X-MARGIN, KEY_MIN_Y-BACK_STRIP, KEY_MAX_X+MARGIN, KEY_MAX_Y+MARGIN)
# absolute KiCad coordinates: board top-left at (100,100)
OX = 100 - BOARD[0]; OY = 100 - BOARD[1]
def A(x, y): return (round(OX+x, 4), round(OY+y, 4))

COLX_GAP = [(LX[2]+MX[0])/2, (MX[3]+RX[0])/2]
ROWY_GAP = (RY[1]+RY[2])/2
PICO_Y = BOARD[1] + 3 + 21/2 + 0.5     # pico centre y (relative)
HOLES = [(COLX_GAP[0], PICO_Y), (COLX_GAP[1], PICO_Y), (KEY_MAX_X-4, PICO_Y),
         (COLX_GAP[0], ROWY_GAP), (COLX_GAP[1], ROWY_GAP), (LX[1], ROWY_GAP), ((MX[1]+MX[2])/2, ROWY_GAP),
         (COLX_GAP[0], RY[5]), (COLX_GAP[1], RY[5]), (KEY_MAX_X-4, KEY_MAX_Y-2), (KEY_MAX_X-4, ROWY_GAP+4)]

# LED chain: serpentine by physical row
def led_order():
    rows = {}
    for i,k in enumerate(KEYS):
        rows.setdefault(round(k[2],3), []).append(i)
    order = []
    for n,(y,idx) in enumerate(sorted(rows.items())):
        idx.sort(key=lambda i: KEYS[i][1])   # every row left-to-right; row-to-row return links route first
        order += idx
    return order

if __name__ == "__main__":
    print("board", [round(b,3) for b in BOARD], "size", round(BOARD[2]-BOARD[0],3), round(BOARD[3]-BOARD[1],3))
    print("wheel", WHEEL, "abs", A(*WHEEL))
    print("led order", [KEYS[i][0] for i in led_order()])
    json.dump({"keys": KEYS, "U": U, "board": BOARD, "wheel": WHEEL, "wheel_d": WHEEL_D, "enc_hole_d": ENC_HOLE_D,
               "holes": HOLES, "origin_abs": [OX, OY]}, open(__file__.replace("layout.py","layout.json"), "w"), indent=1)
