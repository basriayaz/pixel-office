# The hairstyles, run by hair.py. Every one: a dense layer near the scalp, locks over it, thinner ones on top, loose hairs, and fine short hairs along the hairline.
def baby(s, H, n, flow_of, L=.03, width=.012, amax=66, h=.0030, alpha=.80, low=-.001, high=.004, amin=None, shade=.72, tt=(.26, .4)):
    """Fine short hairs that soften the hairline."""
    for a in (np.linspace(-amax, amax, n) if amin is None else np.concatenate([np.linspace(-amax, -amin, n // 2), np.linspace(amin, amax, n // 2)])):
        a = a + hr.normal() * 1.5; dy = float(np.interp(abs(a), H.lx, H.ly)); y = H.eye[1] + dy + hr.uniform(low, high); d = Vector((math.sin(math.radians(a)), 0, math.cos(math.radians(a)))); loc = H.T.ray_cast(Vector((0, y, H.c[2])) + d * .2, -d)[0]
        if loc is None: continue
        r = np.array(loc); P = grow(H, r, L * hr.uniform(.7, 1.3), flow_of(r), lift=.12, height=h, rise=.02, step=.005); s.card(P, "short", width * hr.uniform(.8, 1.4), 4, 1, v=(.0, 1.), fade=.6, alpha=alpha, rnd=.45, shade=shade, round=.2, blend=.8, taper=(1.1, 1., .7), tt=tt)
pick = lambda c: c[int(hr.integers(len(c)))]
def bez(a, b, c, n=26):
    """A curve of directions from a to c, drawn towards b."""
    return [unit((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c) for t in np.linspace(0, 1, n)]
def tresses(H, sd, L, px=.022, z1=.005, vol=.016, front=64, cut=None, amp=.007, lam=.15, turn=0., spread=0., nq=20, jit=.0, rise=.004, low=0.):
    """Loose hair on one side of a parting (sd: +1 or -1): ordered from the front edge to the middle of the back. Over the head on the round, then hanging, in broad common waves."""
    E = H.eye[1]; G = []; zf = H.eye[2] + .05
    while H.line(H.on(H.T.ray_cast(Vector((px, H.top + .1, zf)), Vector((0, -1, 0)))[0] - Vector(H.c) if H.T.ray_cast(Vector((px, H.top + .1, zf)), Vector((0, -1, 0)))[0] else np.array([0, 0, 1.]))) < .009: zf -= .001
    for q in np.linspace(0, 1, nq):
        z = zf + (z1 - zf) * min(1, q / .60); loc = H.T.ray_cast(Vector((px + sd * .0004, H.top + .1, z)), Vector((0, -1, 0)))[0]; s0 = unit(np.array(loc) - H.c); th = front + (187 - front) * q ** .9; tg = H.dir_at(sd * th, E - .035)
        lat = np.array([sd, 0, 0]) * (1 - q) ** .7 + np.array([0, 0, -1.]) * q; ct = unit(s0 * .8 + tg * .55 + lat * .55 + np.array([0, .35, 0])); D = bez(s0, ct, tg)
        k = max(0., 1 - q / .30) ** 1.5   # the front edge keeps to the hairline
        if k: a0 = math.degrees(math.atan2(s0[0], s0[2])); D = [unit(d * (1 - k) + H.edge(a0 + (sd * front - a0) * t ** .9, .002 + .008 * (1 - float(ss(t, 0, .55))) - low * math.sin(t * 3.1416)) * k) if t < .62 else unit(d * (1 - k) + unit(H.edge(a0 + (sd * front - a0) * t ** .9, .002 + .008 * (1 - float(ss(t, 0, .55))) - low * math.sin(t * 3.1416)) * (1 - ss(t, .62, 1)) + tg * ss(t, .62, 1)) * k) for d, t in zip(D, np.linspace(0, 1, len(D)))]
        P = []
        def clear(p):   # round the ear, not through it
            w = float(ss(th, 72, 82)) * (1 - float(ss(th, 108, 122))) * (1 - float(ss(abs(p[1] - H.ear[1]), .030, .055))); x = abs(p[0]); lim = H.ear[0] + .017
            return p if x >= lim or w <= 0 else np.array([sd * (x + (lim - x) * w), p[1], p[2]])
        for d, t in zip(D, np.linspace(0, 1, len(D))): P.append(clear(H.on(d, .0012 + rise * float(ss(t, 0, .10)) + vol * (1 - .72 * k) * float(ss(t, .05, .70)) + .007 * k * math.sin(min(1., t * 1.7) * 3.1415))))
        rm = 0.
        for j in range(len(P)):   # falls from the widest place
            u_ = np.array([P[j][0], 0, P[j][2] - H.c[2]]); r_ = np.linalg.norm(u_); rm = max(rm, r_); f = float(ss(E + .05 - P[j][1], 0, .03)) * (1 - k)
            if f > 0 and r_ < rm: P[j] = P[j] + u_ / r_ * (rm - r_) * f * .92
        d = unit(P[-1] - P[-2]); d = unit(d * np.array([.12, 1, .12])); y_ = P[-1][1]; p = P[-1]; gone = sum(np.linalg.norm(P[i + 1] - P[i]) for i in range(len(P) - 1)); fr = 1 - float(ss(th, 92, 112)); want = L + .03 * (1 - k) + (.02 if fr < .5 else 0); st = .006
        while gone < want and not (cut and p[1] < E - cut + .008 * q):
            near_sh = float(ss(H.sh[1] + .13 - p[1], 0, .07)) * (1 - .85 * float(ss(H.sh[1] + .03 - p[1], 0, .06))); g = np.array([sd * (.03 * (1 - k) + spread) * (1 - near_sh) - near_sh * sd * .25 * float(ss(abs(p[0]), .05, .09)), -1., near_sh * (.75 * fr - .55 * (1 - fr))]); d = unit(d * .82 + unit(g) * .18); q_ = p + d * st; loc, n, dist = H.near(q_); lim = .012 if q_[1] > E - .15 else .021
            if dist < lim: q_ = q_ + n * min(.005, lim - dist)
            u_ = np.array([q_[0], 0, q_[2] - H.c[2]]); r_ = np.linalg.norm(u_); want_r = rm * (1 - .05 * float(ss(y_ - q_[1], 0, .13)))   # hangs from the widest place, does not cling to the neck
            if r_ < want_r and k < .9: q_ = q_ + u_ / r_ * min(.005, want_r - r_) * (1 - k)
            p = clear(q_); P.append(p.copy()); gone += st
        G.append(np.array(P))
    F = Fam(G).soft(4, 10)
    for i in range(nq):   # waves everybody shares, a little later from lock to lock
        q = i / (nq - 1); P = F.G[i]; ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); T_ = np.gradient(P, axis=0)
        for j in range(F.nt):
            o = H.o(P[j]); t = unit(T_[j]); b = np.cross(t, o); w = ln[j] / lam * 6.283 + (1.9 * q if sd > 0 else 3.8 - 1.9 * q); a = amp * float(ss(ln[j], .09, .20)) * (1 - .6 * max(0., 1 - q / .3)); F.G[i, j] = P[j] + b * math.sin(w) * a + o * (math.cos(w) * a * .4 - turn * float(ss(j / (F.nt - 1), .74, 1.06)))
    return F.soft(1, 2).clear(H, .0030, .6)
def tress(name, L, amp=.007, lam=.15, segs=15, seed=11, vol=.016, cut=None, turn=0., tipw=.5, low=0., n=(19, 19, 20, 9), px=.022, front=60, uneven=.025):
    """Loose hair with a side parting: long, bob."""
    H = HD["f"]; s = Style("f", seed)
    for sd in (1, -1):
        F = tresses(H, sd, L, px, vol=vol, amp=amp, lam=lam, cut=cut, turn=turn, low=low if sd < 0 else 0, front=front); wig = lambda a=.0016: (lambda ph, k: lambda x, D: np.stack([np.sin(x * 9 + ph) * k * ss(x, .2, 1), 0 * x, np.cos(x * 8 + ph) * k * ss(x, .2, 1)], 1))(hr.random() * 6.28, a * hr.uniform(.4, 1.4))
        s.sheet(F, n[0], segs - 1, t1=.98 if not cut else .955, fade1=.14, side=lambda q: .30 + .70 * float(ss(q, 0, .09)))
        for i in range(16): t0 = i / 16 * .5 * hr.uniform(.8, 1.2); s.patch(F, hr.uniform(.0, .03), .05, pick(['short', 'wisp']), 6, 1, t0, t0 + hr.uniform(.14, .26), h=(.0004, hr.uniform(.001, .003)), fade=.35, fade1=.4, tt=(.25, .5), rnd=.5, minw=.009, wig=wig(.003))
        for i in range(n[1]): q = (i + .5) / n[1]; s.patch(F, q, 1.5 / n[1] * hr.uniform(.8, 1.2), pick(["thick", "thick2", "mid"]), segs, 2, 0, hr.uniform(.93, 1.) if not cut else 1 - uneven * hr.random() ** 1.6, h=(.0006, hr.uniform(.002, .0055)), rnd=.5 + hr.normal() * .16, taper=(1., 1., tipw), wig=wig())
        for i in range(n[2]): q = (i + hr.random()) / n[2]; t0 = hr.uniform(.03, .22); s.patch(F, q, 1.15 / n[2] * hr.uniform(.7, 1.2), pick(["thick2", "mid", "mid2"]), segs - 2, 2 if i % 2 else 1, t0, hr.uniform(.86, 1.) if not cut else 1 - 1.5 * uneven * hr.random(), h=(.0006, hr.uniform(.0045, .008)), fade=.22, tt=(.28 + t0 * .3, 1), rnd=.5 + hr.normal() * .18, taper=(.8, 1., tipw), wig=wig(.002))
        for i in range(n[3]): q = (i + hr.random()) / n[3]; s.patch(F, q, .06, pick(["fly", "wisp", "wisp"]), segs + 5, 1, hr.uniform(.05, .2), hr.uniform(.85, 1.), h=(-.002, hr.uniform(.006, .010)), tt=(.2, 1), taper=(.6, 1., .5), wig=wig(.005))
    s.done(name)
tress("long", .400, seed=3, segs=22, amp=.0110, lam=.17, low=.004, n=(21, 19, 24, 6))
tress("bob", .30, cut=.122, amp=.0024, lam=.13, segs=15, turn=.026, tipw=.62, seed=5, low=.006, n=(20, 22, 30, 12), uneven=.055)

def pulled(H, s, tie, px=None, zp=0., puff=.010, spread=.006, up=.8, side=0., back=0., n=(21, 20, 24, 9), segs=16, over=0.):
    """Combed to a tie, both sides: ordered from the nape round the ear to the forehead (and back along the parting at px, if there is one)."""
    E = H.eye[1]; td = unit(tie - H.c); x = 0. if px is None else px
    def lead(p, sd, sp=1.):   # which way the hair at p sets off
        s0 = unit(p - H.c); fr = float(ss(p[2] - H.c[2], -.03, .05)); lt = max(.12, abs(s0[0])); return unit(s0 * .62 + td * .62 + np.array([0, up * (.35 + .65 * fr), 0]) * (1 if p[1] > E - .03 else .1) + fr * np.array([sd * side * sp * (1 - .4 * lt), 0, 0]) + np.array([0, 0, -back]) * (1 - .5 * fr))
    for sd in (1, -1):
        S0 = [H.edge(sd * a, -.002 + .0024 * math.sin(a * .55 + sd) + .0016 * math.sin(a * 1.3 + sd * 2) + (.0050 * math.exp(-((a - 34) / 13) ** 2) if a < 74 else -.002)) for a in np.concatenate([np.linspace(180, 128, 6), [120, 113, 106, 99, 92, 86, 80], np.linspace(74, 2, 13)])]; S0[-1] = H.edge(math.degrees(math.atan2(x, .07)), -.001); nh = len(S0); fam = [H.on(d) for d in S0]
        if px is not None:
            z = fam[-1][2] - .008
            while z > zp: loc = H.T.ray_cast(Vector((px + sd * .0004, H.top + .1, z)), Vector((0, -1, 0)))[0]; fam.append(np.array(loc)); z -= .008
        fam = resample(np.array(fam), 24)[0] if px is None else np.concatenate([resample(np.array(fam[:nh]), 20)[0], resample(np.array(fam[nh - 1:]), 9)[0][1:]]); nq = len(fam); hl = 2. if px is None else 19 / 27; G = []
        for ip, p0 in enumerate(fam):
            sp = 1. if px is None else 1 - float(ss(ip / (nq - 1), hl, 1.)); s0 = unit(p0 - H.c); fr = float(ss(p0[2] - H.c[2], -.03, .05)); top = float(ss(p0[1] - E, .03, .09)); ct = lead(p0, sd, sp); D = bez(s0, ct, td, 30); P = []
            for d, t in zip(D, np.linspace(0, 1, 30)): P.append(H.on(d, .0010 + .0031 * float(ss(t, 0, .22)) + puff * (.25 + .75 * max(top, .5 * fr)) * math.sin(min(1., t * 1.15) * 3.1415) ** 1.25) * (1 - float(ss(t, .72, 1))) + (H.on(d, .004) * (1 - float(ss(t, .72, 1))) + tie * float(ss(t, .72, 1))) * float(ss(t, .72, 1)))
            P.append(tie + (P[-1] - tie) * 0 + unit(np.cross(p0 - tie, X_ + .1)) * 0); G.append(np.array(P))
        F = Fam(G); G0 = F.G.copy(); F.soft(14 if over else 2, 5)
        if over:   # evened out over the head, not through it
            for g in F.G:
                for j in range(F.nt - 6): r_ = np.linalg.norm(g[j] - H.c); g[j] = H.c + (g[j] - H.c) / r_ * max(r_, H.rad(unit(g[j] - H.c)) + .009 * float(ss(j / F.nt, .02, .25)) * (1 - float(ss(j / F.nt, .75, .95))) + .003)
        kr = 1 - ss(np.linspace(0, 1, F.nt), .02, .30)[None, :, None]; F.G = F.G + (G0 - F.G) * kr; F.clear(H, .0030, .8).soft(0, 5).clear(H, .0030, .8).soft(0, 1).clear(H, .0026, .8); up2 = .0040 if over and sd < 0 else 0.   # (one half lies over the other where they meet at the back)
        fq = lambda q: 0. if q > hl - .02 else .06; s.sheet(F, n[0] if px is None else 27, segs, h=-.0004, v=(.0, .7), fade=fq, start=.0, tt=(.46, .8))
        for i in range(n[1]): q = (i + .5) / n[1]; s.patch(F, q, 1.45 / n[1] * hr.uniform(.8, 1.2), pick(["thick", "thick2", "mid"]), segs, 2, hr.uniform(0, .012), .985, h=(.0004, up2 + over + hr.uniform(.0026, .0050)), v=(0, .68), fade=fq(q) * .7, tt=(.46, .8), rnd=.5 + hr.normal() * .15, taper=(1., 1., 1.), minw=.007)
        for i in range(n[2]): q = (i + hr.random()) / n[2]; t0 = hr.uniform(.08, .45); s.patch(F, q, 1.1 / n[2] * hr.uniform(.7, 1.3), pick(["thick2", "mid", "mid2"]), segs - 2, 1, t0, .98, h=(.0010 + over + up2 * .6, up2 + over + hr.uniform(.0040, .0065)), v=(.05, .7), fade=.3, tt=(.32, .8), rnd=.5 + hr.normal() * .16, taper=(.8, 1., 1.), minw=.006)
        for i in range(n[3]): q = (i + hr.random()) / n[3]; s.patch(F, q, .05, pick(["fly", "wisp"]), segs + 1, 1, hr.uniform(.05, .2), .97, h=(-.001, hr.uniform(.004, .007)), v=(0, .8), fade=.1, tt=(.2, .8), taper=(.7, 1., .8), minw=.006)
        for k in range(5 if up2 else 0): s.patch(F, .925 + .0165 * k, .045, pick(["thick", "thick2"]), segs + 3, 2, 0., .985, h=(.001, .0165 - .0008 * k), v=(0, .68), tt=(.2, .8), rnd=.5 + hr.normal() * .08, taper=(.8, 1., 1.), minw=.014)   # over the seam
        for i in range(26):   # fine short hairs at the edge
            q = hr.random() ** .9 * min(1., hl); s.patch(F, q, .030, "short", 4, 1, 0., hr.uniform(.10, .20), h=(.0004, hr.uniform(.002, .0045)), v=(0, 1), fade=.5, alpha=.55, tt=(.5, .72), rnd=.5, shade=1., taper=(1.2, 1., .8), minw=.009)
    def swept(r):   # fine hairs in front of the edge, combed the same way: fewer and fewer towards the forehead
        o = unit(lead(r, 1 if r[0] > x else -1) - unit(r - H.c)); w = hr.normal(size=3) * .20; return lambda p, d, q, n: (lambda g: g - n * (g @ n) * .9)(o + w)
    baby(s, H, 150, swept, L=.026, width=.010, amax=84, h=.0016, alpha=.62, low=-.0045, high=.006, shade=1., tt=(.46, .72)); baby(s, H, 70, swept, L=.018, width=.008, amax=82, h=.0010, alpha=.35, low=-.009, high=-.003, shade=1., tt=(.44, .66))
def waves(r, amp, lam, sd, start=.07, full=.20, jit=.4):
    ph = 2.0 * math.sin(r[2] * 30) + 1.7 * sd + hr.normal() * jit; A = amp * hr.uniform(.7, 1.3); l = lam * hr.uniform(.92, 1.08)
    return lambda x, t, n, b: (b * math.sin(x / l * 6.28 + ph) + n * .6 * math.cos(x / l * 6.28 + ph)) * A * float(ss(x, start, full))
def part_roots(H, px, z1, gap=.007, dx=.0008):
    out = []; z = H.eye[2] + .05
    while z > z1:
        for sd in (1, -1):
            loc = H.T.ray_cast(Vector((px + sd * dx, H.top + .1, z + sd * gap * .25)), Vector((0, -1, 0)))[0]
            if loc is not None and H.line(loc) > .001: out.append(np.array(loc) + np.array([math.sin(z * 260) * .0012, 0, 0]))
        z -= gap
    return np.array(out)
def loose(s, H, where, L, amp=.005, width=.0085, cols=("wisp", "fly", "fly")):
    """Strands that escaped at the temples and the nape: (degrees, how far in from the hairline, length factor)."""
    for a, dy0, k in where:
        dy = float(np.interp(abs(a), H.lx, H.ly)); d = Vector((math.sin(math.radians(a)), 0, math.cos(math.radians(a)))); loc = H.T.ray_cast(Vector((0, H.eye[1] + dy + dy0, H.c[2])) + d * .2, -d)[0]
        if loc is None: continue
        r = np.array(loc); f = lambda p, d, q, n: np.array([(1. if r[0] > 0 else -1.) * (.35 if q < .03 else .04), -1., .12 if q < .03 else -.02]); P = smooth(grow(H, r, L * k, f, lift=.5, height=.009, rise=.02, face=.070), 4); w = waves(r, amp, .10, 1. if r[0] > 0 else -1., .02, .08, 1.); s.card(P, "fly" if k < .6 else pick(cols), width * hr.uniform(.8, 1.2), 17, 1, wave=w, fade=.10, taper=(.5, 1., .35), tt=(.35, .95), alpha=.8)
def tube(s, P, R, n, cols, width, segs, amp=.004, lam=.1, shrink=.35, v=(0, 1), across=2, tt=(.3, 1), inner=True, face_out=None, fl=6):
    """A bundle of locks around a path: R(t) is its radius."""
    P, L = resample(P, 24); T_ = np.gradient(P, axis=0); T_ = np.array([unit(q) for q in T_]); ref = unit(np.cross(T_[0], X_) + .01); B1 = []
    for q in T_: ref = unit(ref - q * (ref @ q)); B1.append(ref)
    B1 = np.array(B1); B2 = np.cross(T_, B1); tq = np.linspace(0, 1, 24)
    def line(a, k): rr = np.array([R(x) for x in tq]) * k; return P + (B1 * math.cos(a) + B2 * math.sin(a)) * rr[:, None]
    for i in range(n + fl):
        fly = i >= n; a = i / n * 6.283 + hr.normal() * .15; k = 1.12 if fly else (hr.uniform(.35, .6) if inner and i % 3 == 0 else hr.uniform(.85, 1.05)); G = line(a, k); lk = hr.uniform(.86, 1.); G = resample(G, 24)[0][:max(6, int(24 * lk))]; ph = a + hr.normal() * .4; A = amp * hr.uniform(.6, 1.4) * (1.6 if fly else 1)
        def nf(p, j, G=G): c = P[int(np.argmin(((P - p) ** 2).sum(1)))]; return unit(p - c + 1e-5)
        s.card(G, pick(["fly", "wisp"]) if fly else pick(cols), width * hr.uniform(.8, 1.2), segs, 1 if fly else across, v=v, normal=nf, wave=lambda x, t, n, b, ph=ph, A=A: (b * math.sin(x / lam * 6.28 + ph) + n * .5 * math.cos(x / lam * 6.28 + ph)) * A * float(ss(t, .05, .4)), tt=tt, taper=(.75, 1., .6), keep=0)
def ring(s, c, ax, r, w=.012, n=5):
    """A lock wound around the tie."""
    ax = unit(np.array(ax, float)); u = unit(np.cross(ax, X_) + 1e-4); v = np.cross(ax, u)
    for k in range(n):
        a0 = k / n * 6.28; P = np.array([c + (u * math.cos(a0 + q) + v * math.sin(a0 + q)) * r + ax * ((k % 3) - 1) * w * .3 for q in np.linspace(0, 2.2, 10)]); s.card(P, "thick", w, 6, 2, v=(.1, .5), normal=lambda p, i: unit(p - c - ax * ((p - c) @ ax)), tt=(.3, .6), taper=(.9, 1, .9), keep=0, bend=.5)
def pony():
    H = HD["f"]; s = Style("f"); E = H.eye[1]; o = np.array([0, E + .070, H.c[2]]); b = H.T.ray_cast(Vector(o) + Vector((0, .02, -.2)), Vector((0, -.05, 1)).normalized())[0]; tie = np.array(b) + np.array([0, .002, -.016])
    pulled(H, s, tie, puff=.012, up=1.0); ax = unit(np.array([0, .45, -1.])); ring(s, tie + ax * .002, ax, .013)
    P = [tie - ax * .004]; d = ax.copy(); p = P[0]
    for i in range(44):
        d = unit(d * .80 + np.array([0, -1., -.10 if p[1] > E - .1 else .02]) * .20); q = p + d * .0072; loc, n, dist = H.near(q); lim = .034 if q[1] > H.sh[1] + .05 else .045
        if dist < lim: q = q + n * min(.004, lim - dist); d = unit(d - n * min(0, d @ n))
        q = p + unit(q - p) * .0072; p = q; P.append(p.copy())
    P = smooth(np.array(P), 4); R = lambda t: .010 + .022 * float(ss(t, 0, .22)) - .017 * float(ss(t, .55, 1.))
    tube(s, P, R, 34, ["thick2", "mid", "mid2", "thick", "thin"], .026, 15, amp=.006, lam=.13)
    loose(s, H, [(56, .006, 1.), (-54, .006, .9), (62, .012, .8), (-63, .010, 1.1), (-48, .004, .6), (70, .008, .7), (150, .004, .5), (-155, .004, .5)], .155); s.done("pony")
def bun():
    H = HD["f"]; s = Style("f"); E = H.eye[1]; b = H.T.ray_cast(Vector((0, E - .012, -.3)), Vector((0, 0, 1)))[0]; tie = np.array(b) + np.array([0, 0, -.012]); pulled(H, s, tie, px=.004, zp=H.c[2] - .02, puff=.010, up=.55, side=.75, back=.25)
    c = tie + np.array([0, -.002, -.018]); R = np.array([.042, .037, .030]); ax = np.array([0, 0, -1.])
    for i in range(16): a0 = i / 16 * 6.28; P = np.array([c + np.array([math.cos(a0) * math.cos(q), math.sin(a0) * math.cos(q), -math.sin(q)]) * R * .86 for q in np.linspace(-.5, 1.5, 7)]); s.card(P, "thick", .017, 5, 1, v=(.05, .6), normal=lambda p, j: unit(p - c), keep=0, tt=(.2, .3), shade=.5, taper=(1, 1, .5))
    for i in range(42):   # locks wound into a flat ball, each on its own turn
        a0 = hr.random() * 6.28; lat = (i % 8) / 8 * 1.25 + .05 + hr.normal() * .06; turn = hr.uniform(1.6, 2.6); dl = hr.uniform(-.25, .45); k = hr.uniform(.93, 1.03); P = []
        for q in np.linspace(0, 1, 14): a = a0 + turn * q; la = lat + dl * q + .10 * math.sin(a * 2 + i); P.append(c + np.array([math.cos(a) * math.cos(la) * R[0], math.sin(a) * math.cos(la) * R[1], -math.sin(la) * R[2]]) * k)
        s.card(np.array(P), pick(["thick", "thick2", "mid", "mid"]), hr.uniform(.013, .020), 9, 2, v=(.02, .8), normal=lambda p, j: unit((p - c) / R ** 1.5), tt=(.25, .9), taper=(.6, 1., .4), keep=0, bend=.45, fade=.1)
    for i in range(10):
        a0 = hr.random() * 6.28; P = np.array([c + np.array([math.cos(a0 + q * 1.6) * R[0], math.sin(a0 + q * 1.6) * R[1], -.3 * R[2]]) * (1.04 + .16 * q * q) for q in np.linspace(0, 1, 10)]); s.card(P, pick(["fly", "wisp"]), .012, 7, 1, normal=lambda p, j: unit(p - c), keep=0, tt=(.4, 1), fade=.15)
    loose(s, H, [(55, .006, .9), (-56, .006, 1.), (64, .010, .7), (-66, .008, .6), (145, .003, .5), (-150, .003, .45)], .135); s.done("bun")
def braid():
    H = HD["f"]; s = Style("f"); E = H.eye[1]; tie = np.array([.046, E - .078, H.c[2] - .045]); pulled(H, s, tie, px=-.020, zp=H.c[2] - .02, puff=.012, up=.70, side=.45, back=.20, over=.0035, segs=14)
    P = [tie.copy()]; p = tie.copy(); d = unit(np.array([.6, -.7, .3])); goal = np.array([.088, H.sh[1] - .115, H.sh[2] + .16])
    for i in range(40):
        g = unit(goal - p) if np.linalg.norm(goal - p) > .02 else np.array([0, -1., 0]); d = unit(d * .75 + (g + np.array([0, -.25, 0])) * .25); q = p + d * .0066; loc, n, dist = H.near(q); lim = .024 if q[1] > H.sh[1] + .07 else .044
        if dist < lim: q = loc + n * lim
        p = q; P.append(p.copy())
    P, L = resample(smooth(np.array(P), 5), 60); T_ = np.array([unit(q) for q in np.gradient(P, axis=0)]); out = []
    for i, q in enumerate(P): n = H.near(q)[1]; out.append(unit(n - T_[i] * (n @ T_[i])))
    out = smooth(np.array(out), 8); side = np.cross(T_, out); m = 48; per = .058; size = lambda t: (.72 + .45 * float(ss(t, 0, .15))) * (1 - .42 * t)
    for k in range(3):
        ph = k * 2.0944; c = []
        for i in range(m): x = i / 59 * L; w = x / per * 6.283 + ph; c.append(P[i] + side[i] * math.sin(w) * .0135 * size(i / 59) + out[i] * math.sin(2 * w) * .0065 * size(i / 59))
        c = np.array(c); Tc = np.array([unit(q) for q in np.gradient(c, axis=0)])
        for j in range(7):
            a = j / 7 * 6.283; r = .0088; G = np.array([c[i] + (out[i] * math.cos(a) + np.cross(Tc[i], out[i]) * math.sin(a) * 1.15) * r * size(i / 59) for i in range(m)])
            def nf(p, i_, c=c): return unit(p - c[int(np.argmin(((c - p) ** 2).sum(1)))] + 1e-5)
            s.card(G, pick(["thick", "thick2", "mid"]), .0135, 26, 1, v=(0, .92), normal=nf, tt=(.35, .85), taper=(1., 1., .7), keep=0, bend=0., round=.6)
    ring(s, P[47], T_[47], .0075, .010, 4); e = P[47:]; tube(s, e, lambda t: .005 + .006 * t, 9, ["mid2", "thin", "mid"], .015, 5, v=(.35, 1), fl=3)
    for i in range(12): i0 = int(hr.integers(4, 40)); a = hr.uniform(-1.4, 1.4); b0 = P[i0] + (out[i0] * math.cos(a) + side[i0] * math.sin(a)) * .018; G = np.array([b0 + T_[i0] * q * .04 + (out[i0] * math.cos(a) + side[i0] * math.sin(a)) * .010 * math.sin(q * 2.6) for q in np.linspace(0, 1, 7)]); s.card(G, pick(["fly", "wisp"]), .009, 5, 1, normal=lambda p, j, i0=i0: out[i0], keep=0, tt=(.5, 1), fade=.2, v=(.3, 1))
    loose(s, H, [(-55, .006, .9), (52, .006, .8), (62, .010, 1.), (-64, .010, .7), (-46, .004, .5)], .14); s.done("braid")
pony(); bun(); braid()

# ---------- short hair ----------
def cap(s, H, h=.0015, shade=.6, cols=60, segs=8):
    """The closed layer of short hair: from the whorl to the hairline, all round."""
    c = H.dir_at(178., H.eye[1] + .085); G = []
    for a in np.linspace(0, 360, 73)[:-1]:
        a = a if a <= 180 else a - 360; e = H.edge(a, -.0050 + .0014 * math.sin(a * .31) + .0010 * math.sin(a * .83)); w = math.acos(max(-1, min(1, float(c @ e)))); G.append(np.array([H.on(unit(c * math.sin((1 - t) * w) + e * math.sin(t * w)), h) for t in np.linspace(.02, 1, 30)]))
    s.sheet(Fam(G + [G[0]], closed=True), cols, segs, v=(.05, .8), fade1=.09, tt=(.16, .34), shade=shade)
def crop(name, sex, layers, hairline=96, babyL=.022, cover=True, base=None):
    H = HD[sex]; s = Style(sex)
    if cover: cap(s, H, .0026)
    if base: base(s, H)
    for n, test, fn in layers:
        for r in (H.roots(n, test) if isinstance(n, int) else n):
            o = fn(H, r); flow, L, h = o.pop("flow"), o.pop("L"), o.pop("h"); P = smooth(grow(H, r, L, flow, lift=o.pop("lift", .4), height=h, rise=o.pop("rise", .02), step=.006, ears=o.pop("ears", False), stiff=o.pop("stiff", .6), hold=o.pop("hold", .25), face=o.pop("face", 0.)), 1); s.card(P, o.pop("col"), o.pop("width"), o.pop("segs", 5), o.pop("across", 1), **{**dict(fade=.10, taper=(.8, 1., .55)), **o})
    if hairline: baby(s, H, hairline, lambda r: (lambda g: lambda p, d, q, n: g - n * (g @ n))(np.array([.35 if r[0] > 0 else -.35, *((.75, -.6) if r[1] > H.eye[1] + .045 else (-.75, -.6))]) + hr.normal(size=3) * .15), L=babyL, width=.012, h=.003)
    if hairline and cover: baby(s, H, 200, lambda r: (lambda g: lambda p, d, q, n: g - n * (g @ n))(np.array([-.25 * np.sign(r[0]), -1., -.1]) + hr.normal(size=3) * .25), L=.013, width=.0065, h=.0014, alpha=.55, amax=180, amin=126, low=.001, high=.011)   # the nape thins out
    s.done(name)
topness = lambda H, r: float(ss(r[1] - H.eye[1], .035, .085))
def side_flow(r, back=-.55, down=-.75, jit=.12):
    j = hr.normal(size=3) * jit; return lambda p, d, q, n: (lambda g: g - n * (g @ n) * .8)(np.array([0, down, back]) + j)
def sides(L=.030, h=.004, jit=.05):
    """Combed down and back, close to the head: long overlapping locks with soft ends."""
    def fn(H, r):
        a = H.az(r); front = a < 46 and r[1] > H.eye[1] + .045; below = float(ss(H.eye[1] + .03 - r[1], 0, .05)); near_line = float(ss(H.line(r), .0, .03))
        return dict(flow=side_flow(r, back=-.9, down=.5, jit=jit) if front else side_flow(r, back=-.75 + .45 * below, down=-.75, jit=jit), L=L * (.38 + .62 * near_line) * hr.uniform(.8, 1.2), h=h * (1 + topness(H, r)), lift=.12, rise=.03, col=pick(["mid", "mid2", "thin", "short"] if near_line > .4 else ["wisp", "thin", "thin"]), width=(.010 + .006 * near_line) * hr.uniform(.75, 1.3), v=(.30, 1.), segs=4, tt=(.24, .36), flat=.7, fade=.30, taper=(1., 1., .55), rnd=.5 + hr.normal() * .09, round=.10, blend=.95)
    return fn
def short_top(H, r):
    fr = float(ss(r[2] - H.c[2], -.02, .06)); j = noise3(r, 60., 1) * (.22 + .25 * fr) + hr.normal(size=3) * (.06 + .08 * fr); g0 = np.array([-.35 * fr + r[0] * 6 * (1 - fr), -.25 + .85 * fr, -.80 + 1.15 * fr]) + j
    return dict(flow=lambda p, d, q, n: g0 - n * (g0 @ n) * .55, L=(.034 + .006 * fr) * hr.uniform(.8, 1.25), h=.009 + .010 * fr, lift=.35 + .20 * fr, col=pick(["short", "wisp", "thin", "mid2"]), width=.0115 * hr.uniform(.75, 1.3), v=(.25, 1.), segs=4, across=1, twist=hr.normal() * .3, taper=(.9, 1., .55), tt=(.1, 1.), rnd=.5 + .16 * math.sin(r[0] * 130 + 2 * math.sin(r[2] * 110)) + hr.normal() * .10, round=.28, blend=.7)
up_ = lambda H: (lambda p: p[1] > H.eye[1] + .050)
low_ = lambda H: (lambda p: p[1] < H.eye[1] + .068)
Hm = HD["m"]
crop("short.m", "m", [(210, None, sides(.026, .0025)), (190, low_(Hm), sides(.028, .0042, .07)), (520, up_(Hm), short_top)])
def side_top(px, L=.085, ht=.017):
    def fn(H, r):
        sd = 1. if r[0] >= px else -1.; fr = float(ss(r[2] - H.c[2], .0, .07)); top = topness(H, r)
        if sd > 0:   # the narrow side: combed down and back
            g0 = np.array([.5, -.55, -.65]); ln, h = .045, .007
        else: g0 = np.array([-.95, -.10 - .35 * (1 - fr), -.45 - .25 * fr]); ln, h = L * (.75 + .45 * fr), ht * (.6 + .6 * fr)
        j = hr.normal(size=3) * .09; g0 = g0 + j
        def flow(p, d, q, n): u = float(ss(p[1] - H.eye[1], .03, .08)); g = g0 * np.array([.25 + .75 * u, 1, 1]) + np.array([0, -(1 - u) * .8, 0]); return g - n * (g @ n) * .75
        ph = r[2] * 50; return dict(flow=flow, L=ln * hr.uniform(.85, 1.1), h=h * hr.uniform(.85, 1.15), lift=.65 if sd < 0 else .3, rise=.022, hold=.3, col=pick(["thick2", "mid", "mid", "mid2", "thin"]), width=.021 * hr.uniform(.75, 1.25), segs=9 if sd < 0 else 6, across=2 if sd < 0 else 1, v=(.10, 1.), taper=(.6, 1., .45), twist=hr.normal() * .15, wave=lambda x, t, n, b: (b * math.sin(x * 75 + ph) + n * math.cos(x * 75 + ph) * .5) * .0028 * float(ss(t, .2, .8)), tt=(0, 1))
    return fn
crop("side.m", "m", [(170, None, sides(.030, .003)), (120, low_(Hm), sides(.036, .005)), (part_roots(Hm, .036, Hm.c[2] - .05, .006), None, side_top(.036)), (150, up_(Hm), side_top(.036)), (24, up_(Hm), lambda H, r: {**side_top(.036, .09, .021)(H, r), "col": pick(["wisp", "fly"]), "across": 1})])
def spike(H, r):
    j = noise3(r, 75., 4) * .75 + hr.normal(size=3) * .18; fr = float(ss(r[2] - H.c[2], .0, .07)); g0 = np.array([.0, .75, .25 - .3 * fr]) + j
    return dict(flow=lambda p, d, q, n: g0 + n * .35, L=(.032 + .014 * fr) * hr.uniform(.75, 1.25), h=.002, hold=0., lift=.8, col=pick(["wisp", "short", "mid2", "thin"]), width=.0105 * hr.uniform(.8, 1.3), v=(.35, 1.), segs=4, across=1, twist=hr.normal() * .6, taper=(1., .95, .25), bend=.4, tt=(.05, 1.), blend=.55, round=.35, rnd=.5 + hr.normal() * .16)
crop("spiky.m", "m", [(200, None, sides(.026, .003)), (160, low_(Hm), sides(.030, .006, .12)), (480, up_(Hm), spike)])
def crest(H, r):
    fr = float(ss(r[2] - H.c[2], -.05, .08)); j = noise3(r, 80., 5) * .22 + hr.normal(size=3) * .08; g0 = np.array([-r[0] * 7, 1., -.55 + .5 * fr]) + j; o = H.o(r)
    return dict(flow=lambda p, d, q, n: g0 * .8 + o * .6, L=(.046 + .026 * fr) * float(ss(r[1] - H.eye[1], -.05, .07) * .7 + .3) * hr.uniform(.8, 1.12), h=.002, hold=0., lift=.95, col=pick(["mid", "mid2", "thin", "wisp", "short"]), width=.013 * hr.uniform(.8, 1.3), v=(.15, 1.), segs=5, across=1, twist=hr.normal() * .8, taper=(1., .95, .3), bend=.3, tt=(.05, 1.), blend=.6, round=.35, rnd=.5 + hr.normal() * .14)
crop("crest.m", "m", [(430, lambda p: abs(p[0]) < .024 - .006 * float(ss(.0, .03, Hm.eye[1] + .02 - p[1])) and (p[2] > Hm.c[2] or p[1] > Hm.eye[1] - .02), crest)], hairline=0, cover=False)
def ringed(p):   # what is left round the back and the sides
    y = p[1] - Hm.eye[1]; a = Hm.az(p); return a > 64 + 10 * hr.random() and y < (.030 + .026 * float(ss(a, 70, 150))) + hr.normal() * .006
def ring_base(s, H):   # the closed layer under it, thinning out towards the crown
    G = []
    for a in np.linspace(68, 292, 70):
        a = a if a <= 180 else a - 360; b = abs(a); e = H.edge(a, .0005); t0 = H.dir_at(a, H.eye[1] + .034 + .030 * float(ss(b, 70, 150)) + .004 * math.sin(a * .4) + .003 * math.sin(a * 1.1)); G.append(np.array([H.on(unit(t0 * (1 - t) + e * t), .0022) for t in np.linspace(0, 1, 14)]))
    s.sheet(Fam(G), 56, 5, v=(.05, .8), fade=.55, fade1=.10, tt=(.16, .34), shade=.62, side=lambda q: float(ss(q, 0, .06)) * float(ss(1 - q, 0, .06)))
crop("fringe.m", "m", [(520, ringed, sides(.024, .0030, .10)), (150, ringed, sides(.030, .0050, .16))], hairline=0, cover=False, base=ring_base)
def curl(L, h, R=.006, lam=.030, width=.020, segs=9, cols=("curl", "curl", "coil"), drop=.0, px=None, out=.0, face=0.):
    def fn(H, r):
        top = topness(H, r); ph = hr.random() * 6.28; j = noise3(r, 55., 2) * .5 + hr.normal(size=3) * .25; ln = L * (.75 + .5 * top) * hr.uniform(.75, 1.2); sg = hr.choice([-1, 1]); f0 = parted(H, px, .01, r) if px is not None else None; edge = (1 - float(ss(H.line(r), .004, .026))) * float(ss(r[2] - H.c[2], .02, .05))   # at the forehead they stand up first
        def flow(p, d, q, n):
            if f0 is not None: return (f0(p, d, q, n) if p[1] > H.eye[1] - .01 else np.array([(1. if p[0] > 0 else -1.) * out, -1., .10 if H.az(p) < 100 else -.04])) + j * .5
            g = np.array([p[0] * 5, .1 - .5 * (1 - top) - drop + 1.3 * edge, (.25 if r[2] > H.c[2] else -.35) - .5 * edge]) + j * (1 - .6 * edge); return g - n * (g @ n) * .6
        lm, RR = lam * hr.uniform(.8, 1.25), R * hr.uniform(.7, 1.3); return dict(flow=flow, L=ln, h=h * (.6 + .6 * top) * hr.uniform(.5, 1.15), lift=.75 if px is None else .45, rise=.025, ears=px is not None, face=face, hold=.25, col=pick(cols), width=width * hr.uniform(.75, 1.25), segs=segs, across=1, wave=lambda x, t, n, b: (b * math.sin(x / lm * 6.28 * sg + ph) + n * math.cos(x / lm * 6.28 * sg + ph)) * RR * float(ss(x, .0, .03) if px is None else ss(x, .03, .09)), v=(0, 1.) if L > .09 else (.45, 1.), twist=hr.normal() * .5, taper=(.7, 1., .6), tt=(0, 1), round=.35)
    return fn
Hf = HD["f"]
def afro(sex, H0=.036):
    """A round head of tight coils: a dark core, and tufts that stand out of it on all sides."""
    H = HD[sex]; s = Style(sex, 9); s.dim = .40; cap(s, H, shade=.5); c = H.dir_at(178., H.eye[1] + .085); G = []; lift = lambda t: H0 * (1 - float(ss(t, .55, 1.)) ** 1.5) * .72
    for a in np.linspace(0, 360, 73)[:-1]:
        a = a if a <= 180 else a - 360; e = H.edge(a, .001); w = math.acos(max(-1, min(1, float(c @ e)))); G.append(np.array([H.on(unit(c * math.sin((1 - t) * w) + e * math.sin(t * w)), .002 + lift(t) * (1 + .10 * math.sin(a * .21 + t * 9) + .08 * math.sin(a * .47 - t * 14))) for t in np.linspace(.02, 1, 30)]))
    s.sheet(Fam(G + [G[0]], closed=True), 44, 11, v=(.05, .8), fade1=.05, tt=(.05, .2), shade=.6)
    for r in H.roots(1500):
        far = float(ss(H.line(r), .0, .045)); o = H.o(r); d = unit(o + noise3(r, 70., 3) * .22 + hr.normal(size=3) * .20 + np.array([0, .10, 0])); L = (.012 + H0 * far) * hr.uniform(.86, 1.05); b = H0 * .50 * far
        P = np.array([r + o * b * .6 + d * (.001 + (L - b * .6) * x) for x in np.linspace(0, 1, 9)]); ph = hr.random() * 6.28; sg = hr.choice([-1, 1]); lm = hr.uniform(.012, .018); R = hr.uniform(.0016, .0030)
        s.card(P, pick(["coil", "coil", "curl"]), hr.uniform(.011, .017), 3, 1, v=(hr.uniform(.30, .50), .96), twist=hr.normal() * 1.2, normal=lambda p, i, o=o, q=hr.normal(size=3): unit(np.cross(o, q) + o * .15), wave=lambda x, t, n, b_, ph=ph, sg=sg, lm=lm, R=R: (b_ * math.sin(x / lm * 6.28 * sg + ph) + n * math.cos(x / lm * 6.28 * sg + ph)) * R, tt=(.25, 1.), taper=(.8, 1.1, .30), rnd=.5 + hr.normal() * .13, round=.3, blend=1., keep=0)
    baby(s, H, 80, lambda r: (lambda p, d, q, n: unit(np.array([.2 * np.sign(r[0]), .8, -.3]) + hr.normal(size=3) * .3)), L=.010, width=.009, h=.003); s.done("afro." + sex)
afro("m"); afro("f", .046)
crop("curly.m", "m", [(150, None, sides(.024, .004, .2)), (150, low_(Hm), curl(.032, .009, .0035, .040, .020, 6)), (90, up_(Hm), curl(.04, .010, .004, .05, .028, 6)), (210, up_(Hm), curl(.058, .021, .0055, .048, .021, 9))], babyL=.02)
def curls():
    H = HD["f"]; s = Style("f", 4)
    for sd in (1, -1):
        F = tresses(H, sd, .245, .018, vol=.020, amp=.006, lam=.075, spread=.16, front=66); s.sheet(F, 19, 15, t1=.90, shade=.6, side=lambda q: .3 + .7 * float(ss(q, 0, .09)))
        for i in range(48):
            q = (i + hr.random()) / 48; t0 = 0. if i % 3 == 0 else hr.uniform(.03, .45); D = np.linspace(t0, hr.uniform(.80, 1.), 60); P = F.line(q, D); h = hr.uniform(.002, .022); lm = hr.uniform(.075, .105); R = hr.uniform(.0065, .0105); ph = hr.random() * 6.28; sg = hr.choice([-1, 1]); P = np.array([p + H.o(p) * h * float(ss(x, 0, .35)) for p, x in zip(P, np.linspace(0, 1, 60))])
            s.card(P, pick(["curl", "curl", "coil"]), hr.uniform(.020, .030), 28, 1, wave=lambda x, t, n, b: (b * math.sin(x / lm * 6.28 * sg + ph) + n * math.cos(x / lm * 6.28 * sg + ph)) * R * float(ss(x, .015, .07)), tt=(.1 if t0 == 0 else .3, 1), fade=.08 if t0 else 0., rnd=.5 + hr.normal() * .17, round=.35, taper=(.8, 1., .55), keep=0)
    s.done("curly.f")
curls()
