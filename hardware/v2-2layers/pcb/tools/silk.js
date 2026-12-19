// Run last, after routing: moves reference labels off pads, mask openings and each other.
// Then run tools/upright_labels.py on the saved board to turn the LED and switch labels upright.
const t = kelvin.apply("board.tidy_silkscreen", {rotate: true, apply: true});
const i = kelvin.inspect({refill: true});
return {tidy: JSON.stringify(t.output ?? t).slice(0, 1500), errors: i.drc.errors, unconnected: i.drc.unconnected, warnings: i.drc.warnings, rules: i.drc.rules.map(r => r.rule + " x" + r.count + " " + (r.refs || []).join(","))};
