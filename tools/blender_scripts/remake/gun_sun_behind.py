# md remake: aimed view with a low sun straight behind the player (worst case for shiny rear faces of a sight). args: <out png> <gun folder[,second folder]> <guns,...> [skin] [glass old|new] [tile height] [sun yaw] [sun height]
#   camera 0.13 m behind Socket_ADS at the weapon's aim FOV, as ViewModel does. One row per folder (before, after). result = mean and brightest luminance (0..1) of the gun under the window, and of the view through the glass.
import bpy, math, os, numpy as np
from mathutils import Vector, Matrix
A = list(SCRIPT_ARGS) + [None] * 8; OUT, DIRS, GUNS = A[0], A[1].split(","), A[2].split(","); SKN = A[3] or "Gunmetal"; GL = A[4] or "old"; TH = int(A[5] or 360); SYAW, SEL = float(A[6] or 18), float(A[7] or 14); sc = bpy.context.scene; result = {}
FOV = {"Sniper": 22, "SMG": 58, "Shotgun": 64, "Pistol": 62, "LMG": 60, "EnergyRifle": 60, "AssaultRifle": 60}
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def node(m, t): return next(n for n in m.node_tree.nodes if n.type == t)
def gunmat(d, g):
    m = bpy.data.materials.new("g"); m.use_nodes = True; nt = m.node_tree; K = nt.links.new; b = node(m, 'BSDF_PRINCIPLED'); p = d + "/Textures/T_Wpn_%s_" % g
    def tex(n, data): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(p + n + ".png", check_existing=False); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; t.image.alpha_mode = 'CHANNEL_PACKED'; return t
    K(tex(SKN + "_BaseColor", 0).outputs[0], b.inputs["Base Color"]); t = tex("MaskMap", 1); s = nt.nodes.new("ShaderNodeSeparateColor"); K(t.outputs[0], s.inputs[0]); K(s.outputs[0], b.inputs["Metallic"]); q = nt.nodes.new("ShaderNodeMath"); q.operation = 'SUBTRACT'; q.inputs[0].default_value = 1; K(t.outputs[1], q.inputs[1]); K(q.outputs[0], b.inputs["Roughness"])
    n = nt.nodes.new("ShaderNodeNormalMap"); K(tex("Normal", 1).outputs[0], n.inputs["Color"]); K(n.outputs[0], b.inputs["Normal"]); K(tex(SKN + "_Emission", 0).outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 3; return m
def flat(c, a=1., r=.9): m = bpy.data.materials.new("f"); m.use_nodes = True; b = node(m, 'BSDF_PRINCIPLED'); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Alpha"].default_value = a; return m
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = node(w, 'BACKGROUND'); bg.inputs[0].default_value = (.20, .17, .12, 1); bg.inputs[1].default_value = .6
l = bpy.data.lights.new("s", 'SUN'); l.energy = 9; l.color = (1, .80, .52); l.angle = .01; so = bpy.data.objects.new("s", l); sc.collection.objects.link(so)
me = bpy.data.meshes.new("wall"); me.from_pydata([(-9, 0, -3), (9, 0, -3), (9, 0, 6), (-9, 0, 6)], [], [(0, 1, 2, 3)]); wall = bpy.data.objects.new("wall", me); sc.collection.objects.link(wall); wm = flat((.30, .17, .07)); me.materials.append(wm); ck = wm.node_tree.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 5; ck.inputs[1].default_value = (.36, .20, .08, 1); ck.inputs[2].default_value = (.20, .11, .045, 1); cr = wm.node_tree.nodes.new("ShaderNodeTexCoord"); wm.node_tree.links.new(cr.outputs["Object"], ck.inputs[0]); wm.node_tree.links.new(ck.outputs[0], node(wm, 'BSDF_PRINCIPLED').inputs[0])
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = 'VERTICAL'; cam.data.clip_start = .01
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 16; sc.view_settings.view_transform = 'Standard'; W_ = int(TH * 1.25); sc.render.resolution_x, sc.render.resolution_y = W_, TH
rows = []
for d in DIRS:
    row = []
    for g in GUNS:
        a0 = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=d + "/SM_Wpn_%s.fbx" % g); ob = [o for o in bpy.data.objects if o not in a0]; m = gunmat(d, g); gm = flat((.55, .8, .85), .14, .04) if GL == "old" else flat((.02, .03, .03), .03, .02); bpy.context.view_layer.update()
        for o in ob:
            if o.type == 'MESH':
                for s in o.material_slots: s.material = gm if s.material.name.startswith("Glass") else m
        ads = next(o for o in ob if o.name.startswith("Socket_ADS")).matrix_world.translation.copy(); mz = next(o for o in ob if o.name.startswith("Socket_Muzzle")).matrix_world.translation; f = Vector((0, mz.y - ads.y, 0)).normalized(); cam.location = ads - f * .13; cam.rotation_euler = f.to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(FOV[g]); wall.location = ads + f * 8
        y, e = math.radians(SYAW), math.radians(SEL); r = f.cross(Vector((0, 0, 1))); so.rotation_euler = (f * math.cos(e) * math.cos(y) + r * math.cos(e) * math.sin(y) - Vector((0, 0, 1)) * math.sin(e)).to_track_quat('-Z', 'Y').to_euler()
        fn = OUT + ".tmp.png"; sc.render.filepath = fn; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(fn, check_existing=False); a = np.empty(W_ * TH * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(TH, W_, 4)[..., :3].copy(); bpy.data.images.remove(im); os.remove(fn); L = a @ np.array((.21, .72, .07), np.float32)
        low = L[:int(TH * .38), int(W_ * .42):int(W_ * .58)]; mid = L[int(TH * .53):int(TH * .57), int(W_ * .47):int(W_ * .53)]; result[os.path.basename(d) + ":" + g] = dict(under_mean=round(float(low.mean()), 3), under_p95=round(float(np.percentile(low, 95)), 3), through_glass=round(float(mid.mean()), 3)); row.append(a); [bpy.data.objects.remove(o, do_unlink=True) for o in ob]
    rows.append(np.concatenate(row, 1))
a = np.concatenate(rows[::-1], 0); im = bpy.data.images.new("o", a.shape[1], a.shape[0]); im.pixels.foreach_set(np.concatenate([a, np.ones((*a.shape[:2], 1), np.float32)], 2).ravel()); im.filepath_raw = OUT; im.file_format = 'PNG'; im.save()
