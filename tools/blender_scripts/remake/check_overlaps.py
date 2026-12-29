"""Finds surfaces that flicker (z-fight) in the buildings, the way the game puts them together.

Run (headless; nothing in the project is changed):
  blender -b --factory-startup -P tools/blender_scripts/remake/check_overlaps.py -- [options]
    --selftest             only check the checker: a clean building must pass, planted faults must be caught
    --site NAME[,NAME]     zA zB zC zD (Zombies), bA bB (Battle for Life, seed 42),
                           two wide tower (ready-made models), stage (platform and ramp, md's model if --art has it). Default: all
    --art DIR              folder with Walls/ Buildings/ Ground/ Cover/ (default: the shipped art). A file missing
                           there is taken from the shipped art, so new pieces can be tried one at a time
    --lod 0|1|2            detail level to test (default 0)
    --fbx FILE             test one FBX on its own instead of the sites
    --json FILE            write every finding
Two surfaces are reported when they belong to different closed parts, face the same way, lie within 20 mm and
overlap, and the spot can be seen by a player: from the ground outside, from inside, or from the roof (blink).
Faces of back-to-back parts are ignored because materials are single-sided.
Bins: 0-1 mm flickers at any distance; 1-5 mm is too close; 5-20 mm is only a warning.
Exit code 0 = no visible overlap up to 5 mm bigger than 5 cm2 per place. 1 = at least one. 2 = the check itself failed.
Placement rules mirror EnvironmentDresser.cs and GrayboxArena.cs: if gp changes those, change modular() here too."""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SHIPPED = os.path.join(ROOT, "Assets", "_BattleLife", "Art", "Models", "Environment")
FAR, NEAR, FIGHT, MIN_AREA = 0.0205, 0.0051, 0.0011, 5e-4       # metres, m2
STOREY = 3.5


# ------------------------------------------------------------ .NET System.Random and the game's layout rules
class NetRandom:
    def __init__(s, seed):
        M = 2147483647
        sub = M if seed == -2147483648 else abs(seed)
        mj = 161803398 - sub; a = [0] * 56; a[55] = mj; mk = 1; ii = 0
        for i in range(1, 55):
            ii = (21 * i) % 55; a[ii] = mk; mk = mj - mk
            if mk < 0: mk += M
            mj = a[ii]
        for _ in range(4):
            for i in range(1, 56):
                n = i + 30
                if n >= 55: n -= 55
                a[i] -= a[1 + n]
                a[i] = (a[i] + 2**31) % 2**32 - 2**31
                if a[i] < 0: a[i] += M
        s.a, s.i, s.j = a, 0, 21

    def sample(s):
        M = 2147483647
        s.i = s.i + 1 if s.i + 1 < 56 else 1; s.j = s.j + 1 if s.j + 1 < 56 else 1
        r = s.a[s.i] - s.a[s.j]
        if r == M: r -= 1
        if r < 0: r += M
        s.a[s.i] = r
        return r

    def double(s): return s.sample() * (1.0 / 2147483647)
    def next(s, lo, hi=None):
        if hi is None: lo, hi = 0, lo
        return int(s.double() * (hi - lo)) + lo


def i32(v): return (v + 2**31) % 2**32 - 2**31
def seed_for(p, salt):
    h = 17
    for c in p: h = i32(h * 31 + round(c * 10))
    return i32(h * 31 + salt)
def snap(v): return max(4.0, math.floor(v / 2 + 1e-4) * 2.0)
def storeys(h): return max(1, round(h / STOREY))
def split_wall(L):
    u = max(1, round(L / 2)); f = u // 2; out = [4.0] * f
    if u % 2: out.insert(f // 2, 2.0)
    return out


def modular(center, size, door):
    """-> [(piece, unity position, yaw)], [(name, centre, size, euler x)] exactly as EnvironmentDresser.ModularBuilding"""
    rng = NetRandom(seed_for(center, 11)); sx, sz, n = snap(size[0]), snap(size[2]), storeys(size[1])
    P = []; c = np.array(center, float)
    for side, (nrm, yaw) in enumerate((((0, 0, 1), 0), ((0, 0, -1), 180), ((1, 0, 0), 90), ((-1, 0, 0), 270))):
        ax = np.array((1, 0, 0) if side < 2 else (0, 0, 1), float); L = sx if side < 2 else sz
        line = c + np.array(nrm) * ((sz if side < 2 else sx) / 2); pcs = split_wall(L)
        di = len(pcs) // 2 if side == door else -1
        for s in range(n):
            x = -L / 2
            for i, w in enumerate(pcs):
                if s == 0 and i == di: k = "WallDoor"
                else:
                    r = rng.double()
                    k = ("Wall" if r < .5 else "WallWindow" if r < .88 else "WallDamaged") if s == 0 else \
                        ("WallWindow" if r < .45 else "Wall" if r < .9 else "WallDamaged")
                P.append(("SM_Env_%s_%dm" % (k, w), line + ax * (x + w / 2) + np.array((0, s * STOREY, 0)), yaw)); x += w
    for s in range(n):
        for cx in (-1, 1):
            for cz in (-1, 1): P.append(("SM_Env_Wall_CornerPillar", c + np.array((cx * sx / 2, s * STOREY, cz * sz / 2)), 0))
    h = n * STOREY
    return P, [("Roof", c + np.array((0, h + .15, 0)), (sx + .5, .3, sz + .5), 0)], (sx, h, sz)


ZB = dict(zA=((-20, 0, 15), (14, 7, 12), 0), zB=((20, 0, 18), (12, 10, 14), 1), zC=((18, 0, -20), (16, 6, 10), 2),
          zD=((-22, 0, -18), (10, 6, 10), 3))
READY = dict(two=("SM_Env_Outpost_TwoStory", (-35, 0, -2), 90, (8.4, 7.2, 8.4)),
             wide=("SM_Env_Outpost_Wide", (34.5, 0, 0), 270, (8.4, 3.8, 12.4)), tower=("SM_Env_WatchTower", None, 0, None))


def battle(seed=42):
    r = NetRandom(seed); out = []
    for tx, tz in ((-85, 75), (80, 85), (0, 0), (-90, -80), (85, -85), (0, 110), (0, -110)):
        for i in range(4):
            c = (tx + (-10 if i % 2 == 0 else 10) + r.next(-3, 4), 0, tz + (-10 if i < 2 else 10) + r.next(-3, 4))
            out.append((c, (r.next(8, 15), r.next(5, 11), r.next(8, 14)), r.next(0, 4)))
    return out


def tiles_zombies(lo, hi):
    foot = [(c, (snap(s[0]), snap(s[2]))) for c, s, d in ZB.values()] + [(r[1], (r[3][0], r[3][2])) for r in READY.values() if r[1]]
    out = []
    for i in range(23):
        for j in range(23):
            x, z = -44 + 4 * i, -44 + 4 * j
            if x < lo[0] - 4 or x > hi[0] + 4 or z < lo[1] - 4 or z > hi[1] + 4: continue
            if any(abs(x - c[0]) <= f[0] / 2 - .5 and abs(z - c[2]) <= f[1] / 2 - .5 for c, f in foot): k = "SM_Env_FloorPlate_4x4"
            elif abs(x) <= 6 and abs(z + 6) <= 2: k = "SM_Env_FloorPlate_4x4_Hazard"
            elif (abs(x) <= 14 and -16 <= z <= 6) or abs(x) <= 6 or -10 <= z <= 2: k = "SM_Env_Ground_Concrete_4x4"
            else: k = "SM_Env_Ground_DirtGravel_4x4"          # the game mixes in GrassDirt by noise; same shape rules
            out.append((k, np.array((x, 0, z), float), 0))
    return out


# ------------------------------------------------------------ geometry
class Soup:
    """triangles with a part number (closed piece of mesh), an owner object and a material name"""
    def __init__(s): s.T, s.isl, s.own, s.mat, s.names, s.mats, s.k = [], [], [], [], [], [], 0
    def add(s, name, tri, isl, mat):
        """tri (n,3,3) in Blender world space, isl (n,), mat list of names"""
        s.T.append(tri); s.isl.append(isl + s.k); s.k += int(isl.max()) + 1; s.own.append(np.full(len(tri), len(s.names))); s.names.append(name)
        ids = []
        for m in mat:
            if m not in s.mats: s.mats.append(m)
            ids.append(s.mats.index(m))
        s.mat.append(np.array(ids))
    def box(s, name, c, size, rx=0., mat="Box"):
        """Unity centre and size, tilt about Unity x"""
        a, b, d = np.array(size) / 2; q = np.array([(x, y, z) for x in (-a, a) for y in (-b, b) for z in (-d, d)]); t = math.radians(rx)
        q = np.stack([q[:, 0], q[:, 1] * math.cos(t) - q[:, 2] * math.sin(t), q[:, 1] * math.sin(t) + q[:, 2] * math.cos(t)], 1) + np.array(c)
        v = np.stack([-q[:, 0], -q[:, 2], q[:, 1]], 1); F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; T = []; m = v.mean(0)
        for f in F:
            p = v[list(f)]
            if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), p.mean(0) - m) < 0: p = p[::-1]
            T += [p[[0, 1, 2]], p[[0, 2, 3]]]
        s.add(name, np.array(T), np.zeros(12, int), [mat] * 12)
    def done(s):
        s.T = np.concatenate(s.T).astype(float); s.isl = np.concatenate(s.isl); s.own = np.concatenate(s.own); s.mat = np.concatenate(s.mat)
        n = np.cross(s.T[:, 1] - s.T[:, 0], s.T[:, 2] - s.T[:, 0]); l = np.linalg.norm(n, axis=1); k = l > 1e-9
        s.T, s.isl, s.own, s.mat = s.T[k], s.isl[k], s.own[k], s.mat[k]; s.N = n[k] / l[k][:, None]
        return s


_cache = {}
def piece(name, art, lod, path=None):
    key = (name, art, lod)
    if key in _cache: return _cache[key]
    if path is None:
        for base in (art, SHIPPED):
            for sub in ("Walls", "Buildings", "Ground", "Cover", "."):
                p = os.path.join(base, sub, name + ".fbx")
                if path is None and os.path.exists(p): path = p
    if path is None: raise FileNotFoundError(name + ".fbx")
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=path); new = [o for o in bpy.data.objects if o not in before]
    ms = [o for o in new if o.type == 'MESH']; pick = [o for o in ms if o.name.split(".")[0].endswith("_LOD%d" % lod)] or [o for o in ms if "_LOD" not in o.name] or ms[:1]
    tr, isl, mat = [], [], []; k = 0
    for o in pick:
        me = o.data; me.calc_loop_triangles(); M = np.array(o.matrix_world); v = np.array([x.co for x in me.vertices]) @ M[:3, :3].T + M[:3, 3]
        par = list(range(len(v)))
        def f(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for p in me.polygons:
            a = f(p.vertices[0])
            for b in p.vertices[1:]: par[f(b)] = a
        lab = {}
        for t in me.loop_triangles:
            tr.append(v[list(t.vertices)]); isl.append(k + lab.setdefault(f(t.vertices[0]), len(lab))); m = me.materials[t.material_index] if me.materials else None; mat.append(m.name.split(".")[0] if m else "-")
        k += len(lab)
    for o in new: bpy.data.objects.remove(o)
    _cache[key] = (np.array(tr), np.array(isl), mat)
    return _cache[key]


def put(S, name, pos, yaw, art, lod):
    """Unity pose -> Blender world. Unity (x,y,z) = Blender (-x, z, -y), so yaw turns the other way about z."""
    T, isl, mat = piece(name, art, lod); a = -math.radians(yaw); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    S.add(name.replace("SM_Env_", ""), T @ R.T + np.array((-pos[0], -pos[2], pos[1])), isl, mat)


def clip(a, b):
    """area and centre of the overlap of two 2D triangles, both counter-clockwise"""
    out = [tuple(p) for p in a]
    for i in range(3):
        p, q = b[i], b[(i + 1) % 3]; ex, ey = q[0] - p[0], q[1] - p[1]; src, out = out, []
        if not src: return 0, None
        for j in range(len(src)):
            c, d = src[j], src[(j + 1) % len(src)]
            sc = ex * (c[1] - p[1]) - ey * (c[0] - p[0]); sd = ex * (d[1] - p[1]) - ey * (d[0] - p[0])
            if sc >= 0: out.append(c)
            if (sc >= 0) != (sd >= 0): t = sc / (sc - sd); out.append((c[0] + t * (d[0] - c[0]), c[1] + t * (d[1] - c[1])))
    if len(out) < 3: return 0, None
    x = np.array(out); y = np.roll(x, -1, 0); cr = x[:, 0] * y[:, 1] - y[:, 0] * x[:, 1]; A = cr.sum() / 2
    return (A, x.mean(0)) if A > 1e-9 else (0, None)


def pairs(S, tol=FAR):
    """every overlap of same-facing triangles of different parts: (i, j, area, gap, centre on the outer one)"""
    lo, hi = S.T.min(1), S.T.max(1); key = np.round(S.N, 3) + 0.; U, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); out = []
    order = np.argsort(inv); start = np.searchsorted(inv[order], np.arange(len(U) + 1))
    for u in range(len(U)):
        A = order[start[u]:start[u + 1]]; n = U[u] / np.linalg.norm(U[u]); near = np.where(S.N @ n > .9997)[0]
        if len(near) < 2: continue
        cen = S.T[near].mean(1) @ n; o = np.argsort(cen); near, cen = near[o], cen[o]
        ax = np.cross(n, (0, 0, 1.) if abs(n[2]) < .9 else (1., 0, 0)); ax /= np.linalg.norm(ax); ay = np.cross(n, ax); F = np.stack([ax, ay], 1)
        for i in A:
            di = S.T[i].mean(0) @ n; w_ = tol + .03; a, b = np.searchsorted(cen, (di - w_, di + w_)); C = near[a:b]
            C = C[(C > i) | (inv[C] != u)]; C = C[(S.isl[C] != S.isl[i])]
            C = C[((lo[C] < hi[i] + tol) & (hi[C] > lo[i] - tol)).all(1)]
            for j in C:
                if inv[j] != u and j < i: continue
                ar, c = clip(S.T[i] @ F, S.T[j] @ F)
                if ar < 1e-6: continue
                w = F @ c
                p = w + n * ((S.T[i, 0] - w) @ S.N[i]) / (n @ S.N[i]); q = w + n * ((S.T[j, 0] - w) @ S.N[j]) / (n @ S.N[j]); g = (p - q) @ n
                if abs(g) <= tol: out.append((i, j, ar, abs(g), p if g > 0 else q))
    return out


def eyes(lo, hi, inside=True):
    c = (lo + hi) / 2; h = (hi - lo) / 2; low, high = [], []
    for k in range(24):
        a = k * math.pi / 12 + .07
        for r in (2., 6., 18.):
            low.append((c[0] + math.cos(a) * (h[0] * 1.2 + r), c[1] + math.sin(a) * (h[1] * 1.2 + r), 1.7))
        high.append((c[0] + math.cos(a) * h[0] * .7, c[1] + math.sin(a) * h[1] * .7, hi[2] + 1.7)); high.append((c[0] + math.cos(a) * (h[0] + 5), c[1] + math.sin(a) * (h[1] + 5), hi[2] + 1.))
    ins = [(c[0] + x * h[0], c[1] + y * h[1], 1.7 + z) for x in (-.7, -.35, 0, .35, .7) for y in (-.7, -.35, 0, .35, .7) for z in ([0, STOREY] if hi[2] > 6 else [0])] if inside else []
    return dict(outside=np.array(low), inside=np.array(ins).reshape(-1, 3), roof=np.array(high))


def analyse(S, focus=None, inside=True):
    """focus = (lo, hi) Blender box the players stand around"""
    if focus is None: focus = (S.T.reshape(-1, 3).min(0), S.T.reshape(-1, 3).max(0))
    E = eyes(np.array(focus[0], float), np.array(focus[1], float), inside)
    V = S.T.reshape(-1, 3); bvh = BVHTree.FromPolygons([tuple(p) for p in V], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(S.T))])
    out = []
    for i, j, ar, g, p in pairs(S):
        n = S.N[i]; q = Vector(p + n * .0015); seen = []
        for k, e in E.items():
            if not len(e): continue
            D = e - np.array(q); L = np.linalg.norm(D, axis=1)
            for t in np.where((D @ n) / L > .08)[0]:
                if bvh.ray_cast(q, Vector(D[t] / L[t]), L[t])[0] is None: seen.append(k); break
        a, b = sorted((i, j), key=lambda t: (S.names[S.own[t]], S.mats[S.mat[t]]))
        out.append(dict(a=S.names[S.own[a]], am=S.mats[S.mat[a]], b=S.names[S.own[b]], bm=S.mats[S.mat[b]], same_object=bool(S.own[a] == S.own[b]), area=float(ar), gap=float(g * 1000),
                        at=[float(v) for v in (-p[0], p[2], -p[1])], n=[float(v) for v in (-n[0], n[2], -n[1])], seen=seen, tri=(int(i), int(j))))
    return out


def places(F, limit):
    """group findings by pair of surfaces and facing; one line per kind"""
    G = {}
    for f in F:
        if not f["seen"]: continue
        lo = 0 if f["gap"] <= FIGHT * 1000 else 1 if f["gap"] <= NEAR * 1000 else 2
        if lo > limit: continue
        d = "up" if f["n"][1] > .7 else "down" if f["n"][1] < -.7 else "side"
        g = G.setdefault((lo, f["a"], f["am"], f["b"], f["bm"], f["same_object"], d), dict(area=0., seen=set(), at=f["at"], big=0, gmin=99, gmax=0, ys=[9e9, -9e9], n=0))
        g["area"] += f["area"]; g["seen"] |= set(f["seen"]); g["n"] += 1; g["gmin"] = min(g["gmin"], f["gap"]); g["gmax"] = max(g["gmax"], f["gap"]); g["ys"] = [min(g["ys"][0], f["at"][1]), max(g["ys"][1], f["at"][1])]
        if f["area"] > g["big"]: g["big"] = f["area"]; g["at"] = f["at"]
    return sorted(((k, g) for k, g in G.items() if g["area"] >= MIN_AREA), key=lambda t: (t[0][0], -t[1]["area"]))


def crossings(S, skip=("Ground_", "FloorPlate", "GroundQuad")):
    """pairs of different objects whose meshes really cut each other, with the size of the shared box"""
    ob = {}
    for o, n in enumerate(S.names):
        t = S.T[S.own == o]
        if len(t): ob[o] = (t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0), t)
    out = {}; tree = {}
    def bt(o):
        if o not in tree: v = ob[o][2].reshape(-1, 3); tree[o] = BVHTree.FromPolygons([tuple(p) for p in v], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(v) // 3)])
        return tree[o]
    K = list(ob)
    for x, a in enumerate(K):
        for b in K[x + 1:]:
            lo, hi = np.maximum(ob[a][0], ob[b][0]), np.minimum(ob[a][1], ob[b][1]); s = hi - lo
            if (s < .004).any(): continue
            if all(S.names[q].startswith(skip) for q in (a, b)): continue
            n = len(bt(a).overlap(bt(b)))
            if n: k = tuple(sorted((S.names[a], S.names[b]))); out.setdefault(k, []).append(([round(float(v), 3) for v in (s[0], s[2], s[1])], [round(float(v), 2) for v in (-(lo + hi)[0] / 2, (lo + hi)[2] / 2, -(lo + hi)[1] / 2)], n))
    return out


# ------------------------------------------------------------ the sites
def site(name, art, lod):
    S = Soup(); foc = None
    if name in ZB or name in ("bA", "bB"):
        c, s, d = ZB[name] if name in ZB else battle()[{"bA": 9, "bB": 0}[name]]
        P, B, (sx, h, sz) = modular(c, s, d)
        for p in P: put(S, p[0], p[1], p[2], art, lod)
        for b in B: S.box(b[0], b[1], b[2], b[3], "RoofConcrete")
        if name in ZB: G = tiles_zombies((c[0] - sx / 2, c[2] - sz / 2), (c[0] + sx / 2, c[2] + sz / 2))
        else:
            t = (0, 0) if name == "bA" else (-85, 75); G = [("SM_Env_Ground_Concrete_4x4", np.array((t[0] - 20 + 4 * i, 0, t[1] - 20 + 4 * j), float), 0) for i in range(11) for j in range(11)]
            G = [g for g in G if abs(g[1][0] - c[0]) < sx / 2 + 4 and abs(g[1][2] - c[2]) < sz / 2 + 4]
        foc = ((-c[0] - sx / 2, -c[2] - sz / 2, 0), (-c[0] + sx / 2, -c[2] + sz / 2, h + .3))
    elif name in READY:
        k, c, yaw, f = READY[name]; put(S, k, c or (0, 0, 0), yaw, art, lod); G = tiles_zombies((c[0] - f[0] / 2 - 2, c[2] - f[2] / 2 - 2), (c[0] + f[0] / 2 + 2, c[2] + f[2] / 2 + 2)) if c else []
    elif name == "stage":
        own = os.path.exists(os.path.join(art, "Buildings", "SM_Env_Platform_Ramp.fbx"))          # md's platform if the art folder has it, else the four plain boxes
        if own: put(S, "SM_Env_Platform_Ramp", (0, 0, 22), 0, art, lod)
        for n, c, s, r in () if own else (("Platform", (0, 4, 22), (10, .6, 8), 0), ("PlatformLegA", (-4.5, 2, 22), (1, 4, 1), 0), ("PlatformLegB", (4.5, 2, 22), (1, 4, 1), 0), ("Ramp", (0, 2, 13.6), (4, .5, 9.5), -25)): S.box(n, c, s, r, "WallSkin")
        G = tiles_zombies((-6, 9), (6, 26)); foc = ((-5, -26, 0), (5, -9, 4.3))
    if foc is None: t = np.concatenate(S.T).reshape(-1, 3); foc = (t.min(0), t.max(0)); foc[0][2] = 0
    for g in G: put(S, g[0], g[1], g[2], art, 0)
    c = (foc[0][0] + foc[1][0]) / 2, (foc[0][1] + foc[1][1]) / 2; S.box("GroundQuad", (-c[0], -.53, -c[1]), (60, 1, 60), 0, "DirtGravel")
    return S.done(), foc


def report(name, F, X=None, out=print):
    P = places(F, 2); bad = [p for p in P if p[0][0] < 2]
    for (b, a, am, c, cm, same, d), g in P:
        out("  %-8s %-7.1f cm2  %-5s %4.1f-%4.1f mm  %s [%s] / %s [%s]%s  y %.2f..%.2f  seen from %s  e.g. (%.2f %.2f %.2f)" % (("FLICKER", "CLOSE", "warn")[b], g["area"] * 1e4, d, g["gmin"], g["gmax"], a, am, c, cm,
            " same piece" if same else "", g["ys"][0], g["ys"][1], "+".join(sorted(g["seen"])), *g["at"]))
    if X:
        for k, v in sorted(X.items()): out("  cuts     %s x %s  %d times, largest shared box %s m at %s" % (k[0], k[1], len(v), *max(v, key=lambda t: np.prod(t[0]))[:2]))
    out("%s: %s (%d kinds of visible overlap up to 5 mm, %.0f cm2)" % (name, "FAIL" if bad else "PASS", len(bad), sum(g["area"] for _, g in bad) * 1e4))
    return not bad


# ------------------------------------------------------------ check the checker
def selftest():
    def room(extra=()):
        S = Soup()     # four walls that meet without sharing a face, a roof with overhang, a floor
        S.box("WallN", (0, 1.75, 3), (6.4, 3.5, .4)); S.box("WallS", (0, 1.75, -3), (6.4, 3.5, .4)); S.box("WallE", (3, 1.75, 0), (.4, 3.5, 5.6)); S.box("WallW", (-3, 1.75, 0), (.4, 3.5, 5.6))
        S.box("Roof", (0, 3.65, 0), (7, .3, 7)); S.box("Floor", (0, -.5, 0), (20, 1, 20))
        for e in extra: S.box(*e)
        return S.done()
    foc = ((-3.2, -3.2, 0), (3.2, 3.2, 3.8)); ok = True
    for what, extra, want, area in (("clean building", (), 0, 0), ("panel in the same plane as a wall", (("Bad", (0, 1.5, 3.1), (1, 1, .2)),), 1, 1.0), ("panel 3 mm proud", (("Bad", (0, 1.5, 3.103), (1, 1, .2)),), 1, 1.0),
                                    ("panel 12 mm proud", (("Bad", (0, 1.5, 3.112), (1, 1, .2)),), 0, 0), ("panel 40 mm proud", (("Bad", (0, 1.5, 3.14), (1, 1, .2)),), 0, 0),
                                    ("same plane but buried in a wall", (("Bad1", (0, 1.5, 3), (.5, .5, .1)), ("Bad2", (.1, 1.5, 3), (.5, .5, .1))), 0, 0), ("second floor slab at the same height", (("Bad", (0, -.1, 0), (4, .2, 4)),), 1, 16.0),
                                    ("wall run through the corner", (("Bad", (3, 1.75, .1), (.4, 3.5, 6.2)),), 1, None), ("tilted twin slab", (("Bad1", (0, 1, 8), (2, .2, 2), 30), ("Bad2", (.5, 1, 8), (2, .2, 2), 30)), 1, None)):
        F = analyse(room(extra), foc); b = [p for p in places(F, 1)]; got = sum(g["area"] for _, g in b); good = bool(b) == bool(want) and (not area or abs(got - area) < .02 * area)
        ok &= good; print("## selftest %-40s expected %-6s got %-6s %.3f m2  %s" % (what, "fail" if want else "pass", "fail" if b else "pass", got, "ok" if good else "WRONG"))
    r = NetRandom(42); g = [r.next(0, 1000) for _ in range(3)]; good = g == [668, 140, 125]; ok &= good; print("## selftest System.Random(42)", g, "ok" if good else "WRONG")
    return ok


def main(argv):
    o = dict(site=None, art=SHIPPED, lod=0, fbx=None, json=None); st = False; i = 0
    while i < len(argv):
        if argv[i] == "--selftest": st = True; i += 1
        elif argv[i][2:] in o and argv[i].startswith("--"): o[argv[i][2:]] = argv[i + 1]; i += 2
        else: print("unknown option " + argv[i]); return 2
    if st: return 0 if selftest() else 2
    ok = True; dump = {}; lod = int(o["lod"])
    if o["fbx"]:
        n = os.path.splitext(os.path.basename(o["fbx"]))[0]; S = Soup(); T, isl, mat = piece(n, "", lod, o["fbx"]); S.add(n, T, isl, mat); S.done(); F = analyse(S); ok = report("## " + n, F); dump[n] = F
    else:
        for n in (o["site"].split(",") if o["site"] else list(ZB) + ["bA", "bB"] + list(READY) + ["stage"]):
            S, foc = site(n, o["art"], lod); F = analyse(S, foc); X = crossings(S); ok &= report("## %s LOD%d" % (n, lod), F, X); dump[n] = dict(faces=F, cuts=[[k, v] for k, v in X.items()])
    if o["json"]: json.dump(dump, open(o["json"], "w"))
    return 0 if ok else 1


if __name__ == "__main__":
    try: code = main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    except Exception:
        import traceback; traceback.print_exc(); code = 2
    sys.stdout.flush(); sys.exit(code)
