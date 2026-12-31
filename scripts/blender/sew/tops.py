# Tops: shirts, T-shirts, sweaters ... drafted from the measures of the body.  blender -b --factory-startup -P tops.py -- name.f [name.m ...]
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cloth.py")).read())
base = dict(nd=(.088, .096), nb=(.020, .026), sn=(.064, .080), tip=(.009, .004), ease=(.010, .011, .012), db=(.052, .012), hem=-.018, tail=.030, sleeve="long", wr=(.118, .138), cuff=(.098, .112), cufh=.052, cap=(.155, .165), open=.075, vee=.036, collar="shirt", ua=0, knit=False, bend=.12, folds=1.3, bands=())
SPEC = dict(
    shirt=dict(),
    tshirt=dict(nd=(.072, .104), sn=(.057, .076), nb=(.024, .040), tail=.020, hem=-.004, sleeve=.17, open=None, collar="crew", knit=True, ease=(.008, .012, .006), tip=.010, cap=(.135, .145), cuff=None),
    crop=dict(nd=(.076, .104), sn=(.058, .076), nb=(.024, .040), tail=.020, hem=.115, sleeve=.15, open=None, collar="crew", knit=True, ease=(.008, .014, .014), tip=.010, cap=(.135, .145), cuff=None),
    polo=dict(nd=(.082, .100), nb=(.022, .034), tail=.020, hem=-.004, sleeve=.18, open=.075, vee=.022, collar="polo", knit=True, ease=(.009, .012, .006), tip=.010, cap=(.140, .150), cuff=None),
    tank=dict(nd=(.130, .150), nb=(.095, .100), sn=(.084, .108), tip=(-.030, -.040), tail=.020, hem=-.004, sleeve=None, open=None, collar="bind", knit=True, ease=(.002, .006, .004), ua=(.004, -.004), db=(.022, .012), folds=.8),
    sweater=dict(nd=(.068, .100), sn=(.057, .076), nb=(.022, .038), tail=.020, hem=-.010, open=None, collar="rib", knit=True, ease=(.022, .030, .004), tip=.018, cap=(.125, .135), wr=(.125, .145), cuff=(.088, .100), cufh=.055, bend=.45, bands=("hem", "cuff")),
    dress=dict(nd=.120, nb=.060, sn=(.080, .100), tip=-.016, tail=.012, hem=-.36, sleeve=None, open=None, collar='bind', ease=(.006, .010, .010), ua=.008),
    hoodie=dict(nd=(.086, .104), nb=(.022, .034), tail=.020, hem=-.012, open=None, collar="hood", knit=True, ease=(.030, .038, .006), tip=.022, cap=(.120, .130), wr=(.130, .150), cuff=(.088, .100), cufh=.060, bend=.55, bands=("hem", "cuff")),
)
def spec(name, b): i = 0 if b.sex == "f" else 1; return {k: v[i] if isinstance(v, tuple) and len(v) == 2 and k != "bands" else v for k, v in {**base, **SPEC[name]}.items()}

def draft(p, b, H):
    c = Cut(H); f_ = b.sex == "f"; HEM = b.pel + p["hem"]; SHM = HEM + p["tail"]; UA = b.UA + p["ua"]; LV = b.LV; DB = p["db"]; eb, ew, eh = p["ease"]; WY, BY, HY = b.WY, b.BY, b.HY
    ease = lambda y: float(np.interp(y, [HY, WY, BY], [eh, ew, eb])); wd = not p["knit"] and f_; k_ = 1.
    FD = (.082 if f_ else .10, .016 * k_ * f_, WY - .11, WY, BY - .06); BD = (.078 if f_ else .095, (.026 if f_ else .012) * k_, WY - .13, WY, BY - .03); dart = lambda d, y: d[1] * float(np.interp(y, d[2:], [0, 1, 0]))
    if HEM > WY - .10: FD, BD = (FD[0], 0, *FD[2:]), (BD[0], 0, *BD[2:])     # too short for darts
    def half(front):
        d = FD if front else BD; k = 0 if front else 1; ys = np.linspace(SHM, UA, 40); side = np.array([[b.arcs(y)[k] + ease(y) + dart(d, y), y] for y in ys]); top = UA + (DB if front else 0)
        ov = lambda u: (lambda q: (LV + (.016 if f_ else .008) if front else LV - .006) + (q[2] if front else q[1][-1] - q[2]))(b.prof(u)); w = b.wide; tx = b.shX + p["tip"]; snp = (p["sn"], ov(p["sn"])); tip = (tx, ov(min(tx, w)) - max(0, tx - w) * .7); nd, nb = p["nd"], p["nb"]
        rd = .84 if p['collar'] in ('crew', 'rib') else .62; neck = bez([(0, snp[1] - nd), (snp[0] * rd, snp[1] - nd), (snp[0], snp[1] - nd * .51), snp]) if front else bez([(0, snp[1] - nb), (snp[0] * .70, snp[1] - nb), (snp[0], snp[1] - nb * .6), snp])
        ub = side[-1, 0]; cw = tx - .007 if front else tx + .004; g = lambda t: lerp(top, tip[1], t); ah = np.concatenate([bez([tip, (tip[0] - .012, tip[1] - .05), (cw, g(.62)), (cw + .002, g(.46))])[:-1], bez([(cw + .002, g(.46)), (cw + .006, g(.20)), (lerp(cw, ub, .50), top + .004), (ub, top)])])
        t = np.linspace(0, 1, 16)[:, None]; return dict(side=side, neck=neck, sh=np.array(snp) * (1 - t) + np.array(tip) * t + np.array([.4, .9]) * .006 * t * (1 - t), ah=ah, ub=ub, top=top)
    F, B = half(True), half(False)
    def ring(u, y, front, off):
        yy = min(y, LV); q = b.rg(yy); s = run(q); k = b.side(q); r = abs(u) / (b.arcs(yy)[0 if front else 1] + ease(yy) + dart(FD if front else BD, yy)); t = r * s[k] if front else s[-1] - r * (s[-1] - s[k]); x, z = np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1]); n = unit(np.array([x * .9, z])); return np.array([(x + n[0] * off) * np.sign(u or 1), y, z + n[1] * off + b.ZC])
    def place(front, sg=0):
        def go(q):
            u, y = q; u = sg * 1e-6 if sg and abs(u) < 1e-6 else u; up = y - (LV + DB * .23 if front else LV); yb = y - DB * float(sm((y - BY + .064) / (UA + DB - BY + .064))) if front else y; a = ring(u, min(yb, LV), front, .012); t = float(sm((up + .01) / .05) * (1 - sm((abs(u) - b.shX + .009) / .02)))
            if t == 0: return a
            pr, l, m = b.prof(u); s = max(up, 0); s = s if front else l[-1] - s; w = np.array([np.interp(s, l, pr[:, k]) for k in range(3)]); w[0] = u; return lerp(a + [0, max(up, 0) * (1 - t), 0], w, t)
        return go
    c.axis = lambda name, q: np.array([0, q[1], b.ZC]) if name[:5] in ("front", "back") else (lambda s, a, e: a + (e - a) * (((q - a) @ (e - a)) / ((e - a) @ (e - a))))(1 if name[-1] == "L" else -1, *[(b.J["l_" + j] * [1 if name[-1] == "L" else -1, 1, 1]) for j in (("elbow", "hand") if name.startswith("cuff") else ("shoulder", "elbow"))])
    yd0, yd1 = BY - .046, BY - .046 + DB; apex = .112 if f_ else .14; s = F["side"]; fx = lambda y: np.interp(y, s[:, 1], s[:, 0]); lowF = np.array([[fx(y), y] for y in np.linspace(SHM, yd0, 30)]); upF = np.array([[fx(y), y + DB] for y in np.linspace(yd0, UA, 8)]); sB = B["side"]; fB = lambda p0, p1: np.array([[np.interp(y, sB[:, 1], sB[:, 0]), y] for y in np.linspace(p0, p1, 30)])
    nlow, nup, nF, nB, nsh = c.n(lowF), c.n(upF), c.n(F["ah"]), c.n(B["ah"]), c.n(F["sh"]); topy = F["neck"][0, 1]; O = topy - p["open"] if p["open"] else None
    def eye(d): u, w, lo, mid, hi = d; m = max(3, c.n(hi - lo)); y = np.linspace(lo, hi, m + 1); h = np.array([dart(d, q) / 2 for q in y]); return np.concatenate([np.stack([u - h, y], 1), np.stack([u + h, y], 1)[1:-1][::-1]])
    def hem_(e, up):   # it meets the side seam at a right angle, or the corner would stick out
        d = unit(up - e); n = np.array([d[1], -d[0]]); return bez([(0, HEM), (e[0] * .45, HEM), e - n * e[0] * .30, e])
    def front(sg):
        nk = F["neck"][::-1]; tipd = np.array([apex, (yd0 + yd1) / 2]); a, d = lowF[-1], upF[0]; nd = c.n(seg(a, tipd)); hem = hem_(lowF[0], lowF[4]); parts = [("hem", cut(hem, c.n(hem))), ("low", cut(lowF, nlow)), ("d1", cut(seg(a, tipd), nd)), ("d2", cut(seg(tipd, d), nd)), ("up", cut(upF, nup)), ("ah", cut(F["ah"][::-1], nF)), ("sh", cut(F["sh"][::-1], nsh)), ("neck", cut(nk, c.n(nk)))]
        if O: parts += [("cf1", cut(seg((0, topy), (0, O)), c.n(topy - O))), ("cf0", cut(seg((0, O), (0, HEM)), c.n(O - HEM)))]
        else: parts += [("cf0", cut(seg((0, topy), (0, HEM)), c.n(topy - HEM)))]
        ey = [eye(FD)] if FD[1] > .003 else []; m = np.array([sg, 1.]); E, h = c.piece([(k, q * m) for k, q in parts], place(True, sg), "front" + "LR"[sg < 0], [q * m for q in ey]); c.sew(E["d1"][:-1], E["d2"][::-1][:-1]); [c.dart(i, not wd) for i in h]
        if not wd: c.mute.update(int(q) for k in ("d1", "d2") for q in E[k])
        if not p["open"] or p["collar"] != "shirt": c.mute.update(int(q) for q in E["cf0"])
        return E
    def back():
        hem = hem_(sB[0], sB[4]); r = [("hemL", cut(hem, c.n(hem))), ("lowL", cut(fB(SHM, yd0), nlow)), ("upL", cut(fB(yd0, UA), nup)), ("ahL", cut(B["ah"][::-1], nB)), ("shL", cut(B["sh"][::-1], nsh)), ("neckL", cut(B["neck"][::-1], c.n(B["neck"])))]; l = [(k[:-1] + "R", (q * [-1, 1])[::-1]) for k, q in r[::-1]]; ey = eye(BD); E, h = c.piece(r + l, place(False), "back", [ey, ey * [-1, 1]] if BD[1] else []); [c.dart(i, not wd) for i in h]; return {k: i if k[-1] == "L" else i[::-1] for k, i in E.items()}
    FL, FR, BK = front(1), front(-1), back(); c.sew(FL["cf0"], FR["cf0"])
    for f, s_ in ((FL, "L"), (FR, "R")): [c.sew(f[k], BK[k + s_]) for k in ("low", "up", "sh")]
    if O:
        for E, sg in ((FL, 1), (FR, -1)): h = c_flat = np.concatenate(c.P)[E["cf1"], 1]; q = (h - h.min()) / (np.ptp(h) + 1e-9); c.pull.append((E["cf1"], 0, sg * (.001 + p["vee"] * q ** 1.1), .15))
    if p["sleeve"]:
        A, El, Hd = (b.J["l_" + k] for k in ("shoulder", "elbow", "hand")); L1, L2 = np.linalg.norm(El - A), np.linalg.norm(Hd - El); long = p["sleeve"] == "long"; CH, top_ = p["cap"], .022; CU = p["cufh"] if long else 0; SL = (L1 + L2 + top_ - CH - CU + .012) if long else p["sleeve"] - CH + top_; want = (ln(F["ah"]) + ln(B["ah"])) * 1.01; w = .15; cap = lambda w: np.concatenate([bez([(0, CH), (w * .38, CH), (w * .52, CH * .46), (w * .66, CH * .26)])[:-1], bez([(w * .66, CH * .26), (w * .80, CH * .06), (w * .90, 0), (w, 0)])])
        for _ in range(40): w *= 1 + (want / 2 / ln(cap(w)) - 1) * .6
        WR = p["wr"] if long else w * .86; CW = p["cuff"] if long else WR; print("sleeve half width %.3f" % w)
        def on_arm(sg, cuff):
            def go(q):
                x, y = q[0] * sg, q[1] - (SL + CU if cuff else 0); d = CH - top_ - y; u1, u2 = (El - A) / L1, (Hd - El) / L2; t = float(sm((d - L1 + .05) / .10)); o = lerp(A + u1 * d, El + u2 * (d - L1), t); ax = unit(lerp(u1, u2, t)); out = np.array([-ax[1], ax[0], 0]); out = unit(out - ax * (out @ ax)); fr = np.cross(out, ax); fr *= np.sign(fr[2]); wid = np.interp(-y, [0, SL * .45, SL, SL + CU + 1e-6], [w, lerp(w, WR, .4), WR, CW]) if long else np.interp(-y, [0, SL], [w, WR]); th = x / wid * np.pi * .97; r = max(wid / np.pi, (.048 if y > -SL * .6 else .036) + (0 if f_ else .008)) + .004; return (o + out * math.cos(th) * r + fr * math.sin(th) * r) * [sg, 1, 1]
            return go
        for sg, f, s_ in ((1, FL, "L"), (-1, FR, "R")):
            r = cap(w); un = seg((w, 0), (lerp(w, WR, .4 if long else .5), -SL * (.45 if long else .5)), (WR, -SL)); nu = c.n(un); nh = c.n(WR); m = np.array([sg, 1]); E, _ = c.piece([(k, q * m) for k, q in [("hem", cut(seg((-WR, -SL), (WR, -SL)), 2 * nh)), ("uF", cut(un[::-1], nu)), ("cF", cut(r[::-1], nF)), ("cB", cut(r * [-1, 1], nB)), ("uB", cut(un * [-1, 1], nu))]], on_arm(sg, 0), "sleeve" + s_)
            c.sew(E["cF"], f["ah"]); c.sew(E["cB"][::-1], BK["ah" + s_]); c.sew(E["uF"], E["uB"][::-1])
            if long: m2, k3 = 2 * nh, max(3, c.n(CU)); G, _ = c.piece([(k, q * m) for k, q in [("t", cut(seg((-CW, CU), (CW, CU)), m2)), ("r", cut(seg((CW, CU), (CW, 0)), k3)), ("b", cut(seg((CW, 0), (-CW, 0)), m2)), ("l", cut(seg((-CW, 0), (-CW, CU)), k3))]], on_arm(sg, 1), "cuff" + s_); c.sew(E["hem"], G["t"]); c.sew(G["r"], G["l"][::-1])
    c.marks = dict(fl=FL["neck"], fr=FR["neck"], bl=BK["neckL"], br=BK["neckR"], c0=FL["cf0"], cl=FL.get("cf1"), cr=FR.get("cf1")); c.hem = HEM; return c.done()

def even(c, n, sm_=0):
    for _ in range(sm_): c = np.concatenate([c[:1], (c[:-2] + 2 * c[1:-1] + c[2:]) / 4, c[-1:]])
    return cut(c, n - 1)
def even_ring(c, n, k):
    c = cut(np.concatenate([c, c[:1]]) if np.linalg.norm(c[0] - c[-1]) > 1e-9 else c, n - 1)[:-1]
    for _ in range(k): c = (np.roll(c, 1, 0) + 2 * c + np.roll(c, -1, 0)) / 4
    return np.concatenate([c, c[:1]])
def off(p, B, d, out=None):
    q, n = (np.array(a) for a in B.find_nearest(Vector(p))[:2])
    if out is not None and n @ out < 0: n = -n
    h = (p - q) @ n; return p + n * (d - h) if h < d else p
mir = lambda p: (p + p[::-1] * [-1, 1, 1]) / 2
def trims(p, b, c, x):
    """Collar, bands, buttons, hood: laid on the sewn garment."""
    m = {k: c.W[np.asarray(i)] for k, i in c.marks.items() if i is not None}; chain = lambda a, q: np.concatenate([a, q[1:]] if a[-1] == q[0] else [a, q[::-1][1:]] if a[-1] == q[-1] else [a[::-1], q[1:]] if a[0] == q[0] else [a[::-1], q[::-1][1:]]); half = lambda f, k: chain(f if x[f[0], 2] > x[f[-1], 2] else f[::-1], k)
    loop = x[np.concatenate([half(m["fl"], m["bl"]), half(m["fr"], m["br"])[::-1][1:]])]; Bs, Bb = tree(x, c.TW), b.BV; up = np.array([0, 1., 0]); kind = p["collar"]; out = []; n = 97; s = np.linspace(-1, 1, n); o_ = lambda C: unit(np.stack([C[:, 0], np.zeros(len(C)), C[:, 2] - b.J["neck"][2] + .014], 1)); body_n = lambda q: np.array(Bb.find_nearest(Vector(q))[1])
    thin = lambda g, r, k: np.asarray(g)[np.linspace(0, len(g) - 1, r).round().astype(int)][:, np.linspace(0, len(g[0]) - 1, k).round().astype(int)]
    if kind in ("crew", "rib", "bind"):
        C = mir(even_ring(loop, n, 14 if kind == 'bind' else 26)); o = o_(C); h = dict(crew=.017, rib=.024, bind=.009)[kind]; rows = []
        nr = np.array([body_n(q) for q in C]); tg = np.gradient(C, axis=0); tg[0] = tg[-1] = tg[0] + tg[-1]; tg = unit(tg); rise = unit(np.cross(tg, nr)); rise *= np.sign((rise * up).sum(1) + 1e-9)[:, None]; rise = rise if kind == 'bind' else unit(rise - o * .55)   # leans against the neck
        for t, z in ((-.35 if kind == "bind" else -.62, .0022), (-.05, .0034), (.25, .0040), (.6, .0036), (1., .0020), (1.0, -.0005)): rows.append(np.array([off(q, Bb, .0035 + max(z, 0) * .5, nr[i]) for i, q in enumerate(C + rise * h * t + nr * z)]))
        out.append(dict(g=thin(rows, 6, 49), edge=(1, 0, 0, 0), rib=.0062 if kind == "rib" else .0040 if kind == "crew" else 0))
    if kind in ("shirt", "polo"):
        C = mir(even(loop, n, 30)); tg = unit(np.gradient(C, axis=0)); o = o_(C); end = np.clip((np.abs(s) - .55) / .45, 0, 1); f = 1 if kind == "shirt" else .72; tilt = unit(unit(.25 * end[:, None] * o + up) - .10 * (1 - end)[:, None] * o); hs = (.029 - .008 * end ** 3) * f; rows = [mir(np.array([off(q, Bb, .0045, o[i]) for i, q in enumerate(C + tilt * (hs * k / 4)[:, None])])) for k in range(5)]; top = rows[-1]; w = (.043 + .017 * end ** 2) * (1 if kind == "shirt" else .92); fwd = np.where(s < 0, -1, 1)[:, None] * tg * (end ** 3)[:, None]; K = 10; leaf = []
        for k in range(1, K + 1):
            t = k / K; a = min(1, t * 5); q = top + o * (.0045 * math.sin(a * math.pi / 2) + .022 * t * t) + up * (.0022 * math.sin(a * math.pi) - w * t)[:, None] + fwd * (.016 * t); q = np.array([off(off(r, Bb, .012, o[i]), Bs, .0062, body_n(r)) if abs(s[i]) < .6 else off(r, Bb, .012, o[i]) for i, r in enumerate(q)])
            for _ in range(2): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
            leaf.append(mir(q))
        leaf = np.array(leaf); fr = np.clip((np.abs(s) - .50) / .15, 0, 1)
        def zf(q):
            a = [h[0][2] + g for h, g in ((B_.ray_cast(Vector((q[0], q[1], .5)), Vector((0, 0, -1))), g) for B_, g in ((Bs, .0072), (Bb, .0105))) if h[0] is not None and h[0][2] > -.02]; return max(a) if a else -9
        for _ in range(5):
            q = leaf.copy(); q[1:-1] = (leaf[:-2] + 2 * leaf[1:-1] + leaf[2:]) / 4; q[:, 1:-1] = (q[:, :-2] + 2 * q[:, 1:-1] + q[:, 2:]) / 4; q[:, [0, -1]] = (leaf[:, [0, -1]] + q[:, [0, -1]]) / 2; leaf = q; z = np.array([[zf(r) for r in l] for l in leaf]); leaf[..., 2] += np.maximum(z - leaf[..., 2], 0) * fr * np.linspace(.35, 1, K)[:, None]
        g = np.array(rows + [mir(l) for l in leaf]); out.append(dict(g=g[[0, 2, 4, 5, 6, 8, 10, 12, 14]][:, np.linspace(0, n - 1, 41).round().astype(int)]))
        c0 = x[m["c0"]]; c0 = c0[np.argsort(c0[:, 1])]; top0 = c0[-1, 1]
        for sg, e, lift in ((1, "cl", .0030), (-1, "cr", .0014)):
            e = x[m[e]]; e = e[np.argsort(e[:, 1])]; line = np.concatenate([c0, e[1:] if np.linalg.norm(e[0] - c0[-1]) < 1e-6 else e]); line = even(even(line, 220, 6)[:-5], 110, 3); line = line if kind == "shirt" else even(line[line[:, 1] > top0 - .055], 110); G = []
            for u in np.linspace(-.013, .015, 7):
                q = []
                for r in line + np.array([u * sg, 0, 0]): h = Bs.ray_cast(Vector((r[0], r[1], .5)), Vector((0, 0, -1))); op = r[1] > top0 - .01; z = h[0][2] if h[0] is not None and abs(h[0][2] - r[2]) < .03 else r[2]; q.append((r[0], r[1], (max(z, r[2] - .001) if op else z) + lift + (.0012 if op else 0)))
                G.append(even(np.array(q), 110, 8))
            if sg > 0: BL = (G[3] + G[2]) / 2
            out.append(dict(g=thin(G if sg < 0 else G[::-1], 3, 30 if kind == "shirt" else 12)))
        ys = np.linspace(BL[0, 1] + .055, top0 + .004, 6 if b.sex == "f" else 7) if kind == "shirt" else [top0 - .036, top0 + .002]
        for y in ys:
            i = int(np.argmin(np.abs(BL[:, 1] - y))); q = BL[i]; t = unit(BL[min(i + 2, 109)] - BL[max(i - 2, 0)]); nn = unit(np.cross([1, 0, 0], t)); nn *= np.sign(nn[2]); ex = np.cross(t, nn); out.append(dict(g=np.array([[q + nn * (.0004 + h) + (ex * math.cos(a) + t * math.sin(a)) * r for a in np.linspace(0, 2 * np.pi, 11)] for r, h in ((.0001, .0016), (.0032, .0016), (.0052, .0022), (.0056, 0))]), slot=1, edge=(0, 0, 0, 0), hard=True, wh=(.02, .012), share="btn"))
    if kind == "hood":
        C = mir(even(loop, n, 24)); o = o_(C); bk = np.clip(1 - np.abs(s) / .92, 0, 1); bk = bk * bk * (3 - 2 * bk); rows = []; A_ = .011 + .046 * bk; B_ = .016 + .020 * bk; dn = .006 + .115 * bk ** 1.3
        for t in np.linspace(0, 1, 13):
            a = min(1, t / .55) * math.pi; q = C + o * (A_ * (1 - math.cos(a)) / 1.0)[:, None] + up * (B_ * math.sin(a))[:, None]
            if t > .55: r = (t - .55) / .45; q = q - up * (dn * r)[:, None] - o * (A_ * 1.2 * r ** 2)[:, None]
            q = np.array([off(off(r_, Bb, .004 + .006 * min(1, t * 4), o[i]), Bs, .003, body_n(r_)) if t > .12 else off(r_, Bb, .004, o[i]) for i, r_ in enumerate(q)]); q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4; rows.append(mir(q))
        G = np.array(rows)
        for _ in range(2): q = G.copy(); q[1:-1] = (G[:-2] + 2 * G[1:-1] + G[2:]) / 4; q[:, 1:-1] = (q[:, :-2] + 2 * q[:, 1:-1] + q[:, 2:]) / 4; G = q
        out.append(dict(g=thin(G, 11, 41)))
        def lay(u, y, l): h = Bs.ray_cast(Vector((u, y, .6)), Vector((0, 0, -1))); return np.array([u, y, h[0][2] + l]) if h[0] is not None else None
        hw = .105 if b.sex == "f" else .125; y0 = c.hem + .035; y1 = y0 + .145; G = []
        for t in np.linspace(0, 1, 9): w = hw * (1 if t < .30 else lerp(1, .60, (t - .30) / .70)); r = [lay(u * w, lerp(y0, y1, t), .0035) for u in np.linspace(-1, 1, 13)]; G.append(r)
        if all(q is not None for r in G for q in r): out.append(dict(g=np.array(G)))
        for sg in (1, -1):   # the cords
            e = C[-1 if C[-1, 0] * sg > 0 else 0] + np.array([sg * .018, -.004, 0]); ps = [lay(e[0] + sg * .010 * t, e[1] - .15 * t, .0045) for t in np.linspace(0, 1, 9)]; ps = even(np.array([q for q in ps if q is not None]), 9, 2); out.append(dict(g=np.array([[q + np.array([math.cos(a), 0, math.sin(a)]) * .0026 for a in np.linspace(0, 2 * np.pi, 6)] for q in ps]), slot=1, edge=(0, 0, 0, 0), wh=(.02, .15), share="cord"))
    return out

def make(full):
    name, sex = (full + ".f").split(".")[:2]; worn = .011 if name not in ("dress", "crop") else 0; b = make.b.get((sex, worn)) or Body(sex, worn); make.b[sex, worn] = b; p = spec(name, b); fine = draft(p, b, float(os.environ.get("H", ".0095"))); low = draft(p, b, float(os.environ.get("HL", ".0215"))); x = sew(fine, b, bend=p["bend"], off=.004 if not p["knit"] or name in ("tshirt", "crop", "polo", "tank") else .006); x = iron(x, fine.TW, [((sg * (b.shX - .002), b.UA - .007, b.shZ + .010), .062) for sg in (1, -1)] if p["sleeve"] else ())
    lim = x[:, 1].min() + .075; x = even_rim(x, fine.TW, lambda q: (q[:, 1] < lim) & (np.abs(q[:, 0]) < b.shX + .06))
    if not p["sleeve"]: x = even_rim(x, fine.TW, lambda q: (np.abs(q[:, 0]) > b.shX - .055) & (np.abs(q[:, 1] - b.UA) < .06), 14, .012)
    if name == "tank" and sex == "f":   # a close knit stretches where a woven cloth would fold: most of the folds round the waist go
        f = lambda y, u: (u, y, float(np.interp(abs(u), b.rg(y)[:60, 0], b.rg(y)[:60, 1])) + b.ZC); x = lerp(x, iron(x, fine.TW, [(f(y, u), .085) for y in np.arange(b.pel + .06, b.BY - .06, .03) for u in (-.12, -.06, 0, .06, .12)]), .72)
    ribs = [(k, fine.hem, fine.hem + .05, .0075) for k in ("frontL", "frontR", "back")] if "hem" in p["bands"] else []; ribs += [("cuff" + s, -.01, p["cufh"] + .01, .0065) for s in "LR"] if "cuff" in p["bands"] else []
    bake(f"{HERE}/{full}.npz", fine, x, low, trims(p, b, fine, x), ribs, p["folds"], seam=1. if not p["knit"] else .8)
make.b = {}
for a in sys.argv[sys.argv.index("--") + 1:]: make(a)
