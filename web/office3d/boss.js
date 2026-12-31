// The boss (you) inside the 3D office: a figure steered with keyboard and mouse or thumbs, seen over the shoulder or through its own eyes. It walks, runs, ducks,
// jumps, sits down on any free seat, uses the coffee machine and talks to whoever stands in front of it. It lives in this browser only: the simulation in
// web/office.js does not know it, apart from the seat it has taken (office.bossSpot).
import * as T from "../vendor/three.js";
import { Kit, dispose } from "./kit.js";
import { Person } from "./people.js";
import { pose, bodyOf, SEAT, isSeated, strideOf } from "./poses.js";
import { view as outside } from "./shell.js";
import { WALL_H } from "./decor.js";

const { sin, cos, abs, max, min, PI, hypot, exp, atan2 } = Math, clamp = (v, a, b) => max(a, min(b, v)), turn = (a) => ((a + PI) % (2 * PI) + 2 * PI) % (2 * PI) - PI, ease = (a, b, dt, r) => a + (b - a) * (1 - exp(-dt * r));
const YAW = { down: 0, right: PI / 2, up: PI, left: -PI / 2 }, STEP = { down: [0, 1], right: [1, 0], up: [0, -1], left: [-1, 0] };
const WALK = 2.1, RUN = 5.0, SNEAK = 1.1, JUMP = 4.3, GRAV = 11.5, R = .24, FOV = 58, LOOK_KEY = "po.boss";
const LOOK = { skin: "#e9bd9a", hair: "#2b1d14", eyes: "#5b3a1e", hairStyle: "sidepart", topStyle: "suit", top: "#2c3e5c", tie: "#8b1e2d", bottom: "#2c3e5c", bottomStyle: "pants", shoes: "dark", body: "normal", beard: "none", glasses: "none", hat: "none", accessory: "none" };
const KEYS = { KeyW: "up", ArrowUp: "up", KeyS: "down", ArrowDown: "down", KeyA: "left", ArrowLeft: "left", KeyD: "right", ArrowRight: "right", ShiftLeft: "run", ShiftRight: "run", Space: "jump", KeyC: "duck", KeyE: "use", Enter: "use", KeyV: "eyes", Digit1: "clap", Digit2: "cheer", Digit3: "think" };
const say = (k, o) => window.t("ui.walk." + k, o);

export class Boss {
  constructor(view) {
    this.v = view; this.on = this.eyes = this.sneak = false; this.held = new Set(); this.cy = PI; this.cp = .16; this.dist = 2.7; this.d = 2.7; this.stick = [0, 0]; this.x = 14.5; this.z = 13.6; this.yaw = PI; this.coarse = matchMedia("(pointer: coarse)").matches;
    this.ui(); this.listen();
  }
  eyeY() { return (this.M ? this.M.eye : 1.6) + this.y - .3 * (this.duck || 0); }
  near(p, d) { return !!p && hypot(p[0] - this.x, p[1] - this.z) < d; }

  // ---------- coming in and going out ----------
  enter() {
    const v = this.v, o = v.o; if (this.on || !v.on || o.editing) return; this.on = true; v.endDrag(); document.body.classList.add("boss-in");
    if (!this.body) { this.body = new Person(); this.wear(); }
    v.folk.add(this.body.root); Object.assign(this, { y: 0, vy: 0, vx: 0, vz: 0, ph: 0, duck: 0, act: null, seat: null, emote: null, airT: 0, land: 0, sp: 0, was: 0, last: "", target: null }); this.held.clear(); this.body.cur = null;
    if (this.stuck(this.x, this.z)) { this.x = 14.5; this.z = 13.6; }
    this.cy = this.yaw; v.cam.fov = FOV; v.cam.near = .06; v.cam.updateProjectionMatrix(); this.room(); this.lock(); this.tell();
    if (!this.told && typeof toast === "function") { this.told = true; if (!this.coarse) toast(say("hint")); }
  }
  leave() {
    if (!this.on) return; const v = this.v; this.on = false; v.o.bossAt = null; this.free(); if (document.pointerLockElement === v.hud) document.exitPointerLock(); document.body.classList.remove("boss-in", "boss-eyes"); this.body.root.removeFromParent(); this.held.clear();
    if (this.walls) { this.walls.removeFromParent(); dispose(this.walls); this.walls = null; } v.cam.fov = 26; v.cam.near = .5; v.cam.updateProjectionMatrix(); this.closeLook(); this.tell(); v.nudge();
  }
  free() { if (this.v.o.bossSpot) this.v.o.bossSpot = null; this.seat = null; }
  look() { try { const l = JSON.parse(localStorage.getItem(LOOK_KEY) || "null"); if (l && typeof l === "object") return { ...LOOK, ...l }; } catch {} return { ...LOOK }; }
  wear(l = this.look()) { this.body.wear(l, l.top || "#2c3e5c"); this.M = bodyOf(this.body); this.col = l.tie || "#ffd166"; }
  lock() { if (this.coarse) return; try { const p = this.v.hud.requestPointerLock?.(); if (p && p.catch) p.catch(() => {}); } catch {} }
  get locked() { return document.pointerLockElement === this.v.hud; }

  /** From inside one sees where the doll's house is open: side walls, a front with windows, a ceiling with lamps. They throw no shadow, so the light stays as it is. */
  room() {
    const th = THEMES[this.v.o.theme] || THEMES.default, W = th.wall, k = new Kit(), g = new T.Group(), H = WALL_H, y0 = .44;
    for (const x of [-.02, 30.02]) { k.box(.18, H - y0, 15.4, x + (x < 0 ? -.09 : .09), y0, 9.5, W.face, "plaster", { r: .002 }); k.box(.05, .09, 15.4, x + (x < 0 ? .02 : -.02), H - .09, 9.5, W.top, "paint", { r: .006 }); }
    const wins = [[2, 6], [9, 12.6], [16.4, 20], [24, 28]], lo = 1.0, hi = 2.6, z = 17.12, wall = (a, b, c, d) => { if (b - a > .01) k.box(b - a, d - c, .18, (a + b) / 2, c, z, W.face, "plaster", { r: .002 }); };
    let x = 0; for (const [a, b] of wins) { x < 14 && a > 14 ? (wall(x, 13.9, y0, H), wall(13.9, 15.1, 2.2, H), wall(15.1, a, y0, H)) : wall(x, a, y0, H); wall(a, b, y0, lo); wall(a, b, hi, H); x = b; } wall(x, 30, y0, H);
    k.box(30, .09, .05, 15, H - .09, z - .11, W.top, "paint", { r: .006 });
    for (const [a, b] of wins) { const c = (a + b) / 2, w = b - a; for (const [bw, bh, bx, by] of [[w + .1, .06, c, lo - .03], [w + .1, .06, c, hi - .03], [.06, hi - lo, a, lo], [.06, hi - lo, b, lo], [.045, hi - lo, a + w / 3, lo], [.045, hi - lo, b - w / 3, lo]]) k.box(bw, bh, .24, bx, by, z, "#e9e8e3", "paint", { r: .006 }); }
    k.box(1.02, 2.2, .05, 14.5, 0, z + .02, "#6b4c35", "wood", { r: .006, grain: 1 }); k.box(.74, 1.1, .062, 14.5, .92, z + .02, "#dcebee", "glass", { r: .004 }); k.cyl(.018, .018, .16, 14.08, .98, z - .05, "#a08250", "brass"); for (const s of [-1, 1]) k.box(.09, 2.26, .24, 14.5 + s * .55, 0, z, "#5a3f2c", "wood", { r: .006 }); k.box(1.19, .09, .24, 14.5, 2.2, z, "#5a3f2c", "wood", { r: .006 });
    g.add(k.finish());
    const q = new Kit(), mode = this.v.shell.mode; this.sky = []; for (const [a, b] of wins) q.picture(b - a, hi - lo, 30 - (a + b) / 2, lo, 0, outside(mode), { px: 90, live: 1, bright: 1 }); const pics = q.finish(); pics.rotation.y = PI; pics.position.set(30, 0, z + .05); this.sky = pics.userData.ticks || []; pics.traverse((m) => { m.userData.powered = false; }); g.add(pics);
    const c = new T.Mesh(new T.PlaneGeometry(30.4, 15.6), new T.MeshStandardMaterial({ color: th.dark ? "#4a4658" : "#f1eee7", roughness: .95, emissive: th.dark ? "#2a2638" : "#f1eee7", emissiveIntensity: .42 })); c.rotation.x = PI / 2; c.position.set(15, H + .04, 9.5); g.add(c);
    const lamp = new T.InstancedMesh(new T.BoxGeometry(1.5, .03, .32), new T.MeshStandardMaterial({ color: 0, emissive: "#fff3dc", emissiveIntensity: 1.5 }), 20), m = new T.Matrix4(); let n = 0; for (const lx of [3.5, 10.5, 15, 19.5, 26.5]) for (const lz of [4, 7.2, 11.6, 15]) lamp.setMatrixAt(n++, m.makeTranslation(lx, H + .015, lz)); lamp.userData.powered = true; g.add(lamp);
    g.traverse((o) => { if (o.isMesh) o.castShadow = false; }); if (this.walls) { this.walls.removeFromParent(); dispose(this.walls); } this.theme = this.v.o.theme; this.v.scene.add(this.walls = g); this.v.night = -1;
  }

  // ---------- keys, mouse, thumbs ----------
  busy() { const a = document.activeElement; return !!document.querySelector(".modal:not([hidden])") || !!(a && (a.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName))); }
  listen() {
    const hud = this.v.hud;
    window.addEventListener("keydown", (ev) => {
      if (!this.on) return; if (ev.code === "Escape" && this.dlg) { this.closeLook(); ev.stopImmediatePropagation(); return; } if (this.busy() || ev.metaKey || ev.ctrlKey || ev.altKey) return;
      if (ev.code === "Escape") { if (!document.body.classList.contains("chat-open") && !this.locked) { this.leave(); ev.stopImmediatePropagation(); } return; }
      if (ev.code === "Enter" && ev.target.closest?.("button, a")) return; const k = KEYS[ev.code]; if (!k) return; ev.preventDefault(); ev.stopImmediatePropagation(); if (!ev.repeat) this.press(k);
    }, true);
    window.addEventListener("keyup", (ev) => { const k = KEYS[ev.code]; if (k) this.held.delete(k); }, true); window.addEventListener("blur", () => this.held.clear());
    document.addEventListener("focusin", () => { if (this.on && this.busy()) this.held.clear(); });
    document.addEventListener("mousemove", (ev) => { if (this.on && this.locked) this.swing(ev.movementX, ev.movementY, .0024); });
    document.addEventListener("pointerlockchange", () => this.tell());
    const P = this.fing = new Map();
    hud.addEventListener("pointerdown", (ev) => { if (!this.on || this.locked) return; const r = hud.getBoundingClientRect(), touch = ev.pointerType === "touch"; P.set(ev.pointerId, { x: ev.clientX, y: ev.clientY, x0: ev.clientX, y0: ev.clientY, move: touch && ev.clientX - r.left < r.width * .42 }); try { hud.setPointerCapture(ev.pointerId); } catch {} this.dragged = false; if (document.activeElement && document.activeElement !== document.body) document.activeElement.blur(); });
    hud.addEventListener("pointermove", (ev) => { const p = P.get(ev.pointerId); if (!this.on || !p) return; if (hypot(ev.clientX - p.x0, ev.clientY - p.y0) > 7) this.dragged = true; if (p.move) { this.stick = [clamp((ev.clientX - p.x0) / 55, -1, 1), clamp((ev.clientY - p.y0) / 55, -1, 1)]; this.knob(p); } else this.swing(ev.clientX - p.x, ev.clientY - p.y, ev.pointerType === "touch" ? .0065 : .005); p.x = ev.clientX; p.y = ev.clientY; });
    const up = (ev) => { const p = P.get(ev.pointerId); if (p && p.move) { this.stick = [0, 0]; this.knob(null); } P.delete(ev.pointerId); }; hud.addEventListener("pointerup", up); hud.addEventListener("pointercancel", up);
    // while the mouse is held a click means "use"; with a free mouse a click on somebody talks to them (web/office.js), a click elsewhere takes the mouse
    hud.addEventListener("click", (ev) => { if (!this.on) return; if (this.locked) { ev.stopImmediatePropagation(); this.press("use"); } else if (this.dragged) { ev.stopImmediatePropagation(); this.dragged = false; } else if (!this.coarse && !this.v.hitPerson(ev)) { ev.stopImmediatePropagation(); this.lock(); } }, true);
    hud.addEventListener("wheel", (ev) => { if (!this.on) return; ev.preventDefault(); ev.stopImmediatePropagation(); this.dist = clamp(this.dist * exp(clamp(ev.deltaY, -120, 120) * .003), .6, 6); if (this.dist < .85 && ev.deltaY < 0) this.eyes = true; else if (this.eyes && ev.deltaY > 0) { this.eyes = false; this.dist = 1.4; } }, { passive: false, capture: true });
  }
  swing(dx, dy, k) { this.cy = turn(this.cy - clamp(dx, -300, 300) * k); this.cp = clamp(this.cp + clamp(dy, -300, 300) * k, this.eyes ? -1.2 : -.35, 1.2); this.idle = 0; }
  press(k) {
    if (["up", "down", "left", "right", "run"].includes(k)) { this.held.add(k); if (k !== "run" && this.act?.to === "seat" && this.act.done) this.rise(); return; }
    if (k === "jump") { if (this.act) { if (this.act.done) this.rise(); } else if (this.y <= 0) { this.vy = JUMP; this.y = .001; this.sneak = false; this.emote = null; } }
    else if (k === "duck") { if (!this.act) { this.sneak = !this.sneak; this.emote = null; } } else if (k === "eyes") this.eyes = !this.eyes; else if (k === "use") this.use(); else if (!this.act) { this.emote = { a: k, t: performance.now() }; }
  }
  move() { const h = this.held, s = this.stick; let r = (h.has("right") ? 1 : 0) - (h.has("left") ? 1 : 0) + s[0], f = (h.has("up") ? 1 : 0) - (h.has("down") ? 1 : 0) - s[1]; const l = hypot(r, f); if (l > 1) { r /= l; f /= l; } return [r, f, l]; }

  // ---------- what is in the way ----------
  /** Boxes on the floor plan [x0, z0, x1, z1, height]; rebuilt when the furniture changes. */
  solids() {
    const v = this.v, L = POLayout; if (this.sc === v.sc && this.boxes) return this.boxes; this.sc = v.sc; const B = [], door = (x, y) => L.DOORS.some(([a, b]) => a === x && b === y);
    for (let y = 2; y < 17; y++) for (const x of [7, 22]) if (!door(x, y)) B.push([x + .39, y, x + .61, y + 1, 2.1]);
    for (let x = 0; x < 30; x++) if ((x < 7 || x > 22) && !door(x, 9)) B.push([x, 9.39, x + 1, 9.61, 2.1]);
    B.push([7.39, 9, 7.61, 10, 2.1], [22.39, 9, 22.61, 10, 2.1]);
    const occ = v.o.scene.build.occ; for (const [k, id] of occ) { if (!v.o.blocked.has(k)) continue; const q = v.items.get(id), [x, y] = k.split(",").map(Number); if (!q || q.wall || q.it.type === "rug") continue; const b = q.boxes[0]; if (!b) { B.push([x, y, x + 1, y + 1, 1]); continue; } const c = [max(x, b.min.x), max(y, b.min.z), min(x + 1, b.max.x), min(y + 1, b.max.z), b.max.y]; if (c[2] - c[0] > .02 && c[3] - c[1] > .02) B.push(c); }
    this.boxes = B; this.seats = null; return B;
  }
  stuck(x, z) { return x < .2 || x > 29.8 || z < 2.2 || z > 17 || this.solids().some((b) => x > b[0] - .1 && x < b[2] + .1 && z > b[1] - .1 && z < b[3] + .1); }
  /** Slides along whatever is touched: pushed out of boxes and away from people. */
  push(x, z) {
    for (let n = 0; n < 3; n++) {
      x = clamp(x, R + .02, 30 - R - .02); z = clamp(z, 2.06 + R, 17 - R);
      for (const [a, b, c, d] of this.solids()) { const px = clamp(x, a, c), pz = clamp(z, b, d), dx = x - px, dz = z - pz, l = hypot(dx, dz); if (l >= R) continue; if (l > 1e-5) { x = px + dx / l * R; z = pz + dz / l * R; } else { const e = [[x - a, -1, 0], [c - x, 1, 0], [z - b, 0, -1], [d - z, 0, 1]].sort((p, q) => p[0] - q[0])[0]; x += e[1] * (e[0] + R); z += e[2] * (e[0] + R); } }
      if (this.y < 1) for (const p of this.v.people.values()) { if (!p.pos) continue; const dx = x - p.pos[0], dz = z - p.pos[1], l = hypot(dx, dz), m = R + .22; if (l < m) { const k = l > 1e-4 ? (m - l) / l : 0; x += dx * k; z += dz * k + (k ? 0 : m); } }
    } return [x, z];
  }
  /** How far the camera can go back from p before a wall is in the way. */
  clear(p, d, far) {
    let k = far; const cut = (t) => { if (t >= 0 && t < k) k = t; }; for (const [i, a, b] of [["x", .12, 29.88], ["y", .12, WALL_H - .12], ["z", 2.12, 16.92]]) { if (d[i] < -1e-6) cut((a - p[i]) / d[i]); else if (d[i] > 1e-6) cut((b - p[i]) / d[i]); }
    const over = this.over ||= POLayout.DOORS.map(([x, y]) => [x + (x === 7 || x === 22 ? .3 : 0), y + (x === 7 || x === 22 ? 0 : .3), x + (x === 7 || x === 22 ? .7 : 1), y + (x === 7 || x === 22 ? 1 : .7), 2.35, 1.9]); // the beams over the doors
    for (const b of [...this.solids(), ...over]) { if (b[4] < 1.6) continue; let t0 = 0, t1 = k; for (const [i, a, c] of [["x", b[0] - .1, b[2] + .1], ["z", b[1] - .1, b[3] + .1], ["y", b[5] || 0, b[4] + .06]]) { if (abs(d[i]) < 1e-6) { if (p[i] < a || p[i] > c) { t1 = -1; break; } continue; } const u = (a - p[i]) / d[i], w = (c - p[i]) / d[i]; t0 = max(t0, min(u, w)); t1 = min(t1, max(u, w)); } if (t1 > t0 && t0 > 0) cut(t0); }
    return max(.12, k - .06);
  }

  // ---------- what one can do here ----------
  places() {
    const o = this.v.o; if (this.seats && this.seatsFor === o.spots && this.freeFor === o.freeSeats) return this.seats; this.seatsFor = o.spots; this.freeFor = o.freeSeats;
    const all = o.spots.map((s) => ({ s, key: s.key, tx: s.tx, ty: s.ty, dir: s.dir, anim: s.anim, kind: s.group === "sofa" ? "sofa" : s.group === "stool" ? "stool" : s.meet ? "meet" : "", via: s.via }));
    for (const k of o.freeSeats) { const [tx, ty] = k.split(",").map(Number); all.push({ key: "desk:" + k, tx, ty, dir: "down", anim: "type", kind: "desk" }); } return this.seats = all;
  }
  find() {
    const o = this.v.o, dir = this.eyes ? this.cy : this.yaw; let best = null, bs = 1e9; const score = (x, z, reach, bonus) => { const dx = x - this.x, dz = z - this.z, l = hypot(dx, dz); if (l > reach) return 1e9; const off = l > .5 ? min(abs(turn(atan2(dx, dz) - dir)), abs(turn(atan2(dx, dz) - this.cy))) : 0; return off > 1.5 ? 1e9 : l + off * .7 - bonus; };
    for (const e of o.emps) { const p = this.v.people.get(e.id); if (!p?.pos) continue; const s = score(p.pos[0], p.pos[1], 2.0, .5); if (s < bs) { bs = s; best = { emp: e }; } }
    for (const q of this.places()) { if (o.emps.some((e) => (e.spot && e.spot.key === q.key) || (!e.path.length && e.tx === q.tx && e.ty === q.ty))) continue; const s = score(q.tx + .5, q.ty + .5, 1.55, isSeated(q.anim) ? .1 : 0); if (s < bs) { bs = s; best = { place: q }; } }
    return best;
  }
  use() {
    if (this.act) { if (this.act.done) this.rise(); return; } if (this.y > 0) return; const f = this.find(); if (!f) return;
    if (f.emp) { const e = f.emp, p = this.v.people.get(e.id); this.yaw = this.face = atan2(p.pos[0] - this.x, p.pos[1] - this.z); this.emote = null; if (document.pointerLockElement) document.exitPointerLock(); this.held.clear(); this.v.o.react(e.id); this.v.o.clickHandler?.(e.id); return; }
    const q = f.place, sit = isSeated(q.anim); this.sneak = false; this.emote = null; this.v.o.bossSpot = q.key; this.seat = q; this.act = { to: "seat", sit, t: 0, x0: this.x, z0: this.z, w0: this.yaw, x1: q.tx + .5, z1: q.ty + .5 + (q.kind === "sofa" ? .06 : 0), w1: YAW[q.dir] ?? 0, done: false }; this.back = [this.x, this.z];
  }
  rise() {
    const q = this.seat, a = this.act; if (!q || a.to !== "seat") return; let to = this.back; if (q.via) to = [q.via[0] + .5, q.via[1] + .5]; if (!a.sit) to = [this.x, this.z];
    if (this.stuck(...to)) { const c = Object.values(STEP).map(([x, y]) => [q.tx + x + .5, q.ty + y + .5]).find((p) => !this.stuck(...p)); if (c) to = c; }
    this.act = { to: "floor", sit: a.sit, t: 0, x0: this.x, z0: this.z, x1: to[0], z1: to[1], w0: this.yaw, w1: this.yaw, wait: a.sit ? .75 : 0 }; if (!a.sit) { this.act = null; this.free(); }
  }

  // ---------- one frame ----------
  update(t, dt) {
    const v = this.v; if (v.o.editing) { this.leave(); return; } if (this.theme !== v.o.theme) this.room(); for (const f of this.sky) f(t);
    const [r, f, l] = this.move(), run = this.held.has("run") || this.thumbRun, sy = sin(this.cy), sc = cos(this.cy); let o, sp = 0; const spd0 = this.sp;
    if (this.act) {
      const a = this.act; a.t += dt; const go = a.to === "seat" ? .42 : .55, k = clamp((a.t - (a.wait || 0)) / go, 0, 1), s = k * k * (3 - 2 * k), px = this.x, pz = this.z; this.x = a.x0 + (a.x1 - a.x0) * s; this.z = a.z0 + (a.z1 - a.z0) * s; this.yaw = a.w0 + turn(a.w1 - a.w0) * min(1, k * 1.3); this.vx = this.vz = 0; const vel = hypot(this.x - px, this.z - pz) / max(dt, .001);
      if (a.to === "seat") { if (k >= 1) a.done = true; o = k >= 1 || (a.sit && k > .72) ? { anim: this.seat.anim } : this.stride(vel, dt); }
      else { o = a.t < a.wait ? { anim: "stand", calm: true } : this.stride(vel, dt); if (k >= 1 && a.t > a.wait) { this.act = null; this.free(); } }
      this.y = 0; this.duck = ease(this.duck, 0, dt, 10);
    } else {
      if (l > .1) this.emote = null; const top = (this.sneak ? SNEAK : run ? RUN : WALK) * min(1, l), wx = (sy * f - sc * r) * top / max(min(1, l), .001) * min(1, l), wz = (sc * f + sy * r) * top / max(min(1, l), .001) * min(1, l), grip = this.y > 0 ? 1.6 : l > .1 ? 9 : 13;
      this.vx = ease(this.vx, l > .1 ? wx : 0, dt, grip); this.vz = ease(this.vz, l > .1 ? wz : 0, dt, grip); const x0 = this.x, z0 = this.z, n = Math.ceil(hypot(this.vx, this.vz) * dt / .1) || 1; for (let i = 0; i < n; i++) [this.x, this.z] = this.push(this.x + this.vx * dt / n, this.z + this.vz * dt / n);
      const rx = (this.x - x0) / dt, rz = (this.z - z0) / dt; sp = hypot(rx, rz); if (sp < hypot(this.vx, this.vz) * .7) { this.vx = rx; this.vz = rz; } // against a wall one does not run on the spot
      if (this.y > 0 || this.vy > 0) { this.vy -= GRAV * dt; this.y += this.vy * dt; if (this.y <= 0) { this.y = 0; this.land = clamp(-this.vy / JUMP, 0, 1); this.vy = 0; } } this.land = ease(this.land, 0, dt, 7);
      const want = this.eyes ? this.cy : l > .1 && sp > .2 ? atan2(this.vx, this.vz) : this.face ?? this.yaw, was = this.yaw; if (l > .1) this.face = null; const d = turn(want - this.yaw); this.yaw = turn(this.yaw + clamp(d * (1 - exp(-11 * dt)), -9 * dt, 9 * dt)); this.rv = ease(this.rv || 0, turn(this.yaw - was) / dt, dt, 12);
      this.duck = ease(this.duck, max(this.sneak ? 1 : 0, this.land * .55), dt, this.land > .2 ? 26 : 10); this.sp = ease(this.sp, sp, dt, 14);
      if (this.y > 0) o = { anim: "stand", calm: true, air: { k: clamp(this.vy / JUMP, -1, 1), go: clamp(sp / RUN, 0, 1) } }; else if (this.sp > .25) o = this.stride(this.sp, dt, (this.sp - spd0) / dt); else { const m = this.emote; if (m && t - m.t > 0 && performance.now() - m.t > 3600) this.emote = null; o = { anim: this.emote ? this.emote.a : "stand", calm: (this.idle = (this.idle || 0) + dt) < 5 }; }
      if (this.sp > .25) this.idle = 0; o.duck = this.duck;
    }
    const q = this.seat, kind = q ? q.kind || "desk" : "desk", root = this.body.root; let nearT = false; if (q && kind === "meet") { const [a, b] = STEP[q.dir]; nearT = v.o.blocked.has(q.tx + a + "," + (q.ty + b)); }
    v.o.bossAt = { x: (this.x - .5) * 32, y: (this.z - .5) * 32, sp: this.act ? 0 : this.sp };
    root.position.set(this.x, this.y, this.z); root.rotation.y = this.yaw; const P = pose(this.M, { t, seed: 77, walk: 0, seat: SEAT[kind], seatKind: kind, near: nearT, sipT: 1200, col: this.col, still: false, lift: this.y, ...o });
    // the head turns to where one looks, as far as a neck goes
    let hy = turn(this.cy - this.yaw); const mate = q && v.o.emps.find((e) => e.act && e.act.kind === "boss" && e.say && this.near(v.people.get(e.id)?.pos, 3.2)); if (mate) { const m = v.people.get(mate.id).pos; hy = clamp(turn(atan2(m[0] - this.x, m[1] - this.z) - this.yaw), -1.3, 1.3); } P.look = abs(hy) < 1.9 && !this.emote && !(q && q.anim === "read") ? [clamp(hy, -1, 1), clamp(this.cp - .1, -.45, .5)] : null; this.body.apply(P, dt); this.camera(dt); const T0 = performance.now(); if (!(T0 - this.asked < 120)) { this.asked = T0; this.target = this.act ? null : this.find(); this.tell(); }
  }
  stride(v, dt, acc = 0) { const s = max(.3, v); this.ph += s * dt / (strideOf(this.M.hip, s, 77) * this.M.step); return { anim: "walk", ph: this.ph, v: s, turn: clamp(this.rv || 0, -7, 7), acc: clamp(acc, -8, 8), run: clamp((s - 2.9) / 1.7, 0, 1) }; }
  camera(dt) {
    const c = this.v.cam, h = this._h ||= new T.Vector3(), d = this._d ||= new T.Vector3(), eyes = this.eyes, hidden = eyes || this.d < .5; document.body.classList.toggle("boss-eyes", eyes);
    const f = this._f ||= new T.Vector3(); f.set(sin(this.cy) * cos(this.cp), -sin(this.cp), cos(this.cy) * cos(this.cp)); this.body.at("head", h); this.hy = ease(this.hy ?? h.y, h.y, dt, eyes ? 30 : 14); for (const m of this.body.body.children) if (m.isMesh) { if (hidden) m.visible = false; else if (this.hid) this.body.show(); } if (this.body.gear) this.body.gear.visible = !hidden; this.hid = hidden;
    if (eyes) { c.position.set(h.x + sin(this.yaw) * .11, this.hy + .09, h.z + cos(this.yaw) * .11); const [x, z] = [clamp(c.position.x, .12, 29.88), clamp(c.position.z, 2.12, 16.92)]; c.position.x = x; c.position.z = z; h.copy(c.position).add(f); c.lookAt(h); return; }
    const chat = !this.act && this.sp < .3 && this.v.o.emps.some((e) => e.act && e.act.kind === "boss" && this.near(this.v.people.get(e.id)?.pos, 2.6)); this.tk = ease(this.tk || 0, chat ? 1 : 0, dt, 2.2); // over the shoulder while you talk to somebody
    const side = .34 * clamp(this.dist / 2.4, .3, 1) + .30 * this.tk, back = this.dist * (1 - .24 * this.tk); h.set(this.x, this.hy + .10, this.z); d.set(-cos(this.cy), 0, sin(this.cy)); h.addScaledVector(d, min(side, this.clear(h, d, side + .1))); d.copy(f).negate(); const far = this.clear(h, d, back); this.d = far < this.d ? ease(this.d, far, dt, 30) : ease(this.d, far, dt, 5); if (this.d > far) this.d = far; c.position.copy(h).addScaledVector(d, this.d); h.add(f); c.lookAt(h);
  }

  // ---------- on the screen ----------
  ui() {
    const el = this.el = document.createElement("div"); el.className = "boss-ui"; const b = (k, s, c = "") => `<button type="button" data-boss="${k}" class="${c}" title="${say(k)}" aria-label="${say(k)}">${s}</button>`;
    el.innerHTML = `<button type="button" class="boss-go" data-boss="enter" title="${say("enterTip")}"><span>🚶</span> ${say("enter")}</button><div class="boss-bar"><span class="boss-keys"></span>${b("eyes", "👁")}${b("dress", "👔")}${b("exit", "✕")}</div><div class="boss-tip" role="status" hidden></div><div class="boss-pad">${b("run", "🏃")}${b("duck", "⬇")}${b("jump", "⬆")}${b("use", "✋", "big")}</div><div class="boss-stick" hidden><i></i></div>`;
    el.querySelector(".boss-keys").innerHTML = [["WASD", "kMove"], ["Shift", "run"], [say("space"), "jump"], ["C", "duck"], ["E", "use"], ["V", "eyes"], ["1-3", "kEmote"], ["Esc", "kMouse"]].map(([k, s]) => `<kbd>${k}</kbd> ${say(s)}`).join(" ");
    this.v.wrap.appendChild(el); el.classList.toggle("coarse", this.coarse);
    el.addEventListener("click", (ev) => { const k = ev.target.closest("[data-boss]")?.dataset.boss; if (!k) return; ev.target.closest("button").blur(); if (k === "enter") this.enter(); else if (k === "exit") this.leave(); else if (k === "dress") this.dress(); else if (k === "run") { this.thumbRun = !this.thumbRun; ev.target.closest("button").classList.toggle("on", this.thumbRun); } else this.press(k); });
  }
  knob(p) { const s = this.el.querySelector(".boss-stick"); s.hidden = !p; if (!p) return; const r = this.v.hud.getBoundingClientRect(); s.style.left = p.x0 - r.left + "px"; s.style.top = p.y0 - r.top + "px"; s.firstChild.style.transform = `translate(${this.stick[0] * 34}px, ${this.stick[1] * 34}px)`; }
  tell() {
    const tip = this.el.querySelector(".boss-tip"); let s = ""; if (this.on) { const f = this.target, key = this.coarse ? "✋" : "E"; if (this.act?.done) s = `${key} · ${say(this.act.sit ? "standUp" : "stop")}`; else if (f?.emp && document.body.classList.contains("chat-open")) s = ""; else if (f?.emp) s = `${key} · ${say("talk", { name: String(f.emp.name || "").split(/\s+/)[0] })}`; else if (f?.place) { const a = f.place.anim; s = `${key} · ${say(isSeated(a) ? "sit" : a === "brew" ? "coffee" : a === "water" ? "water" : a === "read" ? "read" : a === "gaze" ? "gaze" : "useIt")}`; } else if (!this.locked && !this.coarse && !this.busy()) s = say("takeMouse"); }
    if (s !== this.last) { this.last = s; tip.textContent = s; tip.hidden = !s; }
  }
  hud(g) { if (!this.locked && !this.eyes) return; const x = this.v.W / 2, y = this.v.H / 2; g.fillStyle = this.target ? "#ffd166" : "rgba(255,255,255,.75)"; g.shadowColor = "rgba(0,0,0,.6)"; g.shadowBlur = 3; g.beginPath(); g.arc(x, y, this.target ? 3.5 : 2.2, 0, 7); g.fill(); g.shadowBlur = 0; }
  dress() {
    if (this.dlg) { this.closeLook(); return; } if (typeof CharEditor !== "function") return; if (document.pointerLockElement) document.exitPointerLock(); this.held.clear(); let l = this.look();
    const d = this.dlg = document.createElement("div"); d.className = "modal boss-look"; d.innerHTML = `<div class="modal-card"><div class="modal-head"><h2>${say("dress")}</h2><button type="button" class="icon-btn" data-x aria-label="${say("done")}">×</button></div><div class="boss-look-body"></div><div class="boss-look-foot"><button type="button" class="btn primary" data-x>${say("done")}</button></div></div>`; document.body.appendChild(d);
    d.addEventListener("click", (ev) => { if (ev.target === d || ev.target.closest("[data-x]")) this.closeLook(); });
    new CharEditor(d.querySelector(".boss-look-body"), l, (n) => { try { localStorage.setItem(LOOK_KEY, JSON.stringify(n)); } catch {} this.wear(n); });
  }
  closeLook() { if (this.dlg) { this.dlg.remove(); this.dlg = null; } }
}
