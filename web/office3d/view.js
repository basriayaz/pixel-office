// The 3D office. The simulation stays in web/office.js (class Office): this view takes over what draws and what reads the pointer, on the very same
// object, and hands it back when the pixel view is switched on again. The #office canvas stays on top as a see-through layer for balloons and bubbles.
import * as T from "../vendor/three.js";
import { glow } from "./surface.js";
import { Kit, dispose } from "./kit.js";
import { loadPeople, Person } from "./people.js";
import { pose, bodyOf, SEAT, isSeated } from "./poses.js";
import { dice } from "./face.js";
import { buildItem, blobMesh, blobsOf, deskExtras } from "./build.js";
import { SCREEN, chair } from "./furniture.js";
import { buildShell, surroundings, windowLight } from "./shell.js";
import { pane } from "./floors.js";
import { drawScreen } from "./screens.js";
import { overhead } from "./hud.js";
import { WALL_H } from "./decor.js";
import { Post } from "./post.js";
import { Boss } from "./boss.js";
const BACK = .14; // how far a chair rolls back when somebody turns round on it

const YAW = { down: 0, right: Math.PI / 2, up: Math.PI, left: -Math.PI / 2 }, STEP = { down: [0, 1], right: [1, 0], up: [0, -1], left: [-1, 0] }, still = () => REDUCED_MOTION.matches;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), V = (x, y, z) => new T.Vector3(x, y, z);
const FOV = 26, LIGHTS = 8, DEF = { yaw: 0, pitch: .84, zoom: 1, tx: 15, tz: 9.3 };
const tween = (a, b, dt, r) => a + (b - a) * (1 - Math.exp(-dt * r));

export function lightRig(scene, renderer, shadow = 4096) {
  const day = surroundings(renderer), night = surroundings(renderer, true); scene.environment = day;
  const sun = new T.DirectionalLight("#fff1de", 2.1); sun.position.set(6, 22, 24); sun.target.position.set(15, 0, 9); sun.castShadow = true;
  const c = sun.shadow.camera; c.left = -18; c.right = 18; c.top = 13; c.bottom = -13; c.near = 1; c.far = 60; sun.shadow.mapSize.set(shadow, shadow); sun.shadow.normalBias = .03; sun.shadow.bias = -.0002; sun.shadow.radius = 3;
  scene.add(sun, sun.target); const hemi = new T.HemisphereLight("#d6e4ff", "#b99f82", .35); scene.add(hemi); scene.environmentIntensity = .52; return { sun, hemi, day, night };
}

export class View3D {
  static async create(office) { await loadPeople(); return new View3D(office); }
  constructor(office) {
    this.o = office; this.hud = office.canvas; this.wrap = office.canvas.parentElement;
    const gl = this.gl = document.createElement("canvas"); gl.className = "office3d"; gl.setAttribute("aria-hidden", "true");
    const r = this.r = new T.WebGLRenderer({ canvas: gl, antialias: true, alpha: true, powerPreference: "high-performance" });
    r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.toneMapping = T.NeutralToneMapping; r.setClearAlpha(0); r.info.autoReset = true;
    gl.addEventListener("webglcontextlost", (e) => { e.preventDefault(); this.lost = true; }); gl.addEventListener("webglcontextrestored", () => { this.lost = false; });
    this.scene = new T.Scene(); const big = r.capabilities.maxTextureSize >= 8192; this.rig = lightRig(this.scene, r, big ? 4096 : 2048); this.beam = windowLight(this.scene);
    this.cam = new T.PerspectiveCamera(FOV, 1.6, .5, 160); this.v = { ...DEF }; this.g = { ...DEF }; try { Object.assign(this.g, JSON.parse(localStorage.getItem("po.cam3d") || "{}")); } catch {} this.v = { ...this.g };
    this.world = new T.Group(); this.wallG = new T.Group(); this.furn = new T.Group(); this.folk = new T.Group(); this.marks = new T.Group(); this.world.add(this.furn, this.wallG, this.folk, this.marks); this.scene.add(this.world);
    this.lamps = [...Array(LIGHTS)].map(() => { const l = new T.PointLight("#ffd9a0", 0, 7, 1.6); this.scene.add(l); return l; });
    this.post = new Post(); this.items = new Map(); this.people = new Map(); this.desks = new Map(); this.chairs = new Map(); this.ray = new T.Raycaster(); this.dpr = Math.min(1.6, window.devicePixelRatio || 1); this.slow = 0; this.level = 0; this.night = -1; this.power = 1;
    this.makeMarks(); this.makeConfetti(); this.boss = new Boss(this); this.listen();
  }

  // ---------- taking over / giving back ----------
  enable() { this.o.walkSpeed = 50; /* (px/s: an easy walk for people of this size; the flat office hurries more) */
    const o = this.o, me = this; if (this.on) return; this.on = true;
    this.wrap.insertBefore(this.gl, this.hud); document.body.classList.add("view-3d");
    Object.assign(o, {
      view3d: this, draw: (t) => me.frame(t), fit: () => me.fit(), placeRoomLabels: () => {}, toLogical: (ev, wall) => me.toLogical(ev, wall), hitTest: (ev) => me.hitPerson(ev),
      burst: (x, y, n = 40) => me.confetti(x, y, n), pick3d: (ev) => me.pick(ev),
    });
    o.particles = []; o.hovered = null; o.fit(); this.last = performance.now();
  }
  disable() { this.o.walkSpeed = 0;
    const o = this.o; if (!this.on) return; this.boss.leave(); this.on = false; this.endDrag();
    for (const k of ["view3d", "draw", "fit", "placeRoomLabels", "toLogical", "hitTest", "burst", "pick3d"]) delete o[k];
    this.gl.remove(); document.body.classList.remove("view-3d"); this.wrap.style.width = this.wrap.style.height = ""; for (const { el } of o.roomEls) el.style.display = ""; o.fit();
  }

  fit() {
    const o = this.o, stage = this.wrap.parentElement, cs = getComputedStyle(stage), roster = stage.querySelector(".roster"), bar = stage.querySelector(".layout-bar");
    const rh = roster && getComputedStyle(roster).display !== "none" ? Math.max(roster.offsetHeight, 36) + 14 : 0, bh = bar && !bar.hidden ? bar.offsetHeight + 12 : 0;
    this.W = Math.max(200, Math.floor(stage.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight))); this.H = Math.max(160, Math.floor(stage.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom) - rh - bh));
    this.wrap.style.width = this.W + "px"; this.wrap.style.height = this.H + "px"; this.resize();
    o.labelsEl.classList.toggle("compact", this.H < 420 || this.W < 720);
  }
  resize() {
    const d = this.dpr, h = Math.min(2, window.devicePixelRatio || 1); this.r.setPixelRatio(d); this.r.setSize(this.W, this.H, true);
    this.hud.width = Math.round(this.W * h); this.hud.height = Math.round(this.H * h); this.hud.style.width = this.W + "px"; this.hud.style.height = this.H + "px"; this.hd = h;
    this.cam.aspect = this.W / this.H; this.cam.updateProjectionMatrix();
    const was = DEF.pitch; DEF.pitch = +clamp(.84 + (1.9 - this.cam.aspect) * .32, .8, 1.12).toFixed(3); for (const v of [this.g, this.v]) if (Math.abs(v.pitch - was) < .002) v.pitch = DEF.pitch; // (a tall window looks down a little steeper)
    this.base = this.fitDistance();
  }
  /** How far away the whole office just fits (seen from the usual angle). */
  fitDistance() {
    const c = new T.PerspectiveCamera(FOV, this.cam.aspect), pts = []; for (const x of [-.4, 30.4]) for (const [y, z] of [[0, 17.7], [WALL_H + .1, 1.8], [0, 1.8]]) pts.push(V(x, y, z));
    let lo = 10, hi = 150; for (let i = 0; i < 22; i++) { const d = (lo + hi) / 2; this.place(c, { ...DEF }, d); c.updateMatrixWorld(); const ok = pts.every((p) => { const q = p.clone().project(c); return Math.abs(q.x) < .985 && Math.abs(q.y) < .97; }); if (ok) hi = d; else lo = d; } return hi;
  }
  place(c, v, d) { c.position.set(v.tx + Math.sin(v.yaw) * Math.cos(v.pitch) * d, .6 + Math.sin(v.pitch) * d, v.tz + Math.cos(v.yaw) * Math.cos(v.pitch) * d); c.lookAt(v.tx, .6, v.tz); }

  // ---------- pointer: orbit, pan, zoom ----------
  listen() {
    const w = this.wrap, P = this.ptr = new Map(), G = this.g, mine = (ev) => this.on && !this.boss.on && ev.target === this.hud;
    const editor = () => (this.o.editing && typeof layoutEditor !== "undefined" ? layoutEditor.overlay : null);
    w.addEventListener("pointerdown", (ev) => {
      if (!mine(ev)) return; this.moved = false; const ed = editor();
      if (ed && (ed.placing || (ev.button === 0 && !ev.shiftKey && !P.size && this.pick(ev)))) return; // the editor's
      if (ev.pointerType === "mouse" && ev.button === 1) ev.preventDefault();
      P.set(ev.pointerId, { x: ev.clientX, y: ev.clientY, x0: ev.clientX, y0: ev.clientY, pan: ev.button !== 0 || ev.shiftKey });
      try { this.hud.setPointerCapture(ev.pointerId); } catch {}
    }, true);
    w.addEventListener("pointermove", (ev) => {
      const p = P.get(ev.pointerId); if (!p || !this.on) return; const dx = ev.clientX - p.x, dy = ev.clientY - p.y;
      if (!this.moved && Math.hypot(ev.clientX - p.x0, ev.clientY - p.y0) < (ev.pointerType === "touch" ? 11 : 5)) return; this.moved = true; w.classList.add("orbiting");
      if (P.size === 2) { const [a, b] = [...P.values()], d0 = Math.hypot(a.x - b.x, a.y - b.y); p.x = ev.clientX; p.y = ev.clientY; const d1 = Math.hypot(a.x - b.x, a.y - b.y); G.zoom = clamp(G.zoom * d1 / Math.max(20, d0), .6, 5); this.pan(dx / 2, dy / 2); }
      else { p.x = ev.clientX; p.y = ev.clientY; if (p.pan) this.pan(dx, dy); else { G.yaw -= dx * .0055; G.pitch = clamp(G.pitch + dy * .0045, .16, 1.5); } }
      ev.stopPropagation(); this.nudge();
    }, true);
    const up = (ev) => { if (P.delete(ev.pointerId)) { if (this.moved) this.saveCam(); if (!P.size) w.classList.remove("orbiting"); } }; w.addEventListener("pointerup", up, true); w.addEventListener("pointercancel", up, true);
    w.addEventListener("click", (ev) => { if (mine(ev) && this.moved) { ev.stopPropagation(); ev.preventDefault(); } this.moved = false; }, true);
    w.addEventListener("contextmenu", (ev) => { if (mine(ev)) ev.preventDefault(); });
    w.addEventListener("dblclick", (ev) => { if (mine(ev) && !this.o.editing && !this.hitPerson(ev)) { const p = this.toLogical(ev); this.focus(p.x / 32, p.y / 32, G.zoom < 1.8 ? 2.6 : 1); } });
    w.addEventListener("wheel", (ev) => {
      if (!mine(ev)) return; ev.preventDefault(); const k = Math.exp(-clamp(ev.deltaY * (ev.deltaMode ? 24 : 1), -120, 120) * (ev.ctrlKey ? .009 : .0022)), z = clamp(G.zoom * k, .6, 5), at = this.floorAt(ev);
      if (at && z > G.zoom) { const f = 1 - G.zoom / z; G.tx = clamp(G.tx + (at.x - G.tx) * f, 0, 30); G.tz = clamp(G.tz + (at.z - G.tz) * f, 1, 17); } else if (z < G.zoom) { const f = clamp((G.zoom - z) / Math.max(.01, G.zoom - .9), 0, 1); G.tx += (DEF.tx - G.tx) * f; G.tz += (DEF.tz - G.tz) * f; }
      G.zoom = z; this.saveCam(); this.nudge();
    }, { passive: false });
  }
  endDrag() { this.ptr.clear(); this.wrap.classList.remove("orbiting"); }
  pan(dx, dy) { const G = this.g, k = this.base / G.zoom * Math.tan(FOV * Math.PI / 360) * 2 / this.H, x = -dx * k, z = -dy * k / Math.max(.35, Math.sin(G.pitch)); G.tx = clamp(G.tx + x * Math.cos(G.yaw) + z * Math.sin(G.yaw), 0, 30); G.tz = clamp(G.tz - x * Math.sin(G.yaw) + z * Math.cos(G.yaw), 1, 17); }
  focus(x, z, zoom) { Object.assign(this.g, zoom === 1 ? { tx: DEF.tx, tz: DEF.tz, zoom: 1 } : { tx: clamp(x, 0, 30), tz: clamp(z, 1, 17), zoom }); this.saveCam(); this.nudge(); }
  turn(d) { this.g.yaw += d; this.saveCam(); this.nudge(); }
  zoom(k) { this.g.zoom = clamp(this.g.zoom * k, .6, 5); this.saveCam(); this.nudge(); }
  resetCam() { const turns = Math.round(this.g.yaw / (2 * Math.PI)); Object.assign(this.g, DEF, { yaw: turns * 2 * Math.PI }); this.saveCam(); this.nudge(); }
  saveCam() { clearTimeout(this.sv); this.sv = setTimeout(() => { try { const g = this.g; localStorage.setItem("po.cam3d", JSON.stringify({ yaw: +(((g.yaw + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI).toFixed(3), pitch: +g.pitch.toFixed(3), zoom: +g.zoom.toFixed(3), tx: +g.tx.toFixed(2), tz: +g.tz.toFixed(2) })); } catch {} }, 400); }
  nudge() { if (still()) { this.v = { ...this.g }; this.frame(performance.now()); } } // (with reduced motion the loop runs slowly: draw at once)

  // ---------- from the screen into the office ----------
  aim(ev) { const r = this.hud.getBoundingClientRect(); this.ray.setFromCamera({ x: (ev.clientX - r.left) / r.width * 2 - 1, y: 1 - (ev.clientY - r.top) / r.height * 2 }, this.cam); return this.ray.ray; }
  floorAt(ev) { return this.aim(ev).intersectPlane(new T.Plane(V(0, 1, 0), 0), V(0, 0, 0)); }
  toLogical(ev, wall) { const ray = this.aim(ev); if (wall) { const p = ray.intersectPlane(new T.Plane(V(0, 0, 1), -2), V(0, 0, 0)); return p ? { x: p.x * 32, y: 40 } : { x: -9999, y: 40 }; } const p = ray.intersectPlane(new T.Plane(V(0, 1, 0), 0), V(0, 0, 0)); return p ? { x: p.x * 32, y: p.z * 32 } : { x: -9999, y: -9999 }; }
  hitPerson(ev) {
    const r = this.hud.getBoundingClientRect(), x = ev.clientX - r.left, y = ev.clientY - r.top; let best = null, bd = 1e9;
    for (const [id, p] of this.people) { if (!p.head) continue; const [hx, hy] = p.head, [fx, fy] = p.feet, dx = fx - hx, dy = fy - hy, k = clamp(((x - hx) * dx + (y - hy) * dy) / (dx * dx + dy * dy || 1), 0, 1), d = Math.hypot(x - hx - dx * k, y - hy - dy * k), R = Math.max(12, Math.hypot(dx, dy) * .24); if (d < R && p.depth + d * .01 < bd) { bd = p.depth + d * .01; best = id; } } return best;
  }
  /** The id of the piece of furniture under the pointer. */
  pick(ev) {
    const ray = this.aim(ev), hit = V(0, 0, 0); let best = null, bd = 1e9;
    for (const q of this.items.values()) { if (q.it.type === "rug" || (q.wall && (!this.wallG.visible || POLayout.TYPES[q.it.type].wall.ambient))) continue; for (const b of q.boxes) if (ray.intersectBox(b, hit)) { const d = hit.distanceTo(ray.origin); if (d < bd) { bd = d; best = q.it.id; } } }
    if (!best) for (const q of this.items.values()) if (q.it.type === "rug") for (const b of q.boxes) if (ray.intersectBox(b, hit)) best = q.it.id;
    return best;
  }
  project(x, y, z) { const v = this._v ||= V(0, 0, 0); v.set(x, y, z).project(this.cam); return [(v.x + 1) / 2 * this.W, (1 - v.y) / 2 * this.H, v.z]; }

  // ---------- the furniture follows office.scene ----------
  sync() {
    const o = this.o, sc = o.scene; if (sc === this.sc && o.theme === this.theme) return;
    const wallKey = o.theme + "|" + o.wallItems.some((i) => i.type === "dream_sky") + o.wallItems.some((i) => i.type === "cheese_pasture");
    if (wallKey !== this.shellKey) { this.shellKey = wallKey; if (this.shell) { this.world.remove(this.shell.group); dispose(this.shell.group); } this.shell = buildShell(o.theme, o.wallItems); this.world.add(this.shell.group); }
    const want = new Set();
    for (const it of sc.items) {
      const key = JSON.stringify([it.type, it.tx, it.ty, it.dir, it.v, it.skin || o.theme, o.theme === "default" || it.type !== "desk" ? "" : o.theme]), id = it.id; want.add(id); const old = this.items.get(id);
      if (old && old.key === key) { old.it = it; continue; } if (old) this.drop(id);
      const obj = buildItem(o.theme, it), wall = !!POLayout.TYPES[it.type].wall; (wall ? this.wallG : this.furn).add(obj); obj.updateMatrixWorld(true);
      const boxes = []; obj.traverse((m) => { if (m.isMesh) boxes.push(new T.Box3().setFromObject(m)); }); if (boxes.length > 1 && !wall) { const all = boxes.reduce((a, b) => a.union(b), new T.Box3()); boxes.length = 0; boxes.push(all); }
      this.items.set(id, { key, it, obj, wall, boxes, ticks: obj.userData.ticks || [], lamps: obj.userData.lamps || [] });
      if (it.type === "desk") this.addDesk(id, obj);
      const c = obj.userData.chair; if (c) { const dir = it.type === "desk" ? "down" : it.dir || POLayout.DEFAULT_DIR[it.type], four = c === obj; this.chairs.set(id, { o: c, x: c.position.x, z: c.position.z, at: it.tx + "," + it.ty, f: STEP[dir], rest: four ? .06 + (it.tx * 7 + it.ty * 3) % 5 * .025 : .16 + (it.tx * 5 + it.ty * 3) % 4 * .04, turn: four ? ((it.tx * 3 + it.ty) % 5 - 2) * .03 : ((it.tx * 3 + it.ty * 5) % 7 - 3) * .16, k: null }); }
    }
    for (const id of [...this.items.keys()]) if (!want.has(id)) this.drop(id);
    if (this.blob) { this.world.remove(this.blob); this.blob.geometry.dispose(); this.blob.material.dispose(); } this.world.add(this.blob = blobMesh([...this.shell.blobs, ...blobsOf(sc.items)]));
    const L = []; for (const q of this.items.values()) for (const l of q.lamps) L.push({ pos: l.pos.clone().add(q.obj.position), col: l.col, power: l.power }); L.sort((a, b) => b.power - a.power);
    const near = []; for (const l of L) { const n = near.find((m) => m.pos.distanceTo(l.pos) < 2.2); if (n) { n.power = Math.max(n.power, l.power) + .15; continue; } if (near.length < LIGHTS) near.push(l); }
    this.lamps.forEach((l, i) => { const n = near[i]; l.userData.power = n ? n.power : 0; if (n) { l.position.copy(n.pos); l.color.set(n.col); } });
    this.sc = sc; this.theme = o.theme; this.night = -1;
  }
  drop(id) { const q = this.items.get(id); q.obj.removeFromParent(); dispose(q.obj); this.items.delete(id); this.chairs.delete(id); const d = this.desks.get(id); if (d) { d.tex.dispose(); this.desks.delete(id); } }
  addDesk(id, obj) {
    const cv = document.createElement("canvas"); cv.width = 312; cv.height = 192; const tex = new T.CanvasTexture(cv); tex.colorSpace = T.SRGBColorSpace; const m = new T.Mesh(new T.PlaneGeometry(SCREEN.w, SCREEN.h), new T.MeshStandardMaterial({ color: 0, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: .95, roughness: .25 }));
    m.position.set(...SCREEN.at); m.rotation.set(-SCREEN.rx, Math.PI, 0, "YXZ"); obj.add(m); this.desks.set(id, { obj, cv, g: cv.getContext("2d"), tex, key: "" });
  }
  updateDesks(t) {
    const who = new Map(this.o.emps.filter((e) => e.seat.desk).map((e) => [e.seat.desk, e]));
    for (const [id, d] of this.desks) {
      const e = who.get(id), status = e ? e.status : "idle", kind = e ? workKind(e, t) : null, tt = still() ? 4000 : t, step = status === "working" ? Math.floor(tt / 130) : status === "waiting" ? Math.floor(tt / 400) : 0, key = [status, kind, step].join();
      if (key !== d.key) { d.key = key; d.g.setTransform(12, 0, 0, 12, 0, 0); drawScreen(d.g, status, kind, tt); d.tex.needsUpdate = true; }
      const col = e ? e.color : "#8b8f9e"; if (d.col !== col) { d.col = col; if (d.x) for (const o of Object.values(d.x)) { d.obj.remove(o); dispose(o); } d.x = deskExtras(col); for (const o of Object.values(d.x)) d.obj.add(o); }
      const seated = e && this.o.atSeat(e); d.x.mug.visible = !(seated && e.anim === "sip") && !(e && e.cup); d.x.papers.visible = kind === "read"; d.x.can.visible = !!e && isDeepFocus(e);
    }
    // somebody without a desk still gets a chair
    const loose = this.o.emps.filter((e) => e.seat.none).map((e) => e.seat.tx + "," + e.seat.ty), k = loose.join("|"); if (k !== this.looseKey) { this.looseKey = k; if (this.loose) { this.furn.remove(this.loose); dispose(this.loose); this.loose = null; } if (k) { const q = new Kit(); for (const s of loose) { const [x, y] = s.split(",").map(Number); chair(q, x + .5, y + .4); } this.furn.add(this.loose = q.finish()); } }
  }

  // ---------- chairs are pushed back to get up, and drawn in when somebody sits down ----------
  /** The seat somebody sits on, heads for or has just left: { x, z, f: which way it faces, out: where one stands before sitting down, chair, side }. */
  seatOf(p, e) {
    const far = (q) => Math.hypot(e.x / 32 - q.tx, e.y / 32 - q.ty), end = e.path.length ? e.path[e.path.length - 1] : e, to = [e.spot && isSeated(e.spot.anim) ? e.spot : null, e.seat && !e.seat.none ? e.seat : null].find((q) => q && end.tx === q.tx && end.ty === q.ty && far(q) < 1.7);
    const s = p.sat && far(p.sat) < (to && to !== p.sat ? .9 : 1.7) ? p.sat : to; if (!s) { p.sat = p.side = null; return null; }
    if (s !== p.sat) { p.sat = s; p.side = null; }
    const f = STEP[s.dir || "down"], k = s.tx + "," + s.ty, kind = s.group || "desk", q = { x: s.tx + .5, z: s.ty + .5, f, out: null, k, chair: kind === "desk" || kind === "meet" };
    if (kind === "sofa") q.out = [f[0] * .56, f[1] * .56]; else if (kind === "stool" && s.via) { const v = e.via && e.spot === s ? (p.via = e.via) : p.via && Math.hypot(p.via[0] - s.tx, p.via[1] - s.ty) < 1.1 ? p.via : s.via; q.out = [(v[0] - s.tx) * .40, (v[1] - s.ty) * .40]; }
    if (q.chair) { // round the chair on the side one comes from or goes to
      const l = (x, y) => (x - s.tx) * f[1] - (y - s.ty) * f[0], here = l(e.x / 32, e.y / 32); if (Math.abs(here) > .3) p.side = Math.sign(here); else if (!p.side) { const n = e.path.find((a) => l(a.tx, a.ty)); if (n) p.side = Math.sign(l(n.tx, n.ty)); }
      q.side = p.side || 1;
    } return q;
  }
  /** Two who meet pass each other on the right; round somebody who stands there. */
  sidestep(p, e, dt) {
    let to = 0; const n = e.path[0], s = p.step ||= { v: 0, x: 0, z: 0 };
    if (n && !still()) {
      const dx = (n.px ?? n.tx) - e.x / 32, dz = (n.py ?? n.ty) - e.y / 32, l = Math.hypot(dx, dz); if (l > .05) { s.x = -dz / l; s.z = dx / l; }
      if (e.path.length > 1) for (const [id, q] of this.people) if (q !== p && q.pos) {
        const o = this.o.emps.find((x) => x.id === id); if (!o || (!o.path.length && isSeated(o.anim))) continue;
        const rx = q.pos[0] - e.x / 32 - .5, rz = q.pos[1] - e.y / 32 - .5, a = rx * s.z - rz * s.x, b = rx * s.x + rz * s.z; if (a < -.3 || a > 1.9 || Math.abs(b) > .75) continue;
        if (o.path.length) { const m = q.step || s; if (m.x * s.x + m.z * s.z < .3) to = .30; } else to = b > .1 ? -.34 : .34;
      }
    }
    s.v = Math.abs(to - s.v) < .001 ? to : tween(s.v, to, dt, 3.2); return [s.x * s.v, s.z * s.v];
  }
  /** Whoever sits on a swivel chair turns to the one they talk to, chair and all. */
  swivel(p, e, go, dt) {
    let to = 0; const a = e.act, s = p.seat; if (a && a.sits && s && s.chair && !e.path.length && !p.body.act && p.pos) {
      const q = a.kind === "boss" ? this.boss.on && [this.boss.x, this.boss.z] : this.people.get(a.partner)?.pos; if (q) { let y = Math.atan2(q[0] - go.x, q[1] - go.z) - go.yaw; y = Math.atan2(Math.sin(y), Math.cos(y)); if (Math.abs(y) > 2.7 && p.sw) y = Math.abs(y) * Math.sign(p.sw); to = Math.sign(y) * clamp(Math.abs(y) - .25, 0, e.spot ? .8 : a.kind === "chat" ? 1.0 : 1.5); }
    }
    // the eyes and the head first (lookFor), then the chair, setting off and stopping softly
    if (still()) { p.sv = 0; return p.sw = to; } const x = (p.sw || 0) - to; if (Math.abs(x) < .002 && Math.abs(p.sv || 0) < .01) { p.sv = 0; return p.sw = to; } if (to && !p.sw && (p.sd = (p.sd || 0) + dt) < .35) return 0; p.sd = 0;
    const r = 4.2, k = Math.exp(-r * dt), v = p.sv || 0, w = (v + r * x) * dt; p.sv = (v - r * w) * k; return p.sw = to + (x + w) * k;
  }
  moveChairs(dt) {
    const used = new Map(), mark = (s, body, x, z) => { if (!s || !s.chair) return; const d = Math.hypot(x - s.x, z - s.z), a = body.act, soft = (v) => { v = clamp(v, 0, 1); return v * v * (3 - 2 * v); }; used.set(s.k, a ? (a.up ? soft((a.t - .28) / .42) : 1 - soft((a.t - .18) / .55)) : body.was ? 0 : d < 1.5 ? 1 : null); };
    const turned = new Map(); for (const p of this.people.values()) if (p.sw && p.seat) turned.set(p.seat.k, p.sw);
    for (const p of this.people.values()) if (p.pos) mark(p.seat, p.body, p.pos[0], p.pos[1]);
    const b = this.boss; if (b && b.on && b.seat) mark({ k: b.seat.tx + "," + b.seat.ty, x: b.seat.tx + .5, z: b.seat.ty + .5, chair: ["desk", "meet"].includes(b.seat.kind) }, b.body, b.x, b.z);
    for (const c of this.chairs.values()) {
      const u = used.get(c.at), sw = turned.get(c.at) || 0, to = u === undefined || u === null ? c.rest : Math.max(u * .46, BACK * Math.min(1, Math.abs(sw))), ry = u === undefined || u === null ? c.turn : sw, was = c.k; if (was === null || still()) { c.k = to; c.r = ry; } else { c.k = tween(c.k, to, dt, u === undefined || u === null ? 3 : 16); c.r = sw ? ry : tween(c.r, ry, dt, 5); }
      if (c.k === was && c.r === c.o.rotation.y) continue; if (Math.abs(c.k - to) < .0005) c.k = to; if (Math.abs(c.r - ry) < .001) c.r = ry;
      if (c.o.userData.item) { const s = Math.sin(c.r), q = Math.cos(c.r); c.o.position.set(c.x + .5 - .5 * q - .5 * s - c.f[0] * c.k, 0, c.z + .5 + .5 * s - .5 * q - c.f[1] * c.k); } else c.o.position.set(c.x - c.f[0] * c.k, 0, c.z - c.f[1] * c.k); c.o.rotation.y = c.r;
    }
  }

  // ---------- the people follow office.emps ----------
  updatePeople(t, dt) {
    const o = this.o, seen = new Set(), items = this.items;
    for (const e of o.emps) {
      seen.add(e.id); let p = this.people.get(e.id); const lookKey = e.look && JSON.stringify(e.look) + e.color;
      if (!p) { p = { body: new Person(), yaw: YAW[e.dir] || 0 }; p.body.root.rotation.y = p.yaw; this.folk.add(p.body.root); this.people.set(e.id, p); }
      if (p.lookKey !== lookKey) { p.lookKey = lookKey; p.body.wear(e.look || { skin: "#f1c9a5", hair: "#3b2a20", hairStyle: "short", top: e.color, bottom: "#2f3548" }, e.color); p.M = bodyOf(p.body); }
      const lv = o.lifeVis(e, t), sp = e.spot && !e.path.length && e.tx === e.spot.tx && e.ty === e.spot.ty ? e.spot : null, kind = sp ? (sp.group === "sofa" ? "sofa" : sp.group === "stool" ? "stool" : sp.group === "meet" ? "meet" : "") : "desk";
      const [ox, oz] = this.sidestep(p, e, dt), go = p.body.move({ x: e.x / 32 + .5 + ox, z: e.y / 32 + .5 + oz, yaw: YAW[e.dir] ?? 0, anim: e.anim, t, dt, seed: e.seed, still: still(), seat: p.seat = this.seatOf(p, e) }), { x, z } = go; p.yaw = go.yaw + this.swivel(p, e, go, dt); // (people.js: the body gets up, sets off, rounds corners and stops like a body)
      let near = false; if (kind === "meet") { const [vx, vy] = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] }[e.dir]; near = o.blocked.has(e.tx + vx + "," + (e.ty + vy)); }
      p.lift = tween(p.lift || 0, -lv.lift / 32, dt, 30); const back = p.seat && p.seat.chair ? BACK * Math.min(1, Math.abs(p.sw)) : 0; p.body.root.position.set(x - (back && p.seat.f[0] * back), p.lift, z - (back && p.seat.f[1] * back) + (p.sofa = tween(p.sofa || 0, kind === "sofa" && e.anim !== "walk" ? .06 : 0, dt, 6))); p.body.root.rotation.y = p.yaw;
      if (p.act !== e.act) { p.act = e.act; }
      const talk = lv.talk || (!!e.say && t <= e.say.until && !lv.laugh && (t - (p.sayT ??= t)) < 2200); if (!e.say) p.sayT = null;
      const P = pose(p.M, { glasses: !!(e.look && e.look.glasses && e.look.glasses !== "none"), anim: e.anim, t, seed: e.seed, walk: e.walkDist / 32, seat: SEAT[kind || "desk"], seatKind: kind, near, sipT: e.sipping ? performance.now() - e.sipping : 1200, ...deskLifeOpts(e, t), talk, laugh: lv.laugh, lk: lv.lk, lt: lv.lt, col: e.color, still: still(), at: e.act?.t0, speaks: !e.path.length && (e.meet ? e.status === "working" : talk && (e.anim === "sit" || e.anim === "sitfree")), mug: !!e.cup, turned: Math.abs(p.sw || 0), says: e.say && p.sayT != null && !still() ? (t - p.sayT) / 900 : null, attend: !!e.act && (e.act.kind === "boss" || e.act.kind === "chat"), ease: e.ease && !still() && t - e.ease.t0 < 3200 && !e.act && !e.path.length ? [e.ease.kind, (t - e.ease.t0) / 3200] : null, greet: e.act && e.act.greet && !still() ? (t - e.act.greet) / 1800 : null, hand: !!e.meet && !!e.hand, sick: e.status === "sick", lift: p.lift, ...go.o });
      P.look = still() ? null : this.lookFor(e, p, t, lv); if (P.look && P.look.nice) { P.face.smile = Math.max(P.face.smile, .55); P.face.squint = Math.max(P.face.squint, .2); P.face.up += .18; P.face.down *= .3; P.face.press *= .3; }
      p.body.setDeep(isDeepFocus(e) && (e.look || {}).accessory !== "headphones"); p.body.apply(P, still() ? 1 : dt);
      const h = p.body.at("head", this._h ||= V(0, 0, 0)); p.head = this.project(h.x, h.y + .52, h.z); p.feet = this.project(x, 0, z); p.depth = h.distanceTo(this.cam.position); p.pos = [x, z]; p.eye = h.y + .12;
    }
    for (const [id, p] of this.people) if (!seen.has(id)) { p.body.remove(); this.people.delete(id); }
  }

  /** Whom or what somebody looks at: [to their left, down] in radians, or null = wherever the pose wants. */
  lookFor(e, p, t, lv) {
    const o = this.o; if (["doze", "dozefree", "yawn", "read", "paper", "brew", "water"].includes(e.anim) || e.micro || lv.laugh > .4) return null;
    let to = null, nice = false, bend = 1; const other = (id) => { const q = this.people.get(id); return q && q.pos ? q : null; };
    if (o.hovered === e.id || (o.selected === e.id && e.status !== "working")) { if (p.greet === undefined) p.greet = t; if (t - p.greet < 6000) { const c = this.cam.position; to = [c.x, c.y, c.z]; nice = t - p.greet < 2600; } } else p.greet = undefined; // you point at them: they look up at you
    if (!to && this.boss.on && this.boss.near(p.pos, e.act && e.act.kind === "boss" ? 4 : 3.2) && !(p.met && t - p.met.t > 5200 && t - p.met.at < 20000 && !(e.act && e.act.kind === "boss") && dice(e.seed, Math.floor(t / 2600), 9) < .55) && (e.status !== "working" || (this.boss.near(p.pos, 1.8) && !(p.met && t - p.met.t > 2600)))) { const b = this.boss, k = p.met && t - p.met.at < 20000 ? p.met : (p.met = { t }); k.at = t; to = [b.x, b.eyeY(), b.z]; nice = t - k.t < 2400; bend = .9; } // the boss walks by
    if (!to && e.act && (e.act.partner || e.act.victim)) { const q = other(e.act.partner || e.act.victim); if (q) to = [q.pos[0], q.eye || 1.5, q.pos[1]]; if (to && dice(e.seed, Math.floor(t / 1700), 5) < .18) return null; } // and away for a moment
    if (!to && !e.path.length && e.status === "idle") for (const x of o.emps) if (x.errand && x.errand.visit && x.errand.victim === e.id && x.path.length < 4) { const q = other(x.id); if (q) to = [q.pos[0], q.eye || 1.5, q.pos[1]]; } // somebody is coming over
    if (!to && e.meet && !e.path.length) { let s = null; for (const x of o.emps) if (x !== e && x.meet && x.status === "working" && !x.path.length) s = x; if (!s) for (const x of o.emps) if (x !== e && x.meet && x.hand) s = x; if (!s) { const l = o.emps.filter((x) => x !== e && x.meet); if (l.length) s = l[Math.floor(dice(e.seed, Math.floor(t / 2900), 6) * l.length)]; } const q = s && other(s.id); if (q) to = [q.pos[0], q.eye || 1.3, q.pos[1]]; }
    if (!to && !e.path.length && (e.status === "idle" || (e.anim === "type" && !isDeepFocus(e)))) { // somebody walks past, laughs or cheers
      const i = Math.floor(t / 2600), w = e.anim === "type" ? .25 : .7; if (dice(e.seed, i, 7) < w) { let best = 3.6; for (const x of o.emps) { if (x === e) continue; const q = other(x.id); if (!q) continue; const busy = x.anim === "walk" || (x.laughing && x.laughing.t0 < t) || (x.act && ["cheer", "hop"].includes(x.act.kind)); if (!busy) continue; const D = Math.hypot(q.pos[0] - p.pos?.[0], q.pos[1] - p.pos?.[1]); if (D < best) { best = D; to = [q.pos[0], q.eye || 1.5, q.pos[1]]; bend = .8; } } }
    }
    if (!to || !p.pos) return null; const dx = to[0] - p.pos[0], dz = to[2] - p.pos[1], D = Math.hypot(dx, dz) || 1; let y = Math.atan2(dx, dz) - p.yaw; y = ((y + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; if (Math.abs(y) > (nice ? 2.3 : 1.7)) return null;
    const L = [y * bend, Math.atan2((p.eye || 1.4) - to[1], D)]; L.nice = nice; return L;
  }

  // ---------- rings, editor marks, events, confetti ----------
  makeMarks() {
    const ring = (r0, r1, c, a) => { const m = new T.Mesh(new T.RingGeometry(r0, r1, 48), new T.MeshBasicMaterial({ color: c, transparent: true, opacity: a, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.position.y = .02; m.visible = false; m.renderOrder = 3; this.marks.add(m); return m; };
    this.sel = ring(.42, .5, "#ffd166", .95); this.hov = ring(.42, .47, "#ffffff", .7); this.pulses = [0, 1, 2, 3].map(() => ring(.46, .52, "#ffffff", 1));
    this.edit = new T.Group(); this.marks.add(this.edit);
    const pts = []; for (const [x, y] of POLayout.floorTiles()) pts.push([x, y]); const P = []; for (const [x, y] of pts) { const q = (a, b, c, d) => P.push(a, .012, b, a, .012, d, c, .012, d, a, .012, b, c, .012, d, c, .012, b); q(x, y, x + 1, y + .022); q(x, y, x + .022, y + 1); }
    const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(P, 3)); this.grid = new T.Mesh(g, new T.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: .2, depthWrite: false })); this.grid.renderOrder = 2; this.edit.add(this.grid);
    this.cells = new T.InstancedMesh(new T.PlaneGeometry(.94, .94).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ transparent: true, opacity: .5, depthWrite: false }), 64); this.cells.renderOrder = 3; this.cells.frustumCulled = false; this.edit.add(this.cells);
    this.spotDots = new T.InstancedMesh(new T.CircleGeometry(.09, 16).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ color: "#ffd166", transparent: true, opacity: .9, depthWrite: false }), 200); this.spotDots.renderOrder = 3; this.spotDots.frustumCulled = false; this.edit.add(this.spotDots);
  }
  updateMarks(t) {
    const o = this.o, put = (m, id) => { const p = id && this.people.get(id); m.visible = !!p; if (p) { m.position.x = p.pos[0]; m.position.z = p.pos[1]; } }; put(this.sel, o.selected); put(this.hov, o.hovered && o.hovered !== o.selected && !o.editing ? o.hovered : null); let n = 0;
    for (const e of o.emps) if (e.pulse) { const q = (performance.now() - e.pulse.t0) / 900; if (q >= 1 || still()) { e.pulse = null; continue; } const m = this.pulses[n++]; if (!m) break; m.visible = true; m.position.x = e.x / 32 + .5; m.position.z = e.y / 32 + .5; m.scale.setScalar(1 + q * 1.4); m.material.opacity = 1 - q; m.material.color.set(e.pulse.col); } for (; n < 4; n++) this.pulses[n].visible = false;
    // the layout editor
    const ed = o.editing && typeof layoutEditor !== "undefined" ? layoutEditor.overlay : null; this.edit.visible = !!ed && !ed.comparing; this.ed = ed; const M = new T.Matrix4(), C = new T.Color();
    const dim = ed ? o.editorDim : null; if (dim !== this.dim) { const f = (id, on) => { const q = this.items.get(id); if (q) q.obj.visible = on; }; f(this.dim, true); f(dim, false); this.dim = dim; }
    const gh = ed && !ed.comparing ? ed.ghost : null, gk = gh ? JSON.stringify([gh.item, o.theme]) : ""; if (gk !== this.ghostKey) { this.ghostKey = gk; if (this.ghost) { this.ghost.removeFromParent(); dispose(this.ghost); this.ghost = null; } if (gh) { this.ghost = buildItem(o.theme, gh.item); this.marks.add(this.ghost); } } if (this.ghost && !still()) this.ghost.position.y = .06 + .03 * Math.sin(t / 260);
    if (!this.edit.visible) return; let i = 0; const cell = (x, y, c, wall) => { if (i >= 64) return; if (wall) M.makeRotationX(Math.PI / 2).setPosition(x + .5, 1.1 + y * 1.0, 2.03); else M.makeTranslation(x + .5, .03, y + .5); this.cells.setMatrixAt(i, M); this.cells.setColorAt(i++, C.set(c)); };
    const isWall = (it) => !!POLayout.TYPES[it.type].wall, paint = (it, c) => { for (const [x, y] of POLayout.tilesOf(it)) cell(x, isWall(it) ? y : y, c, isWall(it)); };
    if (gh) paint(gh.item, gh.res.ok ? "#4ade80" : "#f87171"); else { const s = ed.selected && o.scene.items.find((q) => q.id === ed.selected); if (s) paint(s, "#ffd166"); if (ed.hover && !ed.dragging && POLayout.floorTiles().some(([x, y]) => x === ed.hover.tx && y === ed.hover.ty)) cell(ed.hover.tx, ed.hover.ty, "#ffffff"); }
    this.cells.count = i; this.cells.instanceMatrix.needsUpdate = true; if (this.cells.instanceColor) this.cells.instanceColor.needsUpdate = true;
    if (this.dotsFor !== o.spots) { this.dotsFor = o.spots; let j = 0; for (const s of o.spots.slice(0, 100)) { this.spotDots.setMatrixAt(j++, M.makeTranslation(s.tx + .5, .035, s.ty + .5)); if (s.via) { M.makeScale(.5, 1, .5).setPosition(s.via[0] + .5, .035, s.via[1] + .5); this.spotDots.setMatrixAt(j++, M); } } this.spotDots.count = j; this.spotDots.instanceMatrix.needsUpdate = true; }
  }
  updateEvent(t) {
    const ev = this.o.evt; if (ev !== this.evt) {
      this.evt = ev; if (this.evtO) { this.evtO.removeFromParent(); dispose(this.evtO); this.evtO = null; }
      if (ev && ev.site) {
        const k = new Kit(), s = ev.site;
        if (ev.kind === "pizza") { k.box(.72, .035, .72, 1, .79, .5, "#b98a52", "paper", { r: .01 }); k.tilt(1, .8, .14, -1.9, 0, 0, (k) => k.box(.72, .02, .72, 0, 0, -.36, "#c79a5f", "paper", { r: .008 })); k.cyl(.32, .32, .035, 1, .825, .5, "#d99a4a", "cloth", { n: 32 }); k.cyl(.285, .285, .012, 1, .852, .5, "#ffd766", "satin", { n: 32 }); for (let i = 0; i < 9; i++) k.cyl(.042, .042, .01, 1 + Math.cos(i * 2.4) * (.07 + i * .02), .862, .5 + Math.sin(i * 2.4) * (.07 + i * .02), "#d9432f", "satin"); for (let i = 0; i < 6; i++) k.rod([1, .866, .5], [1 + Math.cos(i * 1.047) * .3, .866, .5 + Math.sin(i * 1.047) * .3], .004, "#c9862f", "matte"); }
        else if (ev.kind === "cake") { k.cyl(.36, .36, .02, 1, .775, .5, "#ffffff", "gloss", { n: 32 }); k.cyl(.3, .3, .2, 1, .795, .5, "#f4a8c0", "satin", { n: 40, r: .03 }); k.cyl(.305, .305, .05, 1, .96, .5, "#ffffff", "satin", { n: 40, r: .022 }); k.cyl(.19, .19, .13, 1, 1.0, .5, "#f4a8c0", "satin", { n: 32, r: .02 }); k.cyl(.195, .195, .04, 1, 1.1, .5, "#ffffff", "satin", { n: 32, r: .018 }); for (let i = 0; i < 12; i++) k.ball(.03, 1 + Math.cos(i / 12 * 6.283) * .26, 1.02, .5 + Math.sin(i / 12 * 6.283) * .26, "#e8413a", "gloss", { n: 8 }); for (let i = 0; i < 5; i++) { const a = i / 5 * 6.283, x = 1 + Math.cos(a) * .11, z = .5 + Math.sin(a) * .11; k.cyl(.012, .012, .12, x, 1.135, z, ["#61afef", "#ffd166", "#4ade80", "#c678dd", "#ff8c42"][i], "satin"); k.part(x, 1.255, z, (q) => q.lathe([[0, 0], [.013, .012], [.006, .045], [0, .055]], 0, 0, 0, "#ffc14d", "glow", { n: 8, glow: 2.4 }), (o, t) => o.scale.set(1, still() ? 1 : 1 + .25 * Math.sin(t / 80 + i), 1)); } }
        else { for (let i = 0; i < 7; i++) k.box(.21, .006, .29, .2 + (i * .53) % 1.7, .004 + i * .001, 1.15 + (i * .37) % .6, "#ffffff", "paper", { r: .001, ry: i * 1.3 }); k.box(.5, .006, .3, 1, .72, .98, "#ffffff", "paper", { r: .001, rx: .9 }); for (let i = 0; i < 5; i++) k.part(1, 1, .4, (q) => q.ball(.1, 0, 0, 0, "#8b8b90", "glass", { n: 10 }), (o, t) => { const p = still() ? i / 5 : (t / 2200 + i / 5) % 1; o.position.set(1 + Math.sin(p * 6 + i) * .14, .98 + p * 1.1, .4); o.scale.setScalar(.5 + p * 1.6); }); k.part(1, 1.75, .45, (q) => { q.slab([[-.26, 0], [.26, 0], [0, .46]], .05, 0, 0, 0, "#ffcf4d", "softglow", { b: .02, glow: .7 }); q.box(.045, .17, .01, 0, .15, .03, "#2b2200", "matte"); q.box(.045, .045, .01, 0, .07, .03, "#2b2200", "matte"); }, (o, t) => { o.position.y = 1.75 + (still() ? 0 : .05 * Math.sin(t / 300)); o.rotation.y = still() ? 0 : .3 * Math.sin(t / 700); }); }
        this.evtO = k.finish(); this.evtO.position.set(s.tx, 0, s.ty); this.furn.add(this.evtO);
      }
    } if (this.evtO) for (const f of this.evtO.userData.ticks) f(t);
  }
  makeConfetti() { this.conf = []; const m = this.confM = new T.InstancedMesh(new T.PlaneGeometry(.075, .05), new T.MeshBasicMaterial({ side: T.DoubleSide }), 360); m.count = 0; m.frustumCulled = false; this.world.add(m); }
  confetti(x, y, n) { if (still()) return; for (let i = 0; i < n * 1.6 && this.conf.length < 360; i++) { const a = Math.random() * 6.283, s = .4 + Math.random() * 1.7; this.conf.push({ p: V(x / 32, 1.5, y / 32), v: V(Math.cos(a) * s, 3 + Math.random() * 3, Math.sin(a) * s), r: V(Math.random() * 6, Math.random() * 6, 0), w: V(Math.random() * 9 - 4, Math.random() * 9 - 4, 0), life: 2.6 + Math.random() * 1.6, c: CONFETTI[i % CONFETTI.length] }); } }
  updateConfetti(dt) { const c = this.conf, m = this.confM; if (!c.length && !m.count) return; const M = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(), C = new T.Color(); let i = 0; this.conf = c.filter((p) => { p.life -= dt; if (p.life <= 0) return false; if (p.p.y > .02) { p.v.y -= 6.5 * dt; p.v.multiplyScalar(1 - 1.1 * dt); p.p.addScaledVector(p.v, dt); p.r.addScaledVector(p.w, dt); } else p.p.y = .02; const s = Math.min(1, p.life * 2); M.compose(p.p, q.setFromEuler(e.set(p.p.y > .02 ? p.r.x : -Math.PI / 2, p.r.y, 0)), V(s, s, s)); m.setMatrixAt(i, M); m.setColorAt(i++, C.set(p.c)); return true; }); m.count = i; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }

  light(t) {
    const n = nightDarkness() / NIGHT_MAX, ev = this.o.evt; let p = 1; if (ev && ev.kind === "blackout") { const d = performance.now() - ev.t0, fl = !still() && d < 900 && Math.floor(d / 120) % 2 === 0; p = d < 4200 ? (fl ? .5 : 0) : clamp((d - 4200) / 800, 0, 1); }
    const { sun, hemi, day, night } = this.rig, beam = this.beam, mode = this.shell.mode, h = Math.round((mode === "sky" ? 22 : mode === "pasture" ? 10.5 : poHour()) * 12) / 12, dark = h < 6 || h > 19.5, at = dark ? ((h + 4.5) % 24) / 10.5 : (h - 6) / 13.5;
    if (n === this.night && p === this.power && h === this.hour) return; this.night = n; this.power = p; const k = .22 + .78 * p, mix = (a, b) => a + (b - a) * n, low = dark ? 0 : 1 - clamp(Math.sin(at * Math.PI) * 1.35, 0, 1);
    if (h !== this.hour) { this.hour = h; beam.userData.aim(at); sun.position.x = 6 + 18 * at; } // the sun wanders from left to right; low in the morning and evening it is golden
    sun.intensity = mix(2.1, .62) * k; sun.color.set("#fff1de").lerp(new T.Color("#ffd9ae"), low * .55).lerp(new T.Color("#9db4ff"), n * .85); hemi.intensity = mix(.35, .3) * k; hemi.color.set("#d6e4ff").lerp(new T.Color("#7f93e0"), n); this.scene.environment = n > .5 ? night : day; this.scene.environmentIntensity = mix(.52, .42) * k; glow.value = p * mix(1, 1.15);
    beam.intensity = dark ? .55 : mix(5.2, .4) * clamp(Math.sin(at * Math.PI) * 5, 0, 1); beam.color.set(dark ? "#a9bdff" : "#ffe9c8").lerp(new T.Color("#ffb877"), low * .8); pane.value.set(dark ? "#7f97d8" : "#dcebff").lerp(new T.Color("#ffc48c"), low * .6).multiplyScalar(dark ? .8 : 3.8); for (const m of this.shell.panes) m.emissiveIntensity = dark ? .95 : 1.25;
    for (const l of this.lamps) l.intensity = l.userData.power * mix(1.1, 6.5) * p; this.scene.traverse((m) => { if (m.userData.powered) { m.material.emissiveIntensity = (m.userData.lum ??= m.material.emissiveIntensity) * p; } }); for (const d of this.desks.values()) d.obj.traverse((m) => { if (m.material?.emissiveMap === d.tex) m.material.emissiveIntensity = .95 * (.06 + .94 * p); });
  }

  // ---------- one frame ----------
  frame(t) {
    if (!this.on || this.lost) return; const o = this.o, now = performance.now(), raw = (now - (this.last || now)) / 1000, dt = clamp(raw, .001, .1); this.last = now;
    if (o.editing && typeof layoutEditor !== "undefined" && !layoutEditor.themeOk()) return;
    this.sync(); const v = this.v, g = this.g; for (const k in v) v[k] = still() ? g[k] : tween(v[k], g[k], dt, 11); if (this.boss.on) this.boss.update(t, dt); if (!this.boss.on) this.place(this.cam, v, this.base / v.zoom); this.cam.updateMatrixWorld(); const inside = this.boss.on;
    const behind = !inside && this.cam.position.z < 1.9; this.shell.back.visible = this.wallG.visible = !behind; this.shell.front.visible = behind;
    this.light(t); const tt = still() ? 5000 : t; for (const f of this.shell.ticks) f(tt); for (const q of this.items.values()) for (const f of q.ticks) f(tt);
    this.updateDesks(t); this.updatePeople(t, dt); this.moveChairs(dt); this.updateMarks(t); this.updateEvent(t); this.updateConfetti(dt); this.castShadows(); this.post.render(this.r, this.scene, this.cam); this.drawHud(t); this.labels(); this.pace(raw);
  }
  /** Shadows cost as much as the picture itself: the sun's are drawn every other frame, those of the light from the windows in between. */
  castShadows() {
    const n = this.nth = (this.nth || 0) + 1, all = n < 3 || still(), sun = this.rig.sun.shadow, beam = this.beam.shadow; sun.autoUpdate = beam.autoUpdate = this.r.shadowMap.autoUpdate = false;
    if (all || n % 2) sun.needsUpdate = true; if (this.beam.intensity > 0 && (all || n % 4 === 2)) beam.needsUpdate = true; this.r.shadowMap.needsUpdate = sun.needsUpdate || beam.needsUpdate;
  }
  /** Keeps it fluid on small graphics chips: no corner shade first, then fewer pixels, then a coarser shadow. */
  pace(raw) { if (raw <= 0 || raw > .25 || document.hidden || still()) return; this.avg = tween(this.avg || raw, raw, 1, .05); this.fr = (this.fr || 0) + 1; if (this.fr < 90) return; if (this.avg > .042) { this.fr = 0; this.level++; if (this.post.on) this.post.on = false; else if (this.dpr > 1) { this.dpr = Math.max(1, this.dpr - .5); this.resize(); } else if (this.level < 6) { const s = this.rig.sun.shadow; if (s.mapSize.x > 1024) { s.mapSize.multiplyScalar(.5); s.map?.dispose(); s.map = null; } else if (this.dpr > .75) { this.dpr = .75; this.resize(); } } } }
  drawHud(t) {
    const g = this.hud.getContext("2d"), o = this.o, still0 = still(); g.setTransform(this.hd, 0, 0, this.hd, 0, 0); g.clearRect(0, 0, this.W, this.H);
    const occ = new Map(o.emps.filter((e) => e.spot && !e.path.length).map((e) => [e.spot.key, e.spot.group || e.spot.key])), tile = Math.abs(this.project(this.v.tx + .5, 0, this.v.tz)[0] - this.project(this.v.tx - .5, 0, this.v.tz)[0]) || 30, s = clamp(tile / 40, .62, 1.35);
    if (!this.ed || !this.ed.comparing) for (const e of [...o.emps].sort((a, b) => (this.people.get(b.id)?.depth || 0) - (this.people.get(a.id)?.depth || 0))) { const p = this.people.get(e.id); if (p && p.head && p.head[2] < 1 && p.head[0] > -30 && p.head[0] < this.W + 30 && p.head[1] > -40 && p.head[1] < this.H + 30) overhead(g, o, e, p.head, this.boss.on ? clamp(5.5 / p.depth, .45, 1.15) : s, t, occ, this.W, still0); }
    if (this.boss.on) this.boss.hud(g); if (this.ed) this.drawEditor(g, this.ed); if (o.offline) { g.fillStyle = "rgba(10,12,20,.5)"; g.fillRect(0, 0, this.W, this.H); }
  }
  drawEditor(g, ed) {
    g.textAlign = "center"; g.textBaseline = "middle";
    if (ed.comparing) { const s = window.t("ui.layout.savedLabel"); g.font = '700 14px "IBM Plex Mono", monospace'; const w = g.measureText(s).width + 28; g.fillStyle = "rgba(20,21,28,.88)"; g.beginPath(); g.roundRect(this.W / 2 - w / 2, 16, w, 30, 8); g.fill(); g.fillStyle = "#ffd166"; g.fillText(s, this.W / 2, 31.5); return; }
    g.font = '700 11px "IBM Plex Mono", monospace'; for (const d of this.o.scene.build.desks) { const e = this.o.emps.find((q) => q.seat.desk === d.id), s = e ? String(e.name || "").split(/\s+/)[0] : ""; if (!s) continue; const [x, y] = this.project(d.tx + .5, .8, d.ty + 1.9), w = g.measureText(s).width + 16; g.fillStyle = "rgba(20,21,28,.85)"; g.beginPath(); g.roundRect(x - w / 2, y - 9, w, 18, 5); g.fill(); g.fillStyle = e.color || "#ffd166"; g.fillRect(x - w / 2 + 3, y - 5, 3, 10); g.fillStyle = "#f5f0e6"; g.fillText(s, x + 3, y + .5); }
    const now = performance.now(); for (const f of ed.fx) { const k = (now - f.t0) / 750; if (k < 0 || k > 1) continue; const wall = f.cy < 64, [x, y] = this.project(f.cx / 32, wall ? 2 : .3, wall ? 2 : f.cy / 32); g.globalAlpha = 1 - k; g.fillStyle = f.gold ? "#ffd166" : "#f5f0e6"; for (let i = 0; i < 14; i++) { const a = i / 14 * 6.283 + k * 1.2, r = 14 + k * 52; g.beginPath(); g.arc(x + Math.cos(a) * r, y + Math.sin(a) * r * .65, 4 * (1 - k * .5), 0, 7); g.fill(); } g.globalAlpha = 1; }
  }
  labels() {
    const o = this.o, hide = o.editing;
    for (const e of o.emps) { const el = o.labelEls.get(e.id), p = this.people.get(e.id); if (!el || !p) continue; let [x, y] = p.feet; if (o.atSeat(e)) { const c = [[-1, 1.05], [2, 1.05], [-1, 1.9], [2, 1.9]].map(([a, b]) => this.project(e.seat.tx + a, .02, e.seat.ty + b)); x = this.project(e.seat.tx + .5, 0, e.seat.ty + 1.45)[0]; y = Math.max(y, ...c.map((q) => q[1])) - 4; } else y += 5; let far = false; if (this.boss.on) { [x, y] = p.head; y -= 20; far = !!e.say || !this.boss.near(p.pos, 3.4); } /* walking through the office: the names of those around you, over their heads */ el.style.left = x.toFixed(1) + "px"; el.style.top = y.toFixed(1) + "px"; el.style.display = (this.boss.on ? p.head : p.feet)[2] < 1 && !hide && !far ? "" : "none"; el.classList.toggle("selected", e.id === o.selected); }
    for (const { r, el } of o.roomEls) { const low = r.y1 >= 16, mid = r.x0 === 8, a = this.project(mid ? 11 : (r.x0 + r.x1 + 1) / 2, low ? -.16 : 0, low ? 17.4 : r.y1 + .5), top = !this.boss.on && Math.cos(this.v.yaw) > .3; el.style.display = top && a[2] < 1 ? "" : "none"; el.style.left = a[0].toFixed(1) + "px"; el.style.top = a[1].toFixed(1) + "px"; }
  }
}
