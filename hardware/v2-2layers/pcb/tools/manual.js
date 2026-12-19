// Hand-laid LED row-return links: LED(n-1) DOUT (pad 4, B.Cu) -> via -> F.Cu corridor between key rows -> via -> LED(n) DIN (pad 2).
const mmv = v => Math.round(v * 1e6);
const pad = (ref, num) => kelvin.find({kind: "pad", ref}).pads.find(p => String(p.number) === String(num));
const W = mmv(0.2), out = [];
for (const n of [10, 20, 26, 33, 40]) {
  const s = pad("LED" + (n - 1), 4), d = pad("LED" + n, 2);
  const net = s.net;
  const xl = s.x - 2.725, yl = s.y + 0.75 + 5.08;          // last key centre of the row
  const yc = yl + (n === 40 ? 8.0 : 9.5);                   // corridor (row 4->5 dodges the 2.75u stabilizer holes)
  const v1 = [s.x + 1.875, s.y], v2 = [d.x - 1.875, d.y];
  const pts = [v1, [xl + 9.3, s.y], [xl + 9.3, yc], [v2[0], yc], v2];
  kelvin.apply("board.add_track", {layer: "B.Cu", start: [mmv(s.x), mmv(s.y)], end: [mmv(v1[0]), mmv(v1[1])], width: W});
  kelvin.apply("board.add_via", {at: [mmv(v1[0]), mmv(v1[1])], net, diameter: mmv(0.6), drill: mmv(0.3)});
  for (let i = 0; i < pts.length - 1; i++)
    kelvin.apply("board.add_track", {layer: "F.Cu", start: [mmv(pts[i][0]), mmv(pts[i][1])], end: [mmv(pts[i+1][0]), mmv(pts[i+1][1])], width: W});
  kelvin.apply("board.add_via", {at: [mmv(v2[0]), mmv(v2[1])], net, diameter: mmv(0.6), drill: mmv(0.3)});
  kelvin.apply("board.add_track", {layer: "B.Cu", start: [mmv(v2[0]), mmv(v2[1])], end: [mmv(d.x), mmv(d.y)], width: W});
  out.push({n, net, from: [s.x, s.y], to: [d.x, d.y], corridor_y: yc});
}
// Three vias from the fuse output (F1 pad 2) into the +5V plane, so the feed does not depend on one via.
{ const f = pad("F1", 2), vy = f.y + 1.7, fv = [];
  for (const dx of [-0.9, 0, 0.9]) {
    kelvin.apply("board.add_track", {layer: "B.Cu", start: [mmv(f.x), mmv(f.y)], end: [mmv(f.x + dx), mmv(vy)], width: mmv(0.5)});
    kelvin.apply("board.add_via", {at: [mmv(f.x + dx), mmv(vy)], net: f.net, diameter: mmv(0.6), drill: mmv(0.3)});
    fv.push([f.x + dx, vy]); }
  out.push({fuse_vias: fv, net: f.net}); }
let opens; try { opens = kelvin.board.opens(); } catch (e) { opens = String(e); }
const ret = new Set(out.filter(o => o.n).map(o => o.net));
return {links: out, still_open: (opens.edges || []).filter(e => ret.has(e.net)).map(e => e.net)};
