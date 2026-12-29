# md remake: all clips of a zombie, one after the other, with labels, over a floor (it moves in the walk). In the attack a person-sized post stands at the attack range. args: <staging> <Tank|Runner> <out frame folder> <first> <last> [LOD=0]
import bpy, math, os, json
from mathutils import Vector
ST, WHO, OUT = SCRIPT_ARGS[:3]; F0, F1 = int(SCRIPT_ARGS[3]), int(SCRIPT_ARGS[4]); LOD = SCRIPT_ARGS[5] if len(SCRIPT_ARGS) > 5 else "0"; sc = bpy.context.scene; os.makedirs(OUT, exist_ok=True); N = "SK_Zombie_" + WHO; J = {c["clip"][9:]: c for c in json.load(open(ST + "/" + N + "_Anims.json"))["clips"]}; result = {}
REACH = dict(Tank=2.2, Runner=1.7)[WHO]; HIT = J["Attack"]["hit_second"]; V = J["Walk"]["speed"]; H = dict(Tank=2.2, Runner=1.85)[WHO]
bpy.ops.import_scene.fbx(filepath=ST + "/" + N + "_Anims.fbx"); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects)]; ACT = {a.name.split("|")[-1].split("_")[-1].split(".")[0]: a for a in bpy.data.actions}; [setattr(a, "use_fake_user", True) for a in ACT.values()]
m = bpy.data.materials.new("z"); m.use_nodes = True; nt = m.node_tree; K = nt.links.new; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
def tex(n, data): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(ST + "/Textures/T_Zombie_%s_%s.png" % (WHO, n)); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; t.image.alpha_mode = 'CHANNEL_PACKED'; return t
K(tex("BaseColor", 0).outputs[0], b.inputs["Base Color"]); q = nt.nodes.new("ShaderNodeMath"); q.operation = 'SUBTRACT'; q.inputs[0].default_value = 1; K(tex("MaskMap", 1).outputs[1], q.inputs[1]); K(q.outputs[0], b.inputs["Roughness"]); n = nt.nodes.new("ShaderNodeNormalMap"); K(tex("Normal", 1).outputs[0], n.inputs["Color"]); K(n.outputs[0], b.inputs["Normal"]); K(tex("Emission", 0).outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 4; m.use_backface_culling = True
bpy.ops.import_scene.fbx(filepath=ST + "/" + N + ".fbx", use_anim=False); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); rig.animation_data_create()
for o in bpy.data.objects:
    if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(m); o.hide_render = not o.name.split(".")[0].endswith("LOD" + LOD)
def flat(c, em=0): q = bpy.data.materials.new("f"); q.use_nodes = True; b = next(n for n in q.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs[0].default_value = (*c, 1); b.inputs["Roughness"].default_value = .8; b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = em; return q
me = bpy.data.meshes.new("fl"); W = 49; me.from_pydata([((x - 24) * .5, (y - 24) * .5, 0) for y in range(W) for x in range(W)], [], [(i + j * W, i + 1 + j * W, i + 1 + (j + 1) * W, i + (j + 1) * W) for j in range(W - 1) for i in range(W - 1)]); fl = bpy.data.objects.new("fl", me); sc.collection.objects.link(fl); me.materials.append(flat((.13, .14, .15))); me.materials.append(flat((.20, .21, .22))); [setattr(p, "material_index", (i % (W - 1) + i // (W - 1)) % 2) for i, p in enumerate(me.polygons)]
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.35, depth=1.8, location=(0, -REACH, .9)); post = bpy.context.object; pm = flat((.10, .22, .36)); post.data.materials.append(pm); pb_ = next(n for n in pm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.angle = math.radians(30); w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.30, .34, .40, 1); bg.inputs[1].default_value = .7; L = []
for e, r in ((4.2, (50, 0, -40)), (2.4, (62, 0, 150))): l = bpy.data.lights.new("l", 'SUN'); l.energy = e; l.angle = .1; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); L.append((o, r))
c = bpy.data.curves.new("t", 'FONT'); c.size = .016; c.align_x = 'CENTER'; c.materials.append(flat((1, 1, 1), 1.5)); lb = bpy.data.objects.new("t", c); sc.collection.objects.link(lb); lb.parent = cam; lb.location = (0, .150, -1.2)
for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = e; break
    except TypeError: pass
sc.eevee.taa_render_samples = 8; sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.view_settings.view_transform = 'AgX'; dist = 8.6 * H / 2.2
# (clip, seconds, yaw, rate, look-at y, text)
at = J["Attack"]["seconds"]; de = J["Death"]["seconds"]
SEC = [("Idle", 4, -28, 1, 0, "IDLE"), ("Walk", 2.2, 40, 1, 0, ("RUN" if WHO == "Runner" else "WALK") + " at %.1f m/s" % V), ("Attack", at + .4, -62, 1, -.7, "ATTACK, lands at %.2f s, post at %.1f m" % (HIT, REACH)), ("Attack", at + .3, 14, 1, -.4, "ATTACK from the front"), ("Attack", at, 90, .5, -.8, "ATTACK, half speed"), ("Hit", .9, -35, 1, 0, "HIT"), ("Hit", .9, 80, 1, 0, "HIT"), ("Death", de + .4, -50, 1, -.6, "DEATH"), ("Death", de, 90, .6, -.7, "DEATH, slower")]
T = [(s, i / 30) for s in SEC for i in range(round(s[1] / s[3] * 30))]; result["frames at 30"] = len(T)
for f in range(F0, min(F1, len(T))):
    (cl, dur, yaw, rate, ly, tx), t = T[f]; fn = OUT + "/f_%04d.png" % f
    if os.path.exists(fn): continue
    t *= rate; a = ACT[cl]; a0, a1 = a.frame_range; x = t * 60; x = x % (a1 - a0) if J[cl]["loop"] else min(x, a1 - a0); rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; sc.frame_set(int(a0 + x), subframe=(a0 + x) % 1); fl.location.y = (t * V) % 1 if cl == "Walk" else 0
    post.hide_render = cl != "Attack" or yaw == 14; pb_.inputs[0].default_value = (.65, .05, .03, 1) if t >= HIT else (.10, .22, .36, 1); lb.data.body = tx; y = math.radians(yaw); tg = Vector((0, ly, H * .47)); p = math.radians(7); cam.location = tg + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * dist; cam.rotation_euler = (tg - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for o, r_ in L: o.rotation_euler = (math.radians(r_[0]), 0, y + math.radians(r_[2]))
    sc.render.filepath = fn; bpy.ops.render.render(write_still=True)
