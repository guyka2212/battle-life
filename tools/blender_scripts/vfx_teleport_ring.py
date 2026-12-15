# md: SM_VFX_TeleportRing - flat emissive blue ring for the teleport VFX (lies on the ground, pivot at centre).
# Main band: flat torus, outer radius 0.9 m. Plus a thin inner ring and 8 Forerunner-style outer arc segments.
# UVs: U runs once around the circumference (0..1, for scrolling/dissolve shaders), V across the band (0 inner -> 1 outer).
# Material slots: 0 M_VFX_Teleport_Core (bright), 1 M_VFX_Teleport_Soft (dimmer outer details).
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/_bl_common.py", encoding="utf-8").read())

NAME = "SM_VFX_TeleportRing"
coll = begin("BL_" + NAME)
M_CORE = mat("M_VFX_Teleport_Core", (0.0, 0.3, 1.0), 0.0, 0.2, emit=(0.0, 0.32, 1.0), strength=5.0)
M_SOFT = mat("M_VFX_Teleport_Soft", (0.0, 0.15, 0.7), 0.0, 0.3, emit=(0.0, 0.22, 1.0), strength=2.5)

bm = bmesh.new()
uvl = bm.loops.layers.uv.verify()


def band(r_in, r_out, z0, z1, a0=0.0, a1=math.tau, seg=96, mi=0, closed=True):
    """Rectangular-section band (flat torus) between radii, swept from a0 to a1."""
    prof = [(r_in, z0), (r_out, z0), (r_out, z1), (r_in, z1)]
    pv = [0.0, 1.0, 1.0, 0.0]  # V across the band
    n = seg if closed else seg + 1
    rings = []
    for i in range(n):
        a = a0 + (a1 - a0) * i / seg
        ca, sa = math.cos(a), math.sin(a)
        rings.append([bm.verts.new((r * ca, r * sa, z)) for r, z in prof])
    faces = []
    span = seg if closed else seg
    for i in range(span):
        j = (i + 1) % n if closed else i + 1
        for k in range(4):
            kk = (k + 1) % 4
            f = bm.faces.new((rings[i][k], rings[j][k], rings[j][kk], rings[i][kk]))
            f.material_index = mi
            u0, u1 = i / seg, (i + 1) / seg
            for l, (u, v) in zip(f.loops, ((u0, pv[k]), (u1, pv[k]), (u1, pv[kk]), (u0, pv[kk]))):
                l[uvl].uv = (u * (a1 - a0) / math.tau + a0 / math.tau, v)
            faces.append(f)
    if not closed:
        for ring in (rings[0], rings[-1]):
            f = bm.faces.new(ring)
            f.material_index = mi
            faces.append(f)
    return faces


band(0.68, 0.82, 0.0, 0.03, seg=96, mi=0)                 # main flat torus
band(0.55, 0.575, 0.0, 0.012, seg=96, mi=1)               # thin inner ring
for i in range(8):                                        # outer arc segments
    a = i * math.tau / 8
    band(0.87, 0.92, 0.0, 0.02, a + 0.06, a + math.tau / 8 - 0.06, seg=8, mi=1, closed=False)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
obj = finish(NAME, bm, [M_CORE, M_SOFT], coll, smooth_angle=30, weighted=False, keep_uv=True)

gm = mat("M_Preview_Dark", (0.02, 0.022, 0.03), 0.3, 0.35)
st = Stage(NAME, coll, [obj], ground_mat=gm, floor_z=0.0)
st.shoot(LOG_BLENDER + "/" + NAME + ".png", yaw_deg=-30, pitch_deg=35, zoom=0.85)
st.cleanup()
fbx = export_fbx([obj], ART + "/VFX/" + NAME + ".fbx")
result = {"object": NAME, "tris": tris(obj), "size": [round(v, 3) for v in obj.dimensions], "fbx": rel(fbx)}
