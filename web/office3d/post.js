// The last step of a frame: the soft shade in corners, under desks and between people (ambient occlusion), worked out from the depth of the picture.
// The office is drawn into a texture first; a half-size pass measures how closed in every spot is; the final pass puts both together on the canvas.
import * as T from "../vendor/three.js";

const VERT = "varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }";
const AO = `
varying vec2 vUv; uniform sampler2D tDepth; uniform mat4 uInv, uProj; uniform vec2 uPx; uniform float uNear, uFar;
vec3 at(vec2 uv){ float d = texture2D(tDepth, uv).x; vec4 p = uInv * vec4(uv * 2. - 1., d * 2. - 1., 1.); return p.xyz / p.w; }
vec2 pack(float v){ v = clamp(v, 0., .9999) * 255.; return vec2(floor(v) / 255., fract(v)); }
void main(){
  float d0 = texture2D(tDepth, vUv).x; if (d0 >= 1.) { gl_FragColor = vec4(1., 1., 1., 1.); return; }
  vec3 p = at(vUv), r = at(vUv + vec2(uPx.x, 0.)), l = at(vUv - vec2(uPx.x, 0.)), u = at(vUv + vec2(0., uPx.y)), b = at(vUv - vec2(0., uPx.y));
  vec3 dx = abs(r.z - p.z) < abs(p.z - l.z) ? r - p : p - l, dy = abs(u.z - p.z) < abs(p.z - b.z) ? u - p : p - b, n = normalize(cross(dx, dy));
  float a0 = 6.2832 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))), occ = 0., R = .55;
  for (int i = 0; i < 14; i++) {
    float k = (float(i) + .5) / 14., a = a0 + float(i) * 2.39996, rad = R * mix(.06, 1., k * k);
    vec2 o = vec2(cos(a), sin(a)) * rad * vec2(uProj[0][0], uProj[1][1]) * .5 / max(-p.z, .1);
    vec3 v = at(vUv + o) - p; float len = length(v); occ += max(0., dot(n, v) / (len + 1e-4) - .17) * smoothstep(R * 1.6, R * .3, len);
  }
  float ao = pow(clamp(1. - occ / 14. * 2.1, 0., 1.), 1.25); gl_FragColor = vec4(ao, pack((-p.z - uNear) / (uFar - uNear)), 1.);
}`;
const OUT = `
varying vec2 vUv; uniform sampler2D tColor, tAo; uniform vec2 uAo; uniform float uK;
float dep(vec4 s){ return s.g + s.b / 255.; }
void main(){
  vec4 c = texture2D(tColor, vUv); vec2 q = vUv / uAo - .5, f = floor(q); float z0 = dep(texture2D(tAo, (floor(vUv / uAo) + .5) * uAo)), s = 0., w = 0.;
  for (int j = -1; j <= 2; j++) for (int i = -1; i <= 2; i++) { vec4 t = texture2D(tAo, (f + vec2(float(i), float(j)) + .5) * uAo); float k = exp(-abs(dep(t) - z0) * 900.) + 1e-4; s += t.r * k; w += k; }
  float ao = mix(1., s / w, uK), l = dot(c.rgb, vec3(.3, .6, .1)); vec3 col = c.rgb * mix(vec3(ao), vec3(1.), smoothstep(1.1, 2.2, l)); // (lamps and screens keep shining)
  col = mix(col, col * pow(max(col / max(l, 1e-3), 1e-3), vec3(.35)), (1. - ao) * .5);
  gl_FragColor = vec4(max(col, 0.), c.a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

export class Post {
  constructor() {
    const quad = new T.BufferGeometry(); quad.setAttribute("position", new T.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); quad.setAttribute("uv", new T.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2));
    const pass = (frag, uniforms) => { const s = new T.Scene(), m = new T.Mesh(quad, new T.ShaderMaterial({ vertexShader: VERT, fragmentShader: frag, uniforms, depthTest: false, depthWrite: false, blending: T.NoBlending })); m.frustumCulled = false; s.add(m); return { s, u: uniforms }; };
    this.ao = pass(AO, { tDepth: { value: null }, uInv: { value: new T.Matrix4() }, uProj: { value: new T.Matrix4() }, uPx: { value: new T.Vector2() }, uNear: { value: 0 }, uFar: { value: 1 } });
    this.out = pass(OUT, { tColor: { value: null }, tAo: { value: null }, uAo: { value: new T.Vector2() }, uK: { value: .95 } }); this.cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.on = true; this.size = new T.Vector2();
  }
  resize(r) {
    const s = r.getDrawingBufferSize(this.size), w = s.x, h = s.y; if (this.w === w && this.h === h) return; this.free(); this.w = w; this.h = h;
    this.rt = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, samples: w * h > 3.2e6 ? 2 : 4, depthTexture: new T.DepthTexture(w, h, T.UnsignedIntType) }); const aw = Math.ceil(w / 2), ah = Math.ceil(h / 2);
    this.half = new T.WebGLRenderTarget(aw, ah, { depthBuffer: false, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); this.ao.u.uPx.value.set(1 / aw, 1 / ah); this.out.u.uAo.value.set(1 / aw, 1 / ah);
  }
  free() { this.rt?.depthTexture.dispose(); this.rt?.dispose(); this.half?.dispose(); this.rt = this.half = null; this.w = this.h = 0; }
  render(r, scene, cam) {
    if (!this.on) { if (this.rt) this.free(); r.render(scene, cam); return; }
    this.resize(r); const a = this.ao.u, o = this.out.u; r.setRenderTarget(this.rt); r.clear(); r.render(scene, cam);
    a.tDepth.value = this.rt.depthTexture; a.uInv.value.copy(cam.projectionMatrixInverse); a.uProj.value.copy(cam.projectionMatrix); a.uNear.value = cam.near; a.uFar.value = cam.far; r.setRenderTarget(this.half); r.render(this.ao.s, this.cam);
    o.tColor.value = this.rt.texture; o.tAo.value = this.half.texture; r.setRenderTarget(null); r.render(this.out.s, this.cam);
  }
}
