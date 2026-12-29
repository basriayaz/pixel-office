# The pieces of a person, run by build_people.py (which defines cloth, split, rework, hang, cover, picture, add ...).
Jm = lambda n, s="m": B.joint(M[s], n)

def by_uv(p, test, slot):
    """Picks faces by the place of their middle in the texture (u, v from the bottom left)."""
    k = [test(*p.vt[t].mean(0)) for _, t in p.faces]; p.slot = [SI[slot]] * len(p.faces); return p.keep(lambda i: k[i])
def dress(name, src, sex, rule=None, keep_low=None, slot=None, cut=None, faces=None, subdiv=0, tex=None, under=0, reach=.05, erode=2, extra=None, longer=0, **o):
    p = cloth(src)
    if rule: p = split(p, sex, rule)
    if slot: p.slot = [SI[slot]] * len(p.faces)
    if cut or faces or subdiv or longer: p = rework(p, sex, cut, faces, subdiv, longer)
    pic = {k: o.pop(k) for k in ("size", "contrast", "flat", "nsize", "ao", "bump", "smooth", "least") if k in o}
    if extra: p = extra(p)
    t = tex if isinstance(tex, str) else picture(name.replace(".", "_"), p, **pic)
    add(name, p, t, sex=sex, cov=cover(p, sex, reach, erode), delete=[i for i in p.delete if keep_low is None or M[sex][min(i, NV - 1), 1] < keep_low] if under == 2 else None, under=under, **o); return p

# ---------- tops ----------
top = lambda c: "top" if c["y1"] > .45 else None
low = lambda c: "bottom" if c["y1"] < .45 and c["n"] > 60 else None
def arms(sex, a=-.03, b=.0):
    out = []
    for s in "lr":
        S = Jm(s + "-shoulder", sex); k = 1 if s == "l" else -1; p1 = S + (k * a, .06, 0); p2 = S + (k * b, -.11, 0); d = p2 - p1; n = np.array([k * abs(d[1]), abs(d[0]) * (1 if b > a else -1), 0]); out.append((p1, n / np.linalg.norm(n)))
    return out
waist = {s: Jm("spine-3", s)[1] for s in "mf"}
dress("tshirt", "male_casualsuit06", "m", top, flat=("top",), ao=False)
dress("tank", "toigo_camisole_top", "f", slot="top", faces=1500, longer=.13, flat=("top",))
for s in "mf": dress("crop." + s, "male_casualsuit06" if s == "m" else "female_casualsuit02", s, lambda c: "top" if c["y1"] > .45 and c["n"] > 300 else None, cut=[((0, waist[s] + .03, 0), (0, -1, 0))], tex="tshirt" if s == "m" else None, flat=("top",), ao=False)
dress("polo", "namuhekam_male_polo_shirt", "m", lambda c: "button" if c["n"] < 20 else None if c["y1"] < .2 else "top", cut=[((0, .135, 0), (0, -1, 0))], contrast=.5)
def shirt_uv(u, v): return (u < .35 and v < .69) or (u > .7 and v < .8)
p = by_uv(cloth("male_casualsuit01"), shirt_uv, "top"); _i = load(p.tex["diffuse"]); _L = [float(lum(_i[int(v % 1 * 1023) * _i.shape[0] // 1024, int(u % 1 * 1023) * _i.shape[1] // 1024][None])[0]) for u, v in (p.vt[t].mean(0) for _, t in p.faces)]; _v = p.at(M["m"]); _y = [_v[f].mean(0) for f, _ in p.faces]; p = p.keep(lambda i: _L[i] > .6 * np.median(_L) and (_y[i][1] > Jm("pelvis")[1] + .05 or abs(_y[i][0]) > .24)); p = rework(p, "m", longer=.075)   # (without the belt, worn loose)
add("shirt.m", p, picture("shirt_m", p, contrast=.8), cov=cover(p, "m", .05), under=0)
dress("shirt.f", "female_elegantsuit01", "f", top, flat=("top",), ao=False)
dress("sweater", "toigo_fisherman_sweater", "m", slot="top", contrast=1.2, bump=5)
dress("dress", "toigo_shift_dress", "f", slot="top", faces=2600, contrast=.8, reach=.09)

def ribbon(rings, slot, uvat=(.02, .02)):
    """A net of points [ring][point] closed round each ring -> vertices, faces"""
    v = np.array([q for r in rings for q in r]); n = len(rings[0]); f = []
    for i in range(len(rings) - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; f.append(([a, b, b + n, a + n], [0, 0, 0, 0]))
    return v, f
def join(p, sex, v, faces, slot, vt=None, region=None):
    """Adds free geometry to a piece (one texture spot for all of it unless vt is given)."""
    h = hang(v, sex, faces, vt if vt is not None else [[.5, .5]], [SI[slot]] * len(faces), region); n = len(p.idx); m = len(p.vt); body = M[sex]
    sc = np.array([abs(body[a, i] - body[b, i]) * 10 / d for i, (a, b, d) in enumerate(p.scale)])
    p.idx = np.concatenate([p.idx, h.idx]); p.w = np.concatenate([p.w, h.w]); p.off = np.concatenate([p.off, h.off / sc]); p.vt = np.concatenate([p.vt, h.vt]); p.faces = p.faces + [([q + n for q in f], [q + m for q in t]) for f, t in h.faces]; p.slot = p.slot + h.slot; return p
def tube(path, r, n=6):
    P = [np.array(q, float) for q in path]; rings = []
    for i, q in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); a = np.cross(d, (0, 0, 1) if abs(d[2]) < .8 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); rings.append([q + (a * math.cos(t) + b * math.sin(t)) * r for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    return ribbon(rings, "")
trunk = lambda sex: (lambda q: M[sex][q, 1] > .1 and abs(M[sex][q, 0]) < .2 and M[sex][q, 1] < Jm("head", sex)[1] - .03)
def hoodie(p):
    N = Jm("neck", "m"); T = bvh(p.at(M["m"]), [f for f, _ in p.faces]); rings = []; nu = 36; prof = 11
    for j in range(prof):
        a = j / (prof - 1) * 1.75 * math.pi - .35 * math.pi; ring = []
        for i in range(nu):
            t = i / nu * 2 * math.pi; back = (1 - math.cos(t)) / 2; r0 = .078 + .012 * back; thick = .017 + .034 * back ** 1.5; drop = .062 * back - .038 * (1 - back) ** 2
            rr = r0 + thick * (1 - math.cos(a)) * .62; y = N[1] + .045 - drop * .3 + thick * math.sin(a) * .8 - rr * .34 * (1.15 - back * .5) + .03
            q = np.array([math.sin(t) * rr * 1.06, y - (.03 * back) * (1 - math.cos(a)), N[2] - .008 + math.cos(t) * rr * 1.02]); ring.append(q)
        rings.append(ring)
    v, f = ribbon(rings, ""); p = join(p, "m", v, f, "top", vt=[[.3, .8]], region=trunk("m"))
    for s in (-1, 1):
        path = []
        for k in range(9):
            y = N[1] - .035 - k * .018; hit = T.ray_cast(Vector((s * (.030 + k * .0012), y, 1)), Vector((0, 0, -1))); path.append((s * (.030 + k * .0012), y, (hit[0].z if hit[0] else .1) + .006))
        v, f = tube(path, .0032); p = join(p, "m", v, f, "shirt", vt=[[.3, .8]], region=trunk("m"))
    # the pocket: a raised copy of the belly
    W0, W1, y0, y1 = .125, .085, Jm("pelvis")[1] + .035, Jm("pelvis")[1] + .175; g = []; nx, ny = 14, 8; fac = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            y = y0 + (y1 - y0) * j / ny; w = W0 if j < ny * .35 else W0 + (W1 - W0) * (j / ny - .35) / .65; x = (i / nx * 2 - 1) * w; hit = T.ray_cast(Vector((x, y, 1)), Vector((0, 0, -1))); e = i in (0, nx) or j in (0, ny); g.append((x, y, (hit[0].z if hit[0] else .1) + (.002 if e else .010)))
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; fac.append(([a, a + 1, a + nx + 2, a + nx + 1], [0] * 4))
    return join(p, "m", np.array(g), fac, "top", vt=[[.3, .8]], region=trunk("m"))
dress("hoodie", "male_casualsuit02", "m", top, flat=("top", "shirt"), extra=hoodie)

def suit(c):
    r, g, b = c["col"]
    if c["n"] < 100 and c["n"] == 60: return "button"
    if c["n"] < 100: return "shirt"
    if c["y0"] < -.4: return "bottom"
    if c["n"] > 3000: return "blazer"
    return "shirt" if c["n"] > 650 else "tie"
for s, n in (("m", "toigo_male_suit_3"), ("f", "toigo_female_suit_2")):
    P = split(cloth(n), s, suit); t = picture("suit_" + s, P, 1024, contrast=.8, flat=("tie",)); up = split(cloth(n), s, lambda c: None if suit(c) == "bottom" else suit(c)); up = rework(up, s, faces=3600); add("suit." + s, up, t, sex=s, cov=cover(up, s, .06), under=0)
    dn = split(cloth(n), s, lambda c: "bottom" if suit(c) == "bottom" else None); dn = rework(dn, s, faces=1100); add("trousers." + s, dn, t, sex=s, cov=cover(dn, s, .06), under=0)

# ---------- bottoms ----------
dress("pants.m", "male_casualsuit06", "m", low, contrast=.6, least=.66); dress("pants.f", "female_casualsuit01", "f", low, contrast=.6, least=.66)
dress("cargo", "cortu_cargo_pants", "m", slot="bottom", cut=[((0, Jm("l-ankle")[1] + .012, 0), (0, -1, 0))], subdiv=2, contrast=.6)
dress("joggers", "toigo_harem_pants", "m", slot="bottom", faces=2200, flat=("bottom",), reach=.09)
knee, thigh = Jm("l-knee")[1], Jm("l-upper-leg")[1]
dress("bermuda", "toigo_wool_pants", "m", slot="bottom", cut=[((0, knee + .03, 0), (0, -1, 0))], contrast=.8, reach=.06)
dress("shorts", "toigo_wool_pants", "m", slot="bottom", cut=[((0, thigh * .46 + knee * .54, 0), (0, -1, 0))], tex="bermuda", reach=.06)
dress("skirt", "female_elegantsuit01", "f", low, flat=("bottom",), ao=False, reach=.09)
dress("longskirt", "toigo_long_full_skirt", "f", slot="bottom", faces=1500, flat=("bottom",), reach=.09)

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
    if name == "spiky": _v = p.at(M[sex]); p = p.keep(lambda i: max(np.linalg.norm(_v[p.faces[i][0][k]] - _v[p.faces[i][0][k - 1]]) for k in range(len(p.faces[i][0]))) < .07)
    t = picture(name, p, size, contrast=contrast, ao=False, alpha=True) if ONLY != "x" else name
    add(name, p, t, mat=mat, sex=sex, **o)
strands("short", "short02"); strands("curly", "short01"); strands("side", "short04"); strands("spiky", "cortu_short_messy_hair", 512, rule=lambda c: "hair" if c["y0"] > Jm("l-eye")[1] - .05 else None)
strands("long", "long01"); strands("bob", "toigo_blunt_bob"); strands("pony", "ponytail01"); strands("braid", "braid01"); strands("bun", "rehmanpolanski_hair_bun_brown", rule=lambda c: "metal" if c["col"][0] > .5 and c["n"] > 900 else "hair")
strands("longbeard", "rehmanpolanski_beard_viking", 512, slot="beard", face=True)
for k, src in dict(m0="eyebrow001", m1="eyebrow012", m2="eyebrow008", m3="eyebrow001", f0="eyebrow005", f1="eyebrow010", f2="eyebrow004", f3="eyebrow001").items(): strands("brow." + k, src, 512, "brow", "brow", face=True)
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
# ears stick out of the side of the head: behind the cheek, wider than the skull there
earv = headv & (gx > .066) & (Vm[:, 1] < eye[1] + .035) & (Vm[:, 1] > eye[1] - .055) & (Vm[:, 2] < eye[2] - .05) & (Vm[:, 2] > eye[2] - .125)
SC = np.where(earv, 0, SC); SCs = np.clip(spread(SC, 2) * 1.5 - .25, 0, 1); SCs[earv] = 0
fur("buzz", SCs, "m", "hair")
yy = Vm[:, 1]; bald = SCs * np.clip((eye[1] + .068 - yy) / .02, 0, 1); bald = bald * np.clip((eye[2] - .034 - Vm[:, 2]) / .014, 0, 1); fur("balding", bald, "m", "hair")
fur("mohawk", SCs * np.clip((.026 - gx) / .008, 0, 1), "m", "hair")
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
# everybody: rested eyes, soft corners of the mouth, a finer nose; then what makes the eight faces different
FACE_M = F_(head__head_age_decr=.25, eyes__eye_scale_incr=.42, eyes__eye_bag_decr=.4, eyes__eye_height2_incr=.15, mouth__mouth_angles_up=.45, mouth__mouth_lowerlip_volume_incr=.15, nose__nose_volume_decr=.3, nose__nose_scale_horiz_decr=.2, nose__nose_point_width_decr=.2,
            cheek__cheek_bones_incr=.35, chin__chin_width_decr=.12, eyebrows__eyebrows_trans_up=.1) + .42 * fu("browInnerUp") + .10 * fu("mouthSmileLeft", "mouthSmileRight")
FACE_F = F_(head__head_age_decr=.4, head__head_oval=.2, eyes__eye_bag_decr=.6, eyes__eye_height2_incr=.2, eyes__eye_corner2_up=.35, mouth__mouth_angles_up=.3, mouth__mouth_cupidsbow_incr=.2, mouth__mouth_upperlip_volume_incr=.2, mouth__mouth_lowerlip_volume_incr=.25,
            nose__nose_volume_decr=.4, nose__nose_point_up=.25, nose__nose_width2_decr=.2, nose__nose_curve_concave=.2, nose__nose_hump_decr=.2, cheek__cheek_bones_incr=.2, chin__chin_width_decr=.15, chin__chin_bones_decr=.2, eyebrows__eyebrows_trans_up=.1) + .3 * fu("browInnerUp") + .08 * fu("mouthSmileLeft", "mouthSmileRight")
def sculpt(d, eyes=1., tall=1., jaw=1., chin=1., nose=1., lips=1., short=1., neck=1., wide=0., brow=1., cheeks=1.):
    """What the ready-made shapes cannot do: the head modelled by hand, in soft strokes. Takes and returns offsets from the woman's body; every number is a strength."""
    v = M["f"] + d; v0 = v.copy(); J = lambda n: B.joint(v, n); e = J("l-eye"); X, Y, Z = (v[:, k].copy() for k in range(3)); ax = np.abs(X); sg = np.sign(X); S = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    hw = W[:, BONES.index("head")] + W[:, BONES.index("neck")]; hw = np.clip(hw, 0, 1)
    lip = v[LIPS].mean(0); ch = headv & (ax < .012) & (Z > lip[2] - .045); cy = Y[ch].min(); fr = headv & (ax < .004); nz = fr & (Y < e[1] - .015) & (Y > lip[1] + .012); tip = v[np.where(nz)[0][np.argmax(Z[nz])]]
    front = S(Z, e[2] - .085, e[2] - .02)
    # the oval: from the cheekbones down the face narrows to a small chin
    t = S(-Y, -(e[1] + .012), -(lip[1] - .018)); c = S(-Y, -(lip[1] - .004), -cy); below = S(-Y, -(cy + .012), -(cy - .03)) * (1 - S(Z, lip[2] - .06, lip[2] - .035)); k = 1 - (.085 * jaw * t + .035 * chin * c) * (1 - .75 * below) * S(Z, e[2] - .135, e[2] - .07)
    v[:, 0] = np.where(headv, X * k, X); X = v[:, 0].copy()
    # a shorter lower face
    dy = .045 * short * (e[1] - .02 - cy); v[:, 1] += hw * headv * dy * S(-Y, -(e[1] - .02), -(cy + .002)) * S(Z, e[2] - .14, e[2] - .06)
    # brow ridge back, forehead round
    r = np.exp(-((Y - (e[1] + .020)) / .013) ** 2) * S(Z, e[2] - .03, e[2]) * headv; v[:, 2] -= r * .0020 * brow; f = np.exp(-((Y - (e[1] + .056)) / .022) ** 2 - (ax / .045) ** 2) * front * headv; v[:, 2] += f * .0022
    # cheeks: apples high up
    g = np.exp(-((ax - .040) / .014) ** 2 - ((Y - (e[1] - .030)) / .013) ** 2) * front * headv; v[:, 2] += g * .0014 * cheeks; v[:, 0] += sg * g * .0002 * cheeks
    # nose: slim, small, a little back
    X, Y, Z = (v[:, q].copy() for q in range(3)); n = np.exp(-(np.maximum(ax - .013, 0) / .007) ** 2) * S(Y, tip[1] - .016, tip[1] - .008) * (1 - S(Y, e[1] - .004, e[1] + .012)) * S(Z, e[2] - .012, e[2] + .004) * headv
    v[:, 0] = X * (1 - .12 * nose * n); base = e[2] + .006; v[:, 2] = np.where(Z > base, base + (Z - base) * (1 - .08 * nose * n), Z)
    # lips: full, a soft pout, not wide
    lip2 = v[LIPS].mean(0); X, Y, Z = (v[:, q].copy() for q in range(3)); q = np.exp(-(np.abs(X) / .027) ** 4 - (np.abs(Y - lip2[1]) / .0125) ** 4) * S(Z, lip2[2] - .03, lip2[2] - .014) * headv
    v[:, 1] = Y + (Y - lip2[1]) * .17 * lips * q; v[:, 0] = X * (1 - .05 * q * (1 - wide) + .06 * wide * q); v[:, 2] = Z + q * (.0011 * lips) * np.exp(-(np.abs(X) / .017) ** 2)
    # eyes: large, ball and lids together
    for s in (1, -1):
        ec = np.array([s * abs(e[0]), e[1], e[2]]); w = v - ec; w[:, 2] *= .6; dd = np.linalg.norm(w, axis=1); a = (1 - S(dd, .0145, .036)) * headv; u = v - ec; v[:, 0] += u[:, 0] * .085 * eyes * a; v[:, 1] += u[:, 1] * .115 * eyes * tall * a; v[:, 2] += (u[:, 2] * .085 * eyes - .0006 * eyes) * a
    # a slender neck
    ny = J("neck"); X, Y, Z = (v[:, k].copy() for k in range(3)); t = S(Y, ny[1] - .045, ny[1] + .025) * (1 - S(Y, cy + .012, cy + .06) * S(Z, ny[2] + .00, ny[2] + .05)) * (1 - S(Y, e[1] - .06, e[1] - .02)) * hw; zc = J("neck")[2]; v[:, 0] = X * (1 - .09 * neck * t); v[:, 2] = Z - (Z - zc) * .05 * neck * t
    return v - M["f"]
FACES_M = [
    F_(head__head_oval=.4),
    F_(head__head_square=.4, chin__chin_width_incr=.25, chin__chin_prominent_incr=.25, chin__chin_cleft_incr=.4, eyebrows__eyebrows_trans_down=.25),
    F_(head__head_round=.4, cheek__cheek_volume_incr=.25, nose__nose_point_up=.35, eyes__eye_scale_incr=.15),
    F_(head__head_triangular=.25, cheek__cheek_bones_incr=.35, nose__nose_hump_incr=.3, eyes__eye_corner2_up=.35),
    F_(head__head_rectangular=.4, head__head_scale_vert_incr=.12, nose__nose_scale_depth_incr=.25, cheek__cheek_inner_decr=.3),
    F_(head__head_diamond=.4, mouth__mouth_lowerlip_volume_incr=.3, mouth__mouth_upperlip_volume_incr=.35, nose__nose_width1_incr=.15),
    F_(head__head_invertedtriangular=.4, eyes__eye_corner2_down=.2, forehead__forehead_scale_vert_incr=.15, mouth__mouth_cupidsbow_incr=.35),
    F_(head__head_fat_incr=.3, chin__chin_width_incr=.15, nose__nose_volume_incr=.3, mouth__mouth_scale_horiz_incr=.25, eyebrows__eyebrows_angle_up=.2),
]
FACES_F = [sculpt(FACE_F + d, **o) for d, o in [
    (F_(head__head_oval=.4), dict()),
    (F_(eyebrows__eyebrows_angle_up=.3, eyes__eye_corner2_up=.35), dict(cheeks=1.5, jaw=.8, chin=1.1, wide=.8, lips=1.15, tall=.85)),
    (F_(head__head_round=.35, nose__nose_point_up=.3), dict(eyes=1.25, short=1.35, jaw=.8, nose=1.15, cheeks=1.3)),
    (F_(head__head_invertedtriangular=.35, eyes__eye_corner2_up=.5), dict(jaw=1.25, chin=1.25, tall=.9, nose=1.1)),
    (F_(nose__nose_scale_vert_incr=.15, mouth__mouth_cupidsbow_incr=.4), dict(short=.55, jaw=1.1, eyes=.9, cheeks=1.2)),
    (F_(mouth__mouth_upperlip_volume_incr=.35, mouth__mouth_lowerlip_volume_incr=.35, nose__nose_width1_incr=.1), dict(lips=1.35, eyes=1.1, wide=.4, nose=.85)),
    (F_(chin__chin_triangle=.35, mouth__mouth_dimples_in=.6, eyes__eye_corner2_down=.2), dict(eyes=1.2, short=1.1, lips=.85)),
    (F_(head__head_fat_incr=.18, eyes__eye_height3_incr=.2), dict(jaw=.7, chin=.8, wide=.9, cheeks=1.4, lips=1.1, short=.9)),
]]
UNITS = dict(blink=fu("eyeBlinkLeft", "eyeBlinkRight"), jaw=fu("jawOpen"), smile=fu("mouthSmileLeft", "mouthSmileRight") + .5 * fu("cheekSquintLeft", "cheekSquintRight"), sad=fu("mouthFrownLeft", "mouthFrownRight"), up=fu("browInnerUp", "browOuterUpLeft", "browOuterUpRight"), down=fu("browDownLeft", "browDownRight"), squint=fu("eyeSquintLeft", "eyeSquintRight"), oo=fu("mouthPucker"),
    wide=fu("eyeWideLeft", "eyeWideRight"), press=fu("mouthPressLeft", "mouthPressRight") + .5 * fu("mouthRollLower", "mouthRollUpper"), ee=fu("mouthStretchLeft", "mouthStretchRight") * .7 + fu("mouthUpperUpLeft", "mouthUpperUpRight") * .4, fun=fu("mouthFunnel"), smirk=fu("mouthSmileLeft", "mouthDimpleLeft"),
    inner=fu("browInnerUp"), browL=fu("browOuterUpLeft"), browR=fu("browOuterUpRight"), lidd=fu("eyeLookDownLeft", "eyeLookDownRight"), sneer=fu("noseSneerLeft", "noseSneerRight"), puff=fu("cheekPuff"), shut=fu("mouthClose"), low=fu("mouthLowerDownLeft", "mouthLowerDownRight"))

# ---------- skins ----------
if ONLY != "notex":
    from mathutils import noise as _n
    fidx = [i for i, g in enumerate(B.group) if g == "body"]; scalpv = np.clip(spread(SC, 3) * 2.4, 0, 1); 
    def patch(test): return raster(B.vt, [B.faces[i][1] for i in fidx], [1 if test(B.faces[i][0]) else 0 for i in fidx], 2048) == 1
    hairm = blur(patch(lambda f: max(scalpv[f]) > .3).astype(np.float32)[..., None], 14); hairm = np.clip(hairm * 2.5, 0, 1)
    ch = Jm("breast" if "joint-breast" in B.groups else "spine-1"); 
    chest = patch(lambda f: max(Vm[f, 1]) < Jm("neck")[1] - .08 and min(Vm[f, 1]) > Jm("spine-3")[1] and max(np.abs(Vm[f, 0])) < .19); groin = patch(lambda f: max(Vm[f, 1]) < Jm("pelvis")[1] + .05 and min(Vm[f, 1]) > Jm("l-upper-leg")[1] - .14 and max(np.abs(Vm[f, 0])) < .17)
    plain = np.maximum(hairm, blur((chest | groin).astype(np.float32)[..., None], 14))
    facem = patch(lambda f: W[f[0], BONES.index("head")] > .9 and Vm[f[0], 2] > eye[2] - .03 and abs(Vm[f[0], 0]) < .04 and eye[1] + .028 < Vm[f[0], 1] < eye[1] + .045)
    for nm, src in (("skin_m", "young_caucasian_male"), ("skin_f", "young_caucasian_female"), ("skind_m", "young_african_male"), ("skind_f", "young_african_female")):
        a = load(glob.glob(f"{SRC}/*/skins/{src}/*diffuse*.png")[0])[..., :3]; a = resize(a, 2048)
        if nm == "skin_f": a = a * .74 + resize(load(glob.glob(f"{SRC}/*/skins/toigo_light_skin_with_natural_makeup/*diffuse*.png")[0])[..., :3], 2048) * .26   # a hint of colour on lips and cheeks
        mean = np.median(a[facem], 0); wide = blur(a * (1 - plain) + mean * plain, 60); g = rng.normal(0, .012, a.shape[:2]).astype(np.float32)[..., None]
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
