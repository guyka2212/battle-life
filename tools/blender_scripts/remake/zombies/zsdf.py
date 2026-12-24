# md remake: small signed-distance modelling kit (numpy + Blender's bundled OpenVDB). Metres. A field is f(P)->distance,
# P = (N,3) float32 points, negative inside. Parts are meshed on a sparse grid, so millimetre detail stays affordable.
import numpy as np, openvdb, math
F = np.float32
def V(*a): return np.array(a, dtype=F)
def nrm(v): v = np.asarray(v, dtype=F); return v / np.linalg.norm(v)

def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25
def smax(a, b, k): return -smin(-a, -b, k)
def cmax(a, b, r):  # chamfered intersection: machined edge
    return np.maximum(np.maximum(a, b), (a + b + r) * 0.70710678)
def cmin(a, b, r): return -cmax(-a, -b, r)
def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def frame(ax, front):
    ax = nrm(ax); f = np.asarray(front, dtype=F); f = nrm(f - ax * f.dot(ax)); return ax, f, np.cross(ax, f)

def curve(xs, ys, s):
    """smooth (monotone cubic) interpolation of control values"""
    xs = np.asarray(xs, float); ys = np.asarray(ys, float)
    h = np.diff(xs); d = np.diff(ys) / h; m = np.zeros(len(xs)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    s = np.clip(s, xs[0], xs[-1]); i = np.clip(np.searchsorted(xs, s) - 1, 0, len(xs) - 2)
    t = (s - xs[i]) / h[i]; t2, t3 = t * t, t * t * t
    return ((2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h[i] * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h[i] * m[i + 1]).astype(F)

class Loft:
    """superelliptic tube along a->b. ts in metres from a; ra = radius along `side`, rb along `front`; ca/cb centre shift."""
    def __init__(self, a, b, front, ts, ra, rb, cb=None, ca=None, n=2.0, cap=0.02):
        self.a = np.asarray(a, F); self.ax, self.f, self.s = frame(np.asarray(b, F) - self.a, front)
        z = [0] * len(ts); self.ts, self.ra, self.rb, self.cb, self.ca = ts, ra, rb, cb or z, ca or z; self.n, self.cap = n, cap
    def local(self, P):
        q = P - self.a; return q @ self.ax, q @ self.s, q @ self.f
    def __call__(self, P):
        t, x, y = self.local(P)
        x = x - curve(self.ts, self.ca, t); y = y - curve(self.ts, self.cb, t)
        ra, rb = curve(self.ts, self.ra, t), curve(self.ts, self.rb, t)
        k = (np.abs(x / ra) ** self.n + np.abs(y / rb) ** self.n) ** (1 / self.n)
        r = np.sqrt(x * x + y * y); d = np.where(k > 1e-3, r * (1 - 1 / np.maximum(k, 1e-3)), -np.minimum(ra, rb))
        return smax(d, np.maximum(self.ts[0] - t, t - self.ts[-1]), self.cap)
    def uv(self, P, R, side=1.0, centre=0.0):
        """unwrapped coords: u = angle*R (0 = front, + = toward side*s), v = metres along the axis"""
        t, x, y = self.local(P)
        x = x - curve(self.ts, self.ca, t); y = y - curve(self.ts, self.cb, t)
        a = np.arctan2(x * side, y) - centre; a = (a + np.pi) % (2 * np.pi) - np.pi
        return a * R, t

def ellipsoid(c, r):
    c, r = np.asarray(c, F), np.asarray(r, F)
    def f(P):
        q = P - c; k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-4)
    return f
def capsule(P, a, b, ra, rb):
    a, b = np.asarray(a, F), np.asarray(b, F); ab = b - a; t = np.clip((P - a) @ ab / ab.dot(ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1) - (ra + (rb - ra) * t)
def cyl(P, c, ax, r, h, ch=0.0015):
    q = P - np.asarray(c, F); ax = nrm(ax); t = q @ ax; rad = np.linalg.norm(q - t[:, None] * ax, axis=1)
    return cmax(rad - r, np.abs(t) - h / 2, ch)
def box(P, c, X, Y, Z, s, ch=0.004):
    q = P - np.asarray(c, F); a = np.abs(q @ nrm(X)) - s[0] / 2; b = np.abs(q @ nrm(Y)) - s[1] / 2; d = np.abs(q @ nrm(Z)) - s[2] / 2
    return cmax(cmax(a, b, ch), d, ch)
def plane(P, n, d): return P @ nrm(n) - d

def poly(pts, u, v):
    """signed distance to a closed 2D polygon"""
    p = np.asarray(pts, F); d = np.full(len(u), 1e9, F); s = np.ones(len(u), F); j = len(p) - 1
    for i in range(len(p)):
        ex, ey = p[j] - p[i]; wx, wy = u - p[i, 0], v - p[i, 1]
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1); d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
        c1, c2, c3 = v >= p[i, 1], v < p[j, 1], ex * wy > ey * wx
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s); j = i
    return s * np.sqrt(d)
def line(pts, u, v):
    """distance to an open 2D polyline"""
    p = np.asarray(pts, F); d = np.full(len(u), 1e9, F)
    for a, b in zip(p[:-1], p[1:]):
        e = b - a; t = np.clip(((u - a[0]) * e[0] + (v - a[1]) * e[1]) / e.dot(e), 0, 1)
        d = np.minimum(d, (u - a[0] - e[0] * t) ** 2 + (v - a[1] - e[1] * t) ** 2)
    return np.sqrt(d)

def plate(b, clip, lo, hi, ch=0.003):
    """armour shell between offsets lo..hi of base distance b, cut by the outline `clip`, chamfered outer edge"""
    return np.maximum(cmax(b - hi, clip, ch), lo - b)
FINE = True   # False while meshing: hair lines and screws live in the maps only
def groove(f, b, g, hi, w=0.0016, dep=0.0016):
    """cut a panel line: g = distance to the line, hi = local surface offset"""
    if not FINE and w < .0021: return f
    return np.maximum(f, -np.maximum(g - w / 2, (hi - dep) - b))
def bolts(f, b, u, v, pts, hi, r=0.0042):
    if not FINE: return f
    for x, y in pts:
        d = np.hypot(u - x, v - y)
        f = np.maximum(f, -np.maximum(d - r, (hi - 0.0016) - b))                       # counterbore
        hx = np.maximum(np.abs(u - x) * 0.866 + np.abs(v - y) * 0.5, np.abs(v - y))
        f = np.minimum(f, np.maximum(np.maximum(d - r * 0.72, b - (hi - 0.0002)), (hi - 0.004) - b))
        f = np.maximum(f, -np.maximum(hx - r * 0.36, (hi - 0.0016) - b))              # hex socket
    return f

_L = np.random.default_rng(11).random((32, 32, 32)).astype(F) * 2 - 1
def noise(P, s, seed=0):
    q = P * s + seed * 7.31; i = np.floor(q).astype(np.int32); t = (q - i).astype(F); t = t * t * (3 - 2 * t); i &= 31; j = (i + 1) & 31
    x0, y0, z0, x1, y1, z1 = i[:, 0], i[:, 1], i[:, 2], j[:, 0], j[:, 1], j[:, 2]; a, b, c = t[:, 0], t[:, 1], t[:, 2]
    def lx(y, z): return _L[x0, y, z] * (1 - a) + _L[x1, y, z] * a
    return (lx(y0, z0) * (1 - b) + lx(y1, z0) * b) * (1 - c) + (lx(y0, z1) * (1 - b) + lx(y1, z1) * b) * c
def fbm(P, s, o=3, seed=0): return sum(noise(P, s * 2 ** k, seed + k) / 2 ** k for k in range(o)) / (2 - 0.5 ** (o - 1))

def mesh(f, lo, hi, h, B=12, lip=1.9):
    """sparse evaluation: only blocks near the surface are sampled; returns verts, quads (outward)"""
    lo = np.asarray(lo, float) - 2 * h; n = np.ceil((np.asarray(hi, float) + 2 * h - lo) / h / B).astype(int)
    c = np.stack(np.meshgrid(*[(np.arange(k) + 0.5) * B * h for k in n], indexing='ij'), -1).reshape(-1, 3) + lo
    dc = np.concatenate([f(x.astype(F)) for x in np.array_split(c, max(1, len(c) // 400000 + 1))])
    R = B * h * 0.8660254; act = np.abs(dc) < R * lip
    arr = np.full(tuple(n * B), 0, F); bg = np.where(dc < 0, -3 * h, 3 * h).astype(F)
    arr = np.repeat(np.repeat(np.repeat(bg.reshape(n), B, 0), B, 1), B, 2)
    ids = np.argwhere(act.reshape(n)); off = np.stack(np.meshgrid(*[np.arange(B)] * 3, indexing='ij'), -1).reshape(-1, 3)
    for ch in np.array_split(ids, max(1, len(ids) * B ** 3 // 1500000 + 1)):
        idx = (ch[:, None, :] * B + off[None]).reshape(-1, 3)
        arr[idx[:, 0], idx[:, 1], idx[:, 2]] = np.clip(f((idx * h + lo).astype(F)), -3 * h, 3 * h)
    g = openvdb.FloatGrid(3 * h); g.copyFromArray(arr); g.gridClass = openvdb.GridClass.LEVEL_SET
    v, q = g.convertToQuads(0.0); v = v * h + lo
    return v.astype(F), q[:, ::-1].astype(np.int32)
