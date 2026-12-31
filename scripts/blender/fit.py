"""How the clothes sit, run by wardrobe.py. MakeHuman's garments are modelled wide and lumpy; refit() lays them anew round the body: sleeves and trouser legs at a given distance from the limb,
the trunk along the outline a hanging cloth takes. Only the places of the vertices change (their hold on the body, the faces and the uv stay), so every picture still fits."""
smooth01 = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
lerp = lambda a, b, t: a + (b - a) * t
bones_of = lambda *n: [i for i, b in enumerate(BONES) if b[:-1] in n]
ARM_B, HAND_B, LEG_B = bones_of("arm", "fore", "twist", "hand", *HAND), bones_of("hand", *HAND), bones_of("thigh", "shin", "foot", "toe")
class Figure:
    """The body as the cloth feels it: trunk, arms and legs on their own."""
    def __init__(s, sex):
        s.sex = sex; s.v = M[sex]; s.J = lambda n: Jm(n, sex); arm, hand, leg, hd = W[:, ARM_B].sum(1), W[:, HAND_B].sum(1), W[:, LEG_B].sum(1), W[:, BONES.index("head")]
        s.trunk = [f for f in skin_faces if arm[f].mean() < .5 and hd[f].mean() < .5]; s.all = bvh(s.v, [f for f in skin_faces if hand[f].max() < .9 and hd[f].min() < .9])
        s.f = [f for f in skin_faces if hand[f].max() < .9 and hd[f].min() < .9]; s.fw = np.array([W[f].mean(0) for f in s.f]); s.arm = {k: bvh(s.v, [f for f in skin_faces if arm[f].mean() > .35 and s.v[f][:, 0].mean() * k > 0]) for k in (1, -1)}; s.leg = {k: bvh(s.v, [f for f in skin_faces if leg[f].mean() > .3 and s.v[f][:, 0].mean() * k > 0]) for k in (1, -1)}
        s.e = np.array([(f[i - 1], f[i]) for f in s.trunk for i in range(4)]); s.pit = s.J("l-shoulder")[1] - .115; s.zc = s.J("spine-2")[2] + .01
    def level(s, y, n=72):
        """How far the trunk reaches at height y in n directions (0 = front): the outline of a taut thread."""
        a, b = s.v[s.e[:, 0]], s.v[s.e[:, 1]]; m = (a[:, 1] - y) * (b[:, 1] - y) < 0; t = ((y - a[m, 1]) / (b[m, 1] - a[m, 1]))[:, None]; p = (a[m] + (b[m] - a[m]) * t)[:, [0, 2]] - [0, s.zc]; f = np.arange(n) / n * 2 * np.pi; return (p @ np.array([np.sin(f), np.cos(f)])).max(0)
    def outline(s, loose, low, step=.012, pencil=False):
        """Radius of that outline over (height, angle); loose: 0 follows the body .. 1 falls straight from the chest (at the sides; front and back never hug the small of the back)."""
        ys = np.arange(s.pit + .03, low, -step); H = np.array([s.level(y) for y in ys]); H0 = H.copy(); H[4:] = lerp(H[4:], np.maximum.accumulate(H[3:], 0)[1:], loose + max(0, ((.95 if pencil is True else pencil) if pencil else .35 if s.sex == "m" else .16) - loose) * np.cos(np.arange(H.shape[1]) / H.shape[1] * 2 * np.pi) ** 2)
        if pencil: g = smooth01((s.J("l-upper-leg")[1] + .05 - ys) / .12)[:, None]; H = lerp(H, lerp(H0, H0[np.argmin(np.abs(ys - s.J("l-upper-leg")[1]))][None], .35), g)
        if pencil:   # in front it falls straight from the belly, at the back from the seat; at the top it lies flat under a blouse
            c2 = np.cos(np.arange(H.shape[1]) / H.shape[1] * 2 * np.pi) ** 2; H = lerp(H, np.maximum.accumulate(H, 0), g * c2 * .25) - .007 * c2 * smooth01((ys - s.J("l-upper-leg")[1] - .02) / .05)[:, None] * (pencil is True)
        for _ in range(4): H[1:-1] = (H[:-2] + H[1:-1] * 2 + H[2:]) / 4
        n = H.shape[1]; f = np.arange(n) / n * 2 * np.pi; k = np.fft.rfftfreq(n, 1 / n); F_ = np.fft.rfft(H, axis=1) * np.exp(-(k / 14.) ** 2); H, D = np.fft.irfft(F_, n, axis=1), np.fft.irfft(F_ * 1j * k, n, axis=1); R = np.zeros_like(H)
        for i in range(len(ys)): x, z = H[i] * np.sin(f) + D[i] * np.cos(f), H[i] * np.cos(f) - D[i] * np.sin(f); a = np.arctan2(x, z) % (2 * np.pi); o = np.argsort(a); R[i] = np.interp(f, a[o], np.hypot(x, z)[o], period=2 * np.pi)
        def at(y, a):
            u = np.clip((ys[0] - y) / step, 0, len(ys) - 1.001); i = u.astype(int); g = (a % (2 * np.pi)) / (2 * np.pi) * n; j = g.astype(int) % n; j1 = (j + 1) % n; fy, fx = u - i, g % 1; return (R[i, j] * (1 - fx) + R[i, j1] * fx) * (1 - fy) + (R[i + 1, j] * (1 - fx) + R[i + 1, j1] * fx) * fy
        return at
FIGS = {}
def fig(sex): return FIGS.setdefault(sex, None) or FIGS.__setitem__(sex, Figure(sex)) or FIGS[sex]
def edges_of(p):
    c = {}
    for f, _ in p.faces:
        for i in range(len(f)): k = (min(f[i - 1], f[i]), max(f[i - 1], f[i])); c[k] = c.get(k, 0) + 1
    return np.array(list(c)), np.array([n == 1 for n in c.values()])
def soften(v, e, n, keep=None, k=.5):
    """Every vertex moves towards the middle of its neighbours."""
    v = v.copy(); i, j = np.concatenate([e[:, 0], e[:, 1]]), np.concatenate([e[:, 1], e[:, 0]]); c = np.maximum(np.bincount(i, minlength=len(v)), 1)[:, None]
    for _ in range(n):
        d = (np.stack([np.bincount(i, v[j, a], len(v)) for a in range(3)], 1) / c - v) * k
        if keep is not None: d *= (1 - keep)[:, None]
        v += d
    return v
def shift(p, sex, d): sc = np.array([abs(M[sex][a, i] - M[sex][b, i]) * 10 / q for i, (a, b, q) in enumerate(p.scale)]); p.off = p.off + d / .1 / sc; return p
def along(q, a, b, c, w=.05):
    """The nearest place on a bent limb a - b - c (softly round the joint): distance from a, the point there."""
    L1, u1, u2 = np.linalg.norm(b - a), unit(b - a), unit(c - b); m = unit(u1 + u2); s_ = (q - b) @ m; t = smooth01((s_ + w) / (2 * w))[:, None]; P1, P2 = a + ((q - a) @ u1)[:, None] * u1, b + ((q - b) @ u2)[:, None] * u2; P = lerp(P1, P2, t); return lerp((q - a) @ u1, L1 + (q - b) @ u2, t[:, 0]), P
def limb(v, T, a, b, c, ease, k):
    """Round an arm or a leg: ease(d, r, mean) = wanted radius at distance d where the skin is at r; k = how much of the old differences stays."""
    d, P = along(v, a, b, c); u = v - P; r = np.linalg.norm(u, axis=1); u = unit(u); ax = np.where((d < np.linalg.norm(b - a))[:, None], unit(b - a), unit(c - b)); hit = np.full(len(v), np.nan)
    for i in range(len(v)): h = T.ray_cast(Vector(P[i] + u[i] * .2), Vector(-u[i])); hit[i] = (np.array(h[0]) - P[i]) @ u[i] if h[0] else np.nan
    g = np.arange(-.05, d.max() + .02, .015); mean = np.full(len(g), np.nan)
    side = unit(np.cross(unit(c - a), [0, 0, 1.])); fr = np.cross(side, unit(c - a))
    for i, x in enumerate(g):
        L1 = np.linalg.norm(b - a); o = a + unit(b - a) * x if x < L1 else b + unit(c - b) * (x - L1); z = [T.ray_cast(Vector(o + (side * math.cos(t) + fr * math.sin(t)) * .2), Vector(-(side * math.cos(t) + fr * math.sin(t)))) for t in np.linspace(0, 2 * np.pi, 16, endpoint=False)]; z = [np.linalg.norm(np.array(h[0]) - o) for h in z if h[0]]; mean[i] = np.median(z) if z else np.nan
    L = np.linalg.norm(b - a) + np.linalg.norm(c - b); ok = ~np.isnan(mean); mean = np.interp(np.minimum(d, L - .03), g[ok], mean[ok]); hit = np.where(np.isnan(hit) | (hit < 0) | (d > L - .03), mean, hit)   # (hands and feet do not count)
    R = ease(d, hit, mean); return d, P + u * (R + (r - R) * k)[:, None]
def refit(p, sex, ease=.016, loose=.5, sleeve=.012, cuff=None, near=.007, k=.12, lumps=0, leg=None, polish=2, gap=.004, trunk=True, tail=0., flare=0., pencil=False, collar=True):
    """ease, loose: distance and fall of the trunk; sleeve, cuff: distance from the arm at the top and at the wrist; near: distance on shoulders and hips; leg: (thigh, knee, radius of the hem) of trousers;
    lumps: how often old folds are smoothed first; k: how much of the old differences stays; pencil: a narrow skirt, close to the thighs (a number: how straight its front falls); tail: how much higher the hem is at the sides."""
    F = fig(sex); v0 = p.at(M[sex]); e, rim = edges_of(p); keep = np.zeros(len(v0)); keep[e[rim].ravel()] = 1; v = soften(v0, e, lumps, np.maximum(keep, collar * (v0[:, 1] > F.J("neck")[1] - .04) * (np.abs(v0[:, 0]) < .10))) if lumps else v0.copy()
    w = (W[p.idx] * np.clip(p.w, 0, None)[..., None]).sum(1); w /= np.maximum(w.sum(1, keepdims=True), 1e-9); arm = w[:, ARM_B].sum(1); lw = w[:, LEG_B].sum(1)
    # shoulders, hips and everything in between: close to the skin
    out = v.copy()
    for i, q in enumerate(v):
        loc, no, fi, r = F.all.find_nearest(Vector(q)); loc, no = np.array(loc), np.array(no)
        if r < 1e-6: continue
        s_ = (q - loc) @ no; u = (q - loc) / r if s_ > 0 else no; r = r if s_ > 0 else 0; out[i] = loc + u * (near + (r - near) * k if r > near else max(r, min(near, gap)))
    if trunk:
        R = F.outline(loose, v[:, 1].min() - .02 if v[:, 1].min() > F.J("l-knee")[1] else F.J("l-knee")[1], pencil=pencil); q = v - [0, 0, F.zc]; r = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 0], q[:, 2]); T = R(v[:, 1], a) + ease + flare * np.clip((F.pit - v[:, 1]) / .5, 0, 2) * (1 + np.cos(a) ** 2); T = T + (r - T) * k; f = (T / np.maximum(r, 1e-6))[:, None]; t = v.copy(); t[:, [0, 2]] = q[:, [0, 2]] * f + [0, F.zc]
        g = smooth01((F.pit + .015 - v[:, 1]) / .07) * smooth01((.55 - arm) / .35); out = lerp(out, t, g[:, None])
    for S in (1, -1):
        l = "lr"[S < 0]; side = v[:, 0] * S > 0
        if sleeve is not None:
            m = np.where(side & (arm > .2))[0]
            if len(m):
                a, b, c = F.J(l + "-shoulder"), F.J(l + "-elbow"), F.J(l + "-hand"); L = np.linalg.norm(b - a) + np.linalg.norm(c - b); e1 = sleeve if cuff is None else cuff; d, t = limb(v[m], F.arm[S], a, b, c, lambda d, r, q: np.maximum(lerp(r, q, .45), r - .004) + lerp(sleeve, e1, smooth01((d / L - .35) / .6)), k); g = smooth01((d - .045) / .075) * smooth01((arm[m] - .25) / .4); out[m] = lerp(out[m], t, g[:, None])
        if leg:
            m = np.where(side & (v[:, 1] < F.J("l-upper-leg")[1] + .02))[0]
            if len(m):
                a, b, c = F.J(l + "-upper-leg"), F.J(l + "-knee"), F.J(l + "-ankle") - [0, 0, .008]; L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b); th, kn, hem = leg
                def ease_(d, r, q):
                    up = lerp(r, q, .35 * smooth01((d - .15) / .2)) + lerp(th, kn, np.clip(d / L1, 0, 1)); at_k = np.interp(L1, np.sort(d), q[np.argsort(d)]) + kn; lo = lerp(at_k, hem, np.clip((d - L1) / L2, 0, 1.2)); return np.where(d < L1, up, np.maximum(lerp(up, lo, smooth01((d - L1) / .12)), r + .006))
                d, t = limb(v[m], F.leg[S], a, b, c, ease_, k); g = smooth01((d - .10) / .12); out[m] = lerp(out[m], t, g[:, None]); out[m, 0] = np.where(g > 0, S * np.maximum(out[m, 0] * S, .003), out[m, 0])
    c0 = collar * smooth01((v0[:, 1] - F.J("neck")[1] + .045) / .03) * smooth01((.105 - np.abs(v0[:, 0])) / .03); out = lerp(out, v0, c0[:, None]); keep = np.maximum(keep, c0)   # collars stay as they are
    # small things (buttons ...) go with the cloth they lie on
    cp = comps(p); cnt = {}; vc = {}
    for (f, _), c in zip(p.faces, cp): [vc.__setitem__(q, c) for q in f]
    c_ = np.array([vc[i] for i in range(len(v))]); size = {c: (c_ == c).sum() for c in set(c_)}; big = np.array([size[c] > 90 for c in c_])
    if big.all() is not True and big.any():
        from mathutils.kdtree import KDTree
        kd = KDTree(int(big.sum())); ib = np.where(big)[0]; [kd.insert(Vector(v0[i]), j) for j, i in enumerate(ib)]; kd.balance()
        for c in {c for c in size if size[c] <= 90}: m = np.where(c_ == c)[0]; j = ib[kd.find(Vector(v0[m].mean(0)))[1]]; out[m] = v0[m] + out[j] - v0[j]
    cl = np.unique([q for (f, _), k_ in zip(p.faces, p.slot) if SLOTS[k_] == "blazer" for q in f]).astype(int); out[cl] += (unit(out[cl] - [0, 0, F.zc]) * [1, 0, 1]) * .003 * (arm[cl] < .3)[:, None]
    if len(cl):   # ... and its cuffs stay inside the sleeves
        for S in (1, -1): sh = np.unique([q for (f, _), k_ in zip(p.faces, p.slot) if SLOTS[k_] == "shirt" for q in f]).astype(int); sh = sh[(arm[sh] > .5) & (v[sh, 0] * S > 0)]; l = "lr"[S < 0]; _, P = along(out[sh], F.J(l + "-shoulder"), F.J(l + "-elbow"), F.J(l + "-hand")); out[sh] -= unit(out[sh] - P) * .0045   # the jacket keeps clear of the shirt
    if polish: out[big] = soften(out, e, polish, keep)[big]
    # sleeves and trouser legs end straight
    bd = np.unique(e[rim])
    for S in (1, -1):
        l = "lr"[S < 0]; side = out[:, 0] * S > 0
        for on, js, far in ((sleeve is not None, ("-shoulder", "-elbow", "-hand"), .10), (leg, ("-upper-leg", "-knee", "-ankle"), .30)):
            m = np.where(side & ((arm if far < .2 else lw) > .5) & big)[0]
            if not on or not len(m): continue
            a, b, c = [F.J(l + j) for j in js]; d, P = along(out[m], a, b, c); r_ = np.isin(m, bd) & (d > far); r_ &= d > (d[r_].max() if r_.any() else 0) - .045
            if r_.sum() < 6: continue
            h = np.median(d[r_]) if far < .2 else min(np.median(d[r_]), np.linalg.norm(b - a) + np.linalg.norm(c - b) + (.030 if sex == "m" else .012)); u = np.where((d < np.linalg.norm(b - a))[:, None], unit(b - a), unit(c - b)); t = unit(np.cross(unit(c - a), [0, 0, 1.])); t2 = np.cross(t, unit(c - a)); th = np.arctan2((out[m] - P) @ t, (out[m] - P) @ t2); o = np.argsort(th[r_]); g = np.interp(th, th[r_][o], (h - d[r_])[o], period=2 * np.pi) * smooth01((d - h + .09) / .08); g[r_] = h - d[r_]; out[m] += u * g[:, None]
    if tail: g = np.abs(np.sin(np.arctan2(out[:, 0], out[:, 2] - F.zc))) ** 3 * smooth01((F.J("pelvis")[1] + .13 - out[:, 1]) / .12) * (arm < .3); out[:, 1] += tail * g
    for i in np.where(big)[0]:
        loc, no, fi, r = F.all.find_nearest(Vector(out[i])); s_ = (out[i] - np.array(loc)) @ np.array(no)
        if s_ < gap and r < .06: out[i] = np.array(loc) + np.array(no) * gap
    shift(p, sex, out - v0); return rebind(p, sex, pencil)
def rebind(p, sex, skirt=False):
    """Ties every vertex to the skin right below it (the makers' ties reach far and pull a garment out of shape on a heavy or a muscular body)."""
    F = fig(sex); v = p.at(M[sex]); body = M[sex]; fs = [t for f in F.f for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]; T = F.__dict__.setdefault("tris", None) or bvh(body, fs); F.tris = T; idx, w = np.zeros((len(v), 3), int), np.zeros((len(v), 3))
    for i, q in enumerate(v):
        loc, no, fi, d = T.find_nearest(Vector(q)); f = fs[fi]; a, b, c = (body[k] for k in f); e0, e1, e2 = b - a, c - a, np.array(loc) - a; d00, d01, d11, d20, d21 = e0 @ e0, e0 @ e1, e1 @ e1, e2 @ e0, e2 @ e1; den = d00 * d11 - d01 * d01 or 1; y = (d11 * d20 - d01 * d21) / den; z = (d00 * d21 - d01 * d20) / den; idx[i] = f; w[i] = (1 - y - z, y, z)
    if skirt:   # below the hips it spans both legs: tied to the nearest place of each, or it would crease down the middle
        from mathutils.kdtree import KDTree
        kd = {}
        for S in (1, -1): q = [i for i in range(NBODY) if W[i, LEG_B].sum() > .3 and body[i, 0] * S > 0]; k = kd[S] = KDTree(len(q)); [k.insert(Vector(body[i]), i) for i in q]; k.balance()
        for i, q in enumerate(v):
            if q[1] < F.J("l-upper-leg")[1] + .02: r = float(smooth01(.5 + q[0] / .16)); idx[i] = kd[1].find(Vector(q))[1], kd[-1].find(Vector(q))[1], idx[i][2]; w[i] = r, 1 - r, 0
    p.idx, p.w, p.off = idx, w, (v - (body[idx] * w[..., None]).sum(1)) / .1; p.scale = [(a, b, abs(body[a, i] - body[b, i]) * 10) for i, (a, b) in enumerate(HEADREF)]; return p
def even_hem(p, sex, h=None, wide=.24, reach=.18, band=None):
    """The lowest edge of the trunk ends at one height; the cloth above follows."""
    v = p.at(M[sex]); e, rim = edges_of(p); b = np.unique(e[rim]); b = b[np.abs(v[b, 0]) < wide]; b = b[v[b, 1] < (v[b, 1].min() + band if band else Jm("spine-2", sex)[1] - .02)]; h = np.median(v[b, 1]) if h is None else h; a = np.arctan2(v[b, 0], v[b, 2]); o = np.argsort(a); m = np.abs(v[:, 0]) < wide; dy = np.interp(np.arctan2(v[:, 0], v[:, 2]), a[o], (h - v[b, 1])[o], period=2 * np.pi); d = np.zeros_like(v); d[:, 1] = dy * smooth01((h + reach + .05 - v[:, 1]) / (reach + .05)) * m; d[b, 1] = h - v[b, 1]; return shift(p, sex, d)
def hold(p, sex, top=True, n=8, calm=.65):
    """The bones a garment moves with: evened out over the cloth; the trunk of a top follows neither the arms nor (much) the legs, so its hem stays level."""
    F = fig(sex); v = p.at(M[sex]); w = (W[p.idx] * np.clip(p.w, 0, None)[..., None]).sum(1); w /= np.maximum(w.sum(1, keepdims=True), 1e-9); e, _ = edges_of(p)
    if top:   # shoulders move just as the skin below them, or straps would float
        g = smooth01((v[:, 1] - F.pit + .01) / .05) * smooth01((F.J("neck")[1] + .01 - v[:, 1]) / .03); near = np.array([F.fw[F.all.find_nearest(Vector(q))[2]] if g[i] > 0 else w[i] for i, q in enumerate(v)]); w = lerp(w, near, g[:, None])
    s = smooth01((F.pit - v[:, 1]) / .06) * (np.abs(v[:, 0]) < F.J("l-shoulder")[0] + .02) if top else 0
    if top:
        up = w[:, ARM_B].sum(1); side = s * (up < .75); y0, y1 = F.J("spine-3")[1], F.J("spine-2")[1] + .06; t = smooth01((v[:, 1] - y0) / (y1 - y0)); a = w[:, ARM_B].sum(1) * side; w[:, ARM_B] *= (1 - side)[:, None]; w[:, BONES.index("chest")] += a * t; w[:, BONES.index("spine")] += a * (1 - t)
        l = w[:, LEG_B].sum(1) * side * calm; w[:, LEG_B] *= (1 - side * calm)[:, None]; w[:, BONES.index("hips")] += l
    i, j = np.concatenate([e[:, 0], e[:, 1]]), np.concatenate([e[:, 1], e[:, 0]]); c = np.maximum(np.bincount(i, minlength=len(v)), 1)[:, None]
    st = 1 if not top else 1 - .75 * g[:, None]
    for _ in range(n): w = w + st * .5 * (np.stack([np.bincount(i, w[j, b], len(v)) for b in range(w.shape[1])], 1) / c - w)
    return w / w.sum(1, keepdims=True)
def skirt_hold(p, sex, w=None):
    """A skirt hangs from the hips and is carried along by both thighs, evenly from side to side."""
    F = fig(sex); v = p.at(M[sex]); hip, knee = F.J("l-upper-leg")[1], F.J("l-knee")[1]; k = smooth01((hip + .025 - v[:, 1]) / .13) * .96; sh = smooth01((knee + .13 - v[:, 1]) / .30) * .95 * k; back = smooth01((F.zc + .02 - v[:, 2]) / .06) * smooth01((knee + .10 - v[:, 1]) / .20); r = smooth01(.5 + v[:, 0] / (.30 - .16 * back)); k = lerp(k, 1, back); sh = lerp(sh, 1, back * smooth01((knee + .08 - v[:, 1]) / .24)); q = np.zeros((len(v), len(BONES))); q[:, BONES.index("hips")] = 1 - k
    for S, m in (("L", r), ("R", 1 - r)): q[:, BONES.index("thigh" + S)] = (k - sh) * m; q[:, BONES.index("shin" + S)] = sh * m
    return q if w is None else lerp(w, q, smooth01((F.J("spine-4")[1] - v[:, 1]) / .10)[:, None])
