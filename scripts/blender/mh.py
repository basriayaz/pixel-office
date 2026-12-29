"""Reads MakeHuman data (all of it CC0): the base mesh, shape targets, rig weights and fitted clothes (.mhclo). Units here: metres, y up, z forward."""
import gzip, json, os, re
import numpy as np

NV = 19158          # vertices of the base mesh with its helpers
NBODY = 13380       # the visible body comes first

class Base:
    def __init__(s, data):
        s.data = data
        v, vt, faces, group, g = [], [], [], [], ""
        for line in open(os.path.join(data, "3dobjs/base.obj")):
            p = line.split()
            if not p: continue
            if p[0] == "v": v.append([float(x) for x in p[1:4]])
            elif p[0] == "vt": vt.append([float(x) for x in p[1:3]])
            elif p[0] == "g": g = p[1]
            elif p[0] == "f":
                c = [q.split("/") for q in p[1:]]; faces.append(([int(q[0]) - 1 for q in c], [int(q[1]) - 1 for q in c])); group.append(g)
        s.v = np.array(v) * .1; s.vt = np.array(vt); s.faces = faces; s.group = group
        s.groups = json.load(open(os.path.join(data, "mesh_metadata/basemesh_vertex_groups.json")))
        s.weights = json.load(open(os.path.join(data, "rigs/standard/weights.default.json")))["weights"]
        s._t = {}
    def target(s, name):
        """A target as a dense array of offsets (metres). `name` is a path below data/targets without extension, or an absolute file."""
        if name in s._t: return s._t[name]
        f = name if os.path.isabs(name) else os.path.join(s.data, "targets", name + ".target.gz")
        op = gzip.open if f.endswith(".gz") else open; d = np.zeros((NV, 3))
        for line in op(f, "rt"):
            if line[:1] in "#\n\"": continue
            p = line.split()
            if len(p) >= 4: d[int(p[0])] = [float(x) * .1 for x in p[1:4]]
        s._t[name] = d; return d
    def joint(s, v, name):
        a, b = s.groups["joint-" + name][0]; return v[a:b + 1].mean(0)
    def macro(s, sex, muscle, weight, race=dict(caucasian=1), old=0, height=.5, ideal=.5, cup=.5, firm=.6):
        """The shape MakeHuman's main sliders make: 0..1 each, .5 is average."""
        def tri(x, lo, mid, hi): return [(lo, max(0, 1 - 2 * x)), (mid, 1 - abs(2 * x - 1)), (hi, max(0, 2 * x - 1))]
        v = s.v.copy(); G = "male" if sex == "m" else "female"
        for age, wa in (("young", 1 - old), ("old", old)):
            if wa <= 0: continue
            for r, wr in race.items(): v += s.target(f"macrodetails/{r}-{G}-{age}") * wr * wa
            for m, wm in tri(muscle, "minmuscle", "averagemuscle", "maxmuscle"):
                for w, ww in tri(weight, "minweight", "averageweight", "maxweight"):
                    k = wm * ww * wa
                    if k <= 1e-4: continue
                    v += s.target(f"macrodetails/universal-{G}-{age}-{m}-{w}") * k
                    p = f"macrodetails/proportions/{G}-{age}-{m}-{w}-{'idealproportions' if ideal > .5 else 'uncommonproportions'}"
                    if abs(ideal - .5) > .01 and os.path.exists(os.path.join(s.data, "targets", p + ".target.gz")): v += s.target(p) * k * abs(2 * ideal - 1)
                    h = f"macrodetails/height/{G}-{age}-{m}-{w}-{'maxheight' if height > .5 else 'minheight'}"
                    if abs(height - .5) > .01 and os.path.exists(os.path.join(s.data, "targets", h + ".target.gz")): v += s.target(h) * k * abs(2 * height - 1)
                    if sex == "f":
                        for c, wc in tri(cup, "mincup", "averagecup", "maxcup"):
                            for f, wf in tri(firm, "minfirmness", "averagefirmness", "maxfirmness"):
                                b = f"breast/{G}-{age}-{m}-{w}-{c}-{f}"
                                if wc * wf > 1e-4 and os.path.exists(os.path.join(s.data, "targets", b + ".target.gz")): v += s.target(b) * k * wc * wf
        return v

class Cloth:
    """A piece of clothing / hair: each vertex hangs on three vertices of the base mesh (weights) plus an offset that scales with the body."""
    def __init__(s, path):
        s.dir = os.path.dirname(path); s.path = path; s.scale = [(0, 1, 1.)] * 3; s.delete = set(); s.mat = None; bind = []; mode = ""
        obj = None
        for line in open(path, encoding="utf8", errors="replace"):
            p = line.split()
            if not p or (p[0].startswith("#") and mode != "v"): continue
            k = p[0]
            if k.startswith("#"): continue
            if k == "obj_file": obj = " ".join(p[1:])
            elif k == "material": s.mat = " ".join(p[1:])
            elif k in ("x_scale", "y_scale", "z_scale"): s.scale["xyz".index(k[0])] = (int(p[1]), int(p[2]), float(p[3]))
            elif k == "verts": mode = "v"
            elif k == "delete_verts": mode = "d"
            elif mode == "v" and re.match(r"^-?\d", k):
                if len(p) == 1: bind.append([int(k), int(k), int(k), 1, 0, 0, 0, 0, 0])
                elif len(p) >= 9: bind.append([float(x) for x in p[:9]])
                elif len(p) >= 6: bind.append([float(x) for x in p[:6]] + [0, 0, 0])
            elif mode == "d":
                i = 0; q = " ".join(p).replace(" - ", "-").split()
                for r in q:
                    if "-" in r: a, b = r.split("-"); s.delete.update(range(int(a), int(b) + 1))
                    elif r.isdigit(): s.delete.add(int(r))
        b = np.array(bind); s.idx = b[:, :3].astype(int); s.w = b[:, 3:6]; s.off = b[:, 6:9]
        vt, faces = [], []; s.v0 = []
        for line in open(os.path.join(s.dir, obj), encoding="utf8", errors="replace"):
            p = line.split()
            if not p: continue
            if p[0] == "v": s.v0.append([float(x) for x in p[1:4]])
            elif p[0] == "vt": vt.append([float(x) for x in p[1:3]])
            elif p[0] == "f":
                c = [q.split("/") for q in p[1:]]; faces.append(([int(q[0]) - 1 for q in c], [int(q[1]) - 1 if len(q) > 1 and q[1] else 0 for q in c]))
        s.vt = np.array(vt or [[0, 0]]); s.faces = faces
        assert len(s.idx) == len(s.v0), (path, len(s.idx), len(s.v0))
        s.tex = {}
        mp = s.mat and os.path.join(s.dir, s.mat)
        if mp and os.path.exists(mp):
            for line in open(mp, encoding="utf8", errors="replace"):
                p = line.split()
                if len(p) > 1 and p[0].endswith("Texture"): s.tex[p[0][:-7]] = os.path.join(os.path.dirname(mp), " ".join(p[1:]))
    def scales(s, body):
        return np.array([abs(body[a, i] - body[b, i]) * 10 / d for i, (a, b, d) in enumerate(s.scale)])
    def fit(s, body):
        return (body[s.idx] * s.w[..., None]).sum(1) + s.off * .1 * s.scales(body)
