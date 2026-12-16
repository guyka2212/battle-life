# md: art_env group 5 - props (original designs): sci-fi supply crate, wooden crate, oil drum (painted) + rusted drum,
# burned car wreck, street light (working, emissive) + broken bent street light, debris piles small/large.
# LOD0 built by hand, LOD1/LOD2 = decimated copies. Pivot base centre, z = 0. HDRP texture sets in Environment/Textures.
# Box colliders -> EnvColliders.json.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
_WALLS_LIB = True
exec(open(D + "env_walls.py", encoding="utf-8").read())             # kit materials + chunk()/helpers
import random as _rnd

coll = begin("BL_Env_Props")
OUT = ENV + "/Props"


def gen_metal(paint, rust_amt, seed):
    def g():
        n = N
        v1 = fbm(n, 2.3, seed, lo=1, hi=16); v2 = fbm(n, 1.0, seed + 1, lo=60)
        rmask = sstep(1 - rust_amt - 0.1, 1 - rust_amt + 0.15, fbm(n, 2.0, seed + 2, lo=2, hi=60) * 0.5 + 0.5 + 0.15 * v2)
        pit = sstep(0.6, 0.85, fbm(n, 1.0, seed + 3, lo=80) * 0.5 + 0.5) * rmask
        streak = sstep(0.3, 0.8, fbm(n, 2.0, seed + 4, lo=2, hi=30, aniso=(1, 5)) * 0.5 + 0.5)
        c = col(paint, n) * (0.9 + 0.1 * v1)[..., None]
        c = mix(c, c * 0.7, streak * 0.4)
        rust = col((0.36, 0.17, 0.07), n) * (0.75 + 0.35 * v1 + 0.2 * v2)[..., None]
        c = mix(c, rust, rmask)
        c = mix(c, col((0.12, 0.06, 0.03), n), pit * 0.6)
        h = 0.3 * v1 + 0.15 * v2 - 0.4 * pit + 0.2 * (1 - rmask) * 0.3
        metal = 0.35 * (1 - rmask) * 0.3
        smooth = 0.4 * (1 - rmask) + 0.12
        return c, h, metal + 0 * h, smooth, 3.0
    return g


def gen_burnt():
    n = N
    v1 = fbm(n, 2.3, 411, lo=1, hi=14); v2 = fbm(n, 1.0, 412, lo=60)
    soot = sstep(0.2, 0.7, fbm(n, 2.2, 413, lo=1, hi=20) * 0.5 + 0.5)
    rmask = sstep(0.4, 0.75, fbm(n, 1.9, 414, lo=2, hi=50) * 0.5 + 0.5)
    paint = sstep(0.82, 0.9, fbm(n, 2.4, 415, lo=1, hi=12) * 0.5 + 0.5)
    c = col((0.32, 0.16, 0.08), n) * (0.7 + 0.35 * v1 + 0.2 * v2)[..., None]
    c = mix(c, col((0.05, 0.045, 0.04), n), soot * 0.85)
    c = mix(c, col((0.55, 0.52, 0.45), n), paint * (1 - soot) * 0.8)                    # flakes of surviving paint
    c = mix(c, col((0.45, 0.22, 0.08), n), rmask * (1 - soot) * 0.5)
    h = 0.35 * v1 + 0.2 * v2 + 0.2 * paint
    return c, h, np.zeros((n, n)), 0.12 + 0.05 * v1, 3.0


def gen_wood():
    n = N
    X, Y = grid2(n, 2.0)
    plank = np.floor(X / 0.25)
    rr = np.random.RandomState(5)
    tone = rr.uniform(0.8, 1.15, 16)[(plank.astype(int)) % 16]
    gr = fbm(n, 1.5, 421, lo=2, hi=200, aniso=(12, 1))
    seam = sstep(0.008, 0.002, np.abs(((X + 0.125) % 0.25) - 0.125))
    v1 = fbm(n, 2.2, 422, lo=1, hi=14)
    knots, _ = stamps(n, 20, 6, 14, 423)
    c = col((0.42, 0.3, 0.18), n) * (tone * (0.85 + 0.2 * gr + 0.08 * v1))[..., None]
    c = mix(c, col((0.25, 0.23, 0.2), n), sstep(0.0, 0.6, v1) * 0.35)                   # weathered grey
    c = mix(c, col((0.12, 0.08, 0.05), n), np.maximum(seam, knots * 0.8))
    h = 0.25 * gr + 0.1 * v1 - 0.8 * seam - 0.3 * knots
    return c, h, np.zeros((n, n)), 0.15 + 0.08 * gr, 4.0


M_RUSTP = tex_set("Prop_PaintedMetal", gen_metal((0.12, 0.25, 0.38), 0.35, 431), force=True)   # blue paint
M_RUST = tex_set("Prop_RustMetal", gen_metal((0.3, 0.18, 0.1), 0.85, 441), force=True)
M_BURNT = tex_set("Prop_BurntMetal", gen_burnt, force=True)
M_WOOD = tex_set("Prop_Wood", gen_wood, force=True)
M_HAZ = mat("M_Prop_Hazard", (0.85, 0.62, 0.05), 0.1, 0.5)
M_LAMP = mat("M_Prop_LampEmissive", (1.0, 0.92, 0.75), 0.0, 0.3, emit=(1.0, 0.85, 0.6), strength=12.0)
PMATS = [M_PANEL, M_TRIM, M_CONC, M_LIGHT, M_ACC, M_RUSTP, M_RUST, M_BURNT, M_WOOD, M_HAZ, M_LAMP]
PAN, TRM, CON, LGT, ACC, PNT, RST, BRN, WOD, HAZ, LMP = range(11)


def lod_copy(o, ratio, i):
    c = o.copy(); c.data = o.data.copy(); coll.objects.link(c)
    for m in list(c.modifiers):
        if m.type == 'WEIGHTED_NORMAL':
            c.modifiers.remove(m)
    d = c.modifiers.new("Dec", 'DECIMATE'); d.ratio = ratio
    return c


# ---------------------------------------------------------------- props
def crate_scifi(mb):
    W, Dp, Hh = 1.2, 0.8, 0.8
    mb.box((0, 0, Hh / 2), (W - 0.06, Dp - 0.06, Hh - 0.06), PAN)
    for sx in (-1, 1):                                                               # corner frames
        for sy in (-1, 1):
            mb.box((sx * (W / 2 - 0.04), sy * (Dp / 2 - 0.04), Hh / 2), (0.09, 0.09, Hh), TRM, bevel=0.01)
    for z in (0.04, Hh - 0.04):
        for sy in (-1, 1):
            mb.box((0, sy * (Dp / 2 - 0.04), z), (W, 0.09, 0.08), TRM, bevel=0.008)
        for sx in (-1, 1):
            mb.box((sx * (W / 2 - 0.04), 0, z), (0.09, Dp, 0.08), TRM, bevel=0.008)
    for sy in (-1, 1):
        mb.box((0, sy * (Dp / 2 - 0.02), Hh * 0.5), (W * 0.55, 0.02, 0.1), ACC)
        mb.box((-0.32, sy * (Dp / 2 - 0.015), Hh * 0.5), (0.1, 0.02, 0.1), LGT)
    for sx in (-1, 1):                                                               # handles
        mb.box((sx * (W / 2 + 0.01), 0, Hh * 0.62), (0.04, 0.3, 0.04), TRM)
        for sy in (-1, 1):
            mb.box((sx * (W / 2 - 0.005), sy * 0.14, Hh * 0.62), (0.05, 0.03, 0.06), TRM)
    mb.box((0, 0, Hh + 0.005), (W * 0.7, Dp * 0.6, 0.02), TRM)                        # lid plate
    return [((0, 0, Hh / 2), (W, Dp, Hh))]


def crate_wood(mb, lod=0):
    """hand-built LODs (decimating a box kit tears faces): 0 bevelled, 1 no bevels, 2 one box + label."""
    S = 1.0
    if lod == 2:
        mb.box((0, 0, S / 2), (S, S, S), WOD)
        mb.box((0, -S / 2 - 0.002, S * 0.72), (0.4, 0.01, 0.12), HAZ)
        return [((0, 0, S / 2), (S, S, S))]
    bv = 0.006 if lod == 0 else 0.0
    mb.box((0, 0, S / 2), (S - 0.04, S - 0.04, S - 0.04), WOD)
    for ax in range(3):                                                              # edge battens
        for a in (-1, 1):
            for b in (-1, 1):
                if ax == 0:
                    mb.box((0, a * (S / 2 - 0.035), S / 2 + b * (S / 2 - 0.035)), (S, 0.07, 0.07), WOD, bevel=bv)
                elif ax == 1:
                    mb.box((a * (S / 2 - 0.035), 0, S / 2 + b * (S / 2 - 0.035)), (0.07, S, 0.07), WOD, bevel=bv)
                else:
                    mb.box((a * (S / 2 - 0.035), b * (S / 2 - 0.035), S / 2), (0.07, 0.07, S), WOD, bevel=bv)
    for sy in (-1, 1):                                                               # diagonal braces
        L = math.hypot(S - 0.1, S - 0.1)
        mb.box((0, sy * (S / 2 - 0.01), S / 2), (L, 0.03, 0.09), WOD, rot=Matrix.Rotation(math.radians(45 * sy), 3, 'Y').to_euler())
    mb.box((0, -S / 2 - 0.002, S * 0.72), (0.4, 0.01, 0.12), HAZ)
    return [((0, 0, S / 2), (S, S, S))]


def barrel(mb, mi, dent_seed=None):
    r, h = 0.29, 0.88
    mb.cyl((0, 0, h / 2), r, h - 0.02, mi=mi, seg=24)
    for z in (0.02, h * 0.33, h * 0.66, h - 0.02):
        mb.cyl((0, 0, z), r + 0.012, 0.03, mi=mi, seg=24)
    mb.cyl((0, 0, h - 0.005), r - 0.03, 0.02, mi=TRM, seg=20)
    mb.cyl((0.14, 0.06, h + 0.008), 0.03, 0.02, mi=TRM, seg=10)
    mb.cyl((-0.15, -0.05, h + 0.008), 0.022, 0.02, mi=TRM, seg=10)
    if mi == PNT:
        mb.cyl((0, 0, h * 0.5), r + 0.003, 0.12, mi=HAZ, seg=24)
    if dent_seed is not None:
        rr = _rnd.Random(dent_seed)
        for v in mb.bm.verts:
            d = Vector((v.co.x, v.co.y, 0))
            if d.length > 0.2 and 0.2 < v.co.z < 0.7 and Vector((1, 0.3, 0)).normalized().dot(d.normalized()) > 0.6:
                k = (1 - abs(v.co.z - 0.45) / 0.25) * 0.06
                if k > 0:
                    v.co -= d.normalized() * k
    return [((0, 0, h / 2), (2 * r, 2 * r, h))]


def car(mb):
    L, W = 4.3, 1.76
    sag = -0.12                                                                      # tyres burned off: body sits low
    z0 = 0.16 + sag + 0.12
    # lower body side profile (x, z) with wheel arches, extruded across Y
    wx = (-1.35, 1.32); wr = 0.38
    pts = [(-L / 2, z0 + 0.12), (-L / 2 + 0.05, z0 + 0.62), (-L / 2 + 0.9, z0 + 0.74)]
    pts += [(L / 2 - 1.1, z0 + 0.78), (L / 2 - 0.08, z0 + 0.62), (L / 2, z0 + 0.3), (L / 2 - 0.05, z0 + 0.05)]
    for cx in sorted(wx, reverse=True):
        arch = [(cx + wr * math.cos(a), z0 + 0.05 + (wr + 0.02) * math.sin(a) - 0.02) for a in np.linspace(0, math.pi, 9)]
        pts += [(cx + wr + 0.02, z0 + 0.02)] + arch + [(cx - wr - 0.02, z0 + 0.02)]
    pts += [(-L / 2 + 0.05, z0 + 0.02)]
    mb.profile(pts, -W / 2, W / 2, BRN)
    # cabin: pillars + roof (glass gone)
    zb = z0 + 0.76; zr = zb + 0.6
    rx0, rx1 = -0.75, 0.55                                                           # roof span
    for sy in (-1, 1):
        y = sy * (W / 2 - 0.12)
        for (xa, xb) in ((L / 2 - 1.15, rx1), (-0.1, -0.1), (-L / 2 + 0.95, rx0)):    # A, B, C pillars
            p0 = Vector((xa, y, zb)); p1 = Vector((xb, y, zr))
            d = p1 - p0; m = (p0 + p1) / 2
            ang = math.atan2(d.x, d.z)
            mb.box(tuple(m), (0.09, 0.08, d.length), BRN, rot=Matrix.Rotation(ang, 3, 'Y').to_euler())
        mb.box(((rx0 + rx1) / 2, y, zr), (rx1 - rx0 + 0.1, 0.1, 0.06), BRN)
    roof = Matrix.Rotation(math.radians(3), 3, 'X')                                  # dented roof
    mb.box(((rx0 + rx1) / 2, 0, zr - 0.02), (rx1 - rx0 + 0.05, W - 0.24, 0.05), BRN, rot=roof.to_euler())
    # interior: seat frames, steering column
    for x in (0.2, -0.65):
        for sy in (-1, 1) if x > 0 else (0,):
            wseat = 0.5 if x > 0 else 1.3
            mb.box((x, sy * 0.38, z0 + 0.42), (0.5, wseat, 0.06), RST)
            mb.box((x - 0.24, sy * 0.38, z0 + 0.72), (0.05, wseat, 0.6), RST,
                   rot=Matrix.Rotation(math.radians(-12), 3, 'Y').to_euler())
    mb.cyl((0.75, 0.38, zb + 0.05), 0.17, 0.03, axis='X', mi=RST, seg=12, rot=Matrix.Rotation(math.radians(-30), 3, 'Y').to_euler())
    # hood ajar
    mb.box((L / 2 - 0.62, 0, z0 + 0.86), (1.05, W - 0.1, 0.03), BRN, rot=Matrix.Rotation(math.radians(-9), 3, 'Y').to_euler())
    # rims sitting on the ground, burned tyre remains
    for cx in wx:
        for sy in (-1, 1):
            c = (cx, sy * (W / 2 - 0.16), 0.2)
            mb.cyl(c, 0.2, 0.18, axis='Y', mi=RST, seg=14)
            mb.cyl(c, 0.24, 0.08, axis='Y', mi=BRN, seg=14)
    # bumpers, lights (broken)
    for sx in (-1, 1):
        mb.box((sx * (L / 2 + 0.02), 0, z0 + 0.22), (0.08, W - 0.05, 0.14), RST, bevel=0.01)
        for sy in (-1, 1):
            mb.box((sx * (L / 2 - 0.01), sy * (W / 2 - 0.25), z0 + 0.5), (0.04, 0.3, 0.1), TRM)
    return [((0, 0, (z0 + 0.8) / 2 + 0.05), (L, W, z0 + 0.8)), (((rx0 + rx1) / 2 - 0.1, 0, (zb + zr) / 2), (2.3, W - 0.2, zr - zb))]


def street_light(mb, broken=False):
    H = 6.0
    mb.cyl((0, 0, 0.2), 0.22, 0.4, mi=CON, seg=12, bevel=0.01)                       # footing
    mb.box((0, 0, 0.45), (0.32, 0.32, 0.12), TRM, bevel=0.01)
    if not broken:
        mb.cyl((0, 0, H / 2 + 0.4), 0.08, H - 0.4, mi=PNT, seg=12, r2=0.055)
        mb.box((0, 0, 1.2), (0.2, 0.2, 0.5), TRM, bevel=0.01)                         # service box
        mb.box((0, -0.101, 1.2), (0.1, 0.01, 0.2), HAZ)
        # arm: angled up then out (+Y) and the lamp head
        mb.cyl((0, 0.45, H + 0.15), 0.045, 1.0, axis='Y', mi=PNT, seg=10, rot=Matrix.Rotation(math.radians(8), 3, 'X').to_euler())
        mb.box((0, 1.0, H + 0.2), (0.32, 0.7, 0.1), TRM, bevel=0.01)
        mb.box((0, 1.02, H + 0.145), (0.24, 0.58, 0.02), LMP)
        mb.box((0, 0.72, H + 0.27), (0.06, 0.12, 0.05), LGT)
        return [((0, 0, H / 2), (0.25, 0.25, H))]
    # broken: pole bent at 2.4 m, upper part leaning, head dangling
    mb.cyl((0, 0, 1.4), 0.08, 2.0, mi=PNT, seg=12, r2=0.075)
    mb.box((0, 0, 1.2), (0.2, 0.2, 0.5), TRM, bevel=0.01)
    M = Matrix.Translation((0, 0, 2.38)) @ Matrix.Rotation(math.radians(-58), 4, 'X') @ Matrix.Rotation(math.radians(12), 4, 'Z')
    sub = Sub(mb)
    mb.cyl((0, 0, 1.75), 0.074, 3.5, mi=PNT, seg=12, r2=0.055)
    mb.box((0, 0.5, 3.58), (0.045, 1.0, 0.045), PNT)
    sub.apply(M)
    tip = M @ Vector((0, 1.0, 3.58))
    mb.box((tip.x, tip.y, tip.z - 0.35), (0.02, 0.02, 0.7), TRM)                     # dangling cable
    mb.box((tip.x, tip.y + 0.05, tip.z - 0.8), (0.3, 0.6, 0.1), TRM,
           rot=Matrix.Rotation(math.radians(70), 3, 'X').to_euler())
    mb.box((tip.x, tip.y + 0.1, tip.z - 0.8), (0.24, 0.5, 0.02), TRM,
           rot=Matrix.Rotation(math.radians(70), 3, 'X').to_euler())
    end = M @ Vector((0, 0, 3.5))
    return [((0, 0, 1.2), (0.25, 0.25, 2.4)), (tuple((Vector((0, 0, 2.38)) + end) / 2 + Vector((0, 0, 0))),
                                                (0.25, abs(end.y) + 0.2, abs(end.z - 2.38) + 0.2))]


def debris(mb, R, n, seed):
    rr = _rnd.Random(seed)
    cols = []
    for k in range(n):
        a = rr.uniform(0, 6.283); d = R * rr.random() ** 0.8
        s = rr.uniform(0.12, 0.45) * (1.2 - d / R * 0.6)
        z = s * 0.3 + max(0.0, (R - d) / R) * R * 0.18
        chunk(mb, (math.cos(a) * d, math.sin(a) * d, z), (s, s * 0.8, s * 0.55), CON, seed * 17 + k, sub=1)
    for k in range(int(n * 0.25)):                                                   # rebar / pipes / planks / panels
        a = rr.uniform(0, 6.283); d = R * rr.random()
        c = (math.cos(a) * d, math.sin(a) * d, 0.1 + rr.uniform(0, R * 0.15))
        rot = (Matrix.Rotation(rr.uniform(0, 6.28), 3, 'Z') @ Matrix.Rotation(rr.uniform(-0.5, 0.5), 3, 'Y')).to_euler()
        kind = k % 4
        if kind == 0:
            mb.cyl(c, 0.01, rr.uniform(0.6, 1.4), axis='X', mi=RST, seg=5, rot=rot)
        elif kind == 1:
            mb.box(c, (rr.uniform(0.8, 1.6), 0.15, 0.03), WOD, rot=rot)
        elif kind == 2:
            mb.box(c, (rr.uniform(0.5, 0.9), rr.uniform(0.4, 0.7), 0.025), PAN, rot=rot)
        else:
            mb.cyl(c, 0.05, rr.uniform(0.6, 1.2), axis='X', mi=RST, seg=8, rot=rot)
    hh = R * 0.35
    return [((0, 0, hh / 2), (R * 1.3, R * 1.3, hh))]


PROPS = {
    "SM_Prop_Crate_SciFi": crate_scifi,
    "SM_Prop_Crate_Wood": crate_wood,
    "SM_Prop_Barrel_Painted": lambda mb: barrel(mb, PNT),
    "SM_Prop_Barrel_Rusted": lambda mb: barrel(mb, RST, dent_seed=3),
    "SM_Prop_CarWreck_Burned": car,
    "SM_Prop_StreetLight": lambda mb: street_light(mb, False),
    "SM_Prop_StreetLight_Broken": lambda mb: street_light(mb, True),
    "SM_Prop_DebrisPile_Small": lambda mb: debris(mb, 1.0, 22, 81),
    "SM_Prop_DebrisPile_Large": lambda mb: debris(mb, 2.0, 48, 82),
}
RATIOS = {"SM_Prop_DebrisPile_Small": (0.45, 0.2), "SM_Prop_DebrisPile_Large": (0.45, 0.2)}
HAND_LODS = {"SM_Prop_Crate_Wood": crate_wood}
report, lod0s = {}, {}
for name, fn in PROPS.items():
    mb = MB()
    cols = fn(mb)
    o = finish(name + "_tmp0", mb, PMATS, coll, smooth_angle=40, weighted=True, uv_scale=0.5, merge=0.0005)
    r1, r2 = RATIOS.get(name, (0.5, 0.25))
    if name in HAND_LODS:
        lods = [o]
        for i in (1, 2):
            mbi = MB(); HAND_LODS[name](mbi, i)
            lods.append(finish(name + "_tmp%d" % i, mbi, PMATS, coll, smooth_angle=40, weighted=True, uv_scale=0.5, merge=0.0005))
    else:
        lods = [o, lod_copy(o, r1, 1), lod_copy(o, r2, 2)]
    fbx = export_lods(name, lods, OUT)
    colliders_save(name, cols)
    report[name] = {"tris": [tris(x) for x in lods], "fbx": rel(fbx), "dims": [round(v, 2) for v in o.dimensions]}
    lod0s[name] = o
    for x in lods[1:]:
        x.hide_render = True

sheet = lineup(lod0s, LOG_BLENDER + "/env_props.png", cols=3, res=(560, 440), yaw=-35, pitch=16, zoom=0.85, coll=coll)
result = {"pieces": report, "lineup": rel(sheet)}
