# md: ejected shell casings - SM_VFX_Casing_<9mm|556|12Gauge|Sniper>.fbx (8-sided lathes, ~60-130 tris each)
# Real dimensions (metres). Pivot = centre of the casing, long axis = Unity +Z (Blender -Y), mouth towards +Z.
# Shared material M_VFX_Casing with a 512 atlas:
#   T_VFX_Casing_BaseColor.png (sRGB)  /  T_VFX_Casing_Mask.png (HDRP Lit mask: R metal, G AO, B detail, A smoothness)
#   atlas: U 0-0.5 brass body (V base->mouth) | U 0.5-1, V 0.5-1 red plastic hull | U 0.5-0.75, V 0-0.5 head stamp + primer
#          | U 0.75-1, V 0-0.5 sooty interior
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/_bl_vfx.py", encoding="utf-8").read())

OUT = VFX + "/Casings"
T = 512
SEG = 8

# ------------------------------------------------------------------ atlas textures
x, y = grid(T)
u = (x + 1) / 2; v = (1 - y) / 2        # u right, v DOWN in image rows -> convert: image row 0 = V 1
V = 1 - v
rng = np.random.default_rng(5)
scr = noise2(T, 2, 6, 3)
scr = np.repeat(scr[:: 16, :], 16, axis=0)[:T]          # vertical streak scratches along the casing
fine = noise2(T, 60, 7, 2)
base = np.zeros((T, T, 3), np.float32); metal = np.zeros((T, T)); smooth = np.zeros((T, T)); ao = np.ones((T, T))
# brass body (U<0.5): V 0 base .. 1 mouth; soot toward the mouth, slightly darker extractor area
brass = np.array((0.78, 0.58, 0.26)); brass_dk = np.array((0.5, 0.34, 0.14))
bb = (u < 0.5)
t_soot = sstep(0.75, 1.0, V)
cb = brass[None, None] * (0.9 + 0.12 * scr[..., None] + 0.05 * fine[..., None])
cb = lerp(cb, brass_dk[None, None], (t_soot * 0.55)[..., None])
cb = lerp(cb, brass_dk[None, None], (sstep(0.06, 0.0, V) * 0.4)[..., None])
base = np.where(bb[..., None], cb, base)
metal = np.where(bb, 1.0, metal); smooth = np.where(bb, 0.72 - 0.25 * t_soot - 0.1 * fine, smooth)
# red hull (U>0.5, V>0.5): ribbed plastic
hull = (u >= 0.5) & (V >= 0.5)
rib = 0.5 + 0.5 * np.cos(u * math.tau * 24)
ch = np.array((0.46, 0.04, 0.035))[None, None] * (0.85 + 0.12 * rib[..., None] + 0.06 * fine[..., None])
ch = lerp(ch, np.array((0.35, 0.03, 0.03))[None, None], (sstep(0.9, 1.0, V) * 0.6)[..., None])   # crimp shading
base = np.where(hull[..., None], ch, base); smooth = np.where(hull, 0.35, smooth)
# head stamp + primer disc, centred (0.625, 0.25), radius 0.12
hs = (u >= 0.5) & (u < 0.75) & (V < 0.5)
dr = np.sqrt((u - 0.625) ** 2 + (V - 0.25) ** 2) / 0.12
chs = brass[None, None] * (0.85 + 0.1 * fine[..., None])
ring = np.exp(-((dr - 0.62) / 0.05) ** 2)
chs = lerp(chs, brass_dk[None, None], (ring * 0.6)[..., None])                         # stamp ring
chs = lerp(chs, np.array((0.62, 0.6, 0.58))[None, None], sstep(0.33, 0.3, dr)[..., None])  # nickel primer
chs = lerp(chs, np.array((0.2, 0.18, 0.16))[None, None], sstep(0.08, 0.05, dr)[..., None])  # firing pin dent
base = np.where(hs[..., None], chs, base); metal = np.where(hs, 1.0, metal); smooth = np.where(hs, 0.6, smooth)
ao = np.where(hs, 1 - ring * 0.4 - sstep(0.08, 0.05, dr) * 0.5, ao)
# interior
inn = (u >= 0.75) & (V < 0.5)
base = np.where(inn[..., None], np.array((0.06, 0.05, 0.04))[None, None], base)
metal = np.where(inn, 0.6, metal); smooth = np.where(inn, 0.2, smooth); ao = np.where(inn, 0.3, ao)
save_png(np.clip(base, 0, 1), OUT + "/T_VFX_Casing_BaseColor.png")
save_png(np.stack([metal, ao, np.zeros_like(ao), np.clip(smooth, 0, 1)], -1), OUT + "/T_VFX_Casing_Mask.png")

# ------------------------------------------------------------------ meshes
BRASS, HULL = 0, 1
CAL = {
    # profile: (radius, z, region) from base (z=0) to mouth; region = which atlas strip the band ABOVE uses
    "9mm": dict(L=0.0192, inner=0.0044, depth=0.012, prof=[
        (0.00498, 0.0, BRASS), (0.00498, 0.0009, BRASS), (0.0042, 0.0012, BRASS), (0.0042, 0.0017, BRASS),
        (0.00495, 0.0021, BRASS), (0.00482, 0.0192, BRASS)]),
    "556": dict(L=0.0447, inner=0.0029, depth=0.03, prof=[
        (0.00478, 0.0, BRASS), (0.00478, 0.0011, BRASS), (0.0042, 0.0016, BRASS),
        (0.00477, 0.0029, BRASS), (0.0045, 0.0365, BRASS), (0.00314, 0.0396, BRASS), (0.00314, 0.0447, BRASS)]),
    "12Gauge": dict(L=0.0700, inner=None, depth=0.0, prof=[
        (0.0112, 0.0, BRASS), (0.0112, 0.0014, BRASS), (0.0106, 0.0018, BRASS), (0.0106, 0.016, BRASS),
        (0.0102, 0.0165, HULL), (0.0102, 0.066, HULL), (0.0088, 0.0700, HULL)]),
    "Sniper": dict(L=0.0693, inner=0.0043, depth=0.045, prof=[
        (0.0075, 0.0, BRASS), (0.0075, 0.0015, BRASS), (0.0062, 0.0022, BRASS),
        (0.00745, 0.004, BRASS), (0.0069, 0.0545, BRASS), (0.0047, 0.059, BRASS), (0.0047, 0.0693, BRASS)]),
}
casing_mat = tex_mat("M_VFX_Casing", OUT + "/T_VFX_Casing_BaseColor.png", metal=1.0, rough=0.3)

clear_scene()
coll = new_coll("BL_VFX_Casings")
objs = {}
for name, c in CAL.items():
    L = c["L"]
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
    P = lambda r, z, k: Vector((r * math.cos(k * math.tau / SEG), -(z - L / 2), r * math.sin(k * math.tau / SEG)))
    prof = c["prof"]
    hull_z0 = next((z for r, z, g in prof if g == HULL), L)
    rings = [[bm.verts.new(P(r, z, k)) for k in range(SEG)] for r, z, g in prof]

    def uv_of(i, k, region):
        r, z, g = prof[i]
        a = k / SEG
        if region == HULL:
            return (0.5 + 0.5 * a, 0.5 + 0.5 * max(0.0, (z - hull_z0) / (L - hull_z0)))
        return (0.5 * a, z / L)

    for i in range(len(prof) - 1):
        region = prof[i + 1][2]
        for k in range(SEG):
            k2 = (k + 1) % SEG
            f = bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            for l, (ii, kk) in zip(f.loops, ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))):
                l[uvl].uv = uv_of(ii, kk, region)
    # base cap with head stamp mapping
    rmax = prof[0][0]
    f = bm.faces.new(rings[0][::-1])
    for l in f.loops:
        co = l.vert.co
        l[uvl].uv = (0.625 + 0.118 * co.x / rmax, 0.25 + 0.118 * co.z / rmax)
    # mouth: open with interior wall + floor (brass), or folded crimp (shotgun)
    top = rings[-1]
    if c["inner"]:
        zi = L; zf = L - c["depth"]
        rin = [bm.verts.new(P(c["inner"], zi, k)) for k in range(SEG)]
        rfl = [bm.verts.new(P(c["inner"], zf, k)) for k in range(SEG)]
        for k in range(SEG):
            k2 = (k + 1) % SEG
            f = bm.faces.new((top[k], top[k2], rin[k2], rin[k]))               # lip
            for l, uvv in zip(f.loops, ((k / SEG * 0.5, 0.99), ((k + 1) / SEG * 0.5, 0.99), ((k + 1) / SEG * 0.5, 1.0), (k / SEG * 0.5, 1.0))):
                l[uvl].uv = uvv
            f = bm.faces.new((rin[k], rin[k2], rfl[k2], rfl[k]))               # interior wall
            for l, uvv in zip(f.loops, ((0.76 + 0.23 * k / SEG, 0.45), (0.76 + 0.23 * (k + 1) / SEG, 0.45), (0.76 + 0.23 * (k + 1) / SEG, 0.05), (0.76 + 0.23 * k / SEG, 0.05))):
                l[uvl].uv = uvv
        f = bm.faces.new(rfl)
        for l in f.loops:
            l[uvl].uv = (0.875, 0.25)
    else:
        ctr = bm.verts.new(P(0.0, L - 0.004, 0))                                 # star crimp dips inward
        for k in range(SEG):
            k2 = (k + 1) % SEG
            f = bm.faces.new((top[k], top[k2], ctr))
            for l, uvv in zip(f.loops, ((0.5 + 0.5 * k / SEG, 0.995), (0.5 + 0.5 * (k + 1) / SEG, 0.995), (0.5 + 0.5 * (k + 0.5) / SEG, 0.93))):
                l[uvl].uv = uvv
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for e in bm.edges:
        e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(60)
    o = mesh_obj("SM_VFX_Casing_" + name, bm, [casing_mat], coll, smooth=True)
    objs[name] = o

res = {}
for name, o in objs.items():
    p = export_fbx([o], OUT + "/SM_VFX_Casing_%s.fbx" % name)
    res[name] = dict(tris=tri_count(o), dims_mm=[round(d * 1000, 2) for d in o.dimensions], fbx=os.path.getsize(p))
result = res
