# md: art_env group 3 - buildings, assembled from the env_walls kit builders so they read as the same world.
#  SM_Env_Outpost_TwoStory : 8 x 8 m, 2 storeys (floor-to-floor 3.5 m), interior stairs (20 x 0.175 rise / 0.30 run, 1.4 m wide),
#                            collapsed roof corner with damaged upper walls, 1.5 m doorways front + side.
#  SM_Env_Outpost_Wide     : 12 x 8 m single storey, open interior with two columns, wide open front bay (4 m), 1.5 m doors,
#                            partly caved-in roof over a breached back wall.
#  SM_Env_WatchTower       : 4.4 x 4.4 m platform at 6 m on steel legs, railings + canopy, switchback stairs
#                            (2 flights x 15 steps, 0.2 rise / 0.30 run, 1.2 m wide) with landings at 3 m and 6 m.
# Pivot: base centre, z=0 = ground-floor walk surface. LOD0/1/2 per building in one FBX. Colliders (boxes, ramps with a
# quaternion) written to Environment/EnvColliders.json.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
_WALLS_LIB = True
exec(open(D + "env_walls.py", encoding="utf-8").read())

coll = begin("BL_Env_Buildings")
OUT = ENV + "/Buildings"
SL = 3.5                     # storey
RX = lambda a: Matrix.Rotation(a, 4, 'X')
RZ = lambda a: Matrix.Rotation(a, 4, 'Z')
TR = lambda x, y, z: Matrix.Translation((x, y, z))


class Build:
    def __init__(self, lod):
        self.mb = MB(); self.lod = lod; self.col = []

    def place(self, M, fn, *a):
        s = Sub(self.mb); r = fn(self.mb, *a); s.apply(M); return r

    def addcol(self, M, c, s, R=None):
        """box in local space of M (M = translation + rotation about Z by multiples of 90 deg, or with R extra)."""
        wc = M @ Vector(c)
        rot = M.to_3x3()
        if R is None:
            ws = [abs(v) for v in rot @ Vector(s)]
            self.col.append((tuple(wc), tuple(ws), None))
        else:
            self.col.append((tuple(wc), tuple(s), (rot @ R)))

    # ---------------------------------------------------------------- kit placement
    def wall(self, M, L, op=None):
        self.place(M, wall, L, op, self.lod)
        if op:
            for a, b, c0, c1 in cells(L, op):
                self.addcol(M, ((a + b) / 2, 0, (c0 + c1) / 2), (b - a, T, c1 - c0))
        else:
            self.addcol(M, (0, 0, H / 2), (L, T, H))

    def damaged(self, M, L, seed):
        xs, hs = self.place(M, damaged, L, seed, self.lod)
        self.addcol(M, (0, 0, 0.125), (L, T, 0.25))
        for c, s in slices(L, xs, hs, 2 * L, T - 0.06, 0.25):
            self.addcol(M, (c[0], 0, c[2] + 0.125), (s[0], T - 0.06, s[2] - 0.25))

    def pillar(self, M):
        self.place(M, pillar, self.lod)
        self.addcol(M, (0, 0, H / 2), (0.56, 0.56, H))

    def slab(self, x0, x1, y0, y1, ztop, th=0.2, mi=None, col=True):
        mi = CON if mi is None else mi
        c = ((x0 + x1) / 2, (y0 + y1) / 2, ztop - th / 2); s = (x1 - x0, y1 - y0, th)
        self.mb.box(c, s, mi, bevel=0.01 if self.lod == 0 else 0)
        if col:
            self.col.append((c, s, None))

    def rail(self, p0, p1, z0, h=1.05, posts=True):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0; L = d.length; ang = math.atan2(d.y, d.x); mid = (p0 + p1) / 2
        R = Matrix.Rotation(ang, 3, 'Z').to_euler()
        self.mb.box((mid.x, mid.y, z0 + h), (L, 0.06, 0.06), TRM, rot=R)
        if self.lod < 2:
            self.mb.box((mid.x, mid.y, z0 + h * 0.5), (L, 0.035, 0.035), TRM, rot=R)
            if self.lod == 0:
                self.mb.box((mid.x, mid.y, z0 + 0.06), (L, 0.02, 0.12), ACC, rot=R)
        if posts:
            n = max(1, int(L / 1.4))
            for i in range(n + 1):
                p = p0 + d * (i / n)
                self.mb.box((p.x, p.y, z0 + h / 2), (0.07, 0.07, h), TRM)
        self.col.append(((mid.x, mid.y, z0 + h / 2), (L, 0.08, h), Matrix.Rotation(ang, 3, 'Z')))

    def stairs(self, M, n, rise, run, w, stringer=True):
        """flight climbing local +Y from (0,0,0); width centred on x=0."""
        def build(mb):
            pts = [(0.0, 0.0)]
            for i in range(n):
                pts.append((i * run, (i + 1) * rise)); pts.append(((i + 1) * run, (i + 1) * rise))
            pts.append((n * run, n * rise - 0.3)); pts.append((1.0, 0.0))
            mb.profile(pts, -w / 2 + 0.08, w / 2 - 0.08, PAN if self.lod == 0 else TRM, plane='YZ')
            if stringer:
                for sx in (-1, 1):
                    a, b = sorted((sx * (w / 2 - 0.08), sx * w / 2))
                    sp = [(0.0, 0.0), (-0.05, 0.35), (n * run, n * rise + 0.25), (n * run + 0.04, n * rise + 0.25),
                          (n * run + 0.04, n * rise - 0.4), (0.9, 0.0)]
                    mb.profile(sp, a, b, TRM, plane='YZ')
            if self.lod == 0:
                for i in range(n):
                    mb.box((0, (i + 1) * run - 0.02, (i + 1) * rise - 0.01), (w - 0.18, 0.04, 0.022),
                           ACC if i in (0, n - 1) else TRM)
        self.place(M, build)
        Lr = math.hypot(n * run, n * rise); ang = math.atan2(n * rise, n * run)
        th = 0.3
        # ramp under the nosing line: offset down by th/2 along the ramp normal
        nrm = Vector((0, -math.sin(ang), math.cos(ang)))
        c = Vector((0, n * run / 2, n * rise / 2)) - nrm * (th / 2 - 0.02)
        self.addcol(M, tuple(c), (w, Lr, th), Matrix.Rotation(ang, 3, 'X'))

    def rubble(self, c, r, n, seed):
        rr = _rnd.Random(seed)
        for k in range(n if self.lod == 0 else n // 3):
            a = rr.uniform(0, 6.28); d = rr.uniform(0, r) ** 0.7 * r ** 0.3
            s = rr.uniform(0.1, 0.35)
            chunk(self.mb, (c[0] + math.cos(a) * d, c[1] + math.sin(a) * d, c[2] + s * 0.35), (s, s * 0.8, s * 0.55),
                  CON, seed * 13 + k, sub=1 if self.lod == 0 else 0)

    def finish(self, name):
        return finish(name, self.mb, MATS, coll, smooth_angle=40, weighted=(self.lod < 2), uv_scale=0.5, merge=0.0005)


ROT = {0: RZ(0), 90: RZ(math.radians(90)), 180: RZ(math.pi), 270: RZ(math.radians(-90))}


def perimeter(b, X, Y, z, runs):
    """runs: dict side -> list of (kind, L, extra); sides 'S' (y=-Y, faces -Y), 'N', 'W' (x=-X), 'E'.
    Pieces are laid left->right along the side as seen from outside."""
    for side, items in runs.items():
        total = sum(it[1] for it in items)
        if side in ("S", "N"):
            axis_len = 2 * X
        else:
            axis_len = 2 * Y
        assert abs(total - axis_len) < 1e-6, (side, total, axis_len)
        pos = -axis_len / 2
        for kind, L, extra in items:
            cx = pos + L / 2; pos += L
            if side == "S":
                M = TR(cx, -Y, z)
            elif side == "N":
                M = TR(-cx, Y, z) @ ROT[180]
            elif side == "W":
                M = TR(-X, -cx, z) @ ROT[90]
            else:
                M = TR(X, cx, z) @ ROT[270]
            if kind == "wall":
                b.wall(M, L)
            elif kind == "window":
                b.wall(M, L, WIN(L))
            elif kind == "door":
                b.wall(M, L, DOOR)
            elif kind == "damaged":
                b.damaged(M, L, extra)
            elif kind == "open":
                # open bay: lintel beam only
                b.place(M, lambda mb: mb.box((0, 0, H - 0.25), (L, T + 0.04, 0.5), TRM,
                                             bevel=0.006 if b.lod == 0 else 0))
                b.addcol(M, (0, 0, H - 0.25), (L, T, 0.5))


def corners(b, X, Y, z, skip=()):
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        if i not in skip:
            b.pillar(TR(sx * X, sy * Y, z))


# ------------------------------------------------------------------ outpost A: two storeys
def outpost_two(lod):
    b = Build(lod)
    X = Y = 4.0
    b.slab(-X - T / 2, X + T / 2, -Y - T / 2, Y + T / 2, 0.0, 0.2, TRM)                         # ground slab
    perimeter(b, X, Y, 0.0, {"S": [("door", 4, 0), ("window", 4, 0)],
                             "N": [("wall", 4, 0), ("window", 4, 0)],
                             "W": [("window", 4, 0), ("wall", 4, 0)],
                             "E": [("door", 4, 0), ("window", 4, 0)]})
    corners(b, X, Y, 0.0)
    # interior stairs along the north wall, climbing +X: bottom at x=-3.4
    sw = 1.4; yc = Y - T / 2 - sw / 2 - 0.02
    b.stairs(TR(-3.4, yc, 0) @ ROT[270], 20, SL / 20, 0.30, sw)
    # first floor slab with stair opening (x -3.6..2.75, y yc +- 0.75)
    xo0, xo1, yo0 = -3.8, 2.75, yc - sw / 2 - 0.05
    b.slab(-X, X, -Y, yo0, SL, 0.2)
    b.slab(xo1, X, yo0, Y, SL, 0.2)
    b.rail((xo0 + 0.2, yo0 + 0.04), (xo1, yo0 + 0.04), SL)
    # upper storey: collapse at the south-east corner
    perimeter(b, X, Y, SL, {"S": [("window", 4, 0), ("damaged", 4, 11)],
                            "N": [("wall", 4, 0), ("window", 4, 0)],
                            "W": [("window", 4, 0), ("wall", 4, 0)],
                            "E": [("damaged", 4, 12), ("wall", 4, 0)]})
    corners(b, X, Y, SL, skip=(1,))
    # roof: missing south-east quadrant, one slab hanging into the room
    rt = 2 * SL
    b.slab(-X - 0.2, X + 0.2, 0.0, Y + 0.2, rt, 0.25, CON)
    b.slab(-X - 0.2, 0.0, -Y - 0.2, 0.0, rt, 0.25, CON)
    if lod < 2:
        M = TR(1.9, -0.25, rt - 0.4) @ RX(math.radians(38)) @ RZ(math.radians(4))
        b.place(M, lambda mb: mb.box((0, -1.5, 0), (3.6, 3.0, 0.22), CON))
        b.addcol(M, (0, -1.5, 0), (3.6, 3.0, 0.22), Matrix.Identity(3))
        if lod == 0:
            for k in range(6):
                rr = _rnd.Random(70 + k)
                b.mb.cyl((rr.uniform(0.2, 3.8), rr.uniform(-0.1, 0.1), rt - 0.15 - rr.uniform(0, 0.2)), 0.01,
                         rr.uniform(0.4, 0.9), axis='Y', mi=TRM, seg=5,
                         rot=Matrix.Rotation(rr.uniform(-0.6, 0.2), 3, 'X').to_euler())
    b.rubble((2.0, -2.0, SL), 1.3, 16, 5)
    b.rubble((3.4, -5.0, 0.0), 1.5, 14, 6)
    # parapet trim around the intact roof
    if lod < 2:
        for (p0, p1) in (((-X - 0.2, Y + 0.1), (X + 0.2, Y + 0.1)), ((-X - 0.1, -Y - 0.2), (-X - 0.1, Y + 0.2))):
            p0, p1 = Vector(p0), Vector(p1)
            m = (p0 + p1) / 2; d = p1 - p0
            b.mb.box((m.x, m.y, rt + 0.2), (abs(d.x) + 0.2 if abs(d.x) > 0 else 0.2, abs(d.y) + 0.2 if abs(d.y) > 0 else 0.2, 0.4),
                     TRM)
    return b


# ------------------------------------------------------------------ outpost B: wide single storey
def outpost_wide(lod):
    b = Build(lod)
    X, Y = 6.0, 4.0
    b.slab(-X - T / 2, X + T / 2, -Y - T / 2, Y + T / 2, 0.0, 0.2, TRM)
    perimeter(b, X, Y, 0.0, {"S": [("door", 4, 0), ("open", 4, 0), ("window", 4, 0)],
                             "N": [("window", 4, 0), ("damaged", 4, 21), ("wall", 4, 0)],
                             "W": [("window", 4, 0), ("wall", 4, 0)],
                             "E": [("door", 4, 0), ("damaged", 4, 22)]})
    corners(b, X, Y, 0.0)
    for x in (-2.0, 2.0):
        b.pillar(TR(x, -Y, 0.0))                                                                 # open-bay jambs
        b.pillar(TR(x, 0.0, 0.0))                                                                # interior columns
    # roof beams + slab with a caved-in section over the north breach (x -2..2, y 0..4)
    rt = SL + 0.25
    b.slab(-X - 0.2, X + 0.2, -Y - 0.2, 0.0, rt, 0.25, CON)
    b.slab(-X - 0.2, -2.0, 0.0, Y + 0.2, rt, 0.25, CON)
    b.slab(2.0, X + 0.2, 0.0, Y + 0.2, rt, 0.25, CON)
    b.slab(-X, X, -0.2, 0.2, rt - 0.25, 0.3, TRM, col=False)                                      # beam on the columns
    if lod < 2:
        M = TR(-1.9, 0.15, rt - 0.3) @ RX(math.radians(-28)) @ RZ(math.radians(-3))
        b.place(M, lambda mb: mb.box((1.8, 1.7, 0), (3.5, 3.4, 0.22), CON))
        b.addcol(M, (1.8, 1.7, 0), (3.5, 3.4, 0.22), Matrix.Identity(3))
    b.rubble((0.0, 3.0, 0.0), 1.6, 20, 8)
    b.rubble((5.0, 6.2, 0.0), 1.2, 10, 9)
    # low interior divider (cover) and a counter
    b.place(TR(-3.5, 1.2, 0), ruin_low, 3.0, 23, lod)
    b.addcol(TR(-3.5, 1.2, 0), (0, 0, 0.45), (3.0, 0.3, 0.9))
    b.mb.box((3.6, 2.6, 0.5), (3.0, 0.8, 1.0), PAN, bevel=0.01 if lod == 0 else 0)
    b.mb.box((3.6, 2.6, 1.03), (3.1, 0.9, 0.06), TRM)
    b.col.append(((3.6, 2.6, 0.53), (3.1, 0.9, 1.06), None))
    return b


# ------------------------------------------------------------------ watch tower
def tower(lod):
    b = Build(lod)
    P = 2.2; PZ = 6.0; legs = 1.95
    seg = 8 if lod == 0 else 6
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.mb.box((sx * legs, sy * legs, PZ / 2), (0.28, 0.28, PZ), TRM, bevel=0.01 if lod == 0 else 0)
            b.mb.box((sx * legs, sy * legs, 0.15), (0.6, 0.6, 0.3), CON)                        # footing
            b.col.append(((sx * legs, sy * legs, PZ / 2), (0.3, 0.3, PZ), None))
    # cross bracing on each face, two bays
    if lod < 2:
        for face in range(4):
            Rz = Matrix.Rotation(math.radians(90 * face), 3, 'Z')
            for z0, z1 in ((0.4, 3.0), (3.0, 5.7)):
                L = math.hypot(2 * legs, z1 - z0); ang = math.atan2(z1 - z0, 2 * legs)
                for sgn in (-1, 1):
                    c = Rz @ Vector((0, -legs, (z0 + z1) / 2))
                    rot = Rz @ Matrix.Rotation(sgn * ang, 3, 'Y')
                    b.mb.box(tuple(c), (L, 0.06, 0.08), TRM, rot=rot.to_euler())
                c = Rz @ Vector((0, -legs, z1))
                b.mb.box(tuple(c), tuple(abs(v) for v in Rz @ Vector((2 * legs, 0.12, 0.14))), TRM)
    # platform + railing (gap on +Y edge for x 1.0..2.2 where the stairs arrive)
    b.slab(-P, P, -P, P, PZ, 0.25, PAN)
    b.mb.box((0, 0, PZ - 0.35), (2 * P + 0.1, 2 * P + 0.1, 0.2), TRM)
    b.rail((-P, -P), (P, -P), PZ); b.rail((P, -P), (P, P), PZ); b.rail((-P, -P), (-P, P), PZ)
    b.rail((-P, P), (0.95, P), PZ)
    # half-height armour plates on the railing (cover)
    for (p0, p1) in (((-P, -P), (P, -P)), ((P, -P), (P, P)), ((-P, -P), (-P, P))):
        p0, p1 = Vector(p0), Vector(p1); m = (p0 + p1) / 2; d = p1 - p0
        R = Matrix.Rotation(math.atan2(d.y, d.x), 3, 'Z').to_euler()
        b.mb.box((m.x, m.y, PZ + 0.5), (d.length - 0.2, 0.05, 0.8), PAN, rot=R)
    # canopy
    CZ = PZ + 2.6
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.mb.box((sx * (P - 0.1), sy * (P - 0.1), (PZ + CZ) / 2), (0.12, 0.12, CZ - PZ), TRM)
    b.mb.box((0, 0, CZ + 0.08), (2 * P + 0.6, 2 * P + 0.6, 0.16), PAN, bevel=0.01 if lod == 0 else 0)
    b.mb.box((0, 0, CZ + 0.2), (2 * P - 0.6, 2 * P - 0.6, 0.1), TRM)
    if lod == 0:
        b.mb.box((0, -P - 0.31, CZ + 0.02), (2 * P, 0.02, 0.04), LGT)
        b.mb.cyl((P - 0.3, -P + 0.3, CZ + 0.6), 0.02, 0.8, mi=TRM, seg=6)                       # antenna
        b.mb.box((P - 0.3, -P + 0.3, CZ + 1.02), (0.06, 0.06, 0.06), LGT)
    b.col.append(((0, 0, CZ + 0.08), (2 * P + 0.6, 2 * P + 0.6, 0.16), None))
    # stairs: flight 1 along x=-4.1 climbing +Y (z 0->3), landing, flight 2 along y=3.0 climbing +X (z 3->6)
    sw = 1.2; n, rise, run = 15, 0.2, 0.30
    fx = -P - 0.6 - 1.3                                                                          # -4.1
    b.stairs(TR(fx, -2.1, 0.0), n, rise, run, sw)
    ly0 = -2.1 + n * run                                                                         # 2.4
    b.slab(fx - sw / 2, fx + sw / 2, ly0, ly0 + sw, 3.0, 0.2, PAN)                              # landing 1
    fy = ly0 + sw / 2                                                                            # 3.0
    b.stairs(TR(fx + sw / 2, fy, 3.0) @ ROT[270], n, rise, run, sw)                              # climbs +X to x=1.0
    tx0 = fx + sw / 2 + n * run                                                                  # 1.0
    b.slab(tx0, P, P - 0.05, fy + sw / 2, PZ, 0.25, PAN)                                         # top landing
    # supports
    for (x, y, z) in ((fx - sw / 2 + 0.08, ly0 + sw - 0.08, 3.0), (fx + sw / 2 - 0.08, ly0 + sw - 0.08, 3.0),
                      (fx + sw / 2 - 0.08, ly0 + 0.08, 3.0), (P - 0.08, fy + sw / 2 - 0.08, PZ),
                      (tx0 + 0.08, fy + sw / 2 - 0.08, PZ)):
        b.mb.box((x, y, z / 2), (0.14, 0.14, z), TRM)
        b.col.append(((x, y, z / 2), (0.15, 0.15, z), None))
    # stair railings (outer side) + landing rails
    for (p0, p1, z0, z1) in (((fx - sw / 2, -2.1), (fx - sw / 2, ly0), 0.0, 3.0),
                             ((fx + sw / 2, ly0 + sw), (tx0, ly0 + sw), 3.0, PZ)):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0; L = math.hypot(d.length, z1 - z0); m = (p0 + p1) / 2
        yaw = math.atan2(d.y, d.x); pit = math.atan2(z1 - z0, d.length)
        rot = (Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(-pit, 3, 'Y')).to_euler()
        b.mb.box((m.x, m.y, (z0 + z1) / 2 + 1.0), (L, 0.06, 0.06), TRM, rot=rot)
        for t in (0.0, 0.5, 1.0):
            p = p0 + d * t
            b.mb.box((p.x, p.y, z0 + (z1 - z0) * t + 0.5), (0.06, 0.06, 1.0), TRM)
    b.rail((fx - sw / 2, ly0), (fx - sw / 2, ly0 + sw), 3.0)
    b.rail((fx - sw / 2, ly0 + sw), (fx + sw / 2, ly0 + sw), 3.0)
    b.rail((P, P), (P, fy + sw / 2), PZ)
    return b


BUILDS = {"SM_Env_Outpost_TwoStory": outpost_two, "SM_Env_Outpost_Wide": outpost_wide, "SM_Env_WatchTower": tower}
report, lod0s = {}, {}
for name, fn in BUILDS.items():
    lods = []
    for lod in range(3):
        b = fn(lod)
        o = b.finish(name + "_tmp%d" % lod)
        lods.append(o)
        if lod == 0:
            cols = b.col
    fbx = export_lods(name, lods, OUT)
    colliders_save(name, [(c, s) for c, s, R in cols])
    with open(COLL_JSON, encoding="utf-8") as f:
        dj = json.load(f)
    C = Matrix(((-1, 0, 0), (0, 0, 1), (0, -1, 0)))
    for e_, (c, s, R) in zip(dj["models"][name], cols):
        if R is not None:
            q = (C @ R @ C.transposed()).to_quaternion()
            e_["rotation"] = [round(q.x, 5), round(q.y, 5), round(q.z, 5), round(q.w, 5)]
    dj["note_rotation"] = "Optional 'rotation' = Unity Quaternion (x,y,z,w) for the BoxCollider's own transform (child object)."
    with open(COLL_JSON, "w", encoding="utf-8") as f:
        json.dump(dj, f, indent=1)
    dims = [round(v, 2) for v in lods[0].dimensions]
    report[name] = {"tris": [tris(o) for o in lods], "fbx": rel(fbx), "colliders": len(cols), "dims_m": dims}
    lod0s[name] = lods[0]
    for o in lods[1:]:
        o.hide_render = True

import os
tiles = []
for n, o in lod0s.items():
    st = Stage(n, coll, [o])
    tiles.append(st.shoot(LOG_BLENDER + "/_b_%s_a.png" % n, yaw_deg=-35, pitch_deg=18, res=(640, 560), zoom=0.9))
    tiles.append(st.shoot(LOG_BLENDER + "/_b_%s_b.png" % n, yaw_deg=145, pitch_deg=48, res=(640, 560), zoom=0.9))
    st.cleanup()
order = tiles[0::2] + tiles[1::2]
sheet = stitch(order, LOG_BLENDER + "/env_buildings.png", cols=3)
for p in tiles:
    os.remove(p)
result = {"buildings": report, "lineup": rel(sheet)}
