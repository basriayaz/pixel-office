# Trousers, shorts and skirts, drafted from the measures of the body.  blender -b --factory-startup -P bottoms.py -- pants.f [skirt ...]
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cloth.py")).read())
# round the leg: thigh, knee and hem = how much wider than the leg (hem: girth); rise = the waist above the middle of the pelvis; leg = where it ends (0 = ankle, 1 = crotch)
base = dict(kind="legs", ease=.010, thigh=(.012, .030), knee=(.030, .050), hem=(.300, .400), rise=(.060, .070), leg=.03, style="jeans", bend=.35, folds=1.3, drop=0, band=.036)
SPEC = dict(
    pants=dict(),
    trousers=dict(style="suit", thigh=(.026, .050), knee=(.070, .090), hem=(.360, .430), bend=.45, ease=.012),
    cargo=dict(style="cargo", thigh=(.050, .075), knee=.120, hem=(.360, .420), ease=.018, bend=.35),
    joggers=dict(style="jog", thigh=(.040, .070), knee=.100, hem=(.250, .290), ease=.018, bend=.35),
    shorts=dict(style="jeans", leg=(.80, .66), thigh=.060, hem=None), bermuda=dict(style="suit", leg=(.52, .50), thigh=.055, hem=None),
    skirt=dict(kind="skirt", style="skirt", ease=.010, leg=.62, taper=.06, bend=.5, rise=(.070, .070)), longskirt=dict(kind="skirt", style="skirt", ease=.012, leg=.22, taper=.26, bend=.4, rise=(.070, .070)))
def spec(name, b): i = 0 if b.sex == "f" else 1; return {k: v[i] if isinstance(v, tuple) else v for k, v in {**base, **SPEC[name]}.items()}

class Legs:
    """The girth of one leg (the left one) at every height, as a taut thread that starts at its outside and runs over the front."""
    def __init__(g, b):
        F = b.F[(b.V[b.F][:, :, 0] > -.004).all(1) & (b.arm[b.F].mean(1) < .3)]; g.E = np.concatenate([np.stack([F[:, i], F[:, (i + 1) % 4]], 1) for i in range(4)]); g.V = b.V
        mid = np.where((np.abs(b.V[:, 0]) < .003) & (b.arm < .2) & (np.arange(len(b.V)) < 13380))[0]; g.yc = float(b.V[mid, 1].min()); g.foot = b.J["l_ankle"][1]; g.knee = b.J["l_knee"][1]; g.YS = np.arange(g.foot - .02, g.yc - .003, .01); g.R = [g.ring(y) for y in g.YS]
        C = np.array([r[0] for r in g.R]); P = np.array([r[1] for r in g.R])
        for _ in range(3): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4; P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        g.C, g.P = C, P
    def ring(g, y, n=145):
        p, q = g.V[g.E[:, 0]], g.V[g.E[:, 1]]; m = (p[:, 1] - y) * (q[:, 1] - y) < 0; t = ((y - p[m, 1]) / (q[m, 1] - p[m, 1]))[:, None]; p = (p[m] + (q[m] - p[m]) * t)[:, [0, 2]]; c = (p.min(0) + p.max(0)) / 2; f = np.linspace(0, 2 * np.pi, n); u = np.stack([np.cos(f), np.sin(f)], 1); h = ((p - c) @ u.T).max(0); d = np.gradient(np.concatenate([h[-2:-1], h, h[1:2]]), f[1])[1:-1]; o = h[:, None] * u + d[:, None] * np.stack([-np.sin(f), np.cos(f)], 1); o[-1] = o[0]; return c, o
    def at(g, y): u = float(np.clip((y - g.YS[0]) / .01, 0, len(g.YS) - 1.001)); i = int(u); t = u - i; return lerp(g.C[i], g.C[i + 1], t), lerp(g.P[i], g.P[i + 1], t)
    def girth(g, y): return ln(g.at(y)[1])
    def halves(g, y): p = g.at(y)[1]; s = run(p); k = int(np.argmin(p[:, 0])); return s[k], s[-1] - s[k]

def draft_legs(p, b, H):
    c = Cut(H); g = Legs(b); f_ = b.sex == "f"; yc = g.yc - .006 - p["drop"]; top = b.pel + p["rise"]; HIP = max(yc + .07, b.pel - .03); low = lerp(g.foot, yc, p["leg"]); full = p["leg"] < .2
    hemg = p["hem"] if p["hem"] else g.girth(low) + p["thigh"]
    def width(y): return float(np.interp(y, [low, g.knee, yc - .05, yc], [hemg, g.girth(g.knee) + p["knee"], g.girth(yc - .05) + p["thigh"], g.girth(yc - .01) + p["thigh"]])) if low < g.knee - .05 else float(np.interp(y, [low, yc - .02, yc], [hemg, g.girth(yc - .02) + p["thigh"], g.girth(yc - .01) + p["thigh"]]))
    share = lambda front: .47 if front else .53; dw = (.0 if p["style"] == "jog" else .010, .022 if f_ else .014); trunk = lambda y, k: b.arcs(max(y, yc))[k] + p["ease"]
    def panel(front):
        k = 0 if front else 1; w0 = width(yc) * share(front); xo = w0 / 2; xc = xo - trunk(HIP, k); xi = -w0 / 2
        if xc < xi + .02: xc = xi + .02
        up = (0 if front else .022); lean = 0 if front else .016; dt = dw[k]; d = lambda y: dt * float(sm((y - HIP) / (top - HIP)))
        ys = np.linspace(low, yc, 40); out = [[width(y) * share(front) / 2, y] for y in ys]; ins = [[-width(y) * share(front) / 2, y] for y in ys]; yt = np.linspace(yc, top, 24)[1:]; side = [[lerp(xo, xc + trunk(y, k) + d(y), float(sm((y - yc) / (HIP - yc)))), y] for y in yt]; side = np.array(out + side)
        for _ in range(6): side[1:-1, 0] = (side[:-2, 0] + 2 * side[1:-1, 0] + side[2:, 0]) / 4
        cr = np.concatenate([bez([(xi, yc), (lerp(xi, xc, .62), yc - .002), (xc, lerp(yc, HIP, .30)), (xc, HIP)])[:-1], seg((xc, HIP), (xc + lean, top + up))]); waist = bez([(xc + lean, top + up), (lerp(xc + lean, side[-1, 0], .35), top + up * .6), (lerp(xc + lean, side[-1, 0], .7), top + up * .1), side[-1]]); mid = lerp(xc + lean, side[-1, 0], .52); return dict(side=side, ins=np.array(ins), cr=cr, waist=waist, xc=xc, dart=(mid, dt, top + up * .35, HIP + .02), k=k)
    F, B = panel(True), panel(False); nl, ni = c.n(F["side"]), c.n(F["ins"]); nh = {1: c.n(hemg * share(True)), 0: c.n(hemg * share(False))}
    def place(front, sg):
        q = F if front else B; ob, on = q["side"], q["ins"]; k = q["k"]
        def go(a):
            x, y = a[0] * sg, a[1]; yl = min(y, yc - .012); o_ = np.interp(y, ob[:, 1], ob[:, 0]); i_ = np.interp(y, on[:, 1], on[:, 0]) if y < yc else on[-1, 0]; t = np.clip((o_ - x) / (o_ - i_ + 1e-9), 0, 1); cc, pp = g.at(yl); s = run(pp); m = int(np.argmin(pp[:, 0])); l = t * s[m] if front else s[-1] - t * (s[-1] - s[m]); v = np.array([np.interp(l, s, pp[:, j]) for j in range(2)]); v = v + unit(v) * .010 + cc; leg = np.array([v[0], y, v[1]])
            if y <= yc: return leg * [sg, 1, 1]
            r = b.rg(y); s = run(r); m = b.side(r); u = np.clip((x - q["xc"]) / (o_ - q["xc"]), -.25, 1); l = abs(u) * s[m] if front else s[-1] - abs(u) * (s[-1] - s[m]); v = np.array([np.interp(l, s, r[:, j]) for j in range(2)]); v = v + unit(v) * (.010 - .007 * float(sm((y - HIP) / (top - HIP)))); tr = np.array([v[0] * np.sign(u + 1e-9), y, v[1] + b.ZC]); tr[0] = max(tr[0], .001); return lerp(leg, tr, float(sm((y - yc) / .075))) * [sg, 1, 1]
        return go
    def ax(name, q): sg = 1 if name[-1] == "L" else -1; cc = g.at(min(q[1], yc - .012))[0]; t = float(sm((q[1] - yc) / .075)); return np.array([lerp(cc[0], .0, t) * sg, q[1], lerp(cc[1], b.ZC, t)])
    c.axis = ax; Ew, c.lines = {}, []
    for front in (1, 0):
        q = F if front else B
        for sg, s_ in ((1, "L"), (-1, "R")):
            m = np.array([sg, 1.]); hem = seg(q["ins"][0], q["side"][0]); md, w, y1, y0 = q["dart"]; parts = [("hem", cut(hem, nh[front])), ("side", cut(q["side"], nl))]; nm = ("front" if front else "back") + s_
            wa = q["waist"][::-1]; j = lambda x: np.array([x, np.interp(x, q["waist"][:, 0], q["waist"][:, 1])])
            if w: nd = c.n(y1 - y0); tip = np.array([md, y0]); a, d = j(md + w / 2), j(md - w / 2); l1 = np.concatenate([wa[wa[:, 0] > a[0] + .002], [a]]); l2 = np.concatenate([[d], wa[wa[:, 0] < d[0] - .002]]); parts += [("w1", cut(l1, c.n(l1))), ("d1", cut(seg(a, tip), nd)), ("d2", cut(seg(tip, d), nd)), ("w2", cut(l2, c.n(l2)))]
            else: parts += [("w1", cut(wa, c.n(wa)))]
            cr = q["cr"][::-1]; parts += [("cr", cut(cr, c.n(cr))), ("ins", cut(q["ins"][::-1], ni))]; E, _ = c.piece([(k, v * m) for k, v in parts], place(front, sg), nm); Ew[nm] = E
            if w: c.sew(E["d1"][:-1], E["d2"][::-1][:-1]); (p["style"] != "suit" or front) and c.mute.update(int(i) for k in ("d1", "d2") for i in E[k])
            L = lambda *pts: c.lines.append((nm, np.array(pts) * m)); xc, xs = q["xc"], q["side"][-1, 0]; sx = lambda y: np.interp(y, q["side"][:, 1], q["side"][:, 0])
            if front:
                if p["style"] in ("jeans", "cargo"): L(*bez([(xc + .055 if 0 else lerp(xc, xs, .45), top - .002), (lerp(xc, xs, .50), top - .052), (lerp(xc, xs, .75), top - .066), (sx(top - .066), top - .066)], 10))
                elif p["style"] in ("suit", "jog"): L((lerp(xc, xs, .72), top - .004), (sx(top - .15), top - .15))
                if sg > 0 and p["style"] != "jog": L(*[(xc + .034, top), (xc + .034, HIP + .02), *bez([(xc + .034, HIP + .02), (xc + .033, HIP), (xc + .015, HIP - .012), (xc, HIP - .014)], 8)])
                if p["style"] == "suit": L(*[(0, y) for y in np.linspace(low, HIP, 12)])
            else:
                if p["style"] in ("jeans", "cargo"): L((q["cr"][-1, 0] - .004, top - .035), (sx(top - .012), top - .012 - .010))
                elif p["style"] == "suit" and not f_ or p["style"] == "suit": L((lerp(xc, xs, .28), top - .058), (lerp(xc, xs, .80), top - .062))
    for s_ in "LR": c.sew(Ew["front" + s_]["side"], Ew["back" + s_]["side"]); c.sew(Ew["front" + s_]["ins"], Ew["back" + s_]["ins"])
    c.sew(Ew["frontL"]["cr"], Ew["frontR"]["cr"]); c.sew(Ew["backL"]["cr"], Ew["backR"]["cr"])
    c.waist = np.concatenate([Ew[n][k] for n in Ew for k in ("w1", "w2") if k in Ew[n]]); c.low = low; c.top = top; c.panels = dict(F=F, B=B); c.HIP = HIP; return c.done()

def draft_skirt(p, b, H):
    c = Cut(H); g = Legs(b); top = b.pel + p["rise"]; low = lerp(g.foot, g.yc, p["leg"]); HIP = b.pel - .05; ys = np.linspace(low, top, 60); dt = (.018, .026)
    arc = lambda y, k: b.arcs(y)[k] + p["ease"] + (p["taper"] * (HIP - y) * .5 if y < HIP else 0); c.lines = []; E = {}
    def side(k): s = np.array([[arc(y, k) + dt[k] * float(sm((y - HIP) / (top - HIP))), y] for y in ys]); return s
    S = [side(0), side(1)]; n = c.n(S[0])
    def place(k, front):
        def go(q):
            x, y = q; w = np.interp(y, S[k][:, 1], S[k][:, 0]); r = b.rg(y); s = run(r); m = b.side(r); t = abs(x) / w; l = t * s[m] if front else s[-1] - t * (s[-1] - s[m]); v = np.array([np.interp(l, s, r[:, j]) for j in range(2)]); v = v + unit(v) * (.012 - .009 * float(sm((y - HIP) / (top - HIP)))); return np.array([v[0] * np.sign(x), y, v[1] + b.ZC])
        return go
    c.axis = lambda name, q: np.array([0, q[1], b.ZC])
    for k, nm in enumerate(("front", "back")):
        s = S[k]; md = s[-1, 0] * .5; nd = c.n(.11); w = dt[k]; hem = seg((-s[0, 0], low), (s[0, 0], low)); tp = lambda x0, x1: cut(seg((x0, top), (x1, top)), c.n(abs(x1 - x0))); P = [("hem", cut(hem, c.n(hem))), ("sideL", cut(s, n)), ("w1", tp(s[-1, 0], md + w / 2)), ("d1", cut(seg((md + w / 2, top), (md, top - .11)), nd)), ("d2", cut(seg((md, top - .11), (md - w / 2, top)), nd)), ("w2", tp(md - w / 2, -md + w / 2)), ("d3", cut(seg((-md + w / 2, top), (-md, top - .11)), nd)), ("d4", cut(seg((-md, top - .11), (-md - w / 2, top)), nd)), ("w3", tp(-md - w / 2, -s[-1, 0])), ("sideR", cut((s * [-1, 1])[::-1], n))]
        E[nm], _ = c.piece(P, place(k, k == 0), nm); e = E[nm]; c.sew(e["d1"][:-1], e["d2"][::-1][:-1]); c.sew(e["d3"][:-1], e["d4"][::-1][:-1])
        if k: c.lines.append((nm, np.array([(0, y) for y in np.linspace(low, top, 14)])))
    c.sew(E["front"]["sideL"], E["back"]["sideL"]); c.sew(E["front"]["sideR"], E["back"]["sideR"]); c.waist = np.concatenate([E[n][k] for n in E for k in ("w1", "w2", "w3")]); c.low, c.top = low, top; return c.done()

def trims(p, b, c, x):
    out = []; Bs = tree(x, c.TW); st = p["style"]; n = 72; z0 = b.J["pelvis"][2]; w = np.unique(c.W[c.waist]); q = x[w]; a = np.arctan2(q[:, 0], q[:, 2] - z0); o = np.argsort(a); q, a = q[o], a[o]; an = np.linspace(-np.pi, np.pi, n + 1)[:-1]; C = np.stack([np.interp(an, a, q[:, k], period=2 * np.pi) for k in range(3)], 1)
    for _ in range(4): C = (np.roll(C, 1, 0) + 2 * C + np.roll(C, -1, 0)) / 4
    o = unit(np.stack([C[:, 0], np.zeros(n), C[:, 2] - z0], 1)); h = p["band"] if st != "jog" else .042; lay = lambda t, z: C + o * z - np.array([0, 1, 0]) * h * t; def_ = lambda r: np.array([(lambda h: q + o[i] * max(0, float((np.array(h[0]) - q) @ o[i]) + z) if h[0] is not None else q)(Bs.ray_cast(Vector(q + o[i] * .06), Vector(-o[i]), .09)) for i, (q, z) in enumerate(r)])
    def_1 = lambda q, i, z: (lambda h: q + o[i] * max(0, float((np.array(h[0]) - q) @ o[i]) + z) if h[0] is not None else q)(Bs.ray_cast(Vector(q + o[i] * .06), Vector(-o[i]), .09))
    rows = [lay(0, -.004), lay(-.03, .001), lay(0, .0036)] + [def_([(q, .0052) for q in lay(t, .0036)]) for t in (.5, 1)] + [def_([(q, .0002) for q in lay(1.02, .0002)])]; ring = lambda r: np.concatenate([r, r[:1]]); G = np.array([ring(r) for r in rows]); out.append(dict(g=G[:, ::2], edge=(0, 0, 1, 0), rib=.0070 if st == "jog" else 0, wh=(ln(G[2]), h + .006)))
    def on(u, v, l, back=False):   # a point on the cloth, seen from the front (or the back)
        s = -1 if back else 1; r = Bs.ray_cast(Vector((u, v, .7 * s)), Vector((0, 0, -s))); return np.array([u, v, r[0][2] + l * s]) if r[0] is not None else None
    def out_from(y, ang, l, cx=0., cz=None):
        cz = z0 if cz is None else cz; d = np.array([math.sin(ang), 0, math.cos(ang)]); r = Bs.ray_cast(Vector(np.array([cx, y, cz]) + d * .5), Vector(-d)); return np.array(r[0]) + d * l if r[0] is not None else None
    add = lambda g, **k: out.append(dict(g=np.array(g), **k)) if all(q is not None for r in g for q in r) else print("(a trim found no cloth)")
    if st in ("jeans", "cargo", "suit"):
        for i in (6, 19, 36 + 17, 66, 0): i = i % n; t_ = unit(C[(i + 1) % n] - C[i - 1]); add([[def_1(lay(t, .0036 + zz)[i], i, .0052 + zz) + t_ * u for u in (-.0045, .0045)] for t, zz in ((-.06, .001), (.1, .0032), (.9, .0032), (1.12, .0006))], share="loop", wh=(.009, .05))
        q = C[n // 2] * [0, 1, 1] + [.010, -h * .5, .0045]; add([[q + np.array([math.cos(a) * r, math.sin(a) * r, zz]) for a in np.linspace(0, 2 * np.pi, 11)] for r, zz in ((.0001, .002), (.0060, .002), (.0082, .0012), (.0084, -.001))], slot=1, edge=(0, 0, 0, 0), hard=True, wh=(.02, .012))
    if st in ("jeans", "cargo"):   # the back pockets
        for sg in (1, -1):
            W_ = .070 if b.sex == "f" else .076; cx = sg * (.082 if b.sex == "f" else .092); y1 = c.top - (.076 if b.sex == "f" else .062); add([[on(cx + sg * .006 * t + u * W_ * (1 - .10 * t), y1 - .078 * t - (.014 * (1 - abs(u) * 2) if t > .99 else 0), .0032, True) for u in np.linspace(-.5, .5, 7)] for t in (0, .25, .5, .75, 1)], wh=(W_, .09))
    if st == "cargo":
        cc = b.J["l_upper_leg"]; y1 = b.pel - .20
        for sg in (1, -1):
            f = lambda y, a_, l: (lambda q: q)(out_from(y, a_, l, sg * (cc[0] + .02), cc[2]))
            add([[f(y1 - .15 * t, sg * (1.25 + u), .011 if 0 < t < 1 and abs(u) < .4 else .004) for u in np.linspace(-.52, .52, 7)] for t in (0, .06, .5, .94, 1)], wh=(.14, .16)); add([[f(y1 + .008 - .046 * t, sg * (1.25 + u), .0155) for u in np.linspace(-.55, .55, 7)] for t in (0, .5, 1)], wh=(.15, .046))
    if st == "jog":
        for sg in (1, -1): ps = [on(sg * (.014 + .012 * t), c.top - h * .5 - .12 * t, .006) for t in np.linspace(0, 1, 8)]; add([[None if q is None else q + np.array([math.cos(a), 0, math.sin(a)]) * .0027 for a in np.linspace(0, 2 * np.pi, 6)] for q in ps], slot=1, edge=(0, 0, 0, 0), wh=(.02, .13), share="cord")
    return out

def make(full):
    name, sex = (full + ".f").split(".")[:2]; b = make.b.get(sex) or Body(sex); make.b[sex] = b; p = spec(name, b); D = draft_legs if p["kind"] == "legs" else draft_skirt; fine, low = (D(p, b, float(os.environ.get(k, d))) for k, d in (("H", ".0100"), ("HL", ".0225")))
    r = D(p, b, .02) if 0 else None; w = fine.waist; fine.pull = [(w, a, fine.X[w][:, a], .25) for a in range(3)]; print("sews at %.3f .. %.3f" % (fine.low, fine.top)); x = sew(fine, b, bend=p["bend"], smooth=8, off=.0035); g = Legs(b)
    x = iron(x, fine.TW, [((0, g.yc + .01, b.J["pelvis"][2] + z), .05) for z in (-.05, 0, .05)] if p["kind"] == "legs" else ()); lim = fine.low + .05; x = even_rim(x, fine.TW, lambda q: q[:, 1] < lim, 12)
    ribs = [(k, fine.low - .01, fine.low + .055, .0065) for k in ("frontL", "frontR", "backL", "backR")] if p["style"] == "jog" else []; low.lines = fine.lines if 0 else low.lines
    bake(f"{HERE}/{full}.npz", fine, x, low, trims(p, b, fine, x), ribs, p["folds"], seam=1.15 if p["style"] in ("jeans", "cargo") else .7)
make.b = {}
for a in sys.argv[sys.argv.index("--") + 1:]: make(a)
