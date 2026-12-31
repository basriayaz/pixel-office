# The sixteen faces. Each one is a portrait of an invented person (faces/*.webp, drawn by an image model: nobody real) with its landmarks (landmarks.json, found by
# macOS Vision, on the portraits and on a front view of the bare base mesh). The mesh is pulled until its landmarks lie on those of the portrait, and the portrait
# becomes the picture of the skin, seen from the front. Run by build_people.py, after wardrobe.py.
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "faces"); LM = json.load(open(FD + "/landmarks.json")); SIDE, FACE_PX = .176, 1024
for s in "mf":   # the bare head stands higher or lower whenever the body below it is changed: the landmarks go with it
    up_ = float(M[s][LIPS].mean(0)[1] - np.mean(LM["mesh"][s]["inner"], 0)[1]); print("face landmarks", s, "moved up by %.1f mm" % (up_ * 1000))
    LM["mesh"][s] = {k: [[q[0], q[1] + up_] for q in v] if isinstance(v, list) and v and isinstance(v[0], list) else v for k, v in LM["mesh"][s].items()}
USE = ["contour", "eyeL", "eyeR", "browL", "browR", "nose", "outer", "inner", "chin"]
def pts(d): d = dict(d); d["chin"] = [d["median"][-1]]; return np.concatenate([np.array(d[k], float).reshape(-1, 2) for k in USE])
KIND = np.concatenate([[k] * (1 if k == "chin" else len(LM["mesh"]["f"][k])) for k in USE])
def pairs(p):
    """which landmark is the mirror image of which"""
    o = np.arange(len(p))
    for k, m in (("eyeL", "eyeR"), ("browL", "browR")): a, b = np.where(KIND == k)[0], np.where(KIND == m)[0]; o[a], o[b] = b, a
    for k, m in (("contour", list(range(16, -1, -1))), ("nose", [0, 7, 6, 5, 4, 3, 2, 1]), ("outer", [6, 5, 4, 3, 2, 1, 0, 13, 12, 11, 10, 9, 8, 7]), ("inner", [2, 1, 0, 5, 4, 3])): q = np.where(KIND == k)[0]; o[q] = q[m]
    return o
def rbf(src, dst, reg=1e-4):
    """smooth 2D displacement that carries src to dst"""
    f = lambda a, b: -np.linalg.norm(a[:, None] - b[None], axis=2); A = f(src, src); A = A - reg * np.eye(len(src)); A = np.block([[A, np.ones((len(src), 1))], [np.ones((1, len(src))), np.zeros((1, 1))]])
    w = np.linalg.solve(A, np.concatenate([dst - src, np.zeros((1, 2))]))
    def at(p):
        out = np.empty((len(p), 2))
        for i in range(0, len(p), 60000): q = p[i:i + 60000]; out[i:i + 60000] = f(q, src) @ w[:-1] + w[-1]
        return out
    return at
def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def visible(sex):
    """how well the front camera sees each vertex: 0 = hidden or turned away"""
    v = M[sex]; T = bvh(v, skin_faces); n = NOR[sex]; o = np.zeros(NV)
    for i in np.where(W[:, BONES.index("head")] + W[:, BONES.index("neck")] > .3)[0]:
        if i < NBODY and n[i, 2] > 0: o[i] = T.ray_cast(Vector(v[i]) + Vector(n[i]) * .0004 + Vector((0, 0, .0006)), Vector((0, 0, 1)), .3)[0] is None
    return o
SEEN = {s: visible(s) for s in "mf"}
for s in "mf": q = M[s][LIPS].mean(0); d = M[s] - q; SEEN[s][(np.arange(NV) < NBODY) & (np.abs(d[:, 0]) < .034) & (np.abs(d[:, 1]) < .012) & (d[:, 2] > -.009 - .48 * np.abs(d[:, 0]))] = 2    # the rolled-in edge of the lips belongs to the lips
hd_, nk_ = W[:, BONES.index("head")], W[:, BONES.index("neck")]
EYEH = {s: np.array([i for a, b in B.groups[f"helper-{s}-eye"] for i in range(a, b + 1)]) for s in "lr"}
MOUTH = np.array([i for k, g in B.groups.items() if k.startswith('helper') and ('teeth' in k or 'tongue' in k) for a, b in g for i in range(a, b + 1)])
def lid_edge(sex, s):
    """vertices on the rim of the eye's opening"""
    v = M[sex]; e = B.joint(v, s + "-eye"); near = [i for i in range(NBODY) if SEEN[sex][i] == 1 and np.linalg.norm(v[i] - e) < .024]; return np.array([i for i in near if any(q < NBODY and not SEEN[sex][q] and np.linalg.norm(v[q] - e) < .022 for q in nbr[i])])
RIM = {(x, s): lid_edge(x, s) for x in "mf" for s in "lr"}; print("lid rims", {k: len(v) for k, v in RIM.items()})
def make_face(sex, i, deep):
    v0 = M[sex] + deep; v = v0.copy(); src = pts(LM["mesh"][sex]); ref = pts(LM["face"][sex + str(i)]) * [1, -1]
    # the eyes' landmarks sit on the rim of the lids
    for nm in ("eyeL", "eyeR"):
        q = np.where(KIND == nm)[0]; s = "l" if src[q, 0].mean() > 0 else "r"; rim = v0[RIM[sex, s]][:, :2]
        for k in q: src[k] = rim[np.linalg.norm(rim - src[k], axis=1).argmin()]
    # portrait -> metres: turned level, scaled and moved onto the mesh
    a, b = ref - ref.mean(0), src - src.mean(0); H = a.T @ b; U, D, Vt = np.linalg.svd(H); Rm = Vt.T @ U.T; k = D.sum() / (a ** 2).sum(); tf = lambda p: (p - ref.mean(0)) @ Rm.T * k + src.mean(0); raw = tf(ref)
    p2 = pairs(src); dst = (raw + raw[p2] * [-1, 1]) / 2; dst[:, 0] -= (dst[:, 0] + dst[p2, 0]).mean() / 2; srcs = (src + src[p2] * [-1, 1]) / 2
    # points that lie on top of each other (the two sides of a closed mouth) must move together, or the lips would tear
    for _ in range(3):
        cl = np.linalg.norm(srcs[:, None] - srcs[None], axis=2) < .0022; dst = np.array([dst[c].mean(0) for c in cl])
    top = v0[hd_ > .9][:, 1].max(); cy = srcs[KIND == "chin"][0, 1]; far = np.array([[0, top], [.05, top - .02], [-.05, top - .02], [.085, top - .09], [-.085, top - .09], [0, cy - .09], [.07, cy - .08], [-.07, cy - .08]])
    move = rbf(np.concatenate([srcs, far]), np.concatenate([dst, far]), 2e-4); d = move(v0[:, :2]); e = B.joint(v0, "l-eye")
    g = np.clip(hd_ + nk_, 0, 1) * (.35 + .65 * smooth(v0[:, 2], e[2] - .16, e[2] - .07)) * smooth(v0[:, 1], cy - .085, cy - .02); v[:, :2] += d * g[:, None]
    for s in "lr":
        c = B.joint(v0, s + "-eye"); r0, r1 = v0[RIM[sex, s]], v[RIM[sex, s]]; sc = np.ptp(r1[:, 0]) / np.ptp(r0[:, 0]); c1 = c + [*(r1.mean(0) - r0.mean(0))[:2], 0]; w = v0 - c; r = np.linalg.norm(w, axis=1); near = np.where((r < .034) & (hd_ > .5) & (v0[:, 2] > c[2] - .004))[0]
        u = v[near] - c1; z = np.sqrt(np.maximum((r[near] * sc) ** 2 - u[:, 0] ** 2 - u[:, 1] ** 2, 1e-9)); f = (1 - smooth(r[near], .0145, .026)); v[near, 2] += (c1[2] + z - v[near, 2]) * f
        h = EYEH[s]; v[h] = c1 + (v0[h] - c) * sc
        print(sex + str(i), s, "eye x%.2f" % sc, "moved", np.round((c1 - c) * 1000, 1), end=" ")
    print("max", round(float(np.abs(d[hd_ > .9]).max() * 1000), 1), "mm")
    # teeth and tongue go with the line between the lips, as one hard thing
    il = KIND == "inner"; mv = (dst[il] - srcs[il]).mean(0); h = MOUTH; c = v0[h].mean(0); v[h] = c + (v0[h] - c) * [min(1.06, max(.94, np.ptp(dst[il][:, 0]) / np.ptp(srcs[il][:, 0]))), 1, 1] + [mv[0], mv[1] - .0012, .0004]
    return v - M[sex], (srcs, dst, raw, tf, ref, Rm, k, src)
def face_picture(sex, i, fit, off):
    srcs, dst, raw, tf, ref, Rm, k, src = fit; im = load(f"{FD}/{sex}{i}.webp")[..., :3][::-1]; n = FACE_PX; v = M[sex] + off; c = FACE_AT[sex]
    x, y = np.meshgrid((np.arange(n) + .5) / n - .5, (np.arange(n) + .5) / n - .5); P = np.stack([x.ravel() * SIDE + c[0], y.ravel() * SIDE + c[1]], 1)     # row 0 is the bottom, as Blender has it
    corners = np.array([[a, b] for a in (-.12, .12) for b in (c[1] - .12, c[1] + .12)]); back = rbf(np.concatenate([dst, corners]), np.concatenate([raw, corners]), 1e-5); q = P + back(P); q = (q - src.mean(0)) / k @ Rm + ref.mean(0); X, Y = q[:, 0], -q[:, 1]
    h, w = im.shape[:2]; X = np.clip(X, 0, w - 1.01); Y = np.clip(Y, 0, h - 1.01); x0, y0 = X.astype(int), Y.astype(int); fx, fy = (X - x0)[:, None], (Y - y0)[:, None]; a = im[y0, x0] * (1 - fx) * (1 - fy) + im[y0, x0 + 1] * fx * (1 - fy) + im[y0 + 1, x0] * (1 - fx) * fy + im[y0 + 1, x0 + 1] * fx * fy
    over = (np.minimum(np.minimum(q[:, 0], w - 1 - q[:, 0]) / w, np.minimum(-q[:, 1], h - 1 + q[:, 1]) / h)).reshape(n, n); a = a.reshape(n, n, 3).astype(np.float32); lin = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
    G = lambda p: ((np.array(p) - c) / SIDE + .5) * n; X, Y = np.meshgrid(np.arange(n) + .5, np.arange(n) + .5)
    # skin only, to measure colour and light: the outline of the face without eyes, brows and lips
    ct = dst[KIND == "contour"]; o = G(ct); cen = o.mean(0); brow = G(dst[np.isin(KIND, ["browL", "browR"])]); ang = np.arctan2(Y - cen[1], X - cen[0]); rad = np.hypot(X - cen[0], Y - cen[1])
    t = np.linspace(0, 1, 40); hair = brow[:, 1].max() + (.26 if sex == 'm' else .31) * (brow[:, 1].max() - o[:, 1].min()); oa = np.concatenate([o, [[cen[0] + s * (o[:, 0].max() - cen[0]) * f, brow[:, 1].max() + (hair - brow[:, 1].max()) * h_] for s, f, h_ in ((1, .84, .40), (1, .62, .82), (0, 0, 1), (-1, .62, .82), (-1, .84, .40))]]); th = np.arctan2(oa[:, 1] - cen[1], oa[:, 0] - cen[0]); r = np.hypot(oa[:, 0] - cen[0], oa[:, 1] - cen[1]); s = np.argsort(th)
    lim = np.interp(ang.ravel(), np.concatenate([th[s] - 2 * np.pi, th[s], th[s] + 2 * np.pi]), np.tile(r[s], 3)).reshape(n, n); inside = rad / lim
    skin = (inside < .95).astype(np.float32)
    def hull(p, grow, sq=1):
        p = G(p); m = p.mean(0); e = np.ptp(p, 0) / 2 + grow; return ((np.abs(X - m[0]) / e[0]) ** 2 + (np.abs(Y - m[1]) / e[1]) ** 2) < 1.25
    for key, gr in (("eyeL", 16), ("eyeR", 16), ("browL", 14), ("browR", 14), ("outer", 12)): skin[hull(dst[KIND == key], gr)] = 0
    med = np.median(lin[skin > 0], 0); num, den = blur(lin * skin[..., None], 80), blur(skin[..., None], 80); num, den = blur(num, 60), blur(den, 60); low = np.where(den > .03, num / np.maximum(den, .03), med); lin = lin * np.clip(med / low, .55, 1.9) ** .8   # the light (and the shadow of the beard) taken out
    L_ = lum(lin)[..., None]; a_, b_ = blur(blur(L_ * skin[..., None], 26), 20), blur(blur(skin[..., None], 26), 20); f_ = np.where(b_ > .05, a_ / np.maximum(b_, .05), np.median(L_[skin > 0])); lin = lin * np.clip(np.median(L_[skin > 0]) / f_, .72, 1.45) ** (.62 if sex == "m" else .40)   # hollows painted by the light of the portrait: the head has its own
    med = np.median(lin[skin > 0], 0); tgt = np.array([.60, .335, .225], np.float32); lin = lin / med * tgt                     # every face on the same ground colour; the browser tints it
    out = np.where(lin <= .0031308, lin * 12.92, 1.055 * np.clip(lin, 1e-6, None) ** (1 / 2.4) - .055); mask = (1 - smooth(inside, .80 if sex == 'm' else .74, 1.0 if sex == 'm' else .93)) * smooth(over, .012, .09); name = f"face_{sex}{i}"
    save(name, np.concatenate([out, mask[..., None].astype(np.float32)], 2), 86); return name
FACE_AT = {s: (0., float(B.joint(M[s], "l-eye")[1]) - (.036 if s == "m" else .030)) for s in "mf"}
DEEP = dict(m=FACE_D_M, f=FACE_D_F); FITS = {}
for sex in "mf":
    for i in range(8):
        off, fit = make_face(sex, i, DEEP[sex]); FITS[sex, i] = off
        if ONLY != "notex" or os.environ.get("FACES"): face_picture(sex, i, fit, off)
        texs[f"face_{sex}{i}"] = dict(n=False, mean=[.60, .335, .225])
