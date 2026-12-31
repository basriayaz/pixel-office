#!/bin/bash
# A separate copy of the office with one Arellah woman in it: ~/Documents/Arellah/ofis. The office in the repository is only read.
set -e; REPO=$(cd "$(dirname "$0")/../../../.." && pwd); HERE="$REPO/scripts/blender/arellah"; OUT=~/Documents/Arellah/ofis; mkdir -p "$OUT"
rsync -a --delete "$REPO/"{bin,dist,web,locales,templates,catalog,scripts,package.json} "$OUT/"; ln -sfn "$REPO/node_modules" "$OUT/node_modules"
mkdir -p "$OUT/web/arellah"; cp ~/Documents/Arellah/tarayici/arellah.glb "$OUT/web/arellah/"; cp "$HERE/office/"{arellah,talk}.js "$OUT/web/office3d/"
sed -e 's#from "three";#from "../vendor/three.js";#' -e 's#import {clone} from "three/addons/utils/SkeletonUtils.js";#const clone=T.cloneSkinned;#' "$HERE/web/faces.js" > "$OUT/web/office3d/faces.js"
cd "$OUT"; python3 - <<'P'
def edit(p, pairs):
    s = open(p).read()
    for a, b in pairs:
        assert s.count(a) == 1, (p, a); s = s.replace(a, b)
    open(p, "w").write(s)
edit("scripts/build-three.mjs", [('export { RoundedBoxGeometry }', 'export { GLTFLoader } from "three/addons/loaders/GLTFLoader.js"; export { clone as cloneSkinned } from "three/addons/utils/SkeletonUtils.js"; export { Matrix3 } from "three";\n      export { RoundedBoxGeometry }')])
edit("web/office3d/view.js", [
 ('import { loadPeople, Person } from "./people.js";', 'import { loadPeople, Person } from "./people.js"; import { loadArellah, Arellah } from "./arellah.js"; import { panel } from "./talk.js";'),
 ('this.boss = new Boss(this);', 'this.boss = new Boss(this); this.acting = panel(this);'),
 ('await loadPeople(); return new View3D(office);', 'await Promise.all([loadPeople(), loadArellah()]); return window.view3d = new View3D(office);'),
 ('for (const e of o.emps) {\n      seen.add(e.id);', 'const she = o.emps.find((e) => e.look && e.look.fem) || o.emps[0]; if (she && !window.AR_FREE) she.status = "working"; // the one to look at: at her desk, typing\n    for (const e of o.emps) {\n      seen.add(e.id);'),
 ('body: new Person(), yaw', 'body: e === she && !window.AR_OLD ? new Arellah(0) : new Person(), yaw'),
 # you walk as her: the one at the desk steps aside while you do
 ('seen.add(e.id); let p = this.people.get(e.id);', 'seen.add(e.id); if (e === she) this.she = e; let p = this.people.get(e.id); if (p) { p.body.root.visible = !(this.boss.on && e === she); if (!p.body.root.visible) { p.pos = [-99, -99]; p.seat = null; p.head = p.feet = [-999, -999, 2]; continue; } }')])
edit("web/office3d/poses.js", [('const P = body(M, o); express(P, o); return P; }', 'const P = body(M, o); express(P, o); P.o = o; P.S = strideOf(M.hip, o.v ?? 1.56, o.seed | 0) * M.step; return P; }')])
edit("web/office3d/boss.js", [
 ('import { Person } from "./people.js";', 'import { Arellah } from "./arellah.js";'),
 ('this.body = new Person(); this.wear();', 'this.body = new Arellah(0); this.wear();'),
 ('lock() { if (this.coarse)', 'lock() { if (this.shot || this.coarse)'),
 ('camera(dt) {\n', 'camera(dt) {\n    if (this.shot) { this.shot(this.v.cam); return; }\n'),
 ('look() { try {', 'look() { if (this.v.she?.look) return { ...this.v.she.look }; try {'),
 ('if (this.stuck(this.x, this.z)) {', 'const s = v.she?.seat; if (s && !this.been) { this.been = true; this.x = s.tx + .5; this.z = s.ty - .6; this.yaw = 0; } if (this.stuck(this.x, this.z)) {'),
 ('return this.seats = all;', 'const m = this.v.she?.seat; if (m) all.push({ key: "desk:" + m.tx + "," + m.ty, tx: m.tx, ty: m.ty, dir: "down", anim: "type", kind: "desk" }); return this.seats = all;'),
 ('if (o.emps.some((e) => (e.spot && e.spot.key === q.key) || (!e.path.length && e.tx === q.tx && e.ty === q.ty))) continue;', 'if (o.emps.some((e) => e !== this.v.she && ((e.spot && e.spot.key === q.key) || (!e.path.length && e.tx === q.tx && e.ty === q.ty)))) continue;'),
 ('if (this.body.gear) this.body.gear.visible = !hidden;', 'this.body.hide(); this.body.fit.visible = !hidden;')])
P
# three.js and esbuild live beside the copy, the repository gets nothing installed
K=~/Documents/Arellah/paket; mkdir -p "$K/web/vendor"; cd "$K"; [ -d node_modules/three ] || { npm init -y >/dev/null; npm i --no-audit --no-fund three@0.188.0 esbuild@0.28.2 >/dev/null; }
cp "$OUT/scripts/build-three.mjs" . && node build-three.mjs && cp web/vendor/three.js "$OUT/web/vendor/three.js"
