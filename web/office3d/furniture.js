// The furniture of the classic office, and the desks and chairs every theme shares. A builder gets a kit whose origin is the back left corner of the
// piece's first tile: x runs right, z towards the viewer, y up; 1 = one tile. The theme pieces are in themes.js.
import { tone } from "./surface.js";
const PI = Math.PI;
export const BOOKS = ["#d9534f", "#3f7cc9", "#ffd166", "#3a9d5d", "#c678dd", "#e07b39", "#f3efe4", "#2f6f8f"];
const rnd = (n) => { const v = Math.sin(n * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };
export { rnd };

/** A row of books standing on a board. */
export function books(k, x0, x1, y, z, h, seed = 0, pal = BOOKS, d = .17) {
  let x = x0, i = 0;
  while (x < x1 - .02) {
    const w = .028 + rnd(seed + i * 3.1) * .035, hh = h * (.72 + rnd(seed + i * 7.7) * .28), c = pal[Math.floor(rnd(seed + i * 5.3) * pal.length)];
    if (x + w > x1) break;
    const lean = rnd(seed + i * 9.1) > .93 ? .13 : 0;
    k.box(w * .94, hh, d * (.85 + rnd(i + seed) * .15), x + w / 2, y, z, c, "leather", { r: .004, rz: -lean });
    if (rnd(seed + i) > .5) k.box(w * .96, .012, d * .8, x + w / 2, y + hh * .78, z + .012, tone(c, .22), "satin", { r: .002 });
    x += w + (lean ? .03 : 0); i++;
  }
}
/** A leafy plant: big = tall with long leaves, else a round bush. */
export function plant(k, x, z, big, o = {}) {
  const y0 = o.y || 0, s = o.s || 1, leaf = o.leaf || ["#2f8f4e", "#3aa55c", "#27773f", "#4bb56c"];
  k.at(x, y0, z, o.ry || 0, (k) => {
    if (o.pot !== false) {
      if (big) { k.lathe([[0, 0], [.17, 0], [.2, .03], [.255, .36], [.275, .36], [.28, .43], [.24, .43], [.225, .36], [0, .36]], 0, 0, 0, o.pot || "#b4593a", "matte", { rough: .75 }); k.cyl(.225, .225, .02, 0, .36, 0, "#3d2a1c", "stone"); }
      else { k.lathe([[0, 0], [.15, 0], [.17, .02], [.195, .3], [.17, .31], [.155, .27], [0, .27]], 0, 0, 0, o.pot || "#8d6b4c", "matte", { rough: .7 }); k.cyl(.16, .16, .02, 0, .26, 0, "#3d2a1c", "stone"); }
    }
    const y1 = o.pot === false ? 0 : big ? .37 : .27;
    if (big) {
      for (let i = 0; i < 26; i++) { // long arching leaves
        const a = i * 2.39996 + rnd(i) * .5, up = 1 - i / 26 * .8, L = .42 + rnd(i * 3) * .16, h = .3 + up * .62, c = leaf[i % leaf.length];
        const p0 = [0, y1, 0], p1 = [Math.cos(a) * L * .25, y1 + h * .72, Math.sin(a) * L * .25], p2 = [Math.cos(a) * L * .72, y1 + h, Math.sin(a) * L * .72], p3 = [Math.cos(a) * L * 1.05, y1 + h * .78, Math.sin(a) * L * 1.05];
        blade(k, [p0, p1, p2, p3], .052 + rnd(i * 5) * .022, c);
      }
    } else {
      const n = 62; for (let i = 0; i < n; i++) { // a dense bush of small leaves on thin stalks
        const a = i * 2.39996 + rnd(i) * .6, v = 1 - 1.45 * (i + .5) / n, q = Math.sqrt(Math.max(.05, 1 - v * v)), R = .19 + rnd(i * 3) * .055, cx = Math.cos(a) * q, cz = Math.sin(a) * q, l = .085 + rnd(i * 7) * .035, b = [cx * R * .62, y1 + .15 + v * R * .85, cz * R * .62], m = [cx * R, y1 + .175 + v * R * 1.05, cz * R], e = [cx * (R + l), y1 + .165 + v * R * 1.1 - .02 * (1 - v), cz * (R + l)];
        blade(k, [b, m, e], .034 + rnd(i * 5) * .012, leaf[i % leaf.length], "leaf", 4);
      } for (let i = 0; i < 7; i++) { const a = i * .9; k.rod([0, y1 - .01, 0], [Math.cos(a) * .1, y1 + .2, Math.sin(a) * .1], .005, "#4a5a30", "matte"); }
    }
  }, s);
}
/** One long leaf along points. */
export function blade(k, pts, w, col, fin = "leaf", n = 7) {
  const L = [], R = [];
  const at = (t) => { const f = t * (pts.length - 1), i = Math.min(pts.length - 2, Math.floor(f)), u = f - i; const p = (j) => pts[Math.max(0, Math.min(pts.length - 1, j))]; return [0, 1, 2].map((c) => { const a = p(i - 1)[c], b = p(i)[c], d = p(i + 1)[c], e = p(i + 2)[c]; return .5 * (2 * b + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u * u + (3 * b - a - 3 * d + e) * u * u * u); }); };
  for (let i = 0; i <= n; i++) {
    const t = i / n, p = at(t), q = at(Math.min(1, t + .05)), o = at(Math.max(0, t - .05)), dx = q[0] - o[0], dz = q[2] - o[2], l = Math.hypot(dx, dz) || 1, ww = w * Math.sin(Math.PI * Math.min(1, .12 + t * .88)) ** .8;
    L.push([p[0] - dz / l * ww, p[1] + ww * .25, p[2] + dx / l * ww]); R.push([p[0] + dz / l * ww, p[1] + ww * .25, p[2] - dx / l * ww]); pts._m = pts._m || []; pts._m[i] = p;
  }
  k.strip([L, pts._m, R], col, fin, { grain: 0 });
}
const legs = (k, x0, z0, x1, z1, h, r, col, fin = "wood", splay = 0) => { for (const [x, z, a, b] of [[x0, z0, -1, -1], [x1, z0, 1, -1], [x0, z1, -1, 1], [x1, z1, 1, 1]]) k.rod([x + a * splay, 0, z + b * splay], [x, h, z], r, col, fin); };
export { legs };
export function mug(k, x, y, z, col, o = {}) {
  k.lathe([[0, 0], [.044, 0], [.05, .008], [.05, .1], [.043, .1], [.042, .02], [0, .02]], x, y, z, col, "gloss", { n: 18 }); k.torus(.028, .008, x + .06 * Math.cos(o.a || 0), y + .05, z - .06 * Math.sin(o.a || 0), col, "gloss", { n: 12, ry: o.a || 0 }); if (o.full !== false) k.cyl(.041, .041, .004, x, y + .084, z, o.drink || "#4a2a16", "gloss", { n: 14 });
}
/** Steam: soft puffs that rise and fade (a moving part). */
export function steam(k, x, y, z, n = 3, s = 1) {
  for (let i = 0; i < n; i++) k.part(x, y, z, (q) => q.ball(.022 * s, 0, 0, 0, "#ffffff", "glass", { n: 8 }), (o, t) => { const p = (t / 2600 + i / n) % 1; o.position.set(x + Math.sin(p * 7 + i * 2) * .018 * s, y + p * .24 * s, z); const q = Math.sin(p * PI); o.scale.setScalar(.25 + q * 1.1); });
}
export function sheet(k, x, y, z, ry, draw, w = .21, h = .29) { // a page lying flat
  k.picture(w, h, x, y - h / 2 + .002, z, draw || page, { lit: true, rx: -PI / 2, rz: ry || 0, px: 200 });
}
export const page = (g, w, h) => { g.fillStyle = "#fbfaf6"; g.fillRect(0, 0, w, h); g.fillStyle = "#3f7cc9"; g.fillRect(.025, .025, w * .45, .014); g.fillStyle = "#a7adb6"; for (let i = 0; i < 8; i++) g.fillRect(.025, .06 + i * .024, w - .05 - (i % 3) * .035, .006); };

export const PIECES = {
  counter(k) {
    k.box(5, .09, .8, 2.5, 0, .42, "#6f6a5e", "satin", { r: .01 });
    for (let i = 0; i < 5; i++) {
      k.box(.97, .74, .82, .5 + i, .08, .42, "#ddd6c5", "satin", { r: .02 }); k.box(.9, .18, .03, .5 + i, .6, .84, "#ece6d8", "satin", { r: .012 }); k.box(.9, .46, .03, .5 + i, .11, .84, "#ece6d8", "satin", { r: .012 });
      k.rod([.38 + i, .69, .875], [.62 + i, .69, .875], .012, "#8a8f96", "metal"); k.rod([.38 + i, .5, .875], [.62 + i, .5, .875], .012, "#8a8f96", "metal");
    }
    k.box(5, .06, .9, 2.5, .82, .45, "#f0ebdd", "stone", { r: .015, rough: .35 }); k.box(5, .3, .03, 2.5, .88, .03, "#f7f5ef", "gloss", { r: .008 });
    // sink with a tap
    k.box(.66, .02, .5, 2.5, .872, .47, "#c3ccd3", "chrome", { r: .01 }); k.box(.56, .012, .4, 2.5, .884, .47, "#7d8890", "metal", { r: .01 });
    k.tube([[2.5, .88, .2], [2.5, 1.16, .2], [2.5, 1.24, .28], [2.5, 1.2, .4], [2.5, 1.15, .41]], .018, "#c9d1d8", "chrome", { n: 20 }); k.rod([2.58, .9, .2], [2.68, .96, .2], .012, "#c9d1d8", "chrome");
    // toaster, jar of cookies, bread board
    k.box(.42, .24, .25, .55, .88, .42, "#d9423a", "gloss", { r: .06 }); k.box(.3, .012, .05, .55, 1.115, .38, "#2a2a2e", "matte"); k.box(.3, .012, .05, .55, 1.115, .46, "#2a2a2e", "matte"); k.box(.24, .13, .03, .55, 1.05, .38, "#c98d4a", "cloth", { r: .01 }); k.box(.03, .05, .03, .78, .98, .42, "#26262a", "satin");
    k.cyl(.1, .1, .22, 1.2, .88, .35, "#dfeaf0", "glass"); k.cyl(.09, .09, .12, 1.2, .89, .35, "#b98a52", "stone"); k.cyl(.105, .105, .03, 1.2, 1.1, .35, "#7a4d2c", "wood");
    k.box(.42, .03, .28, 1.62, .88, .5, "#a8734a", "wood", { r: .012 }); k.ball(.055, 1.55, .955, .5, "#d9432f", "gloss"); k.ball(.055, 1.68, .955, .48, "#7fb24a", "gloss"); k.ball(.05, 1.62, .95, .58, "#f2c14b", "gloss");
    // coffee machine
    k.box(.5, .1, .46, 3.6, .88, .42, "#2f3037", "satin", { r: .03 }); k.box(.5, .42, .2, 3.6, .95, .28, "#3a3b43", "satin", { r: .04 }); k.box(.5, .14, .46, 3.6, 1.32, .42, "#2f3037", "satin", { r: .04 }); k.box(.44, .02, .3, 3.6, .975, .47, "#9aa0a8", "chrome"); k.cyl(.035, .05, .07, 3.6, 1.26, .5, "#9aa0a8", "chrome"); k.rod([3.6, 1.29, .5], [3.6, 1.27, .72], .016, "#2a1c14", "wood");
    k.box(.16, .07, .012, 3.72, 1.36, .65, "#0c2230", "screen", { glow: .1 }); k.ball(.014, 3.44, 1.39, .65, "#4ade80", "glow"); mug(k, 3.6, .99, .5, "#ffffff"); steam(k, 3.6, 1.1, .5); mug(k, 4.1, .88, .35, "#61afef", { full: false }); mug(k, 4.24, .88, .5, "#ffd166", { full: false, a: 1 });
    k.lathe([[0, 0], [.09, 0], [.11, .02], [.1, .16], [.07, .19], [0, .2]], 4.62, .88, .42, "#c9d1d8", "chrome"); k.tube([[4.72, .96, .42], [4.79, 1.02, .42], [4.8, 1.06, .42]], .014, "#c9d1d8", "chrome"); k.tube([[4.55, 1.05, .42], [4.62, 1.16, .42], [4.69, 1.05, .42]], .012, "#26262a", "satin");
  },
  fridge(k) {
    k.box(.86, 1.86, .74, .5, .04, .4, "#dfe4e8", "satin", { r: .05, rough: .3, metal: .25 }); k.box(.8, .04, .66, .5, 0, .4, "#2d3036", "matte");
    k.box(.84, .62, .05, .5, 1.27, .79, "#eef1f4", "satin", { r: .03, rough: .28, metal: .25 }); k.box(.84, 1.17, .05, .5, .08, .79, "#eef1f4", "satin", { r: .03, rough: .28, metal: .25 });
    k.rod([.84, 1.34, .85], [.84, 1.62, .85], .018, "#8e969e", "chrome"); k.rod([.84, .72, .85], [.84, 1.16, .85], .018, "#8e969e", "chrome");
    k.box(.13, .13, .008, .3, 1.6, .815, "#ffd166", "paper", { r: .002, rz: .06 }); k.box(.13, .11, .008, .52, 1.52, .815, "#8fc7f0", "paper", { r: .002, rz: -.08 }); k.ball(.018, .3, 1.72, .82, "#d9534f", "gloss"); k.ball(.018, .52, 1.62, .82, "#3a9d5d", "gloss");
  },
  roundTable(k, o = {}) {
    k.at(1, 0, .5, 0, (k) => {
      k.lathe([[0, 0], [.34, 0], [.36, .02], [.33, .05], [.09, .09], [.065, .2], [.065, .6], [.12, .7], [0, .7]], 0, 0, 0, o.leg || "#5c3618", "wood"); k.add(cylTop(k), o.top || "#b57d4f", "wood", 0, .7, 0, { sx: 1.35, sz: .9, grain: 0 });
      if (!o.bare) { plant(k, .38, -.08, false, { y: .765, s: .5, pot: "#e8e2d4" }); k.box(.34, .02, .24, -.3, .77, .06, "#f7f5ef", "gloss", { r: .008 }); k.ball(.055, -.36, .83, .04, "#e07b39", "satin"); k.ball(.055, -.25, .83, .07, "#e8943f", "satin"); k.ball(.05, -.3, .825, -.03, "#d9432f", "gloss"); mug(k, .02, .765, .2, "#61afef"); }
    });
  },
  stool(k) {
    k.at(.5, 0, .5, 0, (k) => { k.cyl(.2, .21, .07, 0, .53, 0, "#3f4660", "leather", { r: .03 }); k.cyl(.19, .19, .03, 0, .5, 0, "#2b2d35", "satin"); for (let i = 0; i < 4; i++) { const a = i * PI / 2 + PI / 4; k.rod([Math.cos(a) * .24, 0, Math.sin(a) * .24], [Math.cos(a) * .13, .51, Math.sin(a) * .13], .018, "#2b2d35", "metal"); } k.torus(.192, .011, 0, .2, 0, "#8a8f98", "metal", { rx: PI / 2 }); });
  },
  bin(k) {
    k.at(.5, 0, .5, 0, (k) => { k.lathe([[0, 0], [.18, 0], [.19, .02], [.23, .52], [.215, .52], [.18, .04], [0, .04]], 0, 0, 0, "#6d7883", "metal", { metal: .6, rough: .45 }); k.torus(.225, .014, 0, .52, 0, "#8a96a2", "metal", { rx: PI / 2 }); for (let i = 0; i < 10; i++) { const a = i / 10 * PI * 2; k.rod([Math.cos(a) * .194, .05, Math.sin(a) * .194], [Math.cos(a) * .228, .48, Math.sin(a) * .228], .006, "#59636d", "metal"); } k.ball(.07, .05, .46, .02, "#f1f0ea", "paper", { n: 7 }); k.ball(.06, -.07, .45, -.04, "#ffe9a8", "paper", { n: 6 }); k.ball(.06, 0, .45, .09, "#dfe9f2", "paper", { n: 6 }); });
  },
  plant(k, o = {}) { plant(k, .5, .5, (o.v || 1) !== 1, { ry: o.seed || 0, s: (o.v || 1) !== 1 ? 1.15 : 1.1 }); },
  meetingTable(k) {
    top(k, "#9b6a43"); for (const x of [.75, 3.25]) { k.box(.12, .66, .9, x, .03, 1, "#5f3d25", "wood", { r: .03 }); k.box(.3, .05, 1.2, x, 0, 1, "#5f3d25", "wood", { r: .02 }); }
    sheet(k, .75, .775, .62, .1); sheet(k, 1.75, .775, 1.36, PI - .12); sheet(k, 2.7, .775, .6, -.16); mug(k, 1.3, .77, .55, "#61afef"); mug(k, 2.25, .77, 1.45, "#ffd166", { a: 2 });
    k.box(.42, .016, .3, 3.3, .772, 1.3, "#2a2c33", "satin", { r: .008, ry: -.2 }); k.tilt(3.33, .78, 1.15, -.35, -.2, 0, (k) => { k.box(.42, .28, .014, 0, 0, 0, "#2a2c33", "satin", { r: .006 }); k.picture(.38, .24, 0, .02, .009, (g, w, h) => { g.fillStyle = "#123a52"; g.fillRect(0, 0, w, h); g.fillStyle = "#4fc3f7"; [.08, .13, .1, .17, .14].forEach((v, i) => g.fillRect(.03 + i * .068, h - .02 - v, .045, v)); }, { px: 400 }); });
    k.cyl(.16, .15, .03, 2, .77, 1, "#23242a", "satin"); k.torus(.1, .008, 2, .802, 1, "#4ade80", "glow", { rx: PI / 2, glow: .5 }); // conference phone
  },
  meetingChair(k, o = {}) { chair(k, .5, .5, o.dir, { col: o.col || "#4a5c86", frame: "#2b2d35", four: true }); },
  sofa(k) { sofa(k, { body: "#a5683f", dark: "#8a5230", cushion: "#b97a4c", fin: "leather", leg: "#3d2817" }); k.pillow(.36, .34, .16, .42, .56, .44, "#ffcf5c", "cloth", { rx: -.25 }); k.pillow(.36, .34, .16, 2.58, .56, .44, "#5ea9ea", "cloth", { rx: -.25, rz: .08 }); },
  coffeeTable(k) {
    k.box(2.5, .06, .74, 1.5, .4, .5, "#87582f", "wood", { r: .025 }); k.box(2.3, .03, .56, 1.5, .16, .5, "#6b431f", "wood", { r: .01 }); legs(k, .4, .22, 2.6, .78, .4, .025, "#2d2b2e", "metal", .04);
    k.box(.42, .025, .3, .95, .46, .5, "#f4f1ea", "paper", { r: .004, ry: .15 }); k.box(.4, .02, .28, .96, .485, .5, "#d9423a", "satin", { r: .004, ry: .02 }); mug(k, 1.85, .46, .52, "#f4f1ea"); plant(k, 2.25, .5, false, { y: .46, s: .42, pot: "#dcd6c8" }); k.box(.3, .05, .22, 1.35, .19, .5, "#3f7cc9", "leather", { r: .006 }); k.box(.28, .05, .21, 1.36, .24, .5, "#ffd166", "leather", { r: .006, ry: .1 });
  },
  bookshelf(k) { shelfUnit(k, { wood: "#7c4f2b" }); books(k, .13, .84, 1.42, .4, .3, 3); books(k, .13, .62, .98, .4, .3, 21); plant(k, .74, .42, false, { y: .98, s: .42, pot: "#e8e2d4" }); books(k, .13, .84, .54, .4, .32, 47); books(k, .13, .5, .1, .4, .32, 71); k.box(.26, .24, .24, .7, .1, .42, "#c9a56b", "straw", { r: .02 }); },
  lamp(k) {
    k.at(.5, 0, .5, 0, (k) => { k.cyl(.2, .19, .035, 0, 0, 0, "#3a3b42", "metal"); k.rod([0, .03, 0], [0, 1.62, 0], .017, "#8d8f98", "metal"); k.lathe([[.3, 0], [.2, .36], [.19, .36], [.288, 0]], 0, 1.44, 0, "#f6dca0", "softglow", { glow: .55, n: 36 }); k.ball(.06, 0, 1.58, 0, "#fff2cc", "glow"); k.rod([.12, 1.46, 0], [.12, 1.3, 0], .004, "#c9a55c", "brass"); k.lamp(0, 1.5, .1, "#ffdca0", 1.2); });
  },
  cabinets(k) { for (let i = 0; i < 3; i++) { const x = .5 + i; k.box(.86, 1.42, .72, x, .02, .42, "#8e959e", "satin", { r: .025, metal: .35, rough: .45 }); for (let j = 0; j < 4; j++) { k.box(.78, .31, .03, x, .07 + j * .335, .79, "#a3aab3", "satin", { r: .012, metal: .35, rough: .42 }); k.box(.2, .035, .03, x, .2 + j * .335, .815, "#4a4f57", "metal"); k.box(.16, .07, .012, x, .27 + j * .335, .808, "#f3efe2", "paper", { r: .002 }); } } k.box(.46, .22, .34, .5, 1.44, .42, "#c79a5f", "paper", { r: .01 }); k.box(.34, .05, .26, 1.5, 1.44, .42, "#3f7cc9", "leather"); k.box(.32, .05, .25, 1.51, 1.49, .43, "#d9534f", "leather", { ry: .12 }); plant(k, 2.5, .42, false, { y: 1.44, s: .7 }); },
  boxes(k) { const b = (x, y, z, w, h, d, ry, c = "#c79a5f") => k.at(x, y, z, ry, (k) => { k.box(w, h, d, 0, 0, 0, c, "paper", { r: .012 }); k.box(.07, h + .004, d + .006, 0, 0, 0, "#a77a3d", "satin", { r: .003 }); k.box(.16, .1, .006, w * .27, h * .45, d / 2 + .001, "#f4f1ea", "paper", { r: .001 }); }); b(.5, 0, .46, .78, .62, .7, .04); b(1.42, 0, .5, .72, .46, .66, -.1, "#bd8f55"); b(.72, .62, .46, .6, .4, .52, .22, "#d2a76d"); },
  printer(k) {
    k.box(1.8, .5, .78, 1, .03, .45, "#7a5232", "wood", { r: .02 }); for (const x of [.56, 1.44]) { k.box(.84, .4, .03, x, .08, .85, "#8f6440", "wood", { r: .012 }); k.rod([x - .1, .42, .885], [x + .1, .42, .885], .01, "#c9ced3", "metal"); }
    k.box(1.16, .34, .66, 1, .53, .44, "#e9ebee", "satin", { r: .05 }); k.box(1.1, .1, .6, 1, .86, .42, "#d5d9de", "satin", { r: .03 }); k.box(.82, .05, .2, 1, .62, .74, "#2b2d33", "matte", { r: .01 }); k.box(.72, .014, .24, 1, .66, .82, "#ffffff", "paper", { r: .002, rx: .1 }); k.tilt(1, .95, .24, -.45, 0, 0, (k) => k.box(.72, .36, .014, 0, 0, 0, "#ffffff", "paper", { r: .002 })); k.box(.24, .012, .13, 1.36, .962, .56, "#12303f", "screen", { glow: .25 }); k.ball(.014, 1.16, .965, .6, "#4ade80", "glow");
  },
  cooler(k) {
    k.at(.5, 0, .5, 0, (k) => { k.box(.46, .98, .44, 0, 0, 0, "#e8eaee", "satin", { r: .04 }); k.box(.36, .26, .05, 0, .58, .21, "#b9bfc7", "satin", { r: .02 }); k.box(.05, .06, .07, -.08, .76, .25, "#3f7cc9", "gloss"); k.box(.05, .06, .07, .08, .76, .25, "#d9534f", "gloss"); k.box(.3, .02, .1, 0, .57, .24, "#6c737c", "metal"); k.lathe([[0, 0], [.07, 0], [.08, .06], [.19, .14], [.195, .44], [.17, .5], [0, .51]], 0, .96, 0, "#8fcdf5", "glass"); k.cyl(.185, .185, .27, 0, 1.1, 0, "#7cc4f7", "glass"); k.torus(.196, .008, 0, 1.24, 0, "#a9dcfa", "gloss", { rx: PI / 2 }); k.torus(.196, .008, 0, 1.34, 0, "#a9dcfa", "gloss", { rx: PI / 2 }); for (let i = 0; i < 4; i++) k.cyl(.035, .045, .09, .27, .5 + i * .02, 0, "#ffffff", "paper", { n: 12 }); });
    for (let i = 0; i < 3; i++) k.part(.5, 1.12, .5, (q) => q.ball(.016, 0, 0, 0, "#ffffff", "glass", { n: 6 }), (o, t) => { const p = ((t / 3300 + i * .37) % 1); o.position.set(.5 + Math.sin(i * 5) * .1, 1.11 + p * .25, .5 + Math.cos(i * 7) * .1); });
  },
  coffeeStation(k) {
    k.box(.88, .86, .74, .5, .02, .42, "#7d8290", "satin", { r: .025 }); k.box(.38, .74, .03, .29, .08, .8, "#8f94a3", "satin", { r: .012 }); k.box(.38, .74, .03, .71, .08, .8, "#8f94a3", "satin", { r: .012 }); k.box(.94, .05, .82, .5, .88, .44, "#c9a074", "wood", { r: .012 });
    k.box(.5, .44, .4, .4, .93, .36, "#2d2e35", "satin", { r: .05 }); k.box(.38, .16, .1, .4, .97, .54, "#17181c", "matte", { r: .02 }); k.box(.24, .09, .012, .4, 1.22, .562, "#10303c", "screen", { glow: .4 }); k.ball(.014, .58, 1.18, .565, "#4ade80", "glow"); mug(k, .4, .98, .54, "#ffffff"); steam(k, .4, 1.1, .56);
    for (let i = 0; i < 4; i++) mug(k, .76 + (i % 2) * .11, .93 + (i > 1 ? .1 : 0), .3 + (i % 2) * .05, ["#d9534f", "#61afef", "#ffd166", "#98c379"][i], { full: false, a: 1 }); k.cyl(.05, .05, .14, .8, .93, .58, "#dfeaf0", "glass"); k.cyl(.045, .045, .08, .8, .935, .58, "#5a3218", "stone");
  },
};
const round = new Map();
function cylTop(k) { if (!round.has(1)) { const q = new k.constructor(); q.lathe([[0, 0], [.64, 0], [.67, .02], [.67, .045], [.65, .065], [0, .065]], 0, 0, 0, "#fff", "matte", { n: 48 }); round.set(1, q.raw()); } return round.get(1); }
/** The big table everybody meets at (4 x 2 tiles). */
export function top(k, col, fin = "wood", o = {}) { k.box(3.86, .07, 1.62, 2, .7, 1, col, fin, { r: .03, ...o }); k.box(3.5, .06, 1.3, 2, .64, 1, tone(col, -.08), fin, { r: .01 }); }
export function shelfUnit(k, { wood = "#7c4f2b", fin = "wood", h = 1.86, back } = {}) {
  k.box(.05, h, .46, .08, 0, .38, wood, fin, { r: .012 }); k.box(.05, h, .46, .92, 0, .38, wood, fin, { r: .012 }); k.box(.84, h, .03, .5, 0, .17, back || tone(wood, -.08), fin, { r: .005 });
  for (const y of [.05, .49, .93, 1.37]) k.box(.82, .045, .42, .5, y, .39, wood, fin, { r: .008 }); k.box(.96, .06, .5, .5, h, .39, wood, fin, { r: .015 });
}
/** A three-seater whose seats are on the first and the last tile. */
export function sofa(k, o) {
  const { body, dark = tone(body, -.07), cushion = tone(body, .05), fin = "cloth", leg = "#3d2817" } = o;
  k.box(2.9, .24, .86, 1.5, .12, .52, dark, fin, { r: .05 }); k.box(2.9, .74, .26, 1.5, .14, .17, body, fin, { r: .1, seg: 4 }); for (const x of [.1, 2.9]) k.box(.24, .52, .92, x, .12, .5, body, fin, { r: .1, seg: 4 });
  for (let i = 0; i < 3; i++) { k.pillow(.88, .17, .68, .6 + i * .9, .32, .6, cushion, fin); k.tilt(.6 + i * .9, .44, .33, -.16, 0, 0, (k) => k.pillow(.86, .46, .2, 0, 0, 0, cushion, fin)); }
  for (const x of [.2, 2.8]) for (const z of [.18, .86]) k.cyl(.03, .04, .13, x, 0, z, leg, o.legFin || "wood");
}
/** Office chair (on castors) or a four-legged one. */
export function chair(k, x, z, dir = "down", o = {}) {
  const ry = { down: 0, up: PI, left: -PI / 2, right: PI / 2 }[dir] || 0, c = o.col || "#33384a", f = o.frame || "#26282e";
  k.at(x, 0, z, ry, (k) => {
    if (o.four) { for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) k.rod([a * .23, 0, b * .23], [a * .19, .44, b * .19], .018, f, "metal"); }
    else { for (let i = 0; i < 5; i++) { const a = i / 5 * PI * 2 + .3; k.rod([0, .1, 0], [Math.cos(a) * .27, .065, Math.sin(a) * .27], .02, f, "satin"); k.ball(.034, Math.cos(a) * .28, .034, Math.sin(a) * .28, "#1a1b1f", "satin", { n: 8 }); } k.cyl(.03, .03, .34, 0, .1, 0, "#8a8f98", "metal"); }
    k.pillow(.52, .12, .5, 0, .42, .03, c, "cloth"); k.box(.46, .03, .42, 0, .415, .02, f, "satin");
    k.rod([0, .43, -.2], [0, .74, -.27], .022, f, "satin"); k.tilt(0, .66, -.27, -.09, 0, 0, (k) => { k.pillow(.48, .5, .1, 0, 0, 0, c, "cloth"); k.box(.4, .4, .03, 0, .05, -.045, f, "satin", { r: .012 }); });
    if (!o.four) for (const s of [-1, 1]) { k.tube([[s * .24, .44, -.02], [s * .29, .5, -.02], [s * .29, .66, -.02]], .013, f, "satin"); k.box(.05, .03, .24, s * .29, .66, 0, f, "satin", { r: .012 }); }
  });
}

// ---------- desks: origin = the seat's tile; the table stands on the next row (x -1 .. 2, z 1 .. 2) ----------
const WOOD = { default: ["#b98253", "#5b4230"], football: ["#b98253", "#25553a"], fashion: ["#f1e6df", "#b98f86"], gothic: ["#4a3020", "#241710"], music: ["#3a3a46", "#17171d"], travel: ["#c79a63", "#2f6f8f"], dream: ["#5c4a94", "#2a2150"], cheese: ["#d9a75c", "#7c4f2b"] };
export function desk(k, theme = "default", o = {}) {
  const [a, b] = WOOD[theme] || WOOD.default;
  k.box(2.86, .055, .82, .5, .765, 1.46, a, "wood", { r: .02 }); k.box(2.66, .16, .03, .5, .6, 1.8, tone(a, -.09), "wood", { r: .008 });
  for (const x of [-.82, 1.82]) { k.box(.06, .76, .06, x, 0, 1.14, b, "satin", { r: .012 }); k.box(.06, .76, .06, x, 0, 1.78, b, "satin", { r: .012 }); k.box(.05, .05, .6, x, .08, 1.46, b, "satin", { r: .012 }); }
  k.box(.5, .46, .62, 1.5, .25, 1.45, tone(a, -.05), "wood", { r: .015 }); for (let i = 0; i < 3; i++) { k.box(.44, .13, .02, 1.5, .275 + i * .145, 1.135, a, "wood", { r: .008 }); k.box(.14, .018, .02, 1.5, .335 + i * .145, 1.12, "#c9ced3", "metal"); }
  // keyboard and mouse
  k.box(.62, .024, .2, .5, .82, 1.24, "#33363f", "satin", { r: .01 }); for (let r = 0; r < 4; r++) for (let i = 0; i < 12; i++) k.box(.04, .014, .034, .222 + i * .0505, .84, 1.172 + r * .044, r === 3 && i > 3 && i < 8 ? "#8a90a0" : "#6b7080", "matte", { r: .005 });
  k.box(.34, .006, .26, 1.05, .82, 1.26, "#2a2c34", "cloth", { r: .003 }); k.pillow(.07, .04, .11, 1.05, .825, 1.27, "#d8dbe2", "satin");
  // notebook and pen, a plant on every other desk
  k.box(.2, .022, .28, -.12, .82, 1.32, "#f6f4ec", "paper", { r: .004, ry: .14 }); k.box(.2, .008, .28, -.12, .842, 1.32, "#e8a33c", "satin", { r: .003, ry: .14 }); k.rod([-.3, .83, 1.18], [-.24, .83, 1.35], .008, "#3f7cc9", "gloss");
  if (o.plant) plant(k, 1.66, 1.52, false, { y: .82, s: .52, pot: "#b4593a" }); else { k.cyl(.05, .055, .13, 1.66, .82, 1.6, "#4a5c86", "satin"); ["#d9534f", "#ffd166", "#3a9d5d"].forEach((c, i) => k.rod([1.65 + i * .012, .84, 1.6], [1.62 + i * .04, 1.03, 1.58 + i * .015], .007, c, "gloss")); }
  // the monitor's stand and case (its picture is live: view.js)
  k.box(.34, .016, .22, .5, .82, 1.66, "#2a2d34", "satin", { r: .008 }); k.box(.06, .3, .04, .5, .83, 1.7, "#2a2d34", "satin"); k.tilt(.5, 1.0, 1.66, .06, 0, 0, (k) => { k.box(.86, .54, .035, 0, 0, 0, "#24262d", "satin", { r: .014 }); k.box(.5, .26, .03, 0, .12, .025, "#30333b", "satin", { r: .02 }); });
  k.box(.1, .1, .004, .98, 1.42, 1.64, "#ffd166", "paper", { r: .001, rx: .06, rz: .1 });
}
export const SCREEN = { w: .81, h: .49, at: [.5, 1.27, 1.6405], rx: .06 }; // where the picture goes (it faces the seat)
