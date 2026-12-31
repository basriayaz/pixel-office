// The employees of the 3D office. Bodies, hair and clothes come from MakeHuman's free (CC0) library, faces from portraits of invented people (scripts/blender/faces), packed by scripts/blender/build_people.py into
// people/: one body with its shape targets, and clothes that hang on it by weights. A look (web/chareditor.js) is put together here: the body is
// shaped (build, features, face), every piece is fitted to that very body, hidden skin is left out, and the pieces are painted in the look's colours.
// Poses are worked out live: hands and feet are led to a target (inverse kinematics), so they really land on the keyboard, the mug or a shoulder.
import * as T from "../vendor/three.js";
import { rgb, tone } from "./surface.js";
import { Kit } from "./kit.js";

const DIR = new URL("./people/", import.meta.url), NV = 19158, NBODY = 13380;
let D = null, loading = null;
const REST = { m: .08, f: .10 }; // how far the upper lids hang over the iris of somebody who just looks (the bare mesh stares)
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
  t = new T.Texture(); t.colorSpace = colour ? T.SRGBColorSpace : T.NoColorSpace; t.wrapS = t.wrapT = /^face_/.test(name) ? T.ClampToEdgeWrapping : T.RepeatWrapping; t.anisotropy = 4; t.flipY = false;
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
const SKIN_LIGHT = () => T.ShaderChunk.lights_physical_pars_fragment.replace("vec3 irradiance = dotNL * directLight.color;", "vec3 wr = vec3(.30, .13, .08); vec3 irradiance = pow(saturate((vec3(dot(geometryNormal, directLight.direction)) + wr) / (1. + wr)), vec3(1.15)) * directLight.color;")
  .replace("reflectedLight.directSpecular += irradiance *", "reflectedLight.directSpecular += dotNL * directLight.color *"); // (the shine does not creep: at the edge of the light it would explode)
const CODE = {
  // vSurf.w = the weave: 1 plain, 2 twill (denim, suits), 3 knit; its threads fade out before they get finer than the pixels
  cloth: { color: `{ float d = 1. - clamp(length(fwidth(vObj)) * 420., 0., 1.); diffuseColor.rgb *= mix(.97, 1.03, vn3(vObj * 26.)) * (1. + (vn3(vObj * 900.) - .5) * .16 * d); kSheen = vSurf.z;
    if (vSurf.w > .5) { vec2 q = vec2(vObj.x + vObj.z * .8, vObj.y) * (vSurf.w > 2.5 ? 2600. : 3400.), a = vSurf.w > 2.5 ? vec2(q.x, q.y + abs(fract(q.x / 6.2832) - .5) * 5.) : vSurf.w > 1.5 ? vec2(q.x + q.y, q.x - q.y * .3) : q; vec2 w = fwidth(q); float k = 1. - smoothstep(.9, 2., max(w.x, w.y)); diffuseColor.rgb *= 1. + (sin(a.x) + sin(a.y)) * .055 * k; } }` },
  skin: { color: "kSheen = vSurf.z; diffuseColor.rgb *= mix(.97, 1.03, vn3(vObj * 60.));", skin: true },
  // the face on top of it: a picture seen from the front, on the same ground colour as the skin
  face: { vpars: "\nattribute vec3 aFace; varying vec3 vFace;", v: "\nvFace = aFace;", fpars: "\nvarying vec3 vFace; uniform sampler2D tFace; uniform vec3 uGround, uMean;", skin: true,
    color: "kSheen = vSurf.z; diffuseColor.rgb *= mix(.97, 1.03, vn3(vObj * 60.)); { vec4 fc = texture2D(tFace, vFace.xy); float k = fc.a * smoothstep(.0, .8, vFace.z); vec3 fq = fc.rgb * vColor.rgb * uGround; float fl = dot(fq, vec3(.3, .6, .1)) / dot(uMean * vColor.rgb, vec3(.3, .6, .1)); fq *= min(1., (1.10 + max(0., fl - 1.10) * mix(1., .25, smoothstep(.15, .45, vColor.g))) / max(fl, .01)); /* (the pale lips of a dark face are not white on a fair one) */ diffuseColor.rgb = mix(diffuseColor.rgb, fq, k); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.ggg * vec3(.62, .40, .38), (1. - k) * smoothstep(3.2, 5., diffuseColor.r / max(diffuseColor.g, .001))); /* (the red of the mouth stays inside) */ }" },
  hair: { color: "kSheen = vSurf.z; if (diffuseColor.a < .62) discard; diffuseColor.a = 1.;" },
  wisp: { color: "kSheen = vSurf.z; if (diffuseColor.a >= .62) discard; diffuseColor.a = smoothstep(.04, .62, diffuseColor.a);" },
  // hair of strand cards (picture: brightness, which strand, its slope, coverage): vSurf = this card, light that gets there, root..tip, opacity
  lock: {
    vpars: "\nattribute vec3 aTan; varying vec3 vTan;", tan: "\nvec3 hT = aTan;\n#ifdef USE_SKINNING\nhT = (skinMatrix * vec4(hT, 0.)).xyz;\n#endif\nvTan = normalMatrix * hT;",
    fpars: `
varying vec3 vTan; vec3 hTan, hTint; float hOcc, hId;
vec3 hairSpec(vec3 L, vec3 V, vec3 N){ // two shifted highlights along the strand: a pale one, and a wider one in the hair's own colour
  vec3 H = normalize(L + V); float a = dot(normalize(hTan + N * (.10 + (hId - .5) * .34)), H), b = dot(normalize(hTan - N * (.12 + (hId - .5) * .30)), H);
  return hOcc * (vec3(.013) * pow(max(0., 1. - a * a), 70.) + (hTint * .46 + .003) * pow(max(0., 1. - b * b), 16.)); }`,
    map: `vec4 hx = texture2D(map, vMapUv); { vec2 a = dFdx(vMapUv * 1024.), b = dFdy(vMapUv * 1024.); float lod = max(0., .5 * log2(min(dot(a, a), dot(b, b)) + 1e-6)); hx.a = min(1., hx.a * (1. + lod * .30)); float cu = vMapUv.x * 230., rd = fract(sin(floor(cu) * 12.99) * 437.58) * .7; if (vSurf.x > .99) hx.a = 1.; float thin = mix(smoothstep(rd, rd + .3, vSurf.w), vSurf.w, clamp(fwidth(cu) * 1.2 - .5, 0., .8)); if (vSurf.x > .99 && vSurf.w < .99) { float st = vn3(vec3(cu * 2.1, vMapUv.y * 26. + vObj.x * 40., vObj.z * 60.)) * .75 + vn3(vec3(cu * .7, vMapUv.y * 14., vObj.x * 30.)) * .25; thin = mix(smoothstep(st - .10, st + .10, vSurf.w * 1.15 - .08), thin, smoothstep(.0007, .002, length(fwidth(vObj)))); } /* the closed layer ends in single hairs */ if (thin < .97) hx.a *= .06 + .34 * thin; /* thins out hair by hair, evenly where single hairs are too fine to be seen, and only in the blended pass */ }
    hId = hx.g; hOcc = vSurf.y; float hr_ = vSurf.x > .99 ? 0. : (vSurf.x - .5) * .62; vec3 hc = vColor.rgb; float hl = dot(hc, vec3(.3, .6, .1));
    hc = mix(hc, hc * hc / max(hl, .001) , .18 * (hId - .4)); float hk = (1. + hr_ * .36 + (hId - .5) * .50) * mix(.40, 1.36, hx.r) * mix(.50, 1.06, smoothstep(0., .34, vSurf.z)) * (1. + .16 * vSurf.z) * mix(.42, 1., hOcc); hc *= pow(vec3(hk), hc.r > hc.b ? vec3(.86, 1.02, 1.02) : vec3(1.)); hc = mix(hc, dot(hc, vec3(.3, .6, .1)) * vec3(1.25, .95, .70), hc.r > hc.b ? .22 * clamp(1.25 - hk, 0., 1.) : 0.);
    diffuseColor.rgb = hc; hTint = hc; hOcc = mix(.10, 1., hOcc * hOcc) * mix(.35, 1.15, hx.r); diffuseColor.a = hx.a; kSheen = 0.;`,
    cut: "if (diffuseColor.a < .42) discard; diffuseColor.a = 1.;",
    normal: "normal = normalize(vNormal); hTan = normalize(vTan); hTan = normalize(hTan + normalize(cross(normal, hTan)) * (hx.b - .5) * 1.1); normal = normalize(normal - hTan * dot(normal, hTan) * .6);",
    after: "reflectedLight.indirectDiffuse *= mix(.45, 1., vSurf.y); reflectedLight.indirectSpecular *= .10 * hOcc; reflectedLight.directSpecular += .35 * hairSpec(normalize((viewMatrix * vec4(0., 1., .25, 0.)).xyz), normalize(vViewPosition), normal);", hair: true,
  },
  brow: { color: "kSheen = 0.; diffuseColor.rgb *= .25; diffuseColor.a = smoothstep(.02, .85, diffuseColor.a) * vSurf.w;" },
  // the picture of the eye is grey in the iris (alpha says where); here the iris grows a little, gets its colour, a dark rim, light from below, the shadow of the lid and a glint
  eye: { map: `vec2 ec = vMapUv.x < .5 ? vec2(.289, .291) : vec2(.706, .703), ed = vMapUv - ec; float er = length(ed); vec4 em = texture2D(map, ec + ed * mix(.84, 1., smoothstep(.10, .20, er)));
    float iris = clamp((1. - em.a) * 2., 0., 1.) * smoothstep(.142, .116, er), rim = smoothstep(.082, .136, er) * iris, g = em.r; vec3 vc = mix(vec3(dot(vColor.rgb, vec3(.3, .59, .11))), vColor.rgb, .66); vec3 ic = pow(vc, vec3(.92)) * (.42 + 1.35 * g) * mix(.75, 1.45, smoothstep(.10, -.08, ed.y)) * (1. - .62 * rim); ic += vec3(.16, .085, .035) * .17 * smoothstep(.05, .08, er) * smoothstep(.105, .08, er);
    diffuseColor.rgb = mix(em.rgb * vec3(1.02, .99, .97) * mix(1., .55, smoothstep(.13, .27, er)), mix(vec3(.012), ic, smoothstep(.036, .046, er)), iris) * mix(1., .45, smoothstep(.02, .15, ed.y)); diffuseColor.a = 1.; kSheen = 0.;` },
  fur: {
    vpars: "\nattribute vec2 aFur; varying vec2 vFur;", v: "\nvFur = aFur;",
    fpars: "\nvarying vec2 vFur; uniform sampler2D tFur;",
    color: `{ float h = texture2D(tFur, vUv2 * vSurf.w).r; float n = vn3(vObj * 190.) * .5 + vn3(vObj * 60.) * .5; float keep = vFur.y * 1.35 - n * .55 - .12; float th = vFur.x <= 0. ? .28 - keep * .3 : vFur.x * .92 + .06;
      float a = h * smoothstep(0., .5, keep) - th, far = smoothstep(.012, .05, length(fwidth(vUv2 * vSurf.w))); diffuseColor.a = mix(step(0., a), step(.42 + vFur.x * .42, keep * .8 + (vn3(vObj * vec3(1300., 260., 1300.)) - .5) * .9), far); diffuseColor.rgb *= mix(.55, 1.1, vFur.x) * mix(.72, 1.28, vn3(vObj * vec3(1100., 160., 1100.))); kSheen = vSurf.z; }`,
  },
};
CODE.lockw = { ...CODE.lock, cut: "if (diffuseColor.a >= .42) discard; diffuseColor.a = smoothstep(.08, .42, diffuseColor.a);" };
const HAIR_LIGHT = () => T.ShaderChunk.lights_physical_pars_fragment.replace("vec3 irradiance = dotNL * directLight.color;", "float hD = dot(hTan, directLight.direction); vec3 irradiance = mix(saturate((dot(geometryNormal, directLight.direction) + .22) / 1.22), sqrt(max(0., 1. - hD * hD)) * saturate(dot(geometryNormal, directLight.direction) + .5), .35) * directLight.color;")
  .replace("reflectedLight.directSpecular += irradiance * specularBRDF * material.multiScatteringCompensation;", "reflectedLight.directSpecular += irradiance * hairSpec(directLight.direction, geometryViewDir, geometryNormal) * 4.;");
CODE.furbase = { ...CODE.fur, color: "{ float keep = clamp(vFur.y * 1.5 - (vn3(vObj * 210.) * .5 + vn3(vObj * 70.) * .5) * .75, 0., 1.); float st = vn3(vObj * vec3(1500., 210., 1500.)) * .7 + vn3(vObj * vec3(700., 120., 700.)) * .3; diffuseColor.a = vSurf.w * mix(smoothstep(st - .16, st + .16, keep * 1.25 - .12), smoothstep(.0, 1., keep), smoothstep(.0006, .002, length(fwidth(vObj)))); /* single hairs at the edge */ if (vSurf.w < .6) { float dt = smoothstep(.46, .74, vn3(vObj * 2700.)), fine = smoothstep(.0002, .0008, length(fwidth(vObj))); diffuseColor.a = smoothstep(.05, .95, vFur.y + (vn3(vObj * 90.) - .5) * .35) * mix(.10 + .50 * dt, .27, fine); diffuseColor.rgb *= .7; } /* stubble: dots, thinning out */ diffuseColor.rgb *= min(1.35, .85 + 1.5 * dot(diffuseColor.rgb, vec3(.33))); kSheen = 0.; }" };
const mats = new Map();
function material(kind, name) {
  const key = kind + ":" + (name || ""); let m = mats.get(key); if (m) return m;
  const [base, front] = (name || "").split("|"), info = name && D.tex[base], code = CODE[kind] || CODE.cloth, o = { vertexColors: true, side: ["skin", "face", "eye"].includes(kind) ? T.FrontSide : T.DoubleSide };
  if (kind === "lens") { m = new T.MeshPhysicalMaterial({ vertexColors: true, transparent: true, opacity: .16, roughness: .05, metalness: 0, depthWrite: false }); mats.set(key, m); return m; }
  if (kind === "shade") { m = new T.MeshPhysicalMaterial({ vertexColors: true, roughness: .08, metalness: .3, side: T.DoubleSide }); mats.set(key, m); return m; }
  if (kind === "cornea") { m = new T.MeshPhysicalMaterial({ color: "#000000", transparent: true, opacity: .06, roughness: .05, depthWrite: false });
    m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace("#include <opaque_fragment>", `#include <opaque_fragment>
      vec3 rv = reflect(-normalize(vViewPosition), normal); float gl = smoothstep(.962, .986, dot(rv, normalize(vec3(-.34, .30, .88)))) * .9; gl_FragColor = vec4(mix(gl_FragColor.rgb, vec3(1.), min(1., gl * 2.)), max(gl_FragColor.a, min(1., gl)));`); }; mats.set(key, m); return m; }
  if (info && !kind.startsWith("fur")) { o.map = tex(base, true); if (info.n) { o.normalMap = tex(base + "_n"); o.normalScale = new T.Vector2(kind === "hair" || kind === "wisp" ? .4 : 1.5, kind === "hair" || kind === "wisp" ? .4 : 1.5); } }
  if (kind.startsWith("lock")) { o.map = tex(name); o.map.wrapS = o.map.wrapT = T.ClampToEdgeWrapping; o.map.anisotropy = 8; } if (kind === "lock") o.alphaTest = .4; // (for the shadow)
  if (kind === "fur") o.alphaTest = .5; if (kind === "lockw" || kind === "wisp" || kind === "brow" || kind === "furbase") { o.transparent = true; o.depthWrite = false; o.polygonOffset = kind !== "lockw"; o.polygonOffsetFactor = -1; o.forceSinglePass = kind === "lockw"; /* (two passes would turn the normals of the back faces round: dark specks) */ }
  m = new T.MeshStandardMaterial(o); if (kind.startsWith("fur")) m.defines = { ...m.defines, USE_UV: "" };
  m.onBeforeCompile = (s) => {
    if (kind.startsWith("fur")) s.uniforms.tFur = { value: tex("fur") };
    if (front) { s.uniforms.tFace = { value: tex(front, true) }; s.uniforms.uMean = { value: new T.Vector3(...info.mean) }; s.uniforms.uGround = { value: new T.Vector3(...info.mean.map((c, i) => c / D.tex[front].mean[i])) }; }
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>" + V_HEAD + (code.vpars || "")).replace("#include <begin_vertex>", "#include <begin_vertex>\nvSurf = aSurf; vObj = position;" + (code.v || "")).replace("#include <defaultnormal_vertex>", "#include <defaultnormal_vertex>" + (code.tan || ""));
    let f = s.fragmentShader.replace("#include <common>", "#include <common>" + F_HEAD + (code.fpars || "").replace("vUv2", "vUv"));
    if (code.map) f = f.replace("#include <map_fragment>", "").replace("#include <color_fragment>", code.map + (code.cut || "")); else f = f.replace("#include <color_fragment>", "#include <color_fragment>\n" + code.color.replaceAll("vUv2", "vUv"));
    f = f.replace("#include <roughnessmap_fragment>", "float roughnessFactor = vSurf.x;").replace("#include <metalnessmap_fragment>", "float metalnessFactor = vSurf.y;").replace("#include <opaque_fragment>", kind === "eye" ? "outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;\n#include <opaque_fragment>" : SHEEN + (code.out ? "\n" + code.out : ""));
    if (code.hair) f = f.replace("#include <normal_fragment_maps>", code.normal).replace("#include <lights_physical_pars_fragment>", HAIR_LIGHT()).replace("#include <aomap_fragment>", code.after).replace("float roughnessFactor = vSurf.x;", "float roughnessFactor = .7;").replace("float metalnessFactor = vSurf.y;", "float metalnessFactor = 0.;");
    if (code.skin) f = f.replace("#include <lights_physical_pars_fragment>", SKIN_LIGHT());
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => "po-person-" + (CODE[kind] ? kind : "cloth"); m.waits = [o.map, o.normalMap, kind.startsWith("fur") ? tex("fur") : null, front ? tex(front, true) : null].filter(Boolean); mats.set(key, m); return m;
}
// roughness, metalness, sheen, (fur: hairs per picture)
const SURF = { skin: [.5, 0, .22, 0], keep: [.35, 0, 0, 0], button: [.3, 0, 0, 0], tie: [.5, 0, .2, 0], shoe: [.45, 0, 0, 0], sole: [.75, 0, 0, 0], hair: [.6, 0, .25, 0], brow: [.7, 0, 0, 0], topDark: [.7, 0, 0, 0], beard: [.55, 0, .15, 0], metal: [.28, .95, 0, 0], frame: [.25, .1, 0, 0], lens: [.08, 0, 0, 0], shirt: [.8, 0, .2, 0], blazer: [.82, 0, .22, 0] }, CLOTH = [.9, 0, .25, 0];
// what the garments are made of: roughness, metalness, sheen, weave
const COTTON = [.90, 0, .20, 3], POPLIN = [.78, 0, .14, 1], SATIN = [.46, 0, .30, 1], WOOL = [.84, 0, .26, 2], DENIM = [.88, 0, .10, 2], KNIT = [.96, 0, .42, 3], FABRIC = { tshirt: COTTON, tank: COTTON, crop: COTTON, polo: COTTON, shirt: POPLIN, blouse: SATIN, sweater: KNIT, hoodie: [.94, 0, .36, 3], joggers: [.94, 0, .32, 3], dress: [.80, 0, .24, 1], suit: WOOL, blazer: WOOL, trousers: WOOL, pants: DENIM, cargo: [.90, 0, .12, 2], bermuda: POPLIN, shorts: POPLIN, skirt: WOOL, longskirt: [.80, 0, .24, 1] };

// ---------- what a look is made of ----------
const lum = (c) => { const [r, g, b] = rgb(c); return r * .3 + g * .6 + b * .1; }, mixc = (a, b, t) => "#" + new T.Color(a).lerp(new T.Color(b), t).getHexString();
const dk = (c, k = .1) => tone(c, lum(c) < .02 ? .06 : -k);
const hash = (s) => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h ^= h >>> 13; h = Math.imul(h, 0x5bd1e995); return (h ^ h >>> 15) >>> 0; };
/** Which of the eight faces somebody has: their own choice, else one that follows from the rest of the head. */
const FITS_SKIN = { f: [[0, 1, 2, 4, 5, 7], [3, 7, 6, 2], [6, 3]], m: [[0, 1, 3, 7, 2], [2, 4, 7, 0], [5, 6]] }; // light, tanned, dark
const faceOf = window.faceOf = (L) => { if (Number.isInteger(L.face) && L.face >= 0 && L.face < 8) return L.face; const l = lum(L.skin || "#f1c9a5"), list = FITS_SKIN[L.fem ? "f" : "m"][l > .5 ? 0 : l > .2 ? 1 : 2]; return list[(hash([L.skin, L.hair, L.eyes, !!L.fem].join()) >>> 4) % list.length]; };
/** What makes a head one's own, each -1..1: their own choice, else a little of everything that follows from the rest of the head (so that two people with the same face are not twins). */
const FORM = ["jaw", "chin", "cheeks", "nose", "lips", "lids", "tall"];
const formOf = window.formOf = (L) => { const h = hash([L.skin, L.eyes, !!L.fem, L.hair, L.hairStyle].join()), o = {}; FORM.forEach((k, i) => { const n = Number(L[k]); o[k] = L[k] != null && Number.isFinite(n) ? Math.max(-1, Math.min(1, n)) : ((hash(h + k) >>> 8) % 1000 / 999 * 2 - 1) * (k === "lids" ? .25 : .5); }); return o; };
/** Bends the head: metres at full strength; everything on it (hair, beard, glasses, teeth) goes along. */
function mould(v, S, f) {
  const m = S.J.mouth, e = S.J.lidL, up = e.y - m.y, st = (x, a, b) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }, bell = (x, w) => Math.exp(-(x * x) / (w * w));
  for (let i = 0; i < v.length; i += 3) {
    const x = v[i], y = v[i + 1], z = v[i + 2]; if (y < m.y - .085 || y > e.y + .05 || z < e.z - .13 || Math.abs(x) > .10) continue;
    const ax = Math.abs(x), q = Math.sign(x), front = st(z, e.z - .11, e.z - .05), side = st(ax, .012, .045), low = st(y, m.y - .080, m.y - .045);
    v[i] += q * front * side * (f.jaw * .0050 * bell(y - (m.y - .012), .032) + f.cheeks * .0034 * bell(y - (m.y + up * .55), .020));
    v[i + 1] -= f.chin * .0048 * front * low * st(m.y - .014 - y, 0, .022); v[i + 2] += f.chin * .0012 * front * low * bell(x, .022) * st(m.y - .016 - y, 0, .016);
    const ny = m.y + up * .42, nose = bell(y - ny, .013) * bell(ax, .021) * st(z, m.z - .016, m.z - .004); v[i] += x * f.nose * .17 * nose; v[i + 2] += f.nose * .0014 * nose;
    const dy = y - m.y, lip = bell(ax, .024) * bell(dy, .011) * st(z, m.z - .022, m.z - .010); v[i + 1] += dy * f.lips * .24 * lip; v[i + 2] += f.lips * .0013 * lip;
  }
}
/** A picked colour as hair would have it: loud yellows, oranges and reds become blonde, copper and auburn; fancy colours stay, a little quieter. */
function hairTone(c) {
  const q = { h: 0, s: 0, l: 0 }; new T.Color(c).getHSL(q, T.SRGBColorSpace); const hue = q.h * 360, warm = hue < 62 || hue > 345, top = warm ? .50 - .13 * Math.min(1, Math.max(0, (q.l - .35) / .2)) + (hue < 28 ? .10 : 0) : .62;
  if (q.s > top) q.s = top + (q.s - top) * .12; if (warm && hue > 36 && hue < 62) q.h = (35 + (hue - 40) * .2) / 360; if (warm) q.l *= .94; return "#" + new T.Color().setHSL(q.h, q.s, q.l, T.SRGBColorSpace).getHexString();
}
const HAIR = { short: "short", sidepart: "side", spiky: "spiky", curly: "curly", long: "long", bob: "bob", bun: "bun", ponytail: "pony", braid: "braid", afro: "afro", mohawk: "crest", balding: "fringe" };
// fur: length (m), layers, hairs per picture, how much it hangs, how dense the ground is
const FUR = { buzz: [.0042, 6, 26, 0, .95], stubble: [.0006, 1, 34, 0, .5], full: [.0008, 1, 34, 0, .92], mustache: [.0008, 1, 34, 0, .92], chin: [.0008, 1, 34, 0, .92], goatee: [.0008, 1, 34, 0, .92] }; // (beards: the ground under the locks of wardrobe.py)
function partsOf(L, F, sex) {
  const has = (n) => D.part.get(n + "." + sex) || D.part.get(n) || D.part.get(n + "." + (sex === "m" ? "f" : "m")), out = [], add = (n, o) => { const p = has(n); if (p) out.push({ p, ...o }); };
  const top = F.topStyle, bot = F.bottomStyle, suited = top === "suit" || top === "blazer";
  add(suited ? "suit" : has(top) ? top : "tshirt", { layer: "top" }); // (nobody goes without, whatever the look says)
  if (top !== "dress") add((top === "suit" && !/skirt|shorts|bermuda/.test(bot)) || (top === "blazer" && bot === "pants") ? "trousers" : has(bot) ? bot : "pants", { layer: "bottom" });
  add(has(F.shoes) ? F.shoes : "dark", { layer: "shoe" });
  let hs = F.hairStyle; const hat = F.hat;
  if (hat !== "none") { if (hs === "afro" || hs === "curly") hs = L.fem ? "bob" : "short"; if (hs === "bun") hs = "side"; if (hat === "hood" && ["ponytail", "braid"].includes(hs)) hs = "side"; }
  if (FUR[hs]) add(hs, { layer: "hair", fur: FUR[hs] }); else if (HAIR[hs] || hs === "side") add(HAIR[hs] || "side", { layer: "hair" });
  if (hs === "mohawk") add("buzz", { layer: "hair", fur: [.0016, 3, 34, 0, .8] }); if (hs === "balding") add("balding", { layer: "hair", fur: [.0008, 1, 34, 0, .7] });
  if (F.beard === "long") { add("longbeard", { layer: "beard" }); add("fullc", { layer: "beard" }); add("full", { layer: "beard", fur: FUR.full }); } else if (FUR[F.beard]) { add(F.beard, { layer: "beard", fur: FUR[F.beard] }); if (F.beard !== "stubble") add(F.beard + "c", { layer: "beard" }); }
  if (F.glasses === "square") add("glasses", { layer: "glasses" });
  if (hat !== "none") add(hat, { layer: "hat" });
  return out;
}
function paint(L, F, color) {
  const suit = F.topStyle === "suit", blazer = F.topStyle === "blazer", top = L.top || color || "#61afef", hair = L.hair || "#3b2a20", skin = L.skin || "#f1c9a5", hat = F.hatColor, sun = F.glasses === "sun";
  const jacket = suit ? top : L.blazer || "#2c3e5c", bottom = suit ? top : blazer && F.bottomStyle === "pants" ? L.bottom || "#2f3548" : L.bottom || "#2f3548";
  const wig = hairTone(lum(hair) < .02 ? tone(hair, .055) : hair);
  return { skin, top, topDark: "#17110e", bottom, blazer: jacket, shirt: blazer ? top : F.topStyle === "hoodie" ? tone(top, lum(top) > .5 ? -.2 : .3) : "#f1f0ec", tie: F.tie, button: (suit || blazer) && lum(jacket) < .3 ? "#1b1a1f" : "#efe9dd", keep: "#ffffff",
    shoe: F.shoeColor, sole: F.shoes === "dark" || F.shoes === "loafers" || F.shoes === "boots" || F.shoes === "heels" ? dk(F.shoeColor, .14) : lum(F.shoeColor) > .5 ? "#cfcfcf" : "#f0eee9", sock: F.shoes === "hightops" ? F.shoeColor : F.shoes === "sandals" ? "#8a6a4c" : F.shoes === "dark" || F.shoes === "loafers" ? "#2a2a30" : "#ecebe6",
    hair: wig, beard: F.beardColor || hair, brow: mixc(F.hairStyle === "bald" ? F.beardColor || hair : hair, "#2a1a12", .55), hat, hatDark: dk(hat, .1), metal: "#d9b25a", frame: F.glasses === "round" ? "#c79c45" : sun ? "#17151a" : "#26262c", lens: sun ? "#15181f" : "#dfeaf2" };
}

// ---------- the body ----------
const shapes = new Map(), HEAD = 1.075; // a slightly larger head reads better from above
const addSparse = (v, s, w = 1) => { if (!w) return; const { i, d } = s; for (let k = 0; k < i.length; k++) { const j = i[k] * 3; v[j] += d[k * 3] / 64000 * w; v[j + 1] += d[k * 3 + 1] / 64000 * w; v[j + 2] += d[k * 3 + 2] / 64000 * w; } };
const mid = (v, list) => { let x = 0, y = 0, z = 0; for (const i of list) { x += v[i * 3]; y += v[i * 3 + 1]; z += v[i * 3 + 2]; } const n = list.length; return new T.Vector3(x / n, y / n, z / n); };
function shapeOf(sex, body, R, face, old) {
  const key = [sex, body, R.african, face, old].join(), hit = shapes.get(key); if (hit) return hit;
  const src = D.shapes[sex + ":" + body] || D.shapes[sex + ":normal"], v = new Float32Array(NV * 3); for (let i = 0; i < v.length; i++) v[i] = src[i] / D.q;
  { const w = Float32Array.from(v); addSparse(w, D.race[sex + ":african"], R.african); addSparse(w, D.race[sex + ":old"], old); const y0 = mid(v, D.joints.head).y - .07; for (let i = 0; i < v.length; i++) { const t = Math.min(1, Math.max(0, (v[i - i % 3 + 1] - y0) / .06)); v[i] += (w[i] - v[i]) * t; } } /* (only the head: the clothes are cut for one neck) */ addSparse(v, D.faces[sex + face]);
  // the picture of the face hangs on the head as it was drawn, whatever the body does to it later
  const fr = D.front[sex], f0 = D.shapes[sex + ":normal"], fo = new Float32Array(v.length); addSparse(fo, D.faces[sex + face]); const front = (i) => [((f0[i * 3] / D.q + fo[i * 3]) - fr.at[0]) / fr.side + .5, ((f0[i * 3 + 1] / D.q + fo[i * 3 + 1]) - fr.at[1]) / fr.side + .5, fr.seen[i] / 255];
  const nk = mid(v, D.joints.head), hb = D.B.head;
  for (let i = 0; i < NV; i++) { let w = 0; for (let k = 0; k < 4; k++) if (D.joint4[i * 4 + k] === hb) w += D.weight4[i * 4 + k] / 255; if (w) { const f = (HEAD - 1) * w; v[i * 3] += (v[i * 3] - nk.x) * f; v[i * 3 + 1] += (v[i * 3 + 1] - nk.y) * f; v[i * 3 + 2] += (v[i * 3 + 2] - nk.z) * f; } }
  let lo = 9, hi = -9; for (let i = 0; i < NBODY; i++) { const y = v[i * 3 + 1]; if (y < lo) lo = y; if (y > hi) hi = y; }
  for (let i = 0; i < NV; i++) v[i * 3 + 1] -= lo;
  const J = {}; for (const k in D.joints) J[k] = mid(v, D.joints[k]);
  // the skull, for headphones: half its width at the ears, its middle and its top
  let hw = 0, zs = 0, zn = 0; for (let i = 0; i < NBODY; i++) { const x = v[i * 3], y = v[i * 3 + 1], z = v[i * 3 + 2]; if (Math.abs(y - J.lidL.y) < .02 && y > J.head.y && z < J.lidL.z - .04 && x > hw) hw = x; if (x > .075 && Math.abs(y - J.lidL.y + .005) < .03) { zs += z; zn++; } }
  const lobe = new T.Vector3(0, 9, 0); for (let i = 0; i < NBODY; i++) { const x = v[i * 3], y = v[i * 3 + 1], z = v[i * 3 + 2]; if (x > .062 && y > J.mouth.y + .004 && y < lobe.y && z < J.lidL.z - .055 && Math.abs(z - (zn ? zs / zn : 0)) < .03 && x > hw - .03) lobe.set(x, y, z); }
  const out = { v, J, sex, front, lobe, top: hi - lo, skull: { hw, y: J.lidL.y - .012, z: zn ? zs / zn : J.head.z, top: hi - lo } };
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

class Mesh3 { // gathers vertices for one draw call
  constructor(kind, name) { this.kind = kind; this.name = name; this.P = []; this.N = []; this.U = []; this.C = []; this.S = []; this.J = []; this.W = []; this.F = []; this.A = []; this.T = []; this.I = []; this.M = null; }
  build() {
    const g = new T.BufferGeometry(), f = (n, a, k) => g.setAttribute(n, new T.Float32BufferAttribute(a, k)); f("position", this.P, 3); f("normal", this.N, 3); f("uv", this.U, 2); f("color", this.C, 3); f("aSurf", this.S, 4); if (this.F.length) f("aFur", this.F, 2); if (this.A.length) f("aFace", this.A, 3); if (this.T.length) f("aTan", this.T, 3);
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
  // rs: how far the skin is there (hair is not pressed below it as long as the cloth lies outside); below the brim the hair eases out over a hand's breadth
  return (x, y, z, rs = 0) => {
    const r = Math.hypot(x, y, z) || 1e-6, ph = Math.acos(y / r) / Math.PI * NP, az = ((Math.atan2(x, z) / 6.2832 + 1) % 1) * NA | 0, fit = (m, rim) => (m > 8 ? 1 : Math.min(1, Math.max(m - .006, rim ? rs + .0015 : 0, Math.min(m - .0015, rs + .0030 + Math.max(0, r - rs) * .12)) / r));
    if (ph > low[az]) { let s = 0, n = 0; for (let d = -2; d <= 2; d++) { const q = (az + d + NA) % NA, k = low[q]; if (k > 8 && R[(k - 1) * NA + q] < 9) { s += R[(k - 1) * NA + q]; n++; } } const t = (ph - low[az]) / (4 - 2.6 * Math.min(1, Math.max(0, (Math.abs(x) / Math.hypot(x, z) - .84) / .1))); return !n || t >= 1 ? 1 : Math.max(Math.min(1, (rs + .0040 + Math.max(0, r - rs) * .20) / r), 1 - (1 - fit(s / n)) * (1 - t * t * (3 - 2 * t))); /* (never below the skin) */ }
    let m = 9; for (let p = Math.max(0, (ph | 0) - 1); p <= Math.min(NP - 1, (ph | 0) + 1); p++) m = Math.min(m, R[p * NA + az]); if (ph < 5) for (let p = 0; p < 6 * NA; p++) m = Math.min(m, R[p]); return fit(m, ph > low[az] - .5);
  };
}

// a long skirt follows two bones of its own: like the shins, but hanging down behind a leg that is left back
const HANG = new Set(["longskirt"]), hung = (j) => j === D.B.shinL ? D.bones.length : j === D.B.shinR ? D.bones.length + 1 : j;

/** The room below a loose top (or in a trouser leg: `leg` = its middle x and the height to start from): its hem and how far it stands off, all around. */
function hemRoom(p, pos, cz, gap, leg) {
  const cx = leg ? leg[0] : 0, y0 = leg ? leg[1] : .5;
  const NA = 40, NY = 80, H = .015, R = new Float32Array(NA * NY).fill(9), hem = new Float32Array(NA).fill(9), src = p.src, idx = p.idx, arms = new Set(["arm", "fore", "twist", "hand"].flatMap((n) => [D.B[n + "L"], D.B[n + "R"]]));
  for (let i = 0; i < idx.length; i += 3) { if (arms.has(p.jo[src[idx[i]] * 4]) || (leg && (pos[src[idx[i]] * 3] * cx < 0 || pos[src[idx[i]] * 3 + 1] > y0 + .45))) continue; for (let u = 0; u <= 5; u++) for (let w = 0; w <= 5 - u; w++) { const k = [u / 5, w / 5, 1 - (u + w) / 5]; let x = -cx, y = 0, z = -cz; for (let q = 0; q < 3; q++) { const j = src[idx[i + q]] * 3; x += pos[j] * k[q]; y += pos[j + 1] * k[q]; z += pos[j + 2] * k[q]; } const a = ((Math.atan2(x, z) / 6.2832 + 1) % 1) * NA | 0, b = Math.min(NY - 1, Math.max(0, (y - y0) / H | 0)), r = Math.hypot(x, z); R[b * NA + a] = Math.min(R[b * NA + a], r); hem[a] = Math.min(hem[a], y); } }
  return (x, y, z) => { x -= cx; z -= cz; const f = ((Math.atan2(x, z) / 6.2832 + 1) % 1) * NA, a = f | 0, r = Math.hypot(x, z) || 1e-6; let h = -9, m = 9; for (let d = -1; d <= 1; d++) { const q = (a + d + NA) % NA; if (hem[q] < 9) h = Math.max(h, hem[q]); } const b = (Math.max(y, h) - y0) / H | 0, top = y < h + H * 1.5 ? 0 : 1; /* (below the hem: as wide as at the hem) */ const t = f - a - .5, o = t < 0 ? -1 : 1, at = (q) => { let n = 9; for (let e = -1; e <= top; e++) if (b + e >= 0 && b + e < NY) n = Math.min(n, R[(b + e) * NA + (q + NA) % NA]); return n; }, m0 = at(a), m1 = at(a + o); m = m0 > 8 ? m1 : m1 > 8 ? m0 : m0 + (m1 - m0) * Math.abs(t); return { above: y - h, f: m > 8 ? 1 : Math.min(1, (m - gap) / r) }; };
}

/** A loose top gives way over the hips: near its hem it is let out over the trousers, so that they need not be squeezed much. */
function letOut(p, pos, cz, legs, lpos) {
  const NA = 40, NY = 60, H = .02, y0 = .5, R = new Float32Array(NA * NY), q = hemRoom(p, pos, cz, 0), arms = new Set(["arm", "fore", "twist", "hand"].flatMap((n) => [D.B[n + "L"], D.B[n + "R"]])), out = Float32Array.from(pos);
  for (let i = 0; i < lpos.length; i += 3) { const x = lpos[i], z = lpos[i + 2] - cz, b = (lpos[i + 1] - y0) / H | 0, a = ((Math.atan2(x, z) / 6.2832 + 1) % 1) * NA | 0; if (b >= 0 && b < NY) R[b * NA + a] = Math.max(R[b * NA + a], Math.hypot(x, z)); }
  const at = (a, b) => { let m = 0, c = 0; for (let d = -2; d <= 2; d++) for (let e = -1; e <= 1; e++) { const k = R[Math.max(0, Math.min(NY - 1, b + e)) * NA + (a + d + NA) % NA]; if (k) { const w = 3 - Math.abs(d); m += k * w; c += w; } } return c ? m / c : 0; };
  for (let i = 0; i < pos.length; i += 3) { if (arms.has(p.jo[i / 3 * 4])) continue; const x = pos[i], y = pos[i + 1], z = pos[i + 2] - cz, { above } = q(x, y, pos[i + 2]); if (above > .11) continue;
    const g = ((Math.atan2(x, z) / 6.2832 + 1) % 1) * NA - .5, a = Math.floor(g), t = g - a, b = Math.floor((y - y0) / H), l = at((a + NA) % NA, b) * (1 - t) + at((a + 1) % NA, b) * t, r = Math.hypot(x, z) || 1e-6, k = Math.max(0, Math.min(1, (.11 - above) / .07)), f = 1 + Math.max(0, Math.min(.09, (l + .004) / r - 1)) * k * k * (3 - 2 * k); out[i] = x * f; out[i + 2] = cz + z * f; }
  return out;
}

const made = new Map(); // look -> its meshes (shared by everybody who wears it)
export function buildLook(look, color) {
  const L = look || {}, key = JSON.stringify([L, color]), hit = made.get(key); if (hit) return hit;
  const F = outfit(L), sex = L.fem ? "f" : "m", C = paint(L, F, color), B = D.B, sl = lum(C.skin);
  const african = Math.max(0, Math.min(1, (.36 - sl) / .2)), face = faceOf(L), old = F.hairStyle === "balding" || (lum(C.hair) > .22 && rgb(C.hair)[0] - rgb(C.hair)[2] < .05) ? .35 : .06;
  const S = shapeOf(sex, L.body || "normal", { african }, face, old), v = Float32Array.from(S.v), list = partsOf(L, F, sex), groups = new Map();
  const group = (kind, name, tag = "") => { const k = kind + ":" + name + ":" + tag; let g = groups.get(k); if (!g) groups.set(k, g = new Mesh3(kind, name)); return g; };
  const form = formOf(L); mould(v, S, form);
  // the lids rest a little lower than those of the bare mesh, and always lie on the eyeball: moved in a straight line they would cut through it
  const balls = (() => { const p = D.part.get("cornea"); if (!p) return []; const q = fit(p, v), c = [[9, -9, 9, -9, -9], [9, -9, 9, -9, -9]]; for (let i = 0; i < q.length; i += 3) { const e = c[q[i] > 0 ? 0 : 1]; e[0] = Math.min(e[0], q[i]); e[1] = Math.max(e[1], q[i]); e[2] = Math.min(e[2], q[i + 1]); e[3] = Math.max(e[3], q[i + 1]); e[4] = Math.max(e[4], q[i + 2]); } return c.map((e) => { const r = (e[3] - e[2]) / 2; return { x: (e[0] + e[1]) / 2, y: (e[2] + e[3]) / 2, z: e[4] - r, r }; }); })();
  const lidded = balls.map((c) => { const l = []; for (let i = 0; i < NBODY; i++) { const x = v[i * 3] - c.x, y = v[i * 3 + 1] - c.y, z = v[i * 3 + 2] - c.z; if (z > 0 && Math.hypot(x, y, z) > c.r - .0004 && Math.hypot(x, y, z) < c.r * 1.5) l.push(i); } return l; });
  const onBall = (w, gap = .0006) => { balls.forEach((c, k) => { for (const i of lidded[k]) { const x = w[i * 3] - c.x, y = w[i * 3 + 1] - c.y, z = w[i * 3 + 2] - c.z, d = Math.hypot(x, y, z), f = (c.r + gap) / d; if (f > 1) { w[i * 3] = c.x + x * f; w[i * 3 + 1] = c.y + y * f; w[i * 3 + 2] = c.z + z * f; } } }); return w; };
  const open = Float32Array.from(v); if (D.units.blink) { const w = Float32Array.from(v); addSparse(w, D.units.blink, HEAD); for (let i = 0; i < v.length; i++) v[i] += (w[i] - v[i]) * Math.max(0, REST[sex] - form.lids * .10); } onBall(v);
  const units = UN.map((u) => { const w = Float32Array.from(u === "blink" ? open : v); if (D.units[u]) addSparse(w, D.units[u], HEAD); return /^(blink|squint|wide|lidd)$/.test(u) ? onBall(w, .0010) : w; });
  const lash = sex === "m" ? .22 : .78, slotC = D.slots.map((s) => rgb(C[s] || "#888888")), slotS = D.slots.map((s) => SURF[s] || CLOTH), k0 = 1 / .604; // (pictures are 80% grey on average)

  // what hides what: clothes hide the skin below, a loose top the waistband, trousers the tucked shirt and the shafts of the shoes
  const layer = (n) => list.filter((q) => q.layer === n), topP = layer("top")[0], tucked = topP && topP.p.under === 1, bits = (ps) => { const m = new Uint8Array(NV >> 3 | 1); for (const { p } of ps) for (let i = 0; i < p.hide.length; i++) m[i] |= p.hide[i]; return m; };
  const near = (ps) => { const m = new Uint8Array(NV >> 3 | 1); for (const { p } of ps) for (let i = 0; i < p.near.length; i++) m[i] |= p.near[i]; return m; };
  const on = (m, i) => m[i >> 3] >> (i & 7) & 1, skinHide = bits(list), over = { top: tucked ? bits(layer("bottom")) : null, bottom: tucked ? null : bits(layer("top")), shoe: bits([...layer("bottom"), ...(F.topStyle === "dress" ? layer("top") : [])]) };

  // no thighs inside a skirt: they would only come through it
  const skirt = list.find((q) => ["skirt", "longskirt", "dress", "shorts", "bermuda"].includes(q.p.name.split(".")[0])); let hem = 9; if (skirt) { const q = fit(skirt.p, v); for (let i = 1; i < q.length; i += 3) hem = Math.min(hem, q[i]); const legs = [B.thighL, B.thighR, B.shinL, B.shinR, B.hips]; for (let i = 0; i < NBODY; i++) if (legs.includes(D.joint4[i * 4]) && v[i * 3 + 1] > hem + (/^(shorts|bermuda)/.test(skirt.p.name) ? .045 : /^long/.test(skirt.p.name) ? .045 : .03) && v[i * 3 + 1] < S.J.hips.y) skinHide[i >> 3] |= 1 << (i & 7); }

  // no skin below the waistband: trousers drawn in under a loose top would let it through
  { const b = layer("bottom")[0]; if (b) { const q = fit(b.p, v), NA = 24, up = new Float32Array(NA).fill(-9), cz = S.J.hips.z, at = (x, z) => ((Math.atan2(x, z - cz) / 6.2832 + 1) % 1) * NA | 0, trunk = ["hips", "spine", "chest", "thighL", "thighR"].map((n) => B[n]);
    for (let i = 0; i < q.length; i += 3) { const a = at(q[i], q[i + 2]); if (q[i + 1] > up[a]) up[a] = q[i + 1]; }
    for (let i = 0; i < NBODY; i++) if (trunk.includes(D.joint4[i * 4])) { const a = at(v[i * 3], v[i * 3 + 2]), y = v[i * 3 + 1]; if (y > S.J.hips.y - .10 && y < up[a] - .015) skinHide[i >> 3] |= 1 << (i & 7); } } }

  // no skin between the hem of a top and the armpits either: on full hips it would come through the cloth
  if (topP && !/^suit/.test(topP.p.name)) { const q = fit(topP.p, v), NA = 24, lo = new Float32Array(NA).fill(9), cz = S.J.hips.z, at = (x, z) => ((Math.atan2(x, z - cz) / 6.2832 + 1) % 1) * NA | 0, trunk = ["hips", "spine", "chest", "thighL", "thighR"].map((n) => B[n]), pit = S.J.armL.y - .14;
    for (let i = 0; i < q.length; i += 3) if (Math.abs(q[i]) < .24) { const a = at(q[i], q[i + 2]); if (q[i + 1] < lo[a]) lo[a] = q[i + 1]; }
    for (let i = 0; i < NBODY; i++) if (trunk.includes(D.joint4[i * 4])) { const a = at(v[i * 3], v[i * 3 + 2]), y = v[i * 3 + 1]; if (y < pit && y > Math.max(lo[a], lo[(a + 1) % NA], lo[(a + NA - 1) % NA]) + .012) skinHide[i >> 3] |= 1 << (i & 7); } }

  // skin: head (with its expressions) and body
  const nrm = (() => { const s = D.skin, all = new Uint16Array(s.head.length + s.body.length); all.set(s.head); all.set(s.body, s.head.length); return normalsOf(v, s.src, all); })(), dark = african > .5, skinT = (dark ? "skind_" : "skin_") + sex, mean = D.tex[skinT].mean, sc = rgb(C.skin).map((c, i) => c / mean[i]);
  // skin ends a little way inside a neckline, not right at its edge: one would see the corners where it stops
  const bared = new Set(); if (topP) for (let r = 0; r < 3; r++) { const s = D.skin, more = new Set(), y0 = S.J.armL.y - .10; for (const I of [s.head, s.body]) for (let i = 0; i < I.length; i += 3) { const t = [s.src[I[i]], s.src[I[i + 1]], s.src[I[i + 2]]]; if (t.some((q) => v[q * 3 + 1] < y0 || Math.abs(v[q * 3]) > .115)) continue; const h = t.filter((q) => on(skinHide, q)); if (h.length && h.length < 3) h.forEach((q) => more.add(q)); } for (const q of more) bared.add(q), skinHide[q >> 3] &= ~(1 << (q & 7)); }
  const S01 = (t) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); }, legJ = new Set([B.thighL, B.thighR, B.shinL, B.shinR]), flared = skirt && /skirt|dress/.test(skirt.p.name);
  // the bare strip between a cropped top and the waistband keeps its full width, or the band would stand off
  let bare = () => 1; if (topP && /^crop/.test(topP.p.name) && layer("bottom")[0]) {
    const q = fit(layer("bottom")[0].p, v), t = fit(topP.p, v), NA = 24, up = new Float32Array(NA).fill(-9), lo = new Float32Array(NA).fill(9), cz = S.J.hips.z, at = (x, z) => ((Math.atan2(x, z - cz) / 6.2832 + 1) % 1) * NA | 0, wide = (l, a, f) => f(l[a], l[(a + 1) % NA], l[(a + NA - 1) % NA]);
    for (let i = 0; i < q.length; i += 3) { const a = at(q[i], q[i + 2]); up[a] = Math.max(up[a], q[i + 1]); } for (let i = 0; i < t.length; i += 3) if (Math.abs(t[i]) < .2) { const a = at(t[i], t[i + 2]); lo[a] = Math.min(lo[a], t[i + 1]); }
    bare = (x, y, z) => { const a = at(x, z); return 1 - S01((y - wide(up, a, Math.max) - .006) / .016) * S01((wide(lo, a, Math.min) + .004 - y) / .014); }; }
  const straps = topP && /^(tank|dress)/.test(topP.p.name) ? (y) => 1 - .75 * S01((y - S.J.armL.y + .07) / .04) : () => 1; // straps lie on the shoulder
  const skinNear = near(list), sunk = new Float32Array(v); for (let i = 0; i < NBODY; i++) if (flared && legJ.has(D.joint4[i * 4])) { const d = .024 * S01((v[i * 3 + 1] - hem + .07) / .11); for (let k = 0; k < 3; k++) sunk[i * 3 + k] -= nrm[i * 3 + k] * d; } else if (on(skinNear, i)) { const g = hem < 9 ? Math.min(1, Math.max(0, (v[i * 3 + 1] - hem) / .09)) : 1, d = D.joint4[i * 4] === B.thighL || D.joint4[i * 4] === B.thighR ? .030 * g * g * (3 - 2 * g) : .012 * bare(v[i * 3], v[i * 3 + 1], v[i * 3 + 2]) * straps(v[i * 3 + 1]); for (let k = 0; k < 3; k++) sunk[i * 3 + k] -= nrm[i * 3 + k] * d; } // skin right below cloth gives way
  // the neck gives way to a collar, or its coarse corners would come through the thin cloth
  if (topP) { const q = fit(topP.p, v), y0 = S.J.armL.y - .06, near_ = []; for (let i = 0; i < q.length; i += 3) if (q[i + 1] > y0 && Math.abs(q[i]) < .11) near_.push(q[i], q[i + 1], q[i + 2]);
    for (let i = 0; i < NBODY; i++) { const x = v[i * 3], y = v[i * 3 + 1], z = v[i * 3 + 2]; if (y < y0 || y > S.J.mouth.y - .06 || Math.abs(x) > .11 || (on(skinNear, i) && !bared.has(i))) continue; let d = 1; for (let k = 0; k < near_.length; k += 3) { const a = near_[k] - x, b = near_[k + 1] - y, c = near_[k + 2] - z, e = a * a + b * b + c * c; if (e < d) d = e; } const f = bared.has(i) ? .012 : .0075 * (1 - S01((Math.sqrt(d) - .008) / .022)); for (let k = 0; k < 3; k++) sunk[i * 3 + k] -= nrm[i * 3 + k] * f; } }
  // colour in the face: warm cheeks, nose and ears, quieter lips for men
  const mo = S.J.mouth, ey = S.J.lidL, fair = 1 - african * .6, bl = (sex === "f" ? .30 : .17) * fair, flush = (x, y, z, seen) => {
    const ax = Math.abs(x), G = (cx, cy, rx, ry) => Math.exp(-(((ax - cx) / rx) ** 2) - ((y - cy) / ry) ** 2), front = z > ey.z - .06 ? 1 : 0, my = mo.y + (ey.y - mo.y) * .42;
    const w = front ? 0 : .04 * fair * Math.min(1, Math.max(0, (ax - .072) / .01)) * Math.min(1, Math.max(0, (y - mo.y + .01) / .02));
    if (!seen && ax < .043 && y < mo.y + .024 && y > mo.y - .020 && z > mo.z - .07) return [.10, .055, .06]; // the inside of the mouth is dark
    const lp = front && fair > .5 && ax < .034 && (face === 6 || (sex === "m" && face === 5)) ? G(0, mo.y - .003, .025, .0085) * fair : 0, lc = sex === "m" ? [.10, .40, .38] : [.0, .02, .22]; if (lp) return [1 - lc[0] * lp, 1 - lc[1] * lp, 1 - lc[2] * lp];
    return [1 - 1.0 * w, 1 + .6 * w, 1 + 1.4 * w]; // (the ears of the picture are redder than anybody's)
  };
  const knees = [S.J.shinL, S.J.shinR].filter(Boolean); // (rather red in the picture)
  const skinPart = (idx, tag, morph) => {
    const g = morph ? group("face", skinT + "|face_" + sex + face, tag) : group("skin", skinT, tag), map = new Map(), s = D.skin; g.shadow = true; if (morph) g.M = UN.map(() => []);
    for (let i = 0; i < idx.length; i += 3) {
      const t = [idx[i], idx[i + 1], idx[i + 2]]; if (t.every((q) => on(skinHide, s.src[q]))) continue;
      for (const q of t) { let j = map.get(q); if (j === undefined) { j = g.P.length / 3; map.set(q, j); const a = s.src[q], b = a * 3; g.P.push(sunk[b], sunk[b + 1], sunk[b + 2]); g.N.push(nrm[b], nrm[b + 1], nrm[b + 2]); g.U.push(s.uv[q * 2] / 65535, s.uv[q * 2 + 1] / 65535); if (morph) { const fa = S.front(a), [cr, cg, cb] = flush(v[b], v[b + 1], v[b + 2], fa[2]); g.C.push(sc[0] * cr, sc[1] * cg, sc[2] * cb); } else { const kn = Math.max(...knees.map((q) => Math.exp(-(((v[b] - q.x) / .07) ** 2) - ((v[b + 1] - q.y) / .085) ** 2))); g.C.push(sc[0] * (1 + .02 * kn), sc[1] * (1 + .34 * kn), sc[2] * (1 + .46 * kn)); } g.S.push(...SURF.skin); if (morph) g.A.push(...S.front(a)); for (let k = 0; k < 4; k++) { g.J.push(D.joint4[a * 4 + k]); g.W.push(D.weight4[a * 4 + k]); } if (morph) units.forEach((w, k) => g.M[k].push(w[b] - v[b], w[b + 1] - v[b + 1], w[b + 2] - v[b + 2])); } g.I.push(j); }
    }
  };
  skinPart(D.skin.head, "head", true); skinPart(D.skin.body, "body", false);

  // clothes, hair, glasses ...
  const hatP = layer("hat")[0]; let room = null; const crown = new T.Vector3(0, S.J.lidL.y + .035, S.J.head.z + .012);
  // the eyeballs turn about their middles: one shape for sideways, one for down
  const roll = (q, u, kind) => {
    const out = new Float32Array(q); if (kind !== "eye" && kind !== "cornea") return out; /* (blink: the cornea sinks back, or it would shine through the lid) */ const c = [[1e9, -1e9, 1e9, -1e9, 1e9, -1e9], [1e9, -1e9, 1e9, -1e9, 1e9, -1e9]];
    for (let i = 0; i < q.length; i += 3) { const e = c[q[i] > 0 ? 0 : 1]; for (let k = 0; k < 3; k++) { e[k * 2] = Math.min(e[k * 2], q[i + k]); e[k * 2 + 1] = Math.max(e[k * 2 + 1], q[i + k]); } }
    for (let i = 0; i < q.length; i += 3) { const e = c[q[i] > 0 ? 0 : 1], x = q[i] - (e[0] + e[1]) / 2, y = q[i + 1] - (e[2] + e[3]) / 2, rr = (e[3] - e[2]) / 2, z = q[i + 2] - (e[5] - rr); if (u === "blink") { out[i] -= x * .10; out[i + 1] -= y * .10; out[i + 2] -= z * .12; } else if (u === "gx") { out[i] += z; out[i + 2] -= x; } else { out[i + 1] -= z; out[i + 2] += y; } } return out;
  };
  // teeth are hard: the upper row stays where it is, the lower one goes with the jaw, each tooth as a whole
  const lowerRow = (p, q) => {
    const n = q.length / 3, up = new Int32Array(n).map((_, i) => i), root = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
    for (let i = 0; i < p.idx.length; i += 3) { const a = root(p.src[p.idx[i]]); up[root(p.src[p.idx[i + 1]])] = a; up[root(p.src[p.idx[i + 2]])] = a; }
    const S = new Map(); let mid = 0; for (let i = 0; i < n; i++) { const k = root(i), e = S.get(k) || [0, 0], y = q[i * 3 + 1]; e[0] += y; e[1]++; S.set(k, e); mid += y / n; }
    return Uint8Array.from({ length: n }, (_, i) => { const e = S.get(root(i)); return e[0] / e[1] < mid ? 1 : 0; });
  };
  const bite = (p, q, w, u, low) => {
    if (u !== "jaw") return q; const m = fit(p, w), n = q.length / 3, m0 = fit(p, v), out = new Float32Array(q), d = [0, 0, 0]; let c = 0;
    for (let i = 0; i < n; i++) if (low[i]) { c++; for (let k = 0; k < 3; k++) d[k] += m[i * 3 + k] - m0[i * 3 + k]; }
    if (c) for (let i = 0; i < n; i++) if (low[i]) for (let k = 0; k < 3; k++) out[i * 3 + k] += d[k] / c; return out;
  };
  const loose = topP && !tucked && !/^crop/.test(topP.p.name); // (a cropped top ends above the waistband)
  let eased = null; const topPos = () => eased ||= (() => { const l = layer("bottom")[0], w = fit(topP.p, v); return l ? letOut(topP.p, w, S.J.hips.z, l.p, fit(l.p, v)) : w; })();
  const place = ({ p, layer: ly, fur }) => {
    const low = p.name === "teeth" ? lowerRow(p, fit(p, v)) : null, fitB = (w) => { const q = fit(p, w); if (low) for (let i = 0; i < low.length; i++) q[i * 3 + 1] -= low[i] ? .0045 : .0036; return q; };
    const pos = fitB(v), n = p.n, N = normalsOf(pos, p.src, p.idx), kind = fur ? "fur" : ly === "glasses" ? "cloth" : p.mat === "lock" ? "lock" : p.mat === "hair" ? "hair" : p.mat === "brow" ? "brow" : p.mat === "keep" ? "keep" : p.mat === "eye" ? "eye" : p.mat === "cornea" ? "cornea" : "cloth";
    if (ly === "hat") room = hatRoom(pos, p.src, p.idx, crown);
    if (ly === "hair" && room) for (let i = 0; i < pos.length; i += 3) { const x = pos[i] - crown.x, y = pos[i + 1] - crown.y, z = pos[i + 2] - crown.z; const a = p.bi[i] * 3, f = room(x, y, z, p.hn ? Math.hypot(x, y, z) - (pos[i] - v[a]) * nrm[a] - (pos[i + 1] - v[a + 1]) * nrm[a + 1] - (pos[i + 2] - v[a + 2]) * nrm[a + 2] : 0); if (f < 1) { pos[i] = crown.x + x * f; pos[i + 1] = crown.y + y * f; pos[i + 2] = crown.z + z * f; } }
    if (ly === "top" && loose && topP && p === topP.p) pos.set(topPos());
    let high = null; const soften = /skirt/.test(p.name) ? .13 : .14; if (ly === "bottom" && loose && topP) { const q = hemRoom(topP.p, topPos(), S.J.hips.z, /skirt/.test(p.name) ? .007 : .004); high = new Uint8Array(pos.length / 3); for (let i = 0; i < pos.length; i += 3) { const { above, f } = q(pos[i], pos[i + 1], pos[i + 2]); if (above > .07) high[i / 3] = 1; if (above > -soften) { const t = Math.min(1, (above + soften) / (soften - .02)), g = 1 - (1 - f) * t * t * (3 - 2 * t); pos[i] *= g; pos[i + 2] = S.J.hips.z + (pos[i + 2] - S.J.hips.z) * g; } } } // trousers and skirts stay inside a loose top
    const legs_ = layer("bottom")[0]; if (ly === "shoe" && legs_ && /^(pants|trousers|cargo|joggers)/.test(legs_.p.name)) for (const f of [S.J.footL, S.J.footR]) { // the shaft of a shoe stays inside the trouser leg
      const q = hemRoom(legs_.p, fit(legs_.p, v), f.z, .005, [f.x, 0]); for (let i = 0; i < pos.length; i += 3) if (pos[i] * f.x > 0) { const { above, f: k } = q(pos[i], pos[i + 1], pos[i + 2]); if (above > -.004 && above < 1) { pos[i] = f.x + (pos[i] - f.x) * k; pos[i + 2] = f.z + (pos[i + 2] - f.z) * k; } }
    }
    const hide = ly === "bottom" ? null : over[ly], ankle = S.J.footL.y + .015, lens = D.S.lens, tie = D.S.tie, noTie = F.topStyle === "blazer", morph = p.face ? units.map((w, k) => (k >= UN.length - 2 || (kind === "cornea" && UN[k] === "blink") ? roll(pos, UN[k], kind) : p.name === "teeth" ? bite(p, pos, w, UN[k], low) : fitB(w))) : null, layers = fur ? fur[1] : 1;
    for (let l = 0; l < layers; l++) {
      const ground = fur && l === 0, map = new Map(), lk = layers > 1 ? l / (layers - 1) : 0, len = fur ? fur[0] * lk : 0;
      for (let i = 0; i < p.idx.length; i += 3) {
        const t = [p.idx[i], p.idx[i + 1], p.idx[i + 2]], sl0 = p.slot[t[0]]; if (noTie && sl0 === tie) continue; if (high && t.every((q) => high[p.src[q]])) continue; if (hide && t.every((q) => on(hide, p.bi[p.src[q] * 3]) && (ly !== "shoe" || pos[p.src[q] * 3 + 1] > ankle))) continue;
        const sun = F.glasses === "sun", g = sl0 === lens && kind !== "cornea" ? group(sun ? "shade" : "lens", null)   : group(ground ? "furbase" : kind, p.tex, fur ? "fur" + ly : p.mat === "keep" ? "in" : p.face ? "face" : ly === "glasses" ? "glasses" : ""); if (!["brow", "lens", "eye", "cornea", "keep"].includes(p.mat) && (kind !== "fur" || fur[0] > .02) && g.kind !== "lens") g.shadow = true; g.inside = p.mat === "keep"; g.far = p.mat === "cornea"; if (morph && !g.M) g.M = UN.map(() => []);
        for (const q of t) {
          let j = map.get(q); if (j !== undefined && map.g !== g) j = map.get(q + "g" + sl0);
          if (j === undefined) {
            j = g.P.length / 3; map.set(map.g && map.g !== g ? q + "g" + sl0 : q, j); map.g ||= g; const a = p.src[q], b = a * 3, sc_ = slotC[p.slot[q]], sf = (/^(top|bottom|blazer)$/.test(D.slots[p.slot[q]]) && FABRIC[ly === "top" ? F.topStyle : p.name.split(".")[0]]) || slotS[p.slot[q]], m = p.tex && !fur && kind !== "lock" && kind !== "keep" && kind !== "eye" ? k0 : 1, dn = fur ? p.shell[q] / 255 : 0, ln = len * (fur && p.name === "mohawk" ? Math.min(1, .35 + dn * .75) : Math.min(1, .4 + dn * .8));
            g.P.push(pos[b] + N[b] * ln, pos[b + 1] + N[b + 1] * ln - (fur ? fur[3] * ln * lk * .7 : 0), pos[b + 2] + N[b + 2] * ln + (ly === "top" && sl0 === D.S.button && !/^suit/.test(p.name) ? .0022 : 0)); if (p.hn) { g.N.push(p.hn[q * 3] / 127, p.hn[q * 3 + 1] / 127, p.hn[q * 3 + 2] / 127); g.T.push(p.ht[q * 3] / 127, p.ht[q * 3 + 1] / 127, p.ht[q * 3 + 2] / 127); } else g.N.push(N[b], N[b + 1], N[b + 2]); g.U.push(p.uv[q * 2] / 65535 * p.uvs, p.uv[q * 2 + 1] / 65535 * p.uvs);
            if (kind === "eye") g.C.push(...rgb(F.eyes)); else if (kind === "keep") { const dp = Math.min(1, Math.max(.10, 1 - (mo.z - .006 - pos[b + 2]) / .026)) * (p.name === "teeth" ? 1.12 : .5); g.C.push(dp, dp * .97, dp * .93); } /* deep in the mouth it is dark */ else g.C.push(sc_[0] * m, sc_[1] * m, sc_[2] * m); if (fur) { g.S.push(sf[0] + .1, 0, sf[2], ground ? fur[4] : fur[2]); g.F.push(lk, dn); } else if (p.hs) for (let k = 0; k < 4; k++) g.S.push(p.hs[q * 4 + k] / 255); else if (kind === "brow") g.S.push(.7, 0, 0, /^lash/.test(p.name) ? (pos[b + 1] > ey.y - .001 ? lash : 0) : .9) /* the lower lashes are in the picture */; else g.S.push(...sf);
            for (let k = 0; k < 4; k++) { g.J.push(HANG.has(p.name) ? hung(p.jo[a * 4 + k]) : p.jo[a * 4 + k]); g.W.push(p.we[a * 4 + k]); } if (g.M) (morph || units).forEach((w, k) => (morph ? g.M[k].push(w[b] - pos[b], w[b + 1] - pos[b + 1], w[b + 2] - pos[b + 2]) : g.M[k].push(0, 0, 0)));
          } g.I.push(j);
        }
      }
    } p.low = 9;
    if (ly === "shoe") { let lo = 9; for (let i = 1; i < pos.length; i += 3) if (pos[i] < lo) lo = pos[i]; return lo; } return 0;
  };
  if (hatP) place(hatP); let floor = 0; for (const q of list) if (q !== hatP) floor = Math.min(floor, place(q));
  const extra = (n) => { const p = D.part.get(n); if (p) place({ p, layer: "face" }); }; extra("eyes"); extra("cornea"); extra("teeth"); extra("tongue"); extra("lash." + sex);

  const meshes = [...groups.values()].filter((g) => g.I.length).map((g) => ({ geo: g.build(), name: g.name, mat: material(g.kind, g.name), shadow: !!g.shadow, inside: !!g.inside, order: g.far ? 2 : g.kind === "brow" || g.kind === "furbase" ? 1 : g.kind === "lens" ? 3 : 0 }));
  for (const m of [...meshes]) if (m.mat === material("hair", m.name)) meshes.push({ ...m, mat: material("wisp", m.name), shadow: false, order: 1 }); else if (m.name === "hair" && m.mat === material("lock", "hair")) meshes.push({ ...m, mat: material("lockw", m.name), shadow: false, order: 1 }); // the thin ends of the strands, softly over everything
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
import { isSeated, strideOf, stepOf, PACE } from "./poses.js";
const v5 = new T.Vector3(), v1 = new T.Vector3(), v2 = new T.Vector3(), v3 = new T.Vector3(), v4 = new T.Vector3(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), q3 = new T.Quaternion(), mA = new T.Matrix4(), mB = new T.Matrix4(), eu = new T.Euler();
const basis = (m, dir, pole) => { v3.copy(dir).normalize(); v4.copy(pole).addScaledVector(v3, -pole.dot(v3)); if (v4.lengthSq() < 1e-8) v4.set(1, 0, 0).addScaledVector(v3, -v3.x); v4.normalize(); return m.makeBasis(v3, v4, v5.crossVectors(v3, v4)); };
/** The turn that brings x to `dir` and y to `pole` (as far as it can). */
const facing = (q, dir, pole) => {
  let ax = dir.x, ay = dir.y, az = dir.z, n = 1 / (Math.sqrt(ax * ax + ay * ay + az * az) || 1); ax *= n; ay *= n; az *= n; let bx = pole.x, by = pole.y, bz = pole.z, d = bx * ax + by * ay + bz * az; bx -= ax * d; by -= ay * d; bz -= az * d; let l = bx * bx + by * by + bz * bz;
  if (l < 1e-8) { bx = 1 - ax * ax; by = -ay * ax; bz = -az * ax; l = bx * bx + by * by + bz * bz; } n = 1 / Math.sqrt(l); bx *= n; by *= n; bz *= n; const cx = ay * bz - az * by, cy = az * bx - ax * bz, cz = ax * by - ay * bx, t = ax + by + cz;
  if (t > 0) { const k = .5 / Math.sqrt(t + 1); return q.set((bz - cy) * k, (cx - az) * k, (ay - bx) * k, .25 / k); }
  if (ax > by && ax > cz) { const k = 2 * Math.sqrt(1 + ax - by - cz); return q.set(.25 * k, (bx + ay) / k, (cx + az) / k, (bz - cy) / k); }
  if (by > cz) { const k = 2 * Math.sqrt(1 + by - ax - cz); return q.set((bx + ay) / k, .25 * k, (cy + bz) / k, (cx - az) / k); }
  const k = 2 * Math.sqrt(1 + cz - ax - by); return q.set((cx + az) / k, (cy + bz) / k, .25 * k, (ay - bx) / k);
};
const ease = (t) => t * t * (3 - 2 * t);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), soft = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : ease(x)), bump = (x, a, b, c, d) => (x <= a || x >= d ? 0 : x < b ? ease((x - a) / (b - a)) : x > c ? ease((d - x) / (d - c)) : 1);
const turnTo = (d) => d - 2 * Math.PI * Math.round(d / (2 * Math.PI)); // the short way round
const FORWARD = new T.Vector3(0, 0, 1), BACK = new T.Vector3(0, -.25, -1), pos = new T.Vector3(), par = new T.Quaternion(), tgt = new T.Vector3(), pole = new T.Vector3(), poleIn = new T.Vector3(), aim = new T.Vector3(), d1 = new T.Vector3(), d2 = new T.Vector3(), w1 = new T.Quaternion(), w2 = new T.Quaternion(), footW = new T.Quaternion(), chestP = new T.Vector3(), chestQ = new T.Quaternion(), hipsQ = new T.Quaternion();

/**
 * Fingers. A pose gives one number for the whole hand (curl: 0 flat .. 1.2 a fist) or, in P.digitsL / P.digitsR, eleven: bend at the knuckle and at the middle joint for
 * index, middle, ring and little finger, then how far the fingers are spread, where the thumb is (-1 stretched out, 0 beside the index, 1 opposite the fingers) and its bend.
 */
const relaxed = (c, o) => { const q = c * c * .30; for (let i = 0; i < 4; i++) { o[i * 2] = c * (.40 + .13 * i) + q; o[i * 2 + 1] = .10 + c * (.58 + .10 * i) + q; } o[8] = .03 * (1 - c); o[9] = c * .55 - .12; o[10] = .08 + .35 * c; return o; };
const THUMB = [[.60, .68, .42], [.84, .34, .42], [.50, .12, .86]], digits = new Float64Array(11), tA = new T.Vector3(), tB = new T.Vector3(), q4 = new T.Quaternion(), q5 = new T.Quaternion();
/** What there is to know about a hand at rest: its directions (fwd = along the fingers, side = to the thumb, palm = out of the palm), its hinges, and how bent and spread its fingers are. */
function handOf(N, s) {
  const p = (n) => N[n + s], V = () => new T.Vector3(), sg = s === "L" ? 1 : -1, at = p("hand"), ax = p("f4").clone().sub(p("f1")).normalize(), kn = V().add(p("f1")).add(p("f2")).add(p("f3")).add(p("f4")).multiplyScalar(.25).sub(at);
  if (V().crossVectors(ax, kn).dot(V().set(-sg, -1, 0)) < 0) ax.negate(); const palm = V().crossVectors(ax, kn).normalize(), fwd = V().crossVectors(palm, ax), side = p("f1").clone().sub(p("f4")).normalize(), turn = side.dot(ax) > 0 ? -1 : 1, f = [];
  for (let i = 1; i < 5; i++) {
    const A = p("g" + i).clone().sub(p("f" + i)), B = p("e" + i).clone().sub(p("g" + i)), u = ax.clone().negate(), a = Math.atan2(A.dot(u), A.dot(fwd)), b = Math.atan2(A.dot(palm), Math.hypot(A.dot(fwd), A.dot(u))), hinge = ax.clone().applyAxisAngle(palm, a), c = Math.atan2(hinge.dot(V().crossVectors(A, B)), A.dot(B));
    f.push({ q0: new T.Quaternion().setFromAxisAngle(palm, -a), b, c, hinge });
  }
  const mix = (a) => V().addScaledVector(fwd, a[0]).addScaledVector(side, a[1]).addScaledVector(palm, a[2]).normalize(), th = p("et").clone().sub(p("th")).normalize(), td = p("et").clone().sub(p("tp")).normalize();
  return { ax, palm, fwd, side, kn, f, turn, th, dirs: THUMB.map(mix), bend: V().crossVectors(td, mix([.45, -.65, .45])).normalize(), inv: new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(fwd, palm, V().crossVectors(fwd, palm))).invert() };
}

const FACE = new Float64Array(UN.length), SIDE = Object.fromEntries(["L", "R"].map((s) => [s, Object.fromEntries(["aim", "arm", "at", "clav", "curl", "digits", "foot", "fore", "hand", "knee", "leg", "out", "own", "pole", "rate", "roll", "shin", "shrug", "thigh", "thumb", "toe", "twist", "wrist"].map((n) => [n, n + s]))])); // "hand" of the left side = "handL" ...

/** The simulation walks straight over seats: keeps clear of the chair behind its seat, and off the front of a sofa. */
function around(s, x, z) {
  const dx = x - s.x, dz = z - s.z, [fx, fz] = s.f;
  if (s.out) { const n = Math.hypot(...s.out), ox = s.out[0] / n, oz = s.out[1] / n, c = dx * ox + dz * oz, l = Math.abs(dx * oz - dz * ox); return c < n && c > -.1 && l < 1.2 ? [x + ox * (n - c), z + oz * (n - c)] : [x, z]; }
  const b = -(dx * fx + dz * fz), l = dx * fz - dz * fx, k = soft(b / .22) * soft((1.35 - b) / .35) * soft((.62 - l * s.side) / .5); return k > 0 ? [x + fz * s.side * (.62 - l * s.side) * k, z - fx * s.side * (.62 - l * s.side) * k] : [x, z];
}
export class Person {
  constructor() {
    this.root = new T.Group();       // on the floor, turned the way the person looks
    this.body = new T.Group(); this.root.add(this.body);
    this.bones = D.bones.map((n) => { const b = new T.Bone(); b.name = n; return b; });
    D.parent.forEach((p, i) => { if (p >= 0) this.bones[p].add(this.bones[i]); });
    this.by = Object.fromEntries(D.bones.map((n, i) => [n, this.bones[i]])); this.hems = ["L", "R"].map((q) => { const b = new T.Bone(); this.by[SIDE[q].thigh].add(b); return b; }); this.body.add(this.bones[0]); this.by.head.scale.setScalar(.95); this.meshes = []; this.cur = null; this.props = {}; this.yaw = 0;
  }
  get ready() { return !this.look || this.look.ready; }
  wear(look, color) {
    const L = buildLook(look, color); if (this.look === L) return;
    if (this.look) this.look.users--; L.users = (L.users || 0) + 1; this.look = L; this.sex = L.sex; this.sc = TALL[L.sex] / L.S.top * (1 + .055 * formOf(L.look).tall); this.body.scale.setScalar(this.sc);
    const N = L.S.J; this.N = N; const J = this.J = D.bones.map((n) => N[n]);
    this.bones.forEach((b, i) => { const p = D.parent[i]; b.position.copy(J[i]); if (p >= 0) b.position.sub(J[p]); });
    for (const m of this.meshes) m.removeFromParent(); this.skel?.dispose(); this.hems.forEach((b, i) => b.position.copy(this.by[i ? "shinR" : "shinL"].position)); this.skel = new T.Skeleton([...this.bones, ...this.hems], [...J, N.shinL, N.shinR].map((j) => new T.Matrix4().makeTranslation(-j.x, -j.y, -j.z)));
    this.meshes = L.meshes.map((q) => { const m = new T.SkinnedMesh(q.geo, q.mat); m.castShadow = q.shadow; m.receiveShadow = q.order < 2; m.frustumCulled = false; m.renderOrder = q.order; m.bind(this.skel, new T.Matrix4()); m.inside = q.inside; this.body.add(m); return m; });
    const B = D.B; this.len = {}; this.curl = {}; this.palm = {};
    for (const s of ["L", "R"]) {
      this.len[SIDE[s].arm] = [J[B[SIDE[s].fore]].clone().sub(J[B[SIDE[s].arm]]), J[B[SIDE[s].hand]].clone().sub(J[B[SIDE[s].fore]])]; this.len[SIDE[s].leg] = [J[B[SIDE[s].shin]].clone().sub(J[B[SIDE[s].thigh]]), J[B[SIDE[s].foot]].clone().sub(J[B[SIDE[s].shin]])];
      for (const [k, way] of [["arm", BACK], ["leg", FORWARD]]) { const l = this.len[k + s], still = (v) => new T.Quaternion().setFromRotationMatrix(basis(mA, v, way)).invert(); l.push(l[0].length(), l[1].length(), still(l[0]), still(l[1])); } // two bones: their lengths, and the way back from how they lie at rest
      const H = handOf(N, s); (this.hands ||= {})[s] = H; this.curl[s] = H.ax; this.palm[s] = { axis: this.len[SIDE[s].arm][1].clone().normalize(), thumb: H.side }; // (the palm is turned about the forearm)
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
  bone(n) { return this.by[n]; }
  /** World position of a joint (for balloons, the comforting hand ...). */
  at(n, out = new T.Vector3()) { return this.bone(n).getWorldPosition(out); }

  /**
   * The way through the office. The simulation moves people at one speed, with sharp corners, from the first moment; a body gets up first, starts and stops
   * walking, and rounds its corners. o: { x, z, yaw, anim, t, dt, seed, still } of the simulation; gives { x, z, yaw } to stand at and `o` for pose().
   */
  move(q) {
    // round a chair, not through it; and from a sofa one gets up forwards: `root` is where the body is while it sits down or rises
    const se = q.seat, [x, z] = se ? around(se, q.x, q.z) : [q.x, q.z], act = this.act, deep = !se || !se.out ? 0 : q.still ? +isSeated(q.anim) : act ? (act.up ? 1 - soft((act.t - .22) / .50) : soft(act.t / .62)) : +!!this.was, root = (x, z) => deep ? [x + (se.x - x) * deep, z + (se.z - z) * deep] : [x, z];
    let m = this.way; const { dt } = q, end = m && m.path[m.path.length - 1], step = m ? Math.hypot(x - end[0], z - end[1]) : 9;
    if (!m || q.still || dt > .3 || step > .8 + 4 * dt) { this.way = { path: [[x, z, 0]], s: 0, v: 0, x, z, yaw: q.yaw, turn: 0, ph: 0, rv: 0, acc: 0, on: false }; const [rx, rz] = root(x, z); return { x: rx, z: rz, yaw: q.yaw, o: { anim: q.anim } }; }
    const P = m.path; let goal = end[2] + step; if (step > .08) P.push([x, z, goal]);
    const at = (s, i) => { if (s >= end[2] && step > .001) { const k = Math.min(1, (s - end[2]) / step); return i ? end[1] + (z - end[1]) * k : end[0] + (x - end[0]) * k; } for (let j = P.length - 1; j > 0; j--) if (s >= P[j - 1][2]) { const a = P[j - 1], b = P[j], k = Math.min(1, (s - a[2]) / (b[2] - a[2] || 1)); return a[i] + (b[i] - a[i]) * k; } return P[0][i]; };
    const sits = isSeated(q.anim), hold = (this.was && !sits) || (this.act && this.act.up && this.act.t < .66), rem = goal - m.s;
    // how far behind: hurry a little; how far around the first step leads: turn first
    const go = !hold && (q.anim === "walk" || rem > .17 || m.v > 1), want = hold ? 0 : Math.min(PACE * .72, rem * 5) * clamp(1.45 - Math.abs(m.off || 0) * .95, .06, 1), was = m.v; m.v += clamp((want - m.v) * (1 - Math.exp(-20 * dt)), -16 * dt, 11 * dt); if (hold) m.v = 0; m.s = Math.min(goal, m.s + m.v * dt);
    const w = Math.min(.36, goal - m.s, m.s - P[0][2]), A = m.s - w, B = m.s + w, nx = w > .001 ? (at(A, 0) + at(B, 0) + 2 * at(m.s, 0) + 2 * at(m.s - w / 2, 0) + 2 * at(m.s + w / 2, 0)) / 8 : at(m.s, 0), nz = w > .001 ? (at(A, 1) + at(B, 1) + 2 * at(m.s, 1) + 2 * at(m.s - w / 2, 1) + 2 * at(m.s + w / 2, 1)) / 8 : at(m.s, 1); while (P.length > 2 && P[1][2] < m.s - .7) P.shift();
    const d = Math.hypot(nx - m.x, nz - m.z), hx = at(B + .12, 0) - at(A, 0), hz = at(B + .12, 1) - at(A, 1), face = go && Math.hypot(hx, hz) > .04 && (rem > .30 || q.anim === "walk") ? Math.atan2(hx, hz) : hold ? m.yaw : q.yaw;
    if (go && !m.on) m.ph = (this.look ? .62 : 0) + (this.cur && this.cur.hx > 0 ? .5 : 0); m.on = go; // the free foot goes first
    m.rv = d / Math.max(dt, .001); if (go) m.ph += d / strideOf(this.hip ||= this.J[0].y * this.sc, m.rv, q.seed | 0) / stepOf(this); m.x = nx; m.z = nz; m.acc += ((m.v - was) / Math.max(dt, .001) - m.acc) * (1 - Math.exp(-10 * dt));
    m.off = turnTo(face - m.yaw); const r = (go ? 13 : 8.5), e = Math.exp(-r * dt), y = (m.turn - r * m.off) * dt, off = (-m.off + y) * e; m.turn = clamp((m.turn - r * y) * e, -7, 7); m.yaw += clamp(off + m.off, -7 * dt, 7 * dt);
    const o = go ? { anim: "walk", ph: m.ph, v: m.rv, turn: m.turn, acc: m.acc } : { anim: q.anim === "walk" || (sits && !this.was && this.cur && Math.abs(m.off) > .55) ? "stand" : q.anim, calm: hold || (m.rest = (m.rest || 0) + dt) < 1.1 || sits };
    if (go || hold) m.rest = 0; // one sits down when one has turned round
    if (!go && rem < .02) { m.path = [[x, z, 0]]; m.s = 0; } const [rx, rz] = root(nx, nz); return { x: rx, z: rz, yaw: m.yaw, o };
  }

  /** Getting up and sitting down: feet under the body, the weight over them, hands on the desk or the knees, and only then up (or down). */
  flow(P, dt, snap) {
    const C = this.cur; if (snap) { this.act = null; this.was = P.sit; return; }
    if (!P.sit !== !this.was) this.act = { up: !P.sit, t: 0, y: C.hipY, z: C.hz, desk: (P.sit || this.was) === "desk", sofa: (P.sit || this.was) === "sofa" }; this.was = P.sit;
    const a = this.act; if (!a) return; a.t += dt / (a.up ? 1.0 : 1.2) / (a.sofa ? 1.12 : 1); const x = a.t; if (x >= 1) { this.act = null; return; }
    const lean = a.up ? bump(x, 0, .32, .44, .95) : bump(x, .02, .36, .52, 1), k = a.up ? soft((x - .30) / .52) : soft((x - .10) / .60), hand = a.up ? bump(x, -1, 0, .38, .62) : bump(x, .30, .50, .74, 1), low = Math.min(P.hipY, a.y), seatZ = a.up ? a.z : P.hz;
    P.hipY = a.y + (P.hipY - a.y) * k - (a.up ? -.008 * bump(x, .74, .84, .86, 1) : .016 * bump(x, .60, .72, .76, 1)); P.hz = a.z + (P.hz - a.z) * (a.up ? soft((x - .38) / .55) : soft(x / .62)); P.lean += (a.up ? .50 : .42) * (a.sofa ? 1.15 : 1) * lean; P.headPitch -= .14 * lean; P.torso = 16; P.brisk = 40;
    P.shrugL += .05 * lean; P.shrugR += .05 * lean; const n = P.hipY - low, step = .17 + seatZ; P.fast = 13; P.hurry = 1;
    if (hand > 0) for (const s of ["L", "R"]) { const q = s === "L" ? 1 : -1, h = P[SIDE[s].hand], to = a.desk ? [q * .24, .895, seatZ + .34] : [q * .17, low + .10 + n * .55, P.hz + .30]; P[SIDE[s].hand] = h.map((v, i) => v + (to[i] - v) * hand); if (hand > .4) { P[SIDE[s].pole] = [q * .8, .1, -.8]; P[SIDE[s].thumb] = [-q, .15, .3]; P[SIDE[s].at] = 0; } P[SIDE[s].curl] += (.2 - P[SIDE[s].curl]) * hand; }
    if (!P.gait && (a.up ? x < .86 : x < .66)) for (const s of ["L", "R"]) { P[SIDE[s].foot] = [s === "L" ? .13 : -.13, 0, a.up ? step : Math.min(P[SIDE[s].foot][2], step)]; P[SIDE[s].toe] = 0; }
  }

  /** Where the feet are. A foot on the floor stays exactly where it is, whatever the body does; to get anywhere it has to be lifted and put down again. */
  feet(P, dt, snap) {
    const F = this.ft ||= { L: {}, R: {} }, { x: rx, z: rz } = this.root.position, yaw = this.root.rotation.y, cs = Math.cos(yaw), sn = Math.sin(yaw), G = P.gait, free = snap || (G && !G.live);
    for (const s of ["L", "R"]) {
      const f = F[s], sg = s === "L" ? 1 : -1, d = P[SIDE[s].foot], out = sg * (P[SIDE[s].out] ?? .14), wx = rx + d[0] * cs + d[2] * sn, wz = rz - d[0] * sn + d[2] * cs, hold = () => { const x = f.ax - rx, z = f.az - rz; f.x = x * cs - z * sn; f.z = x * sn + z * cs; f.yaw = turnTo(f.ay - yaw); };
      const drop = () => { f.ax = rx + f.x * cs + f.z * sn; f.az = rz - f.x * sn + f.z * cs; f.ay = yaw + f.yaw; f.on = true; f.t = 0; };
      if (free) { f.x = d[0]; f.y = d[1]; f.z = d[2]; f.yaw = out; f.roll = G ? P[SIDE[s].toe] : f.roll === undefined || snap ? P[SIDE[s].toe] : f.roll + (P[SIDE[s].toe] - f.roll) * (1 - Math.exp(-14 * dt)); drop(); continue; }
      const roll = 1 - Math.exp(-dt * (G ? 60 : 16)); let toe = P[SIDE[s].toe];
      if (G) { // walking: what is left of the old place fades while the foot is in the air
        const g = G[s]; f.t = 0;
        if (g.on) { if (!f.on) { if (f.air) { f.x = d[0]; f.z = d[2]; f.yaw = out; } drop(); } f.air = false; hold(); f.y *= Math.exp(-30 * dt); }
        else { if (!f.air) { if (f.on) hold(); f.on = false; f.air = true; f.cx = f.x - d[0]; f.cz = f.z - d[2]; f.cy = f.y - d[1]; f.cw = turnTo(f.yaw - out); f.b0 = Math.min(.7, g.b); } const k = 1 - soft((g.b - f.b0) / (.97 - f.b0)); f.x = d[0] + f.cx * k; f.z = d[2] + f.cz * k; f.y = Math.max(0, d[1] + f.cy * k * k * k); f.yaw = out + f.cw * k; }
      } else {
        const other = F[s === "L" ? "R" : "L"]; f.air = false; if (f.on) { hold(); if (!P.sit) toe = Math.max(toe, Math.min(1.05, (P.hz - f.z - .16) * 2.4)); /* left behind: up on the ball of the foot */ f.y += (d[1] - f.y) * (1 - Math.exp(-25 * dt)); const e = Math.hypot(d[0] - f.x, d[2] - f.z), tw = Math.abs(turnTo(out - f.yaw)), need = e + tw * .16; f.need = need; if (need > (P.sit ? .06 : .045) && (other.on || other.t > .55) && (need >= (other.need || 0) || !other.on)) { f.on = false; f.t = .0001; f.x0 = f.ax; f.z0 = f.az; f.w0 = f.ay; f.y0 = f.y; f.far = Math.min(1, need * 2.2); f.dur = (.22 + .24 * f.far) * (P.hurry ? .7 : 1); } }
        else if (!f.t) { f.t = .12; f.x0 = rx + f.x * cs + f.z * sn; f.z0 = rz - f.x * sn + f.z * cs; f.w0 = yaw + f.yaw; f.y0 = f.y; f.far = .5; f.dur = .30; const k = soft(f.t); f.x0 = (f.x0 - wx * k) / (1 - k); f.z0 = (f.z0 - wz * k) / (1 - k); f.y0 = Math.max(0, f.y - .05 * Math.sin(Math.PI * .12)); }
        if (!f.on) { f.t = Math.min(1, f.t + dt / f.dur); const k = soft(f.t), x = f.x0 + (wx - f.x0) * k - rx, z = f.z0 + (wz - f.z0) * k - rz; f.x = x * cs - z * sn; f.z = x * sn + z * cs; f.yaw = turnTo(f.w0 - yaw); f.yaw += turnTo(out - f.yaw) * k; f.y = f.y0 * (1 - k) + d[1] * k + (.025 + .07 * f.far) * Math.sin(Math.PI * f.t); toe = toe * k + (.55 * bump(f.t, 0, .22, .3, .7) - .16 * bump(f.t, .6, .85, .88, 1)) * f.far; if (f.t >= 1) { drop(); f.y = d[1]; } }
      }
      f.roll += (toe - f.roll) * roll;
    }
    return F;
  }

  /**
   * One frame. `P` is a pose (poses.js); `dt` seconds. Values glide towards the pose, so every change of mind looks natural.
   * Hand and foot targets are in tiles, in the person's own space (x = their left, y up, z forward).
   */
  apply(P, dt) {
    const snap = !this.cur, k = (r) => (snap ? 1 : 1 - Math.exp(-dt * r)), C = this.cur ||= {}, W = this.vel ||= {}, S = this.sc, B = D.B, N = this.N, lift = this.look.lift;
    // a spring without overshoot: things start slowly, hurry, and come to rest (o[i] = the value, w[i] = its speed)
    let rate0 = -1, fade = 1; const glide = (o, w, i, to, r) => { if (snap || o[i] === undefined) { o[i] = to; w[i] = 0; return to; } if (r !== rate0) { rate0 = r; fade = Math.exp(-r * 2 * dt); } const q = r * 2, e = fade, x = o[i] - to, y = (w[i] + q * x) * dt; w[i] = (w[i] - q * y) * e; return o[i] = to + (x + y) * e; };
    const mixN = (n, r, d = 0) => glide(C, W, n, P[n] ?? d, r);
    const mixV = (n, r) => { const v = P[n], o = C[n] ||= [], w = W[n] ||= []; for (let i = 0; i < 3; i++) glide(o, w, i, v[i], r); return o; };
    // hands never move faster than people's do
    const reach = (n, r) => { const o = C[n], a = o && [o[0], o[1], o[2]], v = P[n], far = a && !P.gait ? Math.hypot(v[0] - a[0], v[1] - a[1], v[2] - a[2]) : 0, q = mixV(n, far > .07 ? Math.max(Math.min(r, 7.5), r * .07 / far) : r); // (a long way is not a tap)
      if (a && !snap) { const d = Math.hypot(q[0] - a[0], q[1] - a[1], q[2] - a[2]), m = (P.gait ? 2.9 : 2.3) * dt; if (d > m) { const s = m / d; for (let i = 0; i < 3; i++) { q[i] = a[i] + (q[i] - a[i]) * s; W[n][i] *= s; } } } return q; };
    const still = snap || P.still || dt >= .5; this.flow(P, dt, still); const F = this.feet(P, dt, still);
    // the hips lead, then the chest, then the head and the hands: each a little later than the one below
    const fast = P.fast || 14, tr = P.torso || 7, hips = this.bones[0], H = this.J[0], hx = mixN("hx", P.torso || 5), hz = mixN("hz", P.brisk || P.torso || 9); let hy = mixN("hipY", P.brisk ? 40 : 9);
    // never so high that a foot would leave the floor
    let sag = 0; if (!(P.gait && P.gait.knee)) for (const s of ["L", "R"]) { const f = F[s]; if (P.gait && (!P.gait[s].on || f.z < -.1)) continue; const sg = s === "L" ? 1 : -1, an = this.J[B[SIDE[s].foot]], th = this.J[B[SIDE[s].thigh]], [, , l1, l2] = this.len[SIDE[s].leg], L = (l1 + l2) * (P.gait ? .9985 : P.sit ? .995 : .9994), r = clamp(f.roll, -.4, 1), ay = an.y * Math.cos(r) + (r > 0 ? this.J[B[SIDE[s].toe]].z - an.z : .05 / S) * Math.abs(Math.sin(r)), dx = f.x - hx - th.x * S, dz = f.z + (an.z - H.z) * S - hz, d = Math.min(L * .9, Math.hypot(dx, dz) / S), top = (ay + f.y / S + Math.sqrt(L * L - d * d) + H.y - th.y) * S; if (hy - top > sag) sag = hy - top; } sag = Math.min(sag, .06); this.sag = still ? sag : (this.sag || 0) + (sag - (this.sag || 0)) * (1 - Math.exp(-(P.gait ? 26 : 14) * dt)); hy -= this.sag;
    // walking, the leg that carries sets the height of the hips: its knee bends as a real one does (gives a little as the weight comes, then almost straight)
    if (P.gait && P.gait.knee) {
      let sum = 0, all = 0; const yaw = P.hipYaw || 0; for (const s of ["L", "R"]) { const g = P.gait[s], w = g.load; if (!(w > 0)) continue; const f = F[s], an = this.J[B[SIDE[s].foot]], tj = this.J[B[SIDE[s].toe]], th = this.J[B[SIDE[s].thigh]], [, , l1, l2] = this.len[SIDE[s].leg], L2 = l1 * l1 + l2 * l2 + 2 * l1 * l2 * Math.cos(g.bend), r = clamp(f.roll, -.45, 1.05), c = Math.cos(r), n = Math.sin(r), pz = r > 0 ? tj.z - an.z : -.05 / S;
        const ay = f.y / S + an.y * c + pz * n, az = an.z + f.z / S + pz * (1 - c) + an.y * n, tz = H.z + hz / S + (th.z - H.z) * Math.cos(yaw) - th.x * Math.sin(yaw), dx = f.x / S + an.x - hx / S - th.x, d2 = Math.min(L2 * .8, dx * dx + (az - tz) ** 2); sum += w * (ay + Math.sqrt(L2 - d2) + H.y - th.y) * S; all += w; }
      if (all > 0) { const to = sum / all - hy, k = still ? 1 : 1 - Math.exp(-40 * dt); this.ride = (this.ride || 0) + (clamp(to, -.14, .08) - (this.ride || 0)) * k; hy += this.ride; }
    } else this.ride = 0;
    const stand = Math.max(0, Math.min(1, (hy / S - H.y + .12) / .1));
    hips.position.set(hx / S, hy / S + lift * stand, H.z + hz / S);
    const R = (n, x, y, z) => this.bone(n).quaternion.setFromEuler(eu.set(x, y, z, "YXZ"));
    R("hips", mixN("hipPitch", 9), mixN("hipYaw", P.torso || 6), mixN("hipRoll", P.torso || 5)); const lean = mixN("lean", tr), tw = mixN("twist", P.torso || 5.5), side = mixN("side", P.torso || 4.5);
    R("spine", lean * .55, tw * .5, side * .5); R("chest", lean * .45 + mixN("breath", 20), tw * .5, side * .5);
    // somebody to look at: the eyes are there first, the head follows, and does not go all the way
    const at = P.look; if (at) { const y = Math.max(-1.15, Math.min(1.15, at[0])), x = Math.max(-.6, Math.min(.6, at[1])); P.headYaw = P.headYaw * .3 + (y - (P.hipYaw || 0) - (P.twist || 0)) * .78; P.headPitch = P.headPitch * .5 + x * .7 - .02; }
    const wy = P.headYaw, wp = P.headPitch, hp = mixN("headPitch", P.brisk ? 14 : 7), hyaw = mixN("headYaw", P.brisk ? 12 : at ? 5.5 : 6), hr = mixN("headRoll", P.brisk ? 14 : 4.5); R("neck", hp * .35 - lean * .15 - .11, hyaw * .35, hr * .4); R("head", hp * .65 - lean * .25 + .11, hyaw * .65, hr * .6);
    // the face
    const f = P.face || { blink: P.lid || 0, jaw: (P.mouth || 0) * .8, smile: .15 + (P.smile || 0) * .8, up: Math.max(0, P.brow || 0) * .6 }, E = C.face ||= {}, V = W.face ||= {};
    if (at) { f.gx = at[0] - (C.hipYaw + tw + hyaw) + (f.gx || 0) * .12; f.gy = at[1] - hp + (f.gy || 0) * .12; }
    else if (!still) { f.gx = (f.gx || 0) + (wy - hyaw) * .85; f.gy = (f.gy || 0) + (wp - hp) * .5; } // the eyes are there before the head, and swing back as it arrives
    if (!still) { const gy = at ? at[0] : wy + (f.gx - (wy - hyaw) * .85); if (Math.abs(gy - (this.gaze ?? gy)) > .34 && !(this.shut > 0)) this.shut = .2; this.gaze = gy; if (this.shut > 0) { this.shut -= dt; f.blink = Math.max(f.blink || 0, bump(.2 - this.shut, 0, .05, .08, .2) * .9); } } // a far glance comes with a blink
    f.gx = Math.max(-.42, Math.min(.42, f.gx || 0)); f.gy = Math.max(-.22, Math.min(.16, f.gy || 0)); f.lidd = (f.lidd || 0) + Math.max(0, f.gy) * 2.8; f.wide = (f.wide || 0) + Math.max(0, -f.gy) * .9;
    for (const u of UN) glide(E, V, u, u === "gx" || u === "gy" ? f[u] : Math.max(0, Math.min(1, f[u] || 0)), FACE_RATE[u] || 6);
    const lids = Math.min(1, E.blink), open = E.jaw > .03 || E.low > .12 || E.ee > .3 || E.fun > .2;
    for (let i = 0; i < UN.length; i++) { const u = UN[i]; FACE[i] = u === "squint" || u === "wide" || u === "lidd" ? E[u] * (1 - lids) : u === "blink" ? E[u] * .96 : u === "smile" ? Math.max(0, E[u] - .30) * .95 : u === "inner" ? E[u] + (this.look.sex === "f" ? .5 : .3) * (1 - Math.min(1, (E.down || 0) * 2)) : E[u]; } // (the portraits look a little stern without that)
    for (const m of this.meshes) { const g = m.morphTargetInfluences; if (g) for (let i = 0; i < UN.length; i++) g[i] = FACE[i]; if (m.inside) m.visible = open && this.look.ready; }
    // legs, then arms: two bones and a target
    const J = this.J, along = (n, p, q, op, oq) => { const b = this.bone(n); op.copy(b.position).applyQuaternion(q).add(p); return oq.copy(q).multiply(b.quaternion); };
    const solve = (up, lo, [, , a, b, i1, i2], pp, pq, target, poleV) => {
      par.copy(pq); pos.copy(this.bone(up).position).applyQuaternion(par).add(pp);
      tgt.copy(target).sub(pos); let d = tgt.length(); const max = (a + b) * (P.gait || P.sit ? .9985 : .9996), min = Math.abs(a - b) + .02; if (d > max) d = max; if (d < min) d = min;
      tgt.normalize(); const ca = Math.max(-1, Math.min(1, (a * a + d * d - b * b) / (2 * a * d))), sa = Math.sqrt(1 - ca * ca);
      pole.copy(poleV).addScaledVector(tgt, -poleV.dot(tgt)).normalize(); d1.copy(tgt).multiplyScalar(ca).addScaledVector(pole, sa); d2.copy(tgt).multiplyScalar(d).addScaledVector(d1, -a).normalize();
      facing(w1, d1, pole).multiply(i1); facing(w2, d2, pole).multiply(i2);
      this.bone(up).quaternion.copy(par.invert()).multiply(w1); this.bone(lo).quaternion.copy(q2.copy(w1).invert()).multiply(w2); return w2;
    };
    hipsQ.copy(hips.quaternion); const hipsP = hips.position; along("spine", hipsP, hipsQ, v1, q1); along("chest", v1, q1, chestP, chestQ);
    // hands at the face go where the face goes
    along("neck", chestP, chestQ, v1, q1); along("head", v1, q1, v2, q2); const hj = J[B.head], fx = v2.x * S, fy = (v2.y - lift * stand - hj.y - hy / S + H.y) * S, fz = (v2.z - hj.z) * S - hz, nose = [(v2.x + 0) * S, (v2.y + (this.N.lidL.y - hj.y) * .7) * S, (v2.z + .02) * S];
    for (const s of ["L", "R"]) {
      const sg = s === "L" ? 1 : -1, f = F[s], roll0 = clamp(f.roll, -.45, 1.05), an = J[B[SIDE[s].foot]], tj = J[B[SIDE[s].toe]], py = -an.y, pz = roll0 > 0 ? tj.z - an.z : -.05 / S, c = Math.cos(roll0), sn = Math.sin(roll0), uy = py - (py * c - pz * sn), uz = pz - (py * sn + pz * c); // the foot rolls about its heel or its ball, whichever is on the floor
      const wl = solve(SIDE[s].thigh, SIDE[s].shin, this.len[SIDE[s].leg], hipsP, hipsQ, aim.set(f.x / S + Math.sin(f.yaw) * uz, f.y / S + an.y + lift + uy, an.z + f.z / S + Math.cos(f.yaw) * uz), poleIn.set(sg * mixN(SIDE[s].knee, 9, .12) + Math.sin(f.yaw) * .5, 0, 1)); footW.setFromEuler(eu.set(roll0, f.yaw, 0, "YXZ"));
      { const l = v1.copy(this.len[SIDE[s].leg][1]).applyQuaternion(wl), back = Math.atan2(-l.z, -l.y), more = Math.max(0, back - .12) * .10; this.hems[s === "L" ? 0 : 1].quaternion.copy(this.bone(SIDE[s].shin).quaternion).multiply(q1.copy(wl).invert()).multiply(q2.setFromAxisAngle(v2.set(1, 0, 0), -more)).multiply(wl); }
      this.bone(SIDE[s].foot).quaternion.copy(wl.invert()).multiply(footW); this.bone(SIDE[s].toe).quaternion.setFromEuler(eu.set(-Math.max(0, roll0) * (1 - .75 * Math.min(1, f.y / .04)), 0, 0));
      const cl = this.bone(SIDE[s].clav), hv = reach(SIDE[s].hand, P[SIDE[s].rate] || fast), sp = W[SIDE[s].hand], near = mixN(SIDE[s].at, 9), h = [hv[0] + fx * near, hv[1] + fy * near, hv[2] + fz * near];
      if (!still) { // not through the desk, the chest or the face
        if (P.desk || (this.act && this.act.desk)) { const z = h[2] - .36; if (z > 0) h[1] = Math.max(h[1], .862 * soft(z / .10) + Math.min(h[1], .862) * (1 - soft(z / .10)) + (P.desk ? Math.min(.05, Math.max(0, Math.hypot(sp[0], sp[2]) - .25) * .055) : 0)); }
        const up = h[1] - hy; if (up > .10 && up < (J[B[SIDE[s].arm]].y - H.y) * S - .02) { const cx = hx - up * (C.hipRoll + side), cz = hz + up * lean * .8, a = (h[0] - cx) / .19, b = (h[2] - cz) / .135, q = a * a + b * b; if (q < 1 && q > 1e-4) { const k = 1 / Math.sqrt(q) - 1, e = Math.min(1, (up - .10) / .06); h[0] += (h[0] - cx) * k * e; h[2] += (h[2] - cz) * k * e; } }
        const a = h[0] - nose[0], b = h[1] - nose[1], c = h[2] - nose[2], q = Math.hypot(a, b, c); if (q < .125 && q > .001) { const k = .125 / q - 1; h[0] += a * k; h[1] += b * k; h[2] += c * k; }
      }
      const pl = mixV(SIDE[s].pole, 9), wr = mixV(SIDE[s].wrist, 12), sh = this.J[B[SIDE[s].arm]], raise = Math.max(0, Math.min(1, (h[1] / S - (hy / S - H.y) - sh.y + .05) / .45)); cl.quaternion.setFromEuler(eu.set(0, 0, sg * (mixN(SIDE[s].shrug, 10) + raise * .42)));
      along(SIDE[s].clav, chestP, chestQ, v1, q1); const w = solve(SIDE[s].arm, SIDE[s].fore, this.len[SIDE[s].arm], v1, q1, aim.set(h[0] / S, h[1] / S, h[2] / S), poleIn.set(pl[0], pl[1], pl[2]));
      // the palm: turned about the forearm (half of it in the forearm itself) so the thumb points where the pose wants it; then the wrist bends
      // P.aim = [the fingers' direction, the palm's direction]: the hand as a whole, whatever the forearm does
      const A = P[SIDE[s].aim], own = mixN(SIDE[s].own, 9, A ? 1 : 0), aimQ = this.hands[s].aim ||= new T.Quaternion(); if (A) { const o = C[SIDE[s].aim] ||= [], y = W[SIDE[s].aim] ||= [], fresh = !(own > .02); for (let i = 0; i < 6; i++) { if (fresh) o[i] = undefined; glide(o, y, i, A[i], P.aimRate || 9); } }
      if (own > .001) { const o = C[SIDE[s].aim]; facing(aimQ, tA.set(o[0], o[1], o[2]), tB.set(o[3], o[4], o[5])).multiply(this.hands[s].inv); }
      const fa = this.palm[s], dir = aim.copy(fa.axis).applyQuaternion(w).normalize(), th = v1.copy(fa.thumb).applyQuaternion(w); th.addScaledVector(dir, -th.dot(dir)).normalize();
      const want = own > .5 ? v2.copy(fa.thumb).applyQuaternion(aimQ) : P[SIDE[s].thumb] ? v2.set(...P[SIDE[s].thumb]) : dir.y < -.7 ? v2.set(-sg * .3, 0, 1) : dir.y > .6 ? v2.set(-sg, 0, .3) : v2.set(-sg * .35, 1, 0); want.addScaledVector(dir, -want.dot(dir)); let roll = 0; if (want.lengthSq() > .001) { want.normalize(); roll = Math.atan2(v3.crossVectors(th, want).dot(dir), th.dot(want)); } roll = Math.max(-1.9, Math.min(1.9, roll)); const key = SIDE[s].roll; { const was = C[key] ?? roll, d = (roll - was) * k(8), m = snap ? 9 : 7 * dt; C[key] = was + Math.max(-m, Math.min(m, d)); } roll = C[key];
      this.bone(SIDE[s].twist).quaternion.setFromAxisAngle(fa.axis, roll * .6);
      const hq = this.bone(SIDE[s].hand).quaternion.setFromAxisAngle(fa.axis, roll * .4), hd = this.hands[s], cur = mixN(SIDE[s].curl, P.finger || 12, .15); hq.multiply(q1.setFromAxisAngle(this.curl[s], (still ? 0 : clamp(sp[1] * .28, -.35, .35)) - wr[0])); // (the hand trails behind the wrist)
      if (wr[2]) hq.multiply(q1.setFromAxisAngle(v1.crossVectors(this.curl[s], fa.axis).normalize(), wr[2]));
      if (own > .001) { q1.setFromAxisAngle(hd.ax, (still ? 0 : clamp(sp[1] * .16, -.2, .2)) - wr[0]); q5.copy(w).multiply(this.bone(SIDE[s].twist).quaternion).invert().multiply(aimQ).multiply(q1); hq.slerp(q5, own); }
      { // a hand turns quickly, but never in no time
        q5.copy(w).multiply(this.bone(SIDE[s].twist).quaternion); q4.copy(q5).multiply(hq); const was = hd.was; if (!was || still) hd.was = q4.clone(); else { const c = Math.min(1, Math.abs(was.dot(q4))), m = 7.5 * dt; if (c < Math.cos(m / 2)) { was.slerp(q4, m / (2 * Math.acos(c))); hq.copy(q5.invert()).multiply(was); } else was.copy(q4); }
      }
      this.fingers(s, hd, P[SIDE[s].digits] || relaxed(cur, digits), glide, P.finger || 12);
    }
    this.hold(P.hold, P);
  }
  /** The fingers and the thumb of a hand; nothing is worked out for a hand that keeps still. */
  fingers(s, H, to, glide, rate) {
    const o = H.o ||= [], y = H.y ||= []; let far = 0; for (let i = 0; i < 11; i++) { const was = o[i], d = Math.abs(glide(o, y, i, to[i], rate) - was); if (!(d <= far)) far = was === undefined ? 9 : d; }
    H.due = (H.due || 0) + far; if (H.due < .004) return; H.due = 0; const F = H.bones ||= ["f1", "g1", "f2", "g2", "f3", "g3", "f4", "g4", "th", "tp"].map((n) => this.bone(n + s));
    for (let i = 0; i < 4; i++) { const f = H.f[i], q = F[i * 2].quaternion; q.setFromAxisAngle(H.palm, H.turn * -(1.5 - i) * o[8]).multiply(q4.setFromAxisAngle(H.ax, o[i * 2] - f.b)).multiply(f.q0); F[i * 2 + 1].quaternion.setFromAxisAngle(f.hinge, o[i * 2 + 1] - f.c); }
    const t = o[9], a = t < 0 ? H.dirs[1] : H.dirs[1], b = t < 0 ? H.dirs[0] : H.dirs[2], k = Math.abs(t); tA.copy(a).multiplyScalar(1 - k).addScaledVector(b, k).normalize(); F[8].quaternion.setFromUnitVectors(H.th, tA); F[9].quaternion.setFromAxisAngle(H.bend, o[10]);
  }
  /** Things in the hands: mug, book, phone, paper ... kept until something else is held. */
  hold(what, P) {
    if (this.held && this.held !== what && this.props[this.held]) this.props[this.held].visible = false; this.held = what || null; if (!what) return;
    let o = this.props[what]; if (!o) { const k = new Kit(); PROPS3[what.split(":")[0]](k, what.split(":")[1]); o = this.props[what] = k.finish(); this.root.add(o); } o.visible = true;
    const p = P.holdAt, knuckles = (s, v) => { const h = this.bone(SIDE[s].hand); h.updateWorldMatrix(true, false); return this.root.worldToLocal(v.copy(this.hands[s].kn).applyMatrix4(h.matrixWorld)); };
    if (P.holdIn) { // lies in the hand: [along the fingers, to the thumb, out of the palm] from the knuckles, and turned with it (its y to the thumb, its x out of the palm)
      const s = P.holdBy, H = this.hands[s], a = P.holdIn, S = this.sc, h = this.bone(SIDE[s].hand); knuckles(s, v1); q1.setFromRotationMatrix(mA.extractRotation(h.matrixWorld)); q2.setFromRotationMatrix(mB.extractRotation(this.root.matrixWorld)).invert(); q1.premultiply(q2);
      tA.set(0, 0, 0).addScaledVector(H.fwd, a[0]).addScaledVector(H.side, a[1]).addScaledVector(H.palm, a[2]).applyQuaternion(q1); o.position.copy(v1).add(tA);
      if (P.holdUp) o.quaternion.setFromEuler(eu.set(p[3] || 0, p[4] || 0, p[5] || 0, "YXZ")); else { v2.copy(H.palm); v1.copy(H.side); tB.crossVectors(v2, v1); o.quaternion.copy(q1).multiply(q3.setFromRotationMatrix(mA.makeBasis(v2, v1, tB))).multiply(q3.setFromEuler(eu.set(p[3] || 0, p[4] || 0, p[5] || 0, "YXZ"))); } return;
    }
    const L = knuckles("L", v1), l = [L.x, L.y, L.z], Rr = knuckles("R", v2), r = [Rr.x, Rr.y, Rr.z], m = P.holdBy === "L" ? l : P.holdBy === "R" ? r : [(l[0] + r[0]) / 2, (l[1] + r[1]) / 2, (l[2] + r[2]) / 2]; // p = [x, y, z, rx, ry, rz] from the middle of the hands / a hand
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
