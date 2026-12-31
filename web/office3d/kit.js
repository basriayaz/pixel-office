// A small building kit: pieces of furniture are put together from boxes with soft edges, turned shapes, tubes and balls, then baked into one mesh.
// Units: 1 = one floor tile (about 90 cm). `y` is always the bottom of a part; x and z are its middle.
import * as T from "../vendor/three.js";
import { FINISH, rgb, solid, glass, tone } from "./surface.js";

const M = new T.Matrix4(), Q = new T.Quaternion(), E = new T.Euler(), V = new T.Vector3(), ONE = new T.Vector3(1, 1, 1);
const geoCache = new Map();
const cached = (key, make) => { let g = geoCache.get(key); if (!g) { g = make(); if (!g.index) g.setIndex([...Array(g.attributes.position.count).keys()]); geoCache.set(key, g); if (geoCache.size > 1500) geoCache.delete(geoCache.keys().next().value); } return g; };
const R = (n) => Math.round(n * 1000) / 1000;

export class Kit {
  constructor() { this.p = []; this.n = []; this.c = []; this.s = []; this.u = []; this.i = []; this.g = { p: [], n: [], c: [], i: [] }; this.m = new T.Matrix4(); this.extras = []; this.ticks = []; this.lamps = []; this.stack = []; }

  /** Runs fn with everything it adds moved to (x, y, z), turned by ry (and scaled). */
  at(x, y, z, ry, fn, sc = 1) {
    const keep = this.m.clone();
    this.m.multiply(M.compose(V.set(x, y, z), Q.setFromEuler(E.set(0, ry || 0, 0)), new T.Vector3(sc, sc, sc)));
    fn(this);
    this.m.copy(keep);
    return this;
  }
  tilt(x, y, z, rx, ry, rz, fn) {
    const keep = this.m.clone();
    this.m.multiply(M.compose(V.set(x, y, z), Q.setFromEuler(E.set(rx, ry, rz, "YXZ")), ONE));
    fn(this); this.m.copy(keep); return this;
  }

  /** Adds a geometry: colour, finish name (surface.js FINISH) and a transform. */
  add(geo, col, fin, x = 0, y = 0, z = 0, o = {}) {
    const f = FINISH[fin] || FINISH.matte, isGlass = fin === "glass", c = rgb(col);
    const local = new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(o.rx || 0, o.ry || 0, o.rz || 0, "YXZ")), new T.Vector3(o.sx || 1, o.sy || 1, o.sz || 1));
    const mat = this.m.clone().multiply(local), nm = mat.clone().invert().transpose();
    const P = geo.attributes.position, N = geo.attributes.normal, D = isGlass ? this.g : this, base = D.p.length / 3;
    if (!geo.boundingBox) geo.computeBoundingBox();
    const b = geo.boundingBox, dx = (b.max.x - b.min.x) * (o.sx || 1), dy = (b.max.y - b.min.y) * (o.sy || 1), dz = (b.max.z - b.min.z) * (o.sz || 1);
    const seed = (this.p.length % 97) * .137, long = o.grain ?? (dx >= dy && dx >= dz ? 0 : dz >= dy ? 2 : 1);
    const v = new T.Vector3(), w = new T.Vector3();
    for (let i = 0; i < P.count; i++) {
      v.fromBufferAttribute(P, i); w.fromBufferAttribute(N, i);
      if (!isGlass) { // grain runs along the longest side; across it, by the way the face looks
        const L = [v.x * (o.sx || 1), v.y * (o.sy || 1), v.z * (o.sz || 1)], a = [Math.abs(w.x), Math.abs(w.y), Math.abs(w.z)];
        const cross = [0, 1, 2].filter((k) => k !== long).sort((p, q) => a[p] - a[q])[0];
        D.u.push(L[long] + seed, L[cross] + seed * 1.7);
        D.s.push(o.rough ?? f[0], o.metal ?? f[1], o.glow ?? f[2], f[3]);
      }
      v.applyMatrix4(mat); w.transformDirection(nm);
      D.p.push(v.x, v.y, v.z); D.n.push(w.x, w.y, w.z); D.c.push(c[0], c[1], c[2]);
    }
    const I = geo.index, flip = mat.determinant() < 0;
    for (let i = 0; i < I.count; i += 3) { const a = I.getX(i) + base, b2 = I.getX(i + 1) + base, c2 = I.getX(i + 2) + base; if (flip) D.i.push(a, c2, b2); else D.i.push(a, b2, c2); }
    return this;
  }
  /** Box with soft edges; r = edge radius. */
  box(w, h, d, x, y, z, col, fin = "matte", o = {}) {
    const r = Math.min(o.r ?? .025, w / 2.02, h / 2.02, d / 2.02), seg = o.seg || (r > .05 ? 3 : r > .012 ? 2 : 1);
    return this.add(cached(`b${R(w)},${R(h)},${R(d)},${R(r)},${seg}`, () => new T.RoundedBoxGeometry(w, h, d, seg, r)), col, fin, x, y + h / 2, z, o);
  }
  /** Cylinder / cone: r0 at the bottom, r1 on top. */
  cyl(r0, r1, h, x, y, z, col, fin = "matte", o = {}) {
    const n = o.n || (Math.max(r0, r1) > .12 ? 28 : 14), e = Math.min(o.r ?? .012, h / 2.1, Math.max(r0, r1) / 2);
    const pts = [[0, 0], [Math.max(0, r0 - e), 0], [r0, e], [r1, h - e], [Math.max(0, r1 - e), h], [0, h]];
    return this.lathe(pts, x, y, z, col, fin, { ...o, n });
  }
  /** Turned shape: pts = [[radius, height], ...] from the bottom up. */
  lathe(pts, x, y, z, col, fin = "matte", o = {}) {
    const n = o.n || 28;
    return this.add(cached("l" + n + pts.map((p) => R(p[0]) + "," + R(p[1])).join(";"), () => new T.LatheGeometry(pts.map((p) => new T.Vector2(p[0], p[1])), n)), col, fin, x, y, z, { grain: 1, ...o });
  }
  ball(r, x, y, z, col, fin = "matte", o = {}) { const n = o.n || (r > .1 ? 20 : 10); return this.add(cached(`s${R(r)},${n}`, () => new T.SphereGeometry(r, n, Math.ceil(n * .7))), col, fin, x, y, z, o); }
  torus(R0, r, x, y, z, col, fin = "matte", o = {}) { const n = o.n || 28, a = o.arc || Math.PI * 2; return this.add(cached(`t${R(R0)},${R(r)},${n},${R(a)}`, () => new T.TorusGeometry(R0, r, o.m || 8, n, a)), col, fin, x, y, z, o); }
  /** A bent rod through points. */
  tube(pts, r, col, fin = "metal", o = {}) {
    const g = new T.TubeGeometry(new T.CatmullRomCurve3(pts.map((p) => new T.Vector3(...p)), !!o.closed, "catmullrom", o.t ?? .5), o.n || Math.max(6, pts.length * 5), r, o.m || 8, !!o.closed);
    this.add(g, col, fin, 0, 0, 0, { grain: 0, ...o });
    if (!o.closed && !o.open) for (const p of [pts[0], pts[pts.length - 1]]) this.ball(r, p[0], p[1], p[2], col, fin, { n: 8 });
    return this;
  }
  rod(a, b, r, col, fin = "metal", o = {}) { return this.tube([a, b], r, col, fin, { n: 1, t: 0, ...o }); }
  /** A flat outline [[x, y], ...] pushed out to a thickness d; it stands upright, facing +z. */
  slab(pts, d, x, y, z, col, fin = "matte", o = {}) {
    const g = cached("x" + R(d) + (o.b ?? "") + pts.map((p) => R(p[0]) + "," + R(p[1])).join(";"), () => {
      const s = new T.Shape(pts.map((p) => new T.Vector2(p[0], p[1]))); const b = Math.min(o.b ?? .006, d / 2.2);
      const q = new T.ExtrudeGeometry(s, { depth: d - 2 * b, bevelEnabled: b > 0, bevelSize: b, bevelThickness: b, bevelSegments: 1, curveSegments: 8 }); q.translate(0, 0, -d / 2 + b); return q;
    });
    return this.add(g, col, fin, x, y, z, o);
  }
  /** A cushion: a box puffed up. */
  pillow(w, h, d, x, y, z, col, fin = "cloth", o = {}) {
    const g = cached(`p${R(w)},${R(h)},${R(d)}`, () => {
      const q = new T.SphereGeometry(1, 20, 14), P = q.attributes.position; const e = (v, k) => Math.sign(v) * Math.abs(v) ** k;
      for (let i = 0; i < P.count; i++) { const X = P.getX(i), Y = P.getY(i), Z = P.getZ(i); P.setXYZ(i, e(X, .45) * w / 2, e(Y, .8) * h / 2 * (1 - .25 * Math.max(Math.abs(e(X, .45)), Math.abs(e(Z, .45))) ** 4), e(Z, .45) * d / 2); }
      q.computeVertexNormals(); return q;
    });
    return this.add(g, col, fin, x, y + h / 2, z, o);
  }
  /** An upholstery cushion: firm edges, a filled top (puff), hollows from use (sag), creases, and a seam cord around both rims (piping: its colour, false = none). */
  cushion(w, h, d, x, y, z, col, fin = "fabric", o = {}) {
    const puff = o.puff ?? .18, sag = o.sag ?? 0, r = Math.min(o.r ?? .05, h * .48), cr = o.crease ?? .004;
    const at = (u, v, top) => { const e = (q) => 1 - Math.abs(q) ** 6, k = e(u) * e(v), s = Math.exp(-(u * u + v * v) * 3); return top * (h / 2 + k * h * puff * .5) - (top > 0 ? s * sag : 0) + Math.sin(u * 7 + v * 4.3) * Math.sin(v * 9 - u * 3) * cr * k; };
    const g = cached(`q${[w, h, d, puff, sag, r, cr].map(R)}`, () => {
      const n = 18, q = new T.BoxGeometry(1, 1, 1, n, 6, n), P = q.attributes.position, c = r * 1.6;
      for (let i = 0; i < P.count; i++) {
        let u = P.getX(i) * 2, t = P.getY(i) * 2, v = P.getZ(i) * 2; const side = Math.sqrt(Math.max(0, 1 - Math.abs(t) ** 2.6)), X = u * w / 2, Z = v * d / 2, ix = Math.max(0, Math.abs(X) - w / 2 + c), iz = Math.max(0, Math.abs(Z) - d / 2 + c), l = Math.max(ix, iz), m = Math.hypot(ix, iz) || 1, f = l > 0 ? l / m : 1; // round corners
        const wall = Math.max(Math.abs(u), Math.abs(v)) > .999, inset = r * .45 * (ix && iz ? .7 : 1) * (wall ? 1 - side : 1) * Math.max(Math.abs(u), Math.abs(v)) ** 8; let px = Math.sign(X) * (ix ? w / 2 - c + ix * f : Math.abs(X)), pz = Math.sign(Z) * (iz ? d / 2 - c + iz * f : Math.abs(Z)); px -= Math.sign(px) * inset * Math.min(1, Math.abs(u) ** 8); pz -= Math.sign(pz) * inset * Math.min(1, Math.abs(v) ** 8);
        P.setXYZ(i, px, Math.abs(t) > .999 ? at(u, v, Math.sign(t)) : t * h / 2, pz);
      }
      const m = new Map(), key = (i) => `${R(P.getX(i))},${R(P.getY(i))},${R(P.getZ(i))}`, N = []; q.computeVertexNormals(); const A = q.attributes.normal; for (let i = 0; i < P.count; i++) { const k = key(i), e = m.get(k) || new T.Vector3(); e.x += A.getX(i); e.y += A.getY(i); e.z += A.getZ(i); m.set(k, e); } for (let i = 0; i < P.count; i++) { const e = m.get(key(i)).clone().normalize(); N.push(e.x, e.y, e.z); } q.setAttribute("normal", new T.Float32BufferAttribute(N, 3)); return q;
    });
    this.add(g, col, fin, x, y + h / 2, z, o);
    if (o.piping !== false) { const a = w / 2 - r * .42, b = d / 2 - r * .42, c = r * 1.5, pts = (yy) => { const p = []; for (const [sx, sz, q] of [[1, 1, 0], [-1, 1, 1], [-1, -1, 2], [1, -1, 3]]) for (let i = 0; i <= 3; i++) { const t = (q + i / 3) * Math.PI / 2; p.push([sx * (a - c) + Math.cos(t) * c, yy, sz * (b - c) + Math.sin(t) * c]); } return p; }; this.tilt(x, y + h / 2, z, o.rx || 0, o.ry || 0, o.rz || 0, (k) => { for (const s of [1, -1]) k.tube(pts(s * h * .47), o.cord ?? .008, o.piping || tone(col, -.06), fin, { closed: true, n: 64, m: 5 }); }); }
    return this;
  }
  /** A thin surface through rows of points, seen from both sides (leaves, cloth). */
  strip(rows, col, fin = "leaf", o = {}) {
    const P = [], I = [], m = rows[0].length;
    for (const r of rows) for (const p of r) P.push(...p);
    for (let j = 0; j < rows.length - 1; j++) for (let i = 0; i < m - 1; i++) { const a = j * m + i, b = a + 1, c = a + m, d = c + 1; I.push(a, b, c, b, d, c); }
    const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals();
    this.add(g, col, fin, 0, 0, 0, o); const h = g.clone(); h.setIndex(I.slice().reverse()); const N = h.attributes.normal; for (let i = 0; i < N.array.length; i++) N.array[i] *= -1;
    return this.add(h, col, fin, 0, 0, 0, o);
  }
  sphere(r) { return new T.SphereGeometry(r, 36, 24); }
  /** What was added so far as one plain geometry. */
  raw() { const g = Kit.geo(this, false); return g; }
  /** A picture: draw(ctx, w, h) on a canvas of px pixels per unit; `live` redraws it (fps times a second) with the clock. Faces +z. */
  picture(w, h, x, y, z, draw, o = {}) {
    const px = o.px || 128, cv = document.createElement("canvas"); cv.width = Math.max(8, Math.round(w * px)); cv.height = Math.max(8, Math.round(h * px));
    const g = cv.getContext("2d"), tex = new T.CanvasTexture(cv); tex.colorSpace = T.SRGBColorSpace; tex.anisotropy = 4;
    const paint = (t) => { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); g.scale(px, px); draw(g, w, h, t); tex.needsUpdate = true; };
    paint(0);
    const mat = o.lit ? new T.MeshStandardMaterial({ map: tex, transparent: !!o.alpha, roughness: o.rough ?? .8, metalness: 0 }) : new T.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: o.bright ?? 1, map: tex, roughness: .3 });
    if (o.alpha) mat.alphaTest = .03;
    if (o.double) mat.side = T.DoubleSide;
    const mesh = new T.Mesh(o.geo || new T.PlaneGeometry(w, h), mat);
    mesh.matrix.copy(this.m).multiply(new T.Matrix4().compose(new T.Vector3(x, y + h / 2, z), new T.Quaternion().setFromEuler(new T.Euler(o.rx || 0, o.ry || 0, o.rz || 0, "YXZ")), ONE)); mesh.matrixAutoUpdate = false;
    mesh.receiveShadow = !!o.lit;
    if (!o.lit) mesh.userData.powered = true;
    this.extras.push(mesh);
    if (o.live) { let last = -1; this.ticks.push((t) => { const f = Math.floor(t * (o.live === true ? 8 : o.live) / 1000); if (f !== last) { last = f; paint(t); } }); }
    return mesh;
  }
  /** A moving part, built with its own kit: tick(object, t). */
  part(x, y, z, build, tick) {
    const k = new Kit(); build(k); const o = k.finish(); const holder = new T.Group();
    holder.matrix.copy(this.m); holder.matrixAutoUpdate = false; o.position.set(x, y, z); holder.add(o); this.extras.push(holder);
    if (tick) this.ticks.push((t) => tick(o, t));
    return o;
  }
  /** A place light comes from at night. */
  lamp(x, y, z, col = "#ffd9a0", power = 1) { this.lamps.push({ pos: new T.Vector3(x, y, z).applyMatrix4(this.m), col, power }); return this; }

  static geo(D, full) {
    const g = new T.BufferGeometry();
    g.setAttribute("position", new T.Float32BufferAttribute(D.p, 3)); g.setAttribute("normal", new T.Float32BufferAttribute(D.n, 3)); g.setAttribute("color", new T.Float32BufferAttribute(D.c, 3));
    if (full) { g.setAttribute("aSurf", new T.Float32BufferAttribute(D.s, 4)); g.setAttribute("uv", new T.Float32BufferAttribute(D.u, 2)); }
    g.setIndex(D.i); return g;
  }
  finish(mat = solid) {
    const o = new T.Group();
    if (this.i.length) { const m = new T.Mesh(Kit.geo(this, true), mat); m.castShadow = m.receiveShadow = true; o.add(m); }
    if (this.g.i.length) { const m = new T.Mesh(Kit.geo(this.g, false), glass); m.renderOrder = 2; o.add(m); }
    for (const e of this.extras) o.add(e);
    o.userData.ticks = this.ticks; o.userData.lamps = this.lamps;
    return o;
  }
}
/** Frees what a built piece holds on the graphics card (shared materials stay). */
export function dispose(o) {
  o.traverse((m) => { if (!m.isMesh) return; m.geometry.dispose(); if (!m.material.vertexColors) { m.material.map?.dispose(); m.material.normalMap?.dispose(); m.material.emissiveMap?.dispose(); m.material.dispose(); } });
}
export { tone };
