// Faces and speech for an Arellah woman: named looks, and a sentence spoken letter by letter with the mouth that belongs to each sound.
// The voice is one of this computer's own (speechSynthesis, local voices only: the text never leaves the machine).
import * as T from "../vendor/three.js";
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), both = (o) => { const r = {}; for (const k in o) if (/^(Brow|Eye|Nose|Cheek|Mouth)_/.test(k) && !/_[LR]$|Shrug/.test(k)) r[k + "_L"] = r[k + "_R"] = o[k]; else r[k] = o[k]; return r; };
/** jaw 0..1; head [down, left, tilt] and gaze [left, down] in radians. */
export const LOOKS = {
  notr: { ad: "Normal", icon: "😐", f: { Mouth_Smile: .26, Cheek_Raise: .08 } },
  gulumse: { ad: "Gülümse", icon: "🙂", f: { Mouth_Smile: .72, Cheek_Raise: .45, Eye_Squint: .28, Brow_Raise_Outer: .12, Mouth_Dimple: .2 }, head: [-.02, .03, .05] },
  kahkaha: { ad: "Gül", icon: "😄", f: { Mouth_Smile: .88, Cheek_Raise: .85, Eye_Squint: .62, Brow_Raise_Outer: .25, Brow_Raise_Inner: .15, V_Lip_Open: .12 }, jaw: .27, head: [-.12, .04, .07], shake: 1 },
  saskin: { ad: "Şaşır", icon: "😮", f: { Brow_Raise_Inner: 1, Brow_Raise_Outer: 1, Eye_Wide: .9, V_Tight_O: .45 }, jaw: .42, head: [-.05, 0, 0] },
  uzgun: { ad: "Üzül", icon: "😢", f: { Brow_Raise_Inner: 1, Brow_Compress: .45, Mouth_Frown: .85, Mouth_Shrug_Lower: .45, Eye_Squint: .2, Eye_Blink: .16 }, head: [.16, .05, .09], gaze: [0, .16] },
  kizgin: { ad: "Kız", icon: "😠", f: { Brow_Drop: 1, Brow_Compress: .55, Brow_Raise_Outer: .55, Nose_Sneer: .15, Eye_Squint: .3, Eye_Wide: .3, Mouth_Press: .5, Mouth_Frown: .12 }, head: [.17, .06, 0] },
  dusun: { ad: "Düşün", icon: "🤔", f: { Brow_Drop_L: .45, Brow_Raise_Outer_R: .8, Brow_Raise_Inner_R: .4, Brow_Compress: .3, Mouth_Press: .4, Mouth_Dimple_R: .6, Eye_Squint: .2 }, head: [-.07, -.14, -.08], gaze: [-.28, -.22] },
  kirp: { ad: "Göz kırp", icon: "😉", f: { Eye_Blink_L: 1, Cheek_Raise_L: .75, Mouth_Smile: .5, Mouth_Smile_L: .85, Brow_Raise_Outer_R: .35 }, head: [0, .05, .10], once: 1.1 },
};
for (const k in LOOKS) { const f = LOOKS[k].f, sides = Object.fromEntries(Object.entries(f).filter(([n]) => /_[LR]$/.test(n))); LOOKS[k].f = { ...both(f), ...sides }; }

// what the mouth does for a letter: shapes, jaw, how strongly it insists, and how long it lasts
const S = (f, jaw, dom = 1, ms = 72) => ({ f, jaw, dom, ms }), SOUND = {};
const put = (letters, s) => { for (const c of letters) SOUND[c] = s; };
put("aâ", S({ V_Open: .30, V_Lip_Open: .2 }, .40, 1, 100)); put("e", S({ V_Wide: .38, V_Lip_Open: .2 }, .27, 1, 92)); put("ı", S({ V_Wide: .18, V_Lip_Open: .3 }, .15, 1, 78)); put("iî", S({ V_Wide: .62, V_Lip_Open: .15 }, .11, 1, 82));
put("o", S({ V_Tight_O: .68 }, .27, 1.2, 96)); put("ö", S({ V_Tight_O: .78 }, .20, 1.2, 92)); put("uû", S({ V_Tight_O: .92 }, .09, 1.2, 82)); put("ü", S({ V_Tight_O: .98 }, .07, 1.2, 82));
put("mbp", S({ V_Explosive: 1 }, 0, 3.2, 78)); put("fv", S({ V_Dental_Lip: .95 }, .03, 2.4, 76)); put("sz", S({ V_Wide: .28, V_Affricate: .25 }, .04, 1.3, 84)); put("şjçc", S({ V_Affricate: .85 }, .06, 1.6, 86));
put("tdnl", S({ V_Lip_Open: .4, V_Tongue_up: .8 }, .11, .7, 62)); put("r", S({ V_Lip_Open: .4, V_Tongue_Raise: .7 }, .13, .7, 56)); put("kgyhqxw", S({ V_Lip_Open: .35 }, .16, .5, 62)); put("ğ", S({ V_Lip_Open: .3 }, .2, .3, 40));
const REST = S({}, 0, .9, 60), DIGIT = ["sıfır", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"];
function plan(text) {
  const L = []; let t = 0; const low = text.toLocaleLowerCase("tr"); for (let i = 0; i < low.length; i++) { const c = low[i], add = (s, ms = s.ms) => { L.push({ s, t, ms, i }); t += ms; };
    if (/\d/.test(c)) for (const d of DIGIT[+c]) add(SOUND[d]); else if (SOUND[c]) { if (low[i - 1] === c && !/[aeıioöuü]/.test(c)) { t += 45; continue; } add(SOUND[c]); } else if (/[.!?…]/.test(c)) add(REST, 380); else if (/[,;:–-]/.test(c)) add(REST, 220); else if (/\s/.test(c)) t += 18; }
  return { L, end: t + 60 };
}
let voices = []; const load = () => { voices = (window.speechSynthesis?.getVoices() || []).filter((v) => /^tr/i.test(v.lang) && v.localService); }; load(); window.speechSynthesis?.addEventListener?.("voiceschanged", load);
export const voice = () => voices.find((v) => /yelda/i.test(v.name)) || voices[0] || null;

/** One woman's face at work: what she is asked to show, eased in and out; read by arellah.js every frame. */
export class Acting {
  constructor() { this.look = null; this.f = {}; this.w = 0; this.jaw = 0; this.head = [0, 0, 0]; this.gaze = [0, 0]; this.t = 0; this.mouth = {}; this.mj = 0; this.beat = 0; }
  show(name) { this.look = LOOKS[name] || null; this.since = this.t; }
  hush() { if (this.say) { this.say = null; window.speechSynthesis?.cancel(); } }
  speak(text, { sound = true, done } = {}) {
    this.hush(); text = String(text).trim(); if (!text) return; const p = plan(text), s = this.say = { ...p, at: 0, rate: 1, text, done, on: false, ask: /\?/.test(text) }, v = sound && voice(); s.wait = v ? performance.now() : 0;
    if (!v) { s.on = true; return; }
    const u = s.u = new SpeechSynthesisUtterance(text); u.voice = v; u.lang = v.lang; u.rate = 1; const mine = (f) => (ev) => { if (this.say === s) f(ev); };
    u.onstart = mine(() => { s.on = true; s.t0 = performance.now(); s.stop = 20; }); // (the mouth waits for the first word) u.onend = mine(() => { s.at = s.end; }); u.onerror = mine(() => { s.on = true; s.quiet = true; });
    // every word the voice starts puts the mouth on the same word, and shows how fast it speaks
    u.onboundary = mine((ev) => { const k = s.L.findIndex((q) => q.i >= ev.charIndex); if (k < 0) return; const now = performance.now(), to = s.L[k].t; if (s.b && to > s.b[1] + 120) s.rate = clamp(s.rate * .4 + (to - s.b[1]) / Math.max(1, now - s.b[0]) * .6, .5, 2); s.b = [now, to]; s.at = to; const next = s.L.find((q) => q.i > ev.charIndex + (ev.charLength || 0)); s.stop = next && ev.charLength ? next.t : null; });
    window.speechSynthesis.speak(u);
  }
  update(dt) {
    this.t += dt; let L = this.look; if (L && L.once && this.t - this.since > L.once) L = this.look = null; const s = this.say, k = 1 - Math.exp(-dt * 9), active = L || (s && LOOKS.notr);
    this.w += ((L || s ? 1 : 0) - this.w) * k; const talk = this.talk = (this.talk || 0) + ((s && s.on ? 1 : 0) - (this.talk || 0)) * k;
    for (const n in (L || LOOKS.notr).f) this.f[n] ??= 0; for (const n in this.f) { const lips = /^(Mouth|V_)/.test(n) ? 1 - .45 * talk : 1; this.f[n] += ((active && active.f[n] || 0) * lips - this.f[n]) * k; }
    const sway = L && L.shake ? Math.sin(this.t * 17) * .035 * (1 - talk) : 0; this.jaw += ((active && active.jaw || 0) * (1 - .8 * talk) + sway - this.jaw) * k;
    // the sentence: the letters around this moment, each with its own say
    const F = {}; let jaw = 0, sum = 0; if (s && !s.on && s.wait && performance.now() - s.wait > 2500) { s.on = true; s.quiet = true; }
    if (s && s.on) {
      if (s.t0 && !s.b && performance.now() - s.t0 > 2500) s.stop = null;
      s.at += dt * 1000 * s.rate; if (s.stop && s.at > s.stop - 20) s.at = s.stop - 20; const now = s.at + (s.b || !s.t0 ? 45 : -200);
      for (const q of s.L) { if (q.t > now + 160) break; if (q.t + q.ms < now - 160) continue; const x = Math.abs(now - (q.t + q.ms / 2)) / (q.ms * .5 + 48); if (x >= 1) continue; const a = (.5 + .5 * Math.cos(Math.PI * x)) * q.s.dom; sum += a; jaw += q.s.jaw * a; for (const n in q.s.f) F[n] = (F[n] || 0) + q.s.f[n] * a; }
      if (s.at >= s.end) { this.say = null; s.done?.(); }
    }
    const m = 1 - Math.exp(-dt * 34); for (const n in F) this.mouth[n] ??= 0; for (const n in this.mouth) this.mouth[n] += ((sum ? (F[n] || 0) / Math.max(sum, .6) : 0) - this.mouth[n]) * m; this.mj += ((sum ? jaw / Math.max(sum, .6) : 0) - this.mj) * m;
    // the head goes with the words
    this.beat += ((sum ? this.mj : 0) - this.beat) * (1 - Math.exp(-dt * 5)); const H = active && active.head || [0, 0, 0], G = active && active.gaze || [0, 0], ask = s && s.on && s.ask && s.at > s.end * .55 ? 1 : 0; this.ask = (this.ask || 0) + (ask - (this.ask || 0)) * k;
    const to = [H[0] + this.beat * .22 - .03 * talk - this.ask * .04 + sway * .5, H[1] + Math.sin(this.t * 1.1) * .05 * talk, H[2] + Math.sin(this.t * .73 + 1) * .04 * talk + this.ask * .06]; for (let i = 0; i < 3; i++) this.head[i] += (to[i] - this.head[i]) * (1 - Math.exp(-dt * 6)); for (let i = 0; i < 2; i++) this.gaze[i] += (G[i] - this.gaze[i]) * k;
  }
  /** How far one shape is pushed, on top of what is left of the office's own expression. */
  get jawNow() { return clamp(Math.max(this.jaw * (1 - .6 * this.talk || 1), 0) + this.mj, 0, .75); }
  mix(F) { for (const n in F) if (!/Blink/.test(n)) F[n] *= 1 - this.w * .92; for (const n in this.f) F[n] = clamp((F[n] || 0) + this.f[n], 0, 1); for (const n in this.mouth) F[n] = clamp((F[n] || 0) + this.mouth[n], 0, 1); const a = (this.ask || 0) * .5; for (const n of ["Brow_Raise_Inner_L", "Brow_Raise_Inner_R", "Brow_Raise_Outer_L", "Brow_Raise_Outer_R"]) F[n] = clamp((F[n] || 0) + a + this.beat * .35 * this.talk, 0, 1); }
}

/** The panel: her face close by, a row of looks and a line for her to say. */
export function panel(view) {
  const b = view.boss, el = document.createElement("div"), css = document.createElement("style"); let orbit = .12, high = .02, open = false;
  css.textContent = `.yuz-ac{position:absolute;left:10px;bottom:10px;z-index:6;padding:9px 14px;border:1px solid var(--accent);border-radius:9px;background:rgba(18,20,29,.86);color:var(--accent);font:600 12px/1.3 "IBM Plex Mono",ui-monospace,monospace;cursor:pointer;pointer-events:auto}.yuz{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);z-index:7;width:min(620px,calc(100% - 24px));box-sizing:border-box;padding:10px;border-radius:12px;background:rgba(18,20,29,.88);color:#f5f0e6;font:600 12px/1.3 "IBM Plex Mono",ui-monospace,monospace;pointer-events:auto}.yuz[hidden]{display:none}.yuz .r{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.yuz .r+.r{margin-top:8px}.yuz button{padding:7px 10px;border:1px solid rgba(255,255,255,.18);border-radius:8px;background:rgba(255,255,255,.06);color:inherit;font:inherit;cursor:pointer}.yuz button:hover,.yuz button.on{border-color:var(--accent);color:var(--accent)}.yuz input[type=text]{flex:1;min-width:160px;padding:8px 10px;border:1px solid rgba(255,255,255,.2);border-radius:8px;background:#11131b;color:inherit;font:inherit}.yuz small{opacity:.75;font-weight:400}body.yuz-open .boss-tip,body.yuz-open .boss-bar,body.yuz-open .yuz-ac{display:none!important}`;
  el.className = "yuz"; el.hidden = true; el.innerHTML = `<div class="r looks">${Object.entries(LOOKS).map(([k, l]) => `<button type="button" data-l="${k}">${l.icon} ${l.ad}</button>`).join("")}</div><form class="r"><input type="text" maxlength="300" aria-label="Elif'in söyleyeceği cümle" value="Merhaba, ben Elif. Bugün ofiste seninle çalışacağım için çok mutluyum!"><button type="submit">🗣 Söyle</button><label><input type="checkbox" checked> Ses</label><button type="button" data-x>✕</button></form><small></small>`;
  const go = document.createElement("button"); go.type = "button"; go.className = "yuz-ac"; go.textContent = "🎭 Yüz ve konuşma"; view.wrap.append(css, go, el); const A = () => b.body.acting ||= new Acting(), note = el.querySelector("small");
  const mark = (k) => el.querySelectorAll("[data-l]").forEach((q) => q.classList.toggle("on", q.dataset.l === k));
  const close = () => { if (!open) return; open = false; b.shot = null; el.hidden = true; document.body.classList.remove("yuz-open"); if (b.body?.acting) { b.body.acting.hush(); b.body.acting.show(null); } b.cp = .16; b.dist = 2.7; view.cam.fov = 58; view.cam.updateProjectionMatrix(); }, leave = b.leave.bind(b); b.leave = () => { close(); leave(); };
  const start = () => { open = true; orbit = .12; high = .02; b.eyes = false; b.shot = (c) => { // in front of her, turned by dragging
      const d = Math.atan2(Math.sin(b.cy - b.yaw), Math.cos(b.cy - b.yaw)); orbit = clamp(orbit + d, -1.7, 1.7); high = clamp(high + b.cp - .1, -.35, .7); b.cy = b.yaw; b.cp = .1; b.eyes = false; b.dist = clamp(b.dist, .9, 3.4); document.body.classList.remove("boss-eyes"); b.body.hide(); b.body.fit.visible = true;
      const h = b.body.rig.Head.b; h.updateWorldMatrix(true, false); const at = h.getWorldPosition(new T.Vector3()), px = at.x, y = at.y + .075, pz = at.z, a = b.yaw + orbit, R = b.dist * Math.cos(high), V = b.v._yp ||= new T.Vector3(px, y, pz); V.lerp(new T.Vector3(px, y, pz), .12); if (V.distanceTo({ x: px, y, z: pz }) > .5) V.set(px, y, pz);
      const e = [[Math.sin(a), .12, 29.88, V.x], [Math.cos(a), 2.14, 16.9, V.z]]; let far = R; for (const [n, lo, hi, p] of e) if (Math.abs(n) > 1e-4) far = Math.min(far, ((n > 0 ? hi : lo) - p) / n); c.position.set(V.x + Math.sin(a) * far, clamp(V.y + b.dist * Math.sin(high), .2, 2.9), V.z + Math.cos(a) * far); if (c.fov !== 24) { c.fov = 24; c.updateProjectionMatrix(); } c.lookAt(V.x, V.y - .075, V.z); };
    if (!b.on) b.enter(); if (document.pointerLockElement) document.exitPointerLock(); if (!b.act) { b.x = 13.6; b.z = 8.7; b.yaw = b.cy = .5; b.cp = .1; } b.dist = 1.75; el.hidden = false; document.body.classList.add("yuz-open"); mark("notr"); const v = voice(); note.textContent = v ? `Ses: ${v.name} (bilgisayarının kendi sesi). Sürükle: etrafında dön, tekerlek: yaklaş.` : "Bilgisayarda Türkçe ses bulunamadı, yalnızca ağzı oynar. Sürükle: etrafında dön, tekerlek: yaklaş."; };
  go.addEventListener("click", () => { go.blur(); start(); }); el.addEventListener("click", (ev) => { const l = ev.target.closest("[data-l]"); if (l) { l.blur(); A().show(l.dataset.l); mark(l.dataset.l); } else if (ev.target.closest("[data-x]")) b.leave(); });
  el.querySelector("form").addEventListener("submit", (ev) => { ev.preventDefault(); A().speak(el.querySelector("input[type=text]").value, { sound: el.querySelector("input[type=checkbox]").checked }); });
  for (const n of ["pointerdown", "wheel", "keydown"]) el.addEventListener(n, (ev) => ev.stopPropagation());
  return { start, close, acting: A };
}
