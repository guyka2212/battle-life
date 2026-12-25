# md: review sheets for the draft monsters. args: <blend> <out folder> <COL|BRO> <view,view..> [tile height] [samples]
import bpy, math, os, numpy as np
from mathutils import Vector
BL, OUT, K, VS = SCRIPT_ARGS[:4]; TH = int(SCRIPT_ARGS[4]) if len(SCRIPT_ARGS) > 4 else 420; SM = int(SCRIPT_ARGS[5]) if len(SCRIPT_ARGS) > 5 else 16; R = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; F = np.float32; result = {}; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=BL); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SM; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8; sc.view_settings.view_transform = 'AgX'; sc.render.use_persistent_data = True
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.30, .34, .40, 1); bg.inputs[1].default_value = .8; Ls = []
for e, r, a, c in ((4.8, (50, 0, -40), 5, (1, .94, .86)), (3.6, (62, 0, 150), 10, (.66, .80, 1)), (.9, (70, 0, 60), 30, (1, 1, 1))): l = bpy.data.lights.new("l", 'SUN'); l.energy = e; l.angle = math.radians(a); l.color = c; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); Ls.append((o, r))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = 'VERTICAL'; cam.data.clip_start = .01
fm = bpy.data.meshes.new("floor"); fm.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); fl = bpy.data.objects.new("floor", fm); sc.collection.objects.link(fl); m = bpy.data.materials.new("floor"); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs["Base Color"].default_value = (.16, .17, .18, 1); fm.materials.append(m)
def out(v):
    for o in bpy.data.objects:
        if "WormOut" in o.name: o.hide_viewport = False; o.hide_render = not v
        if "WormIn" in o.name: o.hide_render = v
def shot(yaw, pit, tgt, size, asp):
    y, p = math.radians(yaw), math.radians(pit); d = size * 2.6; T = Vector(tgt); cam.location = T + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * d; cam.rotation_euler = (T - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle_y = 2 * math.atan(size / 2 / d)
    for o, r in Ls: o.rotation_euler = (math.radians(r[0]), 0, y + math.radians(r[2]))
    sc.render.resolution_x, sc.render.resolution_y = int(TH * asp), TH; sc.render.filepath = OUT + "/_t.png"; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); a = np.empty(im.size[0] * im.size[1] * 4, F); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4).copy(); bpy.data.images.remove(im); os.remove(OUT + "/_t.png"); return a
def save(rows, name):
    A = np.concatenate([np.concatenate([x for t in r for x in (t, np.full((TH, 6, 4), .02, F))][:-1], 1) for r in rows][::-1], 0); A[..., 3] = 1; im = bpy.data.images.new("g", A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = OUT + "/" + name; im.file_format = 'JPEG'; sc.render.image_settings.quality = 90; im.save(); result[name] = [A.shape[1], A.shape[0]]
C, S = ((0, .2, 2.45), 5.7) if K == "COL" else ((0, .25, 1.38), 3.2); N = "colossus" if K == "COL" else "brood"
V4 = [(0, 3, C, S, .95), (-90, 3, C, S, 1.25), (180, 3, C, S, .95), (-38, 8, C, S, 1.1)]
if "quick" in VS: save([[shot(*v) for v in V4]], N + "_quick.jpg")
if "views" in VS: save([[shot(*v) for v in V4]], N + "_views.jpg")
if "hero" in VS: save([[shot(-35, 4 if K == "BRO" else -1, C, S * 1.02, 1.25)]], N + "_three_quarter.jpg")
if "head" in VS: h = ((-.08, -1.75, 3.0), 2.5) if K == "COL" else ((0, -.42, 2.24), .95); save([[shot(6, 0, *h, .85), shot(-42, 2, *h, .85), shot(48, 2, *h, .85)]], N + "_head.jpg")
if "detail" in VS:
    d = [(30, 12, (1.38, -2.0, .55), 1.5, 1.1), (-112, 18, (-.35, .35, 3.55), 2.1, 1.1), (-25, 12, (-1.5, 2.3, .5), 1.5, 1.1)] if K == "COL" else [(-25, 5, (0, -.2, 1.4), 1.3, 1), (-125, 14, (0, 1.1, 1.2), 2.0, 1.1), (60, 4, (.9, -.3, 1.4), 1.2, 1)]; save([[shot(*v) for v in d]], N + "_details.jpg")
if "worms" in VS: out(True); save([[shot(-48, 3, (0, -.9, 2.5), 5.2, 1.3), shot(20, 0, (0, -2.0, 2.6), 3.2, .85)]], N + "_worms_out.jpg"); out(False)
if "scale" in VS:
    def imp(p): a = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p, use_anim=False); return [o for o in bpy.data.objects if o not in a]
    fig = []
    for p, x, tex in ((R + "final/SK_Player_Soldier.fbx", -2.9 if K == "COL" else -2.25, None), (R + "draft_zombies/SK_Zombie_Walker.fbx", 2.95 if K == "COL" else 2.3, R + "draft_zombies/Textures/T_Zombie_Walker")):
        ob = imp(p); top = [o for o in ob if o.parent is None or o.parent not in ob]; ms = [o for o in ob if o.type == 'MESH']; low = [o for o in ms if "LOD1" in o.name or "LOD2" in o.name]
        for o in low: o.hide_render = True
        for o in top: o.location.x += x; o.location.y -= 1.2
        m = bpy.data.materials.new("fig"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs["Base Color"].default_value = (.10, .16, .24, 1); b.inputs["Roughness"].default_value = .55
        if tex: t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex + "_BaseColor.png"); nt.links.new(t.outputs[0], b.inputs[0])
        for o in ms:
            o.data.materials.clear(); o.data.materials.append(m)
        bpy.context.view_layer.update(); z = [(o.matrix_world @ v.co).z for o in ms if o not in low for v in o.data.vertices]; result["figure " + p.split("/")[-1]] = [round(min(z), 2), round(max(z), 2)]
    save([[shot(0, 2, (0, 0, C[2]), S * 1.03, 1.55 if K == "COL" else 2.15), shot(-32, 5, (0, 0, C[2]), S * 1.12, 1.35 if K == "COL" else 1.9)]], N + "_scale.jpg")
