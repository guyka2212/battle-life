# md: nature set for the overgrown post-apocalyptic areas (Once Human mood, CS2-grounded scale).
#  SM_Rock_Large_01  : ~2.4 m chiselled boulder, moss material on the up-facing faces, pivot at base.
#  SM_Grass_Clump_01 : ~0.6 m grass tuft, 36 blades. Vertex colour for wind (linear):
#                      R = sway weight (0 at root -> 1 at tip), G = per-blade random phase 0..1, B = blade height 0..1, A = 1.
#                      Normals bent upward for soft foliage lighting; needs a double-sided material in Unity.
import mathutils.noise as noise
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/_bl_common.py", encoding="utf-8").read())

coll = begin("BL_Nature")
random.seed(7)

# ------------------------------------------------------------------ rock
M_ROCK = mat("M_Rock_Granite", (0.16, 0.152, 0.14), 0.0, 0.8)
M_MOSS = mat("M_Rock_Moss", (0.055, 0.095, 0.025), 0.0, 0.9)
# convex hull of scattered points = chunky, chiselled boulder silhouette
bm = bmesh.new()
pts = []
for i in range(70):
    d = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized()
    r = random.uniform(0.82, 1.0)
    pts.append(bm.verts.new((d.x * 1.2 * r, d.y * 0.9 * r, max(d.z, -0.45) * 0.85 * r)))
bmesh.ops.convex_hull(bm, input=pts)
for v in [v for v in bm.verts if not v.link_faces]:
    bm.verts.remove(v)
bm.normal_update()
# moss on the up-facing big facets (decided before subdividing so the caps follow the facets)
for f in bm.faces:
    f.material_index = 1 if (f.normal.z > 0.6 and f.calc_area() > 0.05) else 0
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
bmesh.ops.triangulate(bm, faces=bm.faces[:])
for v in bm.verts:
    p = v.co
    v.co = p + p.normalized() * (0.03 * noise.fractal(p * 3.0, 0.6, 2.0, 3) + 0.05 * noise.noise(p * 1.3))
for v in bm.verts:
    v.co.z += 0.36
rock = finish("SM_Rock_Large_01", bm, [M_ROCK, M_MOSS], coll, smooth_angle=24, weighted=False, uv_scale=0.5)

# ------------------------------------------------------------------ grass clump
M_GRASS = mat_vcol("M_Grass_Clump", (0.07, 0.12, 0.03), 0.0, 0.7, mix_color=(0.34, 0.42, 0.1))
M_GRASS.use_backface_culling = True   # geometry already has explicit back faces
mb = MB()
col = mb.bm.verts.layers.float_color.new("Col")   # add the layer before creating verts (adding it later invalidates refs)
blade_info = []
for i in range(36):
    a = random.uniform(0, math.tau)
    r = random.uniform(0.0, 0.22) ** 0.8
    base = Vector((math.cos(a) * r, math.sin(a) * r, -0.02))
    h = random.uniform(0.32, 0.68)
    lean = Vector((math.cos(a), math.sin(a), 0)) * random.uniform(0.05, 0.22) + \
        Vector((random.uniform(-0.06, 0.06), random.uniform(-0.06, 0.06), 0))
    tip = base + Vector((0, 0, h)) + lean * 0.5
    bend = lean * random.uniform(0.3, 0.8) + Vector((0, 0, -h * 0.15))
    verts = mb.cone_blades(base, tip, random.uniform(0.03, 0.055), 0, bend=bend, segs=4)
    blade_info.append((verts, base.z, h, random.random()))
bm = mb.bm
for verts, z0, h, phase in blade_info:
    zs = [v.co.z for v in verts]
    top = max(zs)
    for v in verts:
        t = max(0.0, (v.co.z - z0) / max(top - z0, 1e-4))
        v[col] = (t * t * 0.85 + t * 0.15, phase, h / 0.68, 1.0)
# explicit back faces (own verts) so the clump renders two-sided with any Unity material
for f in list(bm.faces):
    nv = []
    for v in f.verts:
        n = bm.verts.new(v.co)
        n[col] = v[col]
        nv.append(n)
    bf = bm.faces.new(nv[::-1])
    bf.material_index = f.material_index
bm.normal_update()
grass_me = bpy.data.meshes.new("SM_Grass_Clump_01")
# UVs: u = blade side, v = height (for an optional alpha/gradient texture)
uv = bm.loops.layers.uv.verify()
for f in bm.faces:
    for l in f.loops:
        l[uv].uv = (0.5, l.vert[col][0])
bm.to_mesh(grass_me)
bm.free()
grass_me.materials.append(M_GRASS)
for p in grass_me.polygons:
    p.use_smooth = True
# bend normals toward +Z (soft, card-like foliage lighting), keeping a bit of each side's own facing
cn = [None] * len(grass_me.loops)
for p in grass_me.polygons:
    n = p.normal
    for li in p.loop_indices:
        cn[li] = (Vector((n.x * 0.4, n.y * 0.4, 0.0)) + Vector((0, 0, 1.0))).normalized()
grass_me.normals_split_custom_set(cn)
grass_me.color_attributes.active_color = grass_me.color_attributes["Col"]
grass_me.color_attributes.render_color_index = 0
grass = bpy.data.objects.new("SM_Grass_Clump_01", grass_me)
coll.objects.link(grass)

# ------------------------------------------------------------------ renders + export
out = {}
st = Stage("SM_Rock_Large_01", coll, [rock])
st.shoot(LOG_BLENDER + "/SM_Rock_Large_01.png", yaw_deg=-30, pitch_deg=16)
st.turntable(LOG_BLENDER + "/SM_Rock_Large_01_turntable.png")
st.cleanup()
out["SM_Rock_Large_01"] = {"tris": tris(rock), "size": [round(v, 2) for v in rock.dimensions],
                           "fbx": rel(export_fbx([rock], ART + "/Environment/Nature/SM_Rock_Large_01.fbx"))}

# grass: a small patch of copies for the beauty shot
patch = [grass]
random.seed(3)
for i in range(8):
    c = grass.copy()
    c.location = (random.uniform(-0.9, 0.9), random.uniform(-0.6, 0.6), 0)
    c.rotation_euler.z = random.uniform(0, math.tau)
    s = random.uniform(0.8, 1.2); c.scale = (s, s, s)
    coll.objects.link(c); patch.append(c)
gm = mat("M_Preview_Dirt", (0.09, 0.075, 0.055), 0.0, 0.95)
st = Stage("SM_Grass_Clump_01", coll, patch, ground_mat=gm, floor_z=0.0)
st.shoot(LOG_BLENDER + "/SM_Grass_Clump_01.png", yaw_deg=-25, pitch_deg=20)
st.cleanup()
for c in patch[1:]:
    bpy.data.objects.remove(c, do_unlink=True)
out["SM_Grass_Clump_01"] = {"tris": tris(grass), "size": [round(v, 2) for v in grass.dimensions],
                            "vertex_colour": "R sway, G phase, B height",
                            "fbx": rel(export_fbx([grass], ART + "/Environment/Nature/SM_Grass_Clump_01.fbx", vcol=True))}
result = out
