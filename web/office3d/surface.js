// The one material of the 3D office. Every solid thing (furniture, walls, people) is a mesh whose vertices carry their own colour and surface:
//   color  linear rgb        aSurf  (roughness, metalness, glow, kind)        uv  metres along / across the piece (for the grain)
// `kind` picks a procedural texture in the shader (wood grain, cloth weave, hair strands ...), so a whole piece of furniture or a whole person is one
// draw call and nothing has to be downloaded.
import * as T from "../vendor/three.js";

export const KIND = { plain: 0, wood: 1, cloth: 2, hair: 3, skin: 4, leather: 5, leaf: 6, stone: 7, straw: 8, brushed: 9, paint: 10, plastic: 11, marble: 12, card: 13, fabric: 14, velvet: 15, plaster: 16 };
// roughness, metalness, glow, kind
export const FINISH = {
  matte: [0.86, 0, 0, KIND.plain], satin: [0.5, 0, 0, KIND.plain], gloss: [0.2, 0, 0, KIND.plain], paper: [0.95, 0, 0, KIND.plain],
  wood: [0.52, 0, 0, KIND.wood], lacquer: [0.24, 0, 0, KIND.wood], rawwood: [0.86, 0, 0, KIND.wood], // oiled, varnished, bare
  cloth: [0.95, 0, 0, KIND.cloth], fabric: [0.96, 0, 0, KIND.fabric], velvet: [0.88, 0, 0, KIND.velvet], // plain weave, coarse upholstery, pile
  leather: [0.46, 0, 0, KIND.leather], skin: [0.55, 0, 0, KIND.skin], hair: [0.5, 0, 0, KIND.hair],
  metal: [0.36, 0.9, 0, KIND.plain], chrome: [0.1, 1, 0, KIND.plain], brass: [0.26, 0.95, 0, KIND.plain], brushed: [0.36, 0.92, 0, KIND.brushed], copper: [0.3, 0.95, 0, KIND.brushed],
  paint: [0.55, 0, 0, KIND.paint], enamel: [0.22, 0, 0, KIND.paint], // powder coated metal, smooth lacquered sheet metal
  plastic: [0.55, 0, 0, KIND.plastic], ceramic: [0.14, 0, 0, KIND.plain], marble: [0.16, 0, 0, KIND.marble], card: [0.92, 0, 0, KIND.card], plaster: [0.95, 0, 0, KIND.plaster],
  leaf: [0.6, 0, 0, KIND.leaf], stone: [0.88, 0, 0, KIND.stone], straw: [0.95, 0, 0, KIND.straw],
  glow: [0.6, 0, 1.6, KIND.plain], softglow: [0.7, 0, 0.7, KIND.plain], screen: [0.25, 0, 0.9, KIND.plain],
};
export const glow = { value: 1 }; // multiplies everything that shines by itself (0 while the power is out)

const HEAD_V = `
attribute vec4 aSurf; varying vec4 vSurf; varying vec2 vKUv; varying vec3 vObj;`;
const HEAD_F = `
varying vec4 vSurf; varying vec2 vKUv; varying vec3 vObj; uniform float uGlow; float kSheen, kRough, kH;
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
float fbm(vec2 p){ return vn(p)*.55 + vn(p*2.1+7.)*.28 + vn(p*4.3+13.)*.17; }`;
const COLOR_F = `
{
  float kind = floor(vSurf.w + .5); vec2 g = vKUv; vec3 c = diffuseColor.rgb; kSheen = 0.; kRough = 0.; kH = 0.; // kH: height of the surface in tiles, turned into light and shade below
  float far = clamp(length(fwidth(g)) * 60., 0., 1.);          // fine patterns fade out before they start to shimmer
  float near = 1. - clamp(length(fwidth(g)) * 130., 0., 1.);
  if (kind == 1.) {                                            // wood: cathedral grain, growth rings, fine pores along the board
    float bend = fbm(vec2(g.x * .55, g.y * 2.4)) * 2.6 + fbm(vec2(g.x * 1.7, g.y * 9.)) * .5, ring = fract((g.y * 5.5 + bend) * 1.35), r = smoothstep(0., .72, ring) * (1. - smoothstep(.80, 1., ring));
    float fy = fwidth(g.y), fib = mix(.5, vn(vec2(g.x * 5., g.y * 120.)), 1. - smoothstep(.25, .7, fy * 120.)), pore = smoothstep(.60, .86, vn(vec2(g.x * 16. + vn(g * vec2(3., 41.)) * 5., g.y * 270. + g.x * 9.))) * (1. - smoothstep(.2, .55, fy * 270.));
    c *= mix(1.07, .80, r * .8) * mix(.92, 1.07, fib) * mix(.94, 1.06, fbm(g * 1.3 + 3.)); c = mix(c, c * vec3(.62, .54, .48), pore * .55);
    kRough = r * .07 + pore * .16 - fib * .05; kH = (-pore * .0007 - r * .00025 + fib * .00015) * near;
  } else if (kind == 2.) {                                     // cloth: weave and soft folds of tone
    float k = 1. - clamp(length(fwidth(g)) * 260., 0., 1.), a = sin(g.x * 900.) * sin(g.y * 900.);
    c *= (1. + .10 * a * k) * mix(.93, 1.06, fbm(g * 9.)); kSheen = .22; kH = a * .0004 * k + fbm(g * 7.) * .003;
  } else if (kind == 14.) {                                    // upholstery: thick yarns over and under, mottled
    vec2 q = g * 62., i = floor(q), f = fract(q) - .5; float o = mod(i.x + i.y, 2.), k = 1. - clamp(length(fwidth(q)) * 1.3, 0., 1.), h = o > .5 ? (1. - 3.2 * f.y * f.y) * (1. - 1.2 * f.x * f.x) : (1. - 3.2 * f.x * f.x) * (1. - 1.2 * f.y * f.y);
    c *= mix(1., mix(.66, 1.12, clamp(h, 0., 1.)), k) * mix(.86, 1.12, mix(.5, h21(i), k)) * mix(.93, 1.06, fbm(g * 6.)); kSheen = .30; kH = h * .0022 * k + fbm(g * 6.) * .004;
  } else if (kind == 15.) {                                    // velvet: brushed pile, light at the rim
    float s = fbm(g * vec2(7., 5.)); c *= mix(.74, 1.14, s); kSheen = .85; kH = s * .003 + vn(g * 420.) * .0003 * near;
  } else if (kind == 9.) {                                     // brushed metal: hairlines along the piece
    float s = mix(vn(vec2(g.x * 3., g.y * 40.)), vn(vec2(g.x * 7., g.y * 520.)), 1. - clamp(length(fwidth(g)) * 420., 0., 1.)); c *= mix(.92, 1.05, s); kRough = (s - .5) * .18 + (fbm(g * 3.) - .5) * .12;
  } else if (kind == 10.) {                                    // paint: faint orange peel, a little uneven gloss
    c *= mix(.965, 1.025, fbm(g * 4.)); kRough = (fbm(g * 8.) - .5) * .14; kH = vn(g * 150.) * .00035 * near;
  } else if (kind == 11.) {                                    // moulded plastic: fine grain
    c *= mix(.96, 1.03, fbm(g * 5.)); kH = vn(g * 330.) * .0005 * near; kRough = (vn(g * 330.) - .5) * .12 * near;
  } else if (kind == 12.) {                                    // marble: veins that wander and split
    float v = abs(fbm(g * 2.6 + fbm(g * 6.) * 1.5) - .5), w = abs(fbm(g * 7.3 + 9. + fbm(g * 3.)) - .5); c *= mix(.96, 1.02, fbm(g * 1.7)); c = mix(c, c * vec3(.50, .51, .54), (1. - smoothstep(0., .035, v)) * .55 + (1. - smoothstep(0., .014, w)) * .3);
  } else if (kind == 13.) {                                    // cardboard: flutes showing through, fibres
    float s = sin(g.y * 330.) * (1. - clamp(length(fwidth(g)) * 110., 0., 1.)); c *= (1. + s * .025) * mix(.92, 1.05, fbm(g * vec2(9., 30.))); kH = s * .0002;
  } else if (kind == 16.) {                                    // plaster and painted walls
    c *= mix(.965, 1.02, fbm(g * 2.2)); kH = (vn(g * 60.) + vn(g * 140.) * .5) * .0007 * near;
  } else if (kind == 3.) {                                     // hair: strands along the lock
    float s = vn(vec2(g.x * 420., g.y * 9.)); c *= mix(.72, 1.22, s); kSheen = .18;
  } else if (kind == 4.) {                                     // skin: a little unevenness and a warm rim
    c *= mix(.965, 1.035, fbm(vObj.xy * 38.)); kSheen = .32;
  } else if (kind == 5.) {                                     // leather: pebbled skin, worn a little lighter and smoother in places
    vec2 q = g * 95. + fbm(g * 30.) * 1.6, i = floor(q), f = fract(q); float d = 9.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 n = vec2(float(x), float(y)), o = vec2(h21(i + n), h21(i + n + 19.7)); vec2 r = n + o - f; d = min(d, dot(r, r)); }
    float worn = fbm(g * 3.1), cell = smoothstep(.75, .1, d); c *= mix(1., mix(.80, 1.05, cell), near) * mix(.88, 1.10, worn); kRough = (.5 - worn) * .22 + (1. - cell) * .12 * near; kH = cell * .0011 * near + fbm(g * 8.) * .002;
  } else if (kind == 6.) {
    c *= mix(.78, 1.16, fbm(vObj.xz * 14. + vObj.y * 9.)); kSheen = .2;
  } else if (kind == 7.) {
    c *= mix(.80, 1.10, fbm(g * 5.) * .7 + vn(g * 60.) * .3 * (1. - far)); kH = fbm(g * 24.) * .004 * near;
  } else if (kind == 8.) {
    c *= mix(.62, 1.22, vn(vec2(g.x * 22., g.y * 240.)) * .6 + vn(vec2(g.x * 9., g.y * 60.)) * .4);
  }
  diffuseColor.rgb = c;
}`;
const RIM_F = `
#include <emissivemap_fragment>
totalEmissiveRadiance += diffuseColor.rgb * vSurf.z * uGlow;`;
const OUT_F = `
{ float f = pow(1. - clamp(abs(dot(normal, normalize(vViewPosition))), 0., 1.), 3.); outgoingLight += diffuseColor.rgb * f * kSheen * (reflectedLight.indirectDiffuse + reflectedLight.directDiffuse) / max(diffuseColor.rgb, vec3(.05)); }
#include <opaque_fragment>`;

// the height above, as a slope of the surface (Mikkelsen's bump mapping without a texture)
const BUMP_F = `
#include <normal_fragment_maps>
{ vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), r1 = cross(py, normal), r2 = cross(normal, px); float det = dot(px, r1), hx = dFdx(kH), hy = dFdy(kH); vec3 gr = sign(det) * (hx * r1 + hy * r2); normal = normalize(mix(normal, normalize(abs(det) * normal - gr + 1e-9 * normal), .85)); }`;

function patch(mat) {
  mat.onBeforeCompile = (s) => {
    s.uniforms.uGlow = glow;
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>" + HEAD_V).replace("#include <begin_vertex>", "#include <begin_vertex>\n vSurf = aSurf; vKUv = uv; vObj = position;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>" + HEAD_F)
      .replace("#include <color_fragment>", "#include <color_fragment>" + COLOR_F)
      .replace("#include <roughnessmap_fragment>", "float roughnessFactor = clamp(vSurf.x + kRough, .04, 1.);").replace("#include <metalnessmap_fragment>", "float metalnessFactor = vSurf.y;")
      .replace("#include <normal_fragment_maps>", BUMP_F).replace("#include <emissivemap_fragment>", RIM_F).replace("#include <opaque_fragment>", OUT_F);
  };
  mat.customProgramCacheKey = () => "po-surface-2";
  return mat;
}
export const newSolid = (o = {}) => patch(new T.MeshStandardMaterial({ vertexColors: true, ...o }));
export const solid = newSolid();
export const solidTwo = newSolid({ side: T.DoubleSide });
export const glass = new T.MeshStandardMaterial({ vertexColors: true, transparent: true, opacity: 0.11, roughness: 0.08, metalness: 0.1, depthWrite: false, side: T.DoubleSide });

const tmp = new T.Color();
const cache = new Map();
/** "#rrggbb" / "rgb(..)" -> linear [r, g, b] */
export function rgb(c) {
  let v = cache.get(c);
  if (!v) { try { tmp.set(c || "#888888"); } catch { tmp.set("#888888"); } v = [tmp.r, tmp.g, tmp.b]; if (cache.size > 2000) cache.clear(); cache.set(c, v); }
  return v;
}
/** Lighter (k > 0) or darker (k < 0) version of a colour, as hex. */
export function tone(c, k) {
  tmp.set(c); const h = {}; tmp.getHSL(h, T.SRGBColorSpace);
  tmp.setHSL(h.h, h.s, Math.max(0, Math.min(1, h.l + k)), T.SRGBColorSpace);
  return "#" + tmp.getHexString(T.SRGBColorSpace);
}
