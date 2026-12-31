// The building itself: floor slab, back wall with its two windows and what is seen through them, glass partitions, door frames, the low outer walls, the
// doormat; and the light that belongs to a room: the sun falling in through the windows and the surroundings that polished things mirror.
import * as T from "../vendor/three.js";
import { Kit } from "./kit.js";
import { tone } from "./surface.js";
import { floorMaterial } from "./floors.js";
import { WALL_H, WINDOWS, WIN_Y } from "./decor.js";
import { rnd } from "./furniture.js";
const L = POLayout, isDoor = (x, y) => L.DOORS.some(([a, b]) => a === x && b === y);

// ---------- the view from the windows ----------
const blend = (a, b, k) => "#" + new T.Color(a).lerp(new T.Color(b), k).getHexString(T.SRGBColorSpace);
const puff = (g, x, y, r, c, a) => { const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, `rgba(${c},${a})`); q.addColorStop(.55, `rgba(${c},${a * .55})`); q.addColorStop(1, `rgba(${c},0)`); g.fillStyle = q; g.fillRect(x - r, y - r, r * 2, r * 2); };
const stars = (g, w, h, t) => { for (let i = 0; i < 60; i++) { g.globalAlpha = (.35 + .35 * Math.sin(t / 900 + i * 1.7)) * (.4 + rnd(i * 9) * .6); g.fillStyle = "#f4f1dc"; g.beginPath(); g.arc(rnd(i) * w, rnd(i * 3 + 1) * h * .7, .005 + rnd(i * 7) * .009, 0, 7); g.fill(); } g.globalAlpha = 1; };
const moon = (g, x, y, r, back) => { puff(g, x, y, r * 4, "226,226,240", .28); g.fillStyle = "#f1ecd2"; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.fillStyle = back; g.beginPath(); g.arc(x + r * .5, y - r * .25, r * .9, 0, 7); g.fill(); };
const clouds = (g, w, h, t, c = "255,255,255", shade = "150,168,190") => { for (let i = 0; i < 4; i++) { const x = ((t / 14000 + i * 1.45) % (w + 2)) - 1, y = h * (.16 + rnd(i * 5) * .26), s = .16 + rnd(i) * .12; for (let k = 0; k < 9; k++) puff(g, x + (k - 4) * s * .55, y + s * .22 + Math.sin(k * 1.9) * s * .08, s * .62, shade, .30); for (let k = 0; k < 11; k++) puff(g, x + (k - 5) * s * .46, y - Math.sin(k / 10 * Math.PI) * s * (.45 + .3 * Math.sin(k * 2.7 + i)), s * (.45 + .35 * Math.sin(k / 10 * Math.PI)), c, .55); } };
const trees = (g, w, h, y, r, dark, light, n, seed) => { for (let i = 0; i <= n; i++) { const x = i * w / n + rnd(i + seed) * .1, s = r * (.7 + rnd(i * 5 + seed) * .7); g.fillStyle = dark; g.beginPath(); g.arc(x, y, s, 0, 7); g.fill(); g.fillRect(x - s, y, s * 2, h - y); for (let k = 0; k < 16; k++) { const a = rnd(i * 31 + k + seed) * 6.28, q = Math.sqrt(rnd(i * 17 + k * 3)) * s; g.globalAlpha = .35; g.fillStyle = Math.sin(a) < .1 ? light : dark; g.beginPath(); g.arc(x + Math.cos(a) * q, y + Math.sin(a) * q * .9, s * .24, 0, 7); g.fill(); } g.globalAlpha = 1; } };
function city(g, w, h, s) { // three rows of houses, the farther the paler, and the trees of the street
  const dark = s.stars, haze = dark ? blend(s.bot, "#0c1330", .4) : blend(s.bot, "#c3d2de", .45);
  puff(g, w * .5, h * .98, w * .8, dark ? "70,92,150" : "255,248,232", dark ? .22 : .4);
  for (let row = 0; row < 3; row++) {
    const n = [15, 11, 7][row], tall = [.44, .36, .24][row], far = [.70, .42, .16][row], base = h * [.86, .92, .98][row];
    for (let i = 0; i < n; i++) {
      const q = i * 13 + row * 101, bw = w / n * (.72 + rnd(q) * .5), bh = h * tall * (.5 + rnd(q * 3) * .65), x = i * w / n - .05, y = base - bh, c = blend(dark ? ["#1b2444", "#222b4e", "#182039"][i % 3] : ["#a9a49c", "#b98f79", "#8f9aa4", "#c5bba8", "#9c8f88"][(i + row * 2) % 5], haze, far);
      g.fillStyle = c; g.fillRect(x, y, bw, h - y); g.fillStyle = dark ? "rgba(0,0,10,.25)" : "rgba(40,50,80,.13)"; g.fillRect(x + bw * .72, y, bw * .28, h - y); g.fillStyle = dark ? "rgba(140,160,220,.12)" : "rgba(255,255,255,.28)"; g.fillRect(x, y, bw, .014);
      if (rnd(q * 7) > .6) { g.fillStyle = c; g.fillRect(x + bw * .3, y - .06, bw * .22, .07); }
      const sw = .042 + row * .014, sh = .05 + row * .016; for (let a = x + sw * .8; a < x + bw - sw; a += sw * 1.75) for (let b = y + .05; b < base; b += sh * 1.7) { const r = rnd(a * 91 + b * 57); g.fillStyle = dark ? (r > .62 ? `rgba(255,${200 + Math.round(r * 30)},130,${.9 - far * .5})` : "rgba(10,14,34,.35)") : r > .8 ? `rgba(255,255,255,${.5 - far * .3})` : `rgba(52,68,90,${.42 - far * .35})`; g.fillRect(a, b, sw, sh); }
    }
  }
  trees(g, w, h, h * .97, .13, dark ? "#101d1c" : "#4f7048", dark ? "#1b2f2a" : "#84a263", 18, 3);
}
function pasture(g, w, h) {
  const hill = (c0, c1, y, a, f, k) => { const q = g.createLinearGradient(0, y - .1, 0, h); q.addColorStop(0, c0); q.addColorStop(1, c1); g.fillStyle = q; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w + .1; x += .1) g.lineTo(x, y + Math.sin(x * f + a) * k); g.lineTo(w, h); g.fill(); };
  hill("#a9c4c6", "#9dbcab", h * .56, 2, .9, .10); hill("#9fbf87", "#84ab63", h * .64, 1, 1.3, .08); trees(g, w, h * .72, h * .665, .05, "#5f8250", "#8aa868", 30, 5); hill("#93b765", "#6f9a47", h * .73, 3, 1.5, .06);
  const bx = w * .64, by = h * .60; g.fillStyle = "#9b3b32"; g.fillRect(bx, by, .46, .25); g.fillStyle = "rgba(60,20,20,.25)"; g.fillRect(bx + .32, by, .14, .25); g.fillStyle = "#6d3a34"; g.beginPath(); g.moveTo(bx - .05, by); g.lineTo(bx + .1, by - .13); g.lineTo(bx + .36, by - .13); g.lineTo(bx + .51, by); g.fill(); g.fillStyle = "#ece6da"; g.fillRect(bx + .1, by + .09, .13, .16); g.strokeStyle = "#9b3b32"; g.lineWidth = .012; g.beginPath(); g.moveTo(bx + .1, by + .09); g.lineTo(bx + .23, by + .25); g.moveTo(bx + .23, by + .09); g.lineTo(bx + .1, by + .25); g.stroke();
}
const cow = (g, x, y) => { g.fillStyle = "rgba(40,60,20,.3)"; g.beginPath(); g.ellipse(x + .2, y + .32, .26, .03, 0, 0, 7); g.fill(); g.fillStyle = "#efeae0"; g.beginPath(); g.roundRect(x, y, .42, .2, .07); g.fill(); g.fillRect(x + .04, y + .16, .045, .16); g.fillRect(x + .32, y + .16, .045, .16); g.beginPath(); g.roundRect(x - .13, y - .03, .16, .13, .04); g.fill(); g.fillStyle = "#33302f"; g.beginPath(); g.ellipse(x + .13, y + .08, .07, .05, 0, 0, 7); g.ellipse(x + .32, y + .06, .06, .06, 0, 0, 7); g.fill(); g.fillStyle = "#d9a097"; g.fillRect(x - .13, y + .05, .07, .05); };
/** What is outside, by the hour (web/office.js skyColors); the dream and cheese offices have their own view. What stands still is painted once. */
export function view(mode) {
  let still = null, key = "";
  return (g, w, h, t) => {
    t = matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : t; const s = skyColors(), sky = (...c) => { const q = g.createLinearGradient(0, 0, 0, h); c.forEach((v, i) => q.addColorStop(i / (c.length - 1), v)); g.fillStyle = q; g.fillRect(0, 0, w, h); };
    if (mode === "sky") { sky("#0f0b2b", "#2c2060", "#6a4aa0"); for (let i = 0; i < 9; i++) puff(g, rnd(i * 3) * w, h * (.2 + rnd(i * 5) * .7), .5 + rnd(i) * .5, i % 2 ? "150,110,210" : "90,90,190", .16); stars(g, w, h, t); moon(g, w * .68, h * .34, h * .12, "#1c1546"); return; }
    if (mode === "pasture") { sky("#6fb0de", "#b5d8ec", "#eaf3f0"); puff(g, w * .82, h * .2, .7, "255,246,214", .9); clouds(g, w, h, t); }
    else { sky(s.top, blend(s.top, s.bot, .55), s.bot); if (s.stars) { stars(g, w, h, t); moon(g, w * .7, h * .28, h * .09, s.top); } else { if (s.sun != null) { const low = Math.sin(s.sun * Math.PI) < .35, x = w * (.05 + s.sun * .9), y = h * (.8 - Math.sin(s.sun * Math.PI) * .62); puff(g, x, y, h * .75, low ? "255,196,128" : "255,246,214", .75); puff(g, x, y, h * .16, "255,252,238", 1); } const low = s.bot === "#f2a35e" || s.bot === "#f0834d"; clouds(g, w, h, t, low ? "255,214,186" : "255,255,255", low ? "140,104,140" : "150,168,190"); } }
    const k = mode + s.top; if (k !== key) { key = k; still = document.createElement("canvas"); still.width = g.canvas.width; still.height = g.canvas.height; const q = still.getContext("2d"); q.scale(still.width / w, still.height / h); mode ? pasture(q, w, h) : city(q, w, h, s); } g.drawImage(still, 0, 0, w, h);
    if (mode) { cow(g, w * .3 + Math.sin(t / 9000) * .25, h * .76); g.strokeStyle = "#8f6a4a"; g.lineWidth = .03; for (const y of [h * .88, h * .95]) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } for (let x = .2; x < w; x += .5) { g.beginPath(); g.moveTo(x, h * .83); g.lineTo(x, h); g.stroke(); } }
  };
}
const ROOM = [.6, .4]; // how much more is painted on each side than the window shows: from the side one looks past the frame
/** Moves the picture behind the glass against the way one looks, as if it were far away. */
function distant(mat, w, h) {
  mat.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vW;").replace("#include <begin_vertex>", "#include <begin_vertex>\n vW = (modelMatrix * vec4(position, 1.)).xyz;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vW;").replace("#include <map_fragment>", "").replace("#include <emissivemap_fragment>", `{ vec3 d = vW - cameraPosition; vec2 lim = vec2(${ROOM.map((v) => (v - .02).toFixed(2))}), o = vec2(d.x, d.y + .95 * abs(d.z)) / max(abs(d.z), .1) * vec2(.9, .5); o = lim * tanh(o / lim); totalEmissiveRadiance *= texture2D(emissiveMap, .5 + ((vEmissiveMapUv - .5) * vec2(${w.toFixed(2)}, ${h.toFixed(2)}) + o) / vec2(${(w + ROOM[0] * 2).toFixed(2)}, ${(h + ROOM[1] * 2).toFixed(2)})).rgb; }`);
  };
  mat.customProgramCacheKey = () => "po-view-1";
}

// ---------- the building ----------
const LOOK = { // by theme: colour of the woodwork, its finish, the window frames, what covers the lower wall
  default: ["#6b4c35", "wood", "#e9e8e3", ""], football: ["#6b4c35", "wood", "#e9e8e3", ""], fashion: ["#8a6a58", "wood", "#f0ebe5", "panel"], gothic: ["#241e2b", "paint", "#241e2b", "panel"],
  music: ["#22222b", "paint", "#dcdcdc", ""], travel: ["#7a583c", "wood", "#efeade", "board"], dream: ["#2b2450", "paint", "#2f2660", "panel"], cheese: ["#8a5f3a", "wood", "#8f653f", "board"],
};
const flat = new Map(), plate = (w, h, d) => { const k = [w, h, d].join(); if (!flat.has(k)) flat.set(k, new T.BoxGeometry(w, h, d)); return flat.get(k); }; // a plain box for grooves nobody sees the edges of

/** Builds the empty building. Returns { group, back (what hides when seen from behind), front, panes (the views from the windows), mode, ticks, blobs }. */
export function buildShell(theme, wallItems) {
  const TH = THEMES[theme] || THEMES.default, W = TH.wall, group = new T.Group(), ticks = [], blobs = [], [frame, ffin, wf, dado] = LOOK[theme] || LOOK.default, night = TH.dark || theme === "gothic";
  // floors: one textured plane per room, wood in the doorways, on a slab
  for (const r of L.ROOMS) {
    const x0 = r.x0 - (r.x0 > 0 ? .5 : 0), x1 = r.x1 + (r.x1 < 29 ? 1.5 : 1), z0 = r.y0 - (r.y0 === 10 ? .5 : 0), z1 = r.y1 + (r.y1 === 8 ? 1.5 : 1), w = x1 - x0, h = z1 - z0, /* (half way under the partitions) */ m = new T.Mesh(new T.PlaneGeometry(w, h), floorMaterial(TH.floors[r.key] || r.floor, w, h, r.key === "office")); m.rotation.x = -Math.PI / 2; m.position.set(x0 + w / 2, 0, z0 + h / 2); m.receiveShadow = true; group.add(m);
  }
  const k = new Kit(), wall = new Kit(), low = new Kit(), dark = tone(W.base2, -.03), inner = W.inner, cap = W.innerLight, groove = tone(inner, -.22);
  k.box(30.5, .36, 15.6, 15, -.41, 9.53, dark, "stone", { r: .02 }); k.box(30.62, .05, 15.72, 15, -.1, 9.53, tone(dark, .06), "stone", { r: .012 }); k.box(30.9, .1, 16, 15, -.5, 9.53, tone(dark, -.05), "stone", { r: .02 });
  for (const [x, y] of L.DOORS) { const v = x === 7 || x === 22; for (let i = 0; i < 4; i++) { const d = -.375 + i * .25; k.box(v ? .2496 : 1, .06, v ? 1 : .2496, x + .5 + (v ? d : 0), -.054, y + .5 + (v ? 0 : d), tone(night ? "#4a372c" : "#a5835f", (rnd(x + y * 3 + i) - .5) * .05), "wood", { r: .004, grain: v ? 2 : 0 }); } }
  // partitions: a panelled plinth with a skirting, a ledge, glass between slim posts, a head rail
  const seg = (x0, z0, x1, z1) => { // a straight stretch; x0==x1 runs in z
    const vert = x0 === x1, len = vert ? z1 - z0 : x1 - x0, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, B = (w, h, y, c, f, o) => k.box(vert ? w : len, h, vert ? len : w, cx, y, cz, c, f, o), at = (p, w, h, d, y, c, f, o) => k.box(vert ? d : w, h, vert ? w : d, cx + (vert ? 0 : p), y, cz + (vert ? p : 0), c, f, o);
    B(.18, .84, 0, inner, "plaster", { r: .006 }); B(.212, .11, 0, W.base, "paint", { r: .006 }); B(.198, .018, .11, W.base, "paint", { r: .008 }); B(.25, .032, .842, frame, ffin, { r: .008 }); B(.19, .012, .83, groove, "matte", { r: .002 });
    B(.09, .035, .874, frame, ffin, { r: .006 }); B(.018, 1.10, .9, "#dcebee", "glass", { r: .002 }); B(.11, .075, 2.005, frame, ffin, { r: .008 }); B(.135, .018, 2.08, frame, ffin, { r: .006 });
    const n = Math.max(1, Math.round(len / 1.5)); for (let i = 0; i <= n; i++) { const p = -len / 2 + .035 + i * (len - .07) / n; at(p, .062, 1.12, .085, .89, frame, ffin, { r: .006 }); if (i && i < n) k.add(plate(vert ? .184 : .009, .70, vert ? .009 : .184), groove, "matte", cx + (vert ? 0 : p), .478, cz + (vert ? p : 0)); }
    blobs.push(vert ? [cx, cz, .9, len + .5, .55] : [cx, cz, len + .5, .9, .55]);
  };
  const runs = (fixed, a, b, vert) => { let s = null; for (let i = a; i <= b + 1; i++) { const solid = i <= b && !(vert ? isDoor(fixed, i) : isDoor(i, fixed)); if (solid && s === null) s = i; if (!solid && s !== null) { vert ? seg(fixed + .5, s, fixed + .5, i) : seg(s, fixed + .5, i, fixed + .5); s = null; } } };
  runs(7, 2, 16, true); runs(22, 2, 16, true); runs(9, 0, 6, false); runs(9, 23, 29, false); // (they meet the columns at x 7 and 22)
  for (const [x, z, v] of [[7.5, 5, 1], [22.5, 5, 1], [7.5, 12, 1], [22.5, 12, 1], [3, 9.5, 0], [25, 9.5, 0]]) { // door linings with an architrave on both sides
    const bar = (w, h, d, a, y, o = 0) => k.box(v ? d : w, h, v ? w : d, x + (v ? o : a), y, z + (v ? a : o), frame, ffin, { r: .007 });
    for (const d of [0, 2]) { bar(.10, 2.14, .25, d, 0); for (const s of [-1, 1]) { bar(.15, 2.16, .028, d, 0, s * .135); bar(.165, .16, .036, d, 0, s * .137); } } bar(2.1, .09, .25, 1, 2.08); for (const s of [-1, 1]) bar(2.15, .15, .028, 1, 2.08, s * .135); bar(2.22, .028, .33, 1, 2.23);
  }
  // the low outer walls; an opening for the entrance
  const curb = (x0, z0, x1, z1) => { const w = Math.max(.22, x1 - x0), d = Math.max(.22, z1 - z0), cx = (x0 + x1) / 2, cz = (z0 + z1) / 2; k.box(w, .4, d, cx, 0, cz, inner, "plaster", { r: .006 }); k.box(w + .03, .09, d + .03, cx, 0, cz, W.base, "paint", { r: .006 }); k.box(w + .012, .012, d + .012, cx, .39, cz, groove, "matte", { r: .002 }); k.box(w + .06, .038, d + .06, cx, .402, cz, cap, "paint", { r: .010 }); };
  curb(-.11, 1.9, -.11, 17.2); curb(30.11, 1.9, 30.11, 17.2); curb(-.22, 17.11, 13.9, 17.11); curb(15.1, 17.11, 30.22, 17.11);
  for (const x of [13.9, 15.1]) { k.box(.22, .62, .26, x, 0, 17.11, frame, ffin, { r: .010 }); k.box(.26, .03, .30, x, .62, 17.11, frame, ffin, { r: .010 }); k.cyl(.05, .035, .03, x, .65, 17.11, "#a08250", "brass", { r: .004 }); k.ball(.085, x, .75, 17.11, "#ffe3b4", "softglow", { glow: .9 }); }
  blobs.push([0, 9.5, .9, 15.6, .5], [30, 9.5, .9, 15.6, .5], [15, 2.05, 30.4, .9, .5], [7, 17, 14.4, .8, .4], [22.6, 17, 15.4, .8, .4]);
  // doormat: coir in a rubber rim; a step outside
  k.box(.92, .014, .56, 14.5, .001, 16.68, "#2c2826", "plastic", { r: .006 }); k.box(.86, .02, .50, 14.5, .002, 16.68, "#7d5f3e", "straw", { r: .006 }); for (const z of [16.48, 16.88]) k.box(.80, .003, .022, 14.5, .021, z, "#3d2e22", "cloth", { r: .001 }); k.box(.34, .003, .10, 14.5, .021, 16.68, "#3d2e22", "cloth", { r: .001 });
  k.box(1.5, .1, .8, 14.5, -.16, 17.7, "#98928a", "stone", { r: .012 });
  // the back wall, built around the windows; skirting, a rail at the height of the chairs, a cornice
  const zW = 2, th = .24, face = (x0, x1, y0, y1) => wall.box(x1 - x0, y1 - y0, th, (x0 + x1) / 2, y0, zW - th / 2, W.face, "plaster", { r: .002 }), along = (pts, y, c, f) => wall.slab(pts.map(([d, h]) => [-d, h]).reverse(), 30, 15, y, zW, c, f, { b: 0, ry: Math.PI / 2 }), low2 = tone(W.face, night ? .025 : -.035);
  let x = 0; for (const [a, b] of WINDOWS) { face(x, a, 0, WALL_H); face(a, b, 0, WIN_Y[0]); face(a, b, WIN_Y[1], WALL_H); x = b; } face(x, 30, 0, WALL_H);
  wall.box(30.3, .05, th + .16, 15, WALL_H, zW - th / 2 + .03, W.top, "paint", { r: .010 }); along([[0, 0], [.012, 0], [.018, .02], [.03, .032], [.045, .06], [.075, .085], [.085, .09], [.085, .115], [0, .115]], WALL_H - .115, W.top, "paint");
  wall.box(30, .80, .010, 15, .17, zW + .004, low2, "paint", { r: .002 }); along([[0, 0], [.034, 0], [.034, .125], [.030, .135], [.022, .14], [.020, .155], [.012, .175], [0, .18]], 0, W.base, "paint"); along([[0, 0], [.014, .002], [.018, .014], [.034, .024], [.038, .034], [.034, .044], [.018, .05], [0, .052]], .95, W.base, "paint");
  if (dado === "board") for (let i = 1; i < 150; i++) wall.add(plate(.010, .77, .002), tone(low2, -.13), "matte", i * .2, .565, zW + .0095);
  if (dado === "panel") for (let i = 0; i < 20; i++) { const c = .75 + i * 1.5; for (const [w, h, a, y] of [[1.22, .026, 0, .27], [1.22, .026, 0, .846], [.026, .60, -.597, .271], [.026, .60, .597, .271]]) wall.box(w, h, .018, c + a, y, zW + .014, tone(low2, night ? .03 : .02), "paint", { r: .007 }); }
  const types = new Set(wallItems.map((i) => i.type)), mode = types.has("dream_sky") ? "sky" : types.has("cheese_pasture") ? "pasture" : "", panes = [];
  for (const [a, b] of WINDOWS) {
    const w = b - a, [y0, y1] = WIN_Y, h = y1 - y0, c = (a + b) / 2, m = wall.picture(w + ROOM[0] * 2, h + ROOM[1] * 2, c, y0 - ROOM[1], zW - .21, view(mode), { px: 90, live: 1, bright: 1, geo: new T.PlaneGeometry(w, h) }); m.userData.powered = false; m.material.color.set(0); m.material.roughness = .55; distant(m.material, w, h); panes.push(m.material);
    const P = (bw, bh, bd, bx, by, z, col = wf, f = wf === "#8f653f" ? "wood" : "paint", r = .006) => wall.box(bw, bh, bd, bx, by, zW + z, col, f, { r }), hem = tone(wf, -.05);
    P(w, .03, .2, c, y0, -.1); P(w, .03, .2, c, y1 - .03, -.1); for (const x of [a + .015, b - .015]) P(.03, h, .2, x, y0, -.1); // the reveal
    for (const x of [a - .035, b + .035]) { P(.11, h + .07, .026, x, y0 - .01, .013); P(.026, h + .07, .042, x + (x < c ? -.05 : .05), y0 - .01, .02); } P(w + .18, .11, .026, c, y1 - .02, .013); P(w + .22, .034, .05, c, y1 + .085, .024); P(w + .28, .022, .075, c, y1 + .118, .036); // the casing with its little cornice
    for (const s of [-1, 1]) { // two sashes, each with its own frame, divided by thin bars
      const q = c + s * w / 4, sw = w / 2 - .03, y = y0 + .03, sh = h - .06; for (const e of [-1, 1]) { P(.055, sh, .045, q + e * (sw / 2 - .0275), y, -.125); P(sw - .1, .055, .045, q, e < 0 ? y : y + sh - .055, -.125); }
      const bars = theme === "gothic" ? 3 : 1; for (let i = 1; i <= bars; i++) { P(sw - .1, .022, .026, q, y + sh * i / (bars + 1) - .011, -.125, wf, undefined, .005); } if (theme === "gothic") for (const e of [-.17, .17]) P(.018, sh - .1, .022, q + e * sw * 1, y + .05, -.125, wf, undefined, .005);
    }
    P(.034, h - .06, .02, c, y0 + .03, -.094, hem); wall.box(.022, .07, .014, c + .045, y0 + h * .44, zW - .092, "#b9b4a8", "brushed", { r: .004 }); wall.box(.018, .018, .05, c + .045, y0 + h * .44 + .05, zW - .075, "#b9b4a8", "brushed", { r: .004 }); wall.box(.02, .10, .016, c + .045, y0 + h * .44 - .02, zW - .055, "#b9b4a8", "brushed", { r: .006 });
    P(w + .32, .042, .28, c, y0 - .035, .035, wf, undefined, .012); P(w + .2, .075, .03, c, y0 - .112, .014, hem); // sill and apron
    if (theme !== "gothic") { const y = y1 - .035, bl = wf === "#8f653f" ? "#b08a5c" : tone(wf, night && theme !== "music" ? .08 : -.03); P(w - .08, .05, .05, c, y - .05, -.045, bl); for (let i = 0; i < 7; i++) wall.box(w - .1, .005, .046, c, y - .072 - i * .026, zW - .045, tone(bl, (rnd(i) - .5) * .02), "paint", { r: .002, rx: .32 }); P(w - .1, .018, .04, c, y - .272, -.045, bl); for (const e of [-.36, .36]) wall.add(plate(.006, .21, .006), hem, "matte", c + e * w, y - .165, zW - .02); wall.add(plate(.007, .62, .007), hem, "matte", b - .14, y - .36, zW - .018); wall.lathe([[0, 0], [.011, .004], [.008, .05], [0, .054]], b - .14, y - .72, zW - .018, bl, "satin", { n: 8 }); }
  }
  low.box(30.4, .4, .24, 15, 0, 1.88, inner, "plaster", { r: .006 }); low.box(30.5, .038, .3, 15, .4, 1.88, cap, "paint", { r: .010 });
  const s = k.finish(), back = wall.finish(), front = low.finish(); group.add(s, back, front); ticks.push(...s.userData.ticks, ...back.userData.ticks); front.visible = false;
  return { group, back, front, panes, mode, ticks, blobs };
}

// ---------- light ----------
/** Sunlight (or moonlight) through the two windows: a far spotlight behind the wall with the panes as its slide. aim(day) turns it with the hour: day 0 = sunrise, 1 = sunset. */
export function windowLight(scene) {
  const l = new T.SpotLight("#fff", 0, 0, .215, .05, 0), cv = document.createElement("canvas"), g = cv.getContext("2d"), n = cv.width = cv.height = 1024, mid = new T.Vector3((WINDOWS[0][0] + WINDOWS[1][1]) / 2, (WIN_Y[0] + WIN_Y[1]) / 2, 2), D = 30, tex = new T.CanvasTexture(cv);
  l.map = tex; l.castShadow = true; l.shadow.mapSize.set(1024, 1024); l.shadow.camera.near = D - 9; l.shadow.camera.far = D + 60; /* (beyond it the slide would no longer count) */ l.shadow.radius = 2.2; l.shadow.normalBias = .03; l.shadow.bias = -.0004; l.shadow.autoUpdate = false; l.target.position.copy(mid); scene.add(l, l.target);
  l.userData.aim = (day) => {
    const up = .56 + .32 * Math.sin(Math.PI * day), side = (.5 - day) * 1.1, d = new T.Vector3(side, -Math.tan(up), 1).normalize(); l.position.copy(mid).addScaledVector(d, -D); l.updateMatrixWorld(); l.target.updateMatrixWorld(); l.shadow.updateMatrices(l);
    g.globalCompositeOperation = "source-over"; g.fillStyle = "#000"; g.fillRect(0, 0, n, n); const at = (x, y) => { const p = new T.Vector3(x, y, 1.9).project(l.shadow.camera); return [(p.x + 1) / 2 * n, (1 - p.y) / 2 * n]; }, quad = (a, b, c, d) => { g.beginPath(); for (const [x, y] of [[a, c], [b, c], [b, d], [a, d]]) g.lineTo(...at(x, y)); g.closePath(); g.fill(); };
    for (const [a, b] of WINDOWS) { const m = (a + b) / 2, h = WIN_Y[0] + (WIN_Y[1] - WIN_Y[0]) / 2; g.fillStyle = "#fff"; for (const [x0, x1] of [[a + .08, m - .07], [m + .07, b - .08]]) for (const [y0, y1] of [[WIN_Y[0] + .08, h - .02], [h + .02, WIN_Y[1] - .32]]) { g.shadowColor = "#fff"; g.shadowBlur = 4; quad(x0, x1, y0, y1); g.shadowBlur = 0; } }
    tex.needsUpdate = true; l.shadow.needsUpdate = true;
  };
  return l;
}
/** What the furniture mirrors and what fills the shadows: a plain room with a wall of windows in front, two at the back, warm walls and a dark floor, for the day or the night. */
export function surroundings(r, night = false) {
  const s = new T.Scene(), box = new T.BoxGeometry(1, 1, 1), mat = (c, k, side = T.FrontSide) => new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(k), side }), put = (w, h, d, x, y, z, m) => { const q = new T.Mesh(box, m); q.scale.set(w, h, d); q.position.set(x, y, z); s.add(q); };
  const wall = night ? mat("#aaa3a4", .95, T.BackSide) : mat("#bdb7ae", .85, T.BackSide), sky = night ? mat("#4a64b0", 2.6) : mat("#dbe8ff", 11), ground = night ? mat("#2a3352", 1.2) : mat("#cfd0c2", 3.4), sun = night ? mat("#4a64b0", 2) : mat("#ffedd2", 7), lamp = night ? mat("#ffe2bd", 11) : mat("#fff0dc", 7), front = night ? mat("#c2c2d6", 9.5) : mat("#dbe8ff", 7.6), dark = mat("#4a3b32", night ? .3 : .5); // (at night the front still gives a soft light, for the faces)
  put(26, 7.4, 22, 0, 1.5, 2, [wall, wall, mat("#fff8ef", night ? .75 : 1.1, T.BackSide), mat("#a08870", night ? .55 : 1.05, T.BackSide), wall, wall]);
  for (let i = 0; i < 5; i++) { put(3.9, 5.5, .1, -8.8 + i * 4.4, 2.3, 12.8, front); put(3.9, 1.5, .1, -8.8 + i * 4.4, -1.3, 12.8, ground); }
  for (const x of [-4, 4]) for (const d of [-.85, .85]) { put(1.6, 1.5, .1, x + d, 2.7, -8.8, sky); put(1.6, .7, .1, x + d, 1.5, -8.8, ground); }
  for (const z of [-2, 3]) put(.1, 3, 3.6, -12.8, 2.6, z, sun);
  for (const x of [-6, 0, 6]) put(.5, .1, 8, x, 5.1, 1, lamp);
  for (const [w, h, d, x, z] of [[4, 1.4, 2, -7, 5], [3, 2.6, 1.2, 9, -3], [5, 1.2, 2, 5, 6], [2, 3.2, 3, 11, 5], [4, 1.1, 2, -5, -5]]) put(w, h, d, x, -2.2 + h / 2, z, dark);
  const pm = new T.PMREMGenerator(r), t = pm.fromScene(s, .02).texture; pm.dispose(); box.dispose(); s.traverse((m) => { if (m.isMesh) for (const q of [m.material].flat()) q.dispose(); }); return t;
}
