# Hair made of strand cards, run by wardrobe.py (inside build_people.py, whose M, B, W, skin_faces, Piece, add, save, bvh, fur ... it uses).
# Guides grow from the scalp along a flow, are kept off the skull, the ears, the neck and the shoulders, and carry curved cards with strands from one shared picture.
# hair.webp: r = brightness of the strand, g = which strand, b = its slope across the card, alpha = coverage. Roots are at the top (v = 1).
hr = np.random.default_rng(11)
ss = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
unit = lambda v: v / max(1e-9, math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]))
X_, Y_, Z_ = np.eye(3)

# ---------- the picture ----------
AN = 1024
COLS = dict(thick=(3, 130), thick2=(137, 116), mid=(257, 110), mid2=(371, 100), thin=(475, 84), wisp=(563, 64), fly=(631, 36), curl=(671, 130), coil=(805, 92), short=(901, 120))   # left edge and width of each kind of lock
def atlas():
    rgb = np.zeros((AN, AN, 3)); rgb[:] = (.45, .5, .5); al = np.zeros((AN, AN)); y = np.arange(AN); t = y / (AN - 1); r = np.random.default_rng(3)
    def strand(x, w, shade, sid, x0, x1, dens=1.):
        xi = np.floor(x).astype(int)[:, None] + np.arange(-3, 5)[None]; cov = np.clip(w[:, None] * .5 + .5 - np.abs(xi + .5 - x[:, None]), 0, 1) * np.minimum(1, w[:, None]) * dens; ok = (xi >= x0) & (xi < x1); cov = np.where(ok, cov, 0); xi = np.clip(xi, 0, AN - 1); yy = np.repeat(y[:, None], xi.shape[1], 1)
        sl = np.clip(.5 + np.gradient(x) * .9, 0, 1); c = np.stack([shade, np.full(AN, sid), sl], 1)[:, None]; rgb[yy, xi] = rgb[yy, xi] * (1 - cov[..., None]) + c * cov[..., None]; al[yy, xi] = 1 - (1 - al[yy, xi]) * (1 - cov)
    def lock(name, clumps, per, amp, tip, wave=1.3, curl=0, thick=1.5, stray=.12):
        x0, w = COLS[name]; mid = x0 + w / 2; R = w / 2 - 4; order = []
        for c in range(clumps):
            f = (c + .5) / clumps * 2 - 1 + r.normal() * .25 / clumps; f *= .86; order.append((r.random(), f, r.random() * 6.28, r.uniform(.7, 1.3), r.uniform(tip, 1.02), r.random()))
        order.sort(); n = 0
        for layer, f, ph, fq, end, cid in order:
            cw = R / clumps * r.uniform(1.1, 1.9); com = 6.28 * 1.1
            path = mid + f * R * (1 - .30 * t ** 2) + (np.sin(t * 6.28 * wave * fq + ph) - math.sin(ph) * (1 - t)) * amp * w * (.25 + .75 * t)
            if curl: path = mid + f * R * .35 + np.sin(t * 6.28 * curl + ph * .16) * R * (.60 + .06 * np.sin(ph)) 
            for k in range(per):
                deep = k / per; o = r.normal() * .55; o = max(-1.3, min(1.3, o)); own = r.random() * 6.28; ln = end * r.uniform(.80, 1.0) if r.random() < .8 else end * r.uniform(.45, .9)
                x = path + o * cw * (1 - .62 * ss(t, .15, 1.)) + np.sin(t * 6.28 * r.uniform(.6, 2.4) + own) * w * .012
                if r.random() < stray: x = x + r.normal() * w * .10 * ss(t, .1, .9) + np.sin(t * 6.28 * r.uniform(1, 2.5) + own) * w * .03
                wd = thick * r.uniform(.6, 1.25) * np.clip((ln - t) / .16, 0, 1) ** .6
                sh = (.36 + .52 * (.35 * layer + .65 * deep)) * r.uniform(.80, 1.2) * (1 - .22 * abs(o) ** 1.5)
                if curl: sh = sh * (.62 + .50 * np.cos(t * 6.28 * curl + ph * .16) ** 2)
                strand(x, wd, np.clip(np.full(AN, sh) * (1 + .10 * np.sin(t * 40 * r.uniform(.5, 1.5) + own)), 0, 1), np.clip(.5 + .35 * (cid - .5) + r.normal() * .20, 0, 1), x0, x0 + w)
    lock("thick", 9, 150, .010, .93, thick=1.15); lock("thick2", 8, 130, .028, .90, thick=1.15); lock("mid", 6, 92, .034, .80, thick=1.1); lock("mid2", 5, 76, .050, .78, thick=1.1); lock("thin", 4, 34, .06, .72, thick=1.15); lock("wisp", 4, 8, .10, .7, thick=1.35); lock("fly", 3, 2, .12, .75, thick=1.3, stray=1)
    lock("curl", 6, 80, 0, .84, curl=4.0, thick=1.15); lock("coil", 5, 44, 0, .80, curl=6.5, thick=1.15)
    x0, w = COLS["short"]   # a tuft of short hair: no locks, every hair with its own beginning and end
    for i in range(300):
        q = i / 300; g = r.normal() * .42
        while abs(g) > 1: g = r.normal() * .42
        a, e = (0. if r.random() < .5 else r.uniform(0, .45)), min(1., r.uniform(.30, 1.12) * (1 - .35 * abs(g))); x = x0 + w / 2 + (w / 2 - 9) * g + r.normal() * w * .09 * t + np.sin(t * r.uniform(1, 4) + r.random() * 6) * w * .03
        strand(x, 1.4 * r.uniform(.7, 1.3) * np.clip((e - t) / .22, 0, 1) ** .7 * np.clip((t - a) / .06 + (a == 0), 0, 1), np.full(AN, (.34 + .58 * q) * r.uniform(.75, 1.2)), r.random(), x0, x0 + w)
    al[-6:] = 0
    return np.concatenate([rgb, al[..., None]], 2)
if ONLY != "notex" or os.environ.get("ATLAS") or not os.path.exists(OUT + "/hair.webp"): save("hair", atlas()[::-1], 72)
texs["hair"] = dict(n=False)

# ---------- the head ----------
class Head:
    def __init__(s, sex):
        s.sex = sex; v = s.v = M[sex]; s.eye = B.joint(v, "l-eye"); s.ex = s.eye.copy(); s.eye[0] = 0; hw_ = W[:, BONES.index("head")]; s.k = k = 1.0 if sex == "f" else 1.05
        head_ = (hw_ > .5) & (np.arange(NV) < NBODY); s.c = np.array([0, s.eye[1] + .018 * k, (v[head_, 2].min() + v[head_, 2].max()) / 2 + .003]); s.top = v[head_, 1].max()
        ax = np.abs(v[:, 0]); e = s.eye; ear = head_ & (ax > (.0712 + .06 * np.clip(v[:, 1] - e[1] - .016, 0, 1)) * k) & (v[:, 1] < e[1] + .026) & (v[:, 1] > e[1] - .055) & (v[:, 2] < e[2] - .05) & (v[:, 2] > e[2] - .125); s.earv = ear
        s.ear = np.array([v[ear, 0].max() - .010, e[1] - .012, (v[ear, 2].min() + v[ear, 2].max()) / 2]) if ear.any() else None
        tri_ = [t for f in skin_faces if not any(ear[q] for q in f) for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]; s.T = bvh(v, tri_); s.TE = bvh(v, [t for f in skin_faces for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))])   # (without and with the ears)
        # where a vertex of the hair may be tied to: the scalp and the skin around it, and the chest
        self_ok = head_ & ~ear & (v[:, 1] > e[1] - .06); a = np.where(self_ok & (NOR[sex] * (v - s.c)).sum(1).__gt__(0))[0]
        tr = W[:, [BONES.index(b) for b in ("chest", "neck", "spine")]].sum(1); b = np.where((tr > .8) & (np.arange(NV) < NBODY) & (v[:, 1] > e[1] - .42))[0]
        from mathutils.kdtree import KDTree
        def kd(ix): K = KDTree(len(ix)); [K.insert(Vector(v[i]), int(i)) for i in ix]; K.balance(); return K
        s.ka, s.kb = kd(a), kd(b); s.sh = B.joint(v, "l-shoulder")
        L = LINE[sex]; s.lx, s.ly = np.array([q[0] for q in L], float), np.array([q[1] for q in L]) 
        s.dens = np.array([ss(s.line(v[i]), -.004, .009) if head_[i] and not ear[i] else 0. for i in range(NV)])
        s.tris = [t for t in tri_ if min(s.line(v[q]) for q in t) > -.004 and all(head_[q] for q in t)]; A = np.array([np.linalg.norm(np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]])) for t in s.tris]); s.ar = A.cumsum() / A.sum()
        # the skull without ears, wrinkles and corners: how far it lies from its middle in every direction (1 degree steps are not needed)
        na, np_ = 72, 32; R = np.full((np_, na), np.nan)
        for i in range(np_):
            for j in range(na):
                a, b = i * math.pi / (np_ - 1) * .80, j * 2 * math.pi / na; d = Vector((math.sin(a) * math.sin(b), math.cos(a), math.sin(a) * math.cos(b))); loc = s.T.ray_cast(Vector(s.c), d)[0]
                if loc is not None and .04 < (loc - Vector(s.c)).length < .16: R[i, j] = (loc - Vector(s.c)).length
        hole = np.isnan(R); R[hole] = np.nanmean(R)
        for k in range(160): A = (np.roll(R, 1, 1) + np.roll(R, -1, 1) + np.vstack([R[:1], R[:-1]]) + np.vstack([R[1:], R[-1:]])) / 4; R = np.where(hole, A, R)
        for k in range(2): R = (R * 2 + np.roll(R, 1, 1) + np.roll(R, -1, 1)) / 4 * .6 + .4 * (np.vstack([R[:1], R[:-1]]) + np.vstack([R[1:], R[-1:]])) / 2
        R[0] = R[0].mean(); s.R = R
    def rad(s, d):
        a = min(30.999, math.acos(max(-1, min(1, d[1]))) / math.pi / .80 * 31); b = (math.atan2(d[0], d[2]) / (2 * math.pi) % 1) * 72; i, j = int(a), int(b); f, g = a - i, b - j; j %= 72; k = (j + 1) % 72; return (s.R[i, j] * (1 - g) + s.R[i, k] * g) * (1 - f) + (s.R[i + 1, j] * (1 - g) + s.R[i + 1, k] * g) * f
    def on(s, d, h=0.): d = unit(np.asarray(d, float)); return s.c + d * (s.rad(d) + h)
    def dir_at(s, az, y):
        """The direction to the place on the skull at this angle from straight ahead (signed, + is x > 0) and height."""
        a = math.radians(az); r = .08
        for _ in range(8): h = y - s.c[1]; d = unit(np.array([math.sin(a) * r, h, math.cos(a) * r])); r = max(.01, math.sqrt(max(1e-6, s.rad(d) ** 2 - h * h)))
        return d
    def edge(s, az, dy=0.): return s.dir_at(az, s.eye[1] + float(np.interp(abs(az), s.lx, s.ly)) + dy)
    def o(s, p):
        q = p - s.c; k = float(ss(s.eye[1] - p[1], -.01, .08)); return unit(unit(np.array([q[0] * 1.15, q[1], q[2]])) * (1 - k) + unit(np.array([q[0], 0, q[2] + .01])) * k)
    def az(s, p): return math.degrees(math.atan2(abs(p[0]), p[2] - s.c[2]))
    def line(s, p):
        """How far above the hairline."""
        return p[1] - s.eye[1] - float(np.interp(s.az(p), s.lx, s.ly))
    def near(s, p, ears=False): loc, no, fi, d = (s.TE if ears else s.T).find_nearest(Vector(p)); loc = np.array(loc); no = np.array(no); return loc, no, float((p - loc) @ no) if d < .02 else (d if (p - loc) @ no > 0 else -d)
    def roots(s, n, test=None, gap=.6):
        """n places on the scalp, evenly spread."""
        out = []; cand = []
        for _ in range(n * 14):
            t = s.tris[min(len(s.tris) - 1, int(np.searchsorted(s.ar, hr.random())))]; a, b = hr.random(2); a, b = (a, b) if a + b < 1 else (1 - a, 1 - b); p = s.v[t[0]] * (1 - a - b) + s.v[t[1]] * a + s.v[t[2]] * b
            if s.line(p) > .005 and (test is None or test(p)): cand.append(p)
        cand = np.array(cand)
        if not len(cand): return cand
        d = np.full(len(cand), 9.); i = int(hr.integers(len(cand)))
        for _ in range(min(n, len(cand))): out.append(cand[i]); d = np.minimum(d, np.linalg.norm(cand - cand[i], axis=1)); i = int(np.argmax(d * (1 + hr.random(len(d)) * .25)))
        return np.array(out)
# the hairline: degrees from straight ahead -> metres above the eyes
LINE = dict(f=[(0, .0590), (12, .0605), (26, .0610), (38, .0560), (50, .0410), (60, .0230), (68, .0050), (76, -.0120), (83, -.0110), (90, .0040), (98, .0130), (112, .0080), (124, -.0140), (136, -.0330), (152, -.0500), (180, -.0540)],
            m=[(0, .0660), (14, .0685), (26, .0700), (36, .0640), (45, .0470), (54, .0300), (62, .0120), (67, -.0040), (71, -.0190), (75, -.0235), (79, -.0245), (82, -.0080), (86, .0060), (91, .0140), (102, .0165), (113, .0110), (124, -.0110), (136, -.0320), (152, -.0480), (180, -.0520)])
HD = {s: Head(s) for s in "fm"}
def noise3(p, f, seed=0):
    """Smooth vector noise."""
    q = p * f + seed * 7.13; return np.array([math.sin(q[1] * 1.7 + 1.3 * math.sin(q[2] * 1.1 + seed)) , math.sin(q[2] * 1.9 + 1.1 * math.sin(q[0] * 1.3 + seed * 2)), math.sin(q[0] * 1.6 + 1.2 * math.sin(q[1] * 1.2 + seed * 3))])

# ---------- guides ----------
def grow(H, root, length, flow, lift=.5, height=.010, rise=.03, step=.007, stiff=.6, shoulders=.020, ears=True, face=0., free=None, hold=.35, start=.0008):
    """Follows `flow(p, d, s, n)` from the root. height: how far off the skull it lies once it has risen."""
    loc, n, d = H.near(root); p = loc + n * start; pts, nor = [p.copy()], [n]; d = unit(n * lift + unit(flow(p, n, 0., n)) * (1 - lift * .5)); s = 0.; N = max(2, int(round(length / step))); step = length / N; ear = H.ear
    for _ in range(N):
        s += step; loc, n, dist = H.near(p); w = flow(p, d, s, n); d = unit(d * stiff + unit(w) * (1 - stiff)); q = p + d * step
        loc, n, dist = H.near(q); low = q[1] < H.eye[1] - .075; h = (shoulders if low and q[1] < H.eye[1] - .15 else (.010 if low else height * float(ss(s, 0, rise))))
        if free is not None and s > free: h = min(h, .004)
        if dist < h: q = loc + n * h if dist > -.02 else q + n * h; k = d @ n; d = unit(d - n * min(0, k) * .9)
        elif dist > h and q[1] > H.eye[1] - .02: q = q - n * (dist - h) * hold
        if ears and ear is not None:   # over the ears, not through them
            e = np.array([ear[0] * (1 if q[0] > 0 else -1), ear[1], ear[2]]); r = np.array([.016 + height * .35, .036, .030]); u = (q - e) / r; l = np.linalg.norm(u)
            if l < 1: u[0] = math.copysign(math.sqrt(max(0, 1 - u[1] ** 2 - u[2] ** 2)), q[0]); q = e + u * r
        if q[1] < H.sh[1] + .085 and abs(q[0]) > .098: q[0] = math.copysign(.098 + (abs(q[0]) - .098) * .25, q[0])   # does not lie across the shoulder
        if face and q[1] < H.eye[1] + .045 and q[2] > H.c[2] + .012:   # keeps the face free
            b = face * (1 - .30 * float(ss(H.eye[1] - q[1], .05, .13))) * float(ss(H.eye[1] + .047 - q[1], 0, .03)); 
            if abs(q[0]) < b: q[0] = math.copysign(abs(q[0]) + (b - abs(q[0])) * .5, q[0] if abs(q[0]) > .004 else root[0])
        q = p + unit(q - p) * step; p = q; pts.append(p.copy()); nor.append(n)
    return np.array(pts)
def smooth(P, n=2):
    for _ in range(n): Q = P.copy(); Q[1:-1] = (P[:-2] + P[1:-1] * 2 + P[2:]) / 4; P = Q
    return P
def spaced(P, n, k=.6):
    """Where to put n points on a line so that bends get more of them (0..1 along it)."""
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); T_ = np.diff(P, axis=0); T_ /= np.maximum(np.linalg.norm(T_, axis=1), 1e-9)[:, None]; c = np.concatenate([[0], np.linalg.norm(np.diff(T_, axis=0), axis=1)]); c = np.convolve(np.pad(c, 2, "edge"), np.ones(5) / 5, "valid")
    q = np.concatenate([[0], np.cumsum(c / max(1e-6, c.sum()) * k + np.diff(d) / d[-1] * (1 - k))]); return np.interp(np.linspace(0, q[-1], n), q, d / d[-1])
class Fam:
    """An ordered family of guides (q across, t along); locks cut from it never cross each other."""
    def __init__(s, G, closed=False):
        n = max(len(g) for g in G); s.G = np.array([resample(g, 48)[0] for g in G]); s.closed = closed; s.even()
    def even(s): s.nq, s.nt = s.G.shape[:2]; s.L = np.linalg.norm(np.diff(s.G, axis=1), axis=2).sum(1)
    def soft(s, across=3, along=6):
        G = s.G
        for _ in range(across): A = G.copy(); A[1:-1] = (G[:-2] + G[1:-1] * 2 + G[2:]) / 4; G = A
        for _ in range(along): A = G.copy(); A[:, 1:-1] = (G[:, :-2] + G[:, 1:-1] * 2 + G[:, 2:]) / 4; G = A
        s.G = G; s.even(); return s
    def clear(s, H, d=.0030, rim=.0):
        """Lifts the guides off the skull (rim: how much less right at the root)."""
        for g in s.G:
            for j in range(s.nt):
                if g[j][1] < H.eye[1] - .06 or np.linalg.norm(g[j] - H.c) > H.rad(unit(g[j] - H.c)) + .010: continue
                n, dist = H.near(g[j], True)[1:]; lack = d * (1 - rim * (1 - float(ss(j / s.nt, 0, .08)))) - dist
                if lack > 0: g[j] += n * (lack if lack < .012 else 0)
        return s
    def line(s, q, t):
        """The guide at q, at the places t."""
        q = (q % 1 if s.closed else min(1., max(0., q))) * (s.nq - 1); i = min(s.nq - 2, int(q)); f = q - i; P = s.G[i] * (1 - f) + s.G[i + 1] * f; x = np.asarray(t) * (s.nt - 1); return np.stack([np.interp(x, np.arange(s.nt), P[:, k]) for k in range(3)], 1)
def resample(P, n, bent=False):
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); x = np.linspace(0, d[-1], n)
    if bent and len(P) > 5:   # more places where it bends
        T_ = np.diff(P, axis=0); T_ /= np.maximum(np.linalg.norm(T_, axis=1), 1e-9)[:, None]; c = np.concatenate([[0], np.linalg.norm(np.diff(T_, axis=0), axis=1), [0]]); q = np.concatenate([[0], np.cumsum(c[1:] * .55 + np.diff(d) / d[-1] * max(.6, c.sum() * .55))]); x = np.interp(np.linspace(0, q[-1], n), q, d)
    return np.stack([np.interp(x, d, P[:, k]) for k in range(3)], 1), d[-1]

class Style:
    """Gathers cards; `done` bakes how much light reaches them and ties them to the body."""
    def __init__(s, sex, seed=11):
        global hr; hr = np.random.default_rng(seed)   # (each style on its own, so work on one leaves the others alone)
        s.H = HD[sex]; s.sex = sex; s.V, s.UV, s.F, s.N, s.TN, s.S = [], [], [], [], [], []; s.n = 0; s.count = 0; s.flat = []; s.row = []; s.face = 0; s.dim = .06
    def out(s, p):
        """Which way is outward, as a round shape would have it."""
        H = s.H; q = p - H.c; k = float(ss(H.eye[1] - p[1], -.01, .08)); a = unit(np.array([q[0] * 1.15, q[1], q[2]])); b = unit(np.array([q[0], 0, q[2] + .01])); return unit(a * (1 - k) + b * k)
    def card(s, P, col, width, segs=8, across=2, v=(0., 1.), bend=.25, taper=(.75, 1., .55), twist=0., normal=None, rnd=None, fade=.0, alpha=1., wave=None, keep=.0012, flip=None, round=.55, blend=.55, shade=1., tt=None, flat=0.):
        """P: a guide. taper: width at the root, in the middle, at the tip."""
        H = s.H; P = np.asarray(P)
        if wave is not None:   # bent first, then cut into segments where it bends
            P, L = resample(P, 72); T_ = np.array([unit(q) for q in np.gradient(P, axis=0)]); t = np.linspace(0, 1, 72); Q = []
            for i in range(72): n = normal(P[i], i) if normal else s.out(P[i]); n = unit(n - T_[i] * (n @ T_[i])); Q.append(P[i] + wave(t[i] * L, t[i], n, np.cross(T_[i], n)))
            P = smooth(np.array(Q), 2); wave = None
        L = 0; x_ = spaced(resample(P, 64)[0], segs + 1) if len(P) > 5 else np.linspace(0, 1, segs + 1); P = np.stack([np.interp(x_, np.linspace(0, 1, 64), resample(P, 64)[0][:, k]) for k in range(3)], 1); t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); t /= t[-1]; T_ = np.gradient(P, axis=0); T_ = np.array([unit(q) for q in T_]); x0, w = COLS[col]; flip = hr.random() < .5 if flip is None else flip; rnd = hr.random() if rnd is None else rnd; base = s.n
        for i in range(segs + 1):
            p = P[i]; n = normal(p, i) if normal else s.out(p); n = unit(n - T_[i] * (n @ T_[i])); 
            if twist: a = twist * (t[i] - .3); n = unit(n * math.cos(a) + np.cross(T_[i], n) * math.sin(a))
            b = np.cross(T_[i], n); wd = width * (taper[0] + (taper[1] - taper[0]) * ss(t[i], 0, .35) if t[i] < .35 else taper[1] + (taper[2] - taper[1]) * ss(t[i], .35, 1)); vol = s.out(p) if normal is None else n
            if wave is not None: p = p + wave(t[i] * L, t[i], n, b)
            for j in range(across + 1):
                x = j / across * 2 - 1; q = p + b * x * wd / 2 + n * (1 - x * x) * bend * wd * .5
                if keep and normal is None or keep and tt:
                    loc, sn, dist = H.near(q); lim = keep if q[1] > H.eye[1] - .075 else (.006 if q[1] > H.eye[1] - .15 else .014)
                    if dist < lim: q = q + sn * min(.02, lim - dist)
                if s.face and q[2] > H.c[2] + .035 and q[1] < H.eye[1] + .022 and abs(q[0]) < s.face: q = q.copy(); q[0] += (math.copysign(s.face, P[i][0]) - q[0]) * float(ss(H.eye[1] + .022 - q[1], 0, .02)) * float(ss(q[1], H.eye[1] - .115, H.eye[1] - .080))
                s.V.append(q); u = (x0 + 2 + (w - 4) * ((1 - x) / 2 if flip else (x + 1) / 2)) / AN; s.UV.append((u, 1 - (v[0] + (v[1] - v[0]) * t[i]) * .997 - .0015))
                s.N.append(unit(vol * blend + n * (1 - blend) + b * x * round)); s.TN.append(T_[i]); tq = t[i] if tt is None else tt[0] + (tt[1] - tt[0]) * t[i]; s.flat.append(flat); s.row.append(base + i * (across + 1) + across // 2); s.S.append((rnd, shade, tq, alpha * (ss(t[i], 0, fade) if fade else 1.)))
        k = across + 1
        for i in range(segs):
            for j in range(across): a = base + i * k + j; s.F.append((a, a + 1, a + k + 1, a + k))
        s.n += (segs + 1) * k; s.count += 1
    def patch(s, F, q, dq, col, segs=12, across=2, t0=0., t1=1., h=(0., .004), v=(0., 1.), fade=0., fade1=0., tt=None, rnd=None, shade=1., bend=.12, round=.40, blend=.75, taper=(1., 1., .5), minw=.004, alpha=1., wig=None, flat=0.):
        """A lock cut out of a family: from t0 to t1, dq wide, lifted from h[0] (root) to h[1]; below 0 its root hides under the others."""
        x0, w = COLS[col]; flip = hr.random() < .5; rnd = hr.random() if rnd is None else rnd; base = s.n; D = np.linspace(t0, t1, 60); mid = F.line(q, D)
        if wig is not None: mid = mid + wig(np.linspace(0, 1, 60), D)
        x_ = spaced(mid, segs + 1); tm = t0 + (t1 - t0) * x_; C = np.stack([np.interp(x_, np.linspace(0, 1, 60), mid[:, k]) for k in range(3)], 1); T_ = np.array([unit(a) for a in np.gradient(mid, axis=0)]); T_ = np.stack([np.interp(x_, np.linspace(0, 1, 60), T_[:, k]) for k in range(3)], 1)
        A, B_ = F.line(q - dq / 2, tm), F.line(q + dq / 2, tm); ln = np.linalg.norm(np.diff(mid, axis=0), axis=1).sum()
        for i in range(segs + 1):
            t = x_[i]; T1 = unit(T_[i]); o = s.out(C[i]); b = B_[i] - A[i]; b = b - T1 * (b @ T1); wd = np.linalg.norm(b); n = np.cross(T1, unit(np.cross(o, T1))); b = unit(b) if wd > 1e-5 else np.cross(T1, o); g = np.cross(b, T1); g = g if g @ o > 0 else -g; n = unit(g * .5 + n * .5); b = unit(b - n * (b @ n)); wd = max(minw, wd) * (np.interp(t, (0, .4, .75, 1), (taper[0], taper[1], (taper[1] + taper[2]) / 2 + .1, taper[2]))); lift = h[0] + (h[1] - h[0]) * float(ss(t * ln, 0, .035)); a_ = alpha * (float(ss(t, 0, fade)) if fade else 1.) * (float(ss(1 - t, 0, fade1)) if fade1 else 1.)
            for j in range(across + 1):
                x = j / across * 2 - 1; s.V.append(C[i] + b * x * wd / 2 + n * (lift + (1 - x * x) * bend * wd)); s.UV.append(((x0 + 5 + (w - 10) * ((1 - x) / 2 if flip else (x + 1) / 2)) / AN, 1 - (v[0] + (v[1] - v[0]) * t) * .997 - .0015)); s.N.append(unit(o * blend + n * (1 - blend) + b * x * round)); s.TN.append(T1); s.flat.append(max(flat, .5 * (1 - float(ss(t, .02, .25)))) if t0 > .02 else flat); s.row.append(base + i * (across + 1) + across // 2); s.S.append((rnd, shade, t if tt is None else tt[0] + (tt[1] - tt[0]) * t, a_))
        k = across + 1
        for i in range(segs):
            for j in range(across): a = base + i * k + j; s.F.append((a, a + 1, a + k + 1, a + k))
        s.n += (segs + 1) * k; s.count += 1
    def sheet(s, F, cols, segs, h=.0, t1=1., v=(0., 1.), fade=0., fade1=0., tt=None, shade=.85, start=0., side=None):
        """side(q): opacity across; fade may depend on q too. The closed layer: every guide joined to its neighbour, strands running along. Nothing shows through it."""
        D = np.linspace(0, t1, 60); mean = np.mean([F.line(q, D) for q in np.linspace(0, 1, 7)], 0) if not F.closed else F.line(.2, D); x_ = spaced(F.line(.35, D), segs + 1)
        if fade: x_ = np.concatenate([[0, .035, .08], x_[x_ > .12]])   # (the soft ends need corners of their own)
        if fade1: x_ = np.concatenate([x_[x_ < 1 - fade1 * 1.3], [1 - fade1, 1 - fade1 * .45, 1]])
        segs = len(x_) - 1; base = s.n; ends = 1 - hr.random(cols + 1) * .05 if v[1] == 1. else np.ones(cols + 1); x0, w = COLS["thick"]
        P = np.array([F.line(min(c / cols, .999999) if F.closed else c / cols, x_ * t1 * ends[c]) for c in range(cols + 1)])
        if F.closed: P[-1] = P[0]
        H = s.H; need = .0016 * np.array([1. if fade is None else max(.35, float(ss(x, 0, .06))) * max(.35, float(ss(1 - x, 0, .05))) for x in x_])
        for _ in range(4):   # no skin between the corners either
            push = np.zeros_like(P)
            for c in range(cols):
                for i in range(segs):
                    q4 = ((c, i), (c + 1, i), (c, i + 1), (c + 1, i + 1))
                    if P[c, i][1] < H.eye[1] - .06: continue
                    for a, b in ((0, 0), (.5, 0), (0, .5), (.5, .5), (.25, .75), (.75, .25), (.25, .25), (.75, .75)):
                        w4 = ((1 - a) * (1 - b), a * (1 - b), (1 - a) * b, a * b); p = sum(w * P[k] for w, k in zip(w4, q4)); far = np.linalg.norm(p - H.c) > H.rad(unit(p - H.c)) + .010
                        if far: continue
                        n, dist = H.near(p, True)[1:]; lack = need[i] * (1 - b) + need[i + 1] * b - dist
                        if 0 < lack < .012:
                            for w, k in zip(w4, q4):
                                if w > .2 and np.linalg.norm(push[k]) < lack: push[k] = n * lack
            P = P + push
            if F.closed: P[-1] = P[0]
        Nq = np.gradient(P, axis=0); Nt = np.gradient(P, axis=1)
        for c in range(cols + 1):
            for i in range(segs + 1):
                p = P[c, i]; o = s.out(p); g = np.cross(Nq[c, i], Nt[c, i]); g = unit(g) if np.linalg.norm(g) > 1e-9 else o; g = g if g @ o > 0 else -g; t = x_[i]; fq = fade(c / cols) if callable(fade) else fade; a_ = (start + (1 - start) * float(ss(t, 0, fq)) if fq else 1.) * (float(ss(1 - t, 0, fade1)) if fade1 else 1.) * (side(c / cols) if side else 1.)
                s.V.append(p + o * h); s.UV.append(((x0 + w * (.14 if c % 2 else .86)) / AN, 1 - (v[0] + (v[1] - v[0]) * t) * .997 - .0015)); s.N.append(unit(o * .7 + g * .3)); s.TN.append(unit(Nt[c, i]) if np.linalg.norm(Nt[c, i]) > 1e-9 else o); s.flat.append(.35); s.row.append(base + c * (segs + 1) + i); s.S.append((1., shade, t if tt is None else tt[0] + (tt[1] - tt[0]) * t, a_))
        for c in range(cols):
            for i in range(segs): a = base + c * (segs + 1) + i; s.F.append((a, a + 1, a + segs + 2, a + segs + 1))
        s.n += (cols + 1) * (segs + 1); s.count += cols
    def done(s, name, roots=None, slot="hair", **o):
        """roots: the vertex of the body each point hangs on (a beard goes with the jaw)."""
        V = np.array(s.V); N = np.array(s.N); H = s.H; T = bvh(V, s.F); r = np.random.default_rng(2); dirs = []
        while len(dirs) < 22:
            q = r.normal(size=3); dirs.append(q / np.linalg.norm(q))
        dirs = np.array(dirs); occ = np.zeros(len(V))
        for i in range(len(V)):
            got = tot = 0.; n = N[i]
            for d in dirs:
                d = d if d @ n > 0 else -d; w = .25 + d @ n; q = Vector(V[i] + n * .0025); light = 1.; dv = Vector(d); left = .07
                for _ in range(4):
                    loc, no, fi, ds = T.ray_cast(q, dv, left)
                    if loc is None: break
                    light *= .62; q = loc + dv * .0008; left -= ds + .0008
                    if left <= 0: break
                loc = H.T.ray_cast(Vector(V[i] + n * .002), dv, .10)[0]
                if loc is not None: light *= .15
                got += light * w; tot += w
            occ[i] = got / tot
        lo, hi = np.percentile(occ, 3), np.percentile(occ, 97); occ = np.clip((occ - lo) / (hi - lo), 0, 1); S_ = np.array(s.S, float); S_[:, 0] = np.where(S_[:, 0] == 1., 1., np.clip(S_[:, 0], 0, .97)); fl_ = np.array(s.flat); S_[:, 1] *= (s.dim + (1 - s.dim) * occ) * (1 - fl_) + fl_ * .72
        # near the head it goes with the scalp, further down more and more with the chest
        body = M[s.sex]; idx = np.zeros((len(V), 3), int); w = np.zeros((len(V), 3)); y0, y1 = H.eye[1] - .085, H.sh[1] + .015
        for i, q in enumerate(V[s.row]): k = float(ss(y0 - q[1], 0, y0 - y1)); k = round(k * 24) / 24; a = H.ka.find(Vector(q))[1]; b = H.kb.find(Vector(q))[1] if k > 0 else a; idx[i] = (a, b, b); w[i] = (1 - k, k, 0)
        if roots is not None: idx = np.repeat(np.asarray(roots)[:, None], 3, 1); w = np.tile([1., 0, 0], (len(V), 1))
        one = [(a, b, abs(body[a, i] - body[b, i]) * 10) for i, (a, b) in enumerate(HEADREF)]; off = (V - (body[idx] * w[..., None]).sum(1)) / .1
        p = Piece(idx, w, off, one, np.array(s.UV), [(list(f), list(f)) for f in s.F], [SI[slot]] * len(s.F)); p.name = name
        p.off = np.round(p.off * .1 * 16000 / 4) * 4 / 16000 / .1; p.vt[:, 1] = np.round(p.vt[:, 1] * 512) / 512; N = np.round(N * 16) / 16; TN = np.round(np.array(s.TN) * 16) / 16; S_[:, 1:3] = np.round(S_[:, 1:3] * 32) / 32   # (coarser numbers pack better)
        add(name, p, "hair", mat="lock", sex=s.sex, lock=dict(n=N, t=TN, s=S_), **o); print(f"   {name}: {s.count} cards, {len(s.F) * 2} triangles")
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hairstyles.py")).read())
