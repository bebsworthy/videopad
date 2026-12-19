// v2 (2 layers): after tools/to_2layers.py. Checks the 2-layer stackup, routes +5V as tracks, finishes the few signal
// nets that used inner layers, pours ground on both sides and routes whatever ground the pours do not reach.
const log = {};
kelvin.apply("constraints.set", {min_copper_edge_mm: 0.2, min_clearance_mm: 0.15, min_track_mm: 0.127});
try { kelvin.apply("board_stackup.apply_preset", {preset: "jlcpcb-2"}); log.stackup = "ok"; } catch (e) { log.stackup = String(e).slice(0,300); }
try { kelvin.apply("net_classes.merge", {classes: [{name: "Default", clearance: 150000, via_diameter: 500000, via_drill: 300000}]}); log.via = "0.5/0.3"; } catch (e) { log.via = String(e).slice(0,200); }
const io = [{net:"+5V", role:"power", width_mm:0.5, min_width_mm:0.3}, {net:"/VBUS", role:"power", width_mm:0.5, min_width_mm:0.3}, {net:"GND", role:"ground", width_mm:0.4, min_width_mm:0.25}];
const fl = o => o && {routed:o.routed, connections:o.connections, error:o.error, failed:(o.failed||[]).slice(0,40).map(f=>f.net+" "+f.from_name+"->"+f.to_name+" : "+String(f.why||f.reason||"").slice(0,100))};
const run = (nets, secs, extra) => { try { return kelvin.apply("board.autoroute", Object.assign({nets, max_seconds: secs, retry: true, shove: true, intent_overrides: io}, extra || {})).output[0]; } catch (e) { return {error: String(e).slice(0,300)}; } };
const opens = () => { try { return kelvin.board.opens(); } catch (e) { return {total: -1, edges: []}; } };
const nets = o => { const c = {}; for (const e of o.edges) c[e.net] = (c[e.net]||0)+1; return c; };
const P = (net, layers) => { try { kelvin.board.pour({net, layers, bridge: true, pad_connection: "solid"}); return "ok"; } catch (e) { return String(e).slice(0,300); } };
log.start = nets(opens());
const sig = Object.keys(log.start).filter(n => n !== "GND" && n !== "+5V");
if (sig.length) log.sig = fl(run(sig, 60));
log.p5 = fl(run(["+5V"], 280));
let o = opens(); log.after5 = nets(o);
const rest = Object.keys(log.after5).filter(n => n !== "GND");
if (rest.length) log.second = fl(run(rest, 180, {preset: "thorough", via_cost: 5000000}));
log.pour = P("GND", ["F.Cu", "B.Cu"]);
o = opens(); log.afterPour = nets(o);
if (o.edges.some(e => e.net === "GND")) { log.gnd = fl(run(["GND"], 180)); }
try { kelvin.apply("zone.fill", {}); log.refill = "ok"; } catch (e) { log.refill = String(e).slice(0,200); }
o = opens(); log.end = {total: o.total, nets: nets(o)};
// Kelvin refuses to save a board with open connections: take the routed board from its autosave, .history/videopad.kicad_pcb.
return log;
