// One piece of furniture (a record of web/layout.js) as a three.js object standing on its tiles.
import { Kit } from "./kit.js";
import { PIECES, desk, chair, mug } from "./furniture.js";
import { THEMED } from "./themes.js";
import { WALL3 } from "./decor.js";
import { rug } from "./floors.js";
import * as T from "../vendor/three.js";

const SEAT_COL = { gothic: "#54262f", music: "#2c2c33", fashion: "#bd8f9b", dream: "#544a7c", cheese: "#94643f", football: "#35543f", travel: "#3f6678" }; // what the chairs of each theme are covered with
const seedOf = (it) => (it.tx * 7 + it.ty * 13) % 10;
export function buildItem(theme, it) {
  const type = POLayout.TYPES[it.type], look = it.skin || theme;
  let o;
  if (type.wall) { const k = new Kit(); (WALL3[it.type] || (() => {}))(k); o = k.finish(); o.position.set(type.wall.ambient ? 0 : it.tx, 0, 2); }
  else if (it.type === "rug") { o = rug((THEMES[look] || THEMES.default).rug); o.userData.ticks = []; o.userData.lamps = []; o.position.set(it.tx, 0, it.ty); }
  else if (it.type === "desk") { const k = new Kit(), c = new Kit(); chair(c, 0, 0, "down", { col: SEAT_COL[theme] }); desk(k, theme, { plant: seedOf(it) % 2 }); o = k.finish(); const q = o.userData.chair = c.finish(); q.position.set(.5, 0, .4); o.add(q); o.position.set(it.tx, 0, it.ty); }
  else { const k = new Kit(), f = (THEMED[look] && THEMED[look][it.type]) || PIECES[it.type]; if (f) f(k, { v: it.v, dir: it.dir || POLayout.DEFAULT_DIR[it.type], seed: seedOf(it), col: it.type === "meetingChair" ? SEAT_COL[look] : undefined }); o = k.finish(); o.position.set(it.tx, 0, it.ty); }
  if (it.type === "meetingChair") o.userData.chair = o; // (a chair can be pushed back: view.js)
  o.userData.item = it; return o;
}
/** Dark soft patches where things meet the floor: [cx, cz, w, d, strength]. */
let blobTex = null;
export function blobMesh(list) {
  if (!blobTex) { const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d"), im = g.createImageData(128, 128), sm = (a) => { a = Math.max(0, Math.min(1, a)); return a * a * (3 - 2 * a); }; for (let y = 0; y < 128; y++) for (let x = 0; x < 128; x++) { const e = (v) => sm(Math.min(v, 127 - v) / 44); im.data[(y * 128 + x) * 4 + 3] = 255 * e(x) * e(y); } g.putImageData(im, 0, 0); blobTex = new T.CanvasTexture(c); }
  const P = [], U = [], C = [], I = [];
  for (const [x, z, w, d, a] of list) { const b = P.length / 3; for (const [i, j] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { P.push(x + (i - .5) * w, .005, z + (j - .5) * d); U.push(i, j); C.push(0, 0, 0, a); } I.push(b, b + 2, b + 1, b, b + 3, b + 2); }
  const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(P, 3)); g.setAttribute("uv", new T.Float32BufferAttribute(U, 2)); g.setAttribute("color", new T.Float32BufferAttribute(C, 4)); g.setIndex(I);
  const m = new T.Mesh(g, new T.MeshBasicMaterial({ map: blobTex, vertexColors: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1 })); m.renderOrder = 1; return m;
}
export function blobsOf(items) {
  const out = [];
  for (const it of items) { const T0 = POLayout.TYPES[it.type]; if (T0.wall || it.type === "rug") continue; if (it.type === "desk") { out.push([it.tx + .5, it.ty + 1.45, 3.5, 1.5, .4], [it.tx + .5, it.ty + .58, 1, 1, .4]); continue; } const q = POLayout.tilesOf(it), xs = q.map((a) => a[0]), ys = q.map((a) => a[1]), x0 = Math.min(...xs), x1 = Math.max(...xs) + 1, y0 = Math.min(...ys), y1 = Math.max(...ys) + 1; const s = x1 - x0 === 1 ? .15 : .55; out.push([(x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 + s, y1 - y0 + s, .5]); }
  return out;
}
export function deskExtras(color) { // things that come and go on a desk
  const m = new Kit(); mug(m, -.62, .82, 1.4, color, { a: Math.PI * .8 }); const mugO = m.finish();
  const p = new Kit(); for (let i = 0; i < 6; i++) p.box(.22, .012, .3, 1.42, .82 + i * .013, 1.62, i % 2 ? "#ffffff" : "#f0ede4", "paper", { r: .002, ry: (i % 3 - 1) * .06 }); const papers = p.finish();
  const c = new Kit(); c.cyl(.042, .042, .17, -.4, .82, 1.62, "#2a9d8f", "metal", { rough: .3 }); c.cyl(.0425, .0425, .05, -.4, .88, 1.62, "#e9c46a", "metal", { r: .001 }); const can = c.finish();
  return { mug: mugO, papers, can };
}
