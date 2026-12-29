// Floors and rugs: drawn once on a canvas (many pixels per tile) and laid out as a texture. Same names and colours as in web/office.js.
import * as T from "../vendor/three.js";
import { rnd } from "./furniture.js";
import { crescent } from "./themes.js";
const PX = Math.min(120, 96 * Math.max(1, (window.devicePixelRatio || 1) / 1.5));
const shadeC = (c, k) => { const q = new T.Color(c), h = {}; q.getHSL(h, T.SRGBColorSpace); q.setHSL(h.h, h.s, Math.max(0, Math.min(1, h.l + k)), T.SRGBColorSpace); return "#" + q.getHexString(T.SRGBColorSpace); };

function noise(g, w, h, a, n = 2400) { for (let i = 0; i < n * w * h / 40; i++) { g.fillStyle = `rgba(${rnd(i) > .5 ? "255,255,255" : "0,0,0"},${a * rnd(i * 3 + 1)})`; const s = .012 + rnd(i * 5) * .03; g.fillRect(rnd(i * 7 + 2) * w, rnd(i * 11 + 3) * h, s, s); } }
function planks(g, w, h, [a, b], seam, { size = .24, len = 2.6, down = false } = {}) {
  g.save(); if (down) { g.transform(0, 1, 1, 0, 0, 0); [w, h] = [h, w]; }
  let i = 0; g.fillStyle = a; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += size, i++) {
    for (let x = -((i * 1.37) % len); x < w; x += len) {
      const s = i * 31 + Math.round(x * 7), base = shadeC(rnd(s) > .5 ? a : b, (rnd(s * 3) - .5) * .045); g.fillStyle = base; g.fillRect(x, y, len, size);
      g.save(); g.beginPath(); g.rect(x, y, len, size); g.clip();
      for (let j = 0; j < 7; j++) { const yy = y + rnd(s + j) * size, amp = .014 * rnd(s + j * 7), dark = rnd(s + j * 5) > .35; g.strokeStyle = dark ? "rgba(60,30,10,.10)" : "rgba(255,255,255,.08)"; g.lineWidth = .004 + rnd(s + j * 9) * .009; g.beginPath(); for (let k = 0; k <= 8; k++) g.lineTo(x + k * len / 8, yy + Math.sin(k * 1.3 + s + j) * amp); g.stroke(); }
      if (rnd(s * 9) > .8) { const kx = x + len * (.2 + rnd(s * 4) * .6), ky = y + size * .5; for (let r = .032; r > 0; r -= .009) { g.strokeStyle = "rgba(60,30,10,.16)"; g.lineWidth = .005; g.beginPath(); g.ellipse(kx, ky, r * 1.8, r, 0, 0, 7); g.stroke(); } }
      g.restore(); g.fillStyle = seam; g.fillRect(x, y, .016, size);
    }
    g.fillStyle = seam; g.fillRect(0, y, w, .010); g.fillStyle = "rgba(255,255,255,.10)"; g.fillRect(0, y + .010, w, .008);
  }
  g.restore();
}
function grid(g, w, h, size, pick, grout, { gw = .02, bevel = .14, vein = 0, spot = 0 } = {}) {
  g.fillStyle = grout; g.fillRect(0, 0, w, h);
  for (let j = 0; j * size < h; j++) for (let i = 0; i * size < w; i++) {
    const s = i * 17 + j * 101, x = i * size + gw / 2, y = j * size + gw / 2, q = size - gw; g.fillStyle = shadeC(pick(i, j, s), (rnd(s) - .5) * .025); g.beginPath(); g.roundRect(x, y, q, q, .02); g.fill();
    g.fillStyle = `rgba(255,255,255,${bevel})`; g.fillRect(x, y, q, .014); g.fillRect(x, y, .014, q); g.fillStyle = "rgba(0,0,0,.08)"; g.fillRect(x, y + q - .014, q, .014);
    if (vein) { g.save(); g.beginPath(); g.rect(x, y, q, q); g.clip(); for (let k = 0; k < 3; k++) { g.strokeStyle = `rgba(120,105,100,${vein * (.4 + rnd(s + k))})`; g.lineWidth = .006 + rnd(s + k) * .012; let vx = x + rnd(s + k * 3) * q, vy = y; g.beginPath(); g.moveTo(vx, vy); for (let t = 0; t < 6; t++) { vx += (rnd(s + k * 7 + t) - .5) * .3; vy += q / 5; g.lineTo(vx, vy); } g.stroke(); } g.restore(); }
    if (spot) for (let k = 0; k < spot; k++) { g.fillStyle = `rgba(0,0,0,${.05 * rnd(s + k)})`; g.beginPath(); g.ellipse(x + rnd(s + k * 3) * q, y + rnd(s + k * 5) * q, .02 + rnd(s + k) * .06, .015 + rnd(s + k * 2) * .04, 0, 0, 7); g.fill(); }
  }
}
function carpet(g, w, h, base, dot, { step = .25, r = .03, star = false } = {}) {
  g.fillStyle = base; g.fillRect(0, 0, w, h); noise(g, w, h, .09, 9000); g.fillStyle = dot;
  for (let j = 0; j * step < h; j++) for (let i = 0; i * step < w; i++) { const x = (i + (j % 2) * .5) * step + step / 2, y = (j + .5) * step; if (star) { const s = i * 13 + j * 57; if (rnd(s) > .93) starAt(g, x, y, .05 + rnd(s * 3) * .05, "#fff3c4"); else if (rnd(s) > .8) { g.fillStyle = "rgba(255,243,196,.6)"; g.beginPath(); g.arc(x, y, .012, 0, 7); g.fill(); } } else { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } }
}
function starAt(g, x, y, r, c) { g.fillStyle = c; g.beginPath(); for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2, q = i % 2 ? r * .32 : r; g.lineTo(x + Math.sin(a) * q, y + Math.cos(a) * q); } g.closePath(); g.fill(); }
function stones(g, w, h, cols, mortar, { rw = 1.5, rh = .75, round = .06 } = {}) {
  g.fillStyle = mortar; g.fillRect(0, 0, w, h); let j = 0;
  for (let y = 0; y < h; y += rh, j++) { let x = -(j % 2) * rw * .5, i = 0; while (x < w) { const s = j * 71 + i * 13, ww = rw * (.75 + rnd(s) * .5); g.fillStyle = shadeC(cols[Math.floor(rnd(s * 3) * cols.length)], (rnd(s * 5) - .5) * .04); g.beginPath(); g.roundRect(x + .02, y + .02, ww - .04, rh - .04, round); g.fill(); g.strokeStyle = "rgba(255,255,255,.10)"; g.lineWidth = .015; g.beginPath(); g.moveTo(x + .06, y + .035); g.lineTo(x + ww - .06, y + .035); g.stroke(); for (let k = 0; k < 5; k++) { g.fillStyle = `rgba(0,0,0,${.09 * rnd(s + k)})`; g.beginPath(); g.ellipse(x + rnd(s + k * 3) * ww, y + .1 + rnd(s + k * 7) * (rh - .2), .05 + rnd(k + s) * .12, .02 + rnd(k * 3 + s) * .05, rnd(s) * 3, 0, 7); g.fill(); } x += ww; i++; } }
}
const grass = (g, w, h, a, b, size, flowers) => {
  for (let i = 0; i * size < w; i++) for (let j = 0; j * size < h; j++) { g.fillStyle = (flowers ? (i + j) % 2 : j % 2) ? a : b; g.fillRect(i * size, j * size, size + .01, size + .01); }
  for (let i = 0; i < w * h * 170; i++) { const x = rnd(i) * w, y = rnd(i * 3 + 1) * h, l = .04 + rnd(i * 5) * .06; g.strokeStyle = rnd(i * 7) > .5 ? "rgba(255,255,180,.16)" : "rgba(0,40,10,.16)"; g.lineWidth = .009; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (rnd(i * 9) - .5) * .04, y - l); g.stroke(); }
  if (flowers) for (let i = 0; i < w * h * 1.4; i++) { const x = rnd(i * 13) * w, y = rnd(i * 17) * h, c = rnd(i) > .6 ? "#ffffff" : "#ffd83d"; g.fillStyle = c; for (let k = 0; k < 5; k++) { g.beginPath(); g.arc(x + Math.cos(k * 1.257) * .022, y + Math.sin(k * 1.257) * .022, .014, 0, 7); g.fill(); } g.fillStyle = "#e8a33c"; g.beginPath(); g.arc(x, y, .012, 0, 7); g.fill(); }
};
const FLOOR = {
  wood: [(g, w, h) => planks(g, w, h, ["#cda77a", "#c1996a"], "#96724a"), .5], tiles: [(g, w, h) => grid(g, w, h, .5, (i, j) => ((i + j) % 2 ? "#e9e5db" : "#d6d1c6"), "#bdb7ab"), .32], carpet: [(g, w, h) => carpet(g, w, h, "#6c8496", "#7c96a5"), .95],
  concrete: [(g, w, h) => { grid(g, w, h, 1, () => "#b9b7b0", "#9f9d96", { bevel: .05, spot: 5 }); noise(g, w, h, .07, 5000); }, .7], turf: [(g, w, h) => grass(g, w, h, "#48a159", "#3f924f", .8), .95], carpetLight: [(g, w, h) => carpet(g, w, h, "#d6cec9", "#c9bfba"), .95],
  marble: [(g, w, h) => grid(g, w, h, 1, (i, j) => ((i + j) % 2 ? "#f3eee8" : "#e8e0d9"), "#cfc5bd", { vein: .22 }), .16], stone: [(g, w, h) => stones(g, w, h, ["#605a6b", "#6a6476", "#575163"], "#3d3847"), .8], darkwood: [(g, w, h) => planks(g, w, h, ["#4d3428", "#412c20"], "#26180f"), .42],
  redcarpet: [(g, w, h) => carpet(g, w, h, "#5c1c24", "#6f2630"), .95], cobble: [(g, w, h) => stones(g, w, h, ["#5e5968", "#67626f", "#54505c"], "#3a3642", { rw: .5, rh: .36, round: .1 }), .85], studioCarpet: [(g, w, h) => carpet(g, w, h, "#32344a", "#3c3f58"), .95], darkTiles: [(g, w, h) => grid(g, w, h, 1, () => "#383842", "#25252c", { bevel: .07 }), .28],
  sand: [(g, w, h) => { g.fillStyle = "#ecdcae"; g.fillRect(0, 0, w, h); for (let i = 0; i < 40; i++) { g.strokeStyle = i % 2 ? "rgba(180,140,70,.13)" : "rgba(255,255,255,.22)"; g.lineWidth = .05; g.beginPath(); for (let x = 0; x <= w + .2; x += .2) g.lineTo(x, (i + .5) * h / 40 + Math.sin(x * 1.4 + i * .9) * .08); g.stroke(); } noise(g, w, h, .13, 9000); }, .95],
  checker: [(g, w, h) => grid(g, w, h, .5, (i, j) => ((i + j) % 2 ? "#26262d" : "#ece9e2"), "#8a8a90", { gw: .01 }), .14],
  clouds: [(g, w, h) => { g.fillStyle = "#d8d4ee"; g.fillRect(0, 0, w, h); for (let i = 0; i < 26; i++) { const x = rnd(i * 3) * w, y = rnd(i * 7) * h, s = .35 + rnd(i) * .5; for (let k = 0; k < 7; k++) { const cx = x + (k - 3) * s * .28, cy = y - Math.sin(k / 6 * Math.PI) * s * .2, r = s * (.18 + .16 * Math.sin(k / 6 * Math.PI)); const q = g.createRadialGradient(cx, cy, 0, cx, cy, r * 1.6); q.addColorStop(0, "rgba(255,255,255,.75)"); q.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = q; g.fillRect(cx - r * 2, cy - r * 2, r * 4, r * 4); } } }, .9],
  dreamwood: [(g, w, h) => planks(g, w, h, ["#61508a", "#574878"], "#3d3158"), .45], starCarpet: [(g, w, h) => carpet(g, w, h, "#262058", "", { star: true, step: .3 }), .95], nightTiles: [(g, w, h) => grid(g, w, h, 1, (i, j) => ((i + j) % 2 ? "#322a5c" : "#2d2652"), "#1e1940", { bevel: .06 }), .25],
  terracottaTiles: [(g, w, h) => grid(g, w, h, 1, (i, j, s) => ["#d08e6c", "#c98663", "#d99c78", "#cf9272"][Math.floor(rnd(s) * 4)], "#ecdcb8", { gw: .06, spot: 6, bevel: .12 }), .55], dairyPlanks: [(g, w, h) => planks(g, w, h, ["#e4bb52", "#dcae42"], "#a87c22", { size: .36, len: 3, down: true }), .45],
  strawMatting: [(g, w, h) => { g.fillStyle = "#d9bf7c"; g.fillRect(0, 0, w, h); const s = .25; for (let i = 0; i * s < w; i++) for (let j = 0; j * s < h; j++) for (let k = 0; k < 5; k++) { g.fillStyle = shadeC((i + j) % 2 ? "#d6bb76" : "#e3cb8e", (rnd(i * 31 + j * 17 + k) - .5) * .1); if ((i + j) % 2) g.fillRect(i * s, j * s + k * s / 5, s, s / 5 - .008); else g.fillRect(i * s + k * s / 5, j * s, s / 5 - .008, s); } }, .95],
  pastureGrass: [(g, w, h) => grass(g, w, h, "#a6c96f", "#9dc168", 1, true), .95], cellarFlagstone: [(g, w, h) => { stones(g, w, h, ["#a19b8c", "#979182", "#aba595"], "#6e695e", { rw: 1.2, rh: .75 }); for (let i = 0; i < 7; i++) { const x = rnd(i * 3) * w, y = rnd(i * 5) * h, q = g.createRadialGradient(x, y, 0, x, y, .5); q.addColorStop(0, "rgba(50,60,70,.22)"); q.addColorStop(1, "rgba(50,60,70,0)"); g.fillStyle = q; g.fillRect(x - .5, y - .5, 1, 1); } }, .8],
};
export function floorCanvas(name, w, h, px = PX) { const cv = document.createElement("canvas"); cv.width = Math.round(w * px); cv.height = Math.round(h * px); const g = cv.getContext("2d"); g.scale(px, px); const [draw, rough] = FLOOR[name] || FLOOR.concrete; draw(g, w, h); return { cv, rough }; }
/** Joints, threads and grain as a relief: a normal map worked out from how light and dark the picture is. */
function relief(cv, k) {
  const w = cv.width >> 1, h = cv.height >> 1, c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d", { willReadFrequently: true }); g.drawImage(cv, 0, 0, w, h); const d = g.getImageData(0, 0, w, h), a = d.data, L = new Float32Array(w * h);
  for (let i = 0; i < L.length; i++) L[i] = (a[i * 4] + a[i * 4 + 1] + a[i * 4 + 2]) / 765;
  for (let y = 0, i = 0; y < h; y++) for (let x = 0; x < w; x++, i++) { const dx = (L[x ? i - 1 : i] - L[x < w - 1 ? i + 1 : i]) * k, dy = (L[y < h - 1 ? i + w : i] - L[y ? i - w : i]) * k, q = 127 / Math.hypot(dx, dy, 1); a[i * 4] = 128 + dx * q; a[i * 4 + 1] = 128 + dy * q; a[i * 4 + 2] = 128 + q; a[i * 4 + 3] = 255; }
  g.putImageData(d, 0, 0); return c;
}
export function floorMaterial(name, w, h, px) {
  const { cv, rough } = floorCanvas(name, w, h, px), t = new T.CanvasTexture(cv), n = new T.CanvasTexture(relief(cv, rough > .9 ? 2.4 : 1.5)); t.colorSpace = T.SRGBColorSpace; t.anisotropy = n.anisotropy = 8;
  return new T.MeshStandardMaterial({ map: t, normalMap: n, roughness: rough, metalness: 0 });
}

// ---------- rugs (5 x 5 tiles) ----------
const circle = (g, x, y, r, c) => { g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); };
const RUG = {
  lounge(g) { g.fillStyle = "#7d4a6b"; g.beginPath(); g.roundRect(.25, .25, 4.5, 4.5, .06); g.fill(); g.fillStyle = "#9a5d85"; g.fillRect(.44, .44, 4.12, 4.12); g.strokeStyle = "#e7c9dd"; g.lineWidth = .035; g.setLineDash([.16, .12]); g.strokeRect(.56, .56, 3.88, 3.88); g.setLineDash([]); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const x = 1.07 + i * .95, y = 1.07 + j * .95; g.fillStyle = "#7d4a6b"; g.beginPath(); g.moveTo(x, y - .27); g.lineTo(x + .27, y); g.lineTo(x, y + .27); g.lineTo(x - .27, y); g.fill(); circle(g, x, y, .07, "#e7c9dd"); } fringe(g, "#e7c9dd"); },
  pitch(g) { g.fillStyle = "#43a058"; g.fillRect(.2, .2, 4.6, 4.6); for (let i = 0; i < 6; i++) if (i % 2) { g.fillStyle = "#3b9350"; g.fillRect(.2, .2 + i * 4.6 / 6, 4.6, 4.6 / 6); } g.strokeStyle = "#fff"; g.lineWidth = .06; g.strokeRect(.3, .3, 4.4, 4.4); g.beginPath(); g.moveTo(.3, 2.5); g.lineTo(4.7, 2.5); g.stroke(); g.beginPath(); g.arc(2.5, 2.5, .55, 0, 7); g.stroke(); circle(g, 2.5, 2.5, .06, "#fff"); for (const y of [.3, 3.95]) g.strokeRect(1.5, y, 2, .75); for (const y of [.3, 4.4]) g.strokeRect(2, y, 1, .3); },
  round(g) { circle(g, 2.5, 2.5, 2.15, "#e3b6c9"); for (let i = 0; i < 40; i++) { const a = i / 40 * Math.PI * 2; circle(g, 2.5 + Math.cos(a) * 2.15, 2.5 + Math.sin(a) * 2.15, .16, "#e3b6c9"); } circle(g, 2.5, 2.5, 1.95, "#f4dbe5"); g.strokeStyle = "#e3b6c9"; g.lineWidth = .05; for (const r of [1.6, 1.2]) { g.beginPath(); g.arc(2.5, 2.5, r, 0, 7); g.stroke(); } for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; g.fillStyle = "#edc5d5"; g.beginPath(); g.ellipse(2.5 + Math.cos(a) * .6, 2.5 + Math.sin(a) * .6, .36, .13, a, 0, 7); g.fill(); } circle(g, 2.5, 2.5, .2, "#d98fae"); },
  gothic(g) { g.fillStyle = "#3a1f28"; g.fillRect(.25, .25, 4.5, 4.5); g.fillStyle = "#5f1f28"; g.fillRect(.45, .45, 4.1, 4.1); g.strokeStyle = "#e9b949"; g.lineWidth = .05; g.setLineDash([.17, .12]); g.strokeRect(.56, .56, 3.88, 3.88); g.setLineDash([]); g.lineWidth = .025; g.strokeRect(.72, .72, 3.56, 3.56); g.fillStyle = "#3a1f28"; g.beginPath(); for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2, r = i % 2 ? .75 : 1.15; g.lineTo(2.5 + Math.cos(a) * r, 2.5 + Math.sin(a) * r); } g.fill(); g.strokeStyle = "#e9b949"; g.stroke(); g.fillStyle = "#e9b949"; g.fillRect(2.44, 1.95, .12, 1.1); g.fillRect(1.95, 2.44, 1.1, .12); for (const [x, y] of [[1.1, 1.1], [3.9, 1.1], [1.1, 3.9], [3.9, 3.9]]) starAt(g, x, y, .28, "#e9b949"); fringe(g, "#e9b949"); },
  compass(g) { circle(g, 2.5, 2.5, 2.2, "#2f6f8f"); circle(g, 2.5, 2.5, 2.05, "#f5efdf"); g.strokeStyle = "#2f6f8f"; g.lineWidth = .1; g.beginPath(); g.arc(2.5, 2.5, 1.8, 0, 7); g.stroke(); for (let i = 0; i < 32; i++) { const a = i / 32 * Math.PI * 2; g.lineWidth = i % 4 ? .015 : .04; g.beginPath(); g.moveTo(2.5 + Math.cos(a) * 1.7, 2.5 + Math.sin(a) * 1.7); g.lineTo(2.5 + Math.cos(a) * 1.58, 2.5 + Math.sin(a) * 1.58); g.stroke(); } const ray = (a, L, c1, c2, w) => { const p = (r, q) => [2.5 + Math.sin(q) * r, 2.5 - Math.cos(q) * r]; for (const [s, c] of [[-1, c1], [1, c2]]) { g.fillStyle = c; g.beginPath(); g.moveTo(2.5, 2.5); g.lineTo(...p(w, a + s * .785)); g.lineTo(...p(L, a)); g.fill(); } }; for (let i = 0; i < 4; i++) ray(Math.PI / 4 + i * Math.PI / 2, 1.05, "#c9b98c", "#b3a06c", .22); for (let i = 0; i < 4; i++) ray(i * Math.PI / 2, 1.5, i ? "#23406a" : "#e8504a", i ? "#16294a" : "#b8322d", .26); circle(g, 2.5, 2.5, .09, "#f5efdf"); },
  vinyl(g) { circle(g, 2.5, 2.5, 2.22, "#17171b"); for (let r = .95; r < 2.15; r += .055) { g.strokeStyle = r % .22 < .055 ? "#2f2f37" : "#222228"; g.lineWidth = .02; g.beginPath(); g.arc(2.5, 2.5, r, 0, 7); g.stroke(); } const q = g.createConicGradient(.4, 2.5, 2.5); for (const [a, b] of [[0, .13], [.12, 0], [.5, .13], [.62, 0], [1, .13]]) q.addColorStop(a, `rgba(255,255,255,${b})`); g.fillStyle = q; g.beginPath(); g.arc(2.5, 2.5, 2.15, 0, 7); g.fill(); circle(g, 2.5, 2.5, .82, "#e8232b"); circle(g, 2.5, 2.5, .72, "#ff2b2b"); g.fillStyle = "#fff"; g.beginPath(); g.moveTo(2.32, 2.22); g.lineTo(2.82, 2.5); g.lineTo(2.32, 2.78); g.fill(); circle(g, 2.5, 2.5, .06, "#17171b"); },
  moon(g) { circle(g, 2.5, 2.5, 2.22, "#3f3180"); circle(g, 2.5, 2.5, 2.05, "#1f1950"); for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2; circle(g, 2.5 + Math.cos(a) * 2.13, 2.5 + Math.sin(a) * 2.13, .03, "#ffd98a"); } g.save(); g.translate(2.35, 2.5); g.rotate(-.5); g.scale(1, -1); g.fillStyle = "#ffcf5c"; g.beginPath(); crescent(1.25).forEach(([x, y]) => g.lineTo(x, y)); g.fill(); g.restore(); for (let i = 0; i < 22; i++) { const a = rnd(i) * 6.28, r = rnd(i * 3) * 1.85; if (i % 3) starAt(g, 2.5 + Math.cos(a) * r, 2.5 + Math.sin(a) * r, .05 + rnd(i * 5) * .1, "#fff3c4"); } },
  cheese(g) { circle(g, 2.5, 2.5, 2.22, "#c4722a"); circle(g, 2.5, 2.5, 2.1, "#e08c3a"); for (let i = 0; i < 36; i++) { const a = i / 36 * Math.PI * 2; circle(g, 2.5 + Math.cos(a) * 2.02, 2.5 + Math.sin(a) * 2.02, .03, "#fbf6e6"); } circle(g, 2.5, 2.5, 1.9, "#f2c545"); circle(g, 2.5, 2.5, 1.5, "#f6d15c"); g.fillStyle = "#fbf0c8"; g.beginPath(); g.moveTo(2.5, 2.5); g.arc(2.5, 2.5, 1.9, .1, .75); g.fill(); g.strokeStyle = "#d9a630"; g.lineWidth = .04; g.stroke(); for (let i = 0; i < 16; i++) { const a = 1 + rnd(i) * 5.1, r = .6 + rnd(i * 3) * 1.15; const x = 2.5 + Math.cos(a) * r, y = 2.5 + Math.sin(a) * r, s = .06 + rnd(i * 7) * .11; circle(g, x, y, s, "#d9a02e"); circle(g, x + s * .15, y + s * .18, s * .8, "#e6b440"); } circle(g, 2.5, 2.5, .38, "#b8262c"); circle(g, 2.5, 2.5, .3, "#cf3338"); g.strokeStyle = "#fbf6e6"; g.lineWidth = .02; g.beginPath(); g.arc(2.5, 2.5, .24, 0, 7); g.stroke(); },
};
function fringe(g, c) { g.strokeStyle = c; g.lineWidth = .018; for (let i = 0; i < 60; i++) for (const s of [0, 1]) { const x = .28 + i * 4.44 / 59, y = s ? 4.75 : .25; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (rnd(i) - .5) * .02, y + (s ? .12 : -.12)); g.stroke(); } }
export function rug(look) {
  const px = 200, cv = document.createElement("canvas"); cv.width = cv.height = 5 * px; const g = cv.getContext("2d"); g.scale(px, px); (RUG[look] || RUG.lounge)(g);
  g.globalCompositeOperation = "source-atop"; noise(g, 5, 5, .1, 16000); // the pile
  const t = new T.CanvasTexture(cv); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8;
  const grp = new T.Group(); // three thin layers give the edge some thickness
  for (let i = 0; i < 3; i++) { const m = new T.Mesh(new T.PlaneGeometry(5, 5), new T.MeshStandardMaterial({ map: t, alphaTest: .5, roughness: 1, color: i < 2 ? 0x999999 : 0xffffff })); m.rotation.x = -Math.PI / 2; m.position.set(2.5, .008 + i * .008, 2.5); m.receiveShadow = true; grp.add(m); }
  return grp;
}
