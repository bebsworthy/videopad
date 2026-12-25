// NOTE: this records the 2026-12-19 routing run. It pours the planes with solid pads ("solid" below) and sets 0.25 mm via holes.
// The board has since moved on: vias are 0.5/0.3 mm, and tools/thermal_relief.py must be run after any new routing.
const ALL = ["/VBUS", "/ROW0", "/K1", "/COL0", "/K2", "/COL1", "/K3", "/COL2", "/K4", "/COL3", "/K5", "/COL4", "/K6", "/COL5", "/K7", "/COL6", "/K8", "/COL7", "/ROW1", "/K9", "/K10", "/K11", "/K12", "/K13", "/K14", "/K15", "/K16", "/ROW2", "/K17", "/K18", "/K19", "/K20", "/K21", "/K22", "/K23", "/K24", "/ROW3", "/K25", "/K26", "/K27", "/K28", "/K29", "/K30", "/K31", "/K32", "/ROW4", "/K33", "/K34", "/K35", "/K36", "/K37", "/K38", "/ROW5", "/K39", "/K40", "/K41", "/K42", "/K43", "/K44", "+5V", "GND", "/LED_D1", "/LED_D2", "/LED_D3", "/LED_D4", "/LED_D5", "/LED_D6", "/LED_D7", "/LED_D8", "/LED_D9", "/LED_D10", "/LED_D11", "/LED_D12", "/LED_D13", "/LED_D14", "/LED_D15", "/LED_D16", "/LED_D17", "/LED_D18", "/LED_D19", "/LED_D20", "/LED_D21", "/LED_D22", "/LED_D23", "/LED_D24", "/LED_D25", "/LED_D26", "/LED_D27", "/LED_D28", "/LED_D29", "/LED_D30", "/LED_D31", "/LED_D32", "/LED_D33", "/LED_D34", "/LED_D35", "/LED_D36", "/LED_D37", "/LED_D38", "/LED_D39", "/LED_D40", "/LED_D41", "/LED_D42", "/LED_D43", "/LED_D44", "+3V3", "/I2C_SDA", "/I2C_SCL", "/LED_DATA_3V3", "/LED_DATA_5V", "/UART_TX", "/UART_RX", "/GP27", "/GP28", "/GP22", "/RUN"];
kelvin.apply("constraints.set", {min_copper_edge_mm: 0.2, min_clearance_mm: 0.15, min_track_mm: 0.127});
kelvin.apply("net_classes.merge", {classes: [{name: "Default", clearance: 150000}]});
const log = {};
try { kelvin.apply("board_stackup.apply_preset", {preset: "jlcpcb-4-7628"}); log.stackup = "ok"; } catch (e) { log.stackup = String(e).slice(0,300); }
const P = (net, layers) => { try { kelvin.board.pour({net, layers, bridge: true, pad_connection: "solid"}); return "ok"; } catch (e) { return String(e).slice(0,300); } };
log.planes = [P("GND", ["In1.Cu"]), P("+5V", ["In2.Cu"])];
const io = [{net:"+5V", role:"power", width_mm:0.5, min_width_mm:0.3}, {net:"/VBUS", role:"power", width_mm:0.5, min_width_mm:0.3}, {net:"GND", role:"ground", width_mm:0.4, min_width_mm:0.25}];
const fl = o => o && {routed:o.routed, connections:o.connections, error:o.error, failed:(o.failed||[]).map(f=>f.net+" "+f.from_name+"->"+f.to_name+" : "+String(f.why||f.reason||"").slice(0,140))};
const run = (nets, secs, extra) => { try { return kelvin.apply("board.autoroute", Object.assign({nets, max_seconds: secs, retry: true, shove: true, intent_overrides: io}, extra || {})).output[0]; } catch (e) { return {error: String(e).slice(0,300)}; } };
const LONG = ["/VBUS", "/I2C_SDA","/I2C_SCL","/LED_DATA_3V3","/LED_DATA_5V","/LED_D1"];
const MATRIX = ["+3V3","/ROW0","/ROW1","/ROW2","/ROW3","/ROW4","/ROW5","/COL0","/COL1","/COL2","/COL3","/COL4","/COL5","/COL6","/COL7"];
const SIG = ALL.filter(n => n !== "GND" && n !== "+5V");
log.long = fl(run(LONG, 90));
log.matrix = fl(run(MATRIX, 200));
log.sig = fl(run(SIG, 360));
try { kelvin.apply("net_classes.merge", {classes: [{name: "Default", clearance: 150000, via_diameter: 500000, via_drill: 250000}]}); log.via = "0.5/0.25"; } catch (e) { log.via = String(e).slice(0,200); }
log.power = fl(run(["GND", "+5V"], 240));
const opens = () => { try { return [...new Set(kelvin.board.opens().edges.map(e => e.net))]; } catch (e) { return []; } };
let rest = opens(); log.rest = rest;
if (rest.length) log.second = fl(run(rest, 240, {preset: "thorough", via_cost: 5000000}));
log.outer = P("GND", ["F.Cu", "B.Cu"]);
const a = kelvin.board.opens(); log.opens_after = {total: a.total, nets: a.edges.map(e => e.net)};
return log;
