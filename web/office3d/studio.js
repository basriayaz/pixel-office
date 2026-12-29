// A small photo studio: 3D portraits, furniture pictures, office previews, and the turning figure of the character editor.
import * as T from "../vendor/three.js";
import { loadPeople, buildLook, Person } from "./people.js";
import { pose, bodyOf, SEAT } from "./poses.js";
import { buildItem, blobMesh, blobsOf } from "./build.js";
import { buildShell } from "./shell.js";
import { dispose } from "./kit.js";
import { lightRig } from "./view.js";

const V = (x, y, z) => new T.Vector3(x, y, z);
const lookOf = (e) => e.look || { skin: "#f1c9a5", hair: "#3b2a20", hairStyle: "short", top: e.color, bottom: "#2f3548" };
function stage(shadow, o = {}) {
  const cv = document.createElement("canvas"), r = new T.WebGLRenderer({ canvas: cv, antialias: true, alpha: true, ...o }); r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.toneMapping = T.NeutralToneMapping; r.setClearAlpha(0);
  const scene = new T.Scene(), rig = lightRig(scene, r, shadow); return { cv, r, scene, rig };
}
const keyLight = (sun, k) => { sun.position.set(-2.2 * k, 4.6 * k, 5 * k); sun.target.position.set(0, 1 * k, 0); const c = sun.shadow.camera, s = 2.2 * k; c.left = c.bottom = -s; c.right = c.top = s; c.far = 14 * k; c.updateProjectionMatrix(); };

export async function createStudio() {
  await loadPeople();
  const S = stage(1024), { r, scene, rig, cv } = S, cam = new T.PerspectiveCamera(20, 1, .1, 200), cache = new Map(), queue = []; let timer = 0, model = null, liveFig = null;
  const shoot = (w, h, c = cam) => { r.setPixelRatio(1); r.setSize(w, h, false); c.aspect = w / h; c.updateProjectionMatrix(); r.render(scene, c); return cv.toDataURL(); };
  const keep = (k, url) => { cache.set(k, url); if (cache.size > 600) cache.delete(cache.keys().next().value); return url; };
  /** Fits the camera around a box, looking from the given side. */
  const frame = (box, dir, aspect, pad = 1.06) => {
    const c = box.getCenter(V(0, 0, 0)), pts = []; for (const x of [box.min.x, box.max.x]) for (const y of [box.min.y, box.max.y]) for (const z of [box.min.z, box.max.z]) pts.push(V(x, y, z)); cam.aspect = aspect; cam.updateProjectionMatrix();
    let lo = .5, hi = 190; for (let i = 0; i < 24; i++) { const d = (lo + hi) / 2; cam.position.copy(dir).normalize().multiplyScalar(d).add(c); cam.lookAt(c); cam.updateMatrixWorld(); if (pts.every((p) => { const q = p.clone().project(cam); return Math.abs(q.x) * pad < 1 && Math.abs(q.y) * pad < 1 && q.z < 1; })) hi = d; else lo = d; }
    cam.position.copy(dir).normalize().multiplyScalar(hi).add(c); cam.lookAt(c); cam.updateMatrixWorld();
  };
  const YAW = { down: .3, right: Math.PI / 2 - .15, up: Math.PI + .2, left: -Math.PI / 2 + .15 };

  function portrait(e, scale = 3, full = false, dir = "down", anim = "stand") {
    const look = lookOf(e), color = e.color || look.top || "#61afef", k = JSON.stringify(["p", look, color, full, dir, anim, full ? scale : 0]), hit = cache.get(k); if (hit) return hit;
    if (!buildLook(look, color).ready) return null; model ||= new Person(); model.wear(look, color); scene.add(model.root); model.root.rotation.y = YAW[dir] ?? 0;
    const P0 = pose(bodyOf(model), { anim, t: 5000, seed: 0, walk: .3, seat: SEAT.desk, seatKind: "desk", still: true, sipT: 1200, col: color }); if (anim === "stand") { P0.face.smile = Math.max(P0.face.smile, .42); P0.face.squint = .16; P0.face.up += .06; if (!full) P0.look = [-(YAW[dir] ?? 0) * .9, 0]; } model.cur = null; model.apply(P0, 1); model.root.updateMatrixWorld(true);
    keyLight(rig.sun, 1); const hd = model.at("head", V(0, 0, 0)), w = full ? 34 * scale * 2 : 204, h = full ? 55 * scale * 2 : 162;
    if (full) { const y = anim === "type" ? .92 : 1.08; cam.fov = 14; cam.position.set(0, y + .55, 9.9); cam.lookAt(0, y, 0); } else { const y = hd.y + (model.N.lidL.y - model.N.head.y) * model.sc - .035; cam.fov = 10.6; cam.position.set(hd.x, y + .12, hd.z + 3.35); cam.lookAt(hd.x, y, hd.z); }
    const url = shoot(w, h); scene.remove(model.root); return keep(k, url);
  }
  function thumb(theme, type, skin) {
    const T0 = POLayout.TYPES[type], it = { id: "thumb", type, tx: 0, ty: 0, dir: POLayout.DEFAULT_DIR[type], v: 1, ...(skin ? { skin } : {}) }, g = new T.Group(), o = buildItem(theme, it); g.add(o); for (const f of o.userData.ticks || []) f(5000);
    let w = 288, h = 216, dir = V(-.55, .62, 1);
    if (T0.wall) { // on a bit of its theme's wall
      const W = (THEMES[T0.wall.theme] || THEMES[theme] || THEMES.default).wall, n = T0.wall.w || 6; o.position.set(T0.wall.ambient && type !== "gothic_cobwebs" ? -8 : 0, 0, 0);
      const m = (a, b, d, c, y) => { const q = new T.Mesh(new T.BoxGeometry(a, b, d), new T.MeshStandardMaterial({ color: c, roughness: .9 })); q.position.set(n / 2, y, -d / 2); q.receiveShadow = true; g.add(q); }; if (type !== "dream_sky" && type !== "cheese_pasture") m(n + .2, 2.5, .1, W.face, 1.75);
      if (T0.wall.ambient && (type === "dream_sky" || type === "cheese_pasture")) { const s = buildShell(theme, [{ type }]); s.group.position.set(-8.2, 0, -2); g.add(s.back); s.back.position.set(-8.2, 0, -2); for (const f of s.ticks) f(5000); }
      scene.add(g); g.updateMatrixWorld(true); keyLight(rig.sun, 1.6); rig.sun.target.position.set(n / 2, 1.8, 0); rig.sun.position.set(n / 2 - 2, 5.5, 6); h = Math.round(Math.max(120, Math.min(260, 288 * 2.1 / Math.min(n, 4)))); cam.fov = 18; const box = new T.Box3(V(.02, .8, 0), V(n - .02, 2.92, .1)); frame(box, V(-.12, .08, 1), w / h, 1);
    } else {
      scene.add(g); g.updateMatrixWorld(true); const box = new T.Box3().setFromObject(g), s = box.getSize(V(0, 0, 0)), c = box.getCenter(V(0, 0, 0)); if (type === "rug") dir = V(0, 1.6, 1); if (type !== "rug") g.add(blobMesh(blobsOf([it])));
      const k = Math.max(s.x, s.y, s.z) / 2.2; keyLight(rig.sun, Math.max(.8, k * 1.2)); rig.sun.position.add(c); rig.sun.target.position.copy(c); cam.fov = 18; if (s.y > s.x * 1.2) { w = 216; h = 264; } frame(box, dir, w / h, 1.08);
    }
    const url = shoot(w, h); scene.remove(g); dispose(g); rig.sun.target.position.set(0, 1, 0); return url;
  }
  function office(theme) {
    const items = POLayout.scene(null, ["a", "b", "c", "d"], theme, 0).items, walls = items.filter((i) => POLayout.TYPES[i.type].wall), sh = buildShell(theme, walls), g = new T.Group(); g.add(sh.group); for (const f of sh.ticks) f(5000);
    for (const it of items) { const o = buildItem(theme, it); for (const f of o.userData.ticks || []) f(5000); g.add(o); } g.add(blobMesh([...sh.blobs, ...blobsOf(items)])); scene.add(g); g.updateMatrixWorld(true);
    const s = rig.sun, c = s.shadow.camera; s.position.set(6, 22, 24); s.target.position.set(15, 0, 9); c.left = -18; c.right = 18; c.top = 13; c.bottom = -13; c.far = 60; c.updateProjectionMatrix();
    cam.fov = 24; frame(new T.Box3(V(-.3, 0, 1.8), V(30.3, 2.6, 17.6)), V(0, 1.12, 1), 960 / 544, 1); const url = shoot(640, 363); scene.remove(g); dispose(g); return url;
  }
  const keyOf = (name, a) => (name === "renderThemePreview" ? "o:" + a[0] : "t:" + a.join(":"));
  const work = () => { timer = 0; const j = queue.shift(); if (!j) return; if (j.name === "portraitOf") { const e = j.args[0], L = lookOf(e); buildLook(L, e.color || L.top || "#61afef").load().then(() => { const url = portrait(...j.args); if (url) j.done(url); }); if (queue.length) timer = setTimeout(work, 12); return; } const k = keyOf(j.name, j.args); let url = cache.get(k); if (!url) { try { url = keep(k, j.name === "renderThemePreview" ? office(j.args[0]) : thumb(...j.args)); } catch (err) { console.error("[3d] picture", k, err); } } if (url) j.done(url); if (queue.length) timer = setTimeout(work, 12); };
  return {
    portrait, cached: (name, args) => cache.get(keyOf(name, args)), later(name, args, done) { queue.push({ name, args, done }); if (!timer) timer = setTimeout(work, 30); },
    live(el, e) { if (!el) return; liveFig ||= new Figure(); liveFig.show(el, e); }, rest() { queue.length = 0; if (liveFig) liveFig.stop(); },
  };
}

/** The figure in the character editor: it follows the pointer with its eyes, comes close for the face and the hair, and likes its new looks; drag to turn it. */
class Figure {
  constructor() {
    const { cv, r, scene, rig } = stage(1024); Object.assign(this, { cv, r, scene }); cv.className = "ce-live"; cv.title = t("ui.view3d.turn"); keyLight(rig.sun, 1); this.p = new Person(); scene.add(this.p.root); this.cam = new T.PerspectiveCamera(15, 1, .1, 50); this.yaw = .35; this.to = .35;
    const m = new T.Mesh(new T.CircleGeometry(.72, 48).rotateX(-Math.PI / 2), new T.ShadowMaterial({ opacity: .28 })); m.receiveShadow = true; scene.add(m); scene.add(blobMesh([[0, 0, .95, .75, .5]]));
    let x = null; cv.onpointerdown = (ev) => { x = ev.clientX; cv.setPointerCapture(ev.pointerId); }; cv.onpointermove = (ev) => { if (x !== null) { this.to += (ev.clientX - x) * .012; x = ev.clientX; } }; cv.onpointerup = cv.onpointercancel = () => { x = null; };
    this.near = 0; this.mouse = null; addEventListener("pointermove", (ev) => { if (!this.run) return; const b = cv.getBoundingClientRect(); this.mouse = { x: (ev.clientX - b.left - b.width / 2) / Math.max(200, innerWidth * .4), y: (ev.clientY - b.top - b.height * .3) / Math.max(200, innerHeight * .5), t: performance.now() }; }, { passive: true });
    this.tick = (now) => { if (!this.run) return; if (!this.cv.isConnected) { this.run = false; return; } requestAnimationFrame(this.tick); this.draw(now); };
  }
  show(el, e) { const look = lookOf(e); if (this.cv.parentElement !== el) el.appendChild(this.cv); el.classList.add("has-live"); const key = JSON.stringify(look); if (this.key && this.key !== key) this.glad = performance.now(); this.key = key; this.p.wear(look, e.color || look.top); this.M = bodyOf(this.p); this.col = e.color; this.close = el.dataset.close === "1"; if (!this.run) { this.run = true; this.t0 = performance.now(); this.last = this.t0; requestAnimationFrame(this.tick); } }
  stop() { this.run = false; this.cv.parentElement?.classList.remove("has-live"); this.cv.remove(); }
  draw(now) {
    const w = this.cv.clientWidth, h = this.cv.clientHeight; if (!w || !h) return; if (w !== this.w || h !== this.h) { this.w = w; this.h = h; this.r.setPixelRatio(Math.min(2, window.devicePixelRatio || 1)); this.r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); }
    const dt = Math.min(.1, (now - this.last) / 1000), still = REDUCED_MOTION.matches; this.last = now; this.yaw += (this.to - this.yaw) * (1 - Math.exp(-dt * 12)); this.p.root.rotation.y = this.yaw;
    this.near += ((this.close ? 1 : 0) - this.near) * (still ? 1 : 1 - Math.exp(-dt * 6)); const k = this.near, lerp = (a, b) => a + (b - a) * k, eye = this.M.eye, tan = Math.tan(this.cam.fov * Math.PI / 360), far = Math.max(1.26, .62 / this.cam.aspect) / tan, by = Math.max(.235, .165 / this.cam.aspect) / tan;
    this.cam.position.set(0, lerp(1.5, eye + .06), lerp(far, by)); this.cam.lookAt(0, lerp(1.07, eye - .012), 0);
    const P = pose(this.M, { anim: "stand", t: now, seed: 3, walk: 0, seat: SEAT.desk, still, laugh: 0, talk: false, lk: "", lt: 0 }), m = this.mouse && now - this.mouse.t < 5000 ? this.mouse : null, turned = ((this.yaw + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
    if (!still) { if (Math.abs(turned) < 1.5) P.look = m ? [Math.max(-.7, Math.min(.7, m.x * .8)) - turned, Math.max(-.3, Math.min(.35, m.y * .45))] : [-turned, .02]; const g = this.glad ? (now - this.glad) / 1600 : 1; if (g < 1) { const q = Math.sin(g * Math.PI); P.face.smile = Math.max(P.face.smile, .75 * q); P.face.squint += .35 * q; P.face.up += .35 * q; P.headPitch += .05 * Math.sin(g * Math.PI * 4); } }
    P.face.smile = Math.max(P.face.smile, .42); P.face.squint = Math.max(P.face.squint, .12); P.hx *= 1 - k; P.side *= 1 - k; P.hipRoll *= 1 - k;
    this.p.apply(P, still ? 1 : dt); this.r.render(this.scene, this.cam);
  }
}
