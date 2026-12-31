// Floors and rugs. Every floor is laid board by board and tile by tile on two canvases, one for the colour and one for the surface (red: height,
// green: roughness), which become a colour map and a relief; the shader adds what is too fine for them (pores, threads, grit) when you come close, and
// the windows mirrored in the polish. Same names as in web/office.js.
import * as T from "../vendor/three.js";
import { Kit } from "./kit.js";
import { rnd } from "./furniture.js";
import { crescent } from "./themes.js";
import { WINDOWS, WIN_Y } from "./wall.js";
const PX = Math.min(120, 96 * Math.max(1, (window.devicePixelRatio || 1) / 1.5));
export const pane = { value: new T.Color(0, 0, 0) }; // how bright the sky in the windows is mirrored in the floor (view.js sets it by the hour)

// ---------- noise, for the canvas ----------
const ss = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
const h2 = (x, y) => { let n = (x * 374761393 + y * 668265263) | 0; n = Math.imul(n ^ (n >>> 13), 1274126177); n = Math.imul(n ^ (n >>> 15), 0x2c1b3c6d); return ((n ^ (n >>> 13)) >>> 0) / 4294967296; };
const vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); return mix(mix(h2(i, j), h2(i + 1, j), f), mix(h2(i, j + 1), h2(i + 1, j + 1), f), g); };
const fbm = (x, y) => vn(x, y) * .53 + vn(x * 2.1 + 7, y * 2.1 + 3) * .29 + vn(x * 4.3 + 13, y * 4.3 + 5) * .18;
const hex = (c) => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];

// ---------- the two canvases ----------
const canvas = (w, h) => { const c = document.createElement("canvas"); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); return c; };
/** g draws the colour, s the surface; both count in tiles. */
function sheet(w, h, px) { const a = canvas(w * px, h * px), b = canvas(w * px, h * px), g = a.getContext("2d"), s = b.getContext("2d", { willReadFrequently: true }); g.scale(px, px); s.scale(px, px); return { a, b, g, s, w, h, px }; }
const surf = (height, rough) => `rgb(${Math.round(height * 255)},${Math.round(rough * 255)},0)`;
/** A small piece (one board, one tile, a bit of carpet) worked out pixel by pixel: f(x, y) in tiles -> [red, green, blue, height, roughness, cover]. */
function piece(w, h, px, f) {
  const a = canvas(w * px, h * px), b = canvas(w * px, h * px), W = a.width, H = a.height, ga = a.getContext("2d"), gb = b.getContext("2d"), A = ga.createImageData(W, H), B = gb.createImageData(W, H);
  for (let j = 0, i = 0; j < H; j++) for (let k = 0; k < W; k++, i += 4) { const q = f((k + .5) / px, (j + .5) / px), o = 255 * (q[5] ?? 1); A.data[i] = q[0]; A.data[i + 1] = q[1]; A.data[i + 2] = q[2]; A.data[i + 3] = o; B.data[i] = q[3] * 255; B.data[i + 1] = q[4] * 255; B.data[i + 3] = o; }
  ga.putImageData(A, 0, 0); gb.putImageData(B, 0, 0); return { a, b, w, h, px };
}
function lay(S, p, x, y, { fx = 1, fy = 1, w = p.w, h = p.h, sx = 0 } = {}) { for (const [g, c] of [[S.g, p.a], [S.s, p.b]]) { g.save(); g.translate(x + (fx < 0 ? w : 0), y + (fy < 0 ? h : 0)); g.scale(fx, fy); g.drawImage(c, sx * p.px, 0, w * p.px, h * p.px, 0, 0, w, h); g.restore(); } }
const cover = (S, p) => { for (let y = 0; y < S.h; y += p.h) for (let x = 0; x < S.w; x += p.w) lay(S, p, x, y); };
/** Wide, faint light and dark patches, so that no floor is one even colour; wear also makes them glossier and duller. */
function age(S, k = .08, wear = .06, f = .55, seed = 0) {
  const w = Math.ceil(S.w * 6), h = Math.ceil(S.h * 6), c = canvas(w, h), d = canvas(w, h), g = c.getContext("2d"), q = d.getContext("2d"), A = g.createImageData(w, h), B = q.createImageData(w, h);
  for (let j = 0, i = 0; j < h; j++) for (let x = 0; x < w; x++, i += 4) { const n = (fbm(x / 6 * f + seed, j / 6 * f + 3) - .5) * 2, m = (fbm(x / 6 * f * 1.7 + 31, j / 6 * f * 1.7 + seed) - .5) * 2; A.data[i] = A.data[i + 1] = A.data[i + 2] = n > 0 ? 255 : 0; A.data[i + 3] = Math.abs(n) * k * 255; B.data[i] = 128; B.data[i + 1] = m > 0 ? 255 : 0; B.data[i + 3] = Math.abs(m) * wear * 255; }
  g.putImageData(A, 0, 0); q.putImageData(B, 0, 0); S.g.drawImage(c, 0, 0, S.w, S.h); S.s.drawImage(d, 0, 0, S.w, S.h);
}

// ---------- wood ----------
/** One board, cut a little askew out of the trunk: the growth rings run out as flames. */
function board(seed, L, W, col, px, { ring = .14, rough = .42 } = {}) {
  const c = hex(col), y0 = W * (rnd(seed) * 2 - .5), z0 = .05 + rnd(seed * 3) * .16, tilt = (rnd(seed * 5) - .5) * .16, den = 26 + rnd(seed * 7) * 16, lit = 1 + (rnd(seed * 11) - .5) * .13, warm = (rnd(seed * 13) - .5) * .06, knot = seed % 11 === 4 ? [L * (.2 + rnd(seed * 19) * .6), W * (.3 + rnd(seed * 23) * .4)] : null, o = seed * 9.7;
  return piece(L, W, px, (x, y) => {
    let kd = 9; if (knot) { kd = Math.hypot((x - knot[0]) * .45, y - knot[1]); }
    const wob = (vn(x * 1.3 + o, y * 4) - .5) * .05 + (vn(x * 4 + o, y * 9) - .5) * .012, push = kd < .2 ? (.2 - kd) ** 2 * 2.2 : 0, d = Math.hypot(y - y0 + wob * .6, z0 + x * tilt + wob) + push, r = (d * den) % 1, late = ss(.25, .85, r) * (1 - ss(.9, 1, r)), fib = vn(x * 2.2 + o, y * 38), str = vn(x * .7 + o, y * 13);
    let k = lit * (1 - ring * late) * mix(.965, 1.035, fib) * mix(.95, 1.05, str), red = 1 + warm, blue = 1 - warm - late * .06; const eye = kd < .045 ? 1 - ss(.012, .045, kd) : 0; k *= 1 - eye * .38;
    return [c[0] * k * red, c[1] * k, c[2] * k * blue, .82 - late * .05 + fib * .04 - eye * .1, rough + late * .06 - str * .09 + eye * .1];
  });
}
function planks(S, cols, { size = .22, len = [1.3, 2.7], down = false, ring, rough = .42, gap = .011, seam = .4 } = {}) {
  const { g, s, px } = S; let w = S.w, h = S.h; if (down) { for (const q of [g, s]) q.transform(0, 1, 1, 0, 0, 0); [w, h] = [h, w]; }
  const pool = []; for (let i = 0; i < 22; i++) pool.push(board(i + 3, len[1], size, cols[i % cols.length], px, { ring, rough }));
  for (let y = 0, i = 0; y < h; y += size, i++) {
    for (let x = -rnd(i * 7 + 1) * len[1], j = 0; x < w; j++) {
      const q = i * 53 + j * 17, l = mix(len[0], len[1], rnd(q)); lay(S, pool[Math.floor(rnd(q * 3 + 5) * pool.length)], x, y, { fx: rnd(q * 5) > .5 ? 1 : -1, fy: rnd(q * 7) > .5 ? 1 : -1, w: l, h: size });
      g.fillStyle = `rgba(28,16,8,${seam})`; g.fillRect(x - gap / 2, y, gap, size); s.fillStyle = surf(.5, .8); s.fillRect(x - gap, y, gap * 2, size); s.fillStyle = surf(.12, .95); s.fillRect(x - gap / 2, y, gap, size); x += l;
    }
    g.fillStyle = `rgba(28,16,8,${seam})`; g.fillRect(0, y - gap / 2, w, gap); g.fillStyle = "rgba(255,244,225,.09)"; g.fillRect(0, y + gap / 2, w, gap); // (the bevelled edge catches the light)
    s.fillStyle = surf(.5, .8); s.fillRect(0, y - gap, w, gap * 2); s.fillStyle = surf(.12, .95); s.fillRect(0, y - gap / 2, w, gap);
  }
  if (down) for (const q of [g, s]) q.transform(0, 1, 1, 0, 0, 0); age(S, .10, .10);
}

// ---------- tiles, slabs, stones ----------
/** Square tiles in a bed of grout. look(x, y, seed) -> [shade, height, roughness, tint towards `vein`] of the tile's own surface. */
function tiles(S, size, pick, grout, look, { gw = .016, edge = .02, round = .016, vein = "#6b6460", n = 5, tone = .05 } = {}) {
  const gc = hex(grout), vc = hex(vein), pool = new Map(); cover(S, piece(1, 1, S.px, (x, y) => { const k = mix(.88, 1.06, h2(Math.floor(x * S.px), Math.floor(y * S.px))); return [gc[0] * k, gc[1] * k, gc[2] * k, .2 + k * .1, .95]; })); const q = size - gw;
  for (let j = 0; j * size < S.h; j++) for (let i = 0; i * size < S.w; i++) {
    const seed = i * 17 + j * 101, col = pick(i, j, seed), v = Math.floor(rnd(seed * 3 + 1) * n), key = col + v; let p = pool.get(key);
    if (!p) { const c = hex(col), o = v * 13.7 + 2, lit = 1 + (rnd(v * 7 + 3) - .5) * tone; pool.set(key, p = piece(q, q, S.px, (x, y) => { const ex = Math.min(x, q - x), ey = Math.min(y, q - y), rd = ex < round && ey < round ? round - Math.hypot(round - ex, round - ey) : Math.min(ex, ey), l = look(x, y, o), e = ss(0, edge, rd), k = l[0] * lit * mix(.86, 1, e), m = l[3] || 0; return [mix(c[0] * k, vc[0], m), mix(c[1] * k, vc[1], m), mix(c[2] * k, vc[2], m), .3 + .6 * e * l[1], mix(.7, l[2], e), ss(-.004, .006, rd)]; })); }
    lay(S, p, i * size + gw / 2, j * size + gw / 2, { fx: rnd(seed * 5) > .5 ? 1 : -1, fy: rnd(seed * 7) > .5 ? 1 : -1 });
  }
  age(S, .05, .06);
}
const glazed = (rough) => (x, y, o) => [mix(.97, 1.03, fbm(x * 5 + o, y * 5)), mix(.97, 1, vn(x * 7 + o, y * 7)), rough + (fbm(x * 4, y * 4 + o) - .5) * .12];
const veined = (rough, a = .5) => (x, y, o) => { const w = fbm(x * 2.2 + o, y * 2.2) * 1.7, v = Math.abs(fbm(x * 1.5 + w + o, y * 1.9 + w) - .5), u = Math.abs(fbm(x * 4 + w, y * 4 + o) - .5); return [mix(.95, 1.03, fbm(x * 2 + o, y * 2)), 1, rough + (vn(x * 3 + o, y * 3) - .5) * .05, ((1 - ss(0, .035, v)) * a + (1 - ss(0, .012, u)) * a * .45) * mix(.3, 1, vn(x * 2, y * 2 + o))]; };
const baked = (x, y, o) => { const p = vn(x * 26 + o, y * 26); return [mix(.86, 1.1, fbm(x * 3.2 + o, y * 3.2)) * (p > .86 ? .88 : 1), mix(.9, 1, fbm(x * 6, y * 6 + o)) - (p > .86 ? .12 : 0), .62 + (fbm(x * 3 + o, y * 5) - .5) * .25]; };
const poured = (x, y, o) => { const c = fbm(x * 1.4 + o, y * 1.4), p = vn(x * 30, y * 30 + o); return [mix(.86, 1.11, c) * mix(.97, 1.03, fbm(x * 9, y * 9 + o)) * (p > .93 ? .82 : 1), p > .93 ? .72 : mix(.97, 1, vn(x * 12 + o, y * 12)), .52 + (c - .5) * .5]; };
/** Hewn stones in rows, each one of its own, with worn edges. */
function stones(S, cols, mortar, { rw = 1.5, rh = .75, round = .07, wobble = .03, dome = 0, gap = .03, rough = .7 } = {}) {
  const mc = hex(mortar), { w, h, px } = S; cover(S, piece(1, 1, px, (x, y) => { const k = mix(.75, 1.1, fbm(x * 14, y * 14)); return [mc[0] * k, mc[1] * k, mc[2] * k, .08 + k * .08, .97]; }));
  const sizes = [.75, .9, 1.05, 1.22], pool = sizes.map((f, a) => cols.flatMap((col, b) => [0, 1].map((v) => { const c = hex(col), W = rw * f, o = a * 31 + b * 7 + v * 53 + 5, lit = 1 + (rnd(o) - .5) * .2; return piece(W, rh, px, (x, y) => {
    const e0 = (fbm(x * 5 + o, y * 5) - .5) * wobble * 2, ex = Math.min(x, W - x) - gap / 2 + e0, ey = Math.min(y, rh - y) - gap / 2 + e0, rd = ex < round && ey < round ? round - Math.hypot(round - ex, round - ey) : Math.min(ex, ey), e = ss(0, .05, rd), n = fbm(x * 3 + o, y * 3), m = fbm(x * 11, y * 11 + o), pit = vn(x * 24 + o, y * 24) > .84 ? 1 : 0, k = lit * mix(.80, 1.16, n) * mix(.93, 1.07, m) * mix(.62, 1, e) * (pit ? .86 : 1), hue = (vn(x * 1.6 + o, y * 1.6) - .5) * .10;
    const up = dome ? Math.sqrt(Math.max(0, Math.min(1, rd / (rh * .42)))) : e; return [c[0] * k * (1 + hue), c[1] * k, c[2] * k * (1 - hue), .15 + up * .62 + m * .12 + n * .08 - pit * .06, rough + (n - .5) * .3 + (1 - e) * .15, ss(-.006, .008, rd)];
  }); })));
  for (let y = 0, j = 0; y < h; y += rh, j++) for (let x = -(j % 2) * rw * .5 - rnd(j * 9) * .3, i = 0; x < w; i++) { const q = j * 71 + i * 13, a = pool[Math.floor(rnd(q) * 4)], p = a[Math.floor(rnd(q * 3 + 1) * a.length)]; lay(S, p, x, y, { fx: rnd(q * 5) > .5 ? 1 : -1, fy: rnd(q * 7) > .5 ? 1 : -1 }); x += p.w; }
  age(S, .10, .08);
}

// ---------- carpets and grass ----------
/** Loops of yarn in rows; `cut` is a soft pile without rows. It repeats every tile. */
const yarn = (col, px, { n = 30, speck = .2, cut = false, two = col, share = .3 } = {}) => { const c = hex(col), d = hex(two); return piece(1, 1, px, (x, y) => {
  const u = x * n, v = y * n * (cut ? 1 : 1.25), i = Math.floor(u), j = Math.floor(v), m = cut ? 0 : (j % 2) * .5, a = Math.floor(u + m) % n, fx = u + m - Math.floor(u + m) - .5, fy = v - j - .5, r = h2(a + 11, j * 3 + 5), up = 1 - Math.min(1, (fx * fx * 2.4 + fy * fy * 3)), k = (1 + (r - .5) * speck) * mix(.74, 1.08, up), t = h2(a * 5 + 1, j * 7 + 2) < share ? 1 : 0;
  return [mix(c[0], d[0], t) * k, mix(c[1], d[1], t) * k, mix(c[2], d[2], t) * k, .3 + up * .4 + r * .15, .95];
}); };
/** Carpet squares laid quarter-turned, as in offices. */
function squares(S, p, size = .6) { for (let j = 0; j * size < S.h; j++) for (let i = 0; i * size < S.w; i++) { const t = (i + j) % 2; for (const [g, c] of [[S.g, p.a], [S.s, p.b]]) { g.save(); g.translate(i * size, j * size); if (t) { g.translate(size, 0); g.rotate(Math.PI / 2); } g.drawImage(c, 0, 0, size * p.px, size * p.px, 0, 0, size, size); g.restore(); } const l = (rnd(i * 13 + j * 57) - .5) * .05 + (t ? .022 : -.022); S.g.fillStyle = l > 0 ? `rgba(255,255,255,${l})` : `rgba(0,0,0,${-l * 1.6})`; S.g.fillRect(i * size, j * size, size, size); S.g.fillStyle = "rgba(0,0,0,.16)"; S.g.fillRect(i * size, j * size, size, .008); S.g.fillRect(i * size, j * size, .008, size); } age(S, .07, .03); }
/** Blades of grass, thousands of them, drawn over a bit of ground that repeats every two tiles. */
function grass(S, a, b, stripe, flowers) {
  const c = hex(a), d = hex(b), p = piece(2, 2, S.px, () => [c[0] * .62, c[1] * .62, c[2] * .62, .1, .95]), g = p.a.getContext("2d"), s = p.b.getContext("2d"); for (const q of [g, s]) { q.scale(p.px, p.px); q.lineCap = "round"; }
  for (let i = 0; i < 5200; i++) { const x = rnd(i * 3 + 1) * 2, y = rnd(i * 7 + 2) * 2, l = .05 + rnd(i * 5) * .07, t = (rnd(i * 9) - .5) * .09, up = i / 5200, k = mix(.62, 1.12, up) * mix(.86, 1.14, rnd(i * 11)), e = rnd(i * 13), dry = rnd(i * 17) > .93 ? 26 : 0; g.strokeStyle = `rgb(${mix(c[0], d[0], e) * k + dry},${mix(c[1], d[1], e) * k + dry * .6},${mix(c[2], d[2], e) * k})`; s.strokeStyle = surf(.2 + up * .65, .85); g.lineWidth = s.lineWidth = .009 + rnd(i) * .008; for (const ox of [-2, 0, 2]) for (const oy of [-2, 0, 2]) { const X = x + ox, Y = y + oy; if (X < -.2 || X > 2.2 || Y < -.2 || Y > 2.2) continue; for (const q of [g, s]) { q.beginPath(); q.moveTo(X, Y); q.quadraticCurveTo(X + t * .3, Y - l * .6, X + t, Y - l); q.stroke(); } } }
  cover(S, p); if (stripe) for (let y = 0, j = 0; y < S.h; y += stripe, j++) { S.g.fillStyle = j % 2 ? "rgba(255,255,220,.05)" : "rgba(0,30,5,.10)"; S.g.fillRect(0, y, S.w, stripe); } age(S, .12, .02, .8);
  if (flowers) for (let i = 0; i < S.w * S.h * 1.6; i++) { const x = rnd(i * 13) * S.w, y = rnd(i * 17) * S.h, c = rnd(i) > .55 ? "#f6f4ea" : "#ecc944", r = .8 + rnd(i * 3) * .5, g = S.g; g.fillStyle = "rgba(20,40,10,.25)"; g.beginPath(); g.arc(x + .01, y + .014, .034 * r, 0, 7); g.fill(); g.fillStyle = c; for (let k = 0; k < 7; k++) { g.beginPath(); g.ellipse(x + Math.cos(k * .898) * .02 * r, y + Math.sin(k * .898) * .02 * r, .014 * r, .007 * r, k * .898, 0, 7); g.fill(); } g.fillStyle = "#d9962f"; g.beginPath(); g.arc(x, y, .010 * r, 0, 7); g.fill(); }
}
function starAt(g, x, y, r, c) { g.fillStyle = c; g.beginPath(); for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2, q = i % 2 ? r * .32 : r; g.lineTo(x + Math.sin(a) * q, y + Math.cos(a) * q); } g.closePath(); g.fill(); }

const FINE = { wood: 1, woodDown: 2, pile: 3, stone: 4, plain: 0 }, CHECK = (a, b) => (i, j) => ((i + j) % 2 ? a : b);
// name: [how it is laid, what is added close up, how clearly the windows are mirrored]
const FLOOR = {
  wood: [(S) => planks(S, ["#c2a078", "#b8946a", "#c9aa84", "#b08c62"]), "wood", 1],
  tiles: [(S) => tiles(S, .5, CHECK("#e2ded4", "#d3cdc1"), "#a9a398", glazed(.26)), "plain", 1],
  carpet: [(S) => squares(S, yarn("#5f7585", S.px, { two: "#74899a" })), "pile", 0],
  concrete: [(S) => tiles(S, 2, () => "#adaba4", "#6f6d68", poured, { gw: .012, edge: .012, round: .004, tone: .07, n: 6 }), "stone", .6],
  turf: [(S) => grass(S, "#4b8f4c", "#6aa653", 1), "pile", 0],
  carpetLight: [(S) => squares(S, yarn("#cfc5bd", S.px, { two: "#beb2a9", speck: .16 })), "pile", 0],
  marble: [(S) => tiles(S, 1, CHECK("#efeae3", "#e4dcd3"), "#bdb3aa", veined(.13), { gw: .008, edge: .008, round: .004, vein: "#8d8580" }), "plain", 1.3],
  stone: [(S) => stones(S, ["#625d69", "#6e6974", "#595463"], "#2e2a35"), "stone", .35],
  darkwood: [(S) => planks(S, ["#4f382b", "#432e22", "#5a4132"], { rough: .36, seam: .6, ring: .22 }), "wood", 1],
  redcarpet: [(S) => { cover(S, yarn("#64212a", S.px, { n: 34, cut: true, two: "#571a23", speck: .24 })); S.g.fillStyle = "rgba(196,142,92,.20)"; for (let j = 0; j * .5 < S.h; j++) for (let i = 0; i * .5 < S.w; i++) { const x = (i + (j % 2) * .5) * .5, y = j * .5; for (let k = 0; k < 4; k++) { S.g.beginPath(); S.g.ellipse(x + Math.cos(k * 1.571) * .035, y + Math.sin(k * 1.571) * .035, .032, .012, k * 1.571, 0, 7); S.g.fill(); } } age(S, .13, .02); }, "pile", 0],
  cobble: [(S) => stones(S, ["#5f5a67", "#6a6570", "#54505c", "#625a58"], "#2b2831", { rw: .5, rh: .38, round: .13, dome: 1, gap: .03 }), "stone", .3],
  studioCarpet: [(S) => squares(S, yarn("#34364a", S.px, { two: "#41445e" })), "pile", 0],
  darkTiles: [(S) => tiles(S, 1, () => "#3a3a43", "#1c1c21", (x, y, o) => { const l = veined(.24, .16)(x, y, o); return [l[0] * mix(.9, 1.1, vn(x * 40, y * 40 + o)), l[1], l[2], l[3]]; }, { gw: .01, vein: "#8a8a96" }), "plain", 1.2],
  sand: [(S) => { const c = hex("#dcc79c"), p = piece(S.w, S.h, S.px * .5, (x, y) => { const b = fbm(x * .7, y * .7), r = Math.sin((y + (fbm(x * .9, y * .5) - .5) * 1.5) * 24) * .5 + .5, n = h2(Math.floor(x * 97), Math.floor(y * 97)), k = mix(.88, 1.06, r * .55 + b * .45) * mix(.95, 1.05, n); return [c[0] * k, c[1] * k, c[2] * k * mix(.97, 1.03, b), .25 + r * .4 + b * .25, .95]; }); lay(S, p, 0, 0); for (let i = 0; i < S.w * S.h * 2; i++) { S.g.fillStyle = rnd(i * 5) > .5 ? "rgba(120,92,58,.5)" : "rgba(255,250,236,.7)"; S.g.beginPath(); S.g.ellipse(rnd(i * 3) * S.w, rnd(i * 7) * S.h, .008 + rnd(i) * .012, .007, rnd(i * 9) * 3, 0, 7); S.g.fill(); } }, "pile", 0],
  checker: [(S) => tiles(S, .5, CHECK("#2c2c33", "#e6e2d9"), "#77757a", veined(.15, .22), { gw: .008, edge: .01, round: .004, vein: "#8c8a8c" }), "plain", 1.2],
  clouds: [(S) => { cover(S, yarn("#c6c1e2", S.px, { n: 30, cut: true, two: "#bcb6dc", speck: .12 })); const g = S.g; for (let i = 0; i < 24; i++) { const x = rnd(i * 3) * S.w, y = rnd(i * 7) * S.h, s = .4 + rnd(i) * .55; for (let k = 0; k < 9; k++) { const cx = x + (k - 4) * s * .22, cy = y - Math.sin(k / 8 * Math.PI) * s * .22, r = s * (.2 + .17 * Math.sin(k / 8 * Math.PI)), q = g.createRadialGradient(cx, cy - r * .3, 0, cx, cy, r * 1.5); q.addColorStop(0, "rgba(255,253,255,.42)"); q.addColorStop(.6, "rgba(250,246,255,.2)"); q.addColorStop(1, "rgba(250,246,255,0)"); g.fillStyle = q; g.fillRect(cx - r * 2, cy - r * 2, r * 4, r * 4); } } age(S, .05, .02); }, "pile", 0],
  dreamwood: [(S) => planks(S, ["#625389", "#584a7c", "#6b5b92"], { rough: .34, seam: .5, ring: .16 }), "wood", 1],
  starCarpet: [(S) => { cover(S, yarn("#2a2459", S.px, { two: "#231e4d", cut: true, n: 32 })); for (let i = 0; i < S.w * S.h * 5; i++) { const x = rnd(i * 13) * S.w, y = rnd(i * 57) * S.h; if (rnd(i * 3) > .72) starAt(S.g, x, y, .04 + rnd(i * 5) * .05, "rgba(238,222,170,.85)"); else { S.g.fillStyle = "rgba(238,226,190,.5)"; S.g.beginPath(); S.g.arc(x, y, .009 + rnd(i) * .008, 0, 7); S.g.fill(); } } age(S, .08, .02); }, "pile", 0],
  nightTiles: [(S) => tiles(S, 1, CHECK("#352d5e", "#2f2855"), "#1a1636", veined(.2, .3), { gw: .01, vein: "#8d80c4" }), "plain", 1.2],
  terracottaTiles: [(S) => tiles(S, 1, (i, j, s) => ["#bd7e5d", "#b37355", "#c68c69", "#b97d61"][Math.floor(rnd(s) * 4)], "#cdbd9c", baked, { gw: .05, edge: .035, round: .035, tone: .12 }), "stone", .4],
  dairyPlanks: [(S) => planks(S, ["#d0a75c", "#c79c50", "#d8b46e"], { size: .3, len: [1.8, 3.2], down: true, rough: .46 }), "woodDown", .8],
  strawMatting: [(S) => { const c = hex("#cbb275"); cover(S, piece(1, 1, S.px, (x, y) => { const i = Math.floor(x * 4), j = Math.floor(y * 4), t = (i + j) % 2, u = t ? y * 4 - j : x * 4 - i, v = t ? x * 4 - i : y * 4 - j, n = 6, a = Math.floor(u * n), f = u * n - a - .5, r = h2(a + i * 7 + 3, j * 11 + 5), up = Math.sqrt(Math.max(0, 1 - f * f * 3.6)) * mix(.55, 1, Math.sin(v * Math.PI)), k = mix(.55, 1.1, up) * mix(.84, 1.14, r) * mix(.94, 1.06, h2(Math.floor(v * 24), a + i * 5)); return [c[0] * k, c[1] * k, c[2] * k * mix(.9, 1.05, r), .15 + up * .6, .82]; })); age(S, .10, .04); }, "pile", 0],
  pastureGrass: [(S) => grass(S, "#7ea04f", "#a3bd66", 0, true), "pile", 0],
  cellarFlagstone: [(S) => stones(S, ["#9a9484", "#8f897a", "#a59f8e", "#948a78"], "#5b564c", { rw: 1.2, rh: .75, rough: .62 }), "stone", .5],
};

/** The surface canvas as a normal map (x, y in red and green, the roughness in blue: z follows from the other two). */
function relief(cv, k) {
  const w = cv.width, h = cv.height, g = cv.getContext("2d", { willReadFrequently: true }), d = g.getImageData(0, 0, w, h), a = d.data, H = new Uint8Array(w * h); for (let i = 0; i < H.length; i++) H[i] = a[i * 4];
  k /= 255; for (let y = 0, i = 0; y < h; y++) for (let x = 0; x < w; x++, i++) { const dx = (H[x ? i - 1 : i] - H[x < w - 1 ? i + 1 : i]) * k, dy = (H[y < h - 1 ? i + w : i] - H[y ? i - w : i]) * k, q = 127 / Math.sqrt(dx * dx + dy * dy + 1), j = i * 4; a[j + 2] = a[j + 1]; a[j] = 128 + dx * q; a[j + 1] = 128 + dy * q; a[j + 3] = 255; }
  g.putImageData(d, 0, 0); return cv;
}
const HEAD = `#include <common>
varying vec3 vW; uniform vec2 uSize; uniform vec3 uPane; uniform float uShine; vec4 kS; vec3 kN;
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }`;
const MAP = `#include <map_fragment>
  kS = texture2D(normalMap, vNormalMapUv); kN = vec3(kS.xy * 2. - 1., 0.); float kR = 0.;
  { vec2 g = vMapUv * uSize; float near = 1. - clamp(length(fwidth(g)) * 150., 0., 1.); if (near > 0.) {
  #if FINE == 1 || FINE == 2
    #if FINE == 2
      g = g.yx;
    #endif
    float f = vn(g * vec2(7., 210.)), p = smoothstep(.62, .85, vn(g * vec2(19., 380.))); diffuseColor.rgb *= 1. + near * ((f - .5) * .11 - p * .16); kR = near * p * .2;
  #elif FINE == 3
    float f = vn(g * 230.), q = vn(g * 110. + 5.); diffuseColor.rgb *= 1. + near * ((f - .5) * .34 + (q - .5) * .2); kN.xy += near * (vec2(vn(g * 190.), vn(g * 190. + 31.)) - .5) * .5;
  #elif FINE == 4
    float f = vn(g * 260.), q = vn(g * 90.); diffuseColor.rgb *= 1. + near * ((f - .5) * .16 + (q - .5) * .10); kN.xy += near * (vec2(vn(g * 150.), vn(g * 150. + 31.)) - .5) * .22;
  #endif
  } }`;
const NORMAL = "{ kN.xy *= normalScale; kN.z = sqrt(max(.05, 1. - dot(kN.xy, kN.xy))); normal = normalize(tbn * kN); }";
/** The windows of the back wall in the polish: the mirrored ray is followed to the wall; the rougher the floor and the longer the way, the softer. */
const SHINE = `if (uShine > 0. && cameraPosition.z > 2.) {
    vec3 n = normalize(vec3(kN.x * .35, 1., -kN.y * .35)), v = normalize(vW - cameraPosition), r = reflect(v, n);
    if (r.z < -.02) { float t = (2. - vW.z) / r.z, b = .03 + roughnessFactor * roughnessFactor * t * 1.1; vec2 q = (vW + r * t).xy; float x = 0.;
      ${WINDOWS.map(([a, b]) => `x += smoothstep(${a.toFixed(2)} - b, ${a.toFixed(2)} + b, q.x) * smoothstep(${b.toFixed(2)} + b, ${b.toFixed(2)} - b, q.x);`).join("\n      ")}
      float fr = .04 + .96 * pow(1. - max(dot(-v, n), 0.), 5.); outgoingLight += uPane * uShine * fr * x * smoothstep(${WIN_Y[0].toFixed(2)} - b, ${WIN_Y[0].toFixed(2)} + b, q.y) * smoothstep(${WIN_Y[1].toFixed(2)} + b, ${WIN_Y[1].toFixed(2)} - b, q.y) * (1. - roughnessFactor * .8); }
    ${WINDOWS.map(([a, b]) => `{ vec3 w = vec3(${((a + b) / 2).toFixed(2)}, ${((WIN_Y[0] + WIN_Y[1]) / 2).toFixed(2)}, 2.) - vW; float q = dot(w, w); outgoingLight += diffuseColor.rgb * uPane * ${(.45 * (b - a) * (WIN_Y[1] - WIN_Y[0]) / Math.PI).toFixed(3)} * w.y * max(-w.z, 0.) / (q * q); }`).join("\n    ")} } // and their daylight, fading into the room
  #include <opaque_fragment>`;
function surface(S, o) {
  const t = new T.CanvasTexture(S.a), n = new T.CanvasTexture(relief(S.b, o.relief ?? 1.1)); t.colorSpace = T.SRGBColorSpace; t.anisotropy = n.anisotropy = 8;
  const m = new T.MeshStandardMaterial({ map: t, normalMap: n, roughness: 1, metalness: 0 }), size = new T.Vector2(S.w, S.h); m.defines.FINE = FINE[o.fine] || 0;
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uSize: { value: size }, uPane: pane, uShine: { value: o.shine || 0 } }); s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vW;").replace("#include <begin_vertex>", "#include <begin_vertex>\n vW = (modelMatrix * vec4(position, 1.)).xyz;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", HEAD).replace("#include <map_fragment>", MAP).replace("#include <roughnessmap_fragment>", "float roughnessFactor = clamp(kS.b + kR, .05, 1.);").replace("#include <normal_fragment_maps>", NORMAL).replace("#include <opaque_fragment>", SHINE);
  };
  m.customProgramCacheKey = () => "po-floor-1"; return m;
}
/** `open`: the room has the windows, so its floor mirrors them. */
export function floorMaterial(name, w, h, open = false, px = PX) { const [draw, fine, shine] = FLOOR[name] || FLOOR.concrete, S = sheet(w, h, px); draw(S); return surface(S, { fine, shine: open ? shine : 0, relief: fine === "pile" ? 1.3 : 1.1 }); }

// ---------- rugs (5 x 5 tiles) ----------
const circle = (g, x, y, r, c) => { g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); };
const rhomb = (g, x, y, r, c) => { g.fillStyle = c; g.beginPath(); g.moveTo(x, y - r); g.lineTo(x + r, y); g.lineTo(x, y + r); g.lineTo(x - r, y); g.fill(); };
const RUG = {
  lounge(g) {
    g.fillStyle = "#5d3f55"; g.fillRect(0, 0, 5, 5); g.fillStyle = "#cdb9ac"; g.fillRect(.40, .40, 4.2, 4.2); g.fillStyle = "#7f5570"; g.fillRect(.46, .46, 4.08, 4.08); for (let i = 0; i < 27; i++) for (const s of [0, 1]) { const p = .545 + i * .1504; rhomb(g, p, s ? 4.37 : .63, .05, "#cdb9ac"); rhomb(g, s ? 4.37 : .63, p, .05, "#cdb9ac"); }
    g.fillStyle = "#cdb9ac"; g.fillRect(.76, .76, 3.48, 3.48); g.fillStyle = "#875c77"; g.fillRect(.80, .80, 3.4, 3.4); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const x = 1.225 + i * .85, y = 1.225 + j * .85; rhomb(g, x, y, .36, "#cdb9ac"); rhomb(g, x, y, .325, "#5d3f55"); rhomb(g, x, y, .21, "#a87a72"); rhomb(g, x, y, .10, "#dccbbd"); } for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) rhomb(g, .8 + i * .85, .8 + j * .85, i % 4 && j % 4 ? .07 : 0, "#cdb9ac");
  },
  pitch(g) { g.fillStyle = "#4a8f55"; g.fillRect(0, 0, 5, 5); for (let i = 0; i < 6; i++) if (i % 2) { g.fillStyle = "#40834b"; g.fillRect(.2, .2 + i * 4.6 / 6, 4.6, 4.6 / 6); } g.strokeStyle = "#e9ebe0"; g.lineWidth = .055; g.strokeRect(.36, .36, 4.28, 4.28); g.beginPath(); g.moveTo(.36, 2.5); g.lineTo(4.64, 2.5); g.stroke(); g.beginPath(); g.arc(2.5, 2.5, .55, 0, 7); g.stroke(); circle(g, 2.5, 2.5, .06, "#e9ebe0"); for (const y of [.36, 3.89]) g.strokeRect(1.5, y, 2, .75); for (const y of [.36, 4.34]) g.strokeRect(2, y, 1, .3); for (const [x, y, a] of [[.36, .36, 0], [4.64, .36, 1], [4.64, 4.64, 2], [.36, 4.64, 3]]) { g.beginPath(); g.arc(x, y, .16, a * Math.PI / 2, (a + 1) * Math.PI / 2); g.stroke(); } },
  round(g) { g.fillStyle = "#cfa3b2"; g.fillRect(0, 0, 5, 5); circle(g, 2.5, 2.5, 2.0, "#ead6da"); g.strokeStyle = "#cfa3b2"; g.lineWidth = .05; for (const r of [1.6, 1.2]) { g.beginPath(); g.arc(2.5, 2.5, r, 0, 7); g.stroke(); } for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2; circle(g, 2.5 + Math.cos(a) * 1.8, 2.5 + Math.sin(a) * 1.8, .045, "#c08fa1"); } for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; g.fillStyle = i % 2 ? "#dcb5c1" : "#d5a9b7"; g.beginPath(); g.ellipse(2.5 + Math.cos(a) * .6, 2.5 + Math.sin(a) * .6, .36, .13, a, 0, 7); g.fill(); } circle(g, 2.5, 2.5, .2, "#b97f94"); },
  gothic(g) { const o = "#b8934a"; g.fillStyle = "#2f1a21"; g.fillRect(0, 0, 5, 5); g.fillStyle = "#561f27"; g.fillRect(.45, .45, 4.1, 4.1); g.strokeStyle = o; g.lineWidth = .045; g.setLineDash([.17, .12]); g.strokeRect(.56, .56, 3.88, 3.88); g.setLineDash([]); g.lineWidth = .022; g.strokeRect(.45, .45, 4.1, 4.1); g.strokeRect(.72, .72, 3.56, 3.56); g.fillStyle = "#2f1a21"; g.beginPath(); for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2, r = i % 2 ? .75 : 1.15; g.lineTo(2.5 + Math.cos(a) * r, 2.5 + Math.sin(a) * r); } g.closePath(); g.fill(); g.strokeStyle = o; g.stroke(); g.fillStyle = o; g.fillRect(2.45, 1.95, .10, 1.1); g.fillRect(1.95, 2.45, 1.1, .10); for (const [x, y] of [[2.5, 1.95], [2.5, 3.05], [1.95, 2.5], [3.05, 2.5]]) rhomb(g, x, y, .11, o); for (const [x, y] of [[1.1, 1.1], [3.9, 1.1], [1.1, 3.9], [3.9, 3.9]]) starAt(g, x, y, .28, o); },
  compass(g) { const b = "#3c6a80"; g.fillStyle = b; g.fillRect(0, 0, 5, 5); circle(g, 2.5, 2.5, 2.05, "#e6dec9"); g.strokeStyle = b; g.lineWidth = .1; g.beginPath(); g.arc(2.5, 2.5, 1.8, 0, 7); g.stroke(); for (let i = 0; i < 32; i++) { const a = i / 32 * Math.PI * 2; g.lineWidth = i % 4 ? .015 : .04; g.beginPath(); g.moveTo(2.5 + Math.cos(a) * 1.7, 2.5 + Math.sin(a) * 1.7); g.lineTo(2.5 + Math.cos(a) * 1.58, 2.5 + Math.sin(a) * 1.58); g.stroke(); } const ray = (a, L, c1, c2, w) => { const p = (r, q) => [2.5 + Math.sin(q) * r, 2.5 - Math.cos(q) * r]; for (const [s, c] of [[-1, c1], [1, c2]]) { g.fillStyle = c; g.beginPath(); g.moveTo(2.5, 2.5); g.lineTo(...p(w, a + s * .785)); g.lineTo(...p(L, a)); g.fill(); } }; for (let i = 0; i < 4; i++) ray(Math.PI / 4 + i * Math.PI / 2, 1.05, "#bba980", "#a29068", .22); for (let i = 0; i < 4; i++) ray(i * Math.PI / 2, 1.5, i ? "#304967" : "#c25a4a", i ? "#22354d" : "#9d4236", .26); circle(g, 2.5, 2.5, .09, "#e6dec9"); },
  vinyl(g) { g.fillStyle = "#1c1c20"; g.fillRect(0, 0, 5, 5); for (let r = .95; r < 2.15; r += .055) { g.strokeStyle = r % .22 < .055 ? "#3a3a42" : "#28282e"; g.lineWidth = .02; g.beginPath(); g.arc(2.5, 2.5, r, 0, 7); g.stroke(); } const q = g.createConicGradient(.4, 2.5, 2.5); for (const [a, b] of [[0, .10], [.12, 0], [.5, .10], [.62, 0], [1, .10]]) q.addColorStop(a, `rgba(255,255,255,${b})`); g.fillStyle = q; g.beginPath(); g.arc(2.5, 2.5, 2.15, 0, 7); g.fill(); circle(g, 2.5, 2.5, .82, "#a8262b"); circle(g, 2.5, 2.5, .72, "#c23136"); g.fillStyle = "#eee9e0"; g.beginPath(); g.moveTo(2.32, 2.22); g.lineTo(2.82, 2.5); g.lineTo(2.32, 2.78); g.fill(); circle(g, 2.5, 2.5, .06, "#1c1c20"); },
  moon(g) { g.fillStyle = "#43367c"; g.fillRect(0, 0, 5, 5); circle(g, 2.5, 2.5, 2.05, "#231d50"); for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2; circle(g, 2.5 + Math.cos(a) * 2.11, 2.5 + Math.sin(a) * 2.11, .03, "#dcc088"); } g.save(); g.translate(2.35, 2.5); g.rotate(-.5); g.scale(1, -1); g.fillStyle = "#e0b95c"; g.beginPath(); crescent(1.25).forEach(([x, y]) => g.lineTo(x, y)); g.fill(); g.restore(); for (let i = 0; i < 22; i++) { const a = rnd(i) * 6.28, r = rnd(i * 3) * 1.85; if (i % 3) starAt(g, 2.5 + Math.cos(a) * r, 2.5 + Math.sin(a) * r, .05 + rnd(i * 5) * .1, "#ece0b6"); } },
  cheese(g) { g.fillStyle = "#a8642c"; g.fillRect(0, 0, 5, 5); circle(g, 2.5, 2.5, 2.1, "#c67f3b"); for (let i = 0; i < 36; i++) { const a = i / 36 * Math.PI * 2; circle(g, 2.5 + Math.cos(a) * 2.0, 2.5 + Math.sin(a) * 2.0, .03, "#efe7d2"); } circle(g, 2.5, 2.5, 1.9, "#dcb04a"); circle(g, 2.5, 2.5, 1.5, "#e2bd61"); g.fillStyle = "#efe2b6"; g.beginPath(); g.moveTo(2.5, 2.5); g.arc(2.5, 2.5, 1.9, .1, .75); g.fill(); g.strokeStyle = "#bf9034"; g.lineWidth = .04; g.stroke(); for (let i = 0; i < 16; i++) { const a = 1 + rnd(i) * 5.1, r = .6 + rnd(i * 3) * 1.15; const x = 2.5 + Math.cos(a) * r, y = 2.5 + Math.sin(a) * r, s = .06 + rnd(i * 7) * .11; circle(g, x, y, s, "#b98a30"); circle(g, x + s * .15, y + s * .18, s * .8, "#cc9f42"); } circle(g, 2.5, 2.5, .38, "#96292b"); circle(g, 2.5, 2.5, .3, "#ab3534"); g.strokeStyle = "#efe7d2"; g.lineWidth = .02; g.beginPath(); g.arc(2.5, 2.5, .24, 0, 7); g.stroke(); },
};
/** The edge of a rug around its middle: a square with round corners, a disc, or (round) a scalloped disc. */
const square = (a) => { const p = [], c = .05; for (let q = 0; q < 4; q++) for (let i = 0; i <= 4; i++) { const t = (q + i / 4) * Math.PI / 2, sx = q === 0 || q === 3 ? 1 : -1, sz = q < 2 ? 1 : -1; p.push([sx * (a - c) + Math.cos(t) * c, sz * (a - c) + Math.sin(t) * c]); } return p; };
const disc = (R, lobes = 0) => Array.from({ length: lobes ? 240 : 96 }, (_, i, l) => { const a = i / (lobes ? 240 : 96) * Math.PI * 2, r = R + (lobes ? Math.abs(Math.sin(a * lobes / 2)) * .09 : 0); return [Math.cos(a) * r, Math.sin(a) * r]; });
const EDGE = { lounge: () => square(2.25), pitch: () => square(2.3), gothic: () => square(2.25), round: () => disc(2.2, 40), compass: () => disc(2.2) }, TASSEL = { lounge: "#cdb9ac", gothic: "#a88645" };
export function rug(look) {
  look = RUG[look] ? look : "lounge"; const px = 200, S = sheet(5, 5, px), g = S.g; RUG[look](g);
  // the pile: tufts over the drawing, the drawing itself carved a little, stripes from the loom
  const tuft = piece(1, 1, px, (x, y) => { const n = 62, i = Math.floor(x * n), j = Math.floor(y * n), fx = x * n - i - .5, fy = y * n - j - .5, r = h2(i, j), up = 1 - Math.min(1, (fx * fx + fy * fy) * 2.6), v = up * .5 + r * .5; return [v > .5 ? 255 : 0, v > .5 ? 250 : 0, v > .5 ? 240 : 0, .3 + up * .3 + r * .25, .97, 1]; });
  cover({ g: S.s, s: S.s, w: 5, h: 5 }, { ...tuft, a: tuft.b }); g.globalAlpha = .13; cover({ g, s: g, w: 5, h: 5 }, { ...tuft, b: canvas(1, 1) }); g.globalAlpha = 1; for (let i = 0; i < 90; i++) { g.fillStyle = rnd(i) > .5 ? "rgba(255,250,240,.035)" : "rgba(0,0,0,.05)"; g.fillRect(0, rnd(i * 3) * 5, 5, .01 + rnd(i * 7) * .05); } age(S, .10, .02, .8, 4);
  const e = (EDGE[look] || (() => disc(2.22)))(), n = e.length, H = .018, P = [], N = [], U = [], I = [], ring = (k, y, up) => { e.forEach(([x, z]) => { const l = Math.hypot(x, z); P.push(x * k, y, z * k); N.push(x / l * (1 - up), Math.max(up, .15), z / l * (1 - up)); U.push(.5 + x * k * .995 / 5, .5 - z * k * .995 / 5); }); };
  ring(1, 0, 0); ring(1, H * .55, .25); ring(.993, H, .8); ring(.985, H, 1); P.push(0, H, 0); N.push(0, 1, 0); U.push(.5, .5);
  for (let r = 0; r < 3; r++) for (let i = 0; i < n; i++) { const a = r * n + i, b = r * n + (i + 1) % n; I.push(a, a + n, b, b, a + n, b + n); } for (let i = 0; i < n; i++) I.push(3 * n + i, 4 * n, 3 * n + (i + 1) % n);
  const geo = new T.BufferGeometry(); geo.setAttribute("position", new T.Float32BufferAttribute(P, 3)); geo.setAttribute("normal", new T.Float32BufferAttribute(N, 3)); geo.setAttribute("uv", new T.Float32BufferAttribute(U, 2)); geo.setIndex(I);
  const m = new T.Mesh(geo, surface(S, { fine: "pile", relief: 1.6 })), grp = new T.Group(); m.position.set(2.5, 0, 2.5); m.receiveShadow = true; grp.add(m);
  if (TASSEL[look]) { // knotted ends, none quite like the next
    const k = new Kit(), pts = [[.004, 0], [.017, .006], [.011, .045], [.013, .056], [.007, .068], [.008, .1]]; for (let i = 0; i < 62; i++) for (const s of [0, 1]) k.lathe(pts, 2.5 + (i - 30.5) * .0725, .009, s ? 4.745 : .255, TASSEL[look], "cloth", { n: 5, rx: s ? Math.PI / 2 : -Math.PI / 2, ry: (rnd(i * 3 + s) - .5) * .3, sz: .55 }); grp.add(...k.finish().children);
  }
  return grp;
}
