# md: SK_Zombie_Walker - rigged zombie walker base mesh (Once Human grotesque: gaunt limbs, swollen belly and
# right arm, flesh growths on the back, bone spurs from the shoulder blades, torn trousers). ~1.8 m tall, A-pose,
# faces Blender -Y (Unity +Z). Skeleton uses Unity Humanoid bone names so Avatar auto-mapping works.
# Mesh: skin-modifier skeleton + subdivision, baked; weights = smooth nearest-bone falloff (2 influences, normalised).
import mathutils.noise as noise
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/_bl_common.py", encoding="utf-8").read())

NAME = "SK_Zombie_Walker"
coll = begin("BL_" + NAME)
random.seed(11)
M_SKIN = mat("M_Zombie_Skin", (0.15, 0.17, 0.12), 0.0, 0.6)
M_CLOTH = mat("M_Zombie_Cloth", (0.05, 0.045, 0.04), 0.0, 0.92)
M_FLESH = mat("M_Zombie_Flesh", (0.28, 0.03, 0.03), 0.0, 0.35, coat=0.6)
M_BONE = mat("M_Zombie_Bone", (0.55, 0.5, 0.4), 0.0, 0.5)
M_GLOW = mat("M_Zombie_Pustule", (0.55, 0.75, 0.1), 0.0, 0.3, emit=(0.5, 0.9, 0.05), strength=3.0)
MATS = [M_SKIN, M_CLOTH, M_FLESH, M_BONE, M_GLOW]
SKIN, CLOTH, FLESH, BONE, GLOW = range(5)

# ---------------------------------------------------------------- skeleton (Humanoid names)
B = {
    "Hips": ((0, 0.0, 0.96), (0, 0.0, 1.08), None),
    "Spine": ((0, 0.0, 1.08), (0, 0.01, 1.26), "Hips"),
    "Chest": ((0, 0.01, 1.26), (0, 0.02, 1.44), "Spine"),
    "Neck": ((0, 0.02, 1.48), (0, 0.0, 1.58), "Chest"),
    "Head": ((0, 0.0, 1.58), (0, -0.02, 1.8), "Neck"),
}
for s, n in ((1, "Left"), (-1, "Right")):
    B[n + "Shoulder"] = ((s * 0.03, 0.02, 1.43), (s * 0.17, 0.03, 1.45), "Chest")
    B[n + "UpperArm"] = ((s * 0.17, 0.03, 1.45), (s * 0.416, 0.03, 1.224), n + "Shoulder")
    B[n + "LowerArm"] = ((s * 0.416, 0.03, 1.224), (s * 0.628, 0.0, 1.012), n + "UpperArm")
    B[n + "Hand"] = ((s * 0.628, 0.0, 1.012), (s * 0.77, -0.02, 0.87), n + "LowerArm")
    B[n + "UpperLeg"] = ((s * 0.1, 0.0, 0.93), (s * 0.11, -0.01, 0.52), "Hips")
    B[n + "LowerLeg"] = ((s * 0.11, -0.01, 0.52), (s * 0.12, 0.02, 0.09), n + "UpperLeg")
    B[n + "Foot"] = ((s * 0.12, 0.02, 0.09), (s * 0.12, -0.1, 0.03), n + "LowerLeg")
    B[n + "Toes"] = ((s * 0.12, -0.1, 0.03), (s * 0.12, -0.19, 0.02), n + "Foot")

arm_data = bpy.data.armatures.new(NAME + "_Rig")
rig = bpy.data.objects.new(NAME + "_Rig", arm_data)
coll.objects.link(rig)
vl = bpy.context.view_layer
for o in vl.objects:
    o.select_set(False)
rig.select_set(True)
vl.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = {}
for n, (h, t, p) in B.items():
    bone = arm_data.edit_bones.new(n)
    bone.head, bone.tail = Vector(h), Vector(t)
    bone.roll = 0.0
    eb[n] = bone
for n, (h, t, p) in B.items():
    if p:
        eb[n].parent = eb[p]
        eb[n].use_connect = (Vector(B[p][1]) - Vector(h)).length < 1e-4
bpy.ops.object.mode_set(mode='OBJECT')

# ---------------------------------------------------------------- body via skin modifier
pts, rad, edges = [], [], []
def P(co, r):
    pts.append(co); rad.append(r if isinstance(r, tuple) else (r, r)); return len(pts) - 1
pel = P((0, 0.0, 0.94), (0.15, 0.11))
bel = P((0, -0.025, 1.1), (0.16, 0.15))        # swollen belly
che = P((0, 0.01, 1.3), (0.16, 0.105))
upc = P((0, 0.025, 1.44), (0.11, 0.085))
nek = P((0, 0.02, 1.53), (0.05, 0.05))
hb = P((0, 0.0, 1.6), (0.07, 0.08))
hm = P((0, -0.01, 1.69), (0.085, 0.1))
ht = P((0, 0.005, 1.77), (0.06, 0.07))
jaw = P((0, -0.075, 1.585), (0.045, 0.035))   # slack jaw
edges += [(pel, bel), (bel, che), (che, upc), (upc, nek), (nek, hb), (hb, hm), (hm, ht), (hb, jaw)]
for s in (1, -1):
    big = 1.35 if s < 0 else 1.0                 # swollen right arm
    sh = P((s * 0.17, 0.03, 1.45), 0.055)
    el = P((s * 0.416, 0.03, 1.224), 0.036 * big)
    fa = P((s * 0.52, 0.02, 1.12), 0.042 * big)
    wr = P((s * 0.628, 0.0, 1.012), 0.028 * big)
    ha = P((s * 0.69, -0.01, 0.95), (0.045 * big, 0.02 * big))
    fi = P((s * 0.77, -0.02, 0.87), (0.03 * big, 0.012))
    hp = P((s * 0.1, 0.0, 0.9), 0.08)
    th = P((s * 0.105, -0.005, 0.72), 0.062)
    kn = P((s * 0.11, -0.01, 0.52), 0.045)
    ca = P((s * 0.115, 0.01, 0.32), 0.045)
    an = P((s * 0.12, 0.02, 0.1), 0.035)
    to = P((s * 0.12, -0.15, 0.035), (0.042, 0.03))
    edges += [(upc, sh), (sh, el), (el, fa), (fa, wr), (wr, ha), (ha, fi),
              (pel, hp), (hp, th), (th, kn), (kn, ca), (ca, an), (an, to)]
sk_me = bpy.data.meshes.new(NAME + "_skel")
sk_me.from_pydata(pts, edges, [])
sk = bpy.data.objects.new(NAME + "_skel", sk_me)
coll.objects.link(sk)
skin = sk.modifiers.new("Skin", 'SKIN')
skin.branch_smoothing = 0.6
skin.use_smooth_shade = True
for i, r in enumerate(rad):
    sk_me.skin_vertices[0].data[i].radius = r
sk_me.skin_vertices[0].data[pel].use_root = True
sub = sk.modifiers.new("Sub", 'SUBSURF')
sub.levels = 2
sub.render_levels = 2
dg = bpy.context.evaluated_depsgraph_get()
body_me = bpy.data.meshes.new_from_object(sk.evaluated_get(dg))
bpy.data.objects.remove(sk, do_unlink=True)
bpy.data.meshes.remove(sk_me)

bm = bmesh.new()
bm.from_mesh(body_me)
bpy.data.meshes.remove(body_me)
# lumpy, emaciated skin: small noise along the normal
bm.normal_update()
for v in bm.verts:
    v.co += v.normal * (0.006 * noise.noise(v.co * 18.0) + 0.004 * noise.noise(v.co * 45.0))
# ribs: shallow horizontal ridges on the flanks of the chest
for v in bm.verts:
    x, y, z = v.co
    if 1.22 < z < 1.40 and abs(x) > 0.07 and y < 0.04:
        v.co += v.normal * 0.007 * max(0.0, math.sin((z - 1.22) * 110))
bm.normal_update()
# material regions
for f in bm.faces:
    c = f.calc_center_median()
    torso = abs(c.x) < 0.3
    hem = 0.4 + 0.07 * noise.noise(c * 9.0)               # ragged trouser hem
    if torso and hem < c.z < 1.0 + 0.04 * noise.noise(c * 7.0):
        f.material_index = CLOTH
        if noise.noise(c * 5.0 + Vector((3, 1, 2))) > 0.45:  # tears in the cloth show flesh
            f.material_index = FLESH
    elif torso and 1.0 < c.z < 1.45 and noise.noise(c * 4.0 + Vector((5, 5, 5))) > 0.3:
        f.material_index = FLESH                             # open wounds on the torso
    elif c.z > 1.55 and c.y < -0.07 and c.z < 1.6:
        f.material_index = FLESH                             # inside of the slack jaw

# growths on the upper back and the swollen right shoulder, some with glowing pustules
def blob(center, r, mi, squash=(1, 1, 1)):
    res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    for v in res["verts"]:
        d = v.co.copy()
        v.co = Vector((d.x * squash[0], d.y * squash[1], d.z * squash[2])) * (1 + 0.25 * noise.noise(d * 9 + Vector(center) * 3)) + Vector(center)
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mi
for c, r in (((0.05, 0.1, 1.38), 0.07), ((-0.06, 0.1, 1.3), 0.06), ((0.0, 0.11, 1.22), 0.05),
             ((-0.15, 0.06, 1.45), 0.06), ((0.08, 0.09, 1.47), 0.045), ((-0.5, 0.03, 1.15), 0.045)):
    blob(c, r, FLESH, (1.0, 0.75, 1.1))
for c, r in (((0.07, 0.16, 1.38), 0.018), ((-0.04, 0.15, 1.31), 0.015), ((-0.17, 0.1, 1.48), 0.016), ((-0.52, 0.06, 1.16), 0.014)):
    blob(c, r, GLOW)
# bone spurs from the shoulder blades
for s in (1, -1):
    for k, (dz, ln) in enumerate(((0.0, 0.13), (-0.07, 0.1), (-0.13, 0.07))):
        base = Vector((s * 0.09, 0.07, 1.42 + dz))
        dirv = Vector((s * 0.35, 1.0, 0.55)).normalized()
        m = Matrix.Translation(base + dirv * ln / 2) @ dirv.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        res = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.018, radius2=0.002, depth=ln, matrix=m)
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.material_index = BONE

# face: sunken sockets with glowing eyes, broken teeth in the slack jaw, brow ridge
for s in (1, -1):
    blob((s * 0.032, -0.082, 1.665), 0.02, FLESH, (1.2, 0.6, 0.8))
    blob((s * 0.032, -0.094, 1.665), 0.009, GLOW)
blob((0, -0.088, 1.69), 0.03, SKIN, (2.2, 0.6, 0.5))
for k in range(5):
    x = -0.024 + k * 0.012
    for zt, up in ((1.612, -1), (1.572, 1)):
        m = Matrix.Translation((x, -0.105 + abs(x) * 0.6, zt)) @ Matrix.Rotation(math.radians(0 if up > 0 else 180), 4, 'X')
        bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.005, radius2=0.0008,
                              depth=0.016 + random.uniform(-0.004, 0.006), matrix=m)
for f in bm.faces:
    if f.material_index == 0 and len(f.verts) == 4 and f.calc_area() < 2e-4 and f.calc_center_median().z > 1.55 and f.calc_center_median().y < -0.09:
        f.material_index = BONE
# claws: three long bony fingers per hand
for s in (1, -1):
    big = 1.35 if s < 0 else 1.0
    tip = Vector((s * 0.77, -0.02, 0.87))
    d = Vector((s * 0.142, -0.02, -0.142)).normalized()
    for k, off in enumerate((-0.022, 0.0, 0.022)):
        base = tip + Vector((0, off * big, 0)) - d * 0.02
        ln = (0.11 if k == 1 else 0.09) * big
        dirv = (d + Vector((0, off * 3, -0.25))).normalized()
        m = Matrix.Translation(base + dirv * ln / 2) @ dirv.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        res = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.011 * big, radius2=0.002, depth=ln, matrix=m)
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.material_index = BONE
# swollen belly growth
blob((0.04, -0.15, 1.08), 0.06, FLESH, (1.2, 0.6, 1.0))
blob((0.06, -0.19, 1.1), 0.012, GLOW)

body = finish(NAME, bm, MATS, coll, smooth_angle=80, weighted=False, uv_scale=2.0)
for p in body.data.polygons:
    p.use_smooth = True

# ---------------------------------------------------------------- weights: smooth nearest-bone falloff
def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * t)).length
bones = {n: (Vector(h), Vector(t)) for n, (h, t, _) in B.items()}
groups = {n: body.vertex_groups.new(name=n) for n in B}
for v in body.data.vertices:
    p = v.co
    cand = []
    for n, (a, b) in bones.items():
        if ("Left" in n and p.x < -0.02) or ("Right" in n and p.x > 0.02):
            continue
        if n.endswith("Shoulder") and p.z < 1.3:
            continue
        cand.append((seg_dist(p, a, b), n))
    cand.sort()
    top = cand[:2]
    ws = [1.0 / max(d, 0.01) ** 4 for d, _ in top]
    tot = sum(ws)
    for (d, n), w in zip(top, ws):
        groups[n].add([v.index], w / tot, 'REPLACE')
mod = body.modifiers.new("Armature", 'ARMATURE')
mod.object = rig
body.parent = rig

# ---------------------------------------------------------------- renders: rest A-pose + a zombie lurch pose
st = Stage(NAME, coll, [body])
st.shoot(LOG_BLENDER + "/" + NAME + ".png", yaw_deg=-28, pitch_deg=8, zoom=0.95)
st.turntable(LOG_BLENDER + "/" + NAME + "_turntable.png", views=(-28, 62, 152, 242), pitch=8, zoom=0.95)
pose = {"Spine": (18, 0, 0), "Chest": (12, 0, 6), "Neck": (-10, 0, -12), "Head": (-14, 8, 0),
        "LeftUpperArm": (0, 0, 0), "RightUpperArm": (0, 0, 0),
        "LeftLowerArm": (0, 0, 0), "RightLowerArm": (0, 0, 0)}
for pb in rig.pose.bones:
    pb.rotation_mode = 'XYZ'
for n, (x, y, z) in pose.items():
    rig.pose.bones[n].rotation_euler = (math.radians(x), math.radians(y), math.radians(z))
# arms reach forward: rotate upper arms about the world X axis via the bone's own frame
for n, sgn in (("LeftUpperArm", 1), ("RightUpperArm", -1)):
    pb = rig.pose.bones[n]
    pb.rotation_mode = 'QUATERNION'
    rest = pb.bone.matrix_local.to_3x3()
    world_q = Matrix.Rotation(math.radians(-55), 3, 'X') @ Matrix.Rotation(math.radians(-20 * sgn), 3, 'Y')
    pb.rotation_quaternion = (rest.inverted() @ world_q @ rest).to_quaternion()
for n in ("LeftLowerArm", "RightLowerArm"):
    pb = rig.pose.bones[n]
    pb.rotation_mode = 'QUATERNION'
    rest = pb.bone.matrix_local.to_3x3()
    pb.rotation_quaternion = (rest.inverted() @ Matrix.Rotation(math.radians(-25), 3, 'X') @ rest).to_quaternion()
bpy.context.view_layer.update()
st.shoot(LOG_BLENDER + "/" + NAME + "_posed.png", yaw_deg=-60, pitch_deg=8, zoom=0.95)
st.cleanup()
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = (1, 0, 0, 0)
    pb.rotation_euler = (0, 0, 0)
    pb.location = (0, 0, 0)

# ---------------------------------------------------------------- export (rig + skinned mesh)
path = ART + "/Characters/" + NAME + ".fbx"
os.makedirs(os.path.dirname(path), exist_ok=True)
for o in vl.objects:
    o.select_set(False)
rig.select_set(True); body.select_set(True); vl.objects.active = rig
bpy.ops.export_scene.fbx(
    filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH'},
    apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
    axis_forward='-Z', axis_up='Y', bake_space_transform=False,
    mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False,
    primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL',
    use_armature_deform_only=True, bake_anim=False, use_tspace=True)
result = {"mesh": NAME, "tris": tris(body), "bones": len(B), "height_m": round(body.dimensions.z, 3),
          "fbx": rel(path), "renders": [rel(LOG_BLENDER + "/" + NAME + s + ".png") for s in ("", "_turntable", "_posed")]}
