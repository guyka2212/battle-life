# md: art_env group 2 - modular sci-fi walls + cover. Matches the SM_Kit_* grid: storey 3.5 m, wall thickness 0.4 m,
# 2 m grid, pivot bottom-centre on the grid line (wall runs along Blender X = Unity -X; faces +-Y).
# Walls: 2 m / 4 m straight, damaged, window, door (1.5 m clear doorway, 2.4 m high), corner pillar, L-corner 2 m.
# Cover: jersey barrier (+ damaged), sandbag line 2 m + 90 deg curve, ruined low concrete walls 2 m / 4 m.
# Each piece: LOD0/LOD1/LOD2 built explicitly (details dropped per LOD) in one FBX; box colliders in EnvColliders.json.
# Textures (HDRP, seamless, 2 m per repeat; sandbag 1 m): SciFiPanel, TrimMetal, ConcreteWall, Sandbag + flat Light/Accent.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_tex.py", encoding="utf-8").read())
exec(open(D + "_bl_env.py", encoding="utf-8").read())
import random as _rnd

_LIB = globals().get("_WALLS_LIB", False)
if not _LIB:
    coll = begin("BL_Env_Walls")
H, T = 3.5, 0.4
N = 1024


def grid2(n, metres):
    xs = (np.arange(n) + 0.5) / n * metres
    return np.meshgrid(xs, xs)


def gen_panel():
    X, Y = grid2(N, 2.0)
    dx = np.abs(((X + 0.5) % 1) - 0.5); dy = np.abs(((Y + 0.5) % 1) - 0.5); d = np.minimum(dx, dy)
    h = -1.0 * sstep(0.012, 0.005, d)
    inner = (dx > 0.06) & (dy > 0.06)
    h -= 0.4 * sstep(0.004, 0.0015, np.abs(d - 0.075)) * inner
    db = np.hypot(dx - 0.035, dy - 0.035)
    h += 0.5 * np.sqrt(np.clip(1 - (db / 0.009) ** 2, 0, 1))
    cell = (np.floor(X) + 2 * np.floor(Y)).astype(int)
    tone = np.array([1.0, 0.94, 1.05, 0.97])[cell]
    v1 = fbm(N, 2.3, 101, lo=1, hi=20); v2 = fbm(N, 1.0, 102, lo=60)
    streak = sstep(0.35, 0.8, fbm(N, 2.2, 103, lo=2, hi=24, aniso=(1, 4)) * 0.5 + 0.5 + 0.3 * v1)
    wear = sstep(0.03, 0.006, d) * sstep(0.0, 0.5, fbm(N, 1.6, 104, lo=8, hi=200))
    scr = sstep(0.95, 0.99, 1 - np.abs(fbm(N, 1.2, 105, lo=20, hi=400, aniso=(1, 10)))) * sstep(0.1, 0.6, v1 + 0.3)
    c = col((0.55, 0.58, 0.62), N) * (tone * (1 + 0.06 * v1 + 0.025 * v2))[..., None]
    c = mix(c, col((0.07, 0.075, 0.085), N), sstep(0.012, 0.004, d))
    c = mix(c, c * np.array([0.8, 0.77, 0.72]), streak * 0.45)
    wr = np.clip(wear + scr, 0, 1)
    c = mix(c, col((0.74, 0.75, 0.76), N), wr)
    return c, h + 0.03 * v2, 0.12 + 0.8 * wr, 0.45 + 0.08 * v1 - 0.25 * streak + 0.2 * wr, 5.0


def gen_trim():
    X, Y = grid2(N, 2.0)
    br = fbm(N, 1.0, 111, lo=30, aniso=(10, 1))
    v1 = fbm(N, 2.3, 112, lo=1, hi=20)
    gy = np.abs(((Y * 4 + 0.5) % 1) - 0.5) / 4
    h = -0.8 * sstep(0.006, 0.002, gy) + 0.05 * br
    scr = sstep(0.95, 0.99, 1 - np.abs(fbm(N, 1.2, 113, lo=20, hi=400, aniso=(12, 1))))
    c = col((0.095, 0.1, 0.11), N) * (1 + 0.1 * br + 0.08 * v1)[..., None]
    c = mix(c, col((0.45, 0.46, 0.47), N), scr * 0.8)
    return c, h, 0.85 + 0.1 * scr, 0.5 + 0.08 * br + 0.1 * scr, 3.0


def gen_concrete():
    X, Y = grid2(N, 2.0)
    v1 = fbm(N, 2.2, 121, lo=1, hi=18); v2 = fbm(N, 1.0, 122, lo=60)
    fy = np.abs(((Y + 0.5) % 1) - 0.5); fx = np.abs(((X + 0.5) % 2) - 1.0) * 0 + np.minimum(X % 2, 2 - X % 2)
    form = np.maximum(sstep(0.006, 0.002, fy), sstep(0.006, 0.002, fx))
    th = np.hypot(np.abs(((X + 0.25) % 0.5) - 0.25) - 0.0, np.abs(((Y + 0.25) % 0.5) - 0.25))
    tie = sstep(0.014, 0.01, np.hypot(np.abs(((X) % 1.0) - 0.5), np.abs(((Y) % 1.0) - 0.5)))
    pits = sstep(0.72, 0.9, fbm(N, 0.8, 123, lo=80) * 0.5 + 0.5)
    chip, _ = stamps(N, 60, 6, 22, 124)
    cr = cracks(N, 125, freq=3.0, width=0.016, density=0.72, detail=False)
    streak = sstep(0.35, 0.8, fbm(N, 2.2, 126, lo=2, hi=24, aniso=(1, 4)) * 0.5 + 0.5 + 0.25 * v1)
    h = 0.12 * v1 + 0.05 * v2 + 0.3 * form - 0.8 * tie - 0.15 * pits - 0.3 * chip - 0.8 * cr
    c = col((0.52, 0.5, 0.47), N) * (1 + 0.12 * v1 + 0.05 * v2)[..., None]
    c = mix(c, c * np.array([0.78, 0.76, 0.72]), streak * 0.45)
    c = mix(c, c * 0.62, tie)
    c = mix(c, col((0.14, 0.13, 0.12), N), cr)
    c = mix(c, c * 0.9, pits * 0.3)
    return c, h, np.zeros((N, N)), 0.28 + 0.06 * v1 - 0.15 * cr, 3.0


def gen_sandbag():
    X, Y = grid2(N, 1.0)
    f = 95.0
    sx, sy = np.sin(np.pi * X * f), np.sin(np.pi * Y * f)
    ox = np.sin(np.pi * X * f / 2) > 0; oy = np.sin(np.pi * Y * f / 2) > 0
    weave = np.where(ox ^ oy, np.abs(sx), np.abs(sy))
    v1 = fbm(N, 2.3, 131, lo=1, hi=16); v2 = fbm(N, 1.0, 132, lo=60)
    dirt = sstep(0.2, 0.75, fbm(N, 2.4, 133, lo=1, hi=10) * 0.5 + 0.5)
    h = 0.4 * weave + 0.25 * v1 + 0.05 * v2
    c = col((0.5, 0.43, 0.3), N) * (0.82 + 0.25 * weave + 0.1 * v1)[..., None]
    c = mix(c, col((0.26, 0.21, 0.15), N), dirt * 0.65)
    return c, h, np.zeros((N, N)), 0.1 + 0.05 * weave, 2.5


M_PANEL = tex_set("Env_SciFiPanel", gen_panel, force=not _LIB)
M_TRIM = tex_set("Env_TrimMetal", gen_trim, force=not _LIB)
M_CONC = tex_set("Env_ConcreteWall", gen_concrete, force=not _LIB)
M_BAGM = tex_set("Env_Sandbag", gen_sandbag, force=not _LIB)
M_LIGHT = mat("M_Env_Light", (0.02, 0.25, 1.0), 0.0, 0.2, emit=(0.03, 0.4, 1.0), strength=6.0)
M_ACC = mat("M_Env_Accent", (0.85, 0.3, 0.03), 0.1, 0.45)
MATS = [M_PANEL, M_TRIM, M_CONC, M_LIGHT, M_ACC, M_BAGM]
PAN, TRM, CON, LGT, ACC, BAG = range(6)


# ------------------------------------------------------------------ helpers
class Sub:
    """collect verts added to an MB so they can be transformed afterwards."""
    def __init__(self, mb):
        self.mb = mb; self.before = set(mb.bm.verts)

    def apply(self, M):
        new = [v for v in self.mb.bm.verts if v not in self.before]
        bmesh.ops.transform(self.mb.bm, matrix=M, verts=new)


def cells(L, op):
    xb = {-L / 2, L / 2}; zb = {0.0, 0.25, H - 0.2, H}
    if op:
        _, w, z0, hh = op
        xb |= {-w / 2, w / 2}; zb |= {z0, z0 + hh}
    xb, zb = sorted(xb), sorted(z for z in zb if 0 <= z <= H)
    out = []
    for i in range(len(xb) - 1):
        for j in range(len(zb) - 1):
            x0, x1, z0_, z1_ = xb[i], xb[i + 1], zb[j], zb[j + 1]
            if z1_ - z0_ < 1e-4:
                continue
            if op and -op[1] / 2 <= (x0 + x1) / 2 <= op[1] / 2 and op[2] <= (z0_ + z1_) / 2 <= op[2] + op[3]:
                continue
            out.append((x0, x1, z0_, z1_))
    return out


def band(z0, z1):
    zc = (z0 + z1) / 2
    if zc < 0.25:
        return TRM, T
    if zc > H - 0.2:
        return TRM, T + 0.02
    return PAN, T - 0.06


def hits_op(x0, x1, z0, z1, op, m=0.08):
    if not op:
        return False
    _, w, oz, oh = op
    return x1 > -w / 2 - m and x0 < w / 2 + m and z1 > oz - m and z0 < oz + oh + m


def wall(mb, L, op=None, lod=0):
    for x0, x1, z0, z1 in cells(L, op):
        mi, t = band(z0, z1)
        mb.box(((x0 + x1) / 2, 0, (z0 + z1) / 2), (x1 - x0, t, z1 - z0), mi, bevel=0.006 if (lod == 0 and mi == TRM) else 0)
    if lod >= 2:
        return
    for sx in (-1, 1):
        mb.box((sx * (L / 2 - 0.06), 0, H / 2), (0.12, T + 0.04, H), TRM, bevel=0.008 if lod == 0 else 0)
        if lod == 0:
            for sy in (-1, 1):
                mb.box((sx * (L / 2 - 0.06), sy * (T / 2 + 0.021), 2.4), (0.05, 0.004, 0.3), ACC)
    bays = int(round(L))
    for i in range(bays):
        bx0 = -L / 2 + i + (0.16 if i == 0 else 0.04); bx1 = -L / 2 + i + 1 - (0.16 if i == bays - 1 else 0.04)
        rects = [(0.33, 1.6), (1.72, H - 0.28)] if lod == 0 else [(0.33, H - 0.28)]
        for sy in (-1, 1):
            yf = sy * (T / 2 - 0.03 + 0.0125)
            for z0, z1 in rects:
                if hits_op(bx0, bx1, z0, z1, op):
                    continue
                mb.box(((bx0 + bx1) / 2, yf, (z0 + z1) / 2), (bx1 - bx0, 0.025, z1 - z0), PAN, bevel=0.006 if lod == 0 else 0)
            if not hits_op(bx0, bx1, 1.645, 1.675, op):
                mb.box(((bx0 + bx1) / 2, sy * (T / 2 - 0.025), 1.66), (bx1 - bx0 - 0.04, 0.012, 0.03), LGT)
    if op:
        kind, w, oz, oh = op
        for sx in (-1, 1):
            mb.box((sx * (w / 2 + 0.05), 0, oz + oh / 2), (0.1, T + 0.04, oh + (0.1 if kind == "window" else 0.05)), TRM,
                   bevel=0.006 if lod == 0 else 0)
        mb.box((0, 0, oz + oh + 0.05), (w + 0.2, T + 0.04, 0.1), TRM, bevel=0.006 if lod == 0 else 0)
        if kind == "window":
            mb.box((0, 0, oz - 0.04), (w + 0.2, T + 0.08, 0.08), TRM, bevel=0.006 if lod == 0 else 0)
        if lod == 0:
            for sy in (-1, 1):
                mb.box((0, sy * (T / 2 + 0.021), oz + oh + 0.05), (w * 0.5, 0.004, 0.025), LGT)


def topline(L, xs, seed, breaches, base_h=H, jag=0.12):
    rr = _rnd.Random(seed)
    hs = []
    for x in xs:
        h = base_h
        for xb_, wb, zmin in breaches:
            k = max(0.0, 1 - abs(x - xb_) / (wb * 1.8))
            if k > 0:
                kk = min(1.0, k * 1.6)
                h = min(h, base_h - (base_h - zmin) * (kk * kk * (3 - 2 * kk)) + rr.uniform(-jag, jag) * min(1.0, k * 3))
        hs.append(max(0.3, min(base_h, h)))
    return hs


def damaged(mb, L, seed, lod):
    rr = _rnd.Random(seed)
    br = [(rr.uniform(-L * 0.12, L * 0.12), 0.6 if L <= 2 else 1.0, 1.6 if L <= 2 else 1.25)]
    if L > 2:
        br.append((-L / 2 + 0.9, 0.3, 3.05))
    npts = (36 if lod == 0 else 18 if lod == 1 else 9)
    xs = [-L / 2 + 0.12 + (L - 0.24) * i / (npts - 1) for i in range(npts)]
    hs = topline(L, xs, seed, br)
    if lod == 2:
        hs = [round(h * 4) / 4 for h in hs]
    pts = [(-L / 2, 0.25), (-L / 2, hs[0])] + list(zip(xs, hs)) + [(L / 2, hs[-1]), (L / 2, 0.25)]
    mb.profile(pts, -(T / 2 - 0.03), T / 2 - 0.03, CON)
    mb.box((0, 0, 0.125), (L, T, 0.25), TRM, bevel=0.006 if lod == 0 else 0)
    hof = lambda x: float(np.interp(x, xs, hs))
    # cap on intact runs
    run = None
    for x, h in list(zip(xs, hs)) + [(L / 2 + 1, 0)]:
        if h >= H - 1e-3 and run is None:
            run = x
        elif h < H - 1e-3 and run is not None:
            x1 = min(x, L / 2)
            if x1 - run > 0.2:
                mb.box(((run + x1) / 2, 0, H - 0.1), (x1 - run, T + 0.02, 0.2), TRM, bevel=0.006 if lod == 0 else 0)
            run = None
    if lod >= 2:
        return xs, hs
    for sx in (-1, 1):
        ph = hof(sx * (L / 2 - 0.12))
        mb.box((sx * (L / 2 - 0.06), 0, ph / 2), (0.12, T + 0.04, ph), TRM, bevel=0.008 if lod == 0 else 0)
    bays = int(round(L))
    for i in range(bays):
        bx0 = -L / 2 + i + (0.16 if i == 0 else 0.04); bx1 = -L / 2 + i + 1 - (0.16 if i == bays - 1 else 0.04)
        top = min(hof(bx0), hof(bx1), hof((bx0 + bx1) / 2))
        for sy in (-1, 1):
            yf = sy * (T / 2 - 0.03 + 0.0125)
            for z0, z1 in ([(0.33, 1.6), (1.72, H - 0.28)] if lod == 0 else [(0.33, H - 0.28)]):
                if z1 < top - 0.05:
                    mb.box(((bx0 + bx1) / 2, yf, (z0 + z1) / 2), (bx1 - bx0, 0.025, z1 - z0), PAN, bevel=0.006 if lod == 0 else 0)
                elif z0 < top - 0.35 and lod == 0:                                       # broken, bent panel
                    zt = top - 0.12
                    rot = Matrix.Rotation(rr.uniform(-0.06, 0.06), 3, 'Y') @ Matrix.Rotation(sy * rr.uniform(0.03, 0.09), 3, 'X')
                    mb.box(((bx0 + bx1) / 2, yf + sy * 0.01, (z0 + zt) / 2), (bx1 - bx0 - 0.08, 0.025, zt - z0), PAN,
                           rot=rot.to_euler())
    if lod == 0:
        for k in range(14):                                                             # exposed rebar
            x = rr.uniform(br[0][0] - br[0][1] * 1.4, br[0][0] + br[0][1] * 1.4)
            x = max(-L / 2 + 0.2, min(L / 2 - 0.2, x))
            hx = hof(x)
            if hx > H - 0.05:
                continue
            ln = rr.uniform(0.15, 0.45)
            rot = Matrix.Rotation(rr.uniform(-0.5, 0.5), 3, 'Y') @ Matrix.Rotation(rr.uniform(-0.3, 0.3), 3, 'X')
            mb.cyl((x, rr.choice((-0.09, 0.09)), hx + ln / 2 - 0.05), 0.008, ln, mi=TRM, seg=5, rot=rot.to_euler())
    nch = 9 if lod == 0 else 4
    for k in range(nch):
        x = br[0][0] + rr.uniform(-1, 1) * br[0][1]
        s = rr.uniform(0.08, 0.24)
        chunk(mb, (x, rr.choice((-1, 1)) * rr.uniform(0.3, 0.75), s * 0.45), (s, s * 0.8, s * 0.6), CON, seed * 31 + k,
              sub=1 if lod == 0 else 0)
    if lod == 0:
        mb.box((br[0][0] + 0.2, -0.55, 0.03), (0.85, 0.6, 0.025), PAN,
               rot=(Matrix.Rotation(0.4, 3, 'Z') @ Matrix.Rotation(0.12, 3, 'X')).to_euler())
    return xs, hs


def pillar(mb, lod, S=0.5):
    mb.box((0, 0, 0.125), (S + 0.04, S + 0.04, 0.25), TRM, bevel=0.006 if lod == 0 else 0)
    mb.box((0, 0, H / 2), (S - 0.06, S - 0.06, H), PAN)
    mb.box((0, 0, H - 0.1), (S + 0.06, S + 0.06, 0.2), TRM, bevel=0.006 if lod == 0 else 0)
    if lod >= 2:
        return
    for a in range(4):
        R = Matrix.Rotation(math.radians(90 * a), 3, 'Z')
        n = R @ Vector((0, -1, 0)); t = R @ Vector((1, 0, 0))
        c = n * (S / 2 - 0.03 + 0.0125)
        mb.box(tuple(c + Vector((0, 0, H / 2))), tuple(Vector((abs(t.x) * (S - 0.16) + abs(n.x) * 0.025,
                                                               abs(t.y) * (S - 0.16) + abs(n.y) * 0.025, H - 0.6))), PAN,
               bevel=0.005 if lod == 0 else 0)
        if lod == 0:
            mb.box(tuple(n * (S / 2 - 0.02) + Vector((0, 0, H / 2))),
                   tuple(Vector((abs(t.x) * 0.03 + abs(n.x) * 0.012, abs(t.y) * 0.03 + abs(n.y) * 0.012, H - 0.9))), LGT)


def jersey(mb, lod, damaged_=False, seed=0):
    prof = [(-0.305, 0), (0.305, 0), (0.305, 0.08), (0.19, 0.33), (0.08, 0.81), (-0.08, 0.81), (-0.19, 0.33), (-0.305, 0.08)]
    x1 = 0.55 if damaged_ else 1.0
    mb.profile(prof, -1.0, x1, CON, bevel=0.012 if lod == 0 else 0)
    if damaged_:
        rr = _rnd.Random(seed)
        # broken end: lower jagged stub
        stub = [(-0.305, 0), (0.305, 0), (0.305, 0.08), (0.24, 0.22), (0.05, 0.36), (-0.12, 0.3), (-0.24, 0.19), (-0.305, 0.08)]
        mb.profile(stub, x1 - 0.01, 0.98, CON, bevel=0.01 if lod == 0 else 0)
        if lod <= 1:
            for k in range(3 if lod == 0 else 1):
                s = rr.uniform(0.12, 0.22)
                chunk(mb, (rr.uniform(1.05, 1.4), rr.uniform(-0.5, 0.5), s * 0.4), (s, s * 0.8, s * 0.6), CON, seed + k,
                      sub=1 if lod == 0 else 0)


def sandbag(mb, c, yaw, lod, seed, size=(0.5, 0.27, 0.14)):
    rr = _rnd.Random(seed)
    tb = bmesh.new()
    bmesh.ops.create_cube(tb, size=2.0)
    if lod < 2:
        bmesh.ops.subdivide_edges(tb, edges=tb.edges[:], cuts=(2 if lod == 0 else 1), use_grid_fill=True)
    a, b, cc = size[0] / 2 * rr.uniform(0.95, 1.05), size[1] / 2, size[2] / 2 * rr.uniform(0.9, 1.1)
    R = Matrix.Rotation(yaw + rr.uniform(-0.06, 0.06), 3, 'Z')
    vmap = {}
    for v in tb.verts:
        x, y, z = v.co
        p = Vector((x * a * (1 - 0.1 * z * z), y * b * (1 - 0.22 * z * z) * (1 - 0.12 * x ** 4),
                    z * cc * (1 - 0.25 * x ** 4) * (1 - 0.3 * y ** 4)))
        if z < -0.99:
            p.z = -cc * 0.95
        vmap[v] = mb.bm.verts.new(Vector(c) + R @ p + Vector((0, 0, cc * 0.95)))
    for f in tb.faces:
        nf = mb.bm.faces.new([vmap[v] for v in f.verts]); nf.material_index = BAG
    tb.free()


def bag_line(mb, lod, curve=False, seed=0):
    rows = [(0.0, 2), (0.13, 2), (0.26, 1)]
    k = 0
    if not curve:
        for r, (z, deep) in enumerate(rows):
            off = 0.25 * (r % 2)
            for i in range(4 + (0 if r % 2 == 0 else -1)):
                x = -0.75 + i * 0.5 + off
                for d in range(deep):
                    y = (d - (deep - 1) / 2) * 0.27
                    sandbag(mb, (x, y, z), 0.0, lod, seed + k); k += 1
    else:
        Rr = 2.0
        for r, (z, deep) in enumerate(rows):
            nb = 7 if r % 2 == 0 else 6
            for i in range(nb):
                a = (i + 0.5 + (0.5 if r % 2 else 0)) / 7 * (math.pi / 2)
                for d in range(deep):
                    rad = Rr + (d - (deep - 1) / 2) * 0.27
                    x, y = rad * math.cos(a) - Rr, rad * math.sin(a)
                    sandbag(mb, (x, y, z), a + math.pi / 2, lod, seed + k); k += 1


def ruin_low(mb, L, seed, lod):
    rr = _rnd.Random(seed)
    npts = 30 if lod == 0 else 14 if lod == 1 else 7
    xs = [-L / 2 + L * i / (npts - 1) for i in range(npts)]
    hs = []
    for x in xs:
        h = 0.95 + 0.3 * noise.noise(Vector((x * 0.6 + seed, 0.3, 0))) + 0.25 * noise.noise(Vector((x * 1.7, seed, 0.1)))
        hs.append(max(0.45, min(1.35, h + rr.uniform(-0.05, 0.05))))
    hs[0] = max(hs[0], 0.7); hs[-1] = max(hs[-1], 0.6)
    pts = [(-L / 2, 0.0)] + list(zip(xs, hs)) + [(L / 2, 0.0)]
    mb.profile(pts, -0.15, 0.15, CON, bevel=0.01 if lod == 0 else 0)
    if lod >= 2:
        return xs, hs
    mb.box((0, 0, 0.06), (L + 0.04, 0.36, 0.12), CON, bevel=0.01 if lod == 0 else 0)          # footing
    for k in range(int(L * 3) if lod == 0 else int(L)):
        x = rr.uniform(-L / 2 + 0.2, L / 2 - 0.2); s = rr.uniform(0.07, 0.2)
        chunk(mb, (x, rr.choice((-1, 1)) * rr.uniform(0.25, 0.6), s * 0.4), (s, s * 0.8, s * 0.55), CON, seed * 7 + k,
              sub=1 if lod == 0 else 0)
    if lod == 0:
        for k in range(int(L * 3)):
            x = rr.uniform(-L / 2 + 0.15, L / 2 - 0.15); hx = float(np.interp(x, xs, hs)); ln = rr.uniform(0.12, 0.35)
            rot = Matrix.Rotation(rr.uniform(-0.5, 0.5), 3, 'Y') @ Matrix.Rotation(rr.uniform(-0.3, 0.3), 3, 'X')
            mb.cyl((x, rr.choice((-0.06, 0.06)), hx + ln / 2 - 0.04), 0.007, ln, mi=TRM, seg=5, rot=rot.to_euler())
    return xs, hs


import mathutils.noise as noise


def slices(L, xs, hs, n, thick, base=0.0):
    out = []
    for i in range(n):
        x0, x1 = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n
        sel = [h for x, h in zip(xs, hs) if x0 - 1e-6 <= x <= x1 + 1e-6] or [float(np.interp((x0 + x1) / 2, xs, hs))]
        hm = min(sel)
        out.append((((x0 + x1) / 2, 0, (base + hm) / 2), (x1 - x0, thick, hm - base)))
    return out


# ------------------------------------------------------------------ pieces
DOOR = ("door", 1.5, 0.0, 2.4)
def WIN(L):
    return ("window", 1.6 if L >= 4 else 1.0, 1.0, 1.2 if L >= 4 else 1.0)


PIECES = {}
def piece(name, uv, builder, colliders):
    PIECES[name] = (uv, builder, colliders)


for L in (2, 4):
    piece("SM_Env_Wall_%dm" % L, 0.5, (lambda L: lambda mb, lod: wall(mb, L, None, lod))(L), [((0, 0, H / 2), (L, T, H))])
    piece("SM_Env_WallWindow_%dm" % L, 0.5, (lambda L: lambda mb, lod: wall(mb, L, WIN(L), lod))(L),
          [(((a + b) / 2, 0, (c + d) / 2), (b - a, T, d - c)) for a, b, c, d in cells(L, WIN(L))])
    piece("SM_Env_WallDoor_%dm" % L, 0.5, (lambda L: lambda mb, lod: wall(mb, L, DOOR, lod))(L),
          [(((a + b) / 2, 0, (c + d) / 2), (b - a, T, d - c)) for a, b, c, d in cells(L, DOOR)])
    piece("SM_Env_WallDamaged_%dm" % L, 0.5, (lambda L: lambda mb, lod: damaged(mb, L, 40 + L, lod))(L), None)
piece("SM_Env_Wall_CornerPillar", 0.5, lambda mb, lod: pillar(mb, lod), [((0, 0, H / 2), (0.56, 0.56, H))])


def corner_l(mb, lod):
    s = Sub(mb); wall(mb, 2, None, lod); s.apply(Matrix.Translation((1.0, 0, 0)))
    s = Sub(mb); wall(mb, 2, None, lod); s.apply(Matrix.Translation((0, 1.0, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Z'))
    pillar(mb, lod)


piece("SM_Env_Wall_CornerL_2m", 0.5, corner_l, [((1.0, 0, H / 2), (2.0, T, H)), ((0, 1.0, H / 2), (T, 2.0, H))])
piece("SM_Env_JerseyBarrier_2m", 0.5, lambda mb, lod: jersey(mb, lod), [((0, 0, 0.165), (2.0, 0.61, 0.33)), ((0, 0, 0.57), (2.0, 0.3, 0.48))])
piece("SM_Env_JerseyBarrier_Damaged_2m", 0.5, lambda mb, lod: jersey(mb, lod, True, 77),
      [((-0.225, 0, 0.165), (1.55, 0.61, 0.33)), ((-0.225, 0, 0.57), (1.55, 0.3, 0.48)), ((0.775, 0, 0.18), (0.45, 0.61, 0.36))])
piece("SM_Env_Sandbags_2m", 1.0, lambda mb, lod: bag_line(mb, lod, False, 5), [((0, 0, 0.21), (2.1, 0.56, 0.42))])
piece("SM_Env_Sandbags_Curve90", 1.0, lambda mb, lod: bag_line(mb, lod, True, 9), "curve")
piece("SM_Env_RuinedWallLow_2m", 0.5, lambda mb, lod: ruin_low(mb, 2, 3, lod), None)
piece("SM_Env_RuinedWallLow_4m", 0.5, lambda mb, lod: ruin_low(mb, 4, 4, lod), None)

if not _LIB:
    OUTD = {"Wall": ENV + "/Walls", "Cover": ENV + "/Cover"}
    report, lod0s = {}, {}
    for name, (uv, builder, colls) in PIECES.items():
        lods = []
        extra = None
        for lod in range(3):
            mb = MB()
            r = builder(mb, lod)
            if lod == 0:
                extra = r
            o = finish(name + "_tmp%d" % lod, mb, MATS, coll, smooth_angle=40, weighted=(lod < 2), uv_scale=uv, merge=0.0005)
            lods.append(o)
        if colls is None:
            xs, hs = extra
            if "Damaged" in name:
                L = 2 if "_2m" in name else 4
                colls = [((0, 0, 0.125), (L, T, 0.25))] + [((c[0], 0, c[2] + 0.125), (s[0], T - 0.06, s[2] - 0.25))
                                                            for c, s in slices(L, xs, hs, 2 * L, T - 0.06, 0.25)]
            else:
                L = 2 if "_2m" in name else 4
                colls = slices(L, xs, hs, 2 * L, 0.3)
        if colls == "curve":
            cl = []
            for i in range(6):
                a = (i + 0.5) / 6 * math.pi / 2
                cl.append(((2.0 * math.cos(a) - 2.0, 2.0 * math.sin(a), 0.21), (0.56, 0.56, 0.42), a))
            colls = cl
        sub = "Cover" if any(k in name for k in ("Jersey", "Sandbag", "RuinedWall")) else "Wall"
        fbx = export_lods(name, lods, OUTD[sub])
        # colliders (rotation only for the curve)
        data_boxes = [(c[0], c[1]) for c in colls]
        colliders_save(name, data_boxes)
        if len(colls[0]) == 3:
            import json as _j
            with open(COLL_JSON, encoding="utf-8") as f:
                dj = _j.load(f)
            for e_, c in zip(dj["models"][name], colls):
                e_["rotY"] = round(-math.degrees(c[2]), 2)
            with open(COLL_JSON, "w", encoding="utf-8") as f:
                _j.dump(dj, f, indent=1)
        report[name] = {"tris": [tris(o) for o in lods], "fbx": rel(fbx), "colliders": len(colls)}
        lod0s[name] = lods[0]
        for o in lods[1:]:
            o.hide_render = True

    sheet = lineup(lod0s, LOG_BLENDER + "/env_walls.png", cols=4, res=(480, 400), yaw=-35, pitch=16, zoom=0.8, coll=coll)
    result = {"pieces": report, "lineup": rel(sheet), "colliders_json": rel(COLL_JSON)}
