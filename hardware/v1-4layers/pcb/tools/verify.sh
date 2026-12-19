#!/bin/sh
# VideoPad PCB: independent re-check before every order. Reruns steps 1-4 and 7 of docs/pcb-verification.md.
#   sh hardware/v1-4layers/pcb/tools/verify.sh        (from anywhere; takes about a minute)
# Exit code 0 = nothing found. Non-zero = at least one FAIL line above.
# Works on a temporary copy: real KiCad never opens or saves the files in hardware/v1-4layers/pcb.
# Needs: KiCad 10 (kicad-cli), python3. Optional: Kelvin (netlist cross-check), gerbonara (pad cross-check;
# point GERBONARA_PYTHON at a Python that has it).
KICAD=${KICAD_CLI:-/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}
KELVIN=${KELVIN:-/Users/boyd/kelvin-build/target/debug/kelvin}
PY=${PYTHON:-python3}
TOOLS=$(cd "$(dirname "$0")" && pwd)
PCB=$(dirname "$TOOLS")
[ -x "$KICAD" ] || { echo "kicad-cli not found at $KICAD (set KICAD_CLI)"; exit 2; }

W=$(mktemp -d "${TMPDIR:-/tmp}/videopad-verify.XXXXXX")
trap 'rm -rf "$W"' EXIT
fail=0
quiet() { grep -v -E '^Fontconfig (warning|error)'; }   # macOS font-config noise, unrelated to the board
copy() { mkdir -p "$1" && (cd "$PCB" && tar cf - --exclude fab --exclude images --exclude review --exclude .history --exclude '~*' --exclude .DS_Store .) | (cd "$1" && tar xf -); }
run() { "$@" || fail=1; }

copy "$W/plain"; copy "$W/refill"; copy "$W/strict"; mkdir -p "$W/out/kicad"

echo "== 1. Does real KiCad read the project the same way?"
"$KICAD" sch export netlist --format kicadsexpr -o "$W/out/kicad.net" "$W/plain/videopad.kicad_sch" > "$W/out/load_sch.log" 2>&1 || { echo "FAIL  KiCad could not export the netlist"; fail=1; }
if [ -x "$KELVIN" ]; then
  copy "$W/kelvin"
  (cd "$W/kelvin" && "$KELVIN" sch export netlist --format kicadsexpr -o "$W/out/kelvin.net" videopad.kicad_sch) > /dev/null 2>&1
  run "$PY" "$TOOLS/verify_checks.py" netcmp "$W/out/kicad.net" "$W/out/kelvin.net"
else
  echo "SKIP  Kelvin not found at $KELVIN: netlist cross-check not run"
fi
"$KICAD" pcb drc --refill-zones --save-board --format json -o "$W/out/drc_refill.json" "$W/refill/videopad.kicad_pcb" > "$W/out/load_pcb.log" 2>&1
run "$PY" "$TOOLS/verify_checks.py" zones "$W/plain/videopad.kicad_pcb" "$W/refill/videopad.kicad_pcb"
warn=$(cat "$W/out/load_sch.log" "$W/out/load_pcb.log" | quiet | grep -i -E 'warning|error|could not|failed|not found' || true)
if [ -n "$warn" ]; then echo "FAIL  KiCad load messages:"; echo "$warn"; fail=1; else echo "PASS  KiCad loads schematic and board without warnings"; fi

echo "== 2. ERC and DRC in KiCad (strict settings, JLCPCB rule file)"
cp "$TOOLS/videopad_verify.kicad_dru" "$W/strict/videopad.kicad_dru"
"$PY" - "$W/strict/videopad.kicad_pro" <<'EOF'
import json, sys
p = json.load(open(sys.argv[1]))
for sect in (p["board"]["design_settings"]["rule_severities"], p["erc"]["rule_severities"]):
    for k, v in sect.items():
        if v == "ignore":
            sect[k] = "warning"        # show everything
p["erc"]["rule_severities"]["pin_to_pin"] = "error"
json.dump(p, open(sys.argv[1], "w"), indent=2)
EOF
"$KICAD" sch erc --severity-all --format json -o "$W/out/erc.json" "$W/strict/videopad.kicad_sch" 2>&1 | quiet | grep -v '^Saved'
"$KICAD" pcb drc --severity-all --schematic-parity --all-track-errors --refill-zones --format json -o "$W/out/drc.json" "$W/strict/videopad.kicad_pcb" 2>&1 | quiet | grep -v '^Saved'
run "$PY" "$TOOLS/verify_checks.py" reports "$W/out/erc.json" "$W/out/drc.json"

echo "== 3 and 7. Manufacturing and assembly files"
"$KICAD" pcb export gerbers -o "$W/out/kicad/" -l F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts "$W/plain/videopad.kicad_pcb" > /dev/null 2>&1 || { echo "FAIL  KiCad Gerber export"; fail=1; }
"$KICAD" pcb export drill -o "$W/out/kicad/" --excellon-separate-th "$W/plain/videopad.kicad_pcb" > /dev/null 2>&1 || { echo "FAIL  KiCad drill export"; fail=1; }
"$KICAD" pcb export pos -o "$W/out/kicad/pos.csv" --format csv --units mm --exclude-dnp "$W/plain/videopad.kicad_pcb" > /dev/null 2>&1 || { echo "FAIL  KiCad placement export"; fail=1; }
run "$PY" "$TOOLS/verify_checks.py" fab "$PCB/videopad.kicad_pcb" "$W/out/kicad" "$PCB/fab"
GP=${GERBONARA_PYTHON:-$PY}
if "$GP" -c 'import gerbonara' 2>/dev/null; then
  run "$GP" "$TOOLS/verify_checks.py" pads "$PCB/videopad.kicad_pcb" "$PCB/fab/jlcpcb/gerbers"
else
  echo "SKIP  gerbonara not installed: pad-by-pad Gerber reading not run (set GERBONARA_PYTHON)"
fi

echo "== 4. Circuit logic from the netlist"
run "$PY" "$TOOLS/check_netlist.py" "$W/out/kicad.net" "$PCB/videopad.kicad_pcb"

echo
if [ "$fail" = 0 ]; then echo "VERIFY: all checks passed"; else echo "VERIFY: FINDINGS - see FAIL lines above"; fi
echo "Not covered here (see docs/pcb-verification.md): datasheet footprint check, electrical sums, case fit, JLCPCB's own DFM and placement preview, stock."
exit $fail
