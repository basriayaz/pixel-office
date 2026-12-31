# Folds, seams and fabric of the clothes. An image model was shown every garment (front and back, plain grey, see RENDER) and
# drew the real one in the same outline; here that picture is laid back on the garment and becomes its brightness and its relief.
# Run by build_people.py, after wardrobe.py.  RENDER=folder: writes the plain garments for the image model and stops.
CLOTHES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clothes"); CPX = 768
_place = json.load(open(CLOTHES + "/where.json")) if os.path.exists(CLOTHES + "/where.json") else {}
for _k in SEWN: _place.pop(_k, None)   # (sewn from a pattern: they bring their own pictures)
WOMENS = ("dress", "skirt", "longskirt")
def body_of(name): return "f" if name.endswith(".f") or name in WOMENS else "m"
def quads(p): return np.array([(list(f) + [f[-1]])[:4] for f, _ in p.faces]), np.array([(list(t) + [t[-1]])[:4] for _, t in p.faces])

# a tube without sleeves is unrolled afresh: its old picture was stretched where the hem was let down
for _q in parts:
    if _q["name"] in ("tank.m", "tank.f") and _q["name"] in _place:
        p = _q["p"]; v = p.at(M[body_of(_q["name"])]); z0 = (v[:, 2].min() + v[:, 2].max()) / 2; vt, faces, key = [], [], {}
        for f, _ in p.faces:
            a = [math.atan2(v[i, 0], v[i, 2] - z0) / (2 * math.pi) for i in f]; m = max(a); t = []   # (0 = front, the seam runs down the back)
            for i, x in zip(f, a):
                k = (i, round(x + (m - x > .5), 5))
                if k not in key: key[k] = len(vt); vt.append((k[1], v[i, 1]))
                t.append(key[k])
            faces.append((f, t))
        p.vt = np.array(vt, dtype=np.float64); p.faces = faces

# every picture is filled by the garments that use it
for _t in {q["tex"] for q in parts if q["tex"] and q["name"] in _place}:
    ps = {id(q["p"]): q["p"] for q in parts if q["tex"] == _t}.values(); used = np.concatenate([p.vt[np.unique(np.concatenate([t for _, t in p.faces]))] for p in ps]); lo, hi = used.min(0), used.max(0)
    for p in ps: p.vt = .012 + (p.vt - lo) / (hi - lo) * .976

def render_garments(folder, names):
    from mathutils import Matrix
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x = sc.render.resolution_y = CPX; sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.45, .45, .45, 1)
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co; sun = bpy.data.lights.new("s", "SUN"); sun.energy = 1.6; so = bpy.data.objects.new("s", sun); sc.collection.objects.link(so)
    m = bpy.data.materials.new("m"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs[0].default_value = (.42, .42, .42, 1); b.inputs["Roughness"].default_value = .9; out = {}
    for q in parts:
        if q["name"] not in names: continue
        v = q["p"].at(M[body_of(q["name"])]); lo, hi = v.min(0), v.max(0); c = (lo + hi) / 2; size = max(hi[0] - lo[0], hi[1] - lo[1]) * 1.08
        me = bpy.data.meshes.new("x"); me.from_pydata([tuple(a) for a in v], [], [f for f, _ in q["p"].faces]); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(m); o = bpy.data.objects.new("x", me); sc.collection.objects.link(o); cam.ortho_scale = size
        for side in "fb":
            turn = Matrix.Rotation(math.pi if side == "b" else 0, 4, "Y"); co.matrix_world = Matrix.Translation(Vector(tuple(c))) @ turn @ Matrix.Translation((0, 0, 3)); so.matrix_world = turn @ Matrix.Rotation(-.7, 4, "X"); sc.render.filepath = f"{folder}/{q['name']}_{side}.png"; bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(o); out[q["name"]] = dict(c=[round(float(a), 5) for a in c[:2]], size=round(float(size), 5))
    json.dump(out, open(folder + "/where.json", "w"))
if os.environ.get("RENDER"): render_garments(os.environ["RENDER"], os.environ["WANT"].split(",")); sys.exit(0)

def soft(a, r):
    for _ in range(3): a = blur(a[..., None] if a.ndim == 2 else a, max(1, int(r / 1.7)))
    return a[..., 0]
def spill(a, m, rs):
    """Carries what lies inside m over its edge."""
    out = a * m; done = m.astype(np.float32)
    for r in rs: w = soft(done, r); b = soft(out * done, r) / np.maximum(w, 1e-4); new = (done < .5) & (w > .02); out = np.where(new, b, out); done = np.where(new, 1, done)
    return out
def texels(uv, faces, attr, n):
    im = np.zeros((n, n, attr.shape[-1]), np.float32); hit = np.zeros((n, n), bool)
    for ft, at_ in zip(faces, attr):
        p = uv[ft] * n
        for t in ((0, 1, 2), (0, 2, 3)):
            q = p[list(t)]; d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
            if abs(d) < 1e-6: continue
            x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int), n - 1)
            if x1 < x0 or y1 < y0: continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); u = ((X - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (Y - q[0, 1])) / d; v = ((q[1, 0] - q[0, 0]) * (Y - q[0, 1]) - (X - q[0, 0]) * (q[1, 1] - q[0, 1])) / d
            m = (u >= -.001) & (v >= -.001) & (u + v <= 1.001); im[y0:y1 + 1, x0:x1 + 1][m] = (at_[t[0]] * (1 - u - v)[..., None] + at_[t[1]] * u[..., None] + at_[t[2]] * v[..., None])[m]; hit[y0:y1 + 1, x0:x1 + 1] |= m
    return im, hit
def look_up(a, x, y):
    h, w = a.shape; x = np.clip(x, 0, w - 1.001); y = np.clip(y, 0, h - 1.001); x0 = x.astype(int); y0 = y.astype(int); fx = x - x0; fy = y - y0
    return a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x0 + 1] * fx * (1 - fy) + a[y0 + 1, x0] * (1 - fx) * fy + a[y0 + 1, x0 + 1] * fx * fy
SMOOTH = ("pants_m", "cargo", "trousers_m", "suit_m")   # straighter cloth: its folds are drawn more quietly
FOLD, RELIEF = .80, 5.   # how dark the folds are drawn, how deep they feel
def wear(tex, n=1024):
    L = np.zeros((n, n), np.float32); on = np.zeros((n, n), bool)
    for q in parts:
        if q["tex"] != tex or q["name"] not in _place: continue
        p, W_ = q["p"], _place[q["name"]]; v = p.at(M[body_of(q["name"])]); f, t = quads(p); nr = normals(v, [list(dict.fromkeys(a)) for a in f]); A, hit = texels(p.vt, t, np.concatenate([v[f], nr[f], np.repeat(np.array(p.slot)[:, None], 4, 1)[..., None]], 2), n)
        im = lum(load(f"{CLOTHES}/{q['name']}.webp")); halves = []
        for k in (0, 1):
            g = im[:, k * CPX:(k + 1) * CPX]; bg = np.median(g[-14:]); m = (soft((np.abs(g - bg) > .045).astype(np.float32), 3) > .8).astype(np.float32); g = spill(g, m, (2, 5, 12, 30, 80)); halves.append(g / np.maximum(soft(g, 50), .05))   # (without the broad light of the photograph)
        x = (A[..., 0] - W_["c"][0]) / W_["size"] * CPX; y = CPX / 2 + (A[..., 1] - W_["c"][1]) / W_["size"] * CPX; k = np.clip(A[..., 5] * 1.6 + .5, 0, 1); k = k * k * (3 - 2 * k)
        l = look_up(halves[0], CPX / 2 + x, y) * k + look_up(halves[1], CPX / 2 - x, y) * (1 - k); sl = np.round(A[..., 6]).astype(int)
        for s in set(sl[hit]): m = hit & (sl == s); l[m] /= max(.05, np.median(l[m]))
        k = np.clip(np.abs(A[..., 5]) / .42, 0, 1); l = 1 + (l - 1) * (.18 + .82 * k * k * (3 - 2 * k))   # (what the camera saw only edge-on is mostly shadow)
        L[hit] = l[hit]; on |= hit
    L = spill(L, on, (2, 4, 8, 16)); L = np.where(L > 0, L, 1); g = np.clip(1 + (L - 1) * (FOLD if tex not in SMOOTH else FOLD * .68), .35, 1.25) / 1.25; save(tex, np.repeat(g[..., None], 3, 2), 80)
    h = np.clip(soft(L, 1.2) * .5 + soft(L, 4) * 1.6, 0, 3); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * RELIEF; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * RELIEF; z = 1 / np.sqrt(1 + gx * gx + gy * gy)
    save(tex + "_n", np.stack([.5 - gx * z / 2, .5 - gy * z / 2, .5 + z / 2], 2), 80); print("photo", tex, round(float(on.mean()), 2))
for _t in sorted({q["tex"] for q in parts if q["tex"] and q["name"] in _place}):
    if ONLY != "notex" or os.environ.get("CLOTHES"): wear(_t)
    texs[_t]["n"] = True
