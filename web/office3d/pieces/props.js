// Small things and building blocks many pieces share: books, plants, cups, frames, clocks, candles ...
// A builder gets a kit whose origin is the back left corner of the piece's first tile: x runs right, z towards the viewer, y up; 1 = one tile (about 90 cm).
import * as T from "../../vendor/three.js";
import { tone } from "../surface.js";
const PI = Math.PI, C = Math.cos, S = Math.sin;

export const BOOKS = ["#94443b", "#3a5c80", "#c09a52", "#46695a", "#6a5472", "#a5653f", "#e3dac6", "#34566a", "#583a2d", "#868f74"];
export const rnd = (n) => { const v = Math.sin(n * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };
// Plain shapes for the many tiny things that need no soft edges: a bar has 12 triangles, a tag (a flat label facing +z) 2.
const CUBE = new T.BoxGeometry(1, 1, 1), TAG = new T.PlaneGeometry(1, 1);
export const bar = (k, w, h, d, x, y, z, col, fin = "matte", o = {}) => k.add(CUBE, col, fin, x, y + h / 2, z, { ...o, sx: w, sy: h, sz: d });
export const tag = (k, w, h, x, y, z, col, fin = "satin", o = {}) => k.add(TAG, col, fin, x, y + h / 2, z, { ...o, sx: w, sy: h });
/** A smooth surface f(u, v) -> [x, y, z] with u, v from 0 to 1; its front is the side of v x u. */
export function surf(f, nu, nv) {
  const p = [], ix = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) p.push(...f(i / nu, j / nv));
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + nu + 1; ix.push(a, b, a + 1, a + 1, b, b + 1); }
  const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.computeVertexNormals(); return g;
}
/** A profile for k.lathe with clear edges: every corner gets two neighbours close by, so flat parts are shaded flat. */
export function crisp(pts, e = .003) {
  const q = []; pts.forEach((p, i) => { const go = (r) => { const l = Math.hypot(r[0] - p[0], r[1] - p[1]); if (l > e * 2.5) q.push([p[0] + (r[0] - p[0]) * e / l, p[1] + (r[1] - p[1]) * e / l]); }; if (i) go(pts[i - 1]); q.push(p); if (i < pts.length - 1) go(pts[i + 1]); });
  return q;
}
/** A thin cord (piping, wire, a seam) with a bend at exactly every point; `up` = a direction it never runs along. */
export function cord(k, pts, r, col, fin = "cloth", o = {}) {
  const N = pts.length, m = o.m || 5, u = new T.Vector3(...(o.up || [0, 0, 1])), V = pts.map((p) => new T.Vector3(...p)), end = o.closed ? N : N - 1;
  const rings = V.map((p, i) => { const a = V[o.closed ? (i + N - 1) % N : Math.max(0, i - 1)], b = V[o.closed ? (i + 1) % N : Math.min(N - 1, i + 1)], d = p.clone().sub(a).normalize().add(b.clone().sub(p).normalize()).normalize(), s = d.clone().cross(u).normalize(), w = s.clone().cross(d); return [p, s, w]; });
  return k.add(surf((s, t) => { const [p, a, b] = rings[Math.round(s * end) % N], q = -t * PI * 2; return [0, 1, 2].map((i) => p.getComponent(i) + (a.getComponent(i) * C(q) + b.getComponent(i) * S(q)) * r); }, end, m), col, fin, 0, 0, 0, { grain: 0 });
}
/** One bound book: boards and a rounded spine around a block of pages. It stands at (0, 0, 0), spine towards the viewer at z = 0, w thick, h high, d deep. */
export function book(k, w, h, d, col, n) {
  const e = w / 2, b = Math.min(.0045, w * .13), r = Math.min(.007, w * .2), fin = n > .62 ? "leather" : n > .3 ? "cloth" : "satin", ink = tone(col, .3) === "#ffffff" ? "#6b5a48" : n > .5 ? "#bfa468" : tone(col, .2);
  const spine = (g) => [[-e - g, -r], [-e * .72, -r * .3 + g], [-e * .3, g], [e * .3, g], [e * .72, -r * .3 + g], [e + g, -r]];
  k.slab([[-e, -d], [-e, -r], ...spine(0).slice(1, 5), [e, -r], [e, -d], [e - b, -d], [e - b, -r - b], [-e + b, -r - b], [-e + b, -d]], h, 0, h / 2, 0, col, fin, { rx: PI / 2, b: 0, grain: 1 });
  bar(k, w - b * 2, h - .014, d - r - b - .004, 0, .007, -(d + r + b - .004) / 2, "#efe6d0", "paper");
  const hoop = (y, t) => k.slab([...spine(.0012), [e + .0012, -r - .004], [-e - .0012, -r - .004]], t, 0, y, 0, ink, "satin", { rx: PI / 2, b: 0 });
  if (n > .45) { hoop(h * .12, .004); hoop(h * .88, .004); }
  if (n > .7) { hoop(h * .16, .002); hoop(h * .84, .002); }
  if (n < .3) tag(k, w * .62, h * .13, 0, h * .8, .0012, tone(col, -.16));
  let y = h * .76; const words = 3 + Math.floor(n * 37) % 3; for (let i = 0; i < words && y > h * .28; i++) { const l = h * (.05 + rnd(n * 91 + i) * .09); tag(k, w * (n % .1 > .05 ? .24 : .17), l, 0, y - l, .0016, ink); y -= l + h * .022; } // the title, read from top to bottom
  tag(k, w * .4, h * .035, 0, h * .17, .0016, ink);
}
/** A row of books standing on a board; now and then one leans on its neighbour, or the row ends in a small pile. */
export function books(k, x0, x1, y, z, h, seed = 0, pal = BOOKS, d = .17) {
  const pile = x1 - x0 > .55 && rnd(seed + 2.7) > .35 ? h * .84 : 0, end = x1 - (pile && pile + .015), front = z + d / 2; let x = x0, i = 0, last = 0;
  while (x < end - .02) {
    const n = rnd(seed + i * 9.1), w = .024 + rnd(seed + i * 3.1) * .034, c = tone(pal[Math.floor(rnd(seed + i * 5.3) * pal.length)], (n - .5) * .05), dd = d * (.8 + rnd(i + seed) * .17), lean = last && n > .86 ? .1 + n * .08 : 0, hh = lean ? Math.min(last * .97, h * .86) : h * (.7 + rnd(seed + i * 7.7) * .28), off = hh * S(lean);
    if (x + off + w > end) break;
    k.tilt(x + off + w / 2 * C(lean), y + w / 2 * S(lean), front - .002 - rnd(i * 3 + seed) * .012, 0, 0, lean, (k) => book(k, w - .0015, hh, dd, c, n));
    x += off + w * C(lean) + .0015; last = lean ? 0 : hh; i++;
  }
  if (pile) for (let j = 0, yy = y; j < 3; j++) { const n = rnd(seed + j * 4.3 + 50), w = .028 + n * .022, hh = pile * (1 - j * .07); k.tilt(x1 - (pile - hh) * .6, yy + w / 2, front - .008, 0, (n - .5) * .12, PI / 2, (k) => book(k, w - .0015, hh, d * (.95 - j * .05), pal[Math.floor(rnd(seed + j * 8.9 + 5) * pal.length)], n)); yy += w; }
}
/** A leaf that grows from p: yaw / pitch = where it points, droop = how far it bends down, L long, W half as wide. o.at: where it is widest, o.rib: colour of the midrib. */
function leaf(k, p, yaw, pitch, L, W, droop, col, o = {}) {
  const n = o.n || 5, m = o.m || 2, sx = -S(yaw), sz = C(yaw), pw = Math.log(.5) / Math.log(o.at || .3), rows = Array.from({ length: m + 1 }, () => []), rib = []; let [x, y, z] = p, before = 0;
  for (let i = 0; i <= n; i++) {
    const t = o.at > .5 ? 1 - (1 - i / n) ** 1.35 : i / n, a = pitch - droop * t * t, step = (t - before) * L, w = i === n ? .0005 : Math.max(.003, W * S(PI * t ** pw) ** (o.full || .8)), nx = -S(a) * C(yaw), ny = C(a), nz = -S(a) * S(yaw); before = t;
    x += C(a) * C(yaw) * step; y += S(a) * step; z += C(a) * S(yaw) * step;
    for (let j = 0; j <= m; j++) { const q = j / m * 2 - 1, up = w * ((o.cup ?? .34) * Math.abs(q) ** 1.4 - (o.wave || 0) * Math.abs(q) * S(t * 15 + q * 2 + yaw * 3)), roll = (o.roll || 0) * q * w; rows[j].push([x + sx * q * w + nx * up, y + ny * up + roll, z + sz * q * w + nz * up]); }
    rib.push([[x + nx * .003, y + ny * .003, z + nz * .003], .0045 * (1.12 - t)]);
  }
  k.strip(rows, col, "leaf", { grain: 0, rough: o.rough }); if (o.rib) k.add(surf((s, t) => { const [c, w] = rib[Math.round(s * n)]; return [c[0] + sx * (t * 2 - 1) * w, c[1], c[2] + sz * (t * 2 - 1) * w]; }, n, 1), o.rib, "leaf", 0, 0, 0, { grain: 0 });
}
/** A plant in a glazed pot on a saucer: big = a fiddle-leaf fig on three stems, else a dense pothos. */
export function plant(k, x, z, big, o = {}) {
  const y0 = o.y || 0, s = o.s || 1, green = o.leaf || (big ? ["#3f6b38", "#4a773e", "#355f35", "#568245"] : ["#4a7d40", "#578c47", "#3c6b3a", "#689a50"]), soil = "#3b2b20";
  k.at(x, y0, z, o.ry || 0, (k) => {
    if (o.pot !== false) {
      const c = o.pot || (big ? "#c9bfae" : "#a8674a"), fin = o.pot || big ? "ceramic" : "plaster", g = { rough: o.pot || big ? .3 : .82, n: big ? 32 : 22 };
      if (big) {
        k.lathe([[0, 0], [.2, 0], [.226, .026], [.22, .03], [.196, .013], [.16, .012]], 0, 0, 0, tone(c, -.05), fin, g);
        k.lathe([[.15, .012], [.16, .016], [.172, .034], [.236, .4], [.239, .418], [.236, .428], [.226, .43], [.218, .424], [.212, .37]], 0, 0, 0, c, fin, g); k.cyl(.214, .214, .022, 0, .362, 0, soil, "stone");
        for (let i = 0; i < 8; i++) k.ball(.014 + rnd(i) * .012, C(i * 2.4) * (.08 + rnd(i * 5) * .1), .386, S(i * 2.4) * (.08 + rnd(i * 5) * .1), i % 3 ? "#5a4332" : "#7a6450", "stone", { n: 5, sy: .6 });
      } else {
        k.lathe([[0, 0], [.165, 0], [.186, .024], [.18, .028], [.158, .012], [.12, .011]], 0, 0, 0, tone(c, -.04), fin, g);
        k.lathe([[.12, .012], [.13, .013], [.139, .024], [.166, .233], [.169, .238], [.186, .24], [.191, .248], [.192, .294], [.186, .302], [.17, .302], [.162, .262]], 0, 0, 0, c, fin, g); k.cyl(.163, .163, .016, 0, .262, 0, soil, "stone", { n: 16 });
      }
    }
    const y1 = o.pot === false ? 0 : big ? .375 : .27;
    if (big) for (const [a, H, lean, m] of [[.4, .9, .05, 20], [2.6, .66, .13, 16], [4.6, .44, .16, 12]]) { // woody stems, big leaves around them
      const at = (t) => [C(a) * (.045 + lean * t + .03 * S(t * 4)), y1 - .01 + H * t, S(a) * (.045 + lean * t)]; k.tube([0, .33, .67, 1].map(at), .0125, "#6e5a44", "rawwood", { n: 6, m: 6, open: true });
      for (let i = 0; i < m; i++) { const t = .22 + .78 * (i + .6) / m, r = rnd(i * 3.3 + a), up = t ** 3, p = at(t), yaw = i * 2.39996 + a + r * .4, pitch = .1 + up * 1.05 + r * .2, L = .3 + r * .07 - up * .06; leaf(k, p, yaw, pitch, L, .088 + r * .02 - up * .014, .8 + r * .4, green[(i + Math.floor(a)) % green.length], { n: 7, m: 4, at: .62, full: .62, wave: .07, cup: .22, roll: (r - .5) * .5, rib: "#93ad68", rough: .4 }); }
    } else for (let i = 0, n = 58; i < n; i++) { // heart-shaped leaves all over a dome, on thin stalks
      const r = rnd(i * 3), a = i * 2.39996 + rnd(i) * .5, v = 1 - 1.4 * (i + .5) / n, q = Math.sqrt(Math.max(.03, 1 - v * v)), R = .1 + r * .1, b = [C(a) * q * R, y1 + .13 + v * (.13 + r * .08), S(a) * q * R];
      if (i % 5 === 0) k.tube([[b[0] * .25, y1 - .005, b[2] * .25], [b[0] * .55, y1 + (b[1] - y1) * .75, b[2] * .55], b], .0038, "#6d8a48", "leaf", { n: 3, m: 3, open: true });
      leaf(k, b, a, v * 1.1 + .25, .12 + r * .045, .042 + rnd(i * 5) * .015, 1 + r * .6, green[Math.floor(rnd(i * 7) * green.length)], { n: 6, at: .34, full: .75, cup: .2, roll: (r - .5) * .7, rough: .45 });
    }
  }, s);
}
/** One long leaf along points. */
export function blade(k, pts, w, col, fin = "leaf", n = 7) {
  const A = [], M = [], B = [];
  const at = (t) => { const f = t * (pts.length - 1), i = Math.min(pts.length - 2, Math.floor(f)), u = f - i; const p = (j) => pts[Math.max(0, Math.min(pts.length - 1, j))]; return [0, 1, 2].map((c) => { const a = p(i - 1)[c], b = p(i)[c], d = p(i + 1)[c], e = p(i + 2)[c]; return .5 * (2 * b + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u * u + (3 * b - a - 3 * d + e) * u * u * u); }); };
  for (let i = 0; i <= n; i++) {
    const t = i / n, p = at(t), q = at(Math.min(1, t + .05)), o = at(Math.max(0, t - .05)), dx = q[0] - o[0], dz = q[2] - o[2], l = Math.hypot(dx, dz) || 1, ww = w * Math.sin(Math.PI * Math.min(1, .12 + t * .88)) ** .8;
    A.push([p[0] - dz / l * ww, p[1] + ww * .25, p[2] + dx / l * ww]); B.push([p[0] + dz / l * ww, p[1] + ww * .25, p[2] - dx / l * ww]); M.push(p);
  }
  k.strip([A, M, B], col, fin, { grain: 0 });
}
export function mug(k, x, y, z, col, o = {}) {
  k.at(x, y, z, o.a || 0, (k) => {
    k.lathe([[0, .004], [.03, .004], [.032, 0], [.036, 0], [.044, .006], [.0485, .016], [.05, .03], [.05, .094], [.0485, .099], [.046, .1], [.0438, .098], [.043, .09], [.042, .02], [0, .016]], 0, 0, 0, col, "ceramic", { n: 24 });
    k.tube([[.046, .082, 0], [.068, .083, 0], [.084, .068, 0], [.084, .046, 0], [.068, .028, 0], [.046, .025, 0]], .0068, col, "ceramic", { n: 14, m: 7, open: true, sz: 1.35 });
    if (o.full !== false) { k.cyl(.0428, .0428, .003, 0, .083, 0, o.drink || "#3b2113", "gloss", { n: 20, r: .001 }); k.torus(.0405, .0016, 0, .0862, 0, tone(o.drink || "#3b2113", .16), "satin", { n: 20, m: 4, rx: PI / 2 }); }
  });
}
/** Steam: soft puffs that rise and fade (a moving part). */
export function steam(k, x, y, z, n = 3, s = 1) {
  for (let i = 0; i < n; i++) k.part(x, y, z, (q) => q.ball(.022 * s, 0, 0, 0, "#ffffff", "glass", { n: 8 }), (o, t) => { const p = (t / 2600 + i / n) % 1; o.position.set(x + Math.sin(p * 7 + i * 2) * .018 * s, y + p * .24 * s, z); const q = Math.sin(p * PI); o.scale.setScalar(.25 + q * 1.1); });
}
export function sheet(k, x, y, z, ry, draw, w = .21, h = .29) { // a page lying flat
  k.picture(w, h, x, y - h / 2 + .002, z, draw || page, { lit: true, rx: -PI / 2, rz: ry || 0, px: 200 });
}
export const page = (g, w, h) => { g.fillStyle = "#fbfaf5"; g.fillRect(0, 0, w, h); g.fillStyle = "#35608f"; g.fillRect(.025, .025, w * .45, .013); g.fillStyle = "#c9ced6"; g.fillRect(.025, .046, w - .05, .002); g.fillStyle = "#9aa0a9"; for (let i = 0; i < 12; i++) if (i !== 5) g.fillRect(.025, .06 + i * .016, w - .05 - (i === 4 || i === 11 ? .08 : (i * 7 % 3) * .008), .0045); };
/** A bookcase; things on its boards stand at y .1, .54, .98 and 1.42. */
export function shelfUnit(k, { wood = "#7c4f2b", fin = "wood", h = 1.86, back } = {}) {
  for (const s of [-1, 1]) k.box(.036, h, .455, .5 + s * .427, 0, .382, tone(wood, s * .008), fin, { r: .005 });
  for (let i = 0; i < 4; i++) bar(k, .2035, h - .07, .014, .5 + (i - 1.5) * .205, .06, .168, tone(back || tone(wood, -.07), (i % 2) * .014), fin, { grain: 1 }); bar(k, .82, h - .08, .006, .5, .065, .158, tone(back || wood, -.09), "matte"); // back boards with a gap between them
  for (const y of [.1, .54, .98, 1.42]) {
    k.box(.816, .032, .408, .5, y - .033, .388, tone(wood, .01 - (y * 7 % 1) * .02), fin, { r: .004 });
    if (y > .2) for (const s of [-1, 1]) for (const z of [.26, .53]) k.cyl(.007, .007, .02, .5 + s * .409, y - .041, z, "#c9b27a", "brass", { n: 8, rz: s * PI / 2, r: .002 });
  }
  for (const s of [-1, 1]) for (const z of [.26, .53]) for (let i = 0; i < 9; i++) if (i % 3 !== 1) bar(k, .001, .008, .008, .5 + s * .4085, .27 + i * .16, z, tone(wood, -.2), "matte"); // holes for the pins
  k.box(.816, .062, .02, .5, .003, .556, tone(wood, -.05), fin, { r: .004 });
  k.box(.925, .03, .472, .5, h - .011, .388, tone(wood, -.03), fin, { r: .008 }); k.box(.96, .042, .5, .5, h + .018, .39, wood, fin, { r: .01 });
}
/** Points around a rectangle with round corners (radius c), from the middle of the right side on, with the way out: [x, z, nx, nz]. */
export const rim = (a, b, c, n = 4) => { const p = []; [[1, 1], [-1, 1], [-1, -1], [1, -1]].forEach(([sx, sz], q) => { for (let i = 0; i <= n; i++) { const t = (q + i / n) * PI / 2; p.push([sx * (a - c) + C(t) * c, sz * (b - c) + S(t) * c, C(t), S(t)]); } }); return p; };
/** A loose upholstery cushion of a sofa: filled top, boxed sides, a cord in both seams. o: sag = hollow from sitting, slump = fuller towards +z, seed = its own dents. */
function pad(k, w, h, d, x, y, z, col, fin, o = {}) {
  const e = h * .76, c = .055, a = w / 2, b = d / 2, q0 = o.seed || 0, seam = o.piping || tone(col, -.07), R0 = rim(a, b, c), N = R0.length;
  k.at(x, y, z, 0, (k) => {
    k.add(surf((s, t) => {
      const u = S((s - .5) * PI), v = S((t - .5) * PI), X = u * a, Z = v * b, ix = Math.max(0, Math.abs(X) - a + c), iz = Math.max(0, Math.abs(Z) - b + c), f = ix && iz ? Math.max(ix, iz) / Math.hypot(ix, iz) : 1, g = (1 - Math.abs(u) ** 3) * (1 - Math.abs(v) ** 3);
      const dent = S(u * 5 + q0 * 3) * S(v * 4 + q0) * .004 + S(u * 9 - v * 6 + q0 * 2) * .0022;
      return [Math.sign(X) * (ix ? a - c + ix * f : Math.abs(X)), e + (h - e) * g ** .55 * (1 + (o.slump || 0) * v) - (o.sag || 0) * Math.exp(-(u * u * 2 + (v - .1) ** 2 * 3)) + dent * g, Math.sign(Z) * (iz ? b - c + iz * f : Math.abs(Z))];
    }, 18, 14), col, fin, 0, 0, 0, { grain: 0 });
    k.add(surf((s, t) => { const p = R0[Math.round(s * N) % N], m = 4 * t * (1 - t) * h * .07; return [p[0] + p[2] * m, h * .06 + t * (e - h * .06), p[1] + p[3] * m]; }, N, 4), tone(col, -.012), fin, 0, 0, 0, { grain: 0 });
    for (const yy of [e, h * .06]) cord(k, R0.map((p) => [p[0], yy, p[1]]), .0075, seam, fin, { closed: true, up: [0, 1, 0] });
  });
}
/** A three-seater whose seats are on the first and the last tile. */
export function sofa(k, o) {
  const { body, dark = tone(body, -.07), cushion = tone(body, .05), fin = "cloth", leg = "#3d2817" } = o, seam = tone(body, -.06);
  const arch = (a, h, r) => { const p = [[a, 0]]; for (const s of [0, 1]) for (let i = 0; i <= 5; i++) { const t = (s + i / 5) * PI / 2; p.push([(s ? r - a : a - r) + C(t) * r, h - r + S(t) * r]); } p.push([-a, 0]); return p; };
  k.box(2.62, .185, .83, 1.5, .135, .52, dark, fin, { r: .02, seg: 2 }); cord(k, [[.2, .3, .936], [2.8, .3, .936]], .006, seam, fin); // frame with its seam
  k.slab(arch(1.425, .72, .075), .21, 1.5, .14, .152, body, fin, { b: .022 }); for (const z of [.052, .252]) cord(k, arch(1.436, .731, .08).map(([x, y]) => [1.5 + x, .14 + y, z]), .0075, seam, fin);
  for (const x of [.95, 2.05]) cord(k, [[x, .16, .046], [x, .84, .046]], .004, seam, fin); // seams of the back seen from behind
  for (const x of [.092, 2.908]) {
    k.slab(arch(.082, .47, .066), .87, x, .145, .513, body, fin, { b: .02 }); k.slab(arch(.079, .464, .063), .009, x, .148, .9475, body, fin, { b: .003, grain: 1 }); cord(k, arch(.093, .481, .072).map(([a, y]) => [x + a, .142 + y, .935]), .0075, seam, fin);
  }
  for (let i = 0; i < 3; i++) {
    const x = 1.5 + (i - 1) * .871; pad(k, .866, .178, .7, x, .312, .604, tone(cushion, (i - 1) * .006), fin, { sag: i === 1 ? .008 : .016, seed: i + 1, piping: o.piping });
    k.tilt(x, .465, .335, -.17, (i - 1) * -.015, (i - 1) * .012, (k) => k.tilt(0, .21, -.09, PI / 2, 0, 0, (k) => pad(k, .85, .2, .45, 0, 0, 0, tone(cushion, (1 - i) * .006), fin, { slump: .22, sag: .006, seed: i + 5, piping: o.piping })));
  }
  for (const x of [.16, 2.84]) for (const z of [.17, .85]) k.lathe(crisp([[0, 0], [.017, 0], [.019, .006], [.03, .11], [.036, .118], [.036, .142], [0, .142]]), x, 0, z, leg, o.legFin || "wood", { n: 16 });
}
export const ring = (n, f) => { for (let i = 0; i < n; i++) f(i / n * PI * 2, i); };
export const still = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
export function cup(k, x, y, z, s = 1, col = "#ffcf4d") { // a trophy
  const c = col === "#ffcf4d" ? "#e0b04a" : col;
  k.at(x, y, z, 0, (k) => {
    k.box(.13, .018, .13, 0, 0, 0, "#33241a", "lacquer", { r: .004 }); k.box(.108, .034, .108, 0, .018, 0, "#3a2a1e", "lacquer", { r: .005 }); bar(k, .062, .018, .002, 0, .026, .0545, c, "brass");
    k.lathe([[.044, 0], [.044, .005], [.036, .009], [.016, .02], [.0095, .036], [.0095, .046], [.017, .053], [.017, .058], [.0095, .064], [.011, .074], [.03, .086], [.052, .108], [.065, .14], [.07, .18], [.073, .218], [.079, .228], [.077, .232], [.07, .226], [.062, .15], [.04, .108], [0, .098]], 0, .052, 0, c, "brass", { n: 24 });
    for (const d of [-1, 1]) k.tube([[d * .07, .262, 0], [d * .098, .272, 0], [d * .117, .25, 0], [d * .108, .212, 0], [d * .084, .184, 0], [d * .06, .172, 0]], .0058, c, "brass", { n: 14, m: 6 });
  }, s);
}
export function flame(k, x, y, z, s = 1, col = "#ffb347") {
  k.part(x, y, z, (q) => { q.lathe([[0, 0], [.022, .02], [.026, .045], [.012, .09], [0, .115]], 0, 0, 0, col, "glow", { n: s > 2 ? 24 : 10, glow: 2.2 }); q.ball(.013, 0, .035, 0, "#fff3c4", "glow", { n: 8, glow: 3 }); }, (o, t) => { const f = still() ? 1 : 1 + .16 * S(t / 90 + x * 9) + .1 * S(t / 47 + z * 7); o.scale.set(s, s * f, s); });
}
/** A burnt candle: a hollow of molten wax around the wick, a few drips. */
export function candle(k, x, y, z, h = .16, r = .02) {
  k.lathe([[0, 0], [r * 1.02, 0], [r, .006], [r * .98, h - .007], [r * .9, h], [r * .68, h - .002], [r * .4, h - .007], [0, h - .008]], x, y, z, "#efe4ca", "satin", { n: 12, rough: .42 }); k.cyl(.0022, .0016, .018, x, y + h - .009, z, "#2a221c", "matte", { n: 5, r: .0004 });
  for (let i = 0; i < 3; i++) { const a = rnd(x * 13 + z * 7 + i) * 7, l = h * (.18 + rnd(i * 5 + x) * .3); k.ball(r * .2, x + C(a) * r * .96, y + h - .006 - l * .5, z + S(a) * r * .96, "#f1e7d0", "satin", { n: 6, sy: l / r / .4 }); }
  flame(k, x, y + h, z, .7);
}
export function candelabra(k, x, y, z, s = 1) {
  const c = "#34313a"; k.at(x, y, z, 0, (k) => {
    k.lathe([[0, 0], [.1, 0], [.102, .008], [.092, .014], [.07, .017], [.04, .028], [.024, .045], [.03, .056], [.024, .066], [.012, .08], [.011, .15], [.02, .16], [.024, .172], [.02, .184], [.011, .194], [.011, .3], [.02, .31], [.02, .33], [0, .332]], 0, 0, 0, c, "metal", { n: 18 });
    for (const d of [-1, 1]) { k.tube([[0, .2, 0], [d * .05, .178, 0], [d * .105, .2, 0], [d * .13, .26, 0], [d * .13, .325, 0]], .0085, c, "metal", { n: 14, m: 6, open: true }); k.tube([[d * .012, .27, 0], [d * .05, .262, 0], [d * .066, .232, 0], [d * .048, .212, 0], [d * .036, .23, 0]], .005, c, "metal", { n: 12, m: 5 }); }
    for (const [a, b] of [[-.13, .322], [0, .332], [.13, .322]]) { k.lathe([[0, 0], [.014, 0], [.034, .008], [.036, .014], [.024, .008], [.023, .024], [0, .02]], a, b, 0, c, "metal", { n: 14 }); candle(k, a, b + .016, 0, .12); }
  }, s); k.lamp(x, y + .5 * s, z, "#ffb45c", .8);
}
export const potion = (k, x, y, z, col) => {
  k.lathe([[0, 0], [.044, 0], [.052, .004], [.068, .026], [.07, .042], [.062, .074], [.036, .104], [.022, .122], [.02, .16], [.028, .165], [.028, .172], [.021, .176]], x, y, z, "#dcecf2", "glass", { n: 22 }); k.lathe([[0, .004], [.042, .004], [.062, .028], [.063, .042], [.056, .07], [.054, .072], [0, .072]], x, y, z, col, "softglow", { n: 20, glow: .5 });
  k.lathe([[0, 0], [.0165, 0], [.0195, .026], [.022, .028], [.021, .037], [0, .038]], x, y + .153, z, "#a67c52", "straw", { n: 12 }); k.torus(.0225, .0028, x, y + .13, z, "#8a6f4c", "cloth", { n: 14, m: 5, rx: PI / 2 }); k.tilt(x + .012, y + .098, z + .046, -.7, .25, .1, (k) => tag(k, .028, .036, 0, -.018, .004, "#e6d8b4", "paper"));
};
/** Bars that dance to the music. */
export const meter = (k, x, y, z, w, h, n, o = {}) => k.picture(w, h, x, y, z, (g, W, H, t) => { g.fillStyle = "#07090c"; g.fillRect(0, 0, W, H); const rows = 8; for (let i = 0; i < n; i++) { const v = still() ? .5 : .5 + .5 * S(t / (170 + (i * 37) % 90) + i * 1.9) * (.6 + .4 * S(t / 700 + i)); for (let j = 0; j < rows; j++) { if (j / rows > v) break; g.fillStyle = j > 6 ? "#ff4d4d" : j > 4 ? "#ffcf4d" : "#3fdc85"; g.fillRect((i + .15) * W / n, H - (j + .88) * H / rows, W / n * .7, H / rows * .72); } } }, { px: 90, live: 10, ...o });
export const lit = (k, w, h, x, y, z, f, o = {}) => k.picture(w, h, x, y, z, f, { lit: true, px: 220, ...o });
export function clock(k, x, y, o = {}) {
  const r = o.r || .33, col = o.col || "#2b2d33"; k.lathe(crisp([[0, 0], [r - .006, 0], [r + .008, .014], [r + .01, .034], [r + .002, .052], [r * .96, .06], [r * .915, .058], [r * .888, .047], [r * .88, .03], [0, .03]]), x, y, .003, col, o.fin || "satin", { rx: PI / 2, n: 48 });
  k.picture(r * 1.76, r * 1.76, x, y - r * .88, .037, (g, w) => {
    const d = new Date(Date.now() + (o.shift || 0) * 3600e3), q = w / 2, face = g.createRadialGradient(q, q, q * .2, q, q, q); face.addColorStop(0, "#fbf9f3"); face.addColorStop(.86, "#f4f1e8"); face.addColorStop(1, "#d5d0c4"); g.fillStyle = face; g.beginPath(); g.arc(q, q, q, 0, 7); g.fill();
    g.fillStyle = "#4a4c52"; for (let i = 0; i < 60; i++) if (i % 5) { g.save(); g.translate(q, q); g.rotate(i / 60 * PI * 2); g.fillRect(-.002, -q * .92, .004, q * .05); g.restore(); }
    g.font = `500 ${q * .17}px "IBM Plex Sans", system-ui, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle"; for (let i = 1; i < 13; i++) g.fillText(i, q + S(i / 6 * PI) * q * .63, q - C(i / 6 * PI) * q * .63 + q * .012);
    const hand = (a, l, t, c) => { for (const [off, f] of [[q * .025, "rgba(40,36,30,.22)"], [0, c]]) { g.save(); g.translate(q + off * .6, q + off); g.rotate(a); g.fillStyle = f; g.beginPath(); g.moveTo(-t / 2, q * .14); g.lineTo(-t / 2, -l * .9); g.lineTo(0, -l); g.lineTo(t / 2, -l * .9); g.lineTo(t / 2, q * .14); g.fill(); g.restore(); } };
    const m = d.getMinutes() + d.getSeconds() / 60; hand((d.getHours() % 12 + m / 60) / 12 * PI * 2, q * .5, q * .062, "#26282e"); hand(m / 60 * PI * 2, q * .76, q * .042, "#26282e"); hand(d.getSeconds() / 60 * PI * 2, q * .8, q * .014, "#b8392f");
  }, { lit: true, alpha: true, px: 380, live: 1, rough: .6 });
  for (let i = 0; i < 12; i++) k.tilt(x, y, .037, 0, 0, -i / 6 * PI, (k) => bar(k, i % 3 ? r * .02 : r * .034, r * .085, .006, 0, r * .735, .003, "#2f3138", "satin")); // raised hour marks
  k.cyl(r * .036, r * .032, .012, x, y, .037, "#3a3c43", "metal", { rx: PI / 2, n: 14, r: .003 }); k.lathe([[r * .9, 0], [r * .6, .01], [r * .3, .015], [0, .017]], x, y, .053, "#566168", "glass", { rx: PI / 2, n: 32 });
  if (o.label) { k.box(.52, .16, .014, x, y - r - .21, .009, "#a88a52", "brass", { r: .004 }); lit(k, .49, .13, x, y - r - .195, .018, (g, w, h) => { g.fillStyle = "#23414d"; g.fillRect(0, 0, w, h); g.fillStyle = "#f4efe2"; g.font = `600 ${h * .62}px "IBM Plex Sans", system-ui, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(o.label, w / 2, h * .54); }); }
}
export const garland = (k, x0, x1, y, sag, n, piece, col = "#e9e4d8") => { const p = []; for (let i = 0; i <= n; i++) { const t = i / n; p.push([x0 + (x1 - x0) * t, y - sag * Math.sin(((t * (x1 - x0) / 3) % 1) * PI), .07]); } k.tube(p, .007, col, "satin", { n: n * 3, m: 5 }); for (let i = 0; i < n; i++) { const a = p[i], b = p[i + 1]; piece((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, i); } };
