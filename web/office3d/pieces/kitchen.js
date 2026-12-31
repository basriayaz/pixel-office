// The classic kitchen: counter, fridge, round table, stool, water cooler, coffee station.
// A builder gets a kit whose origin is the back left corner of the piece's first tile: x runs right, z towards the viewer, y up; 1 = one tile (about 90 cm).
import * as T from "../../vendor/three.js";
import { tone } from "../surface.js";
import { books, plant, mug, steam } from "./props.js";
const PI = Math.PI, C = Math.cos, S = Math.sin;
const OAK = "#b98d5c", WALNUT = "#6b4529", CREAM = "#e4ddcc", STEEL = "#c3c7ca", DARK = "#26272a", RECESS = "#2b2824", CHINA = "#efece4";

const UNIT = new T.BoxGeometry(1, 1, 1);
/** A plain box of 12 triangles, for slats, tiles, gaps and other thin things. */
const bit = (k, w, h, d, x, y, z, col, fin = "matte", o = {}) => k.add(UNIT, col, fin, x, y + h / 2, z, { sx: w, sy: h, sz: d, ...o });
const PEG = new Map();
/** A plain round peg (n * 4 triangles) for buttons, feet, posts; turned like any other part. */
const peg = (k, r, h, x, y, z, col, fin, o = {}) => { const n = o.n || 10; if (!PEG.has(n)) PEG.set(n, new T.CylinderGeometry(1, 1, 1, n).translate(0, .5, 0)); return k.add(PEG.get(n), col, fin, x, y, z, { ...o, sx: r, sy: h, sz: r }); };
/** The same peg from point a to point b. */
const stick = (k, a, b, r, col, fin, o = {}) => { const [x, y, z] = a.map((v, i) => b[i] - v), l = Math.hypot(x, y, z); return peg(k, r, l, ...a, col, fin, { ...o, rx: Math.acos(y / l), ry: Math.atan2(x, z) }); };
/** A turned part with crisp, slightly broken edges: every sharp corner gets a narrow chamfer and flat faces beside it (e: 0 = a hard corner, for small parts). */
function turn(k, pts, x, y, z, col, fin, o = {}) {
  const e = o.e ?? .004; let out = [];
  pts.forEach((p, i) => {
    const a = pts[i - 1], b = pts[i + 1]; if (!a || !b) return out.push(p);
    const u = [a[0] - p[0], a[1] - p[1]], v = [b[0] - p[0], b[1] - p[1]], lu = Math.hypot(...u), lv = Math.hypot(...v);
    if ((u[0] * v[0] + u[1] * v[1]) / (lu * lv) < -.8) return out.push(p);
    if (!e) { out.push(p); k.lathe(out, x, y, z, col, fin, o); out = [p]; return; }
    const on = (w, l, t) => [p[0] + w[0] / l * Math.min(t, l * .45), p[1] + w[1] / l * Math.min(t, l * .45)];
    out.push(on(u, lu, e * 2), on(u, lu, e), on(v, lv, e), on(v, lv, e * 2));
  });
  return k.lathe(out, x, y, z, col, fin, o);
}
/** The outline of a rectangle with round corners. */
function rrect(w, h, r, n = 4) {
  const p = [];
  for (const [sx, sy, q] of [[1, 1, 0], [-1, 1, 1], [-1, -1, 2], [1, -1, 3]]) for (let i = 0; i <= n; i++) { const a = (q + i / n) * PI / 2; p.push([sx * (w / 2 - r) + C(a) * r, sy * (h / 2 - r) + S(a) * r]); }
  return p;
}
/** A flat bar handle on two posts, standing off a front at z. */
function pull(k, x, y, z, len, up, col = "#8d9195") {
  const s = len * .36, w = (a, b) => (up ? [b, a] : [a, b]);
  k.box(...w(len, .013), .01, x, up ? y - len / 2 : y - .0065, z + .03, col, "metal", { r: .003 });
  for (const q of [-s, s]) bit(k, .009, .009, .028, x + (up ? 0 : q), y + (up ? q : 0) - .0045, z + .013, col, "metal");
}
/** A cabinet front between x0..x1 and y0..y1 whose back lies at z. */
const front = (k, x0, x1, y0, y1, z, col, fin = "paint", o = {}) => k.box(x1 - x0, y1 - y0, .024, (x0 + x1) / 2, y0, z + .012, col, fin, { r: .004, ...o });
const apple = (k, x, y, z, c, a = 0, r = .05) => k.tilt(x, y, z, .25 * S(a), a, .25 * C(a), (k) => { k.lathe([[0, r * .22], [r * .3, .002], [r * .72, r * .2], [r, r * .95], [r * .86, r * 1.55], [r * .4, r * 1.78], [r * .12, r * 1.6], [0, r * 1.5]], 0, 0, 0, c, "satin", { n: 10, rough: .32 }); stick(k, [0, r * 1.5, 0], [r * .12, r * 2.05, 0], .003, "#4a3420", "wood", { n: 4 }); });
const orange = (k, x, y, z, c = "#d9822f", r = .052) => { k.ball(r, x, y + r, z, c, "leather", { n: 14, sy: .95 }); peg(k, .006, .004, x, y + r * 1.94, z, "#5c6b32", "matte", { n: 5 }); };
/** A socket with two holes per outlet on a wall plate, facing +z. */
const socket = (k, x, y, z) => { k.box(.16, .085, .01, x, y, z, "#f1efe9", "plastic", { r: .004 }); for (const s of [-1, 1]) { peg(k, .027, .003, x + s * .038, y + .0425, z + .0045, "#d8d5cd", "plastic", { n: 14, rx: PI / 2 }); for (const q of [-1, 1]) bit(k, .006, .006, .002, x + s * .038 + q * .01, y + .0395, z + .0072, "#222222"); } };

/** An espresso machine with two groups; origin: middle of its place on the worktop. */
function espresso(k) {
  for (const x of [-.25, .25]) for (const z of [-.18, .19]) peg(k, .02, .036, x, 0, z, DARK, "plastic");
  const side = [[-.23, .03], [.25, .03], [.255, .085], [.03, .1], [-.01, .13], [-.01, .27], [.02, .3], [.2, .315], [.205, .43], [.185, .455], [-.23, .455]];
  for (const s of [-1, 1]) k.slab(side, .022, s * .3, 0, 0, WALNUT, "lacquer", { ry: -PI / 2, b: .004, grain: 0 });
  k.box(.576, .05, .465, 0, .034, .008, STEEL, "brushed", { r: .006 });
  k.box(.576, .24, .2, 0, .08, -.125, tone(STEEL, -.06), "brushed", { r: .005 });
  k.box(.576, .145, .405, 0, .3, -.022, STEEL, "brushed", { r: .01 });
  // drip tray: a dark well under a grille
  bit(k, .5, .003, .2, 0, .083, .125, "#17181a"); for (let i = 0; i < 12; i++) bit(k, .5, .006, .007, 0, .086, .034 + i * .0165, "#d5d9dc", "chrome"); for (const s of [-1, 1]) bit(k, .008, .007, .2, s * .25, .086, .125, "#d5d9dc", "chrome");
  // control panel: two gauges, buttons, steam knobs
  k.box(.44, .066, .008, 0, .352, .184, "#1d1e21", "enamel", { r: .003 });
  for (const s of [-1, 1]) {
    peg(k, .027, .01, s * .036, .385, .186, "#d5d9dc", "chrome", { n: 16, rx: PI / 2 }); peg(k, .022, .002, s * .036, .385, .1955, "#f4f1e8", "satin", { n: 16, rx: PI / 2 }); bit(k, .003, .017, .001, s * .036 - s * .004, .378, .1985, "#b3261e", "satin", { rz: s * .7 });
    for (let i = 0; i < 3; i++) peg(k, .0085, .006, s * (.1 + i * .034), .385, .187, "#c9cdd0", "metal", { rx: PI / 2 });
    peg(k, .02, .03, s * .255, .385, .182, DARK, "plastic", { n: 12, rx: PI / 2 }); bit(k, .004, .03, .003, s * .255, .37, .212, "#c9cdd0", "metal");
    // group head, portafilter with its turned grip, double spout
    k.at(s * .13, 0, .1, s * .12, (k) => {
      turn(k, [[0, .245], [.05, .245], [.05, .262], [.042, .268], [.046, .302], [0, .302]], 0, 0, 0, "#d5d9dc", "chrome", { n: 16, e: 0 });
      turn(k, [[0, .212], [.034, .212], [.044, .222], [.044, .243], [0, .243]], 0, 0, 0, "#b9bdc1", "chrome", { n: 14, e: 0 });
      stick(k, [0, .23, .04], [0, .224, .1], .007, "#d5d9dc", "chrome", { n: 6 }); k.lathe([[0, 0], [.011, .002], [.013, .03], [.0165, .08], [.016, .11], [.009, .122], [0, .124]], 0, .226, .085, "#2a1a11", "lacquer", { n: 10, rx: PI / 2 + .1 });
      for (const q of [-1, 1]) k.tube([[0, .214, 0], [q * .014, .204, 0], [q * .016, .192, 0]], .006, "#d5d9dc", "chrome", { n: 3, m: 6, open: true });
    });
    k.ball(.013, s * .262, .3, .17, "#d5d9dc", "chrome", { n: 8 }); k.tube([[s * .262, .3, .17], [s * .264, .275, .205], [s * .268, .19, .225], [s * .262, .115, .245]], .006, "#d5d9dc", "chrome", { n: 9, m: 6, open: true }); stick(k, [s * .2665, .215, .2215], [s * .2675, .17, .2305], .0095, DARK, "plastic", { n: 8 });
  }
  k.ball(.006, .165, .335, .184, "#4ade80", "glow", { n: 5 });
  // cups warm up on top, inside a rail
  k.tube([[-.27, .492, -.2], [.27, .492, -.2], [.27, .492, .155], [-.27, .492, .155]], .005, "#d5d9dc", "chrome", { closed: true, t: 0, n: 24, m: 4 });
  for (const x of [-.27, 0, .27]) for (const z of [-.2, .155]) peg(k, .004, .048, x, .444, z, "#d5d9dc", "chrome", { n: 5 });
  const small = (x, y, z) => k.lathe([[.039, 0], [.041, .008], [.035, .045], [.022, .057], [0, .058]], x, y, z, CHINA, "ceramic", { n: 10 });
  for (const [x, z, n] of [[-.2, -.13, 2], [-.105, -.12, 2], [-.2, -.03, 1], [-.1, -.02, 1], [.18, -.12, 2]]) for (let i = 0; i < n; i++) small(x + i * .004, .4455 + i * .03, z);
}
/** The bean grinder beside it. */
function grinder(k) {
  k.box(.15, .03, .21, 0, .004, 0, DARK, "enamel", { r: .008 }); k.box(.125, .2, .135, 0, .03, -.03, "#303236", "enamel", { r: .018, seg: 2 }); k.box(.07, .05, .06, 0, .165, .055, "#303236", "enamel", { r: .01 });
  peg(k, .016, .035, 0, .132, .068, STEEL, "metal"); for (const s of [-1, 1]) stick(k, [s * .028, .115, .03], [s * .028, .11, .095], .005, STEEL, "chrome", { n: 6 }); bit(k, .1, .004, .07, 0, .034, .06, STEEL, "brushed");
  peg(k, .05, .024, 0, .228, -.03, STEEL, "brushed", { n: 18 }); k.lathe([[.036, 0], [.075, .06], [.078, .13], [.076, .132]], 0, .25, -.03, "#cfe0e8", "glass", { n: 18 }); k.lathe([[0, 0], [.033, 0], [.069, .056], [.07, .078], [.045, .086], [0, .092]], 0, .252, -.03, "#3b2115", "stone", { n: 14 }); turn(k, [[0, 0], [.08, 0], [.08, .012], [.018, .016], [.014, .03], [0, .03]], 0, .383, -.03, DARK, "plastic", { n: 18, e: 0 });
}
function toaster(k) {
  k.box(.36, .025, .19, 0, .006, 0, DARK, "plastic", { r: .008 }); k.box(.33, .19, .2, 0, .028, 0, "#a8352b", "enamel", { r: .04, seg: 2 }); for (const s of [-1, 1]) k.box(.035, .185, .19, s * .172, .028, 0, "#d0d3d5", "chrome", { r: .012 });
  for (const z of [-.042, .042]) { bit(k, .27, .004, .046, 0, .2155, z, STEEL, "chrome"); bit(k, .25, .003, .03, 0, .218, z, "#141414"); } k.box(.2, .13, .022, 0, .13, -.042, "#c08a4e", "cloth", { r: .009 }); k.box(.188, .12, .013, 0, .133, -.0345, "#d9ae72", "stone", { r: .005 });
  bit(k, .003, .1, .012, .19, .07, .03, "#141414"); k.box(.03, .016, .045, .2, .145, .03, DARK, "plastic", { r: .005 }); peg(k, .016, .014, .188, .085, -.04, DARK, "plastic", { n: 12, rz: -PI / 2 });
}
function kettle(k) {
  turn(k, [[0, 0], [.1, 0], [.1, .014], [.09, .022], [0, .022]], 0, 0, 0, DARK, "plastic", { n: 24, e: 0 });
  k.lathe([[0, .022], [.092, .022], [.096, .026], [.096, .04], [.093, .044], [.088, .11], [.074, .17], [.066, .186], [.066, .192], [.061, .195]], 0, 0, 0, "#cdd1d4", "brushed", { n: 24, grain: 0 }); k.lathe([[.063, .194], [.058, .203], [.03, .212], [.008, .214], [.008, .22], [.016, .228], [.013, .24], [0, .242]], 0, 0, 0, "#cdd1d4", "chrome", { n: 16 });
  k.tube([[.08, .06, 0], [.125, .075, 0], [.135, .13, 0], [.15, .175, 0], [.175, .182, 0]], .0105, "#cdd1d4", "chrome", { n: 14, open: true });
  k.tube([[-.066, .18, 0], [-.105, .2, 0], [-.142, .175, 0], [-.142, .11, 0], [-.125, .07, 0]], .011, DARK, "plastic", { n: 14, open: true });
}
/** A storage jar with a wooden lid. */
const jar = (k, x, z, r, h, fill, c) => { k.lathe([[0, 0], [r - .006, 0], [r, .008], [r, h - .02], [r - .008, h]], x, .88, z, "#dfeaee", "glass", { n: 16 }); turn(k, [[0, .005], [r - .008, .005], [r - .008, h * fill], [r * .5, h * fill + .008], [0, h * fill + .004]], x, .88, z, c, "stone", { n: 16, e: 0 }); turn(k, [[0, 0], [r + .003, 0], [r + .003, .022], [0, .022]], x, .88 + h, z, OAK, "wood", { n: 20, e: 0, grain: 0 }); };

export const kitchen = {
  counter(k) {
    // carcasses with a toe kick; the sink has air under it, the last bay is an open oak shelf
    bit(k, 4.92, .092, .66, 2.5, 0, .37, "#3b3833", "plastic");
    for (const [x0, x1, h] of [[.03, 2, .72], [2, 3, .46], [3, 4, .72]]) bit(k, x1 - x0, h, .76, (x0 + x1) / 2, .092, .41, RECESS); bit(k, 1, .24, .02, 2.5, .56, .78, RECESS);
    for (const x of [.018, 4.982]) k.box(.024, .727, .8, x, .092, .42, CREAM, "paint", { r: .003 }); bit(k, 4.94, .727, .01, 2.5, .092, .024, CREAM, "paint");
    const Z = .795, f = (x0, x1, y0, y1, d = 0) => front(k, x0, x1, y0, y1, Z, tone(CREAM, d));
    f(.036, .994, .604, .802); f(.036, .994, .354, .592, -.006); f(.036, .994, .1, .342, .004); for (const y of [.745, .53, .28]) pull(k, .515, y, Z + .022, .3);
    f(1.006, 1.994, .604, .802, .004); f(1.006, 1.494, .1, .592); f(1.506, 1.994, .1, .592, -.006); pull(k, 1.5, .745, Z + .022, .3); for (const s of [-1, 1]) pull(k, 1.5 + s * .055, .45, Z + .022, .2, true);
    f(2.006, 2.494, .1, .802, -.004); f(2.506, 2.994, .1, .802, .003); for (const s of [-1, 1]) pull(k, 2.5 + s * .055, .66, Z + .022, .2, true);
    // dishwasher with a tea towel on its bar
    front(k, 3.006, 3.994, .1, .7, Z, "#b4b8bb", "metal", { rough: .42 }); front(k, 3.006, 3.994, .708, .802, Z, "#2a2c2f", "enamel"); pull(k, 3.5, .655, Z + .024, .8, false, "#b9bdc0"); bit(k, .09, .03, .002, 3.5, .742, Z + .025, "#7fd0e0", "screen", { glow: .5 }); for (let i = 0; i < 4; i++) peg(k, .008, .004, 3.7 + i * .05, .756, Z + .023, "#9a9ea2", "metal", { rx: PI / 2 });
    const cloth = []; for (let j = 0; j <= 12; j++) { const t = j / 12, back = t < .36, a = Math.min(1, Math.max(0, (t - .36) / .1)) * PI, y = back ? .4 + t / .36 * .262 : a < PI ? .662 + S(a) * .011 : .662 - (t - .46) / .54 * .34, z = Z + .054 - C(a) * .011; cloth.push([...Array(9).keys()].map((i) => { const u = i / 8, w = (1 - Math.min(1, y / .66)) * .012; return [3.17 + u * .2 + (u - .5) * w, y, z + (back ? 0 : Math.max(0, S(u * 14 + .6)) * w * 1.3)]; })); } k.strip(cloth, "#7f97a3", "cloth", { grain: 1 }); k.strip(cloth.slice(9, 11).map((r) => r.map(([x, y, z]) => [x, y, z + .002])), "#e9e4d6", "cloth");
    // open shelf: plates, bowls, a basket, cookbooks
    bit(k, .95, .02, .77, 4.485, .092, .41, OAK, "wood"); bit(k, .95, .7, .02, 4.485, .11, .04, tone(OAK, -.05), "wood", { grain: 0 }); for (const x of [4.012, 4.956]) k.box(.024, .708, .785, x, .094, .425, OAK, "wood", { r: .003, grain: 1 }); k.box(.92, .024, .73, 4.484, .45, .42, OAK, "wood", { r: .003 }); bit(k, .92, .016, .77, 4.484, .8, .42, tone(OAK, -.04), "wood");
    const pile = []; for (let i = 0; i < 5; i++) pile.push([.1, i * .013], [.116, i * .013 + .008], [.114, i * .013 + .011]); k.lathe([[0, .001], ...pile, [.07, .056], [0, .056]], 4.2, .474, .6, CHINA, "ceramic", { n: 18 });
    for (let i = 0; i < 3; i++) k.lathe([[0, .001], [.036, 0], [.075, .05], [.079, .07], [.074, .07], [.036, .014], [0, .012]], 4.47, .474 + i * .024, .6, ["#8fa6a4", CHINA, "#c9a27c"][i], "ceramic", { n: 14 }); for (const [x, z] of [[4.68, .62], [4.8, .6], [4.74, .48]]) k.lathe([[0, .004], [.03, 0], [.039, .12], [.037, .12], [.029, .01]], x, .474, z, "#e4f1f5", "glass", { n: 12 });
    k.box(.4, .2, .4, 4.25, .113, .54, "#a98350", "straw", { r: .028, grain: 0 }); k.box(.416, .03, .416, 4.25, .29, .54, "#8d6a3e", "straw", { r: .014, seg: 1, grain: 0 }); k.box(.37, .03, .37, 4.25, .302, .54, "#ddd6c8", "cloth", { r: .014, seg: 1 }); k.tube([[4.19, .262, .744], [4.2, .225, .755], [4.3, .225, .755], [4.31, .262, .744]], .008, "#6b4529", "leather", { n: 8, m: 5, open: true });
    k.at(0, 0, .42, 0, (k) => books(k, 4.64, 4.9, .112, .12, .29, 4, ["#7a3b30", "#d8cfbb", "#4f6b5a", "#b98a3f", "#3d5264"], .2));
    // worktop: one stone slab with the sink cut out of it, an undermount bowl and a gooseneck tap
    const sh = new T.Shape([[-2.494, -.439], [2.494, -.439], [2.494, .439], [-2.494, .439]].map((p) => new T.Vector2(...p))); sh.holes.push(new T.Path(rrect(.612, .412, .056, 5).map(([x, y]) => new T.Vector2(x, y + .02))));
    const slab = new T.ExtrudeGeometry(sh, { depth: .048, bevelSize: .006, bevelThickness: .006, bevelSegments: 2 }); slab.setIndex([...Array(slab.attributes.position.count).keys()]);
    k.add(slab, "#d3cdc1", "stone", 2.5, .874, .45, { rx: PI / 2, grain: 0, rough: .3 });
    const ring = (w, d, r, y) => { const p = rrect(w, d, r, 5); p.push(p[0]); return p.map(([x, z]) => [2.5 + x, y, .47 + z]); };
    k.strip([ring(.64, .44, .07, .819), ring(.612, .412, .06, .818), ring(.594, .394, .06, .632), ring(.57, .37, .06, .612), ring(.52, .32, .05, .606), ring(.06, .06, .029, .602)], "#aeb3b7", "brushed");
    turn(k, [[0, .001], [.024, .001], [.028, .006], [.042, .006], [.045, 0]], 2.5, .603, .47, "#d5d9dc", "chrome", { n: 18, e: 0 }); bit(k, .036, .002, .036, 2.5, .6045, .47, "#1b1c1e");
    turn(k, [[0, 0], [.036, 0], [.036, .01], [.024, .014], [.022, .1], [0, .1]], 2.5, .88, .17, "#d5d9dc", "chrome", { n: 18, e: 0 }); k.tube([[2.5, .97, .17], [2.5, 1.17, .17], [2.5, 1.25, .2], [2.5, 1.28, .27], [2.5, 1.25, .34], [2.5, 1.17, .365]], .0135, "#d5d9dc", "chrome", { n: 20, m: 8, open: true }); turn(k, [[0, 0], [.017, 0], [.019, .012], [.018, .07], [.0135, .08], [0, .08]], 2.5, 1.1, .368, "#c0c4c8", "chrome", { n: 14, e: 0 }); stick(k, [2.51, .945, .17], [2.555, .945, .17], .011, "#d5d9dc", "chrome", { n: 12 }); stick(k, [2.546, .945, .17], [2.575, 1.02, .19], .006, "#d5d9dc", "chrome", { n: 7 });
    turn(k, [[0, 0], [.031, 0], [.031, .1], [.012, .118], [.012, .13], [0, .13]], 2.73, .88, .165, "#6e8a7a", "glass", { n: 14, e: 0 }); turn(k, [[0, .003], [.028, .003], [.028, .075], [0, .075]], 2.73, .88, .165, "#9db7a2", "gloss", { n: 14, e: 0 }); peg(k, .013, .014, 2.73, 1.008, .165, DARK, "plastic"); k.tube([[2.73, 1.02, .165], [2.73, 1.046, .165], [2.725, 1.052, .185], [2.72, 1.044, .205]], .0045, DARK, "plastic", { n: 5, m: 5, open: true }); k.box(.09, .028, .06, 2.27, .881, .19, "#d8b944", "stone", { r: .006, ry: .15 }); k.box(.089, .01, .059, 2.27, .909, .19, "#53704f", "cloth", { r: .003, ry: .15 });
    // tiled splashback
    bit(k, 4.99, .3, .02, 2.5, .88, .014, "#b9b3a6", "matte"); for (let r = 0; r < 3; r++) for (let i = 0; i <= 25; i++) { const a = Math.max(.006, i * .2 - (r % 2) * .1 + .003), b = Math.min(4.994, i * .2 - (r % 2) * .1 + .197); if (b - a > .02) bit(k, b - a, .092, .01, (a + b) / 2, .884 + r * .098, .026, tone("#eeeae0", ((i * 7 + r * 5) % 5 - 2) * .008), "ceramic", { rough: .16 + (i * 3 + r) % 4 * .04 }); } k.box(4.99, .012, .034, 2.5, 1.178, .019, "#d9d4c9", "satin", { r: .003 });
    socket(k, .98, 1.01, .034); socket(k, 4.32, 1.01, .034); peg(k, .018, .024, 4.358, 1.0525, .043, DARK, "plastic", { rx: PI / 2 }); k.tube([[4.358, 1.05, .066], [4.37, .97, .085], [4.42, .89, .13], [4.5, .886, .22], [4.56, .888, .33]], .005, DARK, "plastic", { n: 16, m: 4, open: true });
    peg(k, .018, .024, .942, 1.0525, .043, DARK, "plastic", { rx: PI / 2 }); k.tube([[.942, 1.05, .066], [.93, .96, .085], [.87, .888, .13], [.75, .886, .27], [.64, .889, .34]], .005, DARK, "plastic", { n: 16, m: 4, open: true });
    k.at(.5, .88, .4, .08, toaster); jar(k, 1.12, .2, .062, .2, .86, "#a97c4a"); jar(k, 1.27, .185, .055, .15, .74, "#4a2c1b");
    // bread board against the tiles, a bowl of fruit
    k.tilt(1.66, .884, .1, -.16, 0, 0, (k) => { k.box(.42, .29, .022, 0, 0, 0, "#9a6a3e", "wood", { r: .009 }); peg(k, .014, .002, .165, .245, .0105, "#3a2415", "matte", { n: 10, rx: PI / 2 }); });
    k.lathe([[0, .004], [.05, 0], [.055, .012], [.1, .03], [.145, .075], [.15, .082], [.143, .082], [.098, .04], [.04, .022], [0, .02]], 1.66, .88, .42, "#dcd5c6", "ceramic", { n: 22 });
    apple(k, 1.6, .915, .39, "#a83a2c", .4); apple(k, 1.7, .913, .36, "#7f9a45", 2.4); orange(k, 1.655, .912, .47); apple(k, 1.655, .968, .405, "#b5452f", 4, .046); for (let i = 0; i < 3; i++) k.tube([[1.7, .965 - i * .004, .5 - i * .012], [1.752 + i * .004, .945 + i * .012, .45], [1.765 + i * .006, .968 + i * .014, .38], [1.745, 1.0 + i * .008, .335]], .0155, tone("#d9b440", i * .015 - .01), "satin", { n: 8, m: 6, open: true }); for (let i = 0; i < 3; i++) k.ball(.0155, 1.7, .965 - i * .004, .5 - i * .012, "#8d7434", "satin", { n: 6 }); stick(k, [1.747, 1.0, .345], [1.738, 1.032, .312], .013, "#7a6a30", "satin", { n: 6 });
    k.at(3.1, .88, .36, .1, grinder); k.at(3.6, .88, .38, 0, espresso); mug(k, 3.47, .973, .48, CHINA, { a: .6 }); steam(k, 3.47, 1.085, .48);
    k.at(4.08, .88, .44, -.5, (k) => { k.lathe([[0, .001], [.04, 0], [.044, .012], [.043, .04], [.034, .078], [.037, .098], [.034, .098], [.031, .078], [0, .07]], 0, 0, 0, "#cdd1d4", "chrome", { n: 16 }); k.tube([[.036, .085, 0], [.07, .083, 0], [.072, .04, 0], [.043, .025, 0]], .005, "#cdd1d4", "chrome", { n: 9, m: 5, open: true }); }); k.at(4.64, .88, .4, -.35, kettle);
  },
  fridge(k) {
    const W = "#dfe1e0", Z = .785;
    for (const x of [.16, .84]) for (const z of [.12, .7]) k.cyl(.03, .026, .05, x, 0, z, DARK, "plastic", { n: 12, r: .004 });
    k.box(.86, 1.82, .7, .5, .045, .39, "#c4c7c8", "enamel", { r: .012 }); bit(k, .8, .05, .02, .5, .03, .72, DARK, "plastic"); for (let i = 0; i < 14; i++) bit(k, .035, .032, .004, .162 + i * .052, .039, .732, "#111214", "matte");
    // door seals: dark, a little smaller than the doors, so a shadow line runs around each door
    for (const [y, h] of [[.1, .56], [.68, 1.185]]) { bit(k, .82, h, .05, .5, y, .765, "#4b4e51", "matte"); k.box(.86, h + .008, .06, .5, y - .004, Z + .03, W, "enamel", { r: .014, seg: 3 }); }
    for (const x of [.13, .87]) k.box(.1, .022, .1, x, 1.862, .76, "#8f9396", "plastic", { r: .006 });
    // grips: a tall one on the upper door, a wide one on the freezer drawer
    const grip = (a, b, d) => { k.rod(a, b, .0125, "#b9bdc0", "metal", { m: 12 }); for (const t of [.1, .9]) { const p = a.map((v, i) => v + (b[i] - v) * t); k.cyl(.014, .009, .05, p[0], p[1], p[2] - .052, "#9da1a5", "metal", { n: 10, rx: PI / 2, r: .003 }); } };
    grip([.145, .85, .895], [.145, 1.42, .895]); grip([.2, .585, .895], [.8, .585, .895]);
    // display and maker's plate
    k.box(.2, .1, .008, .5, 1.6, Z + .06, "#141619", "gloss", { r: .003 }); k.picture(.18, .08, .5, 1.61, Z + .0655, (g, w, h) => { g.fillStyle = "#0b1013"; g.fillRect(0, 0, w, h); g.fillStyle = "#cfeaf2"; g.font = "600 .036px system-ui, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("4°", w * .24, h * .52); g.fillText("−18°", w * .71, h * .52); g.fillStyle = "#5c8794"; g.fillRect(w * .43, h * .22, .0015, h * .56); }, { px: 700, bright: .8 });
    k.box(.09, .014, .003, .8, 1.8, Z + .0605, "#a9adb0", "metal", { r: .001 });
    // notes under magnets, their lower edges curling away from the door
    const curl = (w, h) => { const g = new T.PlaneGeometry(w, h, 1, 8), P = g.attributes.position; for (let i = 0; i < P.count; i++) { const t = .5 - P.getY(i) / h; P.setZ(i, t * t * .022); } g.computeVertexNormals(); return g; }, F = Z + .062;
    const note = (w, h, x, y, rz, c) => k.tilt(x, y, F, 0, 0, rz, (k) => k.strip([...Array(7).keys()].map((j) => { const t = j / 6; return [[-w / 2, -t * h, t * t * .02], [w / 2, -t * h, t * t * .02]]; }), c, "paper"));
    k.picture(.2, .27, .66, 1.16, F, (g, w, h) => { g.fillStyle = "#f6f2e7"; g.fillRect(0, 0, w, h); g.strokeStyle = "#a9c3cf"; g.lineWidth = .001; for (let i = 1; i < 10; i++) { g.beginPath(); g.moveTo(0, .03 + i * .024); g.lineTo(w, .03 + i * .024); g.stroke(); } g.strokeStyle = "#39424e"; g.lineWidth = .003; g.lineCap = "round"; [.09, .12, .07, .11, .08, .1].forEach((l, i) => { const y = .049 + i * .024; g.strokeRect(.018, y - .008, .01, .01); g.beginPath(); for (let x = 0; x < l; x += .004) g.lineTo(.04 + x, y + S(x * 900 + i) * .0035); g.stroke(); }); g.strokeStyle = "#b8412f"; g.beginPath(); g.moveTo(.019, .046); g.lineTo(.023, .051); g.lineTo(.032, .038); g.moveTo(.019, .094); g.lineTo(.023, .099); g.lineTo(.032, .086); g.stroke(); }, { lit: true, px: 700, geo: curl(.2, .27), rz: -.04, double: true });
    note(.105, .105, .37, 1.4, .07, "#e6c55a"); note(.105, .105, .43, 1.25, -.05, "#9dbfd0"); note(.09, .13, .82, 1.36, .05, "#e3a58f");
    for (const [x, y, c] of [[.66, 1.42, "#a83a2c"], [.373, 1.388, "#3d6b52"], [.43, 1.238, "#2f3236"], [.822, 1.347, "#c79a3a"]]) k.cyl(.014, .011, .01, x, y, F - .002, c, "plastic", { n: 12, rx: PI / 2, r: .003 });
  },
  roundTable(k, o = {}) {
    k.at(1, 0, .5, 0, (k) => {
      const leg = o.leg || WALNUT, top = o.top || "#a87548";
      turn(k, [[0, 0], [.3, 0], [.3, .012], [0, .012]], 0, .001, 0, DARK, "plastic", { n: 32, e: .002 });
      k.lathe([[.3, .01], [.338, .012], [.346, .018], [.346, .03], [.34, .037], [.325, .041], [.22, .056], [.13, .078], [.085, .115], [.064, .18], [.054, .28], [.052, .4], [.058, .53], [.076, .62], [.1, .66], [.104, .664], [.104, .682], [.1, .686], [0, .686]], 0, 0, 0, leg, "wood", { n: 36 });
      // cross bearers and a steel plate carry the top
      k.box(1.1, .026, .07, 0, .674, 0, tone(leg, -.03), "wood", { r: .005 }); k.box(.07, .026, .74, 0, .673, 0, tone(leg, -.03), "wood", { r: .005 });
      k.lathe([[0, .699], [.56, .699], [.58, .7], [.63, .716], [.655, .73], [.664, .738], [.667, .746], [.665, .756], [.659, .763], [.652, .765], [.64, .765], [0, .765]], 0, 0, 0, top, "wood", { n: 64, grain: 0, sx: 1.35, sz: .9 });
      if (o.bare) return;
      plant(k, .38, -.08, false, { y: .765, s: .5, pot: "#d8d1c2" });
      k.lathe([[0, .003], [.05, 0], [.056, .01], [.11, .034], [.15, .072], [.153, .079], [.146, .08], [.104, .044], [.04, .022], [0, .02]], -.34, .765, .03, "#7d5130", "wood", { n: 28, grain: 0 }); orange(k, -.39, .8, .05); orange(k, -.29, .798, .07, "#dd8f36"); apple(k, -.33, .797, -.03, "#a83a2c", 1); apple(k, -.34, .85, .035, "#8fa24a", 3, .044);
      turn(k, [[0, 0], [.056, 0], [.056, .008], [0, .008]], .04, .765, .24, "#b48a5e", "card", { n: 20, e: .002 }); mug(k, .04, .773, .24, "#5f86a8", { a: .5 });
    });
  },
  stool(k) {
    k.at(.5, 0, .5, 0, (k) => {
      // dished seat of bent plywood on turned legs, with a steel ring for the feet
      k.lathe([[0, .55], [.15, .55], [.185, .556], [.206, .568], [.214, .582], [.214, .592], [.209, .599], [.2, .601], [.18, .597], [.13, .588], [.06, .583], [0, .582]], 0, 0, 0, "#b98a57", "wood", { n: 40, grain: 0 }); k.torus(.2125, .0022, 0, .581, 0, "#6d4a2a", "wood", { rx: PI / 2, n: 40, m: 5 });
      turn(k, [[0, .53], [.155, .53], [.155, .551], [0, .551]], 0, 0, 0, "#8f6640", "wood", { n: 28, e: .003, grain: 0 });
      for (let i = 0; i < 4; i++) k.at(0, 0, 0, i * PI / 2 + PI / 4, (k) => k.tilt(.236, .002, 0, 0, 0, .2, (k) => { k.lathe([[0, 0], [.0125, 0], [.0135, .003], [.0135, .02], [0, .02]], 0, 0, 0, DARK, "plastic", { n: 12 }); k.lathe([[.0125, .018], [.015, .05], [.021, .2], [.024, .33], [.022, .45], [.019, .545], [0, .545]], 0, 0, 0, tone("#a87a4b", (i % 2) * .02), "wood", { n: 14 }); k.cyl(.025, .025, .016, 0, .2, 0, "#9ea2a6", "metal", { n: 14, r: .003 }); }));
      k.torus(.197, .0095, 0, .206, 0, "#a4a8ac", "metal", { rx: PI / 2, n: 44, m: 10 });
    });
  },
  cooler(k) {
    k.at(.5, 0, .5, 0, (k) => {
      const W = "#e2e3e1", G = "#6f757a";
      for (const x of [-.18, .18]) for (const z of [-.17, .17]) peg(k, .021, .028, x, 0, z, DARK, "plastic");
      // cabinet with a door, then a niche between two cheeks where the taps are, then the cap that holds the bottle
      k.box(.44, .54, .42, 0, .025, -.005, W, "plastic", { r: .014 }); bit(k, .404, .464, .012, 0, .058, .202, "#4a4d50"); k.box(.396, .455, .016, 0, .0625, .212, tone(W, .01), "plastic", { r: .006 }); k.box(.09, .016, .006, 0, .485, .2205, "#b7babb", "plastic", { r: .002 }); for (let i = 0; i < 5; i++) bit(k, .2, .006, .002, 0, .1 + i * .015, .2205, "#8f9294");
      for (const s of [-1, 1]) k.box(.045, .35, .42, s * .1975, .562, -.005, W, "plastic", { r: .012 }); k.box(.36, .35, .25, 0, .562, -.09, "#8b9196", "plastic", { r: .004 }); k.box(.44, .085, .42, 0, .908, -.005, W, "plastic", { r: .018, seg: 3 });
      k.box(.35, .1, .02, 0, .8, .045, "#2b2d30", "enamel", { r: .004 }); k.ball(.005, -.03, .85, .056, "#4ade80", "glow", { n: 6 }); k.ball(.005, .03, .85, .056, "#e2a13a", "glow", { n: 6 });
      for (const [s, c] of [[-1, "#3b6ea5"], [1, "#b0382c"]]) { k.cyl(.02, .017, .055, s * .085, .765, .036, "#eceded", "plastic", { n: 14, rx: PI / 2, r: .003 }); k.cyl(.014, .016, .05, s * .085, .722, .083, "#eceded", "plastic", { n: 12, r: .003 }); k.box(.034, .012, .05, s * .085, .782, .1, c, "plastic", { r: .004, rx: .3 }); }
      k.box(.34, .022, .19, 0, .563, .115, G, "plastic", { r: .004 }); bit(k, .3, .002, .15, 0, .5855, .115, "#1f2123"); for (let i = 0; i < 9; i++) bit(k, .3, .004, .006, 0, .587, .049 + i * .0165, "#a9adb0", "metal");
      k.lathe([[0, 0], [.028, 0], [.034, .1], [.036, .102], [.032, .1], [.027, .004]], .06, .592, .1, "#f3f1ea", "paper", { n: 14 });
      // the bottle stands on its neck in a collar
      turn(k, [[0, 0], [.148, 0], [.15, .016], [.128, .038], [.09, .05], [0, .05]], 0, .984, 0, G, "plastic", { n: 28, e: .002 });
      const B = [[.05, .02], [.055, .05], [.1, .072], [.16, .098], [.18, .12], [.186, .145], [.186, .185], [.179, .195], [.179, .21], [.186, .22], [.186, .262], [.179, .272], [.179, .287], [.186, .297], [.186, .35], [.179, .36], [.179, .375], [.186, .385], [.186, .425], [.178, .452], [.16, .466], [.13, .47], [.12, .462], [0, .458]];
      peg(k, .056, .02, 0, 1.03, 0, "#1d5f9c", "plastic", { n: 20 }); k.lathe(B, 0, .99, 0, "#2b8fd8", "glass", { n: 28 });
      for (let i = 0; i < 4; i++) k.lathe([...B.filter((p) => p[1] > .04 && p[1] < .36).map(([r, y]) => [r - .005 - i * .0025, y]), [.172 - i * .0025, .362], [0, .362]], 0, .99, 0, "#0f6fc0", "glass", { n: 24 }); // one layer of glass is faint: several make deep blue water
      // paper cups in a tube at its side
      k.lathe([[.036, 0], [.042, .01], [.042, .3], [.045, .306]], .27, .56, 0, "#dfe8ec", "glass", { n: 16 }); for (const y of [.6, .8]) k.torus(.043, .004, .27, y, 0, "#c9ccce", "plastic", { rx: PI / 2, n: 16, m: 5 }); for (const y of [.6, .8]) k.box(.022, .016, .02, .227, y - .008, 0, "#c9ccce", "plastic", { r: .003 });
      for (let i = 0; i < 8; i++) k.lathe([[.026, 0], [.034, .085], [.037, .087], [.034, .09]], .27, .555 + i * .022, 0, "#f3f1ea", "paper", { n: 14 }); k.lathe([[0, 0], [.026, 0]], .27, .557, 0, "#f3f1ea", "paper", { n: 14, rx: PI });
    });
    for (let i = 0; i < 3; i++) k.part(.5, 1.12, .5, (q) => q.ball(.016, 0, 0, 0, "#ffffff", "glass", { n: 6 }), (o, t) => { const p = ((t / 3300 + i * .37) % 1); o.position.set(.5 + Math.sin(i * 5) * .1, 1.11 + p * .22, .5 + Math.cos(i * 7) * .1); });
  },
  coffeeStation(k) {
    const P = "#7b8790", Z = .775;
    bit(k, .8, .07, .64, .5, 0, .4, "#2c2d2f", "plastic"); bit(k, .84, .8, .7, .5, .07, .42, RECESS); for (const x of [.07, .93]) k.box(.022, .8, .745, x, .068, .42, P, "paint", { r: .003 }); bit(k, .84, .79, .01, .5, .074, .06, P, "paint");
    front(k, .086, .914, .69, .858, Z, P); front(k, .086, .496, .076, .678, Z, tone(P, -.008)); front(k, .504, .914, .076, .678, Z, tone(P, .006)); pull(k, .5, .774, Z + .022, .26); for (const s of [-1, 1]) pull(k, .5 + s * .05, .52, Z + .022, .18, true);
    k.box(.94, .042, .83, .5, .888, .435, OAK, "wood", { r: .006 }); bit(k, .84, .02, .72, .5, .869, .42, RECESS);
    // bean-to-cup machine: column, head with the screen, spouts over a drip tray, beans on top, water tank at the back
    k.at(.36, .93, .36, 0, (k) => {
      for (const x of [-.17, .17]) for (const z of [-.15, .17]) peg(k, .017, .014, x, 0, z, "#111214", "plastic");
      k.box(.42, .05, .42, 0, .012, .01, "#2a2b2e", "plastic", { r: .01 }); k.box(.42, .37, .2, 0, .055, -.1, "#2a2b2e", "plastic", { r: .014 }); for (const s of [-1, 1]) k.box(.03, .36, .37, s * .195, .06, -.015, "#37393d", "enamel", { r: .01 }); k.box(.37, .17, .34, 0, .25, -.02, "#2a2b2e", "plastic", { r: .012 });
      bit(k, .34, .16, .004, 0, .07, .003, "#56595d", "brushed"); k.box(.362, .155, .012, 0, .258, .152, "#121316", "gloss", { r: .005 });
      k.picture(.2, .1, 0, .295, .1592, (g, w, h) => { g.fillStyle = "#0d1c24"; g.fillRect(0, 0, w, h); for (let i = 0; i < 3; i++) { const x = .038 + i * .062; g.fillStyle = i === 1 ? "#d9a866" : "#7fb3c4"; g.beginPath(); g.roundRect(x - .014, .03, .024, .026 + i * .004, [0, 0, .007, .007]); g.fill(); g.lineWidth = .003; g.strokeStyle = g.fillStyle; g.beginPath(); g.arc(x + .012, .042, .006, -1.5, 1.5); g.stroke(); g.fillRect(x - .016, .074, .03, .003); } }, { px: 600, bright: .9 });
      for (let i = 0; i < 4; i++) peg(k, .007, .004, -.045 + i * .03, .275, .157, "#b9bdc0", "metal", { rx: PI / 2 }); k.ball(.005, .13, .34, .159, "#4ade80", "glow", { n: 6 }); k.cyl(.02, .018, .022, .14, .295, .157, STEEL, "metal", { n: 16, rx: PI / 2, r: .003 });
      k.box(.09, .06, .06, 0, .213, .1, STEEL, "brushed", { r: .008 }); for (const s of [-1, 1]) peg(k, .008, .024, s * .017, .192, .105, "#1a1b1d", "plastic");
      k.box(.3, .02, .19, 0, .056, .115, STEEL, "brushed", { r: .004 }); bit(k, .27, .002, .16, 0, .0755, .115, "#141517"); for (let i = 0; i < 9; i++) bit(k, .27, .004, .006, 0, .0765, .043 + i * .018, "#d0d4d7", "chrome");
      k.lathe([[.1, 0], [.115, .06], [.115, .075]], -.07, .422, -.07, "#c5d3da", "glass", { n: 20 }); k.lathe([[0, 0], [.097, 0], [.11, .052], [.06, .062], [0, .065]], -.07, .423, -.07, "#3b2115", "stone", { n: 20 }); turn(k, [[0, 0], [.12, 0], [.12, .01], [.02, .013], [.016, .024], [0, .024]], -.07, .498, -.07, "#1a1b1d", "plastic", { n: 24, e: 0 });
      k.box(.1, .062, .2, .12, .42, -.08, "#59656b", "gloss", { r: .008 }); k.box(.106, .012, .206, .12, .481, -.08, "#1a1b1d", "plastic", { r: .004 });
    });
    mug(k, .36, 1.011, .475, CHINA, { a: -.5 }); steam(k, .36, 1.12, .475);
    // clean mugs, a sugar jar, stirrers and napkins
    [["#a4483a", .72, .24, 0], ["#5f86a8", .85, .2, 0], ["#cfa24a", .848, .202, .101]].forEach(([c, x, z, y], i) => mug(k, x, .93 + y, z, c, { full: false, a: [2.4, -.5, .9][i] }));
    k.lathe([[0, 0], [.04, 0], [.044, .006], [.044, .1], [.038, .11]], .85, .93, .42, "#dfeaee", "glass", { n: 18 }); k.cyl(.039, .039, .07, .85, .934, .42, "#f1ece1", "stone", { n: 16, r: .004 }); turn(k, [[0, 0], [.044, 0], [.044, .012], [.012, .015], [.01, .026], [0, .026]], .85, 1.04, .42, STEEL, "brushed", { n: 16, e: 0 });
    turn(k, [[0, 0], [.034, 0], [.036, .09], [.031, .09], [.03, .012], [0, .012]], .7, .93, .4, "#d8d1c2", "ceramic", { n: 16, e: 0 }); for (let i = 0; i < 6; i++) stick(k, [.7 + C(i) * .012, .945, .4 + S(i) * .012], [.7 + C(i * 1.7) * .034, 1.075 + (i % 3) * .008, .4 + S(i * 1.7) * .034], .003, "#c9a877", "rawwood", { n: 4 });
    for (let i = 0; i < 5; i++) k.box(.13, .006, .13, .77, .931 + i * .0065, .64, i % 2 ? "#ece7db" : "#e2dccd", "paper", { r: .002, ry: .12 + (i % 3 - 1) * .03 });
  },
};
