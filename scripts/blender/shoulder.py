# The arms of the model stand away from the body; here nearly everybody lets them hang. Which bone moves which skin round the shoulder is
# therefore solved anew: over a few poses the skin should lie where a smooth, full shoulder has it.  Run by build_people.py (needs M, B, W, BONES).
lerp = lambda a, b, t: a + (b - a) * t
def _rot(a, b):   # the shortest turn from a to b
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def _rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
_sk = np.array([list(f) for f in skin_faces if len(f) == 4]); _se = np.unique(np.sort(np.concatenate([_sk[:, [0, 1]], _sk[:, [1, 2]], _sk[:, [2, 3]], _sk[:, [3, 0]]]), 1), axis=0); _dg = np.maximum(np.bincount(_se.ravel(), minlength=NV), 1)
def _avg(x): return np.stack([np.bincount(_se[:, 0], x[_se[:, 1], k], NV) + np.bincount(_se[:, 1], x[_se[:, 0], k], NV) for k in range(x.shape[1])], 1) / _dg[:, None]
def _calm(x, n):
    for _ in range(n): x = x + (_avg(x) - x) * .5 * (_dg > 1)[:, None]
    return x
def _frames(x):
    n = np.zeros_like(x); a = np.cross(x[_sk[:, 2]] - x[_sk[:, 0]], x[_sk[:, 3]] - x[_sk[:, 1]]); [np.add.at(n, _sk[:, k], a) for k in range(4)]; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    t = np.zeros_like(x); np.add.at(t, _se[:, 0], x[_se[:, 1]] - x[_se[:, 0]]) if 0 else None; first = np.zeros(NV, int); first[_se[:, 1]] = _se[:, 0]; first[_se[:, 0]] = _se[:, 1]; t = x[first] - x; t -= n * (t * n).sum(1)[:, None]; t /= np.linalg.norm(t, axis=1)[:, None] + 1e-12; return np.stack([t, n, np.cross(t, n)], 2)
#        collar bone, where the upper arm points (x out, y up, z front), weight
_POSES = [(-.06, (.07, -1, .05), 2.), (-.05, (.12, -1, .55), 1.), (-.04, (.45, -1, .35), .7), (.10, (.25, -.35, 1), .5), (.28, (1, .05, .15), .4)]
_shifted = 0
for S_, sg in (("L", 1), ("R", -1)):
    ids = [BONES.index("chest"), BONES.index("clav" + S_), BONES.index("arm" + S_)]; s_ = "l-" if sg > 0 else "r-"; region = np.zeros(NV)
    for s in "mf": d = np.linalg.norm(M[s] - B.joint(M[s], s_ + "shoulder"), axis=1); region = np.maximum(region, np.clip((.155 - d) / .05, 0, 1))
    region *= (_dg > 1); w0 = W[:, ids].copy(); tot = w0.sum(1); pick = np.where((region > 0) & (tot > .2))[0]; A = np.zeros((len(pick), 3, 3)); b = np.zeros((len(pick), 3)); rest = W.copy(); rest[:, ids] = 0
    for s in "mf":
        x = M[s]; jc, ja, je = (B.joint(x, s_ + n) for n in ("clavicle", "shoulder", "elbow")); F0 = _frames(_calm(x, 14)); D0 = np.einsum("nji,nj->ni", F0, x - _calm(x, 14))
        for up, to, wg in _POSES:
            Rc = _rz(sg * up); Ra = _rot(Rc @ (je - ja), np.array([sg * to[0], to[1], to[2]])) @ Rc; pc = lambda q: (q - jc) @ Rc.T + jc; T = np.stack([x, pc(x), (x - ja) @ Ra.T + pc(ja)], 1)
            low = [BONES.index(n + S_) for n in ("fore", "twist", "hand")]; q = (T * w0[:, :, None]).sum(1) + T[:, 2] * W[:, low].sum(1)[:, None]; q += x * (1 - tot - W[:, low].sum(1))[:, None]
            c = _calm(q, 14); want = c + np.einsum("nij,nj->ni", _frames(c), D0); want = lerp(q, want, region[:, None]); t = want[pick] - (q[pick] - (T[pick] * w0[pick][:, :, None]).sum(1)); P_ = T[pick]; A += wg * np.einsum("nik,njk->nij", P_, P_); b += wg * np.einsum("nik,nk->ni", P_, t)
    # least squares on the simplex: the parts of the three bones, never negative, together as much as before
    reg = 2e-4; A += reg * np.eye(3); b += reg * w0[pick]; w = w0[pick].copy(); L = np.linalg.eigvalsh(A)[:, -1][:, None]; z = w.copy(); tk = 1.
    for _ in range(1500):
        y = z - (np.einsum("nij,nj->ni", A, z) - b) / L; u = -np.sort(-y, 1); cs = np.cumsum(u, 1) - tot[pick][:, None]; k = (u - cs / np.arange(1, 4) > 0).sum(1); th = cs[np.arange(len(y)), k - 1] / k; new = np.maximum(y - th[:, None], 0); tn = (1 + math.sqrt(1 + 4 * tk * tk)) / 2; z = new + (w - new) * -((tk - 1) / tn); w, tk = new, tn
    out = w0.copy(); out[pick] = w; q = out
    for _ in range(4): q = lerp(q, _avg(q), .5 * (region > 0)[:, None])
    q *= (tot / np.maximum(q.sum(1), 1e-9))[:, None]; W[:, ids] = lerp(w0, q, np.clip(region * 1.5, 0, 1)[:, None]); _shifted += np.abs(W[:, ids] - w0).sum()
print("shoulders solved", round(float(_shifted), 1))
