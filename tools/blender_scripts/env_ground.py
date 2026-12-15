# md: art_env group 1 - ground. Three 4x4 m terrain tiles (cracked concrete, dirt + gravel, grass/dirt blend) with seamless
# 1024 px textures repeating every 2 m, and a worn sci-fi floor plate 4x4 m (+ hazard-stripe variant) with a unique 2048 px
# texture that replaces SM_Kit_Floor_4x4's flat look (same size/pivot: walk surface at z = 0, centred, 0.2 m thick).
# Terrain tiles have edges pinned to z = 0 (seamless neighbours) and a 0.15 m skirt. HDRP textures: BaseColor, MaskMap, Normal.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_tex.py", encoding="utf-8").read())

OUTD = ART + "/Environment/Ground"
TEXD = OUTD + "/Textures"
coll = begin("BL_Env_Ground")
res_ = {}


def write_set(tag, color, h, metal, smooth, nstrength, detail=None):
    n = h.shape[0]
    ao = cavity_ao(h, px=max(3, n // 256), k=4.0)
    color = color * (0.72 + 0.28 * ao[..., None])
    mask = np.stack([metal, ao, np.ones_like(h) if detail is None else detail, np.clip(smooth, 0, 1)], -1)
    ib = save(TEXD + "/T_%s_BaseColor.png" % tag, np.clip(color, 0, 1))
    im = save(TEXD + "/T_%s_MaskMap.png" % tag, mask, data=True)
    inn = save(TEXD + "/T_%s_Normal.png" % tag, normal_from_height(h, nstrength), data=True)
    return hdrp_mat("M_" + tag, ib, im, inn)


# ------------------------------------------------------------------ textures (seamless, 2 m per repeat)
N = 1024
X = np.arange(N)
edge = np.minimum(X, N - X)
joint = np.maximum(sstep(4.0, 1.5, edge)[None, :], sstep(4.0, 1.5, edge)[:, None])   # saw-cut joint every 2 m

# cracked concrete
v1 = fbm(N, 2.2, 1, lo=1, hi=18); v2 = fbm(N, 1.0, 2, lo=60)
cr = cracks(N, 3, freq=3.2, width=0.018, density=0.68, detail=False)
stain = sstep(0.55, 0.85, fbm(N, 2.6, 4, lo=1, hi=6) * 0.5 + 0.5)
sp, sid = stamps(N, 2500, 1.2, 3.2, 5)
pits = sstep(0.72, 0.9, fbm(N, 0.8, 6, lo=80) * 0.5 + 0.5)
h = 0.12 * v1 + 0.06 * v2 + 0.12 * sp - 1.0 * cr - 0.8 * joint - 0.25 * pits
c = col((0.47, 0.46, 0.44), N) * (1 + 0.13 * v1 + 0.05 * v2)[..., None]
c = mix(c, c * np.array([0.98, 1.0, 1.04]) * 1.12, (sp > 0.05) * 0.5)
c = mix(c, c * np.array([0.62, 0.6, 0.57]), stain * 0.75)
c = mix(c, col((0.13, 0.12, 0.11), N), np.maximum(cr, joint * 0.8))
c = mix(c, c * 0.8, pits * 0.6)
M_CON = write_set("Ground_Concrete", c, h, np.zeros((N, N)), 0.3 + 0.07 * v1 + 0.12 * stain - 0.2 * cr, 3.0)

# dirt with gravel
v1 = fbm(N, 2.4, 11, lo=1, hi=20); v2 = fbm(N, 1.2, 12, lo=50); clod = fbm(N, 1.6, 13, lo=20, hi=90)
gm = sstep(-0.35, 0.3, fbm(N, 2.4, 14, lo=1, hi=8))
gh, gid = stamps(N, 4200, 2.5, 10.0, 15)
rng = np.random.default_rng(16)
pal = np.concatenate([[[0, 0, 0]], np.array([(0.34, 0.32, 0.3), (0.42, 0.39, 0.34), (0.27, 0.26, 0.25), (0.4, 0.35, 0.28),
                                              (0.46, 0.44, 0.41)])[rng.integers(0, 5, 4200)] * rng.uniform(0.8, 1.15, (4200, 1))])
keep = (gm > rng.uniform(0, 1, 4201)[gid]) & (gid > 0)
gh = gh * keep
dirt = col((0.33, 0.255, 0.18), N) * (1 + 0.16 * v1 + 0.07 * v2 + 0.1 * clod)[..., None]
dirt = mix(dirt, dirt * 0.72, sstep(0.3, 0.8, v1 * 0.5 + 0.5) * 0.6)                     # damp patches
stone = pal[gid] * (0.75 + 0.35 * gh)[..., None]
c = mix(dirt, stone, sstep(0.02, 0.12, gh))
h = 0.25 * v1 + 0.1 * v2 + 0.25 * clod + 1.0 * gh
sm = np.where(gh > 0.05, 0.38, 0.12 + 0.05 * v2)
M_DIRT = write_set("Ground_DirtGravel", c, h, np.zeros((N, N)), sm, 2.5)

# grass / dirt blend
v1 = fbm(N, 2.4, 21, lo=1, hi=20); v2 = fbm(N, 1.0, 22, lo=60)
g = sstep(-0.15, 0.3, fbm(N, 2.4, 23, lo=1, hi=10) + 0.25 * fbm(N, 1.4, 24, lo=20, hi=80))
bl = (fbm(N, 0.9, 25, lo=70, aniso=(1, 5)) + fbm(N, 0.9, 26, lo=70, aniso=(5, 1)) + fbm(N, 0.9, 27, lo=90)) / 3
bl = bl / (np.abs(bl).max() + 1e-9)
dry = sstep(0.2, 0.7, fbm(N, 2.5, 28, lo=2, hi=12) * 0.5 + 0.5)
gh2, gid2 = stamps(N, 700, 2.0, 7.0, 29)
dirt = col((0.36, 0.28, 0.19), N) * (1 + 0.15 * v1 + 0.06 * v2)[..., None]
dirt = mix(dirt, col((0.5, 0.48, 0.44), N) * (0.8 + 0.3 * gh2)[..., None], sstep(0.02, 0.1, gh2) * (1 - g))
grass = mix(col((0.08, 0.14, 0.03), N), col((0.32, 0.38, 0.12), N), np.clip(bl * 1.6 + 0.5, 0, 1))
grass = mix(grass, col((0.42, 0.38, 0.17), N) * (0.85 + 0.3 * bl)[..., None], dry * 0.7)
cov = np.clip(g * (0.7 + 0.9 * bl) + 0.25 * sstep(0.3, 0.6, bl) * sstep(0.1, 0.4, g + 0.2), 0, 1)
c = mix(dirt, grass, cov)
h = 0.2 * v1 + 0.5 * cov * (bl * 0.5 + 0.5) + 0.6 * gh2 * (1 - g)
M_GRASS = write_set("Ground_GrassDirt", c, h, np.zeros((N, N)), 0.14 + 0.12 * cov, 2.2)


# ------------------------------------------------------------------ sci-fi floor plate (unique 2048 px over 4x4 m)
def floor_texture(hazard):
    n = 2048
    xs = (np.arange(n) + 0.5) / n * 4 - 2
    Xm, Ym = np.meshgrid(xs, xs)
    B = 1.88                                                     # inner edge of the outer frame
    frame = (np.abs(Xm) > B) | (np.abs(Ym) > B)
    dseam = np.minimum(np.minimum(np.abs(Xm), np.abs(Ym)), np.minimum(B - np.abs(Xm), B - np.abs(Ym)))
    dseam = np.where(frame, np.minimum(np.abs(np.abs(Xm) - B), np.abs(np.abs(Ym) - B)), dseam)
    h = -1.0 * sstep(0.011, 0.005, dseam)
    # sub panel inset line 0.09 m inside each panel
    px_, py_ = np.abs(Xm) % 1.0, np.abs(Ym) % 1.0
    lx = np.abs(np.abs(Xm) - 0.94); ly = np.abs(np.abs(Ym) - 0.94)
    inner = np.minimum(np.minimum(np.abs(np.abs(Xm) - 0.09), np.abs(np.abs(Ym) - 0.09)), np.minimum(lx, ly))
    inner = np.where(((np.abs(Xm) > 0.09) & (np.abs(Xm) < 1.79) & (np.abs(Ym) > 0.09) & (np.abs(Ym) < 1.79)) & ~frame,
                     np.minimum(np.minimum(np.abs(Xm) - 0.09, 1.79 - np.abs(Xm)), np.minimum(np.abs(Ym) - 0.09, 1.79 - np.abs(Ym))), 1.0)
    inset = (inner < 1.0) & ~frame
    h -= 0.35 * sstep(0.006, 0.002, inner)
    # tread: diamond plate in two diagonal panels, lengthwise ribs in the other two
    diag = (Xm * Ym > 0) & inset
    a = 2 * np.pi / 0.05
    dia = np.clip((np.abs(np.sin(a * (Xm + Ym) * 0.5)) * np.abs(np.sin(a * (Xm - Ym) * 0.5))) * 3 - 1.8, 0, 1)
    rib = sstep(0.35, 0.65, np.abs(np.sin(np.pi * Xm / 0.15)))
    h += np.where(diag, 0.35 * dia, 0) + np.where(inset & ~diag, 0.18 * (1 - rib), 0)
    # bolts
    for bx in (-1.82, -1.05, -0.14, 0.14, 1.05, 1.82):
        for by in (-1.82, -1.05, -0.14, 0.14, 1.05, 1.82):
            if (abs(bx) in (1.82,) or abs(by) in (1.82,)) or (abs(bx) == 0.14 and abs(by) == 0.14):
                d = np.hypot(Xm - bx, Ym - by)
                h += 0.6 * np.sqrt(np.clip(1 - (d / 0.016) ** 2, 0, 1)) - 0.3 * sstep(0.0195, 0.017, d) * (d > 0.016)
    v1 = fbm(n, 2.4, 41, lo=1, hi=24); v2 = fbm(n, 1.0, 42, lo=80)
    scuff = sstep(0.25, 0.75, (fbm(n, 1.4, 43, lo=6, hi=120, aniso=(1, 9)) + fbm(n, 1.4, 44, lo=6, hi=120, aniso=(9, 1))) * 0.5 + 0.5)
    scr = sstep(0.93, 0.985, 1 - np.abs(fbm(n, 1.2, 45, lo=20, hi=400, aniso=(1, 12))))
    scr = np.maximum(scr, sstep(0.93, 0.985, 1 - np.abs(fbm(n, 1.2, 46, lo=20, hi=400, aniso=(12, 1)))))
    scr *= sstep(0.0, 0.5, fbm(n, 2.0, 47, lo=2, hi=10))
    hn = h.copy()
    edgew = sstep(0.03, 0.006, np.minimum(dseam, np.where(inset, inner, 1))) * sstep(-0.2, 0.4, fbm(n, 1.8, 48, lo=8, hi=200))
    wear = np.clip(np.maximum(edgew, scr) + np.where(diag, sstep(0.25, 0.6, dia) * 0.6, 0), 0, 1)
    grime = sstep(-0.1, 0.6, blur(np.clip(-h, 0, 1), 6) * 3 + 0.3 * v1)
    paint = np.where(frame[..., None], np.array([0.15, 0.16, 0.18]), np.array([0.27, 0.3, 0.34]))
    paint = paint * (1 + 0.08 * v1 + 0.03 * v2)[..., None]
    paint = mix(paint, paint * 1.25, scuff * 0.45)
    if hazard:
        band = (Ym > 1.38) & (Ym < 1.80) & (np.abs(Xm) < 1.8)
        st = ((Xm + Ym) / 0.28) % 1.0 < 0.5
        hz = np.where(st[..., None], np.array([0.86, 0.6, 0.04]), np.array([0.035, 0.035, 0.04]))
        chip = sstep(0.35, 0.6, fbm(n, 1.6, 49, lo=10, hi=200) * 0.5 + 0.5) * 0.5 + scuff * 0.35
        paint = np.where(band[..., None], mix(hz * (1 + 0.08 * v1)[..., None], paint, chip), paint)
        h += np.where(band, 0.04, 0)
    bare = np.array([0.58, 0.59, 0.6]) * (1 + 0.1 * v2)[..., None]
    c = mix(paint, bare, wear)
    c = mix(c, col((0.1, 0.085, 0.07), n), grime * 0.75)
    metal = 0.1 + 0.9 * wear
    smooth = 0.42 + 0.12 * scuff + 0.25 * wear - 0.3 * grime + 0.04 * v2
    return c, h + 0.02 * v2, metal, smooth


M_FLOOR = {}
for hz, tag in ((False, "Floor_SciFiPlate"), (True, "Floor_SciFiPlate_Hazard")):
    c, h, m_, s_ = floor_texture(hz)
    M_FLOOR[hz] = write_set(tag, c, h, m_, s_, 6.0)


# ------------------------------------------------------------------ meshes
def tile_mesh(name, matl, amp, seed, seg=16):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
    S = 4.0
    grid = {}
    for i in range(seg + 1):
        for j in range(seg + 1):
            x, y = -2 + S * i / seg, -2 + S * j / seg
            edge_f = min(1.0, min(2 - abs(x), 2 - abs(y)) / 0.6)
            z = 0.0
            if amp > 0:
                p = Vector((x, y, 0)) * 0.45
                z = amp * edge_f * (noise.noise(p + Vector((seed, 0, 0))) + 0.4 * noise.noise(p * 3.1))
            grid[(i, j)] = bm.verts.new((x, y, z))
    for i in range(seg):
        for j in range(seg):
            f = bm.faces.new((grid[(i, j)], grid[(i + 1, j)], grid[(i + 1, j + 1)], grid[(i, j + 1)]))
            for l in f.loops:
                l[uvl].uv = ((l.vert.co.x + 2) / 2, (l.vert.co.y + 2) / 2)
    # skirt
    ring = [grid[(i, 0)] for i in range(seg)] + [grid[(seg, j)] for j in range(seg)] + \
           [grid[(i, seg)] for i in range(seg, 0, -1)] + [grid[(0, j)] for j in range(seg, 0, -1)]
    low = [bm.verts.new((v.co.x, v.co.y, -0.15)) for v in ring]
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]
        f = bm.faces.new((b, a, low[k], low[(k + 1) % len(ring)]))
        for l in f.loops:
            t = l.vert.co.x + l.vert.co.y
            l[uvl].uv = (t / 2, l.vert.co.z / 2)
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z < -0.5 or (abs(f.normal.z) < 0.5 and f.calc_center_median().length < 1.9):
            f.normal_flip()
    import mathutils
    return finish(name, bm, [matl], coll, smooth_angle=60, weighted=False, keep_uv=True)


import mathutils.noise as noise
objs = {}
objs["SM_Env_Ground_Concrete_4x4"] = tile_mesh("SM_Env_Ground_Concrete_4x4", M_CON, 0.008, 1)
objs["SM_Env_Ground_DirtGravel_4x4"] = tile_mesh("SM_Env_Ground_DirtGravel_4x4", M_DIRT, 0.035, 2)
objs["SM_Env_Ground_GrassDirt_4x4"] = tile_mesh("SM_Env_Ground_GrassDirt_4x4", M_GRASS, 0.04, 3)


def plate(name, matl):
    mb = MB()
    mb.box((0, 0, -0.1), (4.0, 4.0, 0.2), 0, bevel=0.012)
    bm = mb.bm
    uvl = bm.loops.layers.uv.verify()
    bm.normal_update()
    for f in bm.faces:
        nz = f.normal.z
        for l in f.loops:
            co = l.vert.co
            if nz > 0.5:
                l[uvl].uv = ((co.x + 2) / 4, (co.y + 2) / 4)
            else:                                                # sides / bevels -> dark outer frame strip
                t = (co.x if abs(f.normal.y) > abs(f.normal.x) else co.y)
                l[uvl].uv = ((t + 2) / 4, 0.004 + (co.z + 0.2) / 0.2 * 0.022)
    return finish(name, bm, [matl], coll, smooth_angle=40, weighted=True, keep_uv=True)


objs["SM_Env_FloorPlate_4x4"] = plate("SM_Env_FloorPlate_4x4", M_FLOOR[False])
objs["SM_Env_FloorPlate_4x4_Hazard"] = plate("SM_Env_FloorPlate_4x4_Hazard", M_FLOOR[True])

# ------------------------------------------------------------------ renders + export
tiles = []
for n_, o in objs.items():
    st = Stage(n_, coll, [o], floor_z=-0.3)
    tiles.append(st.shoot(LOG_BLENDER + "/_g_%s.png" % n_, yaw_deg=-28, pitch_deg=38, res=(640, 480), zoom=0.62))
    st.cleanup()
# close-up of the plate corner / hazard band
o = objs["SM_Env_FloorPlate_4x4_Hazard"]
st = Stage("close", coll, [o], floor_z=-0.3)
tiles.append(st.shoot(LOG_BLENDER + "/_g_close.png", yaw_deg=-20, pitch_deg=30, res=(640, 480), dist=1.6, target=Vector((1.2, 1.4, 0))))
st.cleanup()
sheet = stitch(tiles, LOG_BLENDER + "/env_ground.png", cols=3)
for p in tiles:
    os.remove(p)
out = {}
for n_, o in objs.items():
    out[n_] = {"tris": tris(o), "fbx": rel(export_static([o], OUTD + "/" + n_ + ".fbx"))}
result = {"pieces": out, "lineup": rel(sheet), "textures": sorted(os.listdir(TEXD))}
