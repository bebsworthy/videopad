# VideoPad — Specification

A DIY video-editing control surface with the same layout as the DaVinci Resolve Speed Editor
(43 keys + an extra FN key + jog wheel), built around a Raspberry Pi Pico 2 (RP2350). It runs in one of two
USB modes, chosen when it is plugged in:

| Mode | Shows up as | Use |
|---|---|---|
| **Resolve** | A Speed Editor–compatible HID device | Native control in DaVinci Resolve: jog/shuttle/scroll handled by Resolve, Cut-page smart keys, CAM 1–9 multicam / Sync Bin, LEDs driven by Resolve |
| **Keyboard** | Standard USB keyboard + consumer control + mouse | Any app (Premiere, Final Cut, Resolve via shortcuts, OS): every key and the jog wheel are remappable, with profiles |

Status: draft v0.2 — 2026-12-18 (v0.2: PCB rev A. 44 keys incl. FN, per-key SK6812 RGB, AS5600 jog sensor; BOM in `bom.md`).

---

## 1. Goals and non-goals

**Goals**
- Physical layout and key set matching the Speed Editor, so Resolve's native mapping lines up with the legends.
- Resolve-native operation over USB, including LED feedback and all jog modes Resolve uses.
- A fully remappable keyboard mode, configurable without reflashing.
- Switching between modes without opening the case or reflashing.
- Open hardware and firmware, buildable by hand-wiring or on a simple PCB.

**Non-goals**
- Bluetooth (the Speed Editor's Bluetooth authentication is not publicly documented; Resolve on iPad is therefore out of scope).
- Passing as a genuine Speed Editor in Blackmagic's own tools: no firmware-update support, and the device identifies itself as DIY (see §6.6).
- Battery operation.
- Being sold or distributed as a Speed Editor substitute (see §11).

---

## 2. Physical layout

43 Speed Editor keys in five clusters, plus an FN key (1.25u, beside STOP/PLAY) and the jog wheel. Key codes and LED bits are the ones Resolve expects (from `smunaut/blackmagic-misc`, §12).

Key sizes are approximate (eyeballed from product photos, in keyboard units, 1u = 19.05 mm). Measure them or check a reference build such as `shaise/DiSE` before ordering keycaps.

### 2.1 Key table

| # | Cluster | Legend (shifted legend) | Key code | LED bit (report 2) | Size |
|---|---|---|---|---|---|
| 1 | Edit | SMART INSRT (CLIP) | 0x01 | — | 1.25u |
| 2 | Edit | APPND (CLIP) | 0x02 | — | 1.25u |
| 3 | Edit | RIPL O/WR | 0x03 | — | 1.25u |
| 4 | Edit | CLOSE UP (YPOS) | 0x04 | bit 0 | 1.25u |
| 5 | Edit | PLACE ON TOP | 0x05 | — | 1.25u |
| 6 | Edit | SRC O/WR | 0x06 | — | 1.25u |
| 7 | Trim | IN (CLR) | 0x07 | — | 1.5u |
| 8 | Trim | OUT (CLR) | 0x08 | — | 1.5u |
| 9 | Trim | TRIM IN | 0x09 | — | 1.25u |
| 10 | Trim | TRIM OUT | 0x0A | — | 1.25u |
| 11 | Trim | ROLL (SLIDE) | 0x0B | — | 1.25u |
| 12 | Trim | SLIP SRC | 0x0C | — | 1.25u |
| 13 | Trim | SLIP DEST | 0x0D | — | 1.25u |
| 14 | Trim | TRANS DUR (SET) | 0x0E | — | 1.25u |
| 15 | Trim | CUT | 0x0F | bit 1 | 1.25u |
| 16 | Trim | DIS | 0x10 | bit 2 | 1.25u |
| 17 | Trim | SMTH CUT | 0x11 | bit 3 | 1.25u |
| 18 | Tools | ESC (UNDO) | 0x31 | — | 1u |
| 19 | Tools | SYNC BIN | 0x1F | — | 1u |
| 20 | Tools | AUDIO LEVEL (MARK) | 0x2C | — | 1u |
| 21 | Tools | FULL VIEW (RVW) — red cap | 0x2D | — | 1u |
| 22 | Tools | TRANS (TITLE) | 0x22 | bit 4 | 1u |
| 23 | Tools | SPLIT (MOVE) | 0x2F | — | 1u |
| 24 | Tools | SNAP (=) | 0x2E | bit 5 | 1u |
| 25 | Tools | RIPL DEL | 0x2B | — | 1u |
| 26 | Multicam | CAM 7 | 0x39 | bit 6 | 1u |
| 27 | Multicam | CAM 8 | 0x3A | bit 7 | 1u |
| 28 | Multicam | CAM 9 | 0x3B | bit 8 | 1u |
| 29 | Multicam | LIVE O/WR (RND) | 0x30 | bit 9 | 1u |
| 30 | Multicam | CAM 4 | 0x36 | bit 10 | 1u |
| 31 | Multicam | CAM 5 | 0x37 | bit 11 | 1u |
| 32 | Multicam | CAM 6 | 0x38 | bit 12 | 1u |
| 33 | Multicam | VIDEO ONLY | 0x25 | bit 13 | 1u |
| 34 | Multicam | CAM 1 | 0x33 | bit 14 | 1u |
| 35 | Multicam | CAM 2 | 0x34 | bit 15 | 1u |
| 36 | Multicam | CAM 3 | 0x35 | bit 16 | 1u |
| 37 | Multicam | AUDIO ONLY | 0x26 | bit 17 | 1u |
| 38 | Multicam | STOP/PLAY | 0x3C | — | ~3u, stabilized |
| 39 | Transport | SOURCE | 0x1A | — | 2u, stabilized |
| 40 | Transport | TIMELINE | 0x1B | — | 2u, stabilized |
| 41 | Transport | SHTL | 0x1C | jog-LED bit 1 | 1u |
| 42 | Transport | JOG | 0x1D | jog-LED bit 0 | 1u |
| 43 | Transport | SCRL | 0x1E | jog-LED bit 2 | 1u |
| 44 | Multicam | FN | — (not sent in Resolve mode) | — | 1.25u |

PCB rev A uses DiSE-measured sizes: IN, OUT, SOURCE and TIMELINE are 1.5u, STOP/PLAY is 2.75u (stabilized) and FN is 1.25u. Exact positions are in `hardware/v1-4layers/pcb/tools/layout.py`.

**LEDs: 21 in total**, 18 key LEDs (output report 2) and 3 jog-mode LEDs (output report 4).

### 2.2 Jog wheel
- Detent-free, weighted knob, about 55–60 mm across, set into a recess at the right-hand side.
- **Sensor (decided, PCB rev A): AS5600 magnetic absolute sensor** (U3, SOIC-8, I²C, 12-bit, 3.3 V), soldered on the top of the PCB at the wheel centre. A Ø6 × 2.5 mm diametric magnet in a printed cap sits 0.75 mm above the chip.
- Mechanics: a Ø6 × 18 mm non-magnetic (A2/A4 stainless) pin turns in two MR126ZZ bearings pressed into a boss of the top shell. The magnet cap sits on the lower end of the pin and the knob on the upper end. There are no detents and nothing to wear out. The optical encoder from v0.1 is dropped.

---

## 3. Hardware

### 3.1 Bill of materials

**The current BOM, with LCSC part numbers, is `docs/bom.md`.** The table below is the original v0.1 hand-wired plan and is kept for reference only.

| Item | Qty | Notes |
|---|---|---|
| Raspberry Pi Pico 2 (RP2350) | 1 | Pico 2 W also works and adds Wi-Fi as a debug/config route |
| MX-compatible switches | 43 | Linear or tactile; LED-slot (north-facing LED) housings |
| Hot-swap sockets (optional) | 43 | Kailh MX |
| 1N4148 diodes | 43 | One per switch |
| 3 mm LEDs + resistors | 21 | Single colour; resistor sized for ~5 mA |
| 74HC595 shift registers | 3 | 24 outputs for 21 LEDs |
| Optical encoder, 100 PPR | 1 | Or AS5600 + diametric magnet |
| Stabilizers | 3 | 2u ×2 (SOURCE, TIMELINE), ~3u ×1 (STOP/PLAY) |
| Keycaps | 43 | Relegendable (clear cap + paper insert) recommended for keyboard mode; or DSA/XDA with printed legends |
| Slide switch (SPDT) | 1 | Optional hardware mode selector |
| Case | 1 | 3D-printed top/bottom, 1.5 mm plate (steel, aluminium or FR4) |
| Weighting for knob | 1 | Steel washer/insert |

### 3.2 Key matrix
- 6 rows × 8 columns = 48 positions (44 used). On the PCB each diode's anode goes to the switch and its cathode to the column (ROW → switch → diode → COL). With columns driven low and rows pulled up, that is ROW2COL in QMK terms; set `MATRIX_DIODE_DIR` to match.
- Columns are driven low one at a time; rows are inputs with pull-ups. This works either way round. Pick one and keep the firmware `MATRIX_DIODE_DIR` in step.
- Grouped by cluster so the wiring stays short:

| | C0 | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| **R0** | SMART INSRT | APPND | RIPL O/WR | CLOSE UP | PLACE ON TOP | SRC O/WR | IN | OUT |
| **R1** | TRIM IN | TRIM OUT | ROLL | SLIP SRC | SLIP DEST | TRANS DUR | CUT | DIS |
| **R2** | SMTH CUT | ESC | SYNC BIN | AUDIO LEVEL | FULL VIEW | TRANS | SPLIT | SNAP |
| **R3** | RIPL DEL | CAM 7 | CAM 8 | CAM 9 | LIVE O/WR | CAM 4 | CAM 5 | CAM 6 |
| **R4** | VIDEO ONLY | CAM 1 | CAM 2 | CAM 3 | AUDIO ONLY | STOP/PLAY | SOURCE | TIMELINE |
| **R5** | SHTL | JOG | SCRL | FN | — | — | — | — |

The firmware's key table maps (row, col) to the Resolve key code and to a keyboard-mode key index, so the physical wiring can change without touching anything else.

### 3.3 Pico 2 pinout

The Pico 2 exposes GP0–GP22 and GP26–GP28. GP23–25 and GP29 are used on the board itself.

| GPIO | Function | Notes |
|---|---|---|
| GP0 / GP1 | UART0 TX / RX | **Debug log, kept free on purpose.** In Resolve mode on Windows, Blackmagic's driver takes over the USB device, so USB serial can't be used |
| GP2–GP7 | Matrix rows R0–R5 | Inputs, internal pull-ups |
| GP8–GP15 | Matrix columns C0–C7 | Outputs, driven low during scan |
| GP16 / GP17 | AS5600 SDA / SCL (I²C0) | 4.7 kΩ pull-ups R2/R3 to 3.3 V. AS5600 address 0x36 |
| GP18 | SK6812 data | PIO WS2812 program → 74AHCT1G125 (U2, 5 V) → 33 Ω (R1) → LED1 DIN |
| GP19–GP21 | Free | Not routed on rev A |
| GP22 | J3 pin 5 | Optional mode slide switch (§5) |
| GP26 | free | AS5600 OUT is left unconnected in rev A; the angle is read over I²C |
| GP27 / GP28 | J3 pins 3 / 4 | Spare |
| RUN | J3 pin 6 | Reset button option |

Power: USB VBUS (5 V, Pico pin 40) passes through F1, a 0.75 A resettable fuse, and then feeds the SK6812 chain and U2 as +5V. Capacitance on the USB supply totals about 9.2 µF (USB allows 10 µF). Everything else runs on the Pico's 3.3 V regulator. **The firmware must cap the LED brightness.** 44 SK6812MINI-E at full white draw up to ≈ 1.6 A (12 mA per colour). Keep the total below 400 mA: for example, a global brightness limit of about 15% of full white, or only a few LEDs lit at full.

### 3.4 LED chain
Every key has an SK6812MINI-E reverse-mount RGB LED shining through the switch (44 in total, one 100 nF cap each). They form one serpentine chain through the keys; the order is `led_order()` in `hardware/v1-4layers/pcb/tools/layout.py`, and the firmware takes a `led_index[key]` table generated from it.

In Resolve mode the 21 Resolve LEDs (report 2 bits 0–17, report 4 bits 0–2) map to their keys' LEDs in a fixed colour (warm white by default). Keys without a Resolve LED stay off or show a dim per-profile colour.

---

## 4. Firmware architecture

- **Platform:** C, Raspberry Pi Pico SDK 2.x with its bundled TinyUSB, built with CMake.
- **Licence:** AGPL-3.0 if the keyboard-side authentication is derived from `blackmacro-lib` (§12). Credit both upstream projects.

```
firmware/
  CMakeLists.txt
  src/
    main.c            mode select, main loop
    board.h           pinout (§3.3)
    matrix.c/.h       scan + debounce
    jog.c/.h          AS5600 I²C driver, angle unwrap, jog modes
    leds.c/.h         SK6812 chain (PIO ws2812) + brightness cap
    ws2812.pio
    keytable.c/.h     (row,col) -> Resolve code / key index
    mode.c/.h         persisted mode flag, reboot-to-mode
    store.c/.h        flash config storage (keymaps, profiles)
    log.c/.h          UART debug log
    resolve/
      usb_descriptors.c   VID/PID, 308-byte HID report descriptor
      resolve_hid.c       input/output/feature report handling
      auth.c/.h           challenge/response state machine
      jog.c/.h            jog modes 0–3
    keyboard/
      usb_descriptors.c   keyboard + consumer + mouse + vendor config
      kbd_hid.c
      keymap.c/.h         actions, layers, profiles
      jog_kbd.c/.h        JOG/SHTL/SCRL behaviour in keyboard mode
```

### 4.1 Main loop timing
| Task | Rate |
|---|---|
| `tud_task()` | Every loop iteration |
| Matrix scan | 1 kHz |
| AS5600 angle | Read over I²C every 1 ms (400 kHz) |
| Input report flush | On change, at most one per USB poll interval (1 ms full-speed interrupt endpoint) |
| LED refresh | On change |

### 4.2 Debounce
Eager press, deferred release: register a press on the first edge and a release after 5 ms stable. Done per key.

---

## 5. Mode selection

The mode is decided at boot. Changing it means re-enumerating, so the firmware saves the new mode and reboots itself through the watchdog.

Selected mode, in order of precedence:
1. **Key held at plug-in:** hold **SOURCE** for Resolve mode, or **TIMELINE** for Keyboard mode. The choice is also saved as the new default.
2. **Slide switch** (GP22), if fitted: it decides the mode, and the saved flag is ignored.
3. **Saved flag** in flash (default: Keyboard).

Runtime combos (hold for 2 s):

| Combo | Action |
|---|---|
| SOURCE + TIMELINE + STOP/PLAY | Toggle mode, save, reboot |
| SOURCE + TIMELINE + ESC | Reboot into the UF2 bootloader (`reset_usb_boot`), because the BOOTSEL button is inside the case |

Feedback: on boot, the CAM LEDs flash once in Resolve mode or twice in Keyboard mode.

---

## 6. Resolve mode

### 6.1 USB identity
| Field | Value |
|---|---|
| VID / PID | 0x1EDB / 0xDA0E |
| Device class | Defined per interface; one HID interface |
| Endpoints | Interrupt IN + interrupt OUT, 64 bytes, 1 ms interval |
| Manufacturer string | TBD (open question §9) |
| Product string | Must not claim to be a genuine Speed Editor (see §6.6) |
| Report descriptor | The captured 308-byte Speed Editor descriptor (in `blackmacro-lib/notebooks/hid_report_descriptor.txt`), used byte for byte |

### 6.2 Reports

| ID | Type | Direction | Length (incl. ID) | Content |
|---|---|---|---|---|
| 1 | Feature | GET | 8 | Init/info. Return the captured reply `01 4D 02 25 7B 01 05 02` (meaning unknown) |
| 2 | Output | Host → device | 5 | LE32 bitfield of the 18 key LEDs |
| 3 | Input | Device → host | 7 | `u8 jog_mode`, `le32 jog_value (signed)`, `u8 unknown` (send 0xFF?) |
| 3 | Output | Host → device | 7 | Set jog mode: `u8 mode`, `le32 0`, `u8 0xFF` |
| 4 | Input | Device → host | 13 | Up to 6 held keys as `le16[6]` key codes, 0 = empty |
| 4 | Output | Host → device | 2 | `u8` jog-LED bitfield (JOG=bit0, SHTL=bit1, SCRL=bit2) |
| 5 | Feature | — | 8 | Purpose unknown. Answer with zeros and log any traffic |
| 6 | Feature | GET/SET | 10 | Authentication (§6.3) |
| 7 | Input / Feature | GET | 3 | Battery: `u8 charging`, `u8 level`. Always report charging=1, level=100 |
| 8 | Feature | GET | 33 | Serial number, ASCII. Use a DIY-marked serial (§6.6) |

**Key report rules:** send report 4 whenever the set of held keys changes. Send no auto-repeat. If more than 6 keys are held, keep the first 6 pressed. Send nothing at all until authenticated (§6.3).

### 6.3 Authentication (device side)

Report 6, 10 bytes: `06 <stage> <8-byte LE value>`. The device runs this state machine:

| Host action | Device behaviour | Next state |
|---|---|---|
| SET `06 00 …` (reset) | Generate a random 64-bit challenge `C_dev` (RP2350 TRNG). Mark unauthenticated and stop input reports | S0 |
| GET 6 in S0 | Reply `06 00 C_dev` | S0 |
| SET `06 01 C_host` | Compute `A_dev = kbd_solve(C_host)` | S2 |
| GET 6 in S2 | Reply `06 02 A_dev` | S2 |
| SET `06 03 A_host` | Check `A_host == pc_solve(C_dev)`. If it matches go to S4, otherwise S0 | S4 / S0 |
| GET 6 in S4 | Reply `06 04 58 02 00 00 00 00 00 00` (0x0258 = 600 s lifetime). Turn input reports on | S4 |

- `pc_solve` is `bmd_kbd_auth` from `smunaut/blackmagic-misc` (Apache-2.0).
- `kbd_solve` has the same structure with different key tables. It was worked out in `blackmacro-lib` (`notebooks/auth.py`, AGPL-3.0), and the firmware port comes from there, which is what makes the firmware AGPL.
- **Strict vs lenient:** compile-time option `AUTH_STRICT`. If it's off, a wrong `A_host` is logged and still accepted. Default: on.
- **Lifetime:** Resolve re-authenticates about every 10 minutes. Default behaviour after 600 s without re-authentication: keep sending reports, and log it. Option `AUTH_EXPIRE` stops reports instead, as the real device does.
- Expect the handshake to repeat for the whole session. It must also work when it arrives in the middle of key or jog traffic.

### 6.4 Jog

Resolve picks the jog mode through output report 3, and sets the SHTL/JOG/SCRL LEDs itself. The SHTL/JOG/SCRL keys are sent as ordinary keys, and Resolve decides what they do.

| Mode | Behaviour | Value |
|---|---|---|
| 0, 2 — relative | Movement since the last report | Signed delta, scaled (see below). Resolve seems to use mode 2 |
| 1 — absolute continuous | Position relative to where the wheel was when the mode was set | ±4096 ≈ ±¼ turn, so 8192 units per half turn |
| 3 — absolute with dead zone | As mode 1, with a small band around zero that reads as 0 (shuttle) | Same range; dead zone about ±2% (to be tuned) |

- **Absolute scaling:** a full turn is 16384 units. The AS5600 gives 4096 steps per turn, so that is 4 units per step. Unwrap the 12-bit angle across the 0/4095 boundary.
- In absolute modes, clamp the reported value to ±4096 and reset the origin whenever the mode is set again.
- **Relative scaling is not yet known.** Start with the absolute unit scale (4 per AS5600 step) and calibrate against Resolve (open question §9).
- **Reporting:** send report 3 only when the value changes, at most once per 1 ms poll.

### 6.5 LEDs
Map output report 2 (bits 0–17) and report 4 (bits 0–2) to the matching keys' RGB LEDs (§3.4). Resolve has full control of the LEDs in this mode, and the firmware doesn't drive them itself apart from the boot flash.

### 6.6 Identification policy
The device must be recognisable as DIY, following `blackmacro-lib`'s approach:
- The serial number (report 8) starts with `DIY-`.
- No support for Blackmagic firmware updates.
- The product string doesn't claim to be a genuine Speed Editor.

It's an open question whether Resolve checks any of these strings (§9). If it turns out Resolve needs a particular string, record that finding here and keep the serial marking regardless.

---

## 7. Keyboard mode

### 7.1 USB identity
- VID/PID: a test PID from pid.codes (0x1209:0x000x) during development. For a public release, apply for a dedicated pid.codes PID.
- Composite HID interfaces:
  1. Keyboard: NKRO bitmap, with a 6KRO boot-protocol fallback.
  2. Consumer control: media keys, volume.
  3. Mouse: vertical and horizontal wheel, using the high-resolution wheel (resolution multiplier) for smooth jog-to-scroll.
  4. Vendor HID (64-byte raw): configuration protocol (§7.5).

### 7.2 Actions
Each of the 44 keys holds one action for each layer:

| Action | Example |
|---|---|
| Key + modifiers | `Cmd+B` (blade), `I`, `O` |
| Macro | Up to 16 steps: key down/up, text, delay |
| Consumer | Play/Pause, Volume ± |
| Mouse | Click, wheel step |
| Layer | Momentary (hold) / toggle |
| Profile | Select profile N |
| Jog mode | Switch the wheel to JOG / SHTL / SCRL |
| None | |

**Tap vs hold:** a key can have a second action that fires when it's held for more than 200 ms (configurable). That plays the part of the printed shifted legends (CLIP, CLR, SLIDE, and so on).

### 7.3 Profiles and layers
- **Profiles:** up to 9 (one per app), each with up to 4 layers.
- **Selecting a profile:** hold **SYNC BIN** and press **CAM n**. While SYNC BIN is held, the CAM LEDs show the active profile. The selection is saved.
- **Automatic switching:** the firmware can't see which app is in front. An optional computer-side helper can send "select profile N" over the vendor interface when the focused app changes. It's not required.

### 7.4 Jog wheel in keyboard mode
The SHTL / JOG / SCRL keys choose the wheel's behaviour (default action for those keys, remappable). Their LEDs show the active choice.

| Mode | Behaviour (per-profile settings) |
|---|---|
| **JOG** | Every N counts (default 205, about 18° at the AS5600's 4096 counts per turn) sends the CW or CCW action. Defaults: Right / Left arrow (frame step) |
| **SHTL** | The angle from where shuttle mode was entered sets a speed. Up to 5 speed steps each way, with a dead zone around the centre. The configured action repeats at a rate that rises with the speed. Defaults: `L`/`J` stepping, `K` in the centre, which suits NLEs' JKL shuttle |
| **SCRL** | High-resolution mouse wheel (vertical by default, horizontal if set). Counts per wheel step are adjustable |

### 7.5 Configuration
- Profiles, keymaps and settings are stored in the last 64 KB of flash as one versioned, CRC-checked block, written in a wear-friendly way. A factory default set is built into the firmware.
- **Vendor-HID protocol, minimal set:** `GET_INFO`, `READ_CONFIG(offset)`, `WRITE_CONFIG(offset, data)`, `COMMIT`, `SELECT_PROFILE`, `SET_LED_TEST`, `REBOOT(mode)`.
- **Configurator:** a single static web page using WebHID (Chrome or Edge). It shows the board layout and lets you assign actions by clicking keys. It's not needed for first use, because defaults ship for Resolve, Premiere and Final Cut.
- **Default profiles:**
  1. Resolve (shortcut-based, for when native mode isn't used)
  2. Premiere Pro
  3. Final Cut Pro
  4. OS / media

### 7.6 LEDs in keyboard mode
Configurable for each profile:
- The CAM LEDs show the active layer or profile.
- The SHTL/JOG/SCRL LEDs show the jog mode.
- Any other LED can be set to "on while the key is held" or "toggle".
- Each LED's colour is set per profile, and there is a global brightness with a current cap (§3.3).

---

## 8. Debugging
- UART0 log (GP0/GP1, 115200 baud): mode, enumeration, every report 1/5/6/8 exchange as hex, auth state changes, jog mode changes.
- `LOG_REPORTS` build flag also logs input and output reports.
- In Resolve mode on Windows, USB serial isn't reachable, so UART is the only window into the device. On macOS, the BMD driver doesn't take over the device in the same way, but use the UART anyway for consistency.
- Pico 2 W option: Wi-Fi debug console, as in blackmacro-lib. It's optional and not part of v1.

---

## 9. Open questions and risks

| # | Question / risk | Plan |
|---|---|---|
| Q1 | Does Resolve check the manufacturer, product or serial strings? | Try with neutral strings first. Change them only if Resolve rejects the device, and record the result here |
| Q2 | Relative jog (mode 2) value scale and expected report rate | Calibrate against Resolve; compare against the real-device capture in Poking Technology's video |
| Q3 | Meaning of feature reports 1 and 5, and the trailing byte of report 3 | Replay captured values and log anything Resolve sends |
| Q4 | Resolve updates may change the protocol | Note the tested Resolve version in the README. Keep `AUTH_STRICT` / lenient switches |
| Q5 | ~~Optical encoder vs AS5600~~ | Decided: AS5600 on the PCB (v0.2) |
| Q6 | Jog feel with the weighted knob on two bearings | Tune the washer weight; add a felt pad for drag if it spins too freely |
| R1 | Using Blackmagic's VID | Personal use only. See §11 |

---

## 10. Milestones

| M | Deliverable | Done when |
|---|---|---|
| M0 | Toolchain and repo | `firmware/` builds a UF2 for `pico2`; UART log prints at boot |
| M1 | Bring-up on PCB rev A (replaces the breadboard): all keys, AS5600, LED chain | Keyboard mode sends keys and jog-to-arrows on macOS |
| M2 | Resolve mode on PCB rev A | Resolve on macOS authenticates the device, keys work, jog works in all 3 behaviours, and the LEDs follow Resolve. The 10-minute re-auth succeeds repeatedly over an hour-long session |
| M3 | PCB rev A in the printed case | Every key and LED checked in both modes |
| M4 | Keyboard-mode profiles and tap/hold | 4 default profiles, profile switching through SYNC BIN + CAM n |
| M5 | WebHID configurator | Remap a key and see it work without reflashing |
| M6 | PCB (Kelvin/KiCad) | Rev A Gerbers, BOM and CPL in `hardware/v2-2layers/pcb/fab/` (2 layers, the one to order) and `hardware/v1-4layers/pcb/fab/` |

---

## 11. Licence and legal notes
- Firmware: AGPL-3.0, as required by the `blackmacro-lib`-derived authentication code. Include its credit line: *"Speed editor emulation layer licensed from KIP (kip.gay), AGPLv3 License"*. Credit `smunaut/blackmagic-misc` (Apache-2.0) for the protocol and `pc_solve`.
- Hardware (case, plate, optional PCB): CERN-OHL-S or CC BY-SA.
- The Blackmagic VID/PID is used only so that Resolve will talk to a personally built device. The project doesn't ship pre-built units, doesn't use Blackmagic branding on the hardware, and doesn't try to defeat Blackmagic's firmware update or device identification (§6.6).
- "DaVinci Resolve" and "Speed Editor" are trademarks of Blackmagic Design and are used here only to describe compatibility.

---

## 12. References
- `smunaut/blackmagic-misc`: `bmd.py`: key codes, LED bits, report layouts, host-side authentication.
- `KipJM/blackmacro-lib`: `notebooks/hid_sequence.md`, `additional_notes.md`, `hid_report_descriptor.txt`, `auth.py`: device-side emulation, startup sequence, battery polling, jog notes.
- `shaise/DiSE`: hardware reference: parts list, encoder modification, 3D-printed case.
- `davidgiven/bmdkey`: Speed Editor driver in C (host side).
- `PuzzleEmptyM/blackmagic-speed-editor-customizer`: computer-side remapping of a real Speed Editor; ideas for keyboard-mode profiles.
