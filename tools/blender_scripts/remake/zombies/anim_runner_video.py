# md remake: the Runner's run clip at the game's 5.2 m/s over a moving floor, in slow motion, and next to the Walker's walk. args: <staging> <out frame folder> <first> <last>
import bpy, math, os
from mathutils import Vector
ST, OUT = SCRIPT_ARGS[:2]; F0, F1 = int(SCRIPT_ARGS[2]), int(SCRIPT_ARGS[3]); sc = bpy.context.scene; os.makedirs(OUT, exist_ok=True); WS = "C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/draft_zombies"; result = {}
def rig(d, nm):
    a0 = set(bpy.data.actions); bpy.ops.import_scene.fbx(filepath=d + "/SK_Zombie_%s_Anims.fbx" % nm); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if not o.get("keep")]; act = next(a for a in bpy.data.actions if a not in a0 and "Walk" in a.name); act.use_fake_user = True
    m = bpy.data.materials.new(nm); m.use_nodes = True; nt = m.node_tree; K = nt.links.new; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    def tex(n, data): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(d + "/Textures/T_Zombie_%s_%s.png" % (nm, n)); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; t.image.alpha_mode = 'CHANNEL_PACKED'; return t
    K(tex("BaseColor", 0).outputs[0], b.inputs["Base Color"]); q = nt.nodes.new("ShaderNodeMath"); q.operation = 'SUBTRACT'; q.inputs[0].default_value = 1; K(tex("MaskMap", 1).outputs[1], q.inputs[1]); K(q.outputs[0], b.inputs["Roughness"]); n = nt.nodes.new("ShaderNodeNormalMap"); K(tex("Normal", 1).outputs[0], n.inputs["Color"]); K(n.outputs[0], b.inputs["Normal"]); K(tex("Emission", 0).outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 4
    a0 = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=d + "/SK_Zombie_%s.fbx" % nm, use_anim=False); ob = [o for o in bpy.data.objects if o not in a0]
    for o in ob:
        o["keep"] = 1
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(m); o.hide_render = not o.name.split(".")[0].endswith("LOD0")
    r = next(o for o in ob if o.type == 'ARMATURE'); r.animation_data_create(); return r, act, [o for o in ob if o.type == 'MESH' and not o.hide_render]
R = rig(ST, "Runner"); K_ = rig(WS, "Walker"); sc.render.fps = 60
def flat(c, em=0): q = bpy.data.materials.new("f"); q.use_nodes = True; b = next(n for n in q.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs[0].default_value = (*c, 1); b.inputs["Roughness"].default_value = .8; b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = em; return q
W = 49
def floor(x0, x1): me = bpy.data.meshes.new("fl"); n = round((x1 - x0) / .5); me.from_pydata([(x0 + x * .5, (y - 24) * .5, 0) for y in range(W) for x in range(n + 1)], [], [(i + j * (n + 1), i + 1 + j * (n + 1), i + 1 + (j + 1) * (n + 1), i + (j + 1) * (n + 1)) for j in range(W - 1) for i in range(n)]); o = bpy.data.objects.new("fl", me); sc.collection.objects.link(o); me.materials.append(flat((.13, .14, .15))); me.materials.append(flat((.20, .21, .22))); [setattr(p, "material_index", (i % n + i // n) % 2) for i, p in enumerate(me.polygons)]; return o
fa, fb = floor(-12, 0), floor(0, 12)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.angle = math.radians(30); w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.30, .34, .40, 1); bg.inputs[1].default_value = .7; L = []
for e, r in ((4.2, (50, 0, -40)), (2.4, (62, 0, 150))): l = bpy.data.lights.new("l", 'SUN'); l.energy = e; l.angle = .1; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); L.append((o, r))
c = bpy.data.curves.new("t", 'FONT'); c.size = .016; c.align_x = 'CENTER'; c.materials.append(flat((1, 1, 1), 1.5)); lb = bpy.data.objects.new("t", c); sc.collection.objects.link(lb); lb.parent = cam; lb.location = (0, .150, -1.2)
for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = e; break
    except TypeError: pass
sc.eevee.taa_render_samples = 10; sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.view_settings.view_transform = 'AgX'
# (seconds, camera yaw, time rate, Walker beside it, camera distance, text)
SEC = [(2.5, 90, 1, 0, 6.0, "RUNNER at the game's 5.2 m/s"), (2.5, 28, 1, 0, 6.0, "RUNNER at the game's 5.2 m/s"), (2., 180, 1, 0, 6.0, "RUNNER at the game's 5.2 m/s"), (2., 90, .25, 0, 6.0, "quarter speed"), (3., 20, 1, 1, 7.4, "WALKER 2.0 m/s     RUNNER 5.2 m/s")]
T = [(s, i / 60) for s in SEC for i in range(round(s[0] * 60))]; result["frames"] = len(T)
def pose(r, act, t):
    fps = 60; a0, a1 = act.frame_range; x = a0 + (t * fps) % (a1 - a0); r.animation_data.action = act; r.animation_data.action_slot = act.slots[0]; sc.frame_set(int(x), subframe=x % 1); P = [b.matrix_basis.copy() for b in r.pose.bones]; r.animation_data.action = None
    for b, M in zip(r.pose.bones, P): b.matrix_basis = M
for f in range(F0, min(F1, len(T))):
    (dur, yaw, rate, both, dist, tx), t = T[f]; fn = OUT + "/f_%04d.png" % f
    if os.path.exists(fn): continue
    t *= rate; pose(R[0], R[1], t); pose(K_[0], K_[1], t); R[0].location = (.75 if both else 0, 0, 0); K_[0].location = (-.75, 0, 0)
    for o in K_[2]: o.hide_render = not both
    fb.location.y = (t * 5.2) % 1; fa.location.y = (t * (2. if both else 5.2)) % 1; lb.data.body = tx
    y = math.radians(yaw); tg = Vector((0, -.08, .90)); p = math.radians(6); cam.location = tg + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * dist; cam.rotation_euler = (tg - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for o, r_ in L: o.rotation_euler = (math.radians(r_[0]), 0, y + math.radians(r_[2]))
    sc.render.filepath = fn; bpy.ops.render.render(write_still=True)
result["clip frames"] = [list(R[1].frame_range), list(K_[1].frame_range)]
