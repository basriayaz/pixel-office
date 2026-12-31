// The 3D office must know every piece, theme, tool and floor the pixel office knows: a new one without a 3D model would simply be missing there.
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import zlib from "node:zlib";
const web = path.resolve(import.meta.dirname, "..", "web"), read = (f) => fs.readFileSync(path.join(web, f), "utf8");
const ctx = { window: {}, console }; ctx.globalThis = ctx; vm.createContext(ctx); vm.runInContext(read("layout.js"), ctx);
const L = ctx.POLayout || ctx.window.POLayout || vm.runInContext("POLayout", ctx);
const pieces = fs.readdirSync(path.join(web, "office3d/pieces")), all = (...n) => n.map((f) => read(`office3d/pieces/${f}.js`)).join("\n");
const src = { furniture: all("kitchen", "work", "lounge"), decor: all(...pieces.map((f) => f.slice(0, -3))), themes: read("office3d/themes.js").replace(/export const THEMED = \{(.*)\}/, (_, l) => l.replace(/\w+/g, "$&:")), floors: read("office3d/floors.js") }, office = read("office.js"), miss = [];
const has = (s, name) => new RegExp(`(^|[\\s,{"'.])${name}["']?\\s*[(:=]`, "m").test(s);
for (const [k, T] of Object.entries(L.TYPES)) {
  if (T.wall) { if (!has(src.decor, k)) miss.push(`wall piece ${k} (office3d/pieces/)`); }
  else if (k !== "rug" && k !== "desk" && !has(src.furniture, k)) miss.push(`piece ${k} (office3d/pieces/)`);
}
const block = office.slice(office.indexOf("const THEMES = {")), listed = [...block.slice(0, block.indexOf("\n};")).matchAll(/^  (\w+): \{/gm)].map((m) => m[1]);
const themes = [...new Set([...listed, ...[...office.matchAll(/THEME_NAMES\.push\("(\w+)"\)/g)].map((m) => m[1])])].filter((t) => t !== "default");
if (themes.length < 7) miss.push(`themes in office.js (only ${themes.length} found)`);
for (const t of themes) if (!has(src.themes, t)) miss.push(`theme ${t} (office3d/themes.js)`);
for (const f of ["vendor/three.js", "view3d.js", "view3d.css", "office3d/view.js", "office3d/boss.js", "office3d/studio.js"]) if (!fs.existsSync(path.join(web, f))) miss.push(`file web/${f}`);
// people: every choice of the character editor needs its pieces, every piece its picture (web/office3d/people/, scripts/blender/)
const dir = path.join(web, "office3d/people"), raw = zlib.gunzipSync(fs.readFileSync(path.join(dir, "people.bin.gz"))), head = JSON.parse(raw.subarray(4, 4 + raw.readUInt32LE(0))), parts = new Set(head.parts.map((p) => p.name.split(".")[0]));
const edit = read("chareditor.js"), list = (name) => { const s = edit.slice(edit.indexOf(`const ${name} = [`)); return [...s.slice(0, s.indexOf("];")).matchAll(/\["(\w+)", L_/g)].map((m) => m[1]).filter((v) => v !== "none"); };
const people = read("office3d/people.js"), hair = Object.fromEntries([...people.match(/const HAIR = \{(.*?)\}/)[1].matchAll(/(\w+): "(\w+)"/g)].map((m) => [m[1], m[2]])), same = { ...hair, afro: "buzz", blazer: "suit", long: "long", square: "glasses" }, drawn = new Set(["bald", "round", "sun", "headphones", "headset"]); let looks = 0;
for (const [group, o] of [["STYLES", {}], ["BEARDS", { long: "longbeard" }], ["GLASSES", {}], ["HATS", {}], ["TOPSTYLES", {}], ["BOTTOMS_S", {}], ["SHOES", {}]]) { const all = list(group); if (all.length < 3) miss.push(`choices in chareditor.js ${group}`); for (const v of all) { looks++; if (!drawn.has(v) && !parts.has(o[v] || same[v] || v)) miss.push(`${group} "${v}" (office3d/people.js, scripts/blender/wardrobe.py)`); } }
for (const b of list("BODIES")) for (const s of "mf") if (!head.shapes[`${s}:${b}`]) miss.push(`body ${s}:${b}`);
for (const [t, i] of Object.entries(head.tex)) for (const f of i.n ? [t, t + "_n"] : [t]) if (!fs.existsSync(path.join(dir, f + ".webp"))) miss.push(`picture people/${f}.webp`);
const units = people.match(/const UN = \[(.*?)\]/)[1].match(/\w+/g).filter((u) => u !== "gx" && u !== "gy"); for (const u of units) if (!head.units[u]) miss.push(`expression ${u} (scripts/blender/wardrobe.py)`);
for (const s of "mf") for (let i = 0; i < 8; i++) if (!head.faces[s + i]) miss.push(`face ${s}${i} (scripts/blender/wardrobe.py)`);
if (miss.length) { console.error("missing in the 3D office:\n  " + miss.join("\n  ")); process.exit(1); }
console.log(`3D view ok: ${Object.keys(L.TYPES).length} pieces, ${themes.length + 1} themes, ${looks} ways to dress`);
