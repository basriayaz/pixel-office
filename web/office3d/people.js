// The employees of the 3D office. Bodies, faces, hair and clothes come from MakeHuman's free (CC0) library, packed by scripts/blender/build_people.py into
// people/: one body with its shape targets, and clothes that hang on it by weights. A look (web/chareditor.js) is put together here: the body is
// shaped (build, features, face), every piece is fitted to that very body, hidden skin is left out, and the pieces are painted in the look's colours.
// Poses are worked out live: hands and feet are led to a target (inverse kinematics), so they really land on the keyboard, the mug or a shoulder.
import * as T from "../vendor/three.js";
import { rgb, tone } from "./surface.js";
import { Kit } from "./kit.js";

const DIR = new URL("./people/", import.meta.url), NV = 19158, NBODY = 13380;
let D = null, loading = null;
export const TALL = { m: 1.98, f: 1.86 }; // height in tiles
export function loadPeople() {
  return loading ||= (async () => {
    const r = await fetch(new URL("people.bin.gz", DIR));
    if (!r.ok) throw new Error("people.bin.gz: " + r.status);
    let buf = await r.arrayBuffer();
    if (new Uint8Array(buf, 0, 2)[0] === 0x1f) buf = await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer(); // (a proxy may have unpacked it already)
    const n = new DataView(buf).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), base = 4 + n;
    const C = { u8: Uint8Array, i8: Int8Array, u16: Uint16Array, i16: Int16Array };
    const open = (o) => { for (const k in o) { const v = o[k]; if (Array.isArray(v) && v.length === 3 && C[v[0]]) o[k] = new C[v[0]](buf, base + v[1], v[2]); else if (v && typeof v === "object" && !Array.isArray(v)) open(v); } return o; };
    open(head); head.parts.forEach(open); head.part = new Map(head.parts.map((p) => [p.name, p])); head.B = Object.fromEntries(head.bones.map((b, i) => [b, i])); head.S = Object.fromEntries(head.slots.map((s, i) => [s, i]));
    return D = head;
  })().catch((e) => { loading = null; throw e; });
}
export const peopleReady = () => !!D;

// ---------- pictures ----------
const texs = new Map();
/** A picture of people/ as a texture; `load` resolves when it can be drawn. */
function tex(name, colour) {
  let t = texs.get(name); if (t) return t;
  t = new T.Texture(); t.colorSpace = colour ? T.SRGBColorSpace : T.NoColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4; t.flipY = false;
  t.load = (async () => { const r = await fetch(new URL(name + ".webp", DIR)); if (!r.ok) throw new Error(name + ": " + r.status); t.image = await createImageBitmap(await r.blob(), { imageOrientation: "flipY", premultiplyAlpha: "none", colorSpaceConversion: "none" }); t.needsUpdate = true; t.ok = true; })().catch((e) => { console.error("[3d] picture", e); t.ok = true; });
  texs.set(name, t); return t;
}

// ---------- materials: one per picture, colours come with the vertices ----------
const V_HEAD = "\nattribute vec4 aSurf; varying vec4 vSurf; varying vec3 vObj;", F_HEAD = `
varying vec4 vSurf; varying vec3 vObj; float kSheen;
float h31(vec3 p){ p = fract(p * vec3(123.34, 456.21, 321.7)); p += dot(p, p.yzx + 45.32); return fract(p.x * p.y + p.z * 17.1); }
float vn3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z); }`;
const SHEEN = "{ float f = pow(1. - clamp(abs(dot(normal, normalize(vViewPosition))), 0., 1.), 3.); outgoingLight += diffuseColor.rgb * f * kSheen * (reflectedLight.indirectDiffuse + reflectedLight.directDiffuse) / max(diffuseColor.rgb, vec3(.04)); outgoingLight = clamp(outgoingLight, vec3(0.), diffuseColor.rgb * 3. + .25); }\n#include <opaque_fragment>";
// light creeps a little around skin, and does so further in red
const SKIN_LIGHT = () => T.ShaderChunk.lights_physical_pars_fragment.replace("vec3 irradiance = dotNL * directLight.color;", "vec3 wr = vec3(.30, .13, .08); vec3 irradiance = pow(saturate((vec3(dot(geometryNormal, directLight.direction)) + wr) / (1. + wr)), vec3(1.15)) * directLight.color;");
const CODE = {
  cloth: { color: "{ float d = 1. - clamp(length(fwidth(vObj)) * 420., 0., 1.); diffuseColor.rgb *= mix(.95, 1.05, vn3(vObj * 26.)) * (1. + (vn3(vObj * 900.) - .5) * .30 * d); kSheen = vSurf.z; }" },
  skin: { color: "kSheen = vSurf.z; diffuseColor.rgb *= mix(.97, 1.03, vn3(vObj * 60.));", skin: true },
  hair: { color: "kSheen = vSurf.z; if (diffuseColor.a < .62) discard; diffuseColor.a = 1.;" },
  wisp: { color: "kSheen = vSurf.z; if (diffuseColor.a >= .62) discard; diffuseColor.a = smoothstep(.04, .62, diffuseColor.a);" },
  brow: { color: "kSheen = 0.; diffuseColor.a = smoothstep(.02, .85, diffuseColor.a) * vSurf.w;" },
  // the picture of the eye is grey in the iris (alpha says where); here the iris grows a little, gets its colour, a dark rim, light from below, the shadow of the lid and a glint
  eye: { map: `vec2 ec = vMapUv.x < .5 ? vec2(.289, .291) : vec2(.706, .703), ed = vMapUv - ec; float er = length(ed); vec4 em = texture2D(map, ec + ed * mix(.84, 1., smoothstep(.10, .20, er)));
    float iris = clamp((1. - em.a) * 2., 0., 1.), rim = smoothstep(.095, .135, er) * iris, g = em.r; vec3 ic = pow(vColor.rgb, vec3(.80)) * vec3(1.12, 1., .94) * (.25 + 1.5 * g) * mix(.75, 1.45, smoothstep(.10, -.08, ed.y)) * (1. - .7 * rim); ic += vec3(.26, .15, .05) * .22 * smoothstep(.05, .08, er) * smoothstep(.105, .08, er);
    diffuseColor.rgb = mix(em.rgb * vec3(1.06, 1.05, 1.04), mix(vec3(.012), ic, smoothstep(.036, .046, er)), iris) * mix(1., .62, smoothstep(.04, .16, ed.y)); diffuseColor.a = 1.; kSheen = 0.;` },
  fur: {
    vpars: "\nattribute vec2 aFur; varying vec2 vFur;", v: "\nvFur = aFur;",
    fpars: "\nvarying vec2 vFur; uniform sampler2D tFur;",
    color: `{ float h = texture2D(tFur, vUv2 * vSurf.w).r; float n = vn3(vObj * 190.) * .5 + vn3(vObj * 60.) * .5; float keep = vFur.y * 1.35 - n * .55 - .12; float th = vFur.x <= 0. ? .28 - keep * .3 : vFur.x * .92 + .06;
      float a = h * smoothstep(0., .5, keep) - th, far = smoothstep(.012, .05, length(fwidth(vUv2 * vSurf.w))); diffuseColor.a = mix(step(0., a), step(.42 + vFur.x * .42, keep * .8 + (vn3(vObj * vec3(1300., 260., 1300.)) - .5) * .9), far); diffuseColor.rgb *= mix(.55, 1.1, vFur.x) * mix(.72, 1.28, vn3(vObj * vec3(1100., 160., 1100.))); kSheen = vSurf.z; }`,
  },
};
CODE.furbase = { ...CODE.fur, color: "{ float keep = clamp(vFur.y * 1.5 - (vn3(vObj * 210.) * .5 + vn3(vObj * 70.) * .5) * .75, 0., 1.); diffuseColor.a = keep * vSurf.w * mix(.8, 1.1, vn3(vObj * 1400.)); diffuseColor.rgb *= .8; kSheen = 0.; }" };
const mats = new Map();
function material(kind, name) {
  const key = kind + ":" + (name || ""); let m = mats.get(key); if (m) return m;
  const info = name && D.tex[name], code = CODE[kind] || CODE.cloth, o = { vertexColors: true, side: ["skin", "eye"].includes(kind) ? T.FrontSide : T.DoubleSide };
  if (kind === "lens") { m = new T.MeshPhysicalMaterial({ vertexColors: true, transparent: true, opacity: .16, roughness: .05, metalness: 0, depthWrite: false }); mats.set(key, m); return m; }
  if (kind === "shade") { m = new T.MeshPhysicalMaterial({ vertexColors: true, roughness: .08, metalness: .3, side: T.DoubleSide }); mats.set(key, m); return m; }
  if (kind === "cornea") { m = new T.MeshPhysicalMaterial({ color: "#ffffff", transparent: true, opacity: .10, roughness: .04, depthWrite: false });
    m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace("#include <opaque_fragment>", `#include <opaque_fragment>
      vec3 rv = reflect(-normalize(vViewPosition), normal); float gl = smoothstep(.955, .975, dot(rv, normalize(vec3(-.42, .52, .74)))) * .95 + .35 * smoothstep(.985, .993, dot(rv, normalize(vec3(.38, -.25, .89)))); gl_FragColor = vec4(mix(gl_FragColor.rgb, vec3(1.), min(1., gl * 2.)), max(gl_FragColor.a, min(1., gl)));`); }; mats.set(key, m); return m; }
  if (info && !kind.startsWith("fur")) { o.map = tex(name, true); if (info.n) { o.normalMap = tex(name + "_n"); o.normalScale = new T.Vector2(kind === "hair" || kind === "wisp" ? .4 : 1.5, kind === "hair" || kind === "wisp" ? .4 : 1.5); } }
  if (kind === "fur") o.alphaTest = .5; if (kind === "wisp" || kind === "brow" || kind === "furbase") { o.transparent = true; o.depthWrite = false; o.polygonOffset = true; o.polygonOffsetFactor = -1; }
  m = new T.MeshStandardMaterial(o); if (kind.startsWith("fur")) m.defines = { ...m.defines, USE_UV: "" };
  m.onBeforeCompile = (s) => {
    if (kind.startsWith("fur")) s.uniforms.tFur = { value: tex("fur") };
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>" + V_HEAD + (code.vpars || "")).replace("#include <begin_vertex>", "#include <begin_vertex>\nvSurf = aSurf; vObj = position;" + (code.v || ""));
    let f = s.fragmentShader.replace("#include <common>", "#include <common>" + F_HEAD + (code.fpars || "").replace("vUv2", "vUv"));
    if (code.map) f = f.replace("#include <map_fragment>", "").replace("#include <color_fragment>", code.map); else f = f.replace("#include <color_fragment>", "#include <color_fragment>\n" + code.color.replaceAll("vUv2", "vUv"));
    f = f.replace("#include <roughnessmap_fragment>", "float roughnessFactor = vSurf.x;").replace("#include <metalnessmap_fragment>", "float metalnessFactor = vSurf.y;").replace("#include <opaque_fragment>", SHEEN + (code.out ? "\n" + code.out : ""));
    if (code.skin) f = f.replace("#include <lights_physical_pars_fragment>", SKIN_LIGHT());
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => "po-person-" + (CODE[kind] ? kind : "cloth"); m.waits = [o.map, o.normalMap, kind.startsWith("fur") ? tex("fur") : null].filter(Boolean); mats.set(key, m); return m;
}
// roughness, metalness, sheen, (fur: hairs per picture)
const SURF = { skin: [.5, 0, .22, 0], keep: [.35, 0, 0, 0], button: [.3, 0, 0, 0], tie: [.5, 0, .2, 0], shoe: [.45, 0, 0, 0], sole: [.75, 0, 0, 0], hair: [.6, 0, .25, 0], brow: [.7, 0, 0, 0], topDark: [.7, 0, 0, 0], beard: [.55, 0, .15, 0], metal: [.28, .95, 0, 0], frame: [.25, .1, 0, 0], lens: [.08, 0, 0, 0], shirt: [.8, 0, .2, 0], blazer: [.82, 0, .22, 0] }, CLOTH = [.9, 0, .25, 0];

// ---------- what a look is made of ----------
const lum = (c) => { const [r, g, b] = rgb(c); return r * .3 + g * .6 + b * .1; }, mixc = (a, b, t) => "#" + new T.Color(a).lerp(new T.Color(b), t).getHexString();
const dk = (c, k = .1) => tone(c, lum(c) < .02 ? .06 : -k);
const hash = (s) => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h ^= h >>> 13; h = Math.imul(h, 0x5bd1e995); return (h ^ h >>> 15) >>> 0; };
/** Which of the eight faces somebody has: their own choice, else one that follows from the rest of the head. */
const faceOf = window.faceOf = (L) => (Number.isInteger(L.face) && L.face >= 0 && L.face < 8 ? L.face : (hash([L.skin, L.hair, L.eyes, !!L.fem].join()) >>> 4) % 8);
const HAIR = { short: "short", sidepart: "side", spiky: "spiky", curly: "curly", long: "long", bob: "bob", bun: "bun", ponytail: "pony", braid: "braid" };
// fur: length (m), layers, hairs per picture, how much it hangs, how dense the ground is
const FUR = { buzz: [.0042, 6, 26, 0, .95], afro: [.054, 24, 15, -.55, 1], balding: [.009, 8, 22, .3, 1], mohawk: [.058, 22, 15, 0, 1], stubble: [.0006, 1, 34, 0, .5], full: [.011, 10, 24, .7, 1], mustache: [.0065, 8, 26, .8, 1], chin: [.013, 11, 24, .6, 1], goatee: [.010, 9, 24, .7, 1] };
function partsOf(L, F, sex) {
  const has = (n) => D.part.get(n + "." + sex) || D.part.get(n) || D.part.get(n + "." + (sex === "m" ? "f" : "m")), out = [], add = (n, o) => { const p = has(n); if (p) out.push({ p, ...o }); };
  const top = F.topStyle, bot = F.bottomStyle, suited = top === "suit" || top === "blazer";
  add(suited ? "suit" : has(top) ? top : "tshirt", { layer: "top" }); // (nobody goes without, whatever the look says)
  if (top !== "dress") add((top === "suit" && !/skirt|shorts|bermuda/.test(bot)) || (top === "blazer" && bot === "pants") ? "trousers" : has(bot) ? bot : "pants", { layer: "bottom" });
  add(has(F.shoes) ? F.shoes : "dark", { layer: "shoe" });
  let hs = F.hairStyle; const hat = F.hat;
  if (hat !== "none") { if (hs === "afro" || hs === "curly") hs = L.fem ? "bob" : "short"; if (hs === "bun") hs = "side"; if (hat === "hood" && ["ponytail", "braid"].includes(hs)) hs = "side"; }
  if (FUR[hs]) add(hs === "afro" ? "buzz" : hs, { layer: "hair", fur: FUR[hs] }); else if (HAIR[hs]) add(HAIR[hs], { layer: "hair" }); else if (hs === "side") add("side", { layer: "hair" });
  if (hs === "mohawk") add("buzz", { layer: "hair", fur: [.0016, 3, 34, 0, .8] });
  if (F.beard === "long") { add("longbeard", { layer: "beard" }); add("full", { layer: "beard", fur: [.006, 6, 24, .7, 1] }); } else if (FUR[F.beard]) add(F.beard, { layer: "beard", fur: FUR[F.beard] });
  if (F.glasses === "square") add("glasses", { layer: "glasses" });
  if (hat !== "none") add(hat, { layer: "hat" });
  return out;
}
function paint(L, F, color) {
  const suit = F.topStyle === "suit", blazer = F.topStyle === "blazer", top = L.top || color || "#61afef", hair = L.hair || "#3b2a20", skin = L.skin || "#f1c9a5", hat = F.hatColor, sun = F.glasses === "sun";
  const jacket = suit ? top : L.blazer || "#2c3e5c", bottom = suit ? top : blazer && F.bottomStyle === "pants" ? L.bottom || "#2f3548" : L.bottom || "#2f3548";
  const wig = lum(hair) < .02 ? tone(hair, .02) : hair;
  return { skin, top, topDark: "#17110e", bottom, blazer: jacket, shirt: blazer ? top : F.topStyle === "hoodie" ? tone(top, lum(top) > .5 ? -.2 : .3) : "#f1f0ec", tie: F.tie, button: (suit || blazer) && lum(jacket) < .3 ? "#1b1a1f" : "#efe9dd", keep: "#ffffff",
    shoe: F.shoeColor, sole: F.shoes === "dark" || F.shoes === "loafers" || F.shoes === "boots" || F.shoes === "heels" ? dk(F.shoeColor, .14) : lum(F.shoeColor) > .5 ? "#cfcfcf" : "#f0eee9", sock: F.shoes === "hightops" ? F.shoeColor : F.shoes === "sandals" ? "#8a6a4c" : F.shoes === "dark" || F.shoes === "loafers" ? "#2a2a30" : "#ecebe6",
    hair: wig, beard: F.beardColor || hair, brow: mixc(F.hairStyle === "bald" ? F.beardColor || hair : hair, "#2a1a12", .55), hat, hatDark: dk(hat, .1), metal: "#d9b25a", frame: F.glasses === "round" ? "#c79c45" : sun ? "#17151a" : "#26262c", lens: sun ? "#15181f" : "#dfeaf2" };
}

// ---------- the body ----------
const shapes = new Map(), HEAD = 1.075; // a slightly larger head reads better from above
const addSparse = (v, s, w = 1) => { if (!w) return; const { i, d } = s; for (let k = 0; k < i.length; k++) { const j = i[k] * 3; v[j] += d[k * 3] / 64000 * w; v[j + 1] += d[k * 3 + 1] / 64000 * w; v[j + 2] += d[k * 3 + 2] / 64000 * w; } };
const mid = (v, list) => { let x = 0, y = 0, z = 0; for (const i of list) { x += v[i * 3]; y += v[i * 3 + 1]; z += v[i * 3 + 2]; } const n = list.length; return new T.Vector3(x / n, y / n, z / n); };
function shapeOf(sex, body, R, face, old) {
  const key = [sex, body, R.african, R.asian, face, old].join(), hit = shapes.get(key); if (hit) return hit;
  const src = D.shapes[sex + ":" + body] || D.shapes[sex + ":normal"], v = new Float32Array(NV * 3); for (let i = 0; i < v.length; i++) v[i] = src[i] / D.q;
  addSparse(v, D.race[sex + ":african"], R.african); addSparse(v, D.race[sex + ":asian"], R.asian); addSparse(v, D.race[sex + ":old"], old); addSparse(v, D.faces[sex + face]);
  const nk = mid(v, D.joints.head), hb = D.B.head;
  for (let i = 0; i < NV; i++) { let w = 0; for (let k = 0; k < 4; k++) if (D.joint4[i * 4 + k] === hb) w += D.weight4[i * 4 + k] / 255; if (w) { const f = (HEAD - 1) * w; v[i * 3] += (v[i * 3] - nk.x) * f; v[i * 3 + 1] += (v[i * 3 + 1] - nk.y) * f; v[i * 3 + 2] += (v[i * 3 + 2] - nk.z) * f; } }
  let lo = 9, hi = -9; for (let i = 0; i < NBODY; i++) { const y = v[i * 3 + 1]; if (y < lo) lo = y; if (y > hi) hi = y; }
  for (let i = 0; i < NV; i++) v[i * 3 + 1] -= lo;
  const J = {}; for (const k in D.joints) J[k] = mid(v, D.joints[k]);
  // the skull, for headphones: half its width at the ears, its middle and its top
  let hw = 0, zs = 0, zn = 0; for (let i = 0; i < NBODY; i++) { const x = v[i * 3], y = v[i * 3 + 1], z = v[i * 3 + 2]; if (Math.abs(y - J.lidL.y) < .02 && y > J.head.y && z < J.lidL.z - .04 && x > hw) hw = x; if (x > .075 && Math.abs(y - J.lidL.y + .005) < .03) { zs += z; zn++; } }
  const lobe = new T.Vector3(0, 9, 0); for (let i = 0; i < NBODY; i++) { const x = v[i * 3], y = v[i * 3 + 1], z = v[i * 3 + 2]; if (x > .062 && y > J.mouth.y + .004 && y < lobe.y && z < J.lidL.z - .055 && Math.abs(z - (zn ? zs / zn : 0)) < .03 && x > hw - .03) lobe.set(x, y, z); }
  const out = { v, J, sex, lobe, top: hi - lo, skull: { hw, y: J.lidL.y - .012, z: zn ? zs / zn : J.head.z, top: hi - lo } };
  if (shapes.size > 24) shapes.delete(shapes.keys().next().value); shapes.set(key, out); return out;
}
/** Hangs a piece on a body: places of its own vertices. */
function fit(p, v) {
  const n = p.bi.length / 3, out = new Float32Array(n * 3), s = p.scale.map(([a, b, d], k) => Math.abs(v[a * 3 + k] - v[b * 3 + k]) * 10 / d / D.q);
  for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { let q = p.bo[i * 3 + k] * s[k]; for (let c = 0; c < 3; c++) q += v[p.bi[i * 3 + c] * 3 + k] * p.bw[i * 3 + c] / 8192; out[i * 3 + k] = q; }
  return out;
}
/** Smooth normals of a mesh whose corners `idx` point into render vertices with places `src`. */
function normalsOf(pos, src, idx) {
  const N = new Float32Array(pos.length);
  for (let i = 0; i < idx.length; i += 3) {
    const a = src[idx[i]] * 3, b = src[idx[i + 1]] * 3, c = src[idx[i + 2]] * 3, ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2], wx = pos[c] - pos[a], wy = pos[c + 1] - pos[a + 1], wz = pos[c + 2] - pos[a + 2];
    const x = uy * wz - uz * wy, y = uz * wx - ux * wz, z = ux * wy - uy * wx; for (const k of [a, b, c]) { N[k] += x; N[k + 1] += y; N[k + 2] += z; }
  }
  for (let i = 0; i < N.length; i += 3) { const l = Math.hypot(N[i], N[i + 1], N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; } return N;
}
const UN = ["blink", "jaw", "smile", "sad", "up", "down", "squint", "oo", "wide", "press", "ee", "fun", "smirk", "inner", "browL", "browR", "lidd", "sneer", "puff", "low", "gx", "gy"];

const FACE_RATE = { blink: 45, jaw: 22, oo: 20, ee: 20, fun: 20, press: 16, low: 18, gx: 34, gy: 34, lidd: 22, wide: 12 };

/** Brows whose inner ends sit low look cross: each is turned about its middle. Gives what to add to every place. */
function browTurn(q, a) {
  const out = new Float32Array(q.length), c = [[0, 0, 0], [0, 0, 0]]; for (let i = 0; i < q.length; i += 3) { const e = c[q[i] > 0 ? 0 : 1]; e[0] += q[i]; e[1] += q[i + 1]; e[2]++; }
  for (let i = 0; i < q.length; i += 3) { const L = q[i] > 0, e = c[L ? 0 : 1], x = q[i] - e[0] / e[2], b = L ? -a : a; out[i + 1] = x * Math.sin(b); } return out;
}
class Mesh3 { // gathers vertices for one draw call
  constructor(kind, name) { this.kind = kind; this.name = name; this.P = []; this.N = []; this.U = []; this.C = []; this.S = []; this.J = []; this.W = []; this.F = []; this.I = []; this.M = null; }
  build() {
    const g = new T.BufferGeometry(), f = (n, a, k) => g.setAttribute(n, new T.Float32BufferAttribute(a, k)); f("position", this.P, 3); f("normal", this.N, 3); f("uv", this.U, 2); f("color", this.C, 3); f("aSurf", this.S, 4); if (this.F.length) f("aFur", this.F, 2);
    g.setAttribute("skinIndex", new T.BufferAttribute(new Uint8Array(this.J), 4)); g.setAttribute("skinWeight", new T.BufferAttribute(new Uint8Array(this.W), 4, true)); g.setIndex(this.P.length / 3 > 65535 ? new T.BufferAttribute(new Uint32Array(this.I), 1) : new T.BufferAttribute(new Uint16Array(this.I), 1));
    if (this.M) { g.morphAttributes.position = this.M.map((a) => new T.Float32BufferAttribute(a, 3)); g.morphTargetsRelative = true; }
    g.boundingSphere = new T.Sphere(new T.Vector3(0, .9, 0), 1.8); return g;
  }
}
/** The room inside a hat, seen from the middle of the head: how far the cloth is away in every direction. */
function hatRoom(pos, src, idx, c) {
  const NA = 36, NP = 24, R = new Float32Array(NA * NP).fill(9), a = new T.Vector3();
  for (let i = 0; i < idx.length; i += 3) for (let u = 0; u <= 4; u++) for (let w = 0; w <= 4 - u; w++) {
    const k = [u / 4, w / 4, 1 - (u + w) / 4]; a.set(0, 0, 0); for (let q = 0; q < 3; q++) { const j = src[idx[i + q]] * 3; a.x += pos[j] * k[q]; a.y += pos[j + 1] * k[q]; a.z += pos[j + 2] * k[q]; } a.sub(c);
    const r = a.length(), ph = Math.acos(a.y / r) / Math.PI * NP | 0, az = ((Math.atan2(a.x, a.z) / 6.2832 + 1) % 1) * NA | 0; if (r < R[ph * NA + az]) R[ph * NA + az] = r;
  }
  const low = new Float32Array(NA); for (let z = 0; z < NA; z++) for (let p = 0; p < NP; p++) if (R[p * NA + z] < 9 && R[p * NA + z] < .16) low[z] = p + 1;
  return (x, y, z) => { const r = Math.hypot(x, y, z) || 1e-6, ph = Math.acos(y / r) / Math.PI * NP, az = ((Math.atan2(x, z) / 6.2832 + 1) % 1) * NA | 0; if (ph > low[az]) return 1; let m = 9; for (let p = Math.max(0, (ph | 0) - 1); p <= Math.min(NP - 1, (ph | 0) + 1); p++) m = Math.min(m, R[p * NA + az]); return m > 8 ? 1 : Math.min(1, (m - .006) / r); };
}

/** The room below a loose top: its hem and how far it stands off, all around the waist. */
function hemRoom(p, pos, cz) {
  const NA = 40, NY = 80, H = .015, R = new Float32Array(NA * NY).fill(9), hem = new Float32Array(NA).fill(9), src = p.src, idx = p.idx, arms = new Set(["arm", "fore", "twist", "hand"].flatMap((n) => [D.B[n + "L"], D.B[n + "R"]]));
  for (let i = 0; i < idx.length; i += 3) { if (arms.has(p.jo[src[idx[i]] * 4])) continue; for (let u = 0; u <= 5; u++) for (let w = 0; w <= 5 - u; w++) { const k = [u / 5, w / 5, 1 - (u + w) / 5]; let x = 0, y = 0, z = -cz; for (let q = 0; q < 3; q++) { const j = src[idx[i + q]] * 3; x += pos[j] * k[q]; y += pos[j + 1] * k[q]; z += pos[j + 2] * k[q]; } const a = ((Math.atan2(x, z) / 6.2832 + 1) % 1) * NA | 0, b = Math.min(NY - 1, Math.max(0, (y - .5) / H | 0)), r = Math.hypot(x, z); R[b * NA + a] = Math.min(R[b * NA + a], r); hem[a] = Math.min(hem[a], y); } }
  return (x, y, z) => { z -= cz; const f = ((Math.atan2(x, z) / 6.2832 + 1) % 1) * NA, a = f | 0, b = (y - .5) / H | 0, r = Math.hypot(x, z) || 1e-6; let h = -9, m = 9; for (let d = -1; d <= 1; d++) { const q = (a + d + NA) % NA; if (hem[q] < 9) h = Math.max(h, hem[q]); for (let e = -1; e <= 1; e++) if (b + e >= 0 && b + e < NY) m = Math.min(m, R[(b + e) * NA + q]); } return { above: y - h, f: m > 8 ? 1 : Math.min(1, (m - .009) / r) }; };
}

const made = new Map(); // look -> its meshes (shared by everybody who wears it)
export function buildLook(look, color) {
  const L = look || {}, key = JSON.stringify([L, color]), hit = made.get(key); if (hit) return hit;
  const F = outfit(L), sex = L.fem ? "f" : "m", C = paint(L, F, color), B = D.B, sl = lum(C.skin);
  const african = Math.max(0, Math.min(1, (.36 - sl) / .2)), face = faceOf(L), asian = sl > .3 && (face === 2 || face === 5) ? .8 : 0, h = face, old = F.hairStyle === "balding" || (lum(C.hair) > .22 && rgb(C.hair)[0] - rgb(C.hair)[2] < .05) ? .35 : .06;
  const S = shapeOf(sex, L.body || "normal", { african, asian }, face, old), v = S.v, list = partsOf(L, F, sex), groups = new Map();
  const group = (kind, name, tag = "") => { const k = kind + ":" + name + ":" + tag; let g = groups.get(k); if (!g) groups.set(k, g = new Mesh3(kind, name)); return g; };
  const units = UN.map((u) => { const w = new Float32Array(v); if (D.units[u]) addSparse(w, D.units[u], HEAD); return w; });
  const lash = sex === "m" ? .42 : .85, slotC = D.slots.map((s) => rgb(C[s] || "#888888")), slotS = D.slots.map((s) => SURF[s] || CLOTH), k0 = 1 / .604; // (pictures are 80% grey on average)

  // what hides what: clothes hide the skin below, a loose top the waistband, trousers the tucked shirt and the shafts of the shoes
  const layer = (n) => list.filter((q) => q.layer === n), topP = layer("top")[0], tucked = topP && topP.p.under === 1, bits = (ps) => { const m = new Uint8Array(NV >> 3 | 1); for (const { p } of ps) for (let i = 0; i < p.hide.length; i++) m[i] |= p.hide[i]; return m; };
  const near = (ps) => { const m = new Uint8Array(NV >> 3 | 1); for (const { p } of ps) for (let i = 0; i < p.near.length; i++) m[i] |= p.near[i]; return m; };
  const on = (m, i) => m[i >> 3] >> (i & 7) & 1, skinHide = bits(list), over = { top: tucked ? bits(layer("bottom")) : null, bottom: tucked ? null : bits(layer("top")), shoe: bits([...layer("bottom"), ...(F.topStyle === "dress" ? layer("top") : [])]) };

  // no thighs inside a skirt: they would only come through it
  const skirt = list.find((q) => ["skirt", "longskirt", "dress", "shorts", "bermuda"].includes(q.p.name.split(".")[0])); if (skirt) { const q = fit(skirt.p, v); let hem = 9; for (let i = 1; i < q.length; i += 3) hem = Math.min(hem, q[i]); const legs = [B.thighL, B.thighR, B.shinL, B.shinR, B.hips]; for (let i = 0; i < NBODY; i++) if (legs.includes(D.joint4[i * 4]) && v[i * 3 + 1] > hem + (/^(shorts|bermuda)/.test(skirt.p.name) ? .012 : .05) && v[i * 3 + 1] < S.J.hips.y) skinHide[i >> 3] |= 1 << (i & 7); }

  // skin: head (with its expressions) and body
  const nrm = (() => { const s = D.skin, all = new Uint16Array(s.head.length + s.body.length); all.set(s.head); all.set(s.body, s.head.length); return normalsOf(v, s.src, all); })(), dark = african > .5, skinT = (dark ? "skind_" : "skin_") + sex, mean = D.tex[skinT].mean, sc = rgb(C.skin).map((c, i) => c / mean[i]);
  const skinNear = near(list), sunk = new Float32Array(v); for (let i = 0; i < NBODY; i++) if (on(skinNear, i)) for (let k = 0; k < 3; k++) sunk[i * 3 + k] -= nrm[i * 3 + k] * (D.joint4[i * 4] === B.thighL || D.joint4[i * 4] === B.thighR ? .030 : .012); // skin right below cloth gives way
  // colour in the face: warm cheeks, nose and ears, quieter lips for men
  const mo = S.J.mouth, ey = S.J.lidL, fair = 1 - african * .6, bl = (sex === "f" ? .30 : .17) * fair, flush = (x, y, z) => {
    const ax = Math.abs(x), G = (cx, cy, rx, ry) => Math.exp(-(((ax - cx) / rx) ** 2) - ((y - cy) / ry) ** 2), front = z > ey.z - .06 ? 1 : 0, my = mo.y + (ey.y - mo.y) * .42;
    const w = front * bl * (G(.046, my, .021, .017) + .55 * G(0, my + .003, .013, .012)) + (front ? 0 : .10 * fair * Math.min(1, Math.max(0, (ax - .072) / .01))), l = front * G(0, mo.y, .027, .0095), d = sex === "m" ? .30 * l : 0, u = front * .10 * G(ey.x || .032, ey.y - .017, .017, .007), k = front * (sex === "f" ? .30 : .42) * fair * G(ey.x || .032, ey.y + .009, .019, .009);
    if (ax < .034 && Math.abs(y - mo.y) < .030 && z > ey.z - .08) { const q = Math.min(1, Math.max(0, (mo.z - .014 - .60 * ax - z) / .012)); if (q > 0) return [1 - .62 * q, 1 - .80 * q, 1 - .78 * q]; } // the inside of the mouth is dark
    return [(1 + .05 * w + u + k) * (1 - .62 * d), (1 - .62 * w + u + k * 1.05) * (1 - .30 * d), (1 - .55 * w + u + k * 1.2) * (1 - .34 * d)];
  };
  const skinPart = (idx, tag, morph) => {
    const g = group("skin", skinT, tag), map = new Map(), s = D.skin; g.shadow = true; if (morph) g.M = UN.map(() => []);
    for (let i = 0; i < idx.length; i += 3) {
      const t = [idx[i], idx[i + 1], idx[i + 2]]; if (t.every((q) => on(skinHide, s.src[q]))) continue;
      for (const q of t) { let j = map.get(q); if (j === undefined) { j = g.P.length / 3; map.set(q, j); const a = s.src[q], b = a * 3; g.P.push(sunk[b], sunk[b + 1], sunk[b + 2]); g.N.push(nrm[b], nrm[b + 1], nrm[b + 2]); g.U.push(s.uv[q * 2] / 65535, s.uv[q * 2 + 1] / 65535); if (morph) { const [cr, cg, cb] = flush(v[b], v[b + 1], v[b + 2]); g.C.push(sc[0] * cr, sc[1] * cg, sc[2] * cb); } else g.C.push(...sc); g.S.push(...SURF.skin); for (let k = 0; k < 4; k++) { g.J.push(D.joint4[a * 4 + k]); g.W.push(D.weight4[a * 4 + k]); } if (morph) units.forEach((w, k) => g.M[k].push(w[b] - v[b], w[b + 1] - v[b + 1], w[b + 2] - v[b + 2])); } g.I.push(j); }
    }
  };
  skinPart(D.skin.head, "head", true); skinPart(D.skin.body, "body", false);

  // clothes, hair, glasses ...
  const hatP = layer("hat")[0]; let room = null; const crown = new T.Vector3(0, S.J.lidL.y + .035, S.J.head.z + .012);
  // the eyeballs turn about their middles: one shape for sideways, one for down
  const roll = (q, u, kind) => {
    const out = new Float32Array(q); if (kind !== "eye" && kind !== "cornea") return out; const c = [[1e9, -1e9, 1e9, -1e9, 1e9, -1e9], [1e9, -1e9, 1e9, -1e9, 1e9, -1e9]];
    for (let i = 0; i < q.length; i += 3) { const e = c[q[i] > 0 ? 0 : 1]; for (let k = 0; k < 3; k++) { e[k * 2] = Math.min(e[k * 2], q[i + k]); e[k * 2 + 1] = Math.max(e[k * 2 + 1], q[i + k]); } }
    for (let i = 0; i < q.length; i += 3) { const e = c[q[i] > 0 ? 0 : 1], x = q[i] - (e[0] + e[1]) / 2, y = q[i + 1] - (e[2] + e[3]) / 2, rr = (e[3] - e[2]) / 2, z = q[i + 2] - (e[5] - rr); if (u === "gx") { out[i] += z; out[i + 2] -= x; } else { out[i + 1] -= z; out[i + 2] += y; } } return out;
  };
  // teeth are hard: the upper row stays where it is, the lower one goes with the jaw, each tooth as a whole
  const bite = (p, q, w, u) => {
    if (u !== "jaw") return q; const m = fit(p, w), n = q.length / 3, up = new Int32Array(n).map((_, i) => i), root = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
    for (let i = 0; i < p.idx.length; i += 3) { const a = root(p.src[p.idx[i]]); up[root(p.src[p.idx[i + 1]])] = a; up[root(p.src[p.idx[i + 2]])] = a; }
    const S = new Map(); let deep = 0; for (let i = 0; i < n; i++) { const k = root(i), e = S.get(k) || [0, 0]; e[0] += q[i * 3 + 1] - m[i * 3 + 1]; e[1]++; S.set(k, e); } for (const e of S.values()) deep = Math.max(deep, e[0] / e[1]);
    const low = new Uint8Array(n); let c = 0; const d = [0, 0, 0]; for (let i = 0; i < n; i++) { const e = S.get(root(i)); if (e[0] / e[1] > deep * .5) { low[i] = 1; c++; for (let k = 0; k < 3; k++) d[k] += m[i * 3 + k] - q[i * 3 + k]; } }
    const out = new Float32Array(q); if (c) for (let i = 0; i < n; i++) if (low[i]) for (let k = 0; k < 3; k++) out[i * 3 + k] += d[k] / c; return out;
  };
  const place = ({ p, layer: ly, fur }) => {
    const turn = p.mat === "brow" && /^brow/.test(p.name) ? browTurn(fit(p, v), sex === "f" ? [.17, .13, .21, .03][h % 4] : [.03, .06, .13, .03][h % 4]) : null, fitB = (w) => { const q = fit(p, w); if (turn) for (let i = 0; i < q.length; i++) q[i] += turn[i]; return q; };
    const pos = fitB(v), n = p.n, N = normalsOf(pos, p.src, p.idx), kind = fur ? "fur" : ly === "glasses" ? "cloth" : p.mat === "hair" ? "hair" : p.mat === "brow" ? "brow" : p.mat === "keep" ? "keep" : p.mat === "eye" ? "eye" : p.mat === "cornea" ? "cornea" : "cloth";
    if (ly === "hat") room = hatRoom(pos, p.src, p.idx, crown);
    if (ly === "hair" && room) for (let i = 0; i < pos.length; i += 3) { const x = pos[i] - crown.x, y = pos[i + 1] - crown.y, z = pos[i + 2] - crown.z, f = room(x, y, z); if (f < 1) { pos[i] = crown.x + x * f; pos[i + 1] = crown.y + y * f; pos[i + 2] = crown.z + z * f; } }
    let high = null; if (ly === "bottom" && !tucked && topP) { const q = hemRoom(topP.p, fit(topP.p, v), S.J.hips.z); high = new Uint8Array(pos.length / 3); for (let i = 0; i < pos.length; i += 3) { const { above, f } = q(pos[i], pos[i + 1], pos[i + 2]); if (above > .07) high[i / 3] = 1; if (above > -.022) { pos[i] *= f; pos[i + 2] = S.J.hips.z + (pos[i + 2] - S.J.hips.z) * f; } } } // trousers and skirts stay inside a loose top
    const hide = ly === "bottom" ? null : over[ly], ankle = S.J.footL.y + .015, lens = D.S.lens, tie = D.S.tie, noTie = F.topStyle === "blazer", morph = p.face ? units.map((w, k) => (k >= UN.length - 2 ? roll(pos, UN[k], kind) : p.name === "teeth" ? bite(p, pos, w, UN[k]) : fitB(w))) : null, layers = fur ? fur[1] : 1;
    for (let l = 0; l < layers; l++) {
      const ground = fur && l === 0, map = new Map(), lk = layers > 1 ? l / (layers - 1) : 0, len = fur ? fur[0] * lk : 0;
      for (let i = 0; i < p.idx.length; i += 3) {
        const t = [p.idx[i], p.idx[i + 1], p.idx[i + 2]], sl0 = p.slot[t[0]]; if (noTie && sl0 === tie) continue; if (p.name === "spiky" && t.some((q, k) => Math.abs(pos[p.src[q] * 3 + 1] - pos[p.src[t[(k + 1) % 3]] * 3 + 1]) > .05)) continue; if (high && t.every((q) => high[p.src[q]])) continue; if (hide && t.every((q) => on(hide, p.bi[p.src[q] * 3]) && (ly !== "shoe" || pos[p.src[q] * 3 + 1] > ankle))) continue;
        const sun = F.glasses === "sun", g = sl0 === lens && kind !== "cornea" ? group(sun ? "shade" : "lens", null)   : group(ground ? "furbase" : kind, p.tex, fur ? "fur" + ly : p.mat === "keep" ? "in" : p.face ? "face" : ly === "glasses" ? "glasses" : ""); if (!["brow", "lens", "eye", "cornea", "keep"].includes(p.mat) && (kind !== "fur" || fur[0] > .02) && g.kind !== "lens") g.shadow = true; g.inside = p.mat === "keep"; g.far = p.mat === "cornea"; if (morph && !g.M) g.M = UN.map(() => []);
        for (const q of t) {
          let j = map.get(q); if (j !== undefined && map.g !== g) j = map.get(q + "g" + sl0);
          if (j === undefined) {
            j = g.P.length / 3; map.set(map.g && map.g !== g ? q + "g" + sl0 : q, j); map.g ||= g; const a = p.src[q], b = a * 3, sc_ = slotC[p.slot[q]], sf = slotS[p.slot[q]], m = p.tex && !fur && kind !== "keep" && kind !== "eye" ? k0 : 1, dn = fur ? p.shell[q] / 255 : 0, ln = len * (fur === FUR.afro ? .18 + .82 * dn * dn : fur && p.name === "mohawk" ? Math.min(1, .35 + dn * .75) : Math.min(1, .4 + dn * .8));
            g.P.push(pos[b] + N[b] * ln, pos[b + 1] + N[b + 1] * ln - (fur ? fur[3] * ln * lk * .7 : 0), pos[b + 2] + N[b + 2] * ln); g.N.push(N[b], N[b + 1], N[b + 2]); g.U.push(p.uv[q * 2] / 65535 * p.uvs, p.uv[q * 2 + 1] / 65535 * p.uvs);
            if (kind === "eye") g.C.push(...rgb(F.eyes)); else if (p.name === "teeth") g.C.push(1.06, 1.05, 1.04); else g.C.push(sc_[0] * m, sc_[1] * m, sc_[2] * m); if (fur) { g.S.push(sf[0] + .1, 0, sf[2], ground ? fur[4] : fur[2]); g.F.push(lk, dn); } else if (kind === "brow") g.S.push(.7, 0, 0, /^lash/.test(p.name) ? lash : .9); else g.S.push(...sf);
            for (let k = 0; k < 4; k++) { g.J.push(p.jo[a * 4 + k]); g.W.push(p.we[a * 4 + k]); } if (g.M) (morph || units).forEach((w, k) => (morph ? g.M[k].push(w[b] - pos[b], w[b + 1] - pos[b + 1], w[b + 2] - pos[b + 2]) : g.M[k].push(0, 0, 0)));
          } g.I.push(j);
        }
      }
    } p.low = 9;
    if (ly === "shoe") { let lo = 9; for (let i = 1; i < pos.length; i += 3) if (pos[i] < lo) lo = pos[i]; return lo; } return 0;
  };
  if (hatP) place(hatP); let floor = 0; for (const q of list) if (q !== hatP) floor = Math.min(floor, place(q));
  const extra = (n) => { const p = D.part.get(n); if (p) place({ p, layer: "face" }); }; extra("eyes"); extra("cornea"); extra("teeth"); extra("tongue"); extra("lash." + sex); extra("brow." + sex + h % 4);

  const meshes = [...groups.values()].filter((g) => g.I.length).map((g) => ({ geo: g.build(), name: g.name, mat: material(g.kind, g.name), shadow: !!g.shadow, inside: !!g.inside, order: g.far ? 2 : g.kind === "brow" || g.kind === "furbase" ? 1 : g.kind === "lens" ? 3 : 0 }));
  for (const m of [...meshes]) if (m.mat === material("hair", m.name)) meshes.push({ ...m, mat: material("wisp", m.name), shadow: false, order: 1 }); // the thin ends of the strands, softly over everything
  const waits = [...new Set(meshes.flatMap((m) => m.mat.waits || []))], out = { key, meshes, sex, S, F, C, lift: -floor, heels: F.shoes === "heels", look: L, waits, get ready() { return waits.every((t) => t.ok); }, load: () => Promise.all(waits.map((t) => t.load)) };
  made.set(key, out); if (made.size > 40) for (const [k, q] of made) if (!q.users && q !== out) { for (const m of q.meshes) m.geo.dispose(); made.delete(k); break; }
  return out;
}

// ---------- headphones and ear studs ----------
function phones(kit, S, F, accent, big, mic) { // band over the head, a cushion on each ear
  const { hw, y, z, top } = S.skull, bald = ["bald", "buzz", "balding"].includes(F.hairStyle), y0 = y - .012, R0 = hw + (bald ? .010 : .018), up = top - y0 + (bald ? .006 : .020) + (F.hat !== "none" ? .022 : 0), m = S.J.mouth;
  kit.tube([...Array(13).keys()].map((i) => { const a = Math.PI * i / 12; return [Math.cos(a) * R0, y0 + Math.sin(a) * up, z - .004]; }), big ? .0075 : .0055, big ? "#26262b" : "#2a2a30", "satin", { n: 40 });
  for (const sg of [1, -1]) kit.tilt(sg * (R0 - .010), y0 - .008, z - .002, 0, 0, -sg * Math.PI / 2, (q) => { q.cyl(big ? .037 : .029, big ? .035 : .027, .014, 0, 0, 0, "#141418", "leather"); q.cyl(big ? .033 : .025, big ? .029 : .021, .013, 0, .014, 0, big ? "#2f2f36" : "#33333a", "satin"); q.cyl(big ? .019 : .013, big ? .019 : .013, .003, 0, .027, 0, big ? accent : "#8d8f98", "satin"); });
  if (mic) { kit.tube([[-(R0 + .008), y0 - .018, z + .008], [-(R0 - .004), y0 - .055, z + .06], [-.042, m.y - .010, m.z + .022]], .0026, "#2a2a30", "satin"); kit.ball(.007, -.038, m.y - .010, m.z + .022, "#17171b", "matte"); }
}

/** Round glasses and sunglasses. */
function specs(k, S, F) {
  const e = S.J.lidL, sun = F.glasses === "sun", y = e.y - .002, z = e.z + .030, col = sun ? "#17151a" : "#b8923f", fin = sun ? "gloss" : "brass", w = sun ? .0285 : .023, x0 = e.x + .0015, th = sun ? .0024 : .0012, ear = S.skull;
  for (const sg of [1, -1]) {
    const x = sg * x0;
    if (sun) { const q = [[-w, .017], [w, .019], [w * .86, -.019], [-w * .80, -.019]]; k.tube(q.map((p) => [x + sg * p[0], y + p[1], z - Math.max(0, p[0]) * .22]), th, col, fin, { closed: true, n: 30, t: .3 }); k.tilt(x, y, z - .001, 0, sg * .11, 0, (h) => h.slab(q.map((p) => [sg * p[0] * .98, p[1] * .98]), .0016, 0, 0, 0, "#141a24", "gloss", { b: .0004, rough: .06, metal: .4 })); }
    else k.torus(w, th, x, y, z, col, fin, { n: 28 });
    const ox = sg * (x0 + w), oz = z - (sun ? .008 : .002), top = y + (sun ? .012 : .004), ex = sg * (ear.hw - .016); k.rod([ox, top, oz], [ex, y + .006, ear.z + .012], th, col, fin); k.rod([ex, y + .006, ear.z + .012], [ex, y - .016, ear.z - .012], th, col, fin);
  }
  k.tube([[-(x0 - w), y + .005, z], [0, y + .009, z + .003], [x0 - w, y + .005, z]], th, col, fin);
}

// ---------- somebody in the office ----------
const v1 = new T.Vector3(), v2 = new T.Vector3(), v3 = new T.Vector3(), v4 = new T.Vector3(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), q3 = new T.Quaternion(), mA = new T.Matrix4(), mB = new T.Matrix4(), eu = new T.Euler();
const basis = (m, dir, pole) => { v3.copy(dir).normalize(); v4.copy(pole).addScaledVector(v3, -pole.dot(v3)); if (v4.lengthSq() < 1e-8) v4.set(1, 0, 0).addScaledVector(v3, -v3.x); v4.normalize(); const c = new T.Vector3().crossVectors(v3, v4); return m.makeBasis(v3, v4, c); };
const ease = (t) => t * t * (3 - 2 * t);
const HANDS = { palm: 0 };

export class Person {
  constructor() {
    this.root = new T.Group();       // on the floor, turned the way the person looks
    this.body = new T.Group(); this.root.add(this.body);
    this.bones = D.bones.map((n) => { const b = new T.Bone(); b.name = n; return b; });
    D.parent.forEach((p, i) => { if (p >= 0) this.bones[p].add(this.bones[i]); });
    this.body.add(this.bones[0]); this.meshes = []; this.cur = null; this.props = {}; this.yaw = 0;
  }
  get ready() { return !this.look || this.look.ready; }
  wear(look, color) {
    const L = buildLook(look, color); if (this.look === L) return;
    if (this.look) this.look.users--; L.users = (L.users || 0) + 1; this.look = L; this.sex = L.sex; this.sc = TALL[L.sex] / L.S.top; this.body.scale.setScalar(this.sc);
    const N = L.S.J; this.N = N; const J = this.J = D.bones.map((n) => N[n]);
    this.bones.forEach((b, i) => { const p = D.parent[i]; b.position.copy(J[i]); if (p >= 0) b.position.sub(J[p]); });
    for (const m of this.meshes) m.removeFromParent(); this.skel?.dispose(); this.skel = new T.Skeleton(this.bones, J.map((j) => new T.Matrix4().makeTranslation(-j.x, -j.y, -j.z)));
    this.meshes = L.meshes.map((q) => { const m = new T.SkinnedMesh(q.geo, q.mat); m.castShadow = q.shadow; m.receiveShadow = q.order < 2; m.frustumCulled = false; m.renderOrder = q.order; m.bind(this.skel, new T.Matrix4()); m.inside = q.inside; this.body.add(m); return m; });
    const B = D.B; this.len = {}; this.curl = {}; this.palm = {};
    for (const s of ["L", "R"]) {
      this.len["arm" + s] = [J[B["fore" + s]].clone().sub(J[B["arm" + s]]), J[B["hand" + s]].clone().sub(J[B["fore" + s]])]; this.len["leg" + s] = [J[B["shin" + s]].clone().sub(J[B["thigh" + s]]), J[B["foot" + s]].clone().sub(J[B["shin" + s]])];
      // fingers curl around the line across the knuckles, towards the palm
      const ax = N["pinky" + s].clone().sub(N["index" + s]).normalize(), dir = N["fingend" + s].clone().sub(N["fing" + s]).normalize(), sg = s === "L" ? 1 : -1; if (new T.Vector3().crossVectors(ax, dir).dot(new T.Vector3(-sg, -1, 0)) < 0) ax.negate(); this.curl[s] = ax; this.palm[s] = { axis: this.len["arm" + s][1].clone().normalize() };
      // at rest the palms look down and back: this turn (about the forearm) lays them flat, thumbs inward, once the forearm points forward
      const thumb = N["index" + s].clone().sub(N["pinky" + s]).normalize(); this.palm[s].thumb = thumb;
    }
    if (this.gear) { this.gear.removeFromParent(); this.gear = null; } const k = new Kit(), acc = L.look.accessory, F = L.F;
    if (acc === "headphones" || acc === "headset") phones(k, L.S, F, "#8d8f98", false, acc === "headset");
    if (F.glasses === "round" || F.glasses === "sun") specs(k, L.S, F);
    if (L.look.fem && !["long", "bob", "afro", "curly"].includes(F.hairStyle) && acc !== "headphones" && F.hat !== "hood") for (const sg of [1, -1]) k.ball(.0042, sg * (L.S.lobe.x + .001), L.S.lobe.y + .003, L.S.lobe.z + .002, "#e9c25a", "brass", { n: 10 });
    if (k.i.length) this.gear = this.onHead(k);
    this.setDeep(this.deep, true); for (const p of Object.values(this.props)) p.removeFromParent(); this.props = {}; this.held = null; this.show();
  }
  /** Hidden until its pictures are there (they load once per piece). */
  show() { const L = this.look, ok = L.ready; for (const m of this.meshes) if (!m.inside) m.visible = ok; if (!ok) L.load().then(() => { if (this.look === L) this.show(); }); }
  onHead(kit) { const o = kit.finish(), h = this.J[D.B.head], g = new T.Group(); o.position.set(-h.x, -h.y, -h.z); g.add(o); this.bone("head").add(g); return g; }
  /** Big headphones while in deep focus. */
  setDeep(on, force) {
    if (!!on === !!this.deep && !force) return; this.deep = !!on; if (this.cans) { this.cans.removeFromParent(); this.cans = null; } if (!on) return;
    const k = new Kit(); phones(k, this.look.S, this.look.F, this.look.look.top || "#e5a02d", true, false); this.cans = this.onHead(k);
  }
  bone(n) { return this.bones[D.B[n]]; }
  /** World position of a joint (for balloons, the comforting hand ...). */
  at(n, out = new T.Vector3()) { return this.bone(n).getWorldPosition(out); }

  /**
   * One frame. `P` is a pose (poses.js); `dt` seconds. Values glide towards the pose, so every change of mind looks natural.
   * Hand and foot targets are in tiles, in the person's own space (x = their left, y up, z forward).
   */
  apply(P, dt) {
    const snap = !this.cur, k = (r) => (snap ? 1 : 1 - Math.exp(-dt * r)), C = this.cur ||= {}, W = this.vel ||= {}, S = this.sc, B = D.B, N = this.N, lift = this.look.lift;
    // a spring without overshoot: things start slowly, hurry, and come to rest (o[i] = the value, w[i] = its speed)
    const glide = (o, w, i, to, r) => { if (snap || o[i] === undefined) { o[i] = to; w[i] = 0; return to; } const q = r * 2, e = Math.exp(-q * dt), x = o[i] - to, y = (w[i] + q * x) * dt; w[i] = (w[i] - q * y) * e; return o[i] = to + (x + y) * e; };
    const mixN = (n, r, d = 0) => glide(C, W, n, P[n] ?? d, r);
    const mixV = (n, r) => { const v = P[n], o = C[n] ||= [], w = W[n] ||= []; for (let i = 0; i < 3; i++) glide(o, w, i, v[i], r); return o; };
    // hands never move faster than people's do
    const reach = (n, r) => { const o = C[n], a = o && [o[0], o[1], o[2]], q = mixV(n, r); if (a && !snap) { const d = Math.hypot(q[0] - a[0], q[1] - a[1], q[2] - a[2]), m = 2.9 * dt; if (d > m) { const s = m / d; for (let i = 0; i < 3; i++) { q[i] = a[i] + (q[i] - a[i]) * s; W[n][i] *= s; } } } return q; };
    const fast = P.fast || 14, hips = this.bones[0], H = this.J[0], hx = mixN("hx", 9), hy = mixN("hipY", 9), hz = mixN("hz", 9), stand = Math.max(0, Math.min(1, (hy / S - H.y + .12) / .1));
    hips.position.set(hx / S, hy / S + lift * stand, H.z + hz / S);
    const R = (n, x, y, z) => this.bone(n).quaternion.setFromEuler(eu.set(x, y, z, "YXZ"));
    R("hips", mixN("hipPitch", 9), mixN("hipYaw", 9), mixN("hipRoll", 9)); const lean = mixN("lean", 8), tw = mixN("twist", 8), side = mixN("side", 8);
    R("spine", lean * .55, tw * .5, side * .5); R("chest", lean * .45 + mixN("breath", 20), tw * .5, side * .5);
    // somebody to look at: the eyes are there first, the head follows, and does not go all the way
    const at = P.look; if (at) { const y = Math.max(-1.15, Math.min(1.15, at[0])), x = Math.max(-.6, Math.min(.6, at[1])); P.headYaw = P.headYaw * .3 + (y - (P.hipYaw || 0) - (P.twist || 0)) * .78; P.headPitch = P.headPitch * .5 + x * .7 - .02; }
    const hp = mixN("headPitch", 6), hyaw = mixN("headYaw", at ? 5.5 : 5), hr = mixN("headRoll", 5); R("neck", hp * .35 - lean * .15, hyaw * .35, hr * .4); R("head", hp * .65 - lean * .25, hyaw * .65, hr * .6);
    // the face
    const f = P.face || { blink: P.lid || 0, jaw: (P.mouth || 0) * .8, smile: .15 + (P.smile || 0) * .8, up: Math.max(0, P.brow || 0) * .6 }, E = C.face ||= {}, V = W.face ||= {};
    if (at) { f.gx = at[0] - (C.hipYaw + tw + hyaw) + (f.gx || 0) * .12; f.gy = at[1] - hp + (f.gy || 0) * .12; }
    f.gx = Math.max(-.42, Math.min(.42, f.gx || 0)); f.gy = Math.max(-.22, Math.min(.16, f.gy || 0)); f.lidd = (f.lidd || 0) + Math.max(0, f.gy) * 2.8; f.wide = (f.wide || 0) + Math.max(0, -f.gy) * .9;
    for (const u of UN) glide(E, V, u, u === "gx" || u === "gy" ? f[u] : Math.max(0, Math.min(1, f[u] || 0)), FACE_RATE[u] || 6);
    const lids = Math.min(1, E.blink), open = E.jaw > .03 || E.low > .12 || E.ee > .3 || E.fun > .2;
    for (const m of this.meshes) { const g = m.morphTargetInfluences; if (g) for (let i = 0; i < UN.length; i++) { const u = UN[i]; g[i] = u === "squint" || u === "wide" || u === "lidd" ? E[u] * (1 - lids) : u === "blink" ? E[u] * .86 : E[u]; } if (m.inside) m.visible = open && this.look.ready; }
    // legs, then arms: two bones and a target
    const frame = (b, pos, q) => { const l = []; for (let o = this.bone(b); o !== this.body; o = o.parent) l.push(o); pos.set(0, 0, 0); q.identity(); for (const o of l.reverse()) { v1.copy(o.position).applyQuaternion(q); pos.add(v1); q.multiply(o.quaternion); } };
    const pos = new T.Vector3(), par = new T.Quaternion(), tgt = new T.Vector3(), pole = new T.Vector3(), d1 = new T.Vector3(), d2 = new T.Vector3();
    const solve = (up, lo, [L1, L2], target, poleV, bindPole) => {
      frame(up, pos, q1); frame(D.bones[D.parent[B[up]]], v2, par);
      const a = L1.length(), b = L2.length(); tgt.copy(target).sub(pos); let d = tgt.length(); const max = (a + b) * .995, min = Math.abs(a - b) + .02; if (d > max) d = max; if (d < min) d = min;
      tgt.normalize(); const ca = Math.max(-1, Math.min(1, (a * a + d * d - b * b) / (2 * a * d))), sa = Math.sqrt(1 - ca * ca);
      pole.copy(poleV).addScaledVector(tgt, -poleV.dot(tgt)).normalize(); d1.copy(tgt).multiplyScalar(ca).addScaledVector(pole, sa); d2.copy(tgt).multiplyScalar(d).addScaledVector(d1, -a).normalize();
      const w1 = new T.Quaternion().setFromRotationMatrix(basis(mA, d1, pole).multiply(basis(mB, L1, bindPole).transpose())), w2 = new T.Quaternion().setFromRotationMatrix(basis(mA, d2, pole).multiply(basis(mB, L2, bindPole).transpose()));
      this.bone(up).quaternion.copy(par.invert()).multiply(w1); this.bone(lo).quaternion.copy(q2.copy(w1).invert()).multiply(w2); return w2;
    };
    const back = new T.Vector3(0, -.25, -1), T1 = new T.Vector3();
    for (const s of ["L", "R"]) {
      const sg = s === "L" ? 1 : -1, f = mixV("foot" + s, P.legRate || 14), pitch = mixN("toe" + s, 14), an = this.J[B["foot" + s]];
      const wl = solve("thigh" + s, "shin" + s, this.len["leg" + s], T1.set(f[0] / S, f[1] / S + an.y + lift, an.z + f[2] / S), new T.Vector3(sg * mixN("knee" + s, 9, .12), 0, 1), new T.Vector3(0, 0, 1)), footW = q3.setFromEuler(eu.set(pitch, sg * mixN("out" + s, 9, .14), 0, "YXZ"));
      this.bone("foot" + s).quaternion.copy(wl.invert()).multiply(footW); this.bone("toe" + s).quaternion.setFromEuler(eu.set(-Math.max(0, pitch) * .6, 0, 0));
      const cl = this.bone("clav" + s), h = reach("hand" + s, P["rate" + s] || fast), pl = mixV("pole" + s, 9), wr = mixV("wrist" + s, 12), sh = this.J[B["arm" + s]], raise = Math.max(0, Math.min(1, (h[1] / S - (hy / S - H.y) - sh.y + .05) / .45)); cl.quaternion.setFromEuler(eu.set(0, 0, sg * (mixN("shrug" + s, 10) + raise * .42)));
      const w = solve("arm" + s, "fore" + s, this.len["arm" + s], T1.set(h[0] / S, h[1] / S, h[2] / S), new T.Vector3(pl[0], pl[1], pl[2]), back);
      // the palm: turned about the forearm (half of it in the forearm itself) so the thumb points where the pose wants it; then the wrist bends
      const fa = this.palm[s], dir = T1.copy(fa.axis).applyQuaternion(w).normalize(), th = v1.copy(fa.thumb).applyQuaternion(w); th.addScaledVector(dir, -th.dot(dir)).normalize();
      const want = P["thumb" + s] ? v2.set(...P["thumb" + s]) : dir.y < -.7 ? v2.set(-sg * .3, 0, 1) : dir.y > .6 ? v2.set(-sg, 0, .3) : v2.set(-sg * .35, 1, 0); want.addScaledVector(dir, -want.dot(dir)); let roll = 0; if (want.lengthSq() > .001) { want.normalize(); roll = Math.atan2(v3.crossVectors(th, want).dot(dir), th.dot(want)); } roll = Math.max(-1.9, Math.min(1.9, roll)); const key = "roll" + s; { const was = C[key] ?? roll, d = (roll - was) * k(8), m = snap ? 9 : 9 * dt; C[key] = was + Math.max(-m, Math.min(m, d)); } roll = C[key];
      this.bone("twist" + s).quaternion.setFromAxisAngle(fa.axis, roll * .6);
      const hq = this.bone("hand" + s).quaternion.setFromAxisAngle(fa.axis, roll * .4), cur = mixN("curl" + s, 14, .15); hq.multiply(q1.setFromAxisAngle(this.curl[s], -wr[0])); if (wr[2]) hq.multiply(q1.setFromAxisAngle(v1.crossVectors(this.curl[s], fa.axis).normalize(), wr[2]));
      this.bone("fing" + s).quaternion.setFromAxisAngle(this.curl[s], cur * .75); this.bone("tip" + s).quaternion.setFromAxisAngle(this.curl[s], cur * .85); this.bone("thumb" + s).quaternion.setFromAxisAngle(this.curl[s], cur * .25);
    }
    this.hold(P.hold, P);
  }
  /** Things in the hands: mug, book, phone, paper ... kept until something else is held. */
  hold(what, P) {
    if (this.held && this.held !== what && this.props[this.held]) this.props[this.held].visible = false; this.held = what || null; if (!what) return;
    let o = this.props[what]; if (!o) { const k = new Kit(); PROPS3[what.split(":")[0]](k, what.split(":")[1]); o = this.props[what] = k.finish(); this.root.add(o); } o.visible = true;
    const p = P.holdAt, L = this.root.worldToLocal(this.at("fingL", v1)), l = [L.x, L.y, L.z], Rr = this.root.worldToLocal(this.at("fingR", v2)), r = [Rr.x, Rr.y, Rr.z], m = P.holdBy === "L" ? l : P.holdBy === "R" ? r : [(l[0] + r[0]) / 2, (l[1] + r[1]) / 2, (l[2] + r[2]) / 2]; // p = [x, y, z, rx, ry, rz] from the middle of the hands / a hand
    o.position.set(m[0] + p[0], m[1] + p[1], m[2] + p[2]); o.rotation.set(p[3] || 0, p[4] || 0, p[5] || 0, "YXZ");
  }
  remove() { this.root.removeFromParent(); if (this.look) this.look.users--; this.look = null; this.skel?.dispose(); }
}

const PROPS3 = {
  mug(k, col) { k.lathe([[0, 0], [.044, 0], [.05, .008], [.05, .1], [.043, .1], [.042, .012], [0, .012]], 0, -.05, 0, col || "#f5f5f5", "gloss", { n: 20 }); k.torus(.028, .008, .062, 0, 0, col || "#f5f5f5", "gloss", { n: 14 }); k.cyl(.041, .041, .004, 0, .034, 0, "#4a2a16", "gloss"); },
  book(k) { k.tilt(-.095, 0, 0, 0, 0, .16, (q) => { q.box(.19, .014, .25, 0, -.014, 0, "#8a3a3a", "leather", { r: .005 }); q.box(.175, .022, .235, .004, 0, 0, "#f4efe2", "paper", { r: .008 }); }); k.tilt(.095, 0, 0, 0, 0, -.16, (q) => { q.box(.19, .014, .25, 0, -.014, 0, "#8a3a3a", "leather", { r: .005 }); q.box(.175, .022, .235, -.004, 0, 0, "#f4efe2", "paper", { r: .008 }); }); },
  paper(k) { k.picture(.25, .33, 0, -.12, 0, (g, w, h) => { g.fillStyle = "#fbfaf6"; g.fillRect(0, 0, w, h); g.fillStyle = "#3f7cc9"; g.fillRect(.03, .03, .1, .014); g.fillStyle = "#9aa3ad"; for (let i = 0; i < 9; i++) g.fillRect(.03, .065 + i * .026, .19 - (i % 3) * .035, .006); }, { lit: true, double: true, px: 400 }); },
  phone(k) { k.box(.078, .15, .012, 0, -.05, 0, "#17181c", "gloss", { r: .008 }); k.picture(.068, .135, 0, -.043, -.0068, (g, w, h) => { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, "#bfe2ff"); q.addColorStop(1, "#6fb4f5"); g.fillStyle = q; g.fillRect(0, 0, w, h); g.fillStyle = "#ffffffcc"; for (let i = 0; i < 4; i++) g.fillRect(.008, .015 + i * .03, .052, .02); }, { px: 600, ry: Math.PI }); },
  pen(k) { k.rod([0, -.055, 0], [0, .085, 0], .0045, "#2f5fc4", "gloss"); k.rod([0, -.068, 0], [0, -.055, 0], .0025, "#d8d8dc", "metal"); },
  can(k) { k.lathe([[0, 0], [.07, 0], [.085, .02], [.08, .13], [.05, .15], [0, .15]], 0, -.12, 0, "#3f86b4", "metal", { rough: .35, metal: .3 }); k.tube([[0, -.05, .07], [0, .0, .16], [0, .05, .22]], .012, "#3f86b4", "metal", { metal: .3 }); k.cyl(.012, .03, .03, 0, .05, .225, "#7bbbe0", "metal", { rx: .9 }); k.tube([[0, .02, .05], [0, .08, 0], [0, .0, -.08], [0, -.08, -.08]], .01, "#2f6d95", "metal", { metal: .3 }); },
  lens(k) { k.torus(.062, .008, 0, .11, 0, "#3a3f4a", "metal"); k.cyl(.06, .06, .006, 0, .107, 0, "#cfe6ff", "glass", { rx: Math.PI / 2 }); k.rod([0, .045, 0], [0, -.05, 0], .011, "#6b4a2a", "wood"); },
};
export { ease };
