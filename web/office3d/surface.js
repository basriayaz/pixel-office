// The one material of the 3D office. Every solid thing (furniture, walls, people) is a mesh whose vertices carry their own colour and surface:
//   color  linear rgb        aSurf  (roughness, metalness, glow, kind)        uv  metres along / across the piece (for the grain)
// `kind` picks a procedural texture in the shader (wood grain, cloth weave, hair strands ...), so a whole piece of furniture or a whole person is one
// draw call and nothing has to be downloaded.
import * as T from "../vendor/three.js";

export const KIND = { plain: 0, wood: 1, cloth: 2, hair: 3, skin: 4, leather: 5, leaf: 6, stone: 7, straw: 8 };
// roughness, metalness, glow, kind
export const FINISH = {
  matte: [0.86, 0, 0, KIND.plain], satin: [0.5, 0, 0, KIND.plain], gloss: [0.2, 0, 0, KIND.plain], paper: [0.95, 0, 0, KIND.plain],
  wood: [0.58, 0, 0, KIND.wood], cloth: [0.95, 0, 0, KIND.cloth], leather: [0.42, 0, 0, KIND.leather], skin: [0.55, 0, 0, KIND.skin], hair: [0.5, 0, 0, KIND.hair],
  metal: [0.34, 0.9, 0, KIND.plain], chrome: [0.14, 1, 0, KIND.plain], brass: [0.28, 0.95, 0, KIND.plain], leaf: [0.6, 0, 0, KIND.leaf], stone: [0.88, 0, 0, KIND.stone], straw: [0.95, 0, 0, KIND.straw],
  glow: [0.6, 0, 1.6, KIND.plain], softglow: [0.7, 0, 0.7, KIND.plain], screen: [0.25, 0, 0.9, KIND.plain],
};
export const glow = { value: 1 }; // multiplies everything that shines by itself (0 while the power is out)

const HEAD_V = `
attribute vec4 aSurf; varying vec4 vSurf; varying vec2 vKUv; varying vec3 vObj;`;
const HEAD_F = `
varying vec4 vSurf; varying vec2 vKUv; varying vec3 vObj; uniform float uGlow; float kSheen;
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
float fbm(vec2 p){ return vn(p)*.55 + vn(p*2.1+7.)*.28 + vn(p*4.3+13.)*.17; }`;
const COLOR_F = `
{
  float kind = floor(vSurf.w + .5); vec2 g = vKUv; vec3 c = diffuseColor.rgb; kSheen = 0.;
  float far = clamp(length(fwidth(g)) * 60., 0., 1.);          // fine patterns fade out before they start to shimmer
  if (kind == 1.) {                                            // wood: long wavy grain and fine pores
    float w = fbm(vec2(g.x * .9, g.y * 9.)) * 3.2 + g.y * 11.; float r = .5 + .5 * sin(w * 6.283);
    float pore = vn(vec2(g.x * 14., g.y * 190.));
    c *= mix(.80, 1.08, r * .6 + fbm(vec2(g.x * 2., g.y * 30.)) * .5) * mix(1., .9 + .14 * pore, 1. - far);
  } else if (kind == 2.) {                                     // cloth: weave and soft folds of tone
    float a = sin(g.x * 900.) * sin(g.y * 900.);
    c *= (1. + .10 * a * (1. - clamp(length(fwidth(g)) * 260., 0., 1.))) * mix(.93, 1.06, fbm(g * 9.)); kSheen = .22;
  } else if (kind == 3.) {                                     // hair: strands along the lock
    float s = vn(vec2(g.x * 420., g.y * 9.)); c *= mix(.72, 1.22, s); kSheen = .18;
  } else if (kind == 4.) {                                     // skin: a little unevenness and a warm rim
    c *= mix(.965, 1.035, fbm(vObj.xy * 38.)); kSheen = .32;
  } else if (kind == 5.) {
    c *= mix(.86, 1.06, vn(g * 150.) * (1. - far) * .4 + fbm(g * 7.) * .6);
  } else if (kind == 6.) {
    c *= mix(.78, 1.16, fbm(vObj.xz * 14. + vObj.y * 9.)); kSheen = .2;
  } else if (kind == 7.) {
    c *= mix(.80, 1.10, fbm(g * 5.) * .7 + vn(g * 60.) * .3 * (1. - far));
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

function patch(mat) {
  mat.onBeforeCompile = (s) => {
    s.uniforms.uGlow = glow;
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>" + HEAD_V).replace("#include <begin_vertex>", "#include <begin_vertex>\n vSurf = aSurf; vKUv = uv; vObj = position;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>" + HEAD_F)
      .replace("#include <color_fragment>", "#include <color_fragment>" + COLOR_F)
      .replace("#include <roughnessmap_fragment>", "float roughnessFactor = vSurf.x;").replace("#include <metalnessmap_fragment>", "float metalnessFactor = vSurf.y;")
      .replace("#include <emissivemap_fragment>", RIM_F).replace("#include <opaque_fragment>", OUT_F);
  };
  mat.customProgramCacheKey = () => "po-surface";
  return mat;
}
export const newSolid = (o = {}) => patch(new T.MeshStandardMaterial({ vertexColors: true, ...o }));
export const solid = newSolid();
export const solidTwo = newSolid({ side: T.DoubleSide });
export const glass = new T.MeshStandardMaterial({ vertexColors: true, transparent: true, opacity: 0.13, roughness: 0.08, metalness: 0.1, depthWrite: false, side: T.DoubleSide });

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
