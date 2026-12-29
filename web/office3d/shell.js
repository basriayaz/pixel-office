// The building itself: floor slab, back wall with its two windows, glass partitions, door frames, the low outer walls and the doormat.
import * as T from "../vendor/three.js";
import { Kit } from "./kit.js";
import { tone } from "./surface.js";
import { floorMaterial } from "./floors.js";
import { WALL_H, WINDOWS, WIN_Y } from "./decor.js";
import { rnd } from "./furniture.js";
const L = POLayout, isDoor = (x, y) => L.DOORS.some(([a, b]) => a === x && b === y);

/** What is outside the windows, by the hour (web/office.js skyColors); the dream and cheese offices have their own view. */
function view(mode) {
  return (g, w, h, t) => {
    t = matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : t;
    if (mode === "sky") { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, "#120d33"); q.addColorStop(1, "#5b3f9c"); g.fillStyle = q; g.fillRect(0, 0, w, h); stars(g, w, h, t); moon(g, w * .74, h * .3, h * .13, "#1a1342"); return; }
    if (mode === "pasture") {
      const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, "#5fb4ec"); q.addColorStop(.7, "#d9f0fb"); g.fillStyle = q; g.fillRect(0, 0, w, h); g.fillStyle = "#fff2a8"; g.beginPath(); g.arc(w * .82, h * .2, h * .1, 0, 7); g.fill(); clouds(g, w, h, t);
      const hill = (c, y, a, f) => { g.fillStyle = c; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += .1) g.lineTo(x, y + Math.sin(x * f + a) * .1); g.lineTo(w, h); g.fill(); }; hill("#8fc56a", h * .6, 1, 1.3); hill("#74b152", h * .72, 3, 1.7);
      g.fillStyle = "#b8322d"; g.fillRect(w * .66, h * .48, .46, .26); g.fillStyle = "#8f2622"; g.beginPath(); g.moveTo(w * .66 - .05, h * .48); g.lineTo(w * .66 + .23, h * .36); g.lineTo(w * .66 + .51, h * .48); g.fill(); g.fillStyle = "#fff"; g.fillRect(w * .66 + .16, h * .56, .14, .13);
      const cx = w * .28 + Math.sin(t / 9000) * .25, cy = h * .76; g.fillStyle = "#fff"; g.beginPath(); g.roundRect(cx, cy, .42, .2, .07); g.fill(); g.fillRect(cx + .04, cy + .16, .05, .16); g.fillRect(cx + .32, cy + .16, .05, .16); g.beginPath(); g.roundRect(cx - .13, cy - .03, .16, .13, .04); g.fill(); g.fillStyle = "#26262c"; g.beginPath(); g.ellipse(cx + .13, cy + .08, .07, .05, 0, 0, 7); g.ellipse(cx + .32, cy + .06, .06, .06, 0, 0, 7); g.fill(); g.fillStyle = "#f2a7a0"; g.fillRect(cx - .13, cy + .05, .07, .05);
      g.strokeStyle = "#a8683a"; g.lineWidth = .035; for (const y of [h * .86, h * .94]) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } for (let x = .2; x < w; x += .5) { g.beginPath(); g.moveTo(x, h * .8); g.lineTo(x, h); g.stroke(); } return;
    }
    const s = skyColors(), q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, s.top); q.addColorStop(1, s.bot); g.fillStyle = q; g.fillRect(0, 0, w, h);
    if (s.stars) { stars(g, w, h, t); moon(g, w * .74, h * .28, h * .11, s.top); }
    else { if (s.sun != null) { const x = w * (.05 + s.sun * .9), y = h * (.85 - Math.sin(s.sun * Math.PI) * .65), low = Math.sin(s.sun * Math.PI) < .35, r = h * .09, k = g.createRadialGradient(x, y, r * .5, x, y, r * 3); k.addColorStop(0, low ? "rgba(255,190,110,.8)" : "rgba(255,240,170,.8)"); k.addColorStop(1, "rgba(255,240,170,0)"); g.fillStyle = k; g.fillRect(0, 0, w, h); g.fillStyle = low ? "#ffb35a" : "#fff0a8"; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } clouds(g, w, h, t); }
    const dark = s.stars; // a skyline with some lit windows, trees in front
    for (let i = 0; i < 13; i++) { const bw = .18 + rnd(i) * .2, bh = h * (.16 + rnd(i * 3) * .3), x = i * w / 13; g.fillStyle = dark ? ["#141c3d", "#1a244b"][i % 2] : ["#9fb6c8", "#b1c5d4", "#8ea8bd"][i % 3]; g.fillRect(x, h - bh - .1, bw, bh); for (let a = 0; a < 3; a++) for (let b = 0; b < 6; b++) if (b * .08 < bh - .1 && rnd(i * 31 + a * 7 + b * 3) > (dark ? .45 : .3)) { g.fillStyle = dark ? "#ffd98a" : "rgba(255,255,255,.4)"; g.fillRect(x + .03 + a * bw / 3.4, h - bh - .06 + b * .08, bw / 6, .035); } }
    for (let i = 0; i < 17; i++) { g.fillStyle = dark ? "#12281f" : i % 2 ? "#4c9150" : "#5ba45c"; g.beginPath(); g.arc(i * w / 16, h + .02, .15 + rnd(i * 5) * .07, 0, 7); g.fill(); }
  };
}
const stars = (g, w, h, t) => { for (let i = 0; i < 34; i++) { g.globalAlpha = .5 + .5 * Math.sin(t / 700 + i * 1.7); g.fillStyle = "#fff8d0"; g.beginPath(); g.arc(rnd(i) * w, rnd(i * 3 + 1) * h * .7, .007 + rnd(i * 7) * .012, 0, 7); g.fill(); } g.globalAlpha = 1; };
const moon = (g, x, y, r, back) => { g.fillStyle = "#fff3b0"; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.fillStyle = back; g.beginPath(); g.arc(x + r * .5, y - r * .25, r * .88, 0, 7); g.fill(); };
const clouds = (g, w, h, t) => { g.fillStyle = "rgba(255,255,255,.88)"; for (let i = 0; i < 3; i++) { const x = ((t / 9000 + i * 1.35) % (w + 1.2)) - .6, y = h * (.18 + i * .11), s = .1 + rnd(i) * .05; for (const [a, b, r] of [[0, 0, 1], [1, -.35, 1.2], [2.1, 0, 1], [1, .2, 1.1]]) { g.beginPath(); g.arc(x + a * s, y + b * s, r * s, 0, 7); g.fill(); } } };

/** Builds the empty building. Returns { group, back (what hides when seen from behind), ticks, blobs }. */
export function buildShell(theme, wallItems) {
  const TH = THEMES[theme] || THEMES.default, W = TH.wall, group = new T.Group(), ticks = [], blobs = [];
  // floors: one textured plane per room, wood in the doorways, on a slab
  for (const r of L.ROOMS) {
    const x0 = r.x0 - (r.x0 > 0 ? .5 : 0), x1 = r.x1 + (r.x1 < 29 ? 1.5 : 1), z0 = r.y0 - (r.y0 === 10 ? .5 : 0), z1 = r.y1 + (r.y1 === 8 ? 1.5 : 1), w = x1 - x0, h = z1 - z0, /* (half way under the partitions) */ m = new T.Mesh(new T.PlaneGeometry(w, h), floorMaterial(TH.floors[r.key] || r.floor, w, h)); m.rotation.x = -Math.PI / 2; m.position.set(x0 + w / 2, 0, z0 + h / 2); m.receiveShadow = true; group.add(m);
  }
  const k = new Kit(), wall = new Kit(), low = new Kit(), dark = tone(W.base2, -.03), inner = W.inner, cap = W.innerLight, frame = theme === "cheese" ? "#8f5a30" : TH.dark ? "#1c1c26" : theme === "gothic" ? "#1f1a28" : "#5c3a1e";
  k.box(30.5, .36, 15.6, 15, -.41, 9.53, dark, "stone", { r: .06 }); k.box(30.9, .1, 16, 15, -.5, 9.53, tone(dark, -.05), "stone", { r: .04 });
  for (const [x, y] of L.DOORS) { const v = x === 7 || x === 22; k.box(1, .06, 1, x + .5, -.052, y + .5, TH.dark || theme === "gothic" || theme === "dream" ? "#5b4030" : "#c39a69", "wood", { r: .004, grain: v ? 0 : 2 }); }
  // partitions: a solid plinth, glass above it, a slim head rail
  const seg = (x0, z0, x1, z1) => { // a straight stretch; x0==x1 runs in z
    const vert = x0 === x1, len = vert ? z1 - z0 : x1 - x0, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, B = (w, h, y, c, f, o) => k.box(vert ? w : len, h, vert ? len : w, cx, y, cz, c, f, o);
    B(.2, .84, 0, inner, "matte", { r: .012 }); B(.24, .12, 0, W.base, "satin", { r: .01 }); B(.26, .05, .84, cap, "satin", { r: .015 }); B(.05, 1.12, .89, "#dff0f7", "glass", { r: .002 }); B(.12, .08, 2.0, frame, "satin", { r: .015 });
    const n = Math.max(1, Math.round(len / 1.5)); for (let i = 0; i <= n; i++) { const p = -len / 2 + .05 + i * (len - .1) / n; k.box(.09, 1.14, .09, cx + (vert ? 0 : p), .88, cz + (vert ? p : 0), frame, "satin", { r: .012 }); }
    blobs.push(vert ? [cx, cz, .9, len + .5, .55] : [cx, cz, len + .5, .9, .55]);
  };
  const runs = (fixed, a, b, vert) => { let s = null; for (let i = a; i <= b + 1; i++) { const solid = i <= b && !(vert ? isDoor(fixed, i) : isDoor(i, fixed)); if (solid && s === null) s = i; if (!solid && s !== null) { vert ? seg(fixed + .5, s, fixed + .5, i) : seg(s, fixed + .5, i, fixed + .5); s = null; } } };
  runs(7, 2, 16, true); runs(22, 2, 16, true); runs(9, 0, 6, false); runs(9, 23, 29, false); // (they meet the columns at x 7 and 22)
  for (const [x, z, v] of [[7.5, 5, 1], [22.5, 5, 1], [7.5, 12, 1], [22.5, 12, 1], [3, 9.5, 0], [25, 9.5, 0]]) { for (const d of [0, 2]) k.box(.24, 2.2, .24, x + (v ? 0 : d), 0, z + (v ? d : 0), frame, "wood", { r: .02 }); k.box(v ? .26 : 2.24, .16, v ? 2.24 : .26, x + (v ? 0 : 1), 2.08, z + (v ? 1 : 0), frame, "wood", { r: .02 }); }
  // the low outer walls; an opening for the entrance
  const curb = (x0, z0, x1, z1) => { const w = Math.max(.22, x1 - x0), d = Math.max(.22, z1 - z0); k.box(w, .4, d, (x0 + x1) / 2, 0, (z0 + z1) / 2, inner, "matte", { r: .012 }); k.box(w + .05, .05, d + .05, (x0 + x1) / 2, .4, (z0 + z1) / 2, cap, "satin", { r: .015 }); };
  curb(-.11, 1.9, -.11, 17.2); curb(30.11, 1.9, 30.11, 17.2); curb(-.22, 17.11, 13.9, 17.11); curb(15.1, 17.11, 30.22, 17.11); for (const x of [13.9, 15.1]) { k.box(.26, .62, .28, x, 0, 17.11, frame, "wood", { r: .02 }); k.ball(.09, x, .7, 17.11, "#ffe3a8", "softglow", { glow: .9 }); }
  blobs.push([0, 9.5, .9, 15.6, .5], [30, 9.5, .9, 15.6, .5], [15, 2.05, 30.4, .9, .5], [7, 17, 14.4, .8, .4], [22.6, 17, 15.4, .8, .4]);
  // doormat and a step outside
  k.box(.92, .025, .56, 14.5, 0, 16.68, "#6b4a2b", "cloth", { r: .01 }); k.box(.78, .012, .42, 14.5, .02, 16.68, "#8a6a3b", "cloth", { r: .005 }); k.box(.34, .006, .13, 14.5, .031, 16.68, "#d9b98c", "cloth", { r: .002 }); k.box(1.5, .1, .8, 14.5, -.16, 17.7, "#a39c92", "stone", { r: .03 });
  // the back wall, built around the windows
  const zW = 2, th = .24, face = (x0, x1, y0, y1) => wall.box(x1 - x0, y1 - y0, th, (x0 + x1) / 2, y0, zW - th / 2, W.face, "matte", { r: .002 });
  let x = 0; for (const [a, b] of WINDOWS) { face(x, a, 0, WALL_H); face(a, b, 0, WIN_Y[0]); face(a, b, WIN_Y[1], WALL_H); x = b; } face(x, 30, 0, WALL_H);
  wall.box(30.3, .08, th + .1, 15, WALL_H, zW - th / 2, W.top, "satin", { r: .02 }); wall.box(30, .2, .05, 15, 0, zW + .025, W.base, "satin", { r: .012 }); wall.box(30, .035, .035, 15, .98, zW + .012, W.base, "satin", { r: .01 }); wall.box(30, .78, .012, 15, .2, zW + .004, tone(W.face, TH.dark || theme === "gothic" ? .03 : -.035), "matte", { r: .002 });
  const types = new Set(wallItems.map((i) => i.type)), mode = types.has("dream_sky") ? "sky" : types.has("cheese_pasture") ? "pasture" : "";
  const wf = theme === "cheese" ? "#8f5a30" : theme === "gothic" ? "#1f1a28" : theme === "dream" ? "#2a2058" : "#f3f5f6", sill = tone(wf, -.05);
  for (const [a, b] of WINDOWS) {
    const w = b - a, h = WIN_Y[1] - WIN_Y[0], c = (a + b) / 2; const m = wall.picture(w, h, c, WIN_Y[0], zW - .2, view(mode), { px: 150, live: 1, bright: .95 }); m.userData.powered = false;
    for (const [bw, bh, bx, by] of [[w + .16, .09, c, WIN_Y[0] - .08], [w + .16, .09, c, WIN_Y[1] - .01], [.09, h, a - .03, WIN_Y[0]], [.09, h, b + .03, WIN_Y[0]], [.05, h, c, WIN_Y[0]], [w, .05, c, WIN_Y[0] + h * .5]]) wall.box(bw, bh, .12, bx, by, zW + (bw === .05 || bh === .05 ? -.08 : .0), wf, "satin", { r: .012 });
    wall.box(w + .3, .05, .22, c, WIN_Y[0] - .12, zW + .09, sill, "satin", { r: .014 }); wall.box(w, h, .01, c, WIN_Y[0], zW - .07, "#dff0f7", "glass", { r: .001 });
    if (theme !== "gothic") for (let i = 0; i < 5; i++) wall.box(w - .1, .012, .05, c, WIN_Y[1] - .08 - i * .055, zW - .03, tone(wf, -.02), "satin", { r: .003, rx: .5 });
  }
  low.box(30.4, .4, .24, 15, 0, 1.88, inner, "matte", { r: .012 }); low.box(30.5, .05, .3, 15, .4, 1.88, cap, "satin", { r: .015 });
  const s = k.finish(), back = wall.finish(), front = low.finish(); group.add(s, back, front); ticks.push(...s.userData.ticks, ...back.userData.ticks); front.visible = false;
  return { group, back, front, ticks, blobs };
}
