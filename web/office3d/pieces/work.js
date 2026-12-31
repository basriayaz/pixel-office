// The working furniture: desks, office chairs, meeting table and chairs, cabinets, boxes, printer, bin.
// A builder gets a kit whose origin is the back left corner of the piece's first tile: x runs right, z towards the viewer, y up; 1 = one tile (about 90 cm).
import * as T from "../../vendor/three.js";
import { tone } from "../surface.js";
import { plant, mug, sheet, rnd } from "./props.js";
const PI = Math.PI, HOLE = "#17171a", STEEL = "#b4b8bd";

// ---- shapes the kit does not have ----
const made = new Map(), once = (key, make) => { if (!made.has(key)) made.set(key, make()); return made.get(key); };
const geo = (P, I) => { const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g; };
/** A point on a square with round corners (e: 2 = circle, 8 = nearly square); tight corners get more of the points. */
const rim = (q, e) => { const a = e < 5 ? q : q + .2 * Math.sin(q * 4), c = Math.cos(a), s = Math.sin(a), r = (Math.abs(c) ** e + Math.abs(s) ** e) ** (-1 / e); return [c * r, s * r]; };
/** A smooth closed body through rings of one outline: rings = [[size, t], ...]; at(u, v, t) says where a point lies. Kept under its key. */
function loft(k, key, rings, at, col, fin, o = {}) {
  const n = o.n || 28, e = o.e || 4;
  return k.add(once(key, () => {
    const P = [], I = [], sum = new Map(), id = (i) => [0, 1, 2].map((c) => Math.round(P[i * 3 + c] * 1e4)).join();
    for (const [q, t] of rings) for (let i = 0; i <= n; i++) { const [u, v] = rim(i / n * PI * 2, e); P.push(...at(u * q, v * q, t)); }
    for (let j = 0; j < rings.length - 1; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i, c = a + n + 1; I.push(a, a + 1, c, a + 1, c + 1, c); }
    let vol = 0; const p = (i) => new T.Vector3(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]); for (let i = 0; i < I.length; i += 3) vol += p(I[i]).dot(p(I[i + 1]).cross(p(I[i + 2])));
    if (vol < 0) I.reverse(); // the outside must look out
    const g = geo(P, I), N = g.attributes.normal; // one normal where the outline closes and at the poles
    for (let i = 0; i < N.count; i++) { const s = sum.get(id(i)) || new T.Vector3(); s.x += N.getX(i); s.y += N.getY(i); s.z += N.getZ(i); sum.set(id(i), s); }
    for (let i = 0; i < N.count; i++) { const s = sum.get(id(i)).clone().normalize(); N.setXYZ(i, s.x, s.y, s.z); }
    return g;
  }), col, fin, 0, 0, 0, o);
}
/** Key caps, all in one: [x, z, width, depth] each, narrower at the top. */
const caps = (key, list, h) => once(key, () => {
  const P = [], I = [];
  for (const [x, z, w, d] of list) {
    const c = (y, s) => [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => [x + a * (w / 2 - s), y, z + b * (d / 2 - s)]), lo = c(0, 0), hi = c(h, .0035);
    for (const q of [[hi[3], hi[2], hi[1], hi[0]], ...[0, 1, 2, 3].map((i) => [lo[i], hi[i], hi[(i + 1) % 4], lo[(i + 1) % 4]])]) { const b = P.length / 3; q.forEach((v) => P.push(...v)); I.push(b, b + 1, b + 2, b, b + 2, b + 3); }
  }
  return geo(P, I);
});
/** A crumpled sheet of paper. */
const crumple = (k, r, x, y, z, col, seed) => k.add(once("crumple" + seed, () => { const g = new T.IcosahedronGeometry(1, 2), P = g.attributes.position; for (let i = 0; i < P.count; i++) { const v = new T.Vector3().fromBufferAttribute(P, i), f = .8 + .3 * rnd(Math.round(v.x * 50) + Math.round(v.y * 50) * 1.3 + Math.round(v.z * 50) * 2.7 + seed); P.setXYZ(i, v.x * f, v.y * f, v.z * f); } g.setIndex([...Array(P.count).keys()]); g.computeVertexNormals(); return g; }), col, "paper", x, y, z, { sx: r, sy: r * .85, sz: r });
/** A board seen from above, cut to an outline [[x, z], ...]; y is its underside. */
const plan = (k, pts, h, x, y, z, col, fin, o = {}) => k.slab(pts.map(([a, b]) => [a, -b]), h, x, y + h / 2, z, col, fin, { rx: -PI / 2, ...o });
/** A plain box for what is too small or too thin to show a rounded edge. */
const bit = (k, w, h, d, x, y, z, col, fin = "matte", o = {}) => k.add(once("bit", () => new T.BoxGeometry(1, 1, 1)), col, fin, x, y + h / 2, z, { sx: w, sy: h, sz: d, ...o });
/** A round disc standing on its edge, its axis along x. */
const disc = (k, r, w, x, y, z, col, fin, o = {}) => k.cyl(r, r, w, x + w / 2, y, z, col, fin, { rz: PI / 2, n: 14, r: .005, ...o });

// ---- chairs ----
const seatY = (u, v, t) => { const c = Math.max(0, Math.min(1, (t - .45) / .07)), f = Math.max(0, (v - .35) / .65), b = Math.max(0, (-v - .5) / .5); return t + c * (.014 * u * u - .052 * f * f + .012 * b * b); }; // hollow in the middle, falling off in front of the knees
const SEAT_PAD = [[0, .435], [.9, .435], [.975, .445], [1, .47], [.99, .5], [.95, .52], [.86, .531], [.65, .533], [.35, .531], [0, .53]];
const seatPad = (k, c, fin) => {
  loft(k, "seat", SEAT_PAD, (u, v, t) => [u * .255, seatY(u, v, t), v * .25], c, fin, { n: 36 });
  k.tube([...Array(28)].map((_, i) => { const [u, v] = rim(i / 28 * PI * 2, 4); return [u * .2565, seatY(u, v, .474), v * .2515]; }), .0055, tone(c, -.06), fin, { closed: true, n: 56, m: 5 });
};
const backW = (v) => .2 + .048 * Math.sin(PI * Math.min(1, v * .92 + .04)), backZ = (u, v) => -.232 + .032 * Math.exp(-(((v - .2) / .2) ** 2)) - .08 * Math.max(0, v) ** 1.5 + .045 * u * u; // support for the small of the back, then leaning away
const backAt = (y0, h, th) => (u, v, t) => { const q = (v + 1) / 2; return [u * backW(q), y0 + q * h, backZ(u, q) + t * th]; };
function castors(k, f) {
  for (let i = 0; i < 5; i++) k.at(0, 0, 0, i / 5 * PI * 2 + .3, (k) => {
    k.slab([[.02, .078], [.02, .135], [.07, .132], [.2, .108], [.285, .09], [.296, .08], [.288, .07], [.2, .078], [.09, .086]], .042, 0, 0, 0, f, "plastic", { b: .009 });
    bit(k, .012, .03, .012, .268, .052, 0, STEEL, "metal");
    k.at(.268, 0, 0, i * 1.9 + .5, (k) => { for (const s of [-1, 1]) { disc(k, .031, .017, s * .0145, .031, .012, "#202126", "plastic", { n: 12 }); disc(k, .013, .004, s * .0245, .031, .012, "#54575e", "plastic", { n: 6, r: .001 }); } k.box(.011, .034, .044, 0, .028, .008, f, "plastic", { r: .005 }); });
  });
  k.lathe([[0, .068], [.034, .068], [.045, .08], [.045, .128], [.034, .142], [.03, .15], [.03, .25], [.026, .256], [.0165, .256], [.0165, .37], [0, .37]], 0, 0, 0, "#2b2d32", "plastic", { n: 20 }); k.cyl(.0172, .0172, .1, 0, .257, 0, STEEL, "chrome", { n: 16, r: .001 });
}
/** Office chair (on castors) or a four-legged one. */
export function chair(k, x, z, dir = "down", o = {}) {
  const ry = { down: 0, up: PI, left: -PI / 2, right: PI / 2 }[dir] || 0, c = o.col || "#3d4659", f = o.frame || "#2a2c31";
  k.at(x, 0, z, ry, (k) => {
    if (o.four) {
      for (const s of [-1, 1]) {
        k.tube([[s * .235, .012, .235], [s * .215, .405, .2], [s * .205, .428, .16], [s * .2, .43, 0], [s * .2, .43, -.17]], .0135, f, "paint", { n: 20 }); // front leg, bent into the rail under the seat
        k.tube([[s * .235, .012, -.27], [s * .21, .3, -.215], [s * .206, .48, -.215], [s * .2, .72, -.243], [s * .188, .98, -.292]], .0135, f, "paint", { n: 18 });
        for (const q of [.236, -.271]) k.cyl(.018, .016, .022, s * .236, 0, q, "#1c1d20", "plastic", { n: 10, r: .004 });
      }
      for (const q of [.16, -.17]) k.rod([-.2, .425, q], [.2, .425, q], .011, f, "paint");
      k.box(.4, .012, .38, 0, .43, 0, "#23252a", "plastic", { r: .005 }); seatPad(k, c, "fabric");
      const at = backAt(.63, .46, .05); loft(k, "backpad", [[0, -.45], [.8, -.45], [.96, -.4], [1, -.1], [.985, .25], [.92, .5], [.7, .62], [.3, .66], [0, .66]], at, c, "fabric", { n: 36 });
      k.tube([...Array(28)].map((_, i) => { const [u, v] = rim(i / 28 * PI * 2, 4); return at(u * 1.004, v * 1.004, -.08); }), .0055, tone(c, -.06), "fabric", { closed: true, n: 56, m: 5 });
      for (const s of [-1, 1]) for (const [y, q] of [[.72, -.2535], [.95, -.295]]) k.cyl(.008, .008, .006, s * (.2 - (y - .72) * .04), y, q, STEEL, "metal", { rx: -PI / 2, n: 8, r: .002 });
      return;
    }
    k.at(0, 0, .19, 0, (k) => { // rolled up to the desk, under whoever types
      castors(k, f);
      k.box(.17, .042, .24, 0, .362, -.03, "#1f2024", "plastic", { r: .01 }); k.tube([[.07, .38, .03], [.17, .378, .035], [.235, .372, .04]], .006, "#1f2024", "plastic", { n: 6, m: 6 }); bit(k, .05, .008, .024, .245, .367, .04, "#1f2024", "plastic"); disc(k, .02, .03, -.1, .38, .02, "#1f2024", "plastic", { n: 10 }); // tilt box, lever and knob
      loft(k, "pan", [[0, .4], [.7, .4], [.93, .415], [.985, .437], [.9, .44], [0, .44]], (u, v, t) => [u * .252, t - .03 * Math.max(0, v - .5) * (t > .41 ? 1 : 0), v * .246], f, "plastic");
      seatPad(k, c, "fabric");
      const at = backAt(.6, .54, .014); loft(k, "mesh", [[0, -.5], [.5, -.5], [.99, -.5], [.99, .5], [.75, .5], [.5, .5], [.25, .5], [0, .5]], at, c, "cloth", { n: 32, e: 5 });
      k.tube([...Array(32)].map((_, i) => at(...rim(i / 32 * PI * 2, 5), 0)), .0135, f, "plastic", { closed: true, n: 56, m: 6 });
      k.tube([[0, .385, -.1], [0, .39, -.23], [0, .46, -.31], [0, .64, -.318], [0, .82, -.316]], .021, f, "plastic", { n: 18, m: 7, open: true }); // the spine and the fork that holds the frame
      k.tube([[-.232, .98, -.246], [-.12, .895, -.302], [0, .82, -.316], [.12, .895, -.302], [.232, .98, -.246]], .0125, f, "plastic", { n: 14, m: 6, open: true }); k.tube([[-.212, .7, -.19], [-.1, .7, -.238], [0, .7, -.25], [.1, .7, -.238], [.212, .7, -.19]], .016, f, "plastic", { n: 10, m: 6, open: true }); k.box(.05, .04, .06, 0, .68, -.28, f, "plastic", { r: .01 });
      for (const s of [-1, 1]) {
        k.slab([[.13, .395], [.285, .395], [.314, .42], [.314, .632], [.292, .632], [.292, .432], [.275, .416], [.13, .416]].map(([a, b]) => [s * a, b]), .05, 0, 0, -.02, f, "plastic", { b: .007 }); k.box(.034, .06, .062, s * .303, .55, -.02, "#1f2024", "plastic", { r: .01 });
        k.at(s * .303, 0, 0, 0, (k) => loft(k, "arm", [[0, 0], [.85, 0], [1, .3], [1, .6], [.86, .92], [.5, 1], [0, 1]], (u, v, t) => [u * .043, .63 + t * .03, v * .13 + .01], "#2b2d32", "plastic", { n: 16 }));
      }
    });
  });
}

// ---- desks ----
export const WOOD = { default: ["#b98d62", "#4d443d"], football: ["#c39a6b", "#365a49"], fashion: ["#ede4dd", "#b58f86"], gothic: ["#4a3123", "#2b1c14"], music: ["#3b3a40", "#1d1d21"], travel: ["#b98a58", "#456473"], dream: ["#6b6094", "#373158"], cheese: ["#c99a5e", "#80573a"] };
// case of the monitor, keyboard with its caps and accent keys, mat, pot, pen cup, notebook
const GEAR = {
  default: ["#c3c6ca", "#c9ccd0", "#f0f0ee", "#8b9199", "#6b6863", "#b4684a", "#4d5f82", "#c98f3c"], football: ["#3a3d42", "#34373c", "#54585f", "#c9a13c", "#494b4b", "#e6e1d4", "#2b5a40", "#a8433b"],
  fashion: ["#eeebe7", "#e4d9d2", "#fbf8f5", "#c98a9f", "#cbb5a6", "#f0ebe4", "#c9a25f", "#c07f92"], gothic: ["#2e2a2b", "#2b2728", "#4a4342", "#7e2f36", "#3c2a21", "#3b3638", "#6d5a41", "#5e2229"],
  music: ["#232327", "#232327", "#3b3b42", "#8d5bd0", "#2a2a30", "#3a3a42", "#56565f", "#7a4fb5"], travel: ["#bfc3c6", "#b9bdc1", "#ece8df", "#d0703f", "#8a5a38", "#3f7f96", "#a3703f", "#7a4a2c"],
  dream: ["#cfc6e6", "#b9aedb", "#e9e4f6", "#e6c46a", "#46397c", "#e2dcf2", "#8a78c4", "#e0bd68"], cheese: ["#e9e2d3", "#e3dac8", "#f7f2e6", "#dca437", "#9a6b43", "#f0e9da", "#c5553c", "#4f7a55"],
};
export const SCREEN = { w: .81, h: .49, at: [.5, 1.27, 1.6405], rx: .06 }; // where the picture goes (it faces the seat)

/** A handle on two posts on a front that looks to the seat (-z). */
const bow = (k, x, y, z, w, col = STEEL, fin = "brushed") => { for (const s of [-1, 1]) bit(k, .01, .01, .022, x + s * w * .4, y, z - .011, col, fin); k.box(w, .012, .01, x, y - .001, z - .025, col, fin, { r: .004 }); };
const ringPull = (k, x, y, z, col) => { k.cyl(.02, .017, .008, x, y + .012, z, col, "metal", { rx: -PI / 2, n: 12, r: .002 }); k.ball(.009, x, y + .012, z - .012, col, "metal", { n: 6 }); k.torus(.025, .0045, x, y - .012, z - .013, col, "metal", { n: 12, m: 5 }); };
const knob = (k, x, y, z, col, fin = "wood") => k.lathe([[0, 0], [.012, 0], [.009, .01], [.02, .02], [.018, .03], [0, .034]], x, y, z, col, fin, { rx: -PI / 2, n: 14 });
/** The drawer unit under the right end: fronts with real gaps before a dark box. */
function pedestal(k, c, front, fin, pull, o = {}) {
  const y0 = o.y0 ?? .055, rows = o.rows || [.13, .17, .3], sum = rows.reduce((a, b) => a + b), h = .705 - y0, x = 1.5, un = (h - .036 - .007 * (rows.length - 1)) / sum;
  k.box(.47, h, .6, x, y0, 1.455, c, fin, { r: .007 }); bit(k, .434, h - .03, .006, x, y0 + .015, 1.153, HOLE, "matte"); bit(k, .39, h - .1, .006, x, y0 + .05, 1.757, tone(c, .015), fin);
  let y = .705 - .018; rows.forEach((r, i) => { const hh = r * un; y -= hh; k.box(.434, hh, .018, x, y, 1.142, tone(front, (i % 2 - .5) * .014), fin, { r: .004, grain: 0 }); pull(k, x, y + hh * (i === rows.length - 1 ? .74 : .5), 1.133); y -= .007; });
  if (o.lock !== false) { k.cyl(.009, .009, .004, x + .18, .655, 1.133, STEEL, "metal", { rx: -PI / 2, n: 10, r: .001 }); }
  if (o.feet !== false) for (const a of [-.19, .19]) for (const b of [1.21, 1.7]) { disc(k, .025, .022, x + a, .025, b, "#26272b", "plastic", { n: 12 }); bit(k, .034, .014, .034, x + a, .044, b, "#3a3c41", "plastic"); }
}
/** Table top: a board with edge bands standing on a shadow line. */
function board(k, c, fin, o = {}) {
  const e = o.edge || tone(c, -.045), ef = o.edgeFin || fin, y = .776, h = .044;
  k.box(2.846, h, .806, .5, y, 1.46, c, fin, { r: .004, grain: 0 }); bit(k, 2.78, .014, .74, .5, .763, 1.46, tone(c, -.2), "matte");
  for (const s of [-1, 1]) { k.box(2.86, h - .003, .009, .5, y + .0005, 1.46 + s * .4055, e, ef, { r: .0035, grain: 0 }); k.box(.009, h - .003, .802, .5 + s * 1.4255, y + .0005, 1.46, e, ef, { r: .0035, grain: 2 }); }
}
const pillar = (k, x, z, y0, y1, w, d, c, fin) => k.box(w, y1 - y0, d, x, y0, z, c, fin, { r: .006, grain: 1 });
/** Steel frame: a loop at either end, a beam between them, feet to level it. */
function steelFrame(k, c, fin = "paint") {
  for (const x of [-.84, 1.84]) { for (const z of [1.125, 1.795]) { pillar(k, x, z, .018, .762, .052, .032, c, fin); k.cyl(.02, .02, .018, x, 0, z, "#232428", "plastic", { n: 10, r: .003 }); } k.box(.05, .03, .64, x, .05, 1.46, c, fin, { r: .005 }); k.box(.05, .03, .64, x, .731, 1.46, c, fin, { r: .005 }); }
  k.box(2.62, .04, .026, .5, .721, 1.795, c, fin, { r: .005 });
}
const moon = (R, n = 14) => { const p = []; for (let i = 0; i <= n; i++) { const a = .75 + i / n * (2 * PI - 1.5); p.push([Math.cos(a) * R, Math.sin(a) * R]); } for (let i = n - 1; i > 0; i--) { const t = i / n * 2 - 1, y = -t * R * Math.sin(.75); p.push([Math.cos(.75) * R - Math.sqrt(Math.max(0, 1 - t * t)) * R * 1.05, y]); } return p; };
const star = (R, r = R * .42, n = 5) => [...Array(n * 2)].map((_, i) => { const a = PI / 2 + i * PI / n, q = i % 2 ? r : R; return [Math.cos(a) * q, Math.sin(a) * q]; });
const arch = (w, h, n = 5) => { const p = [[-w / 2, 0], [w / 2, 0]], s = h - w * .87; for (let i = 0; i <= n; i++) { const a = i / n * PI / 3; p.push([-w / 2 + Math.cos(a) * w, s + Math.sin(a) * w]); } for (let i = n - 1; i >= 0; i--) { const a = i / n * PI / 3; p.push([w / 2 - Math.cos(a) * w, s + Math.sin(a) * w]); } return p; }; // pointed, struck from two centres
/** Half round staves side by side (seen from above), n of them over a width w. */
const flutes = (w, n, r) => { const p = [[w / 2, 0], [-w / 2, 0]]; for (let i = 0; i < n; i++) for (let j = i ? 1 : 0; j <= 5; j++) { const a = PI - j / 5 * PI; p.push([-w / 2 + (i + .5) * w / n + Math.cos(a) * w / n / 2, .008 + Math.sin(a) * r]); } return p; };

const BODY = {
  default(k, a, b) {
    board(k, a, "wood"); steelFrame(k, b); k.box(2.44, .3, .018, .5, .4, 1.8, tone(a, -.02), "wood", { r: .004 }); for (const x of [-.5, 1.5]) { bit(k, .05, .06, .014, x, .69, 1.812, b, "paint"); for (const s of [-1, 1]) k.cyl(.005, .005, .004, x + s * .014, .704, 1.819, STEEL, "metal", { rx: PI / 2, n: 6, r: .001 }); }
    pedestal(k, tone(a, -.03), a, "wood", (k, x, y, z) => bow(k, x, y, z, .15));
  },
  football(k, a, b) { // sheet steel in pitch green with the lines of the centre spot
    board(k, a, "wood"); steelFrame(k, "#ece9e0", "enamel"); k.box(2.56, .36, .016, .5, .345, 1.806, b, "paint", { r: .006 }); const l = "#e9e8df", z = 1.8155;
    bit(k, .013, .34, .003, .5, .355, z, l, "paint"); k.torus(.115, .0065, .5, .525, z - .003, l, "paint", { n: 36, m: 6 }); k.cyl(.015, .015, .004, .5, .525, z - .002, l, "paint", { rx: PI / 2, n: 12, r: .001 });
    for (const s of [-1, 1]) { bit(k, .2, .011, .003, .5 + s * 1.165, .425, z, l, "paint"); bit(k, .2, .011, .003, .5 + s * 1.165, .615, z, l, "paint"); bit(k, .011, .2, .003, .5 + s * 1.07, .4255, z + .0005, l, "paint"); }
    pedestal(k, b, tone(b, .03), "paint", (k, x, y, z) => { bow(k, x, y + .012, z, .12, "#e6e2d6", "enamel"); for (let i = 0; i < 3; i++) bit(k, .12, .005, .003, x, y - .028 - i * .012, z - .0005, HOLE, "matte"); });
  },
  fashion(k, a, b) { // pale lacquer, reeded front, brass
    const br = "#d0b487"; board(k, a, "enamel", { edge: br, edgeFin: "brass" });
    for (const x of [-.83, 1.83]) for (const z of [1.13, 1.79]) { k.lathe([[0, 0], [.013, 0], [.015, .012], [.0155, .1], [.027, .742], [.036, .748], [.036, .762], [0, .762]], x, 0, z, br, "brass", { n: 16 }); }
    k.box(2.6, .02, .03, .5, .73, 1.79, br, "brass", { r: .005 }); plan(k, flutes(2.5, 50, .017).map(([x, z]) => [x, z]), .33, .5, .39, 1.785, tone(a, -.03), "enamel", { b: .002 }); for (const y of [.376, .72]) k.box(2.51, .014, .036, .5, y, 1.798, br, "brass", { r: .004 });
    pedestal(k, a, tone(a, .012), "enamel", (k, x, y, z) => bow(k, x, y, z, .11, br, "brass"), { rows: [.15, .15, .15, .15], lock: false, feet: false }); for (const p of [1.31, 1.69]) for (const z of [1.2, 1.7]) k.cyl(.011, .014, .057, p, 0, z, br, "brass", { n: 12, r: .003 });
  },
  gothic(k, a, b) { // carved oak: turned legs, blind arches, iron
    const iron = "#3b393c"; k.box(2.86, .036, .82, .5, .784, 1.46, a, "wood", { r: .011, grain: 0 }); k.box(2.8, .014, .765, .5, .771, 1.46, tone(a, -.05), "lacquer", { r: .005, grain: 0 }); k.box(2.74, .014, .71, .5, .758, 1.46, tone(a, -.09), "wood", { r: .005, grain: 0 });
    for (const x of [-.83, 1.83]) { for (const z of [1.13, 1.79]) { bit(k, .088, .17, .088, x, .59, z, b, "wood", { grain: 1 }); k.lathe([[0, 0], [.03, 0], [.044, .02], [.04, .045], [.026, .055], [.026, .065], [0, .065]], x, 0, z, b, "wood", { n: 12 }); bit(k, .08, .1, .08, x, .064, z, b, "wood", { grain: 1 }); k.lathe([[0, 0], [.036, 0], [.036, .012], [.02, .022], [.022, .05], [.044, .12], [.05, .18], [.042, .235], [.022, .27], [.022, .285], [.038, .3], [.038, .312], [.022, .326], [.026, .4], [.038, .418], [.038, .428], [0, .428]], x, .163, z, tone(b, .02), "wood", { n: 12 }); } bit(k, .05, .05, .6, x, .09, 1.46, b, "wood"); }
    bit(k, 2.6, .05, .05, .5, .09, 1.79, b, "wood"); k.box(2.58, .43, .03, .5, .32, 1.785, tone(a, -.04), "wood", { r: .005 }); for (const [y, h] of [[.305, .03], [.728, .028]]) k.box(2.58, h, .056, .5, y, 1.79, a, "wood", { r: .01 });
    for (let i = 0; i < 6; i++) { const x = .5 + (i - 2.5) * .42, w = .32, h = .36, A = arch(w, h); k.slab(A, .006, x, .345, 1.802, tone(b, -.035), "wood", { b: .001 }); k.tube([...A.slice(1), A[0]].map(([p, q]) => [x + p, .345 + q, 1.805]), .0095, tone(a, .035), "wood", { n: 16, m: 5, t: .1, open: true }); for (const s of [-1, 1]) { const L = arch(w * .4, h * .52, 2); k.tube([...L.slice(1), L[0]].map(([p, q]) => [x + s * w * .23 + p, .35 + q, 1.806]), .0055, a, "wood", { n: 9, m: 4, t: .1, open: true }); } k.torus(.034, .0055, x, .588, 1.806, a, "wood", { n: 12, m: 4 }); for (let j = 0; j < 4; j++) k.ball(.0105, x + Math.cos(j * PI / 2) * .014, .588 + Math.sin(j * PI / 2) * .014, 1.804, a, "wood", { n: 4 }); if (i < 5) bit(k, .03, .4, .02, x + .21, .33, 1.804, a, "wood"); }
    for (const x of [-.915, 1.915]) for (const z of [1.065, 1.855]) { const s = x < 0 ? 1 : -1, t = z < 1.4 ? 1 : -1; bit(k, .13, .005, .024, x + s * .06, .818, z + t * .006, iron, "metal", { rough: .55 }); bit(k, .024, .005, .13, x + s * .006, .8185, z + t * .06, iron, "metal", { rough: .55 }); }
    pedestal(k, b, a, "wood", (k, x, y, z) => { ringPull(k, x, y, z, iron); for (const s of [-1, 1]) bit(k, .07, .014, .003, x + s * .18, y + .005, z - .001, iron, "metal", { rough: .55 }); }, { lock: false, y0: .03, feet: false });
  },
  music(k, a, b) { // a mixing desk: black ash, slats, a rack and a strip of light
    board(k, a, "wood", { edge: "#77777d", edgeFin: "brushed" });
    for (const x of [-.86, 1.86]) { k.slab([[-.36, 0], [.34, 0], [.36, .762], [-.36, .762]], .05, x, .012, 1.46, b, "paint", { ry: PI / 2, b: .005 }); for (const z of [1.18, 1.74]) k.cyl(.02, .02, .013, x, 0, z, "#111113", "plastic", { n: 10, r: .003 }); }
    bit(k, 2.66, .5, .012, .5, .22, 1.772, "#141416", "matte"); for (let i = 0; i < 38; i++) k.add(once("slat", () => new T.BoxGeometry(.036, .5, .022)), tone("#6a4a36", (rnd(i) - .5) * .05), "wood", .5 + (i - 18.5) * .0695, .47, 1.789);
    bit(k, 2.6, .008, .012, .5, .752, 1.8, "#9a6ae0", "softglow");
    k.box(.5, .56, .56, 1.5, .1, 1.47, "#1b1b1e", "paint", { r: .005 }); for (const s of [-1, 1]) bit(k, .03, .53, .006, 1.5 + s * .222, .115, 1.187, "#55555b", "brushed"); // rack
    [["#2c2c31", .1], ["#8f9196", .06], ["#25252a", .15], ["#3a3a41", .1], ["#1f1f23", .09]].reduce((y, [c, h], i) => { bit(k, .412, h - .006, .022, 1.5, y, 1.182, c, i === 1 ? "brushed" : "paint"); for (let j = 0; j < (i === 2 ? 0 : 6); j++) { k.cyl(.011, .009, .016, 1.35 + j * .042, y + h / 2 - .003, 1.171, i % 2 ? "#1c1c20" : "#a5a5ab", "metal", { rx: -PI / 2, n: 10, r: .002 }); } if (i === 2) for (let j = 0; j < 9; j++) bit(k, .3, .004, .002, 1.5, y + .02 + j * .012, 1.1705, HOLE, "matte"); k.ball(.005, 1.665, y + h / 2, 1.17, i % 2 ? "#e0a63c" : "#5fd08a", "glow", { n: 6 }); return y + h; }, .125);
    for (const [x, r] of [[-.13, .3], [1.13, -.3]]) k.at(x, .82, 1.7, r, (k) => { // near field speakers, turned to the ears
      for (const q of [-.05, .05]) k.box(.03, .012, .15, q, 0, 0, "#101012", "plastic", { r: .004 }); k.box(.175, .27, .19, 0, .012, 0, "#26262a", "plastic", { r: .012 }); bit(k, .165, .26, .008, 0, .017, -.096, "#1b1b1e", "plastic");
      k.lathe([[0, .012], [.018, .012], [.024, .004], [.056, .016], [.062, .02], [.068, .016], [.07, 0]], 0, .102, -.095, "#c2a04e", "satin", { rx: -PI / 2, n: 24 }); k.lathe([[0, .012], [.012, .01], [.016, .004], [.03, .008], [.032, 0]], 0, .218, -.098, "#8b8b92", "metal", { rx: -PI / 2, n: 16 }); bit(k, .11, .015, .003, 0, .025, -.1005, HOLE, "matte"); k.ball(.004, .065, .03, -.101, "#5fd08a", "glow", { n: 6 });
      bit(k, .13, .1, .004, 0, .05, .096, "#3c3c42", "brushed"); for (let i = 0; i < 4; i++) bit(k, .11, .004, .012, 0, .17 + i * .016, .098, "#3c3c42", "paint");
    });
  },
  travel(k, a, b) { // a campaign desk: teak and brass on folding legs, its front like a steamer trunk
    const br = "#bb9250", z = 1.775; board(k, a, "lacquer");
    for (const x of [-.905, 1.905]) for (const q of [1.075, 1.845]) bit(k, .075, .048, .075, x + (x < 0 ? -.003 : .003), .7745, q + (q < 1.4 ? -.005 : .005), br, "brass");
    for (const x of [-.84, 1.84]) { for (const s of [-1, 1]) k.tilt(x + s * .013, .381, 1.46, s * .7, 0, 0, (k) => k.box(.024, .93, .05, 0, -.465, 0, tone(a, -.07), "wood", { r: .005 })); disc(k, .02, .06, x, .381, 1.46, br, "brass"); k.box(.056, .03, .7, x, .735, 1.46, tone(a, -.07), "wood", { r: .005 }); k.box(.056, .03, .7, x, 0, 1.46, tone(a, -.07), "wood", { r: .005 }); }
    k.box(2.54, .43, .04, .5, .325, z, b, "leather", { r: .01 }); for (const y of [.325, .725]) k.box(2.55, .032, .052, .5, y, z, tone(a, -.05), "wood", { r: .006 }); for (const x of [-.34, 1.34]) { bit(k, .055, .44, .012, x, .322, z + .022, "#7a4f31", "leather"); bit(k, .075, .05, .008, x, .52, z + .031, br, "brass"); bit(k, .045, .024, .004, x, .533, z + .0355, "#7a4f31", "leather"); }
    for (const s of [-1, 1]) for (const y of [.322, .69]) k.box(.075, .07, .062, .5 + s * 1.24, y, z, br, "brass", { r: .004 }); k.box(.12, .1, .008, .5, .62, z + .021, br, "brass", { r: .004 }); k.cyl(.014, .014, .008, .5, .665, z + .024, tone(br, -.12), "brass", { rx: PI / 2, n: 12, r: .002 }); k.box(.05, .04, .014, .5, .575, z + .021, br, "brass", { r: .004 });
    [[-.02, .43, .14, .1, "#e7dcc0", "#b4533a", .1], [.93, .55, .11, .11, "#d9b45e", "#34556b", -.14], [1.0, .4, .15, .08, "#dfe3dc", "#4d7f68", .06], [-.7, .47, .13, .1, "#e4d3b4", "#8a3f3a", -.08]].forEach(([x, y, w, h, c, d, r], i) => { bit(k, w, h, .003, x, y, z + .021, c, "paper", { rz: r }); if (i === 1) k.cyl(.036, .036, .002, x, y + h / 2, z + .0225, d, "paper", { rx: PI / 2, n: 18, r: .0005 }); else bit(k, w * .8, h * .34, .002, x, y + h * .36, z + .0228, d, "paper", { rz: r }); });
    pedestal(k, tone(a, -.04), a, "lacquer", (k, x, y, z) => { bit(k, .1, .05, .004, x, y - .025, z - .001, br, "brass"); bit(k, .07, .026, .003, x, y - .013, z - .0025, tone(br, -.2), "brass"); bit(k, .06, .007, .007, x, y - .01, z - .005, br, "brass"); }, { feet: false, y0: .04 }); for (const p of [1.32, 1.68]) for (const q of [1.2, 1.7]) k.cyl(.02, .028, .042, p, 0, q, br, "brass", { n: 14 });
  },
  dream(k, a, b) { // night blue lacquer above a bank of cloud, moon and stars inlaid in gilt
    const g = "#d8bd86"; board(k, a, "enamel", { edge: g, edgeFin: "brass" });
    for (const x of [-.85, 1.85]) for (const z of [1.13, 1.79]) { k.lathe([[0, 0], [.018, 0], [.03, .015], [.03, .035], [.016, .055], [.019, .2], [.036, .62], [.046, .7], [.046, .762], [0, .762]], x, 0, z, tone(b, .05), "enamel", { n: 18 }); k.torus(.018, .006, x, .06, z, g, "brass", { rx: PI / 2, n: 16, m: 6 }); }
    k.box(2.62, .4, .024, .5, .35, 1.785, b, "enamel", { r: .006 });
    const cloud = (w, seed) => { const p = [[w / 2, 0], [-w / 2, 0]]; let x = -w / 2; for (let i = 0; x < w / 2 - .02; i++) { const q = Math.min(.17 + .13 * rnd(seed + i), w / 2 - x), h = .05 + .07 * rnd(seed + i * 3.7); for (let j = i ? 1 : 0; j <= 7; j++) { const t = PI - j / 7 * PI; p.push([x + q / 2 + Math.cos(t) * q / 2, .035 + Math.sin(t) * h]); } x += q; } return p.reverse(); };
    k.slab(cloud(2.6, 3), .016, .5, .335, 1.803, "#a79bd0", "satin", { b: .004 }); k.slab(cloud(2.56, 11), .016, .5, .315, 1.818, "#ddd6ee", "satin", { b: .004 });
    k.slab(moon(.085), .01, .16, .6, 1.8, g, "softglow", { b: .002, rz: .35, glow: .25, metal: .5, rough: .35 }); [[-.55, .63, .03], [-.28, .55, .018], [.5, .66, .02], [.72, .55, .034], [1.02, .65, .022], [1.35, .58, .028], [-.72, .52, .014], [1.6, .67, .016], [-.05, .69, .013]].forEach(([x, y, r], i) => k.slab(star(r), .006, x, y, 1.799, g, "softglow", { b: .001, rz: i, glow: .3, metal: .5, rough: .35 }));
    pedestal(k, b, tone(a, .02), "enamel", (k, x, y, z) => { knob(k, x, y, z, g, "brass"); k.torus(.024, .0025, x, y, z - .001, g, "brass", { n: 18, m: 5 }); }, { lock: false, feet: false, y0: .05 }); for (const p of [1.32, 1.68]) for (const q of [1.2, 1.7]) k.ball(.028, p, .028, q, g, "brass", { n: 10 });
  },
  cheese(k, a, b) { // farmhouse: oak planks between end boards, a painted frame with pegs
    const cream = "#e3d9c0"; for (let i = 0; i < 4; i++) k.box(2.62, .05, .2025, .5, .77, 1.46 + (i - 1.5) * .2045, tone(a, [.012, -.02, .004, -.01][i]), "wood", { r: .005, grain: 0 }); for (const s of [-1, 1]) { k.box(.117, .052, .82, .5 + s * 1.3705, .769, 1.46, tone(a, -.03), "wood", { r: .006, grain: 2 }); for (let i = 0; i < 4; i++) k.cyl(.008, .008, .003, .5 + s * 1.37, .8195, 1.46 + (i - 1.5) * .205, tone(a, -.18), "rawwood", { n: 8, r: .001 }); }
    bit(k, 2.7, .012, .72, .5, .757, 1.46, tone(a, -.24), "matte");
    for (const x of [-.83, 1.83]) { for (const z of [1.13, 1.79]) { k.box(.092, .2, .092, x, .557, z, cream, "paint", { r: .007 }); k.lathe([[0, 0], [.028, 0], [.034, .03], [.026, .05], [.03, .075], [.044, .3], [.046, .42], [.034, .47], [.03, .485], [.045, .5], [.045, .52], [.032, .535], [.036, .56], [0, .56]], x, 0, z, cream, "paint", { n: 20 }); } k.box(.03, .13, .58, x, .625, 1.46, cream, "paint", { r: .005 }); }
    k.box(2.58, .13, .03, .5, .625, 1.79, cream, "paint", { r: .005 }); for (const y of [.31]) k.box(2.58, .05, .03, .5, y, 1.79, cream, "paint", { r: .005 }); for (let i = 0; i < 16; i++) bit(k, .157, .27, .014, .5 + (i - 7.5) * .161, .358, 1.786, tone(cream, -.02 - .02 * rnd(i)), "paint");
    for (const x of [-.36, .5, 1.36]) { k.box(.72, .098, .012, x, .641, 1.808, tone(cream, .025), "paint", { r: .005 }); k.at(x, .69, 1.813, PI, (k) => knob(k, 0, 0, 0, b)); } // blind drawers
    pedestal(k, tone(cream, -.03), tone(cream, .02), "paint", (k, x, y, z) => knob(k, x, y, z, b), { lock: false, y0: .02, feet: false });
  },
};
function gear(k, theme, o) {
  const [scr, kb, key, acc, mat, pot, cupC, book] = GEAR[theme] || GEAR.default, dark = tone(scr, -.12), y = .82;
  // mat, keyboard, mouse (the right hand is on the side of small x)
  bit(k, .84, .0045, .3, .42, y, 1.215, mat, { fashion: "leather", gothic: "leather", travel: "leather", cheese: "leather" }[theme] || "fabric");
  k.tilt(.52, y + .0095, 1.205, -.035, 0, 0, (k) => {
    k.box(.48, .013, .182, 0, -.002, 0, kb, "brushed", { r: .005, metal: theme === "default" || theme === "travel" ? .8 : .2 }); bit(k, .46, .002, .164, 0, .0098, 0, tone(kb, -.16), "matte");
    const U = .455 / 15, main = [], extra = []; [[1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25], [2.25, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2.75], [1.75, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2.25], [1.5, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1.5], [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2], Array(15).fill(1)].forEach((row, r) => { let x = 7.5; row.forEach((w, i) => { (r === 5 && !i || r === 2 && i === 12 ? extra : main).push([(x - w / 2) * U, r === 5 ? .0755 : -.066 + r * .0285, w * U - .0035, r === 5 ? .017 : .025]); x -= w; }); });
    k.add(caps("keys", main, .0065), key, "plastic", 0, .0115, 0); k.add(caps("keys2", extra, .0065), acc, "plastic", 0, .0115, 0);
  });
  k.at(.155, y + .0045, 1.2, .08, (k) => { loft(k, "mouse", [[0, 0], [.93, 0], [1, .12], [.99, .4], [.9, .72], [.68, .93], [.35, 1], [0, 1.01]], (u, v, t) => [u * (.034 + .004 * v * v), t * (.038 - .012 * v * v - .006 * v), v * .058], theme === "fashion" || theme === "cheese" || theme === "dream" ? "#f1eee9" : key === "#f0f0ee" ? "#eceded" : "#34363b", "plastic", { n: 24, e: 2.5 }); disc(k, .009, .007, 0, .031, .026, dark, "plastic", { n: 10, r: .002 }); });
  // the monitor (its picture is live: view.js): frame, domed back, hinge, column with the cable, foot
  k.tilt(...SCREEN.at, SCREEN.rx, 0, 0, (k) => {
    k.box(.832, .516, .016, 0, -.26, .0105, "#1d1e21", "plastic", { r: .006 }); k.box(.842, .526, .016, 0, -.265, .0225, scr, theme === "gothic" ? "paint" : "satin", { r: .008, metal: scr[1] > "a" && theme !== "cheese" && theme !== "fashion" ? .35 : 0, rough: .42 });
    loft(k, "monitor", [[1, 0], [.985, .3], [.9, .62], [.72, .9], [.55, 1], [0, 1]], (u, v, t) => [u * .36, v * .205, .03 + t * .026], scr, "satin", { e: 7, n: 40, rough: .45 });
    for (let i = 0; i < 9; i++) for (const s of [-1, 1]) bit(k, .022, .005, .003, s * (.05 + i * .021), .148, .0545, HOLE, "matte"); bit(k, .17, .15, .008, 0, -.085, .0565, dark, "satin"); for (const [p, q] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) k.cyl(.0055, .0055, .003, p * .067, -.01 + q * .057, .06, STEEL, "metal", { rx: PI / 2, n: 8, r: .001 });
    k.ball(.0035, .38, -.2535, .001, "#e8f2ec", "glow", { n: 6 });
    if (theme !== "gothic" && theme !== "fashion") bit(k, .07, .07, .0015, .43, .11, -.0015, "#efd070", "paper", { rz: .07 }); // a note stuck to the frame
  });
  k.box(.27, .012, .2, .5, y, 1.7, scr, "satin", { r: .005, rough: .42 }); bit(k, .25, .004, .18, .5, y + .0115, 1.7, tone(scr, .02), "satin"); k.tilt(.5, y + .012, 1.752, -.035, 0, 0, (k) => { k.box(.062, .43, .02, 0, 0, 0, scr, "satin", { r: .008, rough: .42 }); k.cyl(.013, .013, .003, 0, .1, .0095, dark, "matte", { rx: PI / 2, n: 14, r: .001 }); }); k.box(.05, .06, .035, .5, 1.21, 1.722, dark, "plastic", { r: .008 });
  k.lathe([[0, 0], [.03, 0], [.034, .003], [.031, .005], [.024, .0035], [0, .003]], .78, y, 1.79, "#26272b", "plastic", { n: 20 }); // cable hole
  k.tube([[.44, 1.15, 1.706], [.445, 1.1, 1.735], [.5, 1.04, 1.772], [.505, .93, 1.785], [.52, .84, 1.815], [.6, .828, 1.835], [.72, .828, 1.82], [.77, .835, 1.795], [.78, .8, 1.79]], .0052, "#2a2b2f", "plastic", { n: 26, m: 5 });
  bit(k, .9, .006, .13, .35, .665, 1.68, "#3a3c41", "paint"); for (const z of [1.615, 1.745]) bit(k, .9, .05, .006, .35, .665, z, "#3a3c41", "paint"); for (const x of [-.06, .76]) bit(k, .012, .1, .13, x, .665, 1.68, "#3a3c41", "paint"); // tray with a power strip
  k.box(.36, .03, .045, .3, .672, 1.68, "#e8e7e3", "plastic", { r: .005 }); k.tube([[.78, .8, 1.79], [.76, .74, 1.74], [.66, .7, 1.69], [.48, .69, 1.68]], .0052, "#2a2b2f", "plastic", { n: 14, m: 6 }); 
  // notebook and pen, a plant on every other desk
  k.at(1.1, y, 1.3, -.16, (k) => { bit(k, .19, .004, .27, 0, 0, 0, book, "leather"); bit(k, .182, .015, .262, -.002, .004, 0, "#efe9da", "paper"); bit(k, .19, .004, .27, 0, .019, 0, book, "leather"); bit(k, .007, .024, .2705, .072, 0, 0, tone(book, -.12), "cloth"); k.tilt(-.03, .0285, .01, 0, .35, 0, (k) => { k.rod([0, 0, -.065], [0, 0, .05], .0055, "#2f4256", "gloss", { m: 7 }); k.cyl(.005, .0012, .016, 0, 0, -.068, STEEL, "metal", { rx: -PI / 2, n: 7, r: .001 }); bit(k, .003, .003, .045, 0, .005, .025, STEEL, "metal"); }); });
  if (o.plant) plant(k, 1.74, 1.27, false, { y, s: .46, pot }); else { k.lathe([[0, 0], [.042, 0], [.045, .004], [.045, .118], [.041, .12], [.04, .01], [0, .01]], 1.74, y, 1.27, cupC, theme === "fashion" ? "brass" : theme === "gothic" ? "copper" : "ceramic", { n: 20 }); [["#3d5f86", .9], ["#d2a43f", 2.6], ["#a5463c", 4.3], ["#2b2c30", 5.4]].forEach(([c, a], i) => { const p = (r, h) => [1.74 + Math.cos(a) * r, y + h, 1.27 + Math.sin(a) * r]; k.rod(p(-.012, .014), p(.045, .16 + i * .008), .0055, c, "gloss", { m: 6, n: 1 }); }); }
}
export function desk(k, theme = "default", o = {}) { const t = BODY[theme] ? theme : "default"; BODY[t](k, ...WOOD[t]); gear(k, t, o); }

// ---- meeting room and store ----
export const work = {
  bin(k) { // powder coated steel with a rolled rim, a bag folded over it
    k.at(.5, 0, .5, 0, (k) => {
      const c = "#5d666e"; k.lathe([[0, .012], [.165, .012], [.17, 0], [.182, 0], [.186, .008], [.186, .03], [.18, .036], [.187, .1], [.1905, .104], [.1915, .112], [.189, .116], [.2205, .4], [.2245, .404], [.2255, .412], [.2225, .416], [.2305, .51], [.236, .513], [.239, .52], [.236, .526], [.226, .52], [.215, .47], [.18, .04], [0, .03]], 0, 0, 0, c, "paint", { n: 48 });
      loft(k, "bag", [[.955, .455], [1, .458], [1.004, .5], [1, .528], [.968, .539], [.93, .528], [.87, .48], [.82, .4], [.74, .3], [0, .28]], (u, v, y) => { const a = Math.atan2(v, u), q = Math.hypot(u, v), w = Math.sin(a * 5) * .5 + Math.sin(a * 13 + 1.3) * .3 + Math.sin(a * 23) * .2, low = Math.max(0, (.528 - y) / .07), f = q > .94 ? 1 + .012 * low * w : 1 - .012 * (1 + w) * Math.min(1, low); return [u * .245 * f, y + (q > .94 ? .014 * low * w : 0), v * .245 * f]; }, "#d3d6d5", "satin", { n: 96, e: 2, rough: .42 });
      crumple(k, .075, .06, .455, .03, "#efeee8", 1); crumple(k, .064, -.075, .45, -.05, "#ead9a0", 2); crumple(k, .06, -.03, .45, .095, "#d5dfe6", 3); crumple(k, .066, .03, .43, -.105, "#f3f1ea", 4); k.cyl(.034, .027, .1, -.1, .44, .06, "#e9e4d8", "paper", { n: 14, r: .003, rz: .9 }); 
    });
  },
  meetingTable(k) { // boat shaped top in two halves, a hatch for the cables, two steel and wood feet
    const w = "#9c7048", half = (s) => { const p = []; for (const x of [0, .3, .6, .9, 1.2, 1.5, 1.75, 1.85, 1.88, 1.9, 1.917, 1.927, 1.93]) { const c = x > 1.85 ? Math.sqrt(Math.max(0, 1 - ((x - 1.85) / .08) ** 2)) * .08 - .08 : 0; p.push([s * (x + .0015), .81 - .06 * (x / 1.93) ** 2 + c]); } return [...p, ...p.slice().reverse().map(([a, b]) => [a, -b])]; };
    for (const s of [-1, 1]) { plan(k, half(s), .036, 2, .734, 1, tone(w, s * .008), "lacquer", { b: .004, grain: 0 }); plan(k, half(s).map(([x, z]) => [x * .985, z * .965]), .022, 2, .713, 1, tone(w, -.1), "wood", { b: .008, grain: 0 }); }
    const f = "#34363a"; for (const x of [.85, 3.15]) { bit(k, .5, .012, .9, x, .701, 1, f, "paint"); k.slab([[-.4, 0], [.4, 0], [.28, .66], [-.28, .66]], .1, x, .04, 1, "#6d4a30", "wood", { ry: PI / 2, b: .008, grain: 1 }); for (const s of [-1, 1]) bit(k, .012, .6, .03, x + s * .054, .07, 1, f, "brushed"); k.box(.34, .026, 1.16, x, .012, 1, f, "paint", { r: .008 }); for (const a of [-.13, .13]) for (const b of [-.52, .52]) k.cyl(.02, .02, .013, x + a, 0, 1 + b, "#1c1d20", "plastic", { n: 10, r: .003 }); }
    k.box(2.2, .09, .04, 2, .5, 1, f, "paint", { r: .006 });
    bit(k, .44, .005, .15, 2.62, .768, 1, "#a9adb2", "brushed"); bit(k, .41, .003, .055, 2.62, .7715, .968, "#26272a", "plastic"); bit(k, .41, .004, .062, 2.62, .7715, 1.036, "#b9bdc1", "brushed"); for (let i = 0; i < 4; i++) k.cyl(.019, .019, .002, 2.48 + i * .09, .774, .968, "#3c3e43", "plastic", { n: 14, r: .0005 });
    sheet(k, .75, .772, .62, .1); sheet(k, 1.72, .772, 1.4, PI - .12); for (const [x, z, a, c] of [[.93, .62, .3, "#2f4256"], [1.9, 1.38, -.4, "#7a2f35"]]) { k.at(x, .776, z, a, (k) => { k.rod([0, 0, -.06], [0, 0, .06], .0055, c, "gloss", { m: 7 }); bit(k, .003, .003, .045, 0, .0045, .03, STEEL, "metal"); }); }
    mug(k, 1.3, .77, .55, "#5b87a8"); mug(k, 2.25, .77, 1.45, "#d3a94a", { a: 2 });
    k.at(1.38, .77, 1.04, .2, (k) => { k.cyl(.17, .17, .01, 0, 0, 0, "#8a6242", "wood", { n: 32, r: .004 }); k.lathe([[0, 0], [.052, 0], [.058, .01], [.056, .09], [.034, .15], [.03, .19], [.042, .215]], -.05, .01, -.02, "#dcecf0", "glass", { n: 24 }); k.lathe([[0, 0], [.047, 0], [.052, .01], [.05, .085], [.045, .1], [0, .1]], -.05, .015, -.02, "#cfe4ea", "glass", { n: 20 }); for (const [x, z] of [[.075, .055], [.085, -.05]]) k.lathe([[0, .004], [.026, .004], [.028, 0], [.031, .085], [.029, .085], [.026, .012], [0, .012]], x, .01, z, "#dcecf0", "glass", { n: 18 }); }); // water and glasses
    k.at(3.28, .77, 1.3, -.2, (k) => { // laptop
      const c = "#a4a8ad"; k.box(.42, .013, .29, 0, .003, 0, c, "brushed", { r: .005 }); bit(k, .37, .001, .115, 0, .0155, -.05, "#222327", "matte"); const L = []; for (let r = 0; r < 5; r++) for (let i = 0; i < 14; i++) L.push([(i - 6.5) * .026, -.096 + r * .0225, .0225, .019]); k.add(caps("laptop", L, .003), "#3a3c42", "plastic", 0, .0165, 0); bit(k, .12, .001, .075, 0, .0157, .075, tone(c, -.05), "satin"); k.box(.3, .012, .014, 0, .008, -.144, "#2a2b2f", "plastic", { r: .005 });
      k.tilt(0, .014, -.146, -.35, 0, 0, (k) => { bit(k, .42, .28, .007, 0, 0, 0, c, "brushed"); bit(k, .408, .268, .002, 0, .006, .0036, "#17181b", "gloss"); k.picture(.39, .238, 0, .022, .0055, (g, w, h) => { g.fillStyle = "#f4f5f7"; g.fillRect(0, 0, w, h); g.fillStyle = "#1f3a4d"; g.fillRect(0, 0, w, .03); g.fillRect(0, 0, .07, h); g.fillStyle = "#dfe4e9"; g.fillRect(.09, .05, .28, .165); g.fillStyle = "#3f8fb5"; [.06, .1, .08, .13, .11, .145].forEach((v, i) => g.fillRect(.105 + i * .043, .207 - v, .028, v)); g.strokeStyle = "#d98a3d"; g.lineWidth = .005; g.beginPath(); [.05, .075, .07, .1, .115, .15].forEach((v, i) => (i ? g.lineTo : g.moveTo).call(g, .119 + i * .043, .2 - v)); g.stroke(); }, { px: 400, bright: .9 }); });
    });
    k.at(2.03, .77, 1, .3, (k) => { // conference phone: three arms round a dial
      const arm = (u, v, t) => { const a = Math.atan2(v, u), q = Math.hypot(u, v), r = q * (.125 + .045 * Math.cos(a * 3)); return [Math.cos(a) * r, t, Math.sin(a) * r]; }; loft(k, "phone", [[0, 0], [.93, 0], [1, .01], [.97, .024], [.8, .036], [.45, .046], [0, .048]], arm, "#2d2f34", "plastic", { n: 48, e: 2 });
      k.cyl(.05, .048, .008, 0, .044, 0, "#1b1c1f", "plastic", { n: 24, r: .003 }); k.torus(.052, .003, 0, .046, 0, "#5fd08a", "glow", { rx: PI / 2, glow: .6, n: 32, m: 6 }); for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) k.at(0, 0, 0, i * PI * 2 / 3, (k) => bit(k, .034 - j * .003, .002, .004, .083 + j * .0125, .0385 - j * .0032, 0, HOLE, "matte", { ry: PI / 2, rx: 0 }));
    });
  },
  meetingChair(k, o = {}) { chair(k, .5, .5, o.dir, { col: o.col || "#55688a", frame: "#33353a", four: true }); },
  cabinets(k) {
    for (let i = 0; i < 3; i++) {
      const x = .5 + i, c = ["#8b9198", "#90969c", "#878e95"][i], open = i === 1 ? .09 : 0; bit(k, .8, .05, .64, x, 0, .42, "#2b2d31", "matte");
      if (open) { k.box(.8, 1.05, .66, x, .05, .42, c, "paint", { r: .004 }); k.box(.86, .03, .7, x, 1.405, .41, c, "paint", { r: .01 }); for (const s of [-1, 1]) k.box(.03, 1.375, .7, x + s * .415, .045, .41, c, "paint", { r: .004 }); k.box(.84, 1.37, .02, x, .046, .071, c, "paint", { r: .0035 }); } else k.box(.86, 1.39, .7, x, .045, .41, c, "paint", { r: .01 });
      if (!open) bit(k, .815, 1.335, .006, x, .072, .761, HOLE, "matte"); else bit(k, .815, 1.0, .006, x, .072, .761, HOLE, "matte");
      for (let j = 0; j < 4; j++) {
        const y = .078 + j * .333, z = .775 + (j === 3 ? open : 0); k.box(.806, .325, .022, x, y, z, tone(c, .035 + (j % 2) * .006), "paint", { r: .005 }); const q = z + .011;
        bit(k, .15, .07, .004, x, y + .205, q + .001, STEEL, "brushed"); bit(k, .132, .052, .002, x, y + .214, q + .0032, "#efeadb", "paper"); bit(k, .09, .006, .001, x - .012, y + .244, q + .0045, "#5a5f66", "paper"); bit(k, .06, .005, .001, x - .027, y + .23, q + .0045, "#8b9097", "paper");
        bit(k, .22, .034, .003, x, y + .135, q + .0005, tone(c, -.16), "paint"); k.box(.21, .01, .02, x, y + .158, q + .01, STEEL, "brushed", { r: .004 }); bit(k, .21, .022, .006, x, y + .14, q + .018, STEEL, "brushed"); // hooded pull
        if (j === 3) { k.cyl(.013, .013, .006, x + .33, y + .28, q - .001, STEEL, "metal", { rx: PI / 2, n: 12, r: .002 }); bit(k, .003, .012, .001, x + .33, y + .274, q + .0055, HOLE, "matte"); }
      }
      if (open) { for (const s of [-1, 1]) bit(k, .012, .24, .66, x + s * .375, 1.1, .5, tone(c, -.08), "paint"); bit(k, .75, .008, .66, x, 1.1, .5, tone(c, -.1), "paint"); for (let j = 0; j < 9; j++) { const z = .845 - j * .035; bit(k, .7, .235 + rnd(j) * .012, .006, x, 1.11, z, ["#c9a873", "#bd9a63", "#d2b382"][j % 3], "card", { rx: (rnd(j * 3) - .5) * .06 }); bit(k, .11, .026, .004, x - .26 + (j % 5) * .13, 1.345, z, ["#c0564a", "#5b87a8", "#d3a94a"][j % 3], "plastic"); } }
    }
    k.at(.5, 1.436, .42, .06, (k) => { k.box(.46, .19, .33, 0, 0, 0, "#b98f5d", "card", { r: .004 }); k.box(.48, .055, .35, 0, .175, 0, "#c29a68", "card", { r: .005 }); bit(k, .13, .07, .002, 0, .06, .1655, "#efeadb", "paper"); for (const s of [-1, 1]) bit(k, .003, .024, .08, s * .23, .11, 0, HOLE, "matte"); });
    k.at(1.48, 1.436, .4, -.05, (k) => [["#44678a", .045, 0], ["#8f4038", .035, .1], ["#5b6b52", .04, -.06]].reduce((y, [c, h, r]) => { k.at(0, y, 0, r, (k) => { bit(k, .32, .004, .25, 0, 0, 0, c, "leather"); bit(k, .305, h - .008, .236, .003, .004, 0, "#ece6d6", "paper"); bit(k, .32, .004, .25, 0, h - .004, 0, c, "leather"); bit(k, .32, h - .001, .006, 0, .0005, .123, tone(c, -.03), "leather"); bit(k, .08, h * .5, .002, -.07, h * .25, .1265, "#e3dcc8", "paper"); }); return y + h; }, 0));
    plant(k, 2.5, .42, false, { y: 1.436, s: .7, pot: "#c9beac" });
  },
  boxes(k) {
    const tape = "#b08a58", b = (x, y, z, w, h, d, ry, c, open) => k.at(x, y, z, ry, (k) => {
      if (open) { // walls, flaps folded out, things inside
        for (const s of [-1, 1]) { bit(k, .012, h, d, s * (w / 2 - .006), 0, 0, c, "card", { grain: 2 }); bit(k, w - .024, h, .012, 0, 0, s * (d / 2 - .006), tone(c, -.01), "card", { grain: 0 }); k.tilt(s * (w / 2 - .004), h - .002, 0, 0, 0, -s * 1.02, (k) => bit(k, .008, .15, d - .03, 0, 0, 0, tone(c, .03), "card", { grain: 2 })); k.tilt(0, h - .002, s * (d / 2 - .004), s * (s > 0 ? 2.2 : .8), 0, 0, (k) => bit(k, w - .03, .17, .008, 0, 0, 0, tone(c, .035), "card", { grain: 0 })); }
        bit(k, w - .024, .01, d - .024, 0, h * .3, 0, tone(c, -.14), "card"); for (let i = 0; i < 5; i++) k.box(.05, h * .55 + rnd(i) * .03, .25, -.24 + i * .062, h * .31, -.12, ["#44678a", "#8f4038", "#d9d2c0", "#5b6b52", "#3a3c41"][i], "leather", { r: .004, rz: i === 4 ? -.12 : 0 }); k.rod([.2, h * .32, -.2], [.24, h + .16, -.13], .03, "#ede8da", "paper", { m: 14 }); k.rod([.12, h * .32, -.24], [.13, h + .08, -.22], .025, "#e3dcc9", "paper", { m: 12 }); for (let i = 0; i < 6; i++) crumple(k, .075, -.22 + (i % 3) * .2, h * .52, .08 + Math.floor(i / 3) * .13, "#d9c7a4", 10 + i);
      } else {
        k.box(w, h, d, 0, 0, 0, c, "card", { r: .007, grain: 0 }); bit(k, w - .03, .0015, .004, 0, h - .0004, 0, tone(c, -.2), "matte"); // where the flaps meet
        bit(k, w + .0025, .0016, .075, 0, h, 0, tape, "plastic", { rough: .3 }); for (const s of [-1, 1]) bit(k, .0016, .11, .075, s * (w / 2 + .0006), h - .1088, 0, tape, "plastic", { rough: .3 });
        bit(k, .085, .032, .003, -w * .02, h * .7, d / 2, HOLE, "matte");
      }
      const f = d / 2 + .0012; bit(k, .17, .115, .002, w * .24, h * .3, f, "#efece2", "paper"); for (let i = 0; i < 9; i++) bit(k, .004 + (i * 7 % 3) * .003, .036, .001, w * .24 - .06 + i * .015, h * .3 + .012, f + .0014, "#2b2c30", "paper"); for (const [q, l] of [[.092, .1], [.076, .12], [.062, .07]]) bit(k, l, .006, .001, w * .24 - .068 + l / 2, h * .3 + q, f + .0014, "#6b6e75", "paper");
      for (const s of [0, 1]) k.slab([[-.008, 0], [.008, 0], [.008, .035], [.02, .035], [0, .06], [-.02, .035], [-.008, .035]], .0016, -w * .36 + s * .055, h * .14, f, tone(c, -.3), "paper", { b: 0 }); bit(k, .1, .005, .0014, -w * .36 + .0275, h * .14 - .014, f, tone(c, -.3), "paper");
    });
    b(.5, 0, .46, .78, .62, .7, .04, "#b98f5f"); b(1.42, 0, .5, .72, .46, .66, -.1, "#b08656", true); b(.68, .6215, .46, .56, .38, .5, .2, "#c39b6c");
  },
  printer(k) {
    const w = "#7d5a3d", c = "#e3e3df", d = "#3b3d42"; // sideboard
    bit(k, 1.66, .05, .66, 1, 0, .43, "#26231f", "matte"); k.box(1.8, .43, .72, 1, .045, .42, tone(w, -.03), "wood", { r: .006 }); k.box(1.84, .028, .79, 1, .502, .44, w, "wood", { r: .006 }); bit(k, 1.82, .03, .74, 1, .474, .42, HOLE, "matte"); bit(k, 1.76, .4, .006, 1, .06, .781, HOLE, "matte");
    for (let i = 0; i < 4; i++) { const x = .1225 + .22 + i * .4385; k.box(.432, .392, .02, x, .064, .793, tone(w, [.012, -.006, .006, -.012][i]), "wood", { r: .004, grain: 1 }); const hx = x + (i % 2 ? -.17 : .17); for (const y of [.31, .4]) bit(k, .009, .009, .024, hx, y, .814, STEEL, "brushed"); k.box(.011, .125, .009, hx, .292, .829, STEEL, "brushed", { r: .004 }); }
    k.at(1.06, .53, .42, 0, (k) => { // copier: paper drawers, a dark mouth, the glass unit and the feeder
      for (const [a, b] of [[-.46, -.24], [.46, -.24], [-.46, .24], [.46, .24]]) k.cyl(.03, .03, .014, a, 0, b, "#222327", "plastic", { n: 10, r: .003 });
      k.box(1.06, .15, .6, 0, .012, 0, c, "plastic", { r: .014 }); bit(k, .95, .122, .006, 0, .026, .3, HOLE, "matte"); k.box(.944, .114, .02, 0, .03, .303, tone(c, .015), "plastic", { r: .005 }); bit(k, .26, .03, .004, 0, .1, .313, d, "plastic"); bit(k, .05, .026, .002, .38, .06, .3135, "#5b87a8", "paper");
      k.box(1.06, .16, .1, 0, .162, -.25, c, "plastic", { r: .008 }); k.box(.2, .16, .6, -.43, .162, 0, c, "plastic", { r: .012 }); k.box(.2, .16, .6, .43, .162, 0, c, "plastic", { r: .012 }); bit(k, .68, .012, .5, 0, .163, .04, d, "plastic"); bit(k, .67, .15, .01, 0, .168, -.195, "#1f2023", "matte");
      k.tilt(0, .185, -.17, .1, 0, 0, (k) => { bit(k, .6, .008, .5, 0, 0, .24, d, "plastic"); for (let i = 0; i < 4; i++) bit(k, .42, .0025, .3, (i % 2) * .008, .0085 + i * .0028, .31 + (i % 3) * .008, i % 2 ? "#f1f0ec" : "#f7f6f2", "paper", { ry: (i - 1.5) * .02 }); });
      k.box(1.06, .07, .6, 0, .324, 0, c, "plastic", { r: .012 }); bit(k, 1.03, .008, .57, 0, .391, 0, HOLE, "matte"); k.box(1.05, .035, .585, 0, .397, -.005, tone(c, -.025), "plastic", { r: .012 });
      k.box(.36, .085, .5, -.33, .428, -.02, c, "plastic", { r: .022 }); bit(k, .006, .03, .36, -.149, .452, -.02, HOLE, "matte"); k.tilt(-.15, .452, -.02, 0, 0, .16, (k) => { bit(k, .46, .008, .36, .23, 0, 0, d, "plastic"); for (const s of [-1, 1]) bit(k, .1, .022, .008, .14, .008, s * .152, d, "plastic"); for (let i = 0; i < 3; i++) bit(k, .4, .003, .285, .19 + i * .004, .009 + i * .0032, 0, "#f5f4f0", "paper", { ry: (i - 1) * .012 }); }); // the feeder with originals waiting
      k.tilt(.3, .345, .3, .75, 0, 0, (k) => { k.box(.4, .018, .15, 0, 0, .062, d, "plastic", { r: .006 }); bit(k, .17, .001, .1, -.09, .0178, .062, "#101214", "gloss"); k.picture(.16, .092, -.09, .0202 - .046, .062, (g, w, h) => { g.fillStyle = "#17394a"; g.fillRect(0, 0, w, h); g.fillStyle = "#e6eef2"; g.fillRect(.01, .01, .06, .008); ["#5fb2cf", "#6fbf8f", "#d9b35c", "#5fb2cf", "#8a9db0", "#8a9db0"].forEach((q, i) => { g.fillStyle = q; g.fillRect(.01 + (i % 3) * .049, .027 + Math.floor(i / 3) * .03, .042, .024); }); }, { px: 700, rx: -PI / 2, bright: .8 }); for (let r = 0; r < 3; r++) for (let i = 0; i < 3; i++) bit(k, .018, .004, .015, .04 + i * .025, .017, .036 + r * .024, "#8e939a", "plastic"); k.cyl(.013, .013, .005, .14, .017, .084, "#4d9a6b", "plastic", { n: 12, r: .001 }); k.ball(.004, .14, .019, .042, "#5fd08a", "glow", { n: 6 }); });
      for (let i = 0; i < 8; i++) bit(k, .003, .06, .012, .5305, .21, -.2 + i * .022, HOLE, "matte");
      k.tube([[.4, .08, -.3], [.41, .06, -.33], [.42, .012, -.36], [.42, -.03, -.387], [.42, -.2, -.388], [.42, -.52, -.388]], .006, "#2a2b2f", "plastic", { n: 14, m: 6 });
    });
    k.at(.29, .53, .4, .07, (k) => { for (let i = 0; i < 3; i++) k.box(.22, .055, .3, (i % 2) * .008, i * .0555, 0, ["#e9e7e0", "#dfe4e6", "#ebe9e2"][i], "paper", { r: .004, ry: (i - 1) * .05 }); for (let i = 0; i < 3; i++) bit(k, .2, .02, .001, (i % 2) * .008, i * .0555 + .018, .1512, ["#4d7f9b", "#4d7f9b", "#4d7f9b"][i], "paper", { ry: (i - 1) * .05 }); }); // reams of paper
  },
};
