# md remake: old clip left, new clip right, both on the new body and at the game's 2.0 m/s over a moving floor. args: <staging> <new anims fbx> <out frame folder> <first> <last> [drafts]
import bpy, math, re, os
from mathutils import Vector
ST, AN, OUT = SCRIPT_ARGS[:3]; F0, F1 = int(SCRIPT_ARGS[3]), int(SCRIPT_ARGS[4]); DR = len(SCRIPT_ARGS) > 5; sc = bpy.context.scene; os.makedirs(OUT, exist_ok=True); result = {}; OLD = "C:/Users/User/Documents/battle life/battle lifebattle life/Assets/_BattleLife/Art/Animations/SK_Zombie_Walker_Anims.fbx"; V, VOLD = 2.0, .85
def acts(p, fps):
    a0 = set(bpy.data.actions); bpy.ops.import_scene.fbx(filepath=p); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects)]; r = {}
    for a in bpy.data.actions:
        if a not in a0: a.use_fake_user = True; r[re.sub(r"\.\d+$", "", a.name.split("|")[-1])[9:]] = (a, a.frame_range[0], fps, (a.frame_range[1] - a.frame_range[0]) / fps)
    return r
A = {0: acts(OLD, 30), 1: acts(AN, 60)}; result["seconds"] = {k: {n: round(x[3], 3) for n, x in v.items()} for k, v in A.items()}
def tex(nt, n, data): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(ST + "/Textures/T_Zombie_Walker_%s.png" % n, check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; t.image.alpha_mode = 'CHANNEL_PACKED'; return t
m = bpy.data.materials.new("z"); m.use_nodes = True; nt = m.node_tree; K = nt.links.new; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); K(tex(nt, "BaseColor", 0).outputs[0], b.inputs["Base Color"]); t = tex(nt, "MaskMap", 1); q = nt.nodes.new("ShaderNodeMath"); q.operation = 'SUBTRACT'; q.inputs[0].default_value = 1; K(t.outputs[1], q.inputs[1]); K(q.outputs[0], b.inputs["Roughness"]); n = nt.nodes.new("ShaderNodeNormalMap"); K(tex(nt, "Normal", 1).outputs[0], n.inputs["Color"]); K(n.outputs[0], b.inputs["Normal"]); K(tex(nt, "Emission", 0).outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 4
def rigged():
    a0 = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=ST + "/SK_Zombie_Walker.fbx", use_anim=False); ob = [o for o in bpy.data.objects if o not in a0]
    for o in ob:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(m); o.hide_render = not o.name.split(".")[0].endswith("LOD0")
    r = next(o for o in ob if o.type == 'ARMATURE'); r.animation_data_create(); return r
R = {0: rigged(), 1: rigged()}; sc.render.fps = 30
def flat(c, em=0): q = bpy.data.materials.new("f"); q.use_nodes = True; b = next(n for n in q.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs[0].default_value = (*c, 1); b.inputs["Roughness"].default_value = .8; b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = em; return q
fl = bpy.data.meshes.new("fl"); W = 41; fl.from_pydata([((x - 20) * .5, (y - 20) * .5, 0) for y in range(W) for x in range(W)], [], [(i + j * W, i + 1 + j * W, i + 1 + (j + 1) * W, i + (j + 1) * W) for j in range(W - 1) for i in range(W - 1)]); fo = bpy.data.objects.new("fl", fl); sc.collection.objects.link(fo); fl.materials.append(flat((.13, .14, .15))); fl.materials.append(flat((.19, .20, .21)))
for i, p in enumerate(fl.polygons): p.material_index = (i % (W - 1) + i // (W - 1)) % 2
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.angle = math.radians(30); w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.30, .34, .40, 1); bg.inputs[1].default_value = .7; L = []
for e, r in ((4.2, (50, 0, -40)), (2.4, (62, 0, 150))): l = bpy.data.lights.new("l", 'SUN'); l.energy = e; l.angle = .1; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); L.append((o, r))
LB = {}; lm = flat((1, 1, 1), 1.5)
for k in (0, 1): c = bpy.data.curves.new("t", 'FONT'); c.size = .016; c.align_x = 'CENTER'; c.materials.append(lm); o = bpy.data.objects.new("t", c); sc.collection.objects.link(o); o.parent = cam; o.location = ((-.16, .16)[k], .150, -1.2); LB[k] = o
for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = e; break
    except TypeError: pass
sc.eevee.taa_render_samples = 16; sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.view_settings.view_transform = 'AgX'
# sections: (seconds, camera yaw, clip left, clip right)
SEC = [(3.6, 0, "Walk", "Walk"), (3.6, 90, "Walk", "Walk"), (3.6, 35, "Walk", "Walk"), (2.2, 90, "Death", "Death"), (2.2, 30, "Death", "Death")] if not DR else [(4., 25, "Idle", "Idle"), (2.4, 25, "Attack", "Hit"), (2.4, 90, "Attack", "Hit")]
result["frames"] = sum(round(s[0] * 30) for s in SEC); T = []
for s in SEC: T += [(s, i / 30) for i in range(round(s[0] * 30))]
for f in range(F0, min(F1, len(T))):
    (dur, yaw, *cl), t = T[f]; fn = OUT + "/f_%04d.png" % f
    if os.path.exists(fn): continue
    y = math.radians(yaw); right = Vector((math.cos(y), math.sin(y), 0)); death = cl[0] == "Death"
    pos = {}
    for k in (0, 1):
        a, a0, fps, ln = A[k if not DR else 1][cl[k]]; rate = V / VOLD if (k == 0 and cl[k] == "Walk" and not DR) else 1.
        s = (t * rate) % ln if cl[k] in ("Walk", "Idle") else min(max(0, (t % 1.2 if cl[k] != "Death" else t) - .1), ln)
        if k == 1 and cl[k] == "Idle": s = (s + 2) % ln
        r = R[k]; pos[k] = right * ((-1, 1)[k] * (.95 if not death else 1.2)) + (Vector((0, -.55, 0)) if death else Vector()); r.animation_data.action = a; r.animation_data.action_slot = a.slots[0]; x = a0 + s * fps
        r["fr"] = x; LB[k].data.body = (("OLD " if k == 0 else "NEW ") + cl[k] + ("  (at the game's 2 m/s)" if cl[k] == "Walk" else "")) if not DR else ("DRAFT " + cl[k])
    fo.location.y = (t * V) % 1.0 if cl[0] == "Walk" else 0
    # the two rigs need different frames: bake each pose, then render once
    for k in (0, 1):
        r = R[k]; x = r["fr"]; sc.frame_set(int(math.floor(x)), subframe=x - math.floor(x)); P = [pb.matrix_basis.copy() for pb in r.pose.bones]; r.animation_data.action = None
        for pb, M in zip(r.pose.bones, P): pb.matrix_basis = M
    for k in (0, 1): R[k].location = pos[k]
    tg = Vector((0, -.05, .88 if not death else .72)); p = math.radians(6 if not death else 12); cam.location = tg + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * (9.2 if death else 7.0); cam.rotation_euler = (tg - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for o, r_ in L: o.rotation_euler = (math.radians(r_[0]), 0, y + math.radians(r_[2]))
    sc.render.filepath = fn; bpy.ops.render.render(write_still=True)
