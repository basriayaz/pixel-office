# The pieces of a person, run by build_people.py (which defines cloth, split, rework, hang, cover, picture, add ...).
Jm = lambda n, s="m": B.joint(M[s], n)

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fit.py")).read())
def by_uv(p, test, slot):
    """Picks faces by the place of their middle in the texture (u, v from the bottom left)."""
    k = [test(*p.vt[t].mean(0)) for _, t in p.faces]; p.slot = [SI[slot]] * len(p.faces); return p.keep(lambda i: k[i])
def level(p, sex, h, wide=.24):
    """A level hem at height h: what hangs lower goes, what crosses it ends there."""
    low = lambda: (p.at(M[sex])[:, 1] < h) & (np.abs(p.at(M[sex])[:, 0]) < wide)
    q = low(); p = p.keep(lambda i: not all(q[a] for a in p.faces[i][0])); v = p.at(M[sex]); q = (v[:, 1] < h) & (np.abs(v[:, 0]) < wide); a, b, d = p.scale[1]
    p.off[q, 1] += (h - v[q, 1]) / .1 / (abs(M[sex][a, 1] - M[sex][b, 1]) * 10 / d); return p
def dress(name, src, sex, rule=None, keep_low=None, slot=None, cut=None, faces=None, subdiv=0, tex=None, under=0, reach=.05, erode=2, extra=None, weld=None, fit=None, hem=False, **o):
    p = cloth(src)
    if rule: p = split(p, sex, rule)
    if slot: p.slot = [SI[slot]] * len(p.faces)
    if cut or faces or subdiv or weld: p = rework(p, sex, cut, faces, subdiv, weld)
    pic = {k: o.pop(k) for k in ("size", "contrast", "flat", "nsize", "ao", "bump", "smooth", "least") if k in o}
    if fit: p = refit(p, sex, **fit)
    if hem is not False: p = even_hem(p, sex, hem)
    if extra: p = extra(p)
    t = tex if isinstance(tex, str) else picture(name[:-2] if name[-2:] == ".m" and name not in ("pants.m", "crop.m", "tank.m") else "tank" if name == "tank.f" else name.replace(".", "_"), p, **pic)   # (the men's picture serves the women's fit too)
    add(name, p, t, sex=sex, cov=cover(p, sex, reach, erode), delete=[i for i in p.delete if keep_low is None or M[sex][min(i, NV - 1), 1] < keep_low] if under == 2 else None, under=under, wt=skirt_hold(p, sex, hold(p, sex) if name == "dress" else None) if name in ("dress", "skirt") else hold(p, sex, fit.get("trunk", True)) if fit else None, **o); return p

def join(p, sex, v, faces, slot, vt=None, region=None):
    """Adds free geometry to a piece (one texture spot for all of it unless vt is given)."""
    h = hang(v, sex, faces, vt if vt is not None else [[.5, .5]], [SI[slot]] * len(faces), region); n = len(p.idx); m = len(p.vt); body = M[sex]
    sc = np.array([abs(body[a, i] - body[b, i]) * 10 / d for i, (a, b, d) in enumerate(p.scale)])
    p.idx = np.concatenate([p.idx, h.idx]); p.w = np.concatenate([p.w, h.w]); p.off = np.concatenate([p.off, h.off / sc]); p.vt = np.concatenate([p.vt, h.vt]); p.faces = p.faces + [([q + n for q in f], [q + m for q in t]) for f, t in h.faces]; p.slot = p.slot + h.slot; return p
def hem_top(p, sex):
    """The highest point of the lower edge."""
    e, rim = edges_of(p); y = p.at(M[sex])[np.unique(e[rim]), 1]; return y[y < (y.min() + y.max()) / 2].max()
def lined(p, sex, slot, legs=False, up=.032):
    """Closes a skirt (or both legs of shorts) a little above the hem, so that nobody sitting shows its inside."""
    e, rim = edges_of(p); v = p.at(M[sex]); q = np.unique(e[rim]); q = q[v[q, 1] < v[q, 1].min() + .05]
    for k in ((1, -1) if legs else (0,)):
        r = q[v[q, 0] * k > 0] if k else q; c = v[r].mean(0); r = r[np.argsort(np.arctan2(v[r, 0] - c[0], v[r, 2] - c[2]))]; ring = c + (v[r] - c) * ((.88, 1, .88) if legs else (.95, 1, .95)) + (0, up, 0); n = len(r)
        p = join(p, sex, np.concatenate([ring, [ring.mean(0)]]), [([i, (i + 1) % n, n], [0, 0, 0]) for i in range(n)], slot, vt=[list(p.vt.mean(0))])
    return p

# ---------- tops ----------
top = lambda c: "top" if c["y1"] > .45 else None
low = lambda c: "bottom" if c["y1"] < .45 and c["n"] > 60 else None
def arms(sex, a=-.03, b=.0):
    out = []
    for s in "lr":
        S = Jm(s + "-shoulder", sex); k = 1 if s == "l" else -1; p1 = S + (k * a, .06, 0); p2 = S + (k * b, -.11, 0); d = p2 - p1; n = np.array([k * abs(d[1]), abs(d[0]) * (1 if b > a else -1), 0]); out.append((p1, n / np.linalg.norm(n)))
    return out
waist = {s: Jm("spine-3", s)[1] for s in "mf"}
pel = {s: Jm("pelvis", s)[1] for s in "mf"}
HEM = dict(m=.022, f=.024)   # where tops end, from the middle of the pelvis: over the waistband, so the legs look their length
SEWN = set(); SKIRTS = ("dress", "skirt", "longskirt"); BOTTOMS = ("pants", "trousers", "cargo", "joggers", "skirt", "longskirt", "shorts", "bermuda")
has_sewn = lambda n: os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sew", n + ".npz"))
def sewn(name, tex, slots, sex="f", **o):
    """A garment sewn from a pattern (see sew/): its net, already on the body, and its pictures (folds, seams, shade)."""
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sew", name + ".npz")); T = d["T"]; faces = [([int(a) for a in f], [3 * i, 3 * i + 1, 3 * i + 2]) for i, f in enumerate(T)]
    p = rebind(hang(d["v"], sex, faces, d["uv"].reshape(-1, 2), [SI[slots[k]] for k in d["slot"]]), sex, name in SKIRTS); net, own = int(d["net"]), len(p.idx); kind = name.split(".")[0]
    if name in SKIRTS and name != "longskirt" or kind in ("shorts", "bermuda"): p = lined(p, sex, slots[0], name not in SKIRTS)
    v = p.at(M[sex]); wt = hold(p, sex, kind not in BOTTOMS) if name not in SKIRTS or name == "dress" else None; wt = skirt_hold(p, sex, wt) if name in SKIRTS else wt
    from mathutils.kdtree import KDTree
    kd = KDTree(net); [kd.insert(Vector(q), i) for i, q in enumerate(v[:net])]; kd.balance()   # collars, pockets and buttons go where the cloth under them goes
    for i in range(net, own): f = kd.find_n(Vector(v[i]), 4); g = np.array([1 / (q[2] + .002) for q in f]); wt[i] = (wt[[q[1] for q in f]] * (g / g.sum())[:, None]).sum(0)
    for a, n in d["stiff"]:   # a button is hard: all of it hangs on one spot
        i = slice(a, a + n); k = kd.find(Vector(v[i].mean(0)))[1]; p.idx[i] = p.idx[k]; p.w[i] = p.w[k]; p.off[i] = (v[i] - (M[sex][p.idx[k]] * p.w[k][:, None]).sum(0)) / .1; wt[i] = wt[k]
    texs[tex] = dict(n=True)
    if ONLY != "notex" or os.environ.get("CLOTHES"): save(tex, np.repeat(d["br"][..., None] / 255., 3, 2).astype(np.float32), 84); save(tex + "_n", d["nm"].astype(np.float32) / 255, 88)
    SEWN.add(name); add(name, p, tex, sex=sex, cov=cover(p, sex, .08, 1), under=0, wt=wt, **o); return p
_dress = dress
def dress(name, *a, **o):
    if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sew", name + ".npz")): return _dress(name, *a, **o)
    return sewn(name, name.replace(".", "_"), ("bottom" if name.split(".")[0] in BOTTOMS else "top", "button"), name.split(".")[1] if "." in name else "f")
# men's pieces are fitted anew for women (same faces, uv and picture): closer, with a waist
LOOSE = dict(m=dict(ease=.008, loose=.12, sleeve=.008), f=dict(ease=.005, loose=.02, sleeve=.005, flare=.016))
KNIT = dict(m=dict(ease=.012, loose=.45, sleeve=.014, cuff=.009), f=dict(ease=.009, loose=.10, sleeve=.007, cuff=.005))
for s in "mf":
    dress("tshirt." + s, "male_casualsuit06" if s == "m" else "female_casualsuit02", s, lambda c: "top" if c["y1"] > .45 and c["n"] > 300 else None, flat=("top",), ao=False, fit=dict(LOOSE[s], lumps=6), hem=pel[s] + HEM[s])
    dress("tank." + s, "toigo_camisole_top", s, slot="top", faces=1500, flat=("top",), fit=dict(LOOSE[s], sleeve=None, lumps=25, collar=False, near=.0045), bare=fig(s).pit - .02, hem=pel[s] + HEM[s])
    dress("crop." + s, "male_casualsuit06" if s == "m" else "female_casualsuit02", s, lambda c: "top" if c["y1"] > .45 and c["n"] > 300 else None, cut=[((0, waist[s] + .03, 0), (0, -1, 0))], tex="tshirt" if s == "m" else "tshirt_f", flat=("top",), ao=False, fit=LOOSE[s])
    dress("polo." + s, "namuhekam_male_polo_shirt", s, lambda c: "button" if c["n"] < 20 else None if c["y1"] < .2 else "top", cut=[((0, pel[s] + .03, 0), (0, -1, 0), .24)], contrast=.5, tex="polo" if s == "f" else None, fit=dict(LOOSE[s], lumps=3), hem=pel[s] + HEM[s])
def shirt_uv(u, v): return (u < .35 and v < .69) or (u > .7 and v < .8)
p = by_uv(cloth("male_casualsuit01"), shirt_uv, "top"); _i = load(p.tex["diffuse"]); _L = [float(lum(_i[int(v % 1 * 1023) * _i.shape[0] // 1024, int(u % 1 * 1023) * _i.shape[1] // 1024][None])[0]) for u, v in (p.vt[t].mean(0) for _, t in p.faces)]; _v = p.at(M["m"]); _y = [_v[f].mean(0) for f, _ in p.faces]; p = p.keep(lambda i: _L[i] > .6 * np.median(_L) and (_y[i][1] > pel["m"] + .05 or abs(_y[i][0]) > .24)); 
p = refit(even_hem(p, "m", pel["m"] - .020, reach=.30), "m", ease=.011, loose=.45, sleeve=.012, cuff=.010, lumps=30, tail=.02)
dress("shirt.m") if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sew", "shirt.m.npz")) else add("shirt.m", p, wt=hold(p, "m"), tex= picture("shirt_m", p, contrast=.8), cov=cover(p, "m", .05), under=0)
for s in "mf": dress("sweater." + s, "toigo_fisherman_sweater", s, slot="top", contrast=1.2, bump=5, tex="sweater" if s == "f" else None, fit=dict(KNIT[s], lumps=4), hem=pel[s] + HEM[s])
dress("shirt.f", "female_elegantsuit01", "f", top, flat=("top",), ao=False, fit=dict(ease=.007, loose=.05, flare=.014, sleeve=.009, cuff=.008, lumps=8), hem=pel["f"] + HEM["f"])
dress("dress", "toigo_shift_dress", "f", slot="top", faces=2600, contrast=.8, reach=.09, extra=lambda p: lined(p, "f", "top"), fit=dict(ease=.006, loose=.04, sleeve=None, pencil=.12, collar=False, near=.0045), bare=fig("f").pit - .02, hem=None)

def ribbon(rings, slot, uvat=(.02, .02)):
    """A net of points [ring][point] closed round each ring -> vertices, faces"""
    v = np.array([q for r in rings for q in r]); n = len(rings[0]); f = []
    for i in range(len(rings) - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; f.append(([a, b, b + n, a + n], [0, 0, 0, 0]))
    return v, f
def tube(path, r, n=6):
    P = [np.array(q, float) for q in path]; rings = []
    for i, q in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); a = np.cross(d, (0, 0, 1) if abs(d[2]) < .8 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); rings.append([q + (a * math.cos(t) + b * math.sin(t)) * r for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    return ribbon(rings, "")
trunk = lambda sex: (lambda q: M[sex][q, 1] > .1 and abs(M[sex][q, 0]) < .2 and M[sex][q, 1] < Jm("head", sex)[1] - .03)
def hoodie(p, sex):
    N = Jm("neck", sex); T = bvh(p.at(M[sex]), [f for f, _ in p.faces]); rings = []; nu = 36; prof = 11
    for j in range(prof):
        a = j / (prof - 1) * 1.75 * math.pi - .35 * math.pi; ring = []
        for i in range(nu):
            t = i / nu * 2 * math.pi; back = (1 - math.cos(t)) / 2; r0 = .078 + .012 * back; thick = .017 + .034 * back ** 1.5; drop = .062 * back - .038 * (1 - back) ** 2
            rr = r0 + thick * (1 - math.cos(a)) * .62; y = N[1] + .045 - drop * .3 + thick * math.sin(a) * .8 - rr * .34 * (1.15 - back * .5) + .03
            q = np.array([math.sin(t) * rr * 1.06, y - (.03 * back) * (1 - math.cos(a)), N[2] - .008 + math.cos(t) * rr * 1.02]); ring.append(q)
        rings.append(ring)
    v, f = ribbon(rings, ""); top_ = p.vt[:, 1].max() + .03; vt = [[i / nu, top_ + .24 * j / (prof - 1)] for j in range(prof) for i in range(nu + 1)]   # (the hood has a strip of the picture to itself)
    f = [(q, [(i // nu + dj) * (nu + 1) + i % nu + di for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))]) for i, (q, _) in enumerate(f)]; p = join(p, sex, v, f, "top", vt=vt, region=trunk(sex))
    for s in (-1, 1):
        path = []
        for k in range(9):
            y = N[1] - .035 - k * .018; hit = T.ray_cast(Vector((s * (.030 + k * .0012), y, 1)), Vector((0, 0, -1))); path.append((s * (.030 + k * .0012), y, (hit[0].z if hit[0] else .1) + .006))
        v, f = tube(path, .0032); p = join(p, sex, v, f, "shirt", vt=[[.3, .8]], region=trunk(sex))
    return p   # (the pocket is in the picture)
for s in "mf": dress("hoodie." + s, "male_casualsuit02", s, top, flat=("top", "shirt"), tex="hoodie" if s == "f" else None, fit=dict(KNIT[s], ease=.018 if s == "m" else .017, near=.010, lumps=3), hem=pel[s] + HEM[s], extra=lambda p, s=s: hoodie(p, s))

def suit(c):
    r, g, b = c["col"]
    if c["n"] < 100 and c["n"] == 60: return "button"
    if c["n"] < 100: return "shirt"
    if c["y0"] < -.4: return "bottom"
    if c["n"] > 3000: return "blazer"
    return "shirt" if c["n"] > 650 else "tie"
for s, n in (("m", "toigo_male_suit_3"), ("f", "toigo_female_suit_2")):
    P = split(cloth(n), s, suit); t = picture("suit_" + s, P, 1024, contrast=.8, flat=("tie",)); up = split(cloth(n), s, lambda c: None if suit(c) == "bottom" else suit(c)); up = rework(up, s, cut=[((0, Jm("l-upper-leg", s)[1] - .070, 0), (0, -1, 0), .24)], faces=3600, weld=(.03, .03))   # (level, just below the seat)
    up = refit(up, s, ease=.014 if s == "m" else .008, loose=.35 if s == "m" else .10, sleeve=.017 if s == "m" else .009, near=.012 if s == "m" else .009, k=.5, polish=0, gap=.003)
    add("suit." + s, up, t, wt=hold(up, s, calm=.3, n=14), sex=s, cov=cover(up, s, .06), under=0)
    dn = split(cloth(n), s, lambda c: "bottom" if suit(c) == "bottom" else None); dn = refit(rework(dn, s, faces=1100), s, leg=(.008, .010, .056) if s == "m" else (.006, .008, .049), sleeve=None, trunk=False); has_sewn("trousers." + s) and dress("trousers." + s) or add("trousers." + s, dn, t, wt=hold(dn, s, False), sex=s, cov=cover(dn, s, .06), under=0)

# ---------- bottoms ----------
cut_ = lambda s, t, k=0: [((0, Jm("l-upper-leg", s)[1] * t + Jm("l-knee", s)[1] * (1 - t) + k, 0), (0, -1, 0))]
LEG = lambda s, th, kn, hm, **o: dict(leg=(th, kn, hm), sleeve=None, trunk=False, **o)
dress("pants.m", "male_casualsuit06", "m", low, contrast=.6, least=.66, fit=LEG("m", .006, .007, .051, lumps=6)); dress("pants.f", "female_casualsuit01", "f", low, contrast=.6, least=.66, fit=LEG("f", .004, .006, .043, lumps=6))
for s in "mf":
    q = s == "f"
    dress("cargo." + s, "cortu_cargo_pants", s, slot="bottom", cut=[((0, Jm("l-ankle", s)[1] + .012, 0), (0, -1, 0))], subdiv=2, contrast=.6, tex="cargo" if q else None, fit=LEG(s, .013 - .004 * q, .016, .064 - .010 * q, k=.4))
    dress("joggers." + s, "toigo_harem_pants", s, slot="bottom", faces=2200, flat=("bottom",), reach=.09, tex="joggers" if q else None, fit=LEG(s, .022 - .004 * q, .026, .064 - .006 * q, k=.18, lumps=6))
    dress("bermuda." + s, "toigo_wool_pants", s, slot="bottom", cut=cut_(s, 0, .03), contrast=.8, reach=.06, tex="bermuda" if q else None, extra=lambda p, s=s: lined(p, s, "bottom", True), fit=LEG(s, .016, .026, .08))
    dress("shorts." + s, "toigo_wool_pants", s, slot="bottom", cut=cut_(s, .46), tex="bermuda", reach=.06, extra=lambda p, s=s: lined(p, s, "bottom", True), fit=LEG(s, .016, .034, .08))
dress("skirt", "female_elegantsuit01", "f", low, weld=(.036, .012), fit=dict(ease=.011, loose=.3, sleeve=None, pencil=True, near=.008), extra=lambda p: lined(level(p, "f", hem_top(p, "f") + .003, 1), "f", "bottom"), flat=("bottom",), ao=False, reach=.09)
p = cloth("toigo_long_full_skirt"); p.slot = [SI["bottom"]] * len(p.faces); _v = p.at(M["f"]); shift(p, "f", soften(_v, edges_of(p)[0], 5) - _v)   # (its folds lay so tight that they came out torn)
p = even_hem(rework(p, "f", faces=2300), "f", wide=1, band=.15); has_sewn("longskirt") and dress("longskirt") or add("longskirt", p, picture("longskirt", p, flat=("bottom",)), sex="f", cov=cover(p, "f", .09), wt=skirt_hold(p, "f"), under=0)

# ---------- shoes ----------
def shoe(c): return "sock" if 100 < c["n"] < 200 else "shoe"
def soled(p, sole):
    """Everything whose texture lies in `sole` (u0, v0, u1, v1) is the sole."""
    for i, (_, t) in enumerate(p.faces):
        u, v = p.vt[t].mean(0)
        if any(a <= u <= c and b <= v <= d for a, b, c, d in sole): p.slot[i] = SI["sole"]
    return p
for nm, src, sole, fl in (("dark", "shoes04", [(0, .7, .84, 1)], {}), ("loafers", "shoes01", [(0, .7, .84, 1)], {}), ("sneakers", "shoes06", [(.2, .75, 1, 1)], {}), ("hightops", "shoes02", [(.2, .75, 1, 1)], {})):
    dress(nm, src, "m", shoe, keep_low=Jm("l-ankle")[1] + .02 if nm == "hightops" else None, extra=lambda p, k=sole: soled(p, k), cut=[((0, Jm("l-ankle")[1] + .045, 0), (0, 1, 0))] if nm == "hightops" else None, size=1024, contrast=.55 if nm == "hightops" else .9, reach=.05, erode=1, under=2)
dress("dark.f", "toigo_flats", "f", slot="shoe", faces=1500, size=512, contrast=.8, reach=.05, erode=1, under=2)
dress("boots", "toigo_ankle_boots_male", "m", slot="shoe", faces=1500, contrast=1, reach=.05, erode=1, under=2)
dress("heels", "toigo_stiletto_booties", "f", slot="shoe", faces=3000, contrast=.8, reach=.05, erode=1, under=2)

if ONLY != "notex":   # a maker's mark on the toe goes
    a = load(OUT + "/sneakers.webp"); n = a.shape[0]; y0, y1, x0, x1 = [int(q * n) for q in (.15, .23, .42, .56)]; a[y0:y1, x0:x1] = a[y0 + (y0 - y1):y0, x0:x1][::-1] * .5 + np.median(a[y0:y1, x0:x1], (0, 1)) * .5; save("sneakers", a, 84)
# ---------- hair and brows, lashes, eyes, teeth ----------
CROWN = Jm("head-2")
def strands(name, src, size=1024, mat="hair", slot="hair", sex="m", faces=None, rule=None, contrast=.9, **o):
    p = cloth(src)
    if rule: p = split(p, sex, rule)
    else: p.slot = [SI[slot]] * len(p.faces)
    if faces: p = rework(p, sex, faces=faces)
    t = picture(name, p, size, contrast=contrast, ao=False, alpha=True) if ONLY != "x" else name
    add(name, p, t, mat=mat, sex=sex, **o)
strands("longbeard", "rehmanpolanski_beard_viking", 512, slot="beard", face=True)
strands("lash.m", "eyelashes01", 512, "brow", "topDark", face=True); strands("lash.f", "eyelashes02", 512, "brow", "topDark", face=True)
E_ = cloth("high-poly"); eg = split(cloth("high-poly"), "m", lambda c: "keep" if c["n"] == 265 else None); add("eyes", eg, "eye", mat="eye", face=True, bone="head"); texs["eye"] = dict(n=False)
co = split(cloth("high-poly"), "m", lambda c: "lens" if c["n"] == 245 else None); add("cornea", co, None, mat="cornea", face=True, bone="head")
tt = cloth("teeth_base"); add("teeth", tt, "teeth", mat="keep", face=True); tg = cloth("tongue01"); add("tongue", tg, "tongue", mat="keep", face=True)
for n, q, s in (("teeth", tt, 512), ("tongue", tg, 256)):
    texs[n] = dict(n=False)
    if ONLY != "notex": save(n, resize(load(q.tex["diffuse"]), s)[..., :3])
if ONLY != "notex":
    e = resize(load(E_.tex["diffuse"]), 512); yy_, xx_ = np.mgrid[0:512, 0:512] / 512.; iris = np.zeros((512, 512))
    for cx, cy in ((.289, .291), (.706, .703)): d = np.hypot(xx_ - cx, yy_ - cy); iris = np.maximum(iris, np.clip((.118 - d) / .012, 0, 1))
    g = lum(e); g = np.where(iris > 0, np.clip((g - .045) * 3.4, 0, 1), g)[..., None]; rgb_ = e[..., :3] * (1 - iris[..., None]) + g * iris[..., None]; save("eye", np.concatenate([rgb_, 1 - iris[..., None] * .5], 2), 92)

# ---------- short hair and beards as fur: copies of the skin, one above the other ----------
def fur(name, dens, sex, slot, **o):
    """dens: 0..1 for every base vertex"""
    fs = [(f, t) for (f, t), g in zip(B.faces, B.group) if g == "body" and max(dens[f]) > .1]; used = sorted({q for f, _ in fs for q in f}); new = {q: i for i, q in enumerate(used)}
    p = Piece(np.repeat(np.array(used)[:, None], 3, 1), np.tile([1., 0, 0], (len(used), 1)), np.zeros((len(used), 3)), [(0, 1, 1.)] * 3, B.vt, [([new[q] for q in f], t) for f, t in fs], [SI[slot]] * len(fs)); add(name, p, "fur", mat="fur", sex=sex, shell=dens[used], **o)
texs["fur"] = dict(n=False)
def spread(m, n):
    m = m.astype(float)
    for _ in range(n): m = np.array([(m[i] + sum(m[q] for q in nbr[i])) / (1 + len(nbr[i])) if i < NBODY else 0 for i in range(NV)])
    return m
def scalp():
    p = cloth("short02"); v = p.at(M["m"]); T = bvh(v, [f for f, _ in p.faces]); m = np.zeros(NV); H = Jm("head"); ear = [B.joint(M["m"], "head")]
    for i in range(NBODY):
        if W[i, BONES.index("head")] < .6: continue
        q = Vector(M["m"][i]); loc, no, fi, d = T.ray_cast(q + Vector(NOR["m"][i]) * -.012, Vector(NOR["m"][i]), .07); m[i] = loc is not None
    return m
EAR = set()
for s in "lr": pass
SC = scalp(); Vm = M["m"]; _u, _l = [M["m"][_c(_fu(k + "Left") + _fu(k + "Right"))] for k in ("mouthUpperUp", "mouthLowerDown")]; mouth = (_u.mean(0) + _l.mean(0)) / 2; print("mouth", mouth, "upper", _u.mean(0), "lower", _l.mean(0), "joint", Jm("mouth"), "eye", Jm("l-eye")); eye = Jm("l-eye"); hd = Jm("head")
earv = np.zeros(NV, bool)
gx = np.abs(Vm[:, 0]); headv = W[:, BONES.index("head")] > .6
# the ears are what moves whole when the ears are moved
_e = sum(np.abs(B.target(f"ears/{q}-ear-trans-backward")).max(1) for q in "lr"); earv = headv & (_e > _e.max() * .96)
SC = np.where(earv, 0, SC); SCs = np.clip(spread(SC, 2) * 1.5 - .25, 0, 1); SCs[earv] = 0
_s = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1); SCs = SCs * (1 - _s(Vm[:, 2], eye[2] - .055, eye[2] - .040) * (1 - _s(Vm[:, 1], eye[1] + .052 + 5 * gx ** 2, eye[1] + .068 + 5 * gx ** 2)) * _s(-gx, -.068, -.060))   # the hairline on the forehead
SCs = np.maximum(SCs, headv * ~earv * _s(-Vm[:, 2], -eye[2] + .046, -eye[2] + .054) * _s(Vm[:, 1], eye[1] - .026, eye[1] - .016) * np.where(Vm[:, 2] < eye[2] - .078, _s(Vm[:, 1], eye[1] - .004, eye[1] + .004), 1)); SCs[earv] = 0   # above and in front of the ears
fur("buzz", SCs, "m", "hair")
yy = Vm[:, 1]; bald = SCs * np.clip((eye[1] + .068 - yy) / .02, 0, 1); bald = bald * np.clip((eye[2] - .034 - Vm[:, 2]) / .014, 0, 1); fur("balding", spread(bald, 3), "m", "hair")
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hair.py")).read())
dy = yy - mouth[1]; dz = Vm[:, 2] - mouth[2]; sm = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
lip = np.exp(-((gx / .027) ** 4 + ((dy) / .0085) ** 4)); front = headv & (Vm[:, 2] > eye[2] - .085) & ~earv
cheek_line = .002 + np.clip((gx - .024) / .042, 0, 1) ** 1.8 * .046
jaw = front * sm(cheek_line - dy, -.004, .005) * sm(np.maximum(gx - .030, -dy - .010), -.004, .004) * (1 - lip) * sm(yy, mouth[1] - .078, mouth[1] - .055)
side = front * sm(gx, .056, .064) * sm(-dy, -.075, -.05) * sm(-Vm[:, 2], -eye[2] + .02, -eye[2] + .034)
stache = front * np.exp(-((gx / .033) ** 6)) * sm(dy + gx * .16, .005, .009) * (1 - sm(dy + gx * .35, .021, .026)) * (1 - lip)
nk = np.clip(1.15 - spread(earv, 2) * 3, 0, 1); full = np.clip(np.maximum(np.maximum(jaw, side), stache), 0, 1) * nk
chin = front * np.exp(-((gx / .021) ** 6)) * sm(-dy, .012, .017) * (1 - lip) * sm(yy, mouth[1] - .068, mouth[1] - .055)
gt = np.clip(np.maximum(np.maximum(chin, stache), front * np.exp(-(((gx - .029) / .0065) ** 2)) * sm(dy, -.03, -.02) * (1 - sm(dy, .006, .014))), 0, 1)
for n, d in (("stubble", full), ("full", full), ("mustache", stache), ("chin", chin), ("goatee", gt)): fur(n, d, "m", "beard", face=True)
def beard(name, dens, n, size):
    """Short locks over the ground layer: down along the cheeks, forwards at the chin, to both sides under the nose. size(p): length."""
    s = Style("m", 11); s.dim = .45; roots = []; tri = [(f[0], f[i], f[i + 1]) for (f, _), g in zip(B.faces, B.group) if g == "body" and max(dens[f]) > .2 for i in range(1, len(f) - 1)]
    ar = np.array([np.linalg.norm(np.cross(Vm[b] - Vm[a], Vm[c] - Vm[a])) for a, b, c in tri]); ar = np.cumsum(ar / ar.sum()); cand = []; Nm = NOR["m"]
    while len(cand) < n * 7:
        t = tri[min(len(tri) - 1, int(np.searchsorted(ar, hr.random())))]; a, b = hr.random(2); a, b = (a, b) if a + b < 1 else (1 - a, 1 - b); w = np.array([1 - a - b, a, b]); d = float(w @ dens[list(t)])
        q = w @ Vm[list(t)] - mouth
        if d > .30 + .45 * hr.random() and not (abs(q[0]) < .036 and -.012 < q[1] < .0055): cand.append((w @ Vm[list(t)], unit(w @ Nm[list(t)]), t[int(np.argmax(w))], d))
    C = np.array([c[0] for c in cand]); far = np.full(len(C), 9.); i = 0
    for _ in range(n):   # evenly spread
        p, nn, vi, d = cand[i]; far = np.minimum(far, np.linalg.norm(C - p, axis=1)); i = int(np.argmax(far * (1 + hr.random(len(far)) * .3)))
        up = p[1] - mouth[1]; x = p[0]; st = float(sm(up, .003, .009)) * float(sm(-abs(x), -.040, -.030)); ch = float(sm(-abs(x), -.030, -.012)) * float(sm(-up, .008, .020))
        g = np.array([.12 * np.sign(x), -1., -.10]) * (1 - st) + np.array([math.copysign(.95, x) if abs(x) > .003 else hr.normal() * .5, -.50, .0]) * st + np.array([0, -.1, .55]) * ch + hr.normal(size=3) * .30; g = unit(g - nn * (g @ nn))
        L = size(p, st, ch) * hr.uniform(.75, 1.2) * (.55 + .45 * min(1., d * 1.1)); dr = unit(nn * .42 + g); P = [p + nn * .0004]
        for k in range(5): P.append(P[-1] + dr * L / 5); dr = unit(dr + g * .30 + np.array([0, -.10, 0]) - nn * .05)
        m = len(s.V); s.card(np.array(P), pick(["wisp", "short", "wisp", "fly"]), hr.uniform(.0038, .0062), 2, 1, v=(.25, 1.), fade=.25, tt=(.30, .80), rnd=.5 + hr.normal() * .12, taper=(1., .8, .12), round=.3, keep=0); roots += [vi] * (len(s.V) - m)
    s.done(name, roots=roots, slot="beard", face=True)
beard("fullc.m", full, 1150, lambda p, st, ch: .0105 + .0080 * ch - .0025 * st); beard("goateec.m", gt, 420, lambda p, st, ch: .0095 + .0070 * ch); beard("chinc.m", chin, 240, lambda p, st, ch: .0110 + .0080 * ch); beard("mustachec.m", stache, 260, lambda p, st, ch: .0085)

# ---------- glasses ----------
p = cloth("spamrakuen_tbm_glasses_frames_01"); p.slot = [SI["frame"]] * len(p.faces); add("glasses", p, None, mat="glasses", bone="head")
# (round glasses and sunglasses are bent from wire in people.js)
# ---------- hats ----------
add("cap", split(cloth("toigo_maga_hat"), "m", lambda c: "hat"), None, mat="hat", bone="head")
add("fedora", (lambda p: (setattr(p, "slot", [SI["hat"]] * len(p.faces)), p)[1])(cloth("fedora01")), None, mat="hat", bone="head")
add("bucket", split(cloth("aethelraed_unraed_cloche_hat"), "m", lambda c: "hat" if c["n"] > 100 else "hatDark"), None, mat="hat", bone="head")
C0 = np.array([0, eye[1] + .035, hd[2] + .012 if 0 else (Vm[headv & (yy > eye[1])][:, 2].min() + Vm[headv & (yy > eye[1])][:, 2].max()) / 2 - .008])
HT = bvh(Vm, [f for f in skin_faces if all(headv[q] and not earv[q] for q in f)])
def skull(d):
    """How far the skull reaches in this direction; the holes where the ears were are bridged."""
    d = np.array(d, float); d /= np.linalg.norm(d); best = []
    for k in np.linspace(0, .7, 15):
        for s in ((1, -1) if k else (1,)):
            c, q = math.cos(k * s), math.sin(k * s); e = np.array([d[0] * c + d[2] * q, d[1], d[2] * c - d[0] * q]); h = HT.ray_cast(Vector(C0 + e * .4), Vector(-e))
            if h[0] and (np.array(h[0]) - C0) @ e > .04: best.append((np.linalg.norm(np.array(h[0]) - C0), k + .001))
        if len(best) >= (1 if not k else 2): break
    return sum(r / k for r, k in best) / sum(1 / k for _, k in best) if best else .09
NU = 40
def dome(low, off, rows=14, bump=None):
    """A cap of cloth over the skull: low(t) = lowest angle (radians below the top) at direction t (0 = front), off(t, k) = distance from the skin"""
    rings = []
    for j in range(rows + 1):
        r = []
        for i in range(NU):
            t = (i + .5) / NU * 2 * math.pi; a = max(.02, low(t) * j / rows); d = np.array([math.sin(a) * math.sin(t), math.cos(a), math.sin(a) * math.cos(t)]); r.append(C0 + d * (skull(d) + off(t, j / rows)))
        rings.append(np.array(r))
    for _ in range(2): rings = [rings[0]] + [(rings[j - 1] + rings[j] * 2 + rings[min(j + 1, rows)]) / 4 if j < rows else rings[j] for j in range(1, rows + 1)]; rings = [(np.roll(r, 1, 0) + r * 2 + np.roll(r, -1, 0)) / 4 for r in rings]
    return rings
def hat(name, groups, **o):
    p = None
    for rings, slot in groups:
        v, f = ribbon(rings, ""); fuv = np.array([[i / NU * 4, j * .2] for j in range(len(rings)) for i in range(NU)]); f = [(a, list(a)) for a, _ in f]
        if p is None: p = hang(v, "m", f, fuv, [SI[slot]] * len(f), lambda i: headv[i])
        else: p = join(p, "m", v, f, slot, vt=fuv, region=lambda i: headv[i])
    add(name, p, None, mat="hat", bone="head", **o)
front_ = lambda t: (1 + math.cos(t)) / 2
bl = lambda t: 1.52 + .30 * (1 - front_(t)) ** .8 - .06 * front_(t)
bn = dome(bl, lambda t, k: .016 + .022 * max(0, 1 - k * 1.7) ** 1.5); cu = lambda k0, o: [C0 + (r - C0) * (1 + o) for r in bn[k0:]]
cuff = [bn[-1] * 1.0] + [C0 + (bn[-1 - j] - C0) * (1.055 + .03 * math.sin(j / 4 * math.pi)) for j in range(0, 5)] + [bn[-5]]
hat("beanie", [(bn, "hat"), (cuff, "hatDark")], sheen=1)
bd = dome(lambda t: 1.42 + .42 * (1 - front_(t)), lambda t, k: .010 + .003 * math.sin(t * 9 + k * 5)); hem = [bd[-3] + (bd[-3] - C0) * .02, bd[-1] + (bd[-1] - C0) * .035, bd[-1]]
back = bd[-2][NU // 2]; knot = [[back + np.array([math.sin(t) * .013 * math.sin(a), math.cos(a) * .012, -.008 + math.cos(t) * .011 * math.sin(a)]) for t in np.linspace(0, 2 * math.pi, NU, endpoint=False)] for a in np.linspace(.05, 3.09, 7)]
tails = [[[back + np.array([s * (.006 + k * .012) + math.cos(t) * (.006 + .010 * k), -.004 - k * .062, -.012 - .012 * math.sin(k * 2.2) + math.sin(t) * .0025]) for t in np.linspace(0, 2 * math.pi, NU, endpoint=False)] for k in np.linspace(0, 1, 6)] for s in (-1, 1)]
hat("bandana", [(bd, "hat"), (hem, "hatDark"), (knot, "hat"), (tails[0], "hat"), (tails[1], "hatDark")])
def crown(h, flare, rim, brimw, curl, dent, droop=0):
    base = dome(lambda t: 1.38 + .10 * (1 - front_(t)), lambda t, k: .012)[-1]; mid = base.mean(0); up = []
    for k in np.linspace(0, 1, 9):
        r = mid + (base - mid) * (1 - flare * k) * [1, 1, 1] + [0, h * k, 0]; up.append(r)
    for k in (.92, .8, .55, .3, .02): r = mid + (base - mid) * (1 - flare) * k + [0, h + .006 * (1 - k), 0]; r[:, 1] -= dent * np.exp(-((r[:, 0] - mid[0]) / .018) ** 2) * (1 if k < .9 else .4); up.append(r)
    brim = []
    for k in np.linspace(0, 1, 7):
        d = base - mid; n = d / np.linalg.norm(d[:, [0, 2]], axis=1)[:, None]; r = base + n * brimw * k * [1, 0, 1]; s = np.abs(n[:, 0]); r[:, 1] = base[:, 1] + curl * k ** 2 * s ** 2 - droop * k * (1 - s ** 2) ; brim.append(r)
    under = [r - [0, .004, 0] for r in brim[::-1]]; band = [mid + (up[j] - mid) * [1.025, 1, 1.025] for j in range(0, 3)]; return up, brim + under, band
u, b, bnd = crown(.105, .2, 0, .085, .055, .03, .012); hat("cowboy", [(u, "hat"), (b, "hat"), (bnd, "hatDark")])
be = dome(lambda t: 1.35 + .2 * (1 - front_(t)), lambda t, k: .012); rim_ = be[-1]; mid = rim_.mean(0); disc = []
for k, (ra, h) in enumerate(((1, 0), (1.04, .008), (1.24, .016), (1.42, .030), (1.40, .046), (1.2, .058), (.85, .064), (.45, .066), (.04, .067))):
    r = mid + (rim_ - mid) * [ra, 1, ra] + [0, h, 0]; f = max(0, ra - 1); r[:, 0] += .055 * (h / .067) ; r[:, 1] -= .30 * (r[:, 0] - mid[0]) * (h / .067) ; r[:, 2] -= .02 * h / .067; disc.append(r)
stem = [[disc[-1].mean(0) + np.array([math.cos(t) * .003, .012 * k - .002, math.sin(t) * .003]) for t in np.linspace(0, 2 * math.pi, NU, endpoint=False)] for k in (0, 1, 1.05)]
hat("beret", [([mid + (rim_ - mid) * [1.0, 1, 1.0] - [0, .008, 0]] + disc, "hat"), (stem, "hat")], sheen=1)
# a hood drawn up over the head
hr = []
for j in range(13):
    k = j / 12; r = []
    for i in range(NU):
        a = i / NU * 2 * math.pi; w = .090 + .014 * math.sin(k * math.pi); fz = eye[2] - .012 - k * .20; cy = eye[1] - .012 - k * .008; top_ = .150 - .02 * k ** 3; bot = -.135 + .02 * k; y = math.cos(a); rr = 1 if k < .55 else math.sqrt(max(0, 1 - ((k - .55) / .455) ** 2)); r.append((math.sin(a) * w * rr * (1 - .12 * max(0, -y)), cy + (y * top_ if y > 0 else -y * bot) * rr, fz + .018 * y - .03 * max(0, -y)))
    hr.append(np.array(r))
lipr = [np.array([(x * .95, (y - eye[1]) * .96 + eye[1], z - .012) for x, y, z in hr[0]]), np.array([(x * .955, (y - eye[1]) * .965 + eye[1], z + .007) for x, y, z in hr[0]]), hr[0]]
hat("hood", [(lipr, "hat"), (hr, "hat")], sheen=1)

# ---------- sandals: a sole cut to the outline of the foot, and straps ----------
def sandals():
    v, faces, slot = [], [], []; F = {}
    for s, k in (("l", 1), ("r", -1)):
        foot = np.array([Vm[i] for i in range(NBODY) if yy[i] < Jm("l-ankle")[1] + .02 and Vm[i, 0] * k > 0]); lo = foot[:, 1].min(); fl = foot[foot[:, 1] < lo + .03]; c = (fl.min(0) + fl.max(0)) / 2; ax = np.array([0, 0, 1.]); n = 32; out = []
        for t in np.linspace(0, 2 * math.pi, n, endpoint=False): d = np.array([math.sin(t), 0, math.cos(t)]); out.append(c * [1, 0, 1] + d * ((fl - c) @ d).max() * .93 + d * .006)
        out = np.array(out); base = len(v); ys = (lo - .016, lo - .015, lo - .001, lo + .001); sc_ = (.96, 1, 1, .97)
        for y, q in zip(ys, sc_): v += [((o - c * [1, 0, 1]) * q + c * [1, 0, 1]) * [1, 0, 1] + [0, y, 0] for o in out]
        for j in range(3): faces += [[base + j * n + i, base + j * n + (i + 1) % n, base + (j + 1) * n + (i + 1) % n, base + (j + 1) * n + i] for i in range(n)]; slot += ["sole"] * n
        m = len(v); v += [c * [1, 0, 1] + [0, ys[3], 0], c * [1, 0, 1] + [0, ys[0], 0]]; faces += [[m, base + 3 * n + i, base + 3 * n + (i + 1) % n] for i in range(n)] + [[m + 1, base + (i + 1) % n, base + i] for i in range(n)]; slot += ["sock"] * n + ["sole"] * n
        T = bvh(Vm, [f for f in skin_faces if all(yy[q] < Jm("l-ankle")[1] + .06 and Vm[q, 0] * k > 0 for q in f)]); zs = foot[:, 2]; z0, z1 = zs.min(), zs.max()
        for zc, wd, tilt in ((z0 + (z1 - z0) * .70, .026, .15), (z0 + (z1 - z0) * .50, .022, -.1), (z0 + (z1 - z0) * .24, .016, -.9)):
            b2 = len(v); m = 18
            for e in (-1, -.8, .8, 1):
                for i in range(m):
                    a = math.pi * (i / (m - 1)); cx = foot[np.abs(foot[:, 2] - zc) < .02][:, 0]; c2 = np.array([(cx.min() + cx.max()) / 2, lo + .004, zc]); d = np.array([math.cos(a) * k, math.sin(a), 0]); o = c2 + [0, 0, e * wd / 2 + math.sin(a) * tilt * .05]; h = T.ray_cast(Vector(o + d * .15), Vector(-d)); q = np.array(h[0]) if h[0] else o + d * .04; v.append(q + d * (.0035 if abs(e) < 1 else .0005))
            for j in range(3): faces += [[b2 + j * m + i, b2 + j * m + i + 1, b2 + (j + 1) * m + i + 1, b2 + (j + 1) * m + i] for i in range(m - 1)]; slot += ["shoe"] * (m - 1)
    return np.array(v), [(f, [0] * len(f)) for f in faces], [SI[s] for s in slot]
sv, sf, ss = sandals(); p = hang(sv, "m", sf, [[.5, .5]], ss, lambda i: yy[i] < Jm("l-ankle")[1] + .05); add("sandals", p, None, mat="plain", under=2)

# ---------- faces, expressions ----------
T_ = lambda **k: sum(B.target(n.replace("__", "/")) * w for n, w in k.items())
both = lambda n, w: {f"{d}__{s}-{r}": w for s in "lr" for d, r in [n.split("/")]}
def F_(**k):
    d = {}
    for n, w in k.items():
        n = n.replace("_", "-").replace("--", "/")
        if n.startswith(("eyes/", "cheek/")): a, b = n.split("/"); d[f"{a}/l-{b}"] = w; d[f"{a}/r-{b}"] = w
        else: d[n] = w
    return sum(B.target(n) * w for n, w in d.items())
fu = lambda *n: sum(B.target(os.path.join(os.path.abspath(SRC), "faceunits01/targets/faceunits", k + ".target")) for k in n)
# what a portrait from the front cannot tell: depth. The rest of a face comes from faces.py
FACE_D_M = F_(eyes__eye_bag_decr=.4, cheek__cheek_bones_incr=.2, nose__nose_volume_decr=.2)
FACE_D_F = F_(head__head_age_decr=.3, eyes__eye_bag_decr=.6, nose__nose_volume_decr=.35, nose__nose_curve_concave=.15, nose__nose_hump_decr=.2, cheek__cheek_bones_incr=.15, chin__chin_bones_decr=.15)
UNITS = dict(blink=fu("eyeBlinkLeft", "eyeBlinkRight"), jaw=fu("jawOpen"), smile=fu("mouthSmileLeft", "mouthSmileRight") + .5 * fu("cheekSquintLeft", "cheekSquintRight"), sad=fu("mouthFrownLeft", "mouthFrownRight"), up=fu("browInnerUp", "browOuterUpLeft", "browOuterUpRight"), down=fu("browDownLeft", "browDownRight"), squint=fu("eyeSquintLeft", "eyeSquintRight"), oo=fu("mouthPucker"),
    wide=fu("eyeWideLeft", "eyeWideRight"), press=fu("mouthPressLeft", "mouthPressRight") + .5 * fu("mouthRollLower", "mouthRollUpper"), ee=fu("mouthStretchLeft", "mouthStretchRight") * .7 + fu("mouthUpperUpLeft", "mouthUpperUpRight") * .4, fun=fu("mouthFunnel"), smirk=fu("mouthSmileLeft", "mouthDimpleLeft"),
    inner=fu("browInnerUp"), browL=fu("browOuterUpLeft"), browR=fu("browOuterUpRight"), lidd=fu("eyeLookDownLeft", "eyeLookDownRight"), sneer=fu("noseSneerLeft", "noseSneerRight"), puff=fu("cheekPuff"), shut=fu("mouthClose"), low=fu("mouthLowerDownLeft", "mouthLowerDownRight"))

# ---------- skins ----------
if ONLY != "notex" or os.environ.get("SKINS"):
    from mathutils import noise as _n
    fidx = [i for i, g in enumerate(B.group) if g == "body"]; scalpv = np.clip(spread(SC, 3) * 2.4, 0, 1); 
    def patch(test): return raster(B.vt, [B.faces[i][1] for i in fidx], [1 if test(B.faces[i][0]) else 0 for i in fidx], 2048) == 1
    _sv = np.clip(spread(np.maximum(SC, SCs), 9) * 2.2 - .12, 0, 1); _r = raster(B.vt, [B.faces[i][1] for i in fidx], [int(round(100 * float(np.mean(_sv[B.faces[i][0]])))) for i in fidx], 2048)
    hairm = np.clip(blur(np.where((_r > 0) & (_r <= 100), _r, 0).astype(np.float32)[..., None] / 100, 10), 0, 1)   # (fades over the mesh, so the seams of the picture do not show)
    ch = Jm("breast" if "joint-breast" in B.groups else "spine-1"); 
    chest = patch(lambda f: max(Vm[f, 1]) < Jm("neck")[1] - .08 and min(Vm[f, 1]) > Jm("spine-3")[1] and max(np.abs(Vm[f, 0])) < .19); groin = patch(lambda f: max(Vm[f, 1]) < Jm("pelvis")[1] + .05 and min(Vm[f, 1]) > Jm("l-upper-leg")[1] - .14 and max(np.abs(Vm[f, 0])) < .17)
    plain = np.maximum(hairm, blur((chest | groin).astype(np.float32)[..., None], 14))
    facem = patch(lambda f: W[f[0], BONES.index("head")] > .9 and Vm[f[0], 2] > eye[2] - .03 and abs(Vm[f[0], 0]) < .04 and eye[1] + .028 < Vm[f[0], 1] < eye[1] + .045)
    legm = blur(patch(lambda f: max(Vm[f, 1]) < Jm("l-upper-leg")[1] + .02 and min(Vm[f, 1]) > Jm("l-ankle")[1] - .03 and max(np.abs(Vm[f, 0])) < .30).astype(np.float32)[..., None], 26)
    for nm, src in (("skin_m", "young_caucasian_male"), ("skin_f", "young_caucasian_female"), ("skind_m", "young_african_male"), ("skind_f", "young_african_female")):
        a = load(glob.glob(f"{SRC}/*/skins/{src}/*diffuse*.png")[0])[..., :3]; a = resize(a, 2048)
        if nm == "skin_f": a = a * .74 + resize(load(glob.glob(f"{SRC}/*/skins/toigo_light_skin_with_natural_makeup/*diffuse*.png")[0])[..., :3], 2048) * .26   # a hint of colour on lips and cheeks
        mean = np.median(a[facem], 0); wide = blur(a * (1 - plain) + mean * plain, 60); g = rng.normal(0, .012, a.shape[:2]).astype(np.float32)[..., None]
        a = a + ((mean * .985 - wide) * .78 + (blur(a, 14) - wide) * -.62) * legm * (1 - plain)   # the legs are no redder than the rest, and the knees not sore
        a = a * (1 - plain) + (wide * .4 + mean * .6 + g) * plain; save(nm, a, 80); lin = np.where(mean <= .04045, mean / 12.92, ((mean + .055) / 1.055) ** 2.4); texs[nm] = dict(n=False, mean=[round(float(x), 4) for x in lin])
    json.dump({k: v for k, v in texs.items() if k.startswith("skin")}, open(SRC + "/skins.tmp.json", "w"))
    # fur: thin round dots, each a hair seen from above, each with its own height
    n = 512; f = np.zeros((n, n), np.float32)
    for k in range(5200):
        x, y = rng.integers(0, n, 2); h = rng.uniform(.35, 1)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                v = h * max(0, 1 - (dx * dx + dy * dy) / 5.5) ** .5; i, j = (y + dy) % n, (x + dx) % n; f[i, j] = max(f[i, j], v)
    save("fur", np.repeat(f[..., None], 3, 2), 90)
else:
    texs.update(json.load(open(SRC + "/skins.tmp.json")))
