// An Arellah woman in the 3D office. The office keeps working out its own (now unseen) body; her 101 bones follow it every frame:
// turned like it, with hands and feet brought to the very same places, so typing, sitting, walking and looking around all carry over.
import * as T from "../vendor/three.js";
import { Person } from "./people.js";
import { WOMEN, woman } from "./faces.js";

const Q = () => new T.Quaternion(), V = () => new T.Vector3(), I = Q(), P0 = "CC_Base_", X = new T.Vector3(1, 0, 0), SOLE = .016, HEIGHT = 1.80;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
let base = null, loading = null; const CLIP = {};
/** Recorded walking and waiting (Mixamo) on or off: M while you walk through the office. */
export const MIX = { on: true };
window.addEventListener("keydown", (ev) => { if (ev.code !== "KeyM" || ev.repeat || ev.metaKey || ev.ctrlKey || /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName || "") || document.activeElement?.isContentEditable) return; MIX.on = !MIX.on; if (typeof toast === "function") toast(MIX.on ? "Yürüyüş: Mixamo" : "Yürüyüş: ofisin kendi hareketi"); });
 const made = new Map();
export const loadArellah = () => loading ||= new T.GLTFLoader().loadAsync(new URL("../arellah/arellah.glb", import.meta.url).href).then((g) => {
  base = g.scene; const hair = [];
  for (const [k, n] of [["walk", "yuruyus"], ["stand", "bekleme"]]) { const c = g.animations.find((a) => a.name === n), rot = new Map(); let hip = null; for (const t of c.tracks) { const m = /^CC_Base_(.+)\.(quaternion|position)$/.exec(t.name); if (!m) continue; if (m[2] === "quaternion") rot.set(m[1], t.createInterpolant()); else if (m[1] === "Hip") hip = t.createInterpolant(); } CLIP[k] = { dur: c.duration, rot, hip }; }
  base.traverse((o) => { if (!o.isMesh) return; o.frustumCulled = false; const m = o.material, n = m.name; o.castShadow = !/Eyelash|Scalp|Base_Tr|Cornea/.test(n); o.receiveShadow = true;
    if (/^(Hair_Transparency|Female_Angled_Transparency)/.test(n)) { m.transparent = false; m.alphaTest = .44; m.side = T.DoubleSide; m.roughness = .62; m.depthWrite = true; m.normalMap = null; m.color.setScalar(.8); hair.push(o); }
    else if (/Eyelash|Base_Transparency|Scalp/.test(n)) { m.transparent = true; m.depthWrite = false; m.alphaTest = 0; m.roughness = .8; }
    else if (/^Std_Skin|Nails/.test(n)) m.roughness = .55; else if (/^Std_(Eye|Cornea)_/.test(n)) m.roughness = .12; else if (/^W_/.test(n)) m.side = T.DoubleSide;
    for (const k of ["map", "normalMap"]) if (m[k]) m[k].anisotropy = 8; });
  for (const o of hair) { o.receiveShadow = false; const f = o.clone(); f.material = o.material.clone(); f.name = o.name + "_yumusak"; Object.assign(f.material, { transparent: true, alphaTest: .02, depthWrite: false }); f.castShadow = false; f.renderOrder = 2; f.bind(o.skeleton, o.bindMatrix); o.parent.add(f); }
});
export const arellahReady = () => !!base;

const STRIDE = 1.67; // metres she covers in one cycle of the recorded walk
const FINGER = ["Index", "Mid", "Ring", "Pinky"];
export class Arellah extends Person {
  constructor(which = 0) { super(); this.which = which; this.fit = new T.Group(); this.root.add(this.fit); }
  wear(look, color) { super.wear(look, color); if (!this.rig) this.build(); this.match(); }
  show() { super.show(); this.hide(); }
  hide() { for (const m of this.meshes) m.visible = false; if (this.gear) this.gear.visible = false; if (this.cans) this.cans.visible = false; }
  build() {
    if (!made.has(this.which)) made.set(this.which, woman(base, WOMEN[this.which])); const g = this.model = T.cloneSkinned(made.get(this.which)); this.fit.add(g); this.faces = []; let sk = null;
    g.traverse((o) => { if (o.isSkinnedMesh) { sk ||= o.skeleton; if (o.morphTargetDictionary) this.faces.push(o); } }); g.updateMatrixWorld(true);
    const m = new T.Matrix4(), s = V(), all = sk.bones.map((b, i) => { const r = { b, n: b.name.replace(P0, ""), p: V(), q: Q(), D: Q(), g: V() }; m.copy(sk.boneInverses[i]).invert().decompose(r.p, r.q, s); return r; }), at = new Map(all.map((r) => [r.b, r]));
    this.rig = Object.fromEntries(all.map((r) => [r.n, r])); this.order = []; const go = (r) => { if (r.done) return; r.up = at.get(r.b.parent) || null; if (r.up) go(r.up); r.done = true; r.inHead = !!r.up && (r.up.n === "Head" || r.up.inHead); this.order.push(r); }; all.forEach(go);
    // the parts above the skeleton (armature node): bones are written in its space
    const inv = g.matrixWorld.clone().invert(), top = this.order[0].b.parent; this.topInv = inv.multiply(top.matrixWorld).invert(); this.topQ = Q(); { const s = V(); this.topInv.decompose(V(), this.topQ, s); this.unit = s.x; } // (her bones are written in centimetres)
    for (const r of this.order) { r.off = r.up ? r.p.clone().sub(r.up.p) : r.p.clone(); r.b.scale.setScalar(1); if (r.up) r.b.position.copy(r.off).applyQuaternion(r.up.q.clone().invert()).multiplyScalar(this.unit); }
  }
  /** How a bone of hers lies compared with the office body's at rest. */
  match() {
    const R = this.rig, N = this.N, dir = (a, b) => b.clone().sub(a).normalize(), arc = (a, b) => Q().setFromUnitVectors(a, b), A = this.al = {}, mat = (f, s) => { const z = V().crossVectors(f, s).normalize(), y = V().crossVectors(z, f); return Q().setFromRotationMatrix(new T.Matrix4().makeBasis(f, y, z)); };
    const tall = this.sc * this.look.S.top; this.k = tall / HEIGHT; this.fit.scale.setScalar(this.k);
    for (const s of ["L", "R"]) {
      const r = (n) => R[s + "_" + n].p, j = (n) => N[n + s];
      A["Upperarm" + s] = arc(dir(r("Upperarm"), r("Forearm")), dir(j("arm"), j("fore"))); A["Forearm" + s] = arc(dir(r("Forearm"), r("Hand")), dir(j("fore"), j("hand")));
      A["Thigh" + s] = arc(dir(r("Thigh"), r("Calf")), dir(j("thigh"), j("shin"))); A["Calf" + s] = arc(dir(r("Calf"), r("Foot")), dir(j("shin"), j("foot")));
      const flat = (v) => { v.y = 0; return v.normalize(); }; A["Foot" + s] = arc(flat(dir(r("Foot"), r("ToeBase"))), flat(dir(j("foot"), j("toe"))));
      const kn = V(); for (const f of FINGER) kn.add(r(f + "1")); kn.multiplyScalar(.25); const H = this.hands[s]; (this.kn ||= {})[s] = kn.clone().sub(r("Hand"));
      A["Hand" + s] = mat(H.fwd, H.side).multiply(mat(this.kn[s].clone().normalize(), dir(r("Pinky1"), r("Index1"))).invert());
      FINGER.forEach((f, i) => { const a = i + 1; A[f + "1" + s] = arc(dir(r(f + "1"), r(f + "2")), dir(j("f" + a), j("g" + a))); A[f + "2" + s] = arc(dir(r(f + "2"), r(f + "3")), dir(j("g" + a), j("e" + a))); });
      A["Thumb1" + s] = arc(dir(r("Thumb1"), r("Thumb2")), dir(j("th"), j("tp"))); A["Thumb2" + s] = arc(dir(r("Thumb2"), r("Thumb3")), dir(j("tp"), j("et")));
    }
  }
  apply(P, dt) { super.apply(P, dt); this.hide(); if (this.rig) this.follow(P, dt); }
  follow(P = {}, dt = 0) {
    const R = this.rig, A = this.al, k = this.k, S = this.sc, O = this.o ||= new Map(), q = Q(), v = V();
    const act = this.acting; if (act) act.update(dt); const own1 = act ? 1 - act.w : 1; // (talk.js: a look she is asked to show, a sentence she says)
    // where the office body is, in tiles from the root
    for (const b of this.bones) { const o = O.get(b) || { q: Q(), p: V() }, u = O.get(b.parent); if (u) { o.q.copy(u.q).multiply(b.quaternion); o.p.copy(b.position).applyQuaternion(u.q).add(u.p); } else { o.q.copy(b.quaternion); o.p.copy(b.position); } O.set(b, o); }
    const o = (n) => O.get(this.by[n]), set = (n, x) => R[n].D.copy(x), mix = (n, a, b, t) => R[n].D.copy(a).slerp(b, t);
    for (const r of this.order) r.own = false; const own = (n) => { R[n].own = true; return R[n].D; };
    own("Hip").copy(o("hips").q); own("Waist").copy(o("hips").q).slerp(o("spine").q, .7); own("Spine01").copy(o("spine").q).slerp(o("chest").q, .5); own("Spine02").copy(o("chest").q); own("NeckTwist01").copy(o("chest").q).slerp(o("neck").q, .6); own("NeckTwist02").copy(o("neck").q).slerp(o("head").q, .3); own("Head").copy(o("head").q); if (act) R.Head.D.multiply(q.setFromEuler(new T.Euler(act.head[0], act.head[1], act.head[2], "YXZ")));
    const E = this.cur.face || {}; own("L_Eye").copy(R.Head.D).multiply(q.setFromEuler(new T.Euler((E.gy || 0) * .8 * (own1 * .8 + .2) + (act ? act.gaze[1] - act.head[0] * .7 : 0), (E.gx || 0) * .8 * (own1 * .8 + .2) + (act ? act.gaze[0] - act.head[1] * .7 : 0), 0, "YXZ"))); own("R_Eye").copy(R.L_Eye.D); const jaw = clamp((E.jaw || 0) * .55 * own1 + (act ? act.jawNow : 0), 0, .75); own("JawRoot").copy(R.Head.D).multiply(q.setFromAxisAngle(X, jaw * .42));
    // the hips: on the seat they are where the office body has them, standing they are as high as her own legs want them
    const tm = V().add(o("thighL").p).add(o("thighR").p).multiplyScalar(.5 * S), lift = this.look.lift * S, hO = this.N.thighL.y * S + lift, hA = (R.L_Thigh.p.y + SOLE) * k, st = clamp((tm.y - .66) / (hO - .06 - .66), 0, 1), hip = this.hip3 = tm.clone(); hip.y += (hA - hO) * st + (this.seatUp ?? 0) * (1 - st);
    const gp = (r) => { if (r.up) r.g.copy(r.off).applyQuaternion(r.up.D).add(r.up.g); }; const mid = R.L_Thigh.p.clone().add(R.R_Thigh.p).multiplyScalar(.5).sub(R.Hip.p).applyQuaternion(R.Hip.D); R.Hip.g.copy(hip).divideScalar(k).sub(mid);
    R.BoneRoot.D.copy(I); R.BoneRoot.g.set(0, 0, 0);
    for (const n of ["Pelvis", "Waist", "Spine01", "Spine02"]) { if (!R[n].own) set(n, R[n].up.D); gp(R[n]); R[n].fixed = true; }
    for (const s of ["L", "R"]) {
      const r = (n) => R[s + "_" + n], d = (n, w) => own(s + "_" + n).copy(o(w + s).q).multiply(A[n + s] || I);
      d("Clavicle", "clav"); gp(r("Clavicle")); d("Hand", "hand"); d("Upperarm", "arm"); d("Forearm", "fore"); gp(r("Upperarm"));
      const kn = v.copy(this.hands[s].kn).applyQuaternion(o("hand" + s).q).add(o("hand" + s).p).multiplyScalar(S / k), wrist = kn.sub(this.kn[s].clone().applyQuaternion(r("Hand").D)).clone(); this.reachTo(r("Upperarm"), r("Forearm"), r("Hand"), wrist, "e" + s);
      { // the turn of the hand is shared by the whole forearm
        const ax = r("Hand").p.clone().sub(r("Forearm").p).normalize(), l = r("Forearm").D.clone().invert().multiply(r("Hand").D), t = 2 * Math.atan2(l.x * ax.x + l.y * ax.y + l.z * ax.z, l.w), a = Math.atan2(Math.sin(t), Math.cos(t));
        own(s + "_ForearmTwist01").copy(r("Forearm").D).multiply(q.setFromAxisAngle(ax, a * .3)); own(s + "_ForearmTwist02").copy(r("Forearm").D).multiply(q.setFromAxisAngle(ax, a * .7)); mixIn(own(s + "_ElbowShareBone"), r("Upperarm").D, r("Forearm").D, .5); }
      FINGER.forEach((f, i) => { d(f + "1", "f" + (i + 1)); d(f + "2", "g" + (i + 1)); third(own(s + "_" + f + "3"), r(f + "1").D, r(f + "2").D, .6); }); d("Thumb1", "th"); d("Thumb2", "tp"); third(own(s + "_Thumb3"), r("Thumb1").D, r("Thumb2").D, .4);
      d("Foot", "foot"); d("Thigh", "thigh"); d("Calf", "shin"); own(s + "_ToeBase").copy(o("toe" + s).q).multiply(A["Foot" + s]); gp(r("Thigh"));
      const toe = o("toe" + s).p.clone().multiplyScalar(S); toe.y += -(this.N["toe" + s].y * S + lift) + (r("ToeBase").p.y + SOLE) * k; const ankle = toe.divideScalar(k).sub(r("ToeBase").p.clone().sub(r("Foot").p).applyQuaternion(r("Foot").D)); this.reachTo(r("Thigh"), r("Calf"), r("Foot"), ankle, "k" + s, o("shin" + s).q); mixIn(own(s + "_KneeShareBone"), r("Thigh").D, r("Calf").D, .5);
    }
    for (const r of this.order) if (!r.own && r.up && !r.fixed) r.D.copy(r.up.D);
    this.recorded(P, dt, st);
    // write the bones
    const w = Q(), u = Q(); for (const r of this.order) { w.copy(r.D).multiply(r.q); if (r.up) { u.copy(r.up.D).multiply(r.up.q).invert(); r.b.quaternion.copy(u).multiply(w); } else { r.b.quaternion.copy(this.topQ).multiply(w); r.b.position.copy(r.off).applyMatrix4(this.topInv); } }
    { const r = R.Hip; r.b.position.copy(r.g).sub(r.up.p).applyQuaternion(r.up.q.clone().invert()).multiplyScalar(this.unit); }
    // the face
    const F = this.f3 ||= {}, lid = clamp(E.blink || 0, 0, 1); F.Eye_Blink_L = F.Eye_Blink_R = clamp(lid + (E.lidd || 0) * .4 * (1 - lid), 0, 1); F.Eye_Squint_L = F.Eye_Squint_R = (E.squint || 0) * .5 * (1 - lid); const glad = clamp(.24 + (E.smile || 0) * .6 - (E.sad || 0) * .5, 0, .85); F.Mouth_Smile_L = glad + (E.smirk || 0) * .15; F.Mouth_Smile_R = glad; // (at rest her mouth looks a little stern) F.Jaw_Open = jaw; F.V_Wide = (E.ee || 0) * .5; F.V_Tight_O = (E.oo || 0) * .5; F.V_Affricate = (E.fun || 0) * .4; F.V_Explosive = (E.press || 0) * .35;
    F.Brow_Raise_Inner_L = F.Brow_Raise_Inner_R = clamp((E.up || 0) * .6 + (E.inner || 0) * .5, 0, 1); F.Brow_Raise_Outer_L = clamp((E.up || 0) * .6 + (E.browL || 0) * .6, 0, 1); F.Brow_Raise_Outer_R = clamp((E.up || 0) * .6 + (E.browR || 0) * .6, 0, 1); F.Brow_Drop_L = F.Brow_Drop_R = (E.down || 0) * .3;
    if (act) act.mix(F);
    for (const m of this.faces) for (const n in F) { const i = m.morphTargetDictionary[n]; if (i !== undefined) m.morphTargetInfluences[i] = F[n]; }
  }
  /** Walking and waiting come from the recordings; everything with furniture, things in the hand, running, ducking and jumping stays the office's. */
  recorded(P, dt, st) {
    const o = P.o || {}, W = this.mix ||= { walk: 0, stand: 0 }, yaw = this.root.rotation.y, d = yaw - (this.yaw0 ?? yaw); this.yaw0 = yaw; const spin = Math.abs(Math.atan2(Math.sin(d), Math.cos(d))) / Math.max(dt, .001);
    const ok = MIX.on && !o.air && !o.still ? st * (1 - clamp((o.duck || 0) * 1.6, 0, 1)) : 0, to = { walk: o.anim === "walk" && o.ph != null ? ok * (1 - clamp((o.run || 0) * 1.5, 0, 1)) : 0, stand: o.anim === "stand" && !P.hold && !o.greet && !o.hand && !this.act && spin < .6 ? ok : 0 };
    this.clock = (this.clock ?? (o.seed || 0) * 3.7) + dt; const arms = this.free = (this.free ?? 1) + ((P.hold ? 0 : 1) - (this.free ?? 1)) * (1 - Math.exp(-dt * 8));
    for (const k of ["stand", "walk"]) { W[k] += (to[k] - W[k]) * (1 - Math.exp(-dt * (to[k] ? 9 : 12))); if (W[k] < .004) { if (!to[k]) W[k] = 0; continue; }
      if (k === "walk" && o.ph != null) { this.phase = o.ph; this.stride = P.S; } const C = this.sample(k, k === "walk" ? (((this.phase + .25) % 1) + 1) % 1 * CLIP.walk.dur : this.clock % CLIP.stand.dur, k === "walk" ? clamp(this.stride / (STRIDE * this.k), .4, 1.25) : 1), w = W[k], head = this.rig.Head, was = head.D.clone();
      this.rig.Hip.g.lerp(C.Hip.g, w); const turnHead = Q();
      for (const r of this.order) { if (r.n === "BoneRoot" || r.inHead) continue; const s = r.n === "Head" ? .25 : /^NeckTwist/.test(r.n) ? .6 : /Clavicle|Upperarm|Forearm|Elbow|Hand|Index|Mid|Ring|Pinky|Thumb/.test(r.n) ? arms : 1; r.D.slerp(C[r.n].D, w * s); }
      turnHead.copy(head.D).multiply(was.invert()); for (const r of this.order) if (r.inHead) r.D.premultiply(turnHead); }
  }
  /** One moment of a recording in her own measures, the steps made as long as the way she goes. */
  sample(k, t, far) {
    const c = CLIP[k], out = (this.clips ||= {})[k] ||= Object.fromEntries(this.order.map((r) => [r.n, { p: r.p, D: Q(), g: V(), w: Q() }])), q = Q();
    for (const r of this.order) { const x = out[r.n], up = r.up && out[r.up.n], ip = c.rot.get(r.n); if (ip) q.fromArray(ip.evaluate(t)).normalize(); else if (r.up) q.copy(r.up.q).invert().multiply(r.q); else q.copy(r.q); if (up) x.w.copy(up.w).multiply(q); else x.w.copy(q); x.D.copy(x.w).multiply(q.copy(r.q).invert()); if (r.n === "Hip") { x.g.fromArray(c.hip.evaluate(t)).divideScalar(this.unit).applyQuaternion(up.w); x.g.y += SOLE; } else if (up) x.g.copy(r.off).applyQuaternion(up.D).add(up.g); }
    if (k === "walk") { // the hips as high as the leg she stands on allows (the recording was made with shorter legs)
      let up = .12; for (const s of ["L_", "R_"]) { const a = out[s + "Thigh"], f = out[s + "Foot"], L = (a.p.distanceTo(out[s + "Calf"].p) + out[s + "Calf"].p.distanceTo(f.p)) * .988, x = f.g.x - a.g.x, z = f.g.z * far - a.g.z; up = Math.min(up, f.g.y + Math.sqrt(Math.max(.01, L * L - x * x - z * z)) - a.g.y); }
      up = clamp(up, 0, .12) * .9; for (const n in out) if (n !== "BoneRoot" && !/^[LR]_(Foot|Toe|.*Toe)/.test(n)) out[n].g.y += up; }
    if (k === "walk") for (const s of ["L_", "R_"]) { const a = out[s + "Thigh"], b = out[s + "Calf"], f = out[s + "Foot"], a0 = a.D.clone().invert(), b0 = b.D.clone().invert(), to = f.g.clone(); to.z *= far; this.reachTo(a, b, { p: f.p, g: V() }, to, "m" + s, b.D.clone()); a0.premultiply(a.D); b0.premultiply(b.D); for (const n in out) if (n.startsWith(s)) { if (/ThighTwist/.test(n)) out[n].D.premultiply(a0); else if (/CalfTwist|KneeShare/.test(n)) out[n].D.premultiply(b0); } }
    return out;
  }
  /** Two bones to a point, keeping how they are turned: first the bend, then the swing. */
  reachTo(a, b, c, to, key, knee) {
    const l1 = V().copy(b.p).sub(a.p), l2 = V().copy(c.p).sub(b.p), L1 = l1.length(), L2 = l2.length(), d1 = l1.clone().applyQuaternion(a.D).normalize(), d2 = l2.clone().applyQuaternion(b.D).normalize(), n = V().crossVectors(d1, d2), way = to.clone().sub(a.g), D = clamp(way.length(), Math.abs(L1 - L2) + .02, (L1 + L2) * .9995), H = this.hinge ||= {};
    if (n.length() > .06 || (!knee && !H[key])) { n.normalize(); if (n.lengthSq() < .5) n.set(1, 0, 0); H[key] = n.clone(); } else n.copy(knee ? X.clone().applyQuaternion(knee) : H[key]).addScaledVector(d1, -d1.dot(n)).normalize();
    const phi = Math.PI - Math.acos(clamp((L1 * L1 + L2 * L2 - D * D) / (2 * L1 * L2), -1, 1)), want = d1.clone().applyAxisAngle(n, phi); b.D.premultiply(Q().setFromUnitVectors(d2, want));
    const end = d1.clone().multiplyScalar(L1).addScaledVector(want, L2).normalize(), sw = Q().setFromUnitVectors(end, way.normalize()); a.D.premultiply(sw); b.D.premultiply(sw); b.g.copy(l1).applyQuaternion(a.D).add(a.g); c.g.copy(l2).applyQuaternion(b.D).add(b.g);
  }
}
const mixIn = (out, a, b, t) => out.copy(a).slerp(b, t), third = (out, a, b, t) => { const rel = a.clone().invert().multiply(b); return out.copy(b).multiply(Q().slerp(rel, t)); };
