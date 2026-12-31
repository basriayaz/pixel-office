"""Builds the employees of the 3D office (web/office3d/people/) from MakeHuman's CC0 data: the body with its shape targets, face units, rig weights,
skins, hair and clothes. The browser (web/office3d/people.js) shapes a body, fits the clothes to it and paints them.

  1. Download from https://static.makehumancommunity.org/assets/assetpacks.html the CC0 packs named in PACKS below, and MPFB from
     https://extensions.blender.org/add-ons/mpfb/ ; unzip them into <src>/<pack>/ and <src>/mpfb/.
  2. blender -b --factory-startup -P scripts/blender/build_people.py -- <src> web/office3d/people

people.bin.gz: gzip( u32 header length, header JSON, blobs ). Every blob is described in the header by [kind, offset, length].
"""
import bpy, bmesh, sys, os, glob, gzip, json, math, struct
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mh import Base, Cloth, NV, NBODY

PACKS = ["makehuman_system_assets", "shirts01", "pants01", "skirts01", "dress01", "shoes01", "suits01", "hats01", "glasses01", "hair01", "bodyparts05", "skins01", "skins02", "faceunits01"]
SRC, OUT = sys.argv[-2:]
ONLY = os.environ.get("ONLY", "")            # "tex" skips nothing; "notex" leaves the pictures as they are (quicker while working on shapes)
os.makedirs(OUT, exist_ok=True)
B = Base(SRC + "/mpfb/data")
rng = np.random.default_rng(5)

# ---------- shapes ----------
# muscle and weight of every build
BODIES = dict(m=dict(slim=(.45, .24), normal=(.72, .50), muscular=(1, .64), heavy=(.50, .92)), f=dict(slim=(.36, .24), normal=(.46, .44), muscular=(.80, .50), heavy=(.40, .82)))
SHAPE = {}
# proportions of well-built office people, solved against the widths and depths of a drawn front and side view (as parts of the height, at 17 heights,
# and of the arms); + more, - less of a target, * = both sides
FIT = dict(
    m={"torso/measure-shoulder-dist": 0.07, "torso/torso-scale-depth": 0.42, "torso/torso-scale-vert": 0.72, "torso/torso-muscle-dorsi": 0.43, "torso/torso-muscle-pectoral": 0.24, "torso/torso-vshape": -0.14, "hip/hip-scale-depth": 0.52, "hip/hip-scale-horiz": 0.37, "buttocks/buttocks-volume": 0.3, "stomach/stomach-tone": 0.04, "legs/measure-thigh-circ": -0.04, "legs/measure-calf-circ": -0.08, "legs/measure-knee-circ": 0.21, "legs/upperlegs-height": 0.61, "legs/lowerlegs-height": -0.26, "legs/*-upperleg-scale-depth": 0.3, "legs/*-upperleg-scale-horiz": -0.15, "legs/*-lowerleg-scale-depth": 0.43, "legs/*-lowerleg-scale-horiz": 0.18, "legs/*-upperleg-fat": -0.3, "arms/measure-upperarm-circ": 0.18, "arms/*-upperarm-muscle": 0.11, "arms/*-lowerarm-muscle": 0.63, "arms/*-lowerarm-scale-depth": 0.35, "arms/*-lowerarm-scale-horiz": 0.09, "hands/measure-wrist-circ": 0.28, "arms/measure-upperarm-length": 0.26, "arms/measure-lowerarm-length": 0.11, "hands/*-hand-scale": 0.04},
    f={"torso/measure-shoulder-dist": -0.22, "torso/measure-hips-circ": 0.04, "torso/torso-scale-depth": -0.43, "torso/torso-scale-vert": 0.5, "torso/torso-vshape": 0.49, "hip/hip-scale-depth": -0.18, "hip/hip-scale-horiz": 0.28, "buttocks/buttocks-volume": 0.12, "stomach/stomach-tone": 0.6, "legs/measure-thigh-circ": 0.06, "legs/upperlegs-height": 0.5, "legs/lowerlegs-height": 0.36, "legs/*-upperleg-scale-depth": 0.41, "legs/*-upperleg-scale-horiz": -0.12, "legs/*-lowerleg-scale-depth": 0.39, "legs/*-lowerleg-scale-horiz": 0.3, "legs/*-upperleg-muscle": 0.06, "legs/*-upperleg-fat": -0.12, "arms/*-lowerarm-muscle": -0.08, "arms/*-lowerarm-scale-depth": -0.08, "arms/*-lowerarm-scale-horiz": 0.11, "hands/measure-wrist-circ": 0.05, "arms/measure-upperarm-length": 0.25, "arms/measure-lowerarm-length": 0.12, "hands/*-hand-scale": 0.3, "torso/measure-bust-circ": 0.21, "torso/measure-underbust-circ": 0.06, "torso/measure-waist-circ": 0.43, "torso/torso-scale-horiz": -0.38, "torso/torso-muscle-dorsi": 0.25, "arms/*-upperarm-shoulder-muscle": -0.31, "arms/*-upperarm-fat": -0.5, "arms/*-upperarm-scale-depth": 0.11, "arms/*-upperarm-scale-horiz": 0.22, "arms/*-lowerarm-fat": -0.11, "breast/breast-point": -0.35, "breast/breast-dist": -0.25})   # (89-61-92 cm at 172 cm, no slider pushed beyond half its way)
# what sets the women's types apart beyond muscle and weight
TYPE = dict(slim={"torso/measure-waist-circ": -.25, "torso/measure-hips-circ": -.35, "torso/measure-bust-circ": -.35, "legs/measure-thigh-circ": -.40, "legs/measure-calf-circ": -.25, "arms/measure-upperarm-circ": -.25},
    muscular={"torso/measure-shoulder-dist": .30, "arms/*-upperarm-muscle": .55, "arms/*-upperarm-shoulder-muscle": .60, "arms/*-lowerarm-muscle": .35, "legs/*-upperleg-muscle": .55, "legs/*-lowerleg-muscle": .45, "torso/measure-waist-circ": .15, "torso/torso-muscle-dorsi": .30},
    heavy={"torso/measure-waist-circ": .61, "torso/measure-hips-circ": .58, "torso/measure-bust-circ": .40, "torso/measure-underbust-circ": .43, "legs/measure-thigh-circ": .54, "legs/measure-knee-circ": .25, "legs/measure-calf-circ": .36, "arms/measure-upperarm-circ": .50, "arms/*-upperarm-fat": .43, "arms/*-lowerarm-fat": .29})
def trim(sex, more={}):
    out = 0
    for n, w in [*FIT[sex].items(), *more.items()]:
        for q in ("lr" if "*" in n else " "): out = out + B.target(n.replace("*", q) + ("-incr" if w > 0 else "-decr")) * abs(w)
    i, j = B.groups["joint-head-2"][0]; return out - out[i:j + 1].mean(0) * (0, 1, 0)   # (the head stays where the faces expect it)
TRIM = {s: trim(s) for s in "mf"}
for sex in "mf":
    for k, (mu, wt) in BODIES[sex].items():
        SHAPE[sex, k] = B.macro(sex, mu, wt, ideal=.75 if sex == "m" else .9, height=.55 if sex == "m" else .52, cup=.5 if sex == "m" else .85, firm=.75 if sex == "m" else .85) + (TRIM[sex] if sex == "m" or k not in TYPE else trim(sex, TYPE[k]))
def seat(v, k):
    """The women's seat: the targets leave it flat and high. Fuller below its middle, a fold under it, less right below the waist."""
    v = v.copy(); q = v[:NBODY]; y = q[:, 1] - B.joint(v, "pelvis")[1]; hx = B.joint(v, "l-upper-leg")[0] * .86; G = lambda t, m, s: np.exp(-((t - m) / s) ** 2); a = np.abs(q[:, 0])
    back = np.clip((.030 - q[:, 2]) / .07, 0, 1); back = back * back * (3 - 2 * back); arm = a < .30; d = {"slim": .024, "heavy": .034, "muscular": .034}.get(k, .031)
    q[:, 2] -= back * arm * (d * G(a, hx, .066) * np.where(y > -.055, G(y, -.055, .066), G(y, -.055, .044)) - .008 * G(y, .060, .035) * G(a, hx * .7, .08) - .006 * G(y, -.150, .030) * G(a, hx, .06))
    return v
for k in BODIES["f"]: SHAPE["f", k] = seat(SHAPE["f", k], k)
M = {s: SHAPE[s, "normal"] for s in "mf"}
if os.environ.get("DUMP"): [np.save(os.environ["DUMP"] + f"/v_{s}.npy", M[s]) for s in "mf"]    # (for measuring the landmarks of the bare head, see faces.py)

# a hand: f = from the knuckle, g = from the middle joint, 1..4 = index .. little finger; th = the ball of the thumb, tp = the thumb itself
HAND = ["f1", "g1", "f2", "g2", "f3", "g3", "f4", "g4", "th", "tp"]
BONES = ["hips", "spine", "chest", "neck", "head", "clavL", "armL", "foreL", "twistL", "handL", *(k + "L" for k in HAND), "clavR", "armR", "foreR", "twistR", "handR", *(k + "R" for k in HAND),
         "thighL", "shinL", "footL", "toeL", "thighR", "shinR", "footR", "toeR"]
PARENT = dict(spine="hips", chest="spine", neck="chest", head="neck")
for s in "LR":
    PARENT.update({"clav" + s: "chest", "arm" + s: "clav" + s, "fore" + s: "arm" + s, "twist" + s: "fore" + s, "hand" + s: "twist" + s, "th" + s: "hand" + s, "tp" + s: "th" + s, **{f"f{i}{s}": "hand" + s for i in range(1, 5)}, **{f"g{i}{s}": f"f{i}{s}" for i in range(1, 5)},
                   "thigh" + s: "hips", "shin" + s: "thigh" + s, "foot" + s: "shin" + s, "toe" + s: "foot" + s})
# where a bone starts: the middle of these joint cubes of the base mesh ("l" is swapped for the right side)
JOINTS = dict(hips=["pelvis"], spine=["spine-4"], chest=["spine-2"], neck=["neck"], head=["head"], clav=["l-clavicle"], arm=["l-shoulder"], fore=["l-elbow"], twist=["l-elbow", "l-hand"], hand=["l-hand"],
              fing=[f"l-finger-{i}-1" for i in (2, 3, 4, 5)], th=["l-finger-1-1"], tp=["l-finger-1-2"], et=["l-finger-1-4"], **{k + str(i): [f"l-finger-{i + 1}-{j}"] for i in range(1, 5) for k, j in (("f", 1), ("g", 2), ("e", 4))}, thigh=["l-upper-leg"], shin=["l-knee"], foot=["l-ankle"], toe=["l-toe-2-1", "l-toe-3-1"],
              mouth=["mouth"], lid=["l-eye"], crown=["head-2"])
_fu = lambda k: np.abs(B.target(os.path.join(os.path.abspath(SRC), "faceunits01/targets/faceunits", k + ".target"))).max(1)
_c = lambda d: [int(i) for i in np.where((d > d[:NBODY].max() * .8) & (np.arange(NV) < NBODY) & (np.abs(M["m"][:, 0]) < .03))[0]]
LIPS = _c(_fu("mouthUpperUpLeft") + _fu("mouthUpperUpRight")) + _c(_fu("mouthLowerDownLeft") + _fu("mouthLowerDownRight"))   # the joint cube of the mouth sits too high
def cubes(names, side):
    if names == ["mouth"]: return LIPS
    out = []
    for n in names:
        if side == "R": n = n.replace("l-", "r-", 1)
        a, b = B.groups["joint-" + n][0]; out += range(a, b + 1)
    return out
def bone_of(n):
    s = ""
    if n[-2:] in (".L", ".R"): s = n[-1]; n = n[:-2]
    if n in ("root", "pelvis", "spine05"): return "hips"
    if n in ("spine04", "spine03"): return "spine"
    if n in ("spine02", "spine01", "breast"): return "chest"
    if n.startswith("neck"): return "neck"
    if n in ("clavicle", "shoulder01"): return "clav" + s
    if n.startswith("upperarm"): return "arm" + s
    if n == "lowerarm01": return "fore" + s
    if n == "lowerarm02": return "twist" + s
    if n.startswith("wrist") or n.startswith("metacarpal"): return "hand" + s
    if n.startswith("finger1"): return ("th" if n.endswith("-1") else "tp") + s
    if n.startswith("finger"): return ("f" if n.endswith("-1") else "g") + str(int(n[6]) - 1) + s
    if n.startswith("upperleg"): return "thigh" + s
    if n.startswith("lowerleg"): return "shin" + s
    if n == "foot": return "foot" + s
    if n.startswith("toe"): return "toe" + s
    return "head"
W = np.zeros((NV, len(BONES)))
for n, lst in B.weights.items():
    k = BONES.index(bone_of(n))
    for i, w in lst: W[int(i), k] += w
lost = W.sum(1) < 1e-4
W[lost, BONES.index("head")] = 1
W /= W.sum(1, keepdims=True)
# helpers without weights (skirt, tights, hair ...) take those of the nearest skin
hw = np.where(lost)[0]
skin_faces = [f for (f, _), g in zip(B.faces, B.group) if g == "body"]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "shoulder.py")).read())
def bvh(v, faces): return BVHTree.FromPolygons([Vector(p) for p in v], faces)
SKIN = {s: bvh(M[s], skin_faces) for s in "mf"}
for i in hw:
    if i < NBODY: continue
    loc, no, fi, d = SKIN["f"].find_nearest(Vector(M["f"][i])); f = skin_faces[fi]; W[i] = W[f].mean(0)
# the skirt helper hangs from the hips rather than from each leg on its own
a, b = B.groups["helper-skirt"][0]
for i in range(a, b + 1):
    y = M["f"][i, 1]; hip = B.joint(M["f"], "l-upper-leg")[1]; k = min(1, max(0, (hip - y) / .5)); w = np.zeros(len(BONES)); x = M["f"][i, 0]; r = min(1, max(0, .5 + x / .16))
    w[BONES.index("hips")] = 1 - .75 * k; w[BONES.index("thighL")] = .75 * k * r; w[BONES.index("thighR")] = .75 * k * (1 - r); W[i] = w

def normals(v, faces):
    n = np.zeros_like(v)
    for f in faces:
        p = v[f]; c = np.cross(p[2] - p[0], p[3 if len(f) > 3 else 1] - p[1] if len(f) > 3 else p[2] - p[1])
        for i in f: n[i] += c
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
all_faces = [f for (f, _), g in zip(B.faces, B.group) if not g.startswith("joint")]
NOR = {s: normals(M[s], all_faces) for s in "mf"}
nbr = [set() for _ in range(NV)]
for f in all_faces:
    for i, q in enumerate(f): nbr[q].add(f[i - 1]); nbr[f[i - 1]].add(q)

# ---------- pictures ----------
def load(p):
    im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)
def resize(a, n):
    h, w = a.shape[:2]
    while h >= n * 2 and h % 2 == 0 and w % 2 == 0: a = (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4; h, w = a.shape[:2]
    if h == n and w == n: return a
    y = np.linspace(0, h - 1, n); x = np.linspace(0, w - 1, n); y0 = y.astype(int); x0 = x.astype(int); y1 = np.minimum(y0 + 1, h - 1); x1 = np.minimum(x0 + 1, w - 1); fy = (y - y0)[:, None, None]; fx = (x - x0)[None, :, None]
    return a[y0][:, x0] * (1 - fy) * (1 - fx) + a[y0][:, x1] * (1 - fy) * fx + a[y1][:, x0] * fy * (1 - fx) + a[y1][:, x1] * fy * fx
def save(name, a, q=82):
    if a.shape[2] == 3: a = np.concatenate([a, np.ones(a.shape[:2] + (1,), a.dtype)], 2)
    im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel())
    im.filepath_raw = f"{OUT}/{name}.webp"; im.file_format = "WEBP"; im.save(quality=q); bpy.data.images.remove(im)
def blur(a, r):
    for ax in (0, 1):
        c = np.cumsum(np.concatenate([np.take(a, range(-r - 1, 0), ax), a, np.take(a, range(0, r), ax)], ax), ax); n = a.shape[ax]
        a = (np.take(c, range(2 * r + 1, n + 2 * r + 1), ax) - np.take(c, range(0, n), ax)) / (2 * r + 1)
    return a
def close(a, r):
    """Fills thin dark marks (grows the light, then shrinks it again)."""
    for op in (np.maximum, np.minimum):
        for ax in (0, 1):
            for k in (1, 2, 4, 8, 16):
                if k <= r: a = op(op(a, np.roll(a, k, ax)), np.roll(a, -k, ax))
    return a
def raster(vt, faces, val, n):
    """val per face -> picture (n x n), -1 where nothing lies; grown a little over the seams."""
    im = np.full((n, n), -1, int)
    for ft, k in zip(faces, val):
        p = vt[ft] * n
        for t in ((0, 1, 2), (0, 2, 3)) if len(ft) > 3 else ((0, 1, 2),):
            q = p[list(t)]; x0, y0 = np.floor(q.min(0)).astype(int); x1, y1 = np.ceil(q.max(0)).astype(int); x0 = max(0, x0); y0 = max(0, y0); x1 = min(n - 1, x1); y1 = min(n - 1, y1)
            if x1 < x0 or y1 < y0: continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
            if abs(d) < 1e-9: continue
            u = ((X - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (Y - q[0, 1])) / d; v = ((q[1, 0] - q[0, 0]) * (Y - q[0, 1]) - (X - q[0, 0]) * (q[1, 1] - q[0, 1])) / d
            m = (u >= -.02) & (v >= -.02) & (u + v <= 1.02); im[y0:y1 + 1, x0:x1 + 1][m] = k
    for _ in range(6):
        for ax, st in ((0, 1), (0, -1), (1, 1), (1, -1)): r = np.roll(im, st, ax); m = im < 0; im[m] = r[m]
    return im
lum = lambda a: a[..., 0] * .3 + a[..., 1] * .59 + a[..., 2] * .11

# ---------- pieces ----------
SLOTS = ["skin", "keep", "top", "bottom", "blazer", "shirt", "tie", "button", "shoe", "sole", "sock", "hair", "brow", "beard", "hat", "hatDark", "metal", "frame", "lens", "topDark"]
SI = {s: i for i, s in enumerate(SLOTS)}
parts, texs = [], {}

class Piece:
    """Vertices bound to the base mesh, faces with their own uv corners, a colour slot per face."""
    def __init__(s, idx, w, off, scale, vt, faces, slot=None):
        s.idx, s.w, s.off, s.scale, s.vt, s.faces = idx, w, off, scale, vt, faces; s.slot = slot if slot is not None else [0] * len(faces); s.delete = set(); s.tex = {}
    def at(s, body):
        sc = np.array([abs(body[a, i] - body[b, i]) * 10 / d for i, (a, b, d) in enumerate(s.scale)]); return (body[s.idx] * s.w[..., None]).sum(1) + s.off * .1 * sc
    def keep(s, fn):
        k = [i for i in range(len(s.faces)) if fn(i)]; s.faces = [s.faces[i] for i in k]; s.slot = [s.slot[i] for i in k]; return s.tidy()
    def tidy(s):
        used = sorted({q for f, _ in s.faces for q in f}); new = {q: i for i, q in enumerate(used)}; s.idx, s.w, s.off = s.idx[used], s.w[used], s.off[used]; s.faces = [([new[q] for q in f], t) for f, t in s.faces]; return s
FILES = {}
for f in glob.glob(SRC + "/**/*.mhclo", recursive=True): FILES[f.split("/")[-2]] = f
def cloth(name):
    c = Cloth(FILES[name]); p = Piece(c.idx, c.w, c.off, c.scale, c.vt, c.faces); p.delete = c.delete; p.tex = c.tex; p.name = name; return p
def comps(p):
    par = list(range(len(p.idx)))
    def fd(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for f, _ in p.faces:
        for q in f[1:]: par[fd(q)] = fd(f[0])
    return [fd(f[0]) for f, _ in p.faces]
def split(p, sex, rule):
    """rule(info) -> slot name or None (leave out), for every connected component: info = y0, y1, x, n, col."""
    v = p.at(M[sex]); r = comps(p); img = load(p.tex["diffuse"]) if "diffuse" in p.tex else None; g = {}
    for i, k in enumerate(r): g.setdefault(k, []).append(i)
    out = {}
    for k, fs in g.items():
        q = v[sorted({a for i in fs for a in p.faces[i][0]})]; col = None
        if img is not None: u = np.array([p.vt[p.faces[i][1]].mean(0) for i in fs]) % 1; col = img[(u[:, 1] * (img.shape[0] - 1)).astype(int), (u[:, 0] * (img.shape[1] - 1)).astype(int), :3].mean(0)
        out[k] = rule(dict(y0=q[:, 1].min(), y1=q[:, 1].max(), x=q[:, 0].mean(), n=len(fs), col=col, z=q[:, 2].mean()))
    p.slot = [SI[out[k]] if out[k] else -1 for k in r]; return p.keep(lambda i: p.slot[i] >= 0)
def rework(p, sex, cut=None, faces=None, subdiv=0, weld=None):
    """Cuts the piece with planes ((point, normal) in the fitted pose: what lies on the normal's side goes) and / or reduces it; then hangs it on the body again."""
    v = p.at(M[sex]); me = bpy.data.meshes.new("w"); bm = bmesh.new(); uv = bm.loops.layers.uv.new("uv"); sl = bm.faces.layers.int.new("slot"); vs = [bm.verts.new(q) for q in v]
    for (f, t), k in zip(p.faces, p.slot):
        try: bf = bm.faces.new([vs[q] for q in f])
        except ValueError: continue
        bf[sl] = k; bf.smooth = True
        for lp, q in zip(bf.loops, t): lp[uv].uv = p.vt[q]
    if weld:   # an open vent at the back is sewn up: (how far its edges stand from the middle, how far apart they may be)
        q = [q for q in bm.verts if q.is_boundary and abs(q.co.x) < weld[0] and q.co.z < -.02 and q.co.y < Jm("spine-3", sex)[1]]
        for i in q: i.co.x = 0
        bmesh.ops.remove_doubles(bm, verts=q, dist=weld[1])
    for co, no, *wide in cut or []:   # (wide: only what lies that near to the middle, so the sleeves stay)
        fs = [f for f in bm.faces if not wide or all(abs(q.co.x) < wide[0] for q in f.verts)]; bmesh.ops.bisect_plane(bm, geom=list({q for f in fs for q in f.verts}) + list({q for f in fs for q in f.edges}) + fs, plane_co=co, plane_no=no, clear_outer=True)
    if cut: bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(me); bm.free()
    if faces and len(me.polygons) > faces or subdiv:
        ob = bpy.data.objects.new("w", me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        if subdiv: m = ob.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = subdiv
        else: m = ob.modifiers.new("d", "DECIMATE"); m.ratio = faces * 2 / max(1, sum(len(q.vertices) - 2 for q in me.polygons)); m.use_collapse_triangulate = False
        me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); me = me2
    nv = np.array([tuple(q.co) for q in me.vertices]); vt, fc, sls = [], [], []; lu = me.uv_layers[0].data; at = me.attributes["slot"].data
    uvi = {}
    for q in me.polygons:
        t = []
        for li in q.loop_indices: k = (round(lu[li].uv[0], 5), round(lu[li].uv[1], 5)); t.append(uvi.setdefault(k, len(uvi)))
        fc.append((list(q.vertices), t)); sls.append(at[q.index].value)
    vt = np.array(list(uvi)); bpy.data.meshes.remove(me)
    from mathutils.kdtree import KDTree
    kd = KDTree(len(v)); [kd.insert(Vector(q), i) for i, q in enumerate(v)]; kd.balance(); body = M[sex]; idx = np.zeros((len(nv), 3), int); w = np.zeros((len(nv), 3)); sc = np.array([abs(body[a, i] - body[b, i]) * 10 / d for i, (a, b, d) in enumerate(p.scale)])
    for i, q in enumerate(nv): _, k, _ = kd.find(Vector(q)); idx[i] = p.idx[k]; w[i] = p.w[k]
    off = (nv - (body[idx] * w[..., None]).sum(1)) / .1 / sc; o = Piece(idx, w, off, p.scale, vt, fc, sls); o.delete, o.tex, o.name = p.delete, p.tex, p.name; return o
def hang(v, sex, faces, vt, slot, region=None):
    """Free geometry -> a piece: every vertex is tied to the nearest skin triangle (of `region`, a test on the base vertex)."""
    fs = [t for f in skin_faces if region is None or all(region(q) for q in f) for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]; T = bvh(M[sex], fs); idx = np.zeros((len(v), 3), int); w = np.zeros((len(v), 3)); body = M[sex]
    for i, q in enumerate(v):
        loc, no, fi, d = T.find_nearest(Vector(q)); f = fs[fi]; a, b, c = (body[k] for k in f); e0, e1, e2 = b - a, c - a, np.array(loc) - a; d00, d01, d11, d20, d21 = e0 @ e0, e0 @ e1, e1 @ e1, e2 @ e0, e2 @ e1; den = d00 * d11 - d01 * d01 or 1; y = (d11 * d20 - d01 * d21) / den; z = (d00 * d21 - d01 * d20) / den
        idx[i] = f; w[i] = (1 - y - z, y, z)
    sc = [(NO_SCALE[0], NO_SCALE[1], 1)] * 3; one = [(a, b, abs(body[a, i] - body[b, i]) * 10) for i, (a, b) in enumerate(HEADREF)]
    off = (v - (body[idx] * w[..., None]).sum(1)) / .1; return Piece(idx, w, off, one, np.asarray(vt, float), faces, slot)
HEADREF = [(5399, 11998), (791, 881), (962, 5320)]   # three measures across the head (x, y, z), as MakeClothes uses them
NO_SCALE = (0, 1)

def cover(p, sex, reach=.09, erode=2):
    """Which vertices of the base mesh (helpers too) lie hidden under this piece."""
    v = p.at(M[sex]); T = bvh(v, [f for f, _ in p.faces]); hit = np.zeros(NV, bool)
    for i in range(NV):
        n = NOR[sex][i]
        if not n.any(): continue
        o = Vector(M[sex][i]) - Vector(n) * .02; loc, no, fi, d = T.ray_cast(o, Vector(n), reach + .02)
        hit[i] = loc is not None
    global RAW; RAW = hit.copy()
    for _ in range(erode): hit = np.array([hit[i] and all(hit[q] for q in nbr[i]) for i in range(NV)])
    return hit

def picture(name, p, size=1024, contrast=1., flat=(), nsize=None, ao=True, alpha=False, least=.25, bump=None, smooth=0):
    """The piece's texture without its colour (the browser paints it): brightness relative to the average of each colour slot; and its normal map."""
    texs[name] = dict(n=False)
    nt = p.tex.get("normalmap") or p.tex.get("bump"); has = False
    if ONLY == "notex": texs[name]["n"] = os.path.exists(f"{OUT}/{name}_n.webp"); return name
    img = load(p.tex["diffuse"]); 
    if img.shape[0] != img.shape[1] or img.shape[0] > 2048: img = resize(img, min(2048, max(img.shape[0], img.shape[1])))
    n = size; a = resize(img, n); al = a[..., 3:4].copy() if alpha else np.ones((n, n, 1), np.float32); L = lum(a)
    reg = raster(p.vt, [t for _, t in p.faces], p.slot, n)
    for k in set(p.slot):
        if SLOTS[k] in flat: L[reg == k] = .5
    if ao and "aomap" in p.tex:
        A = resize(load(p.tex["aomap"]), n)[..., 0]
        if flat: A = blur(close(A, n // 64)[..., None], n // 128)[..., 0] ** .4    # the prints on the shirts are in there too
        L = L * A
    g = np.ones((n, n), np.float32) * .85
    for k in set(p.slot):
        m = reg == k
        if not m.any(): continue
        l = L[m]; mean = np.median(l); x = l / max(mean, .02)
        g[m] = np.clip(1 + (x - 1) * contrast, least, 1.35)
    if smooth: g = blur(g[..., None], smooth)[..., 0]
    g = np.clip(g / 1.25, 0, 1)
    save(name, np.concatenate([np.repeat(g[..., None], 3, 2), al], 2), 84)
    if nt:
        t = resize(load(nt), nsize or n)
        if abs(float(t[..., 0].mean() - t[..., 2].mean())) < .08: h = lum(t); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * (bump or 3); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * (bump or 3); z = 1 / np.sqrt(1 + gx * gx + gy * gy); t = np.stack([.5 - gx * z / 2, .5 - gy * z / 2, .5 + z / 2], 2)
        save(name + "_n", t[..., :3], 88); has = True
    texs[name]["n"] = has; return name

def add(name, p, tex=None, mat="cloth", sex="m", cov=None, delete=None, face=False, shell=None, bare=None, **o):
    hide = np.zeros(NV, bool); near = np.zeros(NV, bool)
    if cov is not None: hide |= cov; near |= RAW; near |= np.array([any(near[q] for q in nbr[i]) for i in range(NV)])
    if bare is not None: near[M[sex][:, 1] > bare] = False   # (next to a strap the skin does not give way, or the strap would float)
    if delete: hide[[i for i in delete if i < NV]] = True
    parts.append(dict(name=name, p=p, tex=tex, mat=mat, hide=hide, near=near, face=face, shell=shell, **o)); print(f"piece {name:16s} v{len(p.idx):6d} f{len(p.faces):6d} hides {int(hide.sum()):6d} tex {tex}")

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wardrobe.py")).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "faces.py")).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "clothes.py")).read())

# ---------- writing ----------
blobs, at = [], 0
def blob(kind, a):
    global at
    a = np.ascontiguousarray(a, dtype=dict(u8="<u1", i8="<i1", u16="<u2", i16="<i2", u32="<u4")[kind]); raw = a.tobytes(); raw += b"\0" * (-len(raw) % 4); blobs.append(raw); r = [kind, at, a.size]; at += len(raw); return r
def top4(w):
    o = np.argsort(-w, 1)[:, :4]; v = np.take_along_axis(w, o, 1); v = v / v.sum(1, keepdims=True); q = np.round(v * 255).astype(int); q[:, 0] += 255 - q.sum(1); return o, q
Q = 16000
def tri(faces): return [t for f in faces for t in ([(f[0], f[1], f[2]), (f[0], f[2], f[3])] if len(f) > 3 else [(f[0], f[1], f[2])])]
def render_mesh(faces, vt):
    """(vertex, uv) corners -> unique render vertices"""
    m, src, uv, ix = {}, [], [], []
    for f, t in faces:
        r = []
        for a, b in zip(f, t):
            k = (a, round(float(vt[b][0]), 5), round(float(vt[b][1]), 5))
            if k not in m: m[k] = len(src); src.append(a); uv.append(vt[b])
            r.append(m[k])
        ix += tri([r])
    return np.array(src), np.array(uv), np.array(ix)
def sparse(d, eps=2.5e-5):
    i = np.where(np.abs(d).max(1) > eps)[0]; return dict(i=blob("u16", i), d=blob("i16", np.round(d[i] * 32000 * 2)))    # 1/64000 m
head = dict(q=Q, bones=BONES, parent=[BONES.index(PARENT[b]) if b in PARENT else -1 for b in BONES], slots=SLOTS, tex=texs, joints={}, shapes={}, race={}, faces={}, units={}, parts=[])
for k, names in JOINTS.items():
    for s in ("L", "R") if any(n.startswith("l-") for n in names) else ("",): head["joints"][k + s] = cubes(names, s)
for (s, k), v in SHAPE.items(): head["shapes"][s + ":" + k] = blob("i16", np.round(v * Q))
for s in "mf":
    G = "male" if s == "m" else "female"
    for r in ("african",): head["race"][s + ":" + r] = sparse((B.target(f"macrodetails/{r}-{G}-young") - B.target(f"macrodetails/caucasian-{G}-young")) * np.clip(1 - hd_ - nk_, 0, 1)[:, None], 1e-4)
    head["race"][s + ":old"] = sparse((B.macro(s, .55, .45, old=1, ideal=.62, height=.55 if s == "m" else .52, firm=.75) - B.macro(s, .55, .45, ideal=.62, height=.55 if s == "m" else .52, firm=.75)) * (np.arange(NV) >= 0)[:, None], 1e-4)
for (sx, i), f in FITS.items(): head["faces"][sx + str(i)] = sparse(f)
NECK = {s: np.where(M[s][:, 1] < M[s][LIPS].mean(0)[1] - .052, np.clip(spread(SEEN[s] == 1, 5) * 2 - 1, 0, 1), 1) for s in "mf"}   # below the chin the picture fades out softly
head["front"] = {s: dict(at=FACE_AT[s], side=SIDE, seen=blob("u8", np.round(np.where(SEEN[s] == 2, 1, NECK[s] * SEEN[s] * smooth(NOR[s][:, 2], .10, .42)) * 255))) for s in "mf"}    # where the picture of the face lies
for k, d in UNITS.items(): head["units"][k] = sparse(d * (1 - np.clip(spread(SCs, 3) * 2.5, 0, 1))[:, None])    # the scalp stays under its hair
o, q = top4(W); head["joint4"], head["weight4"] = blob("u8", o), blob("u8", q)
bf = [(f, t) for (f, t), g in zip(B.faces, B.group) if g == "body"]
src, uv, ix = render_mesh(bf, B.vt); hw = W[:, BONES.index("head")] + W[:, BONES.index("neck")]
isface = np.array([min(hw[src[t]]) > .5 for t in ix]); head["skin"] = dict(src=blob("u16", src), uv=blob("u16", np.round(np.clip(uv, 0, 1) * 65535)), head=blob("u16", ix[isface]), body=blob("u16", ix[~isface]))
for P in parts:
    p = P["p"]; src, uv, ix = render_mesh(p.faces, p.vt); slot = np.zeros(len(src), int); pos = {}
    k = 0
    # a slot per render vertex (a vertex shared by two slots is doubled)
    faces2, slots2 = [], []
    for (f, t), sl in zip(p.faces, p.slot): faces2.append((f, t, sl))
    m, src, uv, slot, ix = {}, [], [], [], []
    for f, t, sl in faces2:
        r = []
        for a, b in zip(f, t):
            key = (a, round(float(p.vt[b][0]), 5), round(float(p.vt[b][1]), 5), sl)
            if key not in m: m[key] = len(src); src.append(a); uv.append(p.vt[b]); slot.append(sl)
            r.append(m[key])
        ix += tri([r])
    uv = np.array(uv); src = np.array(src); umin = np.floor(uv.min()); umax = max(1, np.ceil(uv.max() - umin))
    w = (W[p.idx] * np.clip(p.w, 0, None)[..., None]).sum(1); w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
    if P.get("wt") is not None: w = P["wt"]
    if P.get("bone"): w[:] = 0; w[:, BONES.index(P["bone"])] = 1
    jo, we = top4(w); d = dict(name=P["name"], mat=P["mat"], tex=P["tex"], n=len(src), src=blob("u16", src), uv=blob("u16", np.round((uv - umin) / umax * 65535)), uvs=float(umax), slot=blob("u8", slot), idx=blob("u16", np.array(ix)),
        bi=blob("u16", p.idx), bw=blob("i16", np.round(np.clip(p.w, -3.9, 3.9) * 8192)), bo=blob("i16", np.round(np.clip(p.off * .1, -1, 1) * Q)), scale=[[int(a), int(b), round(float(c), 5)] for a, b, c in p.scale], jo=blob("u8", jo), we=blob("u8", we), hide=blob("u8", np.packbits(P["hide"], bitorder="little")), near=blob("u8", np.packbits(P["near"], bitorder="little")))
    if P["face"]: d["face"] = 1
    if P.get("lock"): q_ = P["lock"]; d["hn"] = blob("i8", np.round(q_["n"][src] * 127)); d["ht"] = blob("i8", np.round(q_["t"][src] * 127)); d["hs"] = blob("u8", np.round(np.clip(q_["s"][src], 0, 1) * 255))
    if P["shell"] is not None: d["shell"] = blob("u8", np.round(np.asarray(P["shell"])[src] * 255))
    for k in ("rough", "under", "sock", "sheen", "double", "metal", "lift", "bald"):
        if k in P: d[k] = P[k]
    head["parts"].append(d)
hj = json.dumps(head, separators=(",", ":")).encode(); hj += b" " * (-(len(hj) + 4) % 4)
raw = struct.pack("<I", len(hj)) + hj + b"".join(blobs)
open(OUT + "/people.bin.gz", "wb").write(gzip.compress(raw, 9, mtime=0))
print(f"people.bin.gz {os.path.getsize(OUT + '/people.bin.gz') / 1e6:.2f} MB ({len(raw) / 1e6:.1f} raw), {len(parts)} pieces, pictures {sum(os.path.getsize(f) for f in glob.glob(OUT + '/*.webp')) / 1e6:.2f} MB in {len(glob.glob(OUT + '/*.webp'))}")
