# md: first-person hip view of the shipped SK_FP_Arms + a rifle-class gun (FOV 78, eye at Socket_Camera, idle frame 0).
# Counts how much of each hand/arm the player can see, and compares their brightness under the same even light.
#   blender -b --factory-startup --python _headless.py -- fp_hand_check.py <out folder> ["[[right,up,forward],...]"]
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
import numpy as np
A = PROJECT + "/Assets/_BattleLife/Art/"
WPN = os.environ.get("BL_WPN") or A + "Models/Weapons"
OUT = SCRIPT_ARGS[0]; os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene; vl = bpy.context.view_layer
bpy.ops.import_scene.fbx(filepath=A + "Animations/SK_FP_Arms_Anims.fbx")
for o in list(bpy.context.selected_objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=A + "Models/Characters/SK_FP_Arms.fbx")
objs = list(bpy.context.selected_objects)
rig = next(o for o in objs if o.type == 'ARMATURE'); arms = next(o for o in objs if o.type == 'MESH')
sock = next(o for o in objs if o.name.startswith("Socket_Weapon")); scam = next(o for o in objs if o.name.startswith("Socket_Camera"))
rig.animation_data_create()


def tex(name, data=False):
    im = bpy.data.images.load(A + "Models/Characters/Textures/" + name + ".png", check_existing=True)
    if data: im.colorspace_settings.name = 'Non-Color'
    return im


def flat(name, c):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); o = nt.nodes.new("ShaderNodeOutputMaterial"); e.inputs[0].default_value = (*c, 1)
    nt.links.new(e.outputs[0], o.inputs[0]); return m


lit = bpy.data.materials.new("ArmsLit"); lit.use_nodes = True; nt = lit.node_tree
bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
t = nt.nodes.new("ShaderNodeTexImage"); t.image = tex("T_FP_Arms_Recruit_BaseColor"); nt.links.new(t.outputs[0], bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = 0.65
ID = [flat("RHand", (1, 0, 0)), flat("RArm", (1, 1, 0)), flat("LHand", (0, 1, 0)), flat("LArm", (0, 0, 1))]
gname = {g.index: g.name for g in arms.vertex_groups}
part = []
for p in arms.data.polygons:
    b = gname[arms.data.vertices[p.vertices[0]].groups[0].group]
    part.append((0 if b.startswith("Right") else 2) + (1 if b.endswith("Arm") else 0))
black = flat("Gun", (0, 0, 0))
cd = bpy.data.cameras.new("C"); cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(78); cd.clip_start = 0.05
cam = bpy.data.objects.new("C", cd); scene.collection.objects.link(cam); scene.camera = cam


def shot(path, w, h, world_col, strength):
    _setup_render(scene, (w, h)); scene.view_settings.view_transform = 'Raw' if world_col == (0, 0, 0) else 'Standard'
    try: scene.view_settings.look = 'None'
    except TypeError: pass
    scene.view_settings.exposure = 0
    bg = scene.world.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (*world_col, 1); bg.inputs[1].default_value = strength
    scene.render.filepath = path; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path, check_existing=False); a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[..., :3]
    bpy.data.images.remove(im); return a


def idmask(a):
    r, g, b = (a[..., i] > 0.5 for i in range(3))
    return {"right_hand": r & ~g & ~b, "right_arm": r & g & ~b, "left_hand": g & ~r & ~b, "left_arm": b & ~r & ~g}


result = {}
# (gun, clip set, ViewModelMath.HipNudge in Unity camera space: right, up, forward)
CASES = [("SM_Wpn_Pistol", "Pistol", (0, 0.055, -0.03))]
for n in json.loads(SCRIPT_ARGS[1]) if len(SCRIPT_ARGS) > 1 else [(0, 0, 0)]:
    CASES += [(g, "Rifle", tuple(n)) for g in ("SM_Wpn_AssaultRifle", "SM_Wpn_LMG", "SM_Wpn_Sniper")]
for gun, clip, nudge in CASES:
    act = next(a for a in bpy.data.actions if a.name.endswith("A_FP_%s_Idle" % clip)); rig.animation_data.action = act
    if hasattr(rig.animation_data, "action_slot") and act.slots: rig.animation_data.action_slot = act.slots[0]
    scene.frame_set(int(act.frame_range[0])); vl.update()
    bpy.ops.import_scene.fbx(filepath=WPN + "/" + gun + ".fbx"); gob = list(bpy.context.selected_objects)
    root = next(o for o in gob if o.name.split(".")[0] == gun)
    l, q, _ = sock.matrix_world.decompose()
    root.matrix_world = Matrix.Translation(l) @ q.to_matrix().to_4x4(); vl.update()
    cam.matrix_world = Matrix.Translation(scam.matrix_world.translation) @ Vector((0, -1, 0)).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    cam.location += Vector((nudge[0], nudge[2], -nudge[1]))
    tag = "%s_up%g_fwd%g" % (gun[7:], nudge[1], nudge[2])
    gm = [o for o in gob if o.type == 'MESH']; orig = [[s.material for s in o.material_slots] for o in gm]
    arms.data.materials.clear()
    for m in ID: arms.data.materials.append(m)
    arms.data.polygons.foreach_set("material_index", part); arms.data.update()
    for o in gm:
        for s in o.material_slots: s.material = black
    tmp = OUT + "/_id.png"
    vis = idmask(shot(tmp, 960, 540, (0, 0, 0), 0))
    for o in gm: o.hide_render = True
    free = idmask(shot(tmp, 960, 540, (0, 0, 0), 0))
    for o, ms in zip(gm, orig):
        o.hide_render = False
        for s, m in zip(o.material_slots, ms): s.material = m
    arms.data.materials.clear(); arms.data.materials.append(lit)
    arms.data.polygons.foreach_set("material_index", [0] * len(part)); arms.data.update()
    a = shot(OUT + "/fp_hands_%s.png" % tag, 960, 540, (0.8, 0.8, 0.8), 1.0)
    result[tag] = {k: {"visible_px": int(vis[k].sum()), "in_frame_px_without_gun": int(free[k].sum()),
                       "mean_brightness": round(float(a[vis[k]].mean()), 3) if vis[k].any() else None} for k in vis}
    for o in gob: bpy.data.objects.remove(o, do_unlink=True)
os.remove(OUT + "/_id.png")
