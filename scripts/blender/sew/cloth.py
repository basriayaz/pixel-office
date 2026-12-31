# The sewing room: measuring a body, cutting pieces, sewing them together on it and letting them fall; then a light net and pictures of the result.
import bpy, os, sys, math, json, time, numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ["SEW"]     # (WORK holds body_f.npz and body_m.npz, see body.py)
sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); lerp = lambda a, b, t: a + (b - a) * t
unit = lambda a: a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)
tree = lambda v, f: BVHTree.FromPolygons([tuple(q) for q in v], [tuple(int(i) for i in t) for t in f])
bez = lambda p, n=24: np.array([(1 - t) ** 3 * np.array(p[0]) + 3 * (1 - t) ** 2 * t * np.array(p[1]) + 3 * (1 - t) * t * t * np.array(p[2]) + t ** 3 * np.array(p[3]) for t in np.linspace(0, 1, n)])
seg = lambda *p: np.array(p, float)
def run(c): return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
def ln(c): return run(c)[-1]
def cut(c, n): s = run(c); t = np.linspace(0, s[-1], n + 1); return np.stack([np.interp(t, s, c[:, k]) for k in range(c.shape[1])], 1)

class Body:
    def __init__(b, sex, worn=0):   # worn: how thick the trousers below are (tops are sewn over them)
        D = np.load(f"{WORK}/body_{sex}.npz"); b.sex, b.V, b.F, b.J = sex, D["v"], D["faces"], {k[2:]: D[k] for k in D.files if k.startswith("J_")}; b.arm, b.head, b.leg = D["arm"], D["head"], D["leg"]
        V, F = b.V, b.F
        if worn: n = np.zeros_like(V); [np.add.at(n, F[:, k], np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]])) for k in range(4)]; n[:, 1] = 0; b.V = V = V + unit(n) * (worn * sm((b.J['pelvis'][1] + .125 - V[:, 1]) / .095) * (b.arm < .3))[:, None]
        b.sh = b.J["l_shoulder"]; b.shX, b.shY, b.shZ = b.sh; b.wide = b.shX - (.013 if sex == 'f' else .025); b.neckY = b.J["neck"][1]; b.pel = b.J["pelvis"][1]; f = sex == "f"
        b.ZC = b.J["spine_2"][2] + .009; b.UA = b.shY - (.096 if f else .100); b.LV = b.UA - .024
        TF = F[(b.arm[F].mean(1) < .5) & (b.head[F].mean(1) < .5)]; b.E = np.concatenate([np.stack([TF[:, i], TF[:, (i + 1) % 4]], 1) for i in range(4)]); b.y0 = b.pel - .62
        b.YS = np.arange(b.y0, b.shY + .02, .01); b.RG = np.array([b.ring(y) for y in b.YS])
        for _ in range(2): b.RG[1:-1] = (b.RG[:-2] + 2 * b.RG[1:-1] + b.RG[2:]) / 4
        g = lambda y: ln(b.rg(y)); r = np.arange(b.pel + .08, b.UA - .10, .005); b.WY = float(r[np.argmin([g(y) for y in r])]); r = np.arange(b.shY - .149, b.shY - .099, .005); b.BY = float(r[np.argmax([b.rg(y)[0, 1] for y in r])]); b.HY = b.pel - .01
        b.BV = tree(V, F); b.PR = {}; b.cap = b.neckY - .022
        # the dummy the cloth falls on: a little smoother than the body, never thinner
        e = np.concatenate([np.stack([F[:, i], F[:, (i + 1) % 4]], 1) for i in range(4)]); dg = np.maximum(np.bincount(e.ravel(), minlength=len(V)), 1); av = lambda x: (np.bincount(e[:, 0], x[e[:, 1]], len(V)) + np.bincount(e[:, 1], x[e[:, 0]], len(V))) / dg; S = V.copy(); m = (V[:, 1] < b.shY - .03) & (b.arm < .3) & (np.bincount(e.ravel(), minlength=len(V)) > 0)
        for _ in range(10): S[m] = np.stack([av(S[:, k]) for k in range(3)], 1)[m]
        n = np.zeros_like(V); [np.add.at(n, F[:, k], np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]])) for k in range(4)]; n = unit(n); d = np.maximum(((V - S) * n).sum(1), 0)
        for _ in range(6): d = np.maximum(d, av(d))
        b.dummy = tree(S + n * d[:, None], F)
        print(f"body {sex}: waist {b.WY:.3f} {2*g(b.WY)*100:.0f}cm  bust {b.BY:.3f} {2*g(b.BY)*100:.0f}cm  hip {2*g(b.HY)*100:.0f}cm  pit {b.UA:.3f}")
    def ring(b, y, n=181):   # half a taut thread round the trunk, from the front middle to the back middle
        p, q = b.V[b.E[:, 0]], b.V[b.E[:, 1]]; m = (p[:, 1] - y) * (q[:, 1] - y) < 0; t = ((y - p[m, 1]) / (q[m, 1] - p[m, 1]))[:, None]; p = (p[m] + (q[m] - p[m]) * t)[:, [0, 2]] - [0, b.ZC]; f = np.linspace(0, np.pi, n); h = (np.abs(p[:, :1]) * np.sin(f) + p[:, 1:] * np.cos(f)).max(0); d = np.gradient(h, f); o = np.stack([h * np.sin(f) + d * np.cos(f), h * np.cos(f) - d * np.sin(f)], 1); o[0] = (0, h[0]); o[-1] = (0, -h[-1]); return o
    def rg(b, y): u = np.clip((y - b.YS[0]) / .01, 0, len(b.YS) - 1.001); i = int(u); return lerp(b.RG[i], b.RG[i + 1], u - i)
    def side(b, p): return int(np.argmax(p[:, 1] < b.shZ - b.ZC - .006))   # the side seam hangs under the middle of the armpit
    def arcs(b, y): p = b.rg(y); s = run(p); k = b.side(p); return s[k], s[-1] - s[k]
    def prof(b, u, off=.010):   # over the shoulder in the plane x=u, from the chest to the back
        u = min(max(abs(u), .058 if b.sex == "f" else .074), b.wide); k = round(u, 3)
        if k in b.PR: return b.PR[k]
        o = np.array([k, b.LV, b.shZ]); a = np.linspace(0, np.pi, 121); L = []
        for q in a: d = np.array([0, math.sin(q), math.cos(q)]); h = b.BV.ray_cast(Vector(o + d * .6), Vector(-d)); L.append(.6 - h[3] if h[0] and b.LV - .03 < h[0][1] < b.cap else np.nan)
        L = np.array(L); i = np.arange(121); ok = ~np.isnan(L); L = np.where(ok, L, 0); p = np.stack([np.full(121, k), b.LV + np.sin(a) * (L + off), b.shZ + np.cos(a) * (L + off)], 1); q = p[:, 1:]; H = [int(np.argmax(ok))]
        for j in range(H[0] + 1, 121):
            if not ok[j]: continue
            while len(H) > 1 and (lambda e, f: e[0] * f[1] - e[1] * f[0])(q[H[-1]] - q[H[-2]], q[j] - q[H[-1]]) > 0: H.pop()
            H.append(j)
        p = np.stack([np.interp(i, H, p[H, c]) for c in range(3)], 1); l = run(p); m = float(np.interp(-(b.shZ - .025), -p[:, 2], l)); b.PR[k] = (p, l, m); return b.PR[k]

class Cut:
    """Pieces cut from cloth: flat places, triangles, what is sewn to what, where everything lies before it is sewn."""
    def __init__(c, H): c.H = H; c.P, c.T, c.Q, c.names, c.mute, c.X, c.pull = [], [], [], [], set(), [], []
    def n(c, l): return max(2, int(round((ln(l) if not np.isscalar(l) else l) / c.H)))
    def piece(c, parts, place, name, holes=()):
        """parts: [(key, points cut to stitches)] in order round the piece; place(flat point) -> on the body. Returns the numbers of the points of every part."""
        pl, at = [], {}
        for k, q in parts: at[k] = (len(pl), len(q)); pl.extend(q[:-1])
        n = len(pl); poly = np.array(pl); idx, *hi = c.fill(poly, holes, name, place); return {k: idx[[(a + i) % n for i in range(m)]] for k, (a, m) in at.items()}, hi
    def fill(c, poly, holes, name, place):
        H = c.H; base = sum(len(p) for p in c.P); rows = []; lo, hi = poly.min(0), poly.max(0); r = H * .93
        for j, y in enumerate(np.arange(lo[1] + r * .5, hi[1], r * .866)): rows += [(x, y) for x in np.arange(lo[0] + (j % 2) * r / 2, hi[0], r)]
        rows = np.array(rows); loops = [poly, *holes]; bd = np.concatenate(loops)
        def inside(Q_, pl): a, b = pl, np.roll(pl, -1, 0); x, y = Q_[:, :1], Q_[:, 1:]; return (((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / (b[:, 1] - a[:, 1] + 1e-12) + a[:, 0])).sum(1) % 2 == 1
        dense = np.concatenate([lerp(l, np.roll(l, -1, 0), .5) for l in loops] + [bd]); ok = inside(rows, poly)
        for h in holes: ok &= ~inside(rows, h)
        rows = rows[ok]; rows = rows[np.linalg.norm(rows[:, None] - dense[None], axis=2).min(1) > H * .55]; pts = np.concatenate([bd, rows]); ed = []; o = 0
        for l in loops: ed += [(o + i, o + (i + 1) % len(l)) for i in range(len(l))]; o += len(l)
        vo, _, fo, ov, _, _ = delaunay_2d_cdt([Vector(q) for q in pts], ed, [], 0, 1e-7); vo = np.array([tuple(q) for q in vo]); mp = {q: i for i, a in enumerate(ov) for q in a}; fo = np.array([tuple(t) for t in fo]); g = vo[fo].mean(1); ok = inside(g, poly)
        for h in holes: ok &= ~inside(g, h)
        tr = fo[ok]; te = {tuple(sorted((int(t[i]), int(t[(i + 1) % 3])))) for t in tr for i in range(3)}; ms = sum(mp[i] != mp[j] and tuple(sorted((mp[i], mp[j]))) not in te for i, j in ed)
        if ms: print("HOLES", name, ms)
        c.P.append(vo); c.T.append(tr + base); c.names.append((name, base, len(vo))); X = np.array([place(q) for q in vo]); c.X.append(X); t = X[tr]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); out = t.mean(1) - np.array([c.axis(name, q) for q in t.mean(1)])
        if (nn * out).sum() < 0: c.T[-1] = c.T[-1][:, ::-1]
        idx = []; o = 0
        for l in loops: idx.append(np.array([base + mp[o + i] for i in range(len(l))])); o += len(l)
        return idx
    def sew(c, a, b): assert len(a) == len(b), (len(a), len(b)); c.Q.extend(zip(a, b))
    def dart(c, i, mute=False): c.Q.extend((i[q], i[len(i) - q]) for q in range(1, len(i) // 2)); mute and c.mute.update(int(q) for q in i)
    def done(c):
        c.flat = np.concatenate(c.P); c.T = np.concatenate(c.T); c.X = np.concatenate(c.X); N0 = len(c.flat); par = list(range(N0))
        def fnd(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        for a, b in c.Q: par[fnd(int(a))] = fnd(int(b))
        root = np.array([fnd(i) for i in range(N0)]); _, c.W = np.unique(root, return_inverse=True); c.N = c.W.max() + 1; c.TW = c.W[c.T]; k = np.bincount(c.W, minlength=c.N)[:, None]; c.x0 = np.stack([np.bincount(c.W, c.X[:, j], c.N) for j in range(3)], 1) / k
        off = 0; c.far = c.flat.copy()
        for name, b0, n in c.names: c.far[b0:b0 + n, 0] += off; off += 2.5     # (every piece on its own, to find places again)
        return c

def sew(c, b, steps=2600, hz=1200, bend=.12, off=.004, smooth=14, mu=.35, hold=None):
    """Sews and drops: every thread keeps the length it has in the pattern."""
    t0 = time.time(); rng = np.random.default_rng(3); W, N, flat = c.W, c.N, c.flat; x = c.x0.copy(); TW = c.TW; ed, op = {}, {}
    e0 = np.concatenate([TW[:, [0, 1]], TW[:, [1, 2]], TW[:, [2, 0]]]); d0 = np.maximum(np.bincount(e0.ravel(), minlength=N), 1)
    for _ in range(smooth): x = .5 * x + .5 * np.stack([np.bincount(e0[:, 0], x[e0[:, 1], k], N) + np.bincount(e0[:, 1], x[e0[:, 0], k], N) for k in range(3)], 1) / d0[:, None]
    for t, w in zip(c.T.tolist(), TW.tolist()):
        for k in range(3):
            p, q, r = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; wa, wb = w[k], w[(k + 1) % 3]
            if wa != wb: ed.setdefault((min(wa, wb), max(wa, wb)), []).append(math.dist(flat[p], flat[q]))
            op.setdefault((min(p, q), max(p, q)), []).append(r)
    E1 = np.array(list(ed)); L1 = np.array([np.mean(v) for v in ed.values()]); B1 = [(W[v[0]], W[v[1]], math.dist(flat[v[0]], flat[v[1]])) for v in op.values() if len(v) == 2 and W[v[0]] != W[v[1]]]; E2 = np.array([q[:2] for q in B1]); L2 = np.array([q[2] for q in B1])
    def colours(E):
        used = [set() for _ in range(N)]; col = np.zeros(len(E), int)
        for i in rng.permutation(len(E)):
            p, q = E[i]; k = 0
            while k in used[p] or k in used[q]: k += 1
            col[i] = k; used[p].add(k); used[q].add(k)
        return [np.where(col == k)[0] for k in range(col.max() + 1)]
    G1 = [(E1[g, 0], E1[g, 1], L1[g]) for g in colours(E1)]; G2 = [(E2[g, 0], E2[g, 1], L2[g]) for g in colours(E2)]; v = np.zeros_like(x); dt = 1 / hz; cn, cp = np.zeros_like(x), np.zeros_like(x); pull = [(W[np.asarray(i)], ax, np.asarray(g), k) for i, ax, g, k in c.pull]
    def solve(G, k):
        for p, q, l in G: d = x[q] - x[p]; r = np.sqrt((d * d).sum(1)) + 1e-9; m = d * ((r - l) / r * k / 2)[:, None]; x[p] += m; x[q] -= m
    for st in range(steps):
        f = st / steps; v *= .994 if f < .75 else .98; v[:, 1] -= 9.8 * dt * min(1, f * 4); v *= np.minimum(1, .9 / (np.sqrt((v * v).sum(1)) + 1e-9))[:, None]; o = x.copy(); x += v * dt
        if st % 12 == 0:
            for i in range(N): cp[i], cn[i] = b.dummy.find_nearest(Vector(x[i]))[:2]
        solve(G2, bend); solve(G1, 1. if f > .1 else .5); d = ((x - cp) * cn).sum(1); h = d < off; x[h] += cn[h] * (off - d[h])[:, None]
        for i, ax, g, k in pull: x[i, ax] += (g - x[i, ax]) * min(k, f)
        mv = x[h] - o[h]; nn = cn[h]; x[h] -= (mv - nn * (mv * nn).sum(1)[:, None]) * mu; v = (x - o) / dt
        if st == steps - 1: r = np.linalg.norm(x[E1[:, 1]] - x[E1[:, 0]], axis=1) / L1; print("sewn: points %d stretch %.3f..%.3f max %.2f top %.3f hem %.3f speed %.3f  %.0fs" % (N, np.percentile(r, 5), np.percentile(r, 95), r.max(), x[:, 1].max(), x[:, 1].min(), np.sqrt((v * v).sum(1)).mean(), time.time() - t0)); sys.stdout.flush()
    return x

def iron(v, T, spots=(), n=90):
    """Smooths what is folded onto itself, and the given spots (place, radius)."""
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); k = np.sort(e, 1); t = np.tile(np.arange(len(T)), 3); o = np.lexsort((k[:, 1], k[:, 0])); p = np.where((k[o[1:]] == k[o[:-1]]).all(1))[0]; PA = np.stack([t[o[p]], t[o[p + 1]]], 1); PE = k[o[p]]; dg = np.maximum(np.bincount(e.ravel(), minlength=len(v)), 1); u, cn = np.unique(k, axis=0, return_counts=True); rim = np.unique(u[cn == 1]); fix = np.zeros(len(v))
    for c, r in spots: fix = np.maximum(fix, np.minimum(1, 2 * np.maximum(0, 1 - np.linalg.norm(v - np.array(c), axis=1) / r)))
    m = np.zeros(len(v))
    for it in range(n):
        q = unit(np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]])); bad = (q[PA[:, 0]] * q[PA[:, 1]]).sum(1) < .25; m = m * .8; m[PE[bad]] = 1; w = np.maximum(m, fix); w[rim] = 0
        a = np.stack([np.bincount(e[:, 0], v[e[:, 1], j], len(v)) + np.bincount(e[:, 1], v[e[:, 0], j], len(v)) for j in range(3)], 1) / dg[:, None]; v = v + (a - v) * (w * .5)[:, None]
    return v

def even_rim(v, T, pick, k=40, reach=.05):
    """An edge without corners that stick out: smoothed along itself, the cloth beside it follows."""
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); u, n = np.unique(e, axis=0, return_counts=True); u = u[n == 1]; u = u[pick(v[u[:, 0]]) & pick(v[u[:, 1]])]; ids = np.unique(u)
    if not len(ids): return v
    dg = np.maximum(np.bincount(u.ravel(), minlength=len(v)), 1); q = v.copy()
    for _ in range(k): a = np.stack([np.bincount(u[:, 0], q[u[:, 1], j], len(v)) + np.bincount(u[:, 1], q[u[:, 0], j], len(v)) for j in range(3)], 1) / dg[:, None]; m = np.bincount(u.ravel(), minlength=len(v)) == 2; q[m] = (q[m] + a[m]) / 2
    d = (q - v)[ids]; out = v.copy(); near = np.where(pick(v - [0, reach, 0]) | pick(v))[0]
    for i in near: w = np.linalg.norm(v[ids] - v[i], axis=1); g = np.exp(-(w / .012) ** 2); s = float(sm(1 - w.min() / reach)); out[i] += (d * g[:, None]).sum(0) / (g.sum() + 1e-12) * s
    return out
def light(fine, x, low):
    """The light net of the same pattern, laid where the fine one came to rest."""
    B = tree(np.pad(fine.far, ((0, 0), (0, 1))), fine.T); out = np.zeros((len(low.far), 3))
    for i, q in enumerate(low.far):
        _, _, k, _ = B.find_nearest(Vector((q[0], q[1], 0))); t = fine.T[k]; a, b, c = fine.far[t]; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); u = ((q[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (q[1] - a[1])) / d; w = ((b[0] - a[0]) * (q[1] - a[1]) - (q[0] - a[0]) * (b[1] - a[1])) / d; g = np.clip(np.array([1 - u - w, u, w]), 0, 1) if abs(d) > 1e-10 else np.ones(3); out[i] = g / g.sum() @ x[fine.W[t]]
    return np.stack([np.bincount(low.W, out[:, k], low.N) for k in range(3)], 1) / np.bincount(low.W, minlength=low.N)[:, None]

def bake(dst, fine, x, low, grids=(), ribs=(), folds=1.3, size=1024, seam=1.):
    """grids: dicts(g=points rows x columns x 3, slot, edge=(4 flags), hard, rib). Writes the piece for the game: net, uv, slots, brightness and relief."""
    n = size; lx = light(fine, x, low); box = {k: (low.flat[b:b + m].min(0), low.flat[b:b + m].max(0)) for k, b, m in low.names}; pad = .012; rect = {k: hi - lo for k, (lo, hi) in box.items()}
    for i, g in enumerate(grids): q = g["g"]; g["wh"] = np.array(g.get("wh") or (np.linalg.norm(np.diff(q, axis=1), axis=2).sum(1).max(), np.linalg.norm(np.diff(q, axis=0), axis=2).sum(0).max())); g["key"] = g.get("share") or f"grid{i}"; rect[g["key"]] = g["wh"]
    best = None
    for Wd in np.linspace(max(r[0] for r in rect.values()) + 2 * pad, 3.2, 60):   # shelves
        X = Y = pad; hgt = 0; pl = {}
        for k in sorted(rect, key=lambda k: -rect[k][1]):
            w, h = rect[k]
            if X + w + pad > Wd: X = pad; Y += hgt + pad; hgt = 0
            pl[k] = np.array([X, Y]); X += w + pad; hgt = max(hgt, h)
        Z_ = max(Wd, Y + hgt + pad)
        if best is None or Z_ < best[0]: best = (Z_, pl)
    Z, place = best; px = Z / n
    def uv_of(c): o = np.zeros_like(c.flat); [o.__setitem__(slice(b, b + m), (c.flat[b:b + m] - box[k][0] + place[k]) / Z) for k, b, m in c.names]; return o
    luv, fuv = uv_of(low), uv_of(fine); nor = lambda v, T: unit(sum(np.stack([np.bincount(T[:, k], np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]])[:, j], len(v)) for j in range(3)], 1) for k in range(3))); fN, lN = nor(x, fine.TW), nor(lx, low.TW)
    def rast(uv, T, attr):
        A = np.zeros((n, n, attr.shape[1]), np.float32); hit = np.zeros((n, n), bool); P = uv * n
        for t in T:
            q = P[t]; d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
            if abs(d) < 1e-9: continue
            x0, y0 = np.maximum(np.floor(q.min(0) - 1).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0) + 1).astype(int), n - 1); X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); u = ((X - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (Y - q[0, 1])) / d; w = ((q[1, 0] - q[0, 0]) * (Y - q[0, 1]) - (X - q[0, 0]) * (q[1, 1] - q[0, 1])) / d; m = (u >= -.01) & (w >= -.01) & (u + w <= 1.01); a = attr[t]; A[y0:y1 + 1, x0:x1 + 1][m] = (a[0] * (1 - u - w)[..., None] + a[1] * u[..., None] + a[2] * w[..., None])[m]; hit[y0:y1 + 1, x0:x1 + 1] |= m
        return A, hit
    BV = tree(x, fine.TW); rng = np.random.default_rng(1); dirs = unit(rng.normal(size=(20, 3))); ao = np.ones(len(x))
    for i in range(len(x)): o = Vector(x[i] + fN[i] * .002); ao[i] = 1 - sum(0 if r[0] is None else 1 - r[3] / .05 for r in (BV.ray_cast(o, Vector(q), .05) for q in dirs + fN[i] * 1.05)) / 20
    A, hit = rast(fuv, fine.T, np.concatenate([fN, ao[:, None]], 1)[fine.W]); tr = low.TW; e1, e2 = lx[tr[:, 1]] - lx[tr[:, 0]], lx[tr[:, 2]] - lx[tr[:, 0]]; d1, d2 = luv[low.T[:, 1]] - luv[low.T[:, 0]], luv[low.T[:, 2]] - luv[low.T[:, 0]]; r = (d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1])[:, None]; tu, tv = unit((e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / r), unit((e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / r); TU, TV = np.zeros((len(luv), 3)), np.zeros((len(luv), 3))
    for k in range(3): np.add.at(TU, low.T[:, k], tu); np.add.at(TV, low.T[:, k], tv)
    C, h2 = rast(luv, low.T, np.concatenate([lN[low.W], TU, TV], 1)); nl = unit(C[..., :3]); t_ = unit(C[..., 3:6] - nl * (C[..., 3:6] * nl).sum(-1, keepdims=True)); b_ = unit(C[..., 6:9] - nl * (C[..., 6:9] * nl).sum(-1, keepdims=True) - t_ * (C[..., 6:9] * t_).sum(-1, keepdims=True)); nf = unit(A[..., :3]); ok = hit & h2; NX, NY = np.where(ok, (nf * t_).sum(-1), 0), np.where(ok, (nf * b_).sum(-1), 0)
    Hh = np.zeros((n, n), np.float32); Br = np.where(ok, .30 + .70 * A[..., 3] ** 1.7, 1.); dist = np.full((n, n), 9., np.float32)
    def line(a, b, D, clip=None):
        a, b = a * n, b * n; x0, y0 = np.maximum(np.floor(np.minimum(a, b) - 12).astype(int), 0); x1, y1 = np.minimum(np.ceil(np.maximum(a, b) + 12).astype(int), n - 1)
        if clip: x0, y0, x1, y1 = max(x0, clip[0]), max(y0, clip[1]), min(x1, clip[2]), min(y1, clip[3])
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); d = b - a; l = np.linalg.norm(d) + 1e-9; t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / l / l, 0, 1); s = (slice(y0, y1 + 1), slice(x0, x1 + 1)); D[s] = np.minimum(D[s], np.hypot(X - a[0] - t * d[0], Y - a[1] - t * d[1]) * px)
    e = np.concatenate([low.T[:, [0, 1]], low.T[:, [1, 2]], low.T[:, [2, 0]]]); k, cn = np.unique(np.sort(e, 1), axis=0, return_counts=True)
    for a, b in k[cn == 1]:
        if not (int(a) in low.mute and int(b) in low.mute): line(luv[a], luv[b], dist)
    for name, q in getattr(low, 'lines', ()): q = (np.asarray(q) - box[name][0] + place[name]) / Z; [line(q[i], q[i + 1], dist) for i in range(len(q) - 1)]
    V_, F_, U_, S_, hard, nv = [lx], [low.TW], [luv[low.T]], [np.zeros(len(low.T), int)], [], len(lx); near = np.full((n, n), 9., np.float32)
    for g in grids:
        q = g["g"]; a, b = q.shape[:2]; i = np.arange(a * b).reshape(a, b); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); t = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); U, Vv = np.meshgrid(np.linspace(0, 1, b), np.linspace(0, 1, a)); o = place[g["key"]]; w, h = g["wh"]; uv = (np.stack([U * w, Vv * h], -1).reshape(-1, 2) + o) / Z
        V_.append(q.reshape(-1, 3)); F_.append(t + nv); U_.append(uv[t]); S_.append(np.full(len(t), g.get("slot", 0))); g.get("hard") and hard.append((nv, a * b)); nv += a * b; c = [o / Z, (o + [w, 0]) / Z, (o + [w, h]) / Z, (o + [0, h]) / Z]; cl = (int(c[0][0] * n) - 3, int(c[0][1] * n) - 3, int(c[2][0] * n) + 3, int(c[2][1] * n) + 3); near[max(cl[1], 0):cl[3], max(cl[0], 0):cl[2]] = np.minimum(near[max(cl[1], 0):cl[3], max(cl[0], 0):cl[2]], 1)
        for j in range(4):
            if g.get("edge", (1, 1, 1, 1))[j]: line(c[j], c[(j + 1) % 4], dist, cl)
        if g.get("rib"): x0, y0, x1, y1 = [max(0, z) for z in cl]; X = (np.arange(x0, min(x1, n)) + .5) * px; r = np.cos(2 * np.pi * X / g["rib"]); Hh[y0:y1, x0:x1] += .0007 * r; Br[y0:y1, x0:x1] *= .93 + .07 * r
    for name, y0, y1, pitch in ribs:   # a ribbed band within a piece (heights in the pattern)
        lo, hi = box[name]; o = place[name]; a, b = [int(np.clip((q - lo[1] + o[1]) / Z * n, 0, n)) for q in (y0, y1)]; xa, xb = int(o[0] / Z * n), int((o[0] + hi[0] - lo[0]) / Z * n) + 1; X = (np.arange(xa, min(xb, n)) + .5) * px; r = np.cos(2 * np.pi * X / pitch); Hh[a:b, xa:xb] += .0007 * r; Br[a:b, xa:xb] *= .92 + .08 * r
        for y in (b if y1 < hi[1] - .01 else a,): line(np.array([xa, y]) / n, np.array([xb, y]) / n, dist)
    Br = Br * (1 - .17 * seam * np.exp(-(dist / .0013) ** 2)) * (1 - .07 * seam * np.exp(-((dist - .0052) / .0008) ** 2)); Hh += seam * (-.00045 * np.exp(-(dist / .0016) ** 2) - .00035 * np.exp(-((dist - .0052) / .0009) ** 2))
    gx, gy = (np.roll(Hh, -1, 1) - np.roll(Hh, 1, 1)) / (2 * px), (np.roll(Hh, -1, 0) - np.roll(Hh, 1, 0)) / (2 * px); X, Y = np.clip(NX * folds - gx, -.93, .93) / 1.5, np.clip(NY * folds - gy, -.93, .93) / 1.5
    def spread(a, m, it=10):
        m = m.copy()
        for _ in range(it):
            s, c = np.zeros_like(a), np.zeros(m.shape, np.float32)
            for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)): s += np.roll(a * m, d, ax); c += np.roll(m, d, ax)
            g = (~m) & (c > 0); a = np.where(g, s / np.maximum(c, 1), a); m |= g
        return a
    med = np.median(Br[ok]); have = ok | (near < 9); X, Y, Br = [spread(q.astype(np.float32), have) for q in (X, Y, Br)]; nz = np.sqrt(np.maximum(.05, 1 - X * X - Y * Y)); img = np.clip(Br / med, .3, 1.25) / 1.25; T = np.concatenate(F_)
    np.savez_compressed(dst, v=np.concatenate(V_).astype(np.float32), T=T.astype(np.int32), uv=np.concatenate(U_).astype(np.float32), slot=np.concatenate(S_).astype(np.uint8), net=len(lx), stiff=np.array(hard, int).reshape(-1, 2), br=(img * 255).astype(np.uint8), nm=(np.stack([.5 + X / 2, .5 + Y / 2, .5 + nz / 2], 2) * 255).round().astype(np.uint8)); print("piece", os.path.basename(dst), "points", nv, "triangles", len(T), "picture %.2f m" % Z)
