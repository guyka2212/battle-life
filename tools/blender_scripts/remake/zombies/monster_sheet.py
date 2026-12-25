# md: review pictures of a final monster .blend. args: <blend> <out jpg> <"yaw,pitch,x,y,z,size,aspect;..." per tile, | = new row> [tile height] [samples] [pose script]
import bpy, math, os, numpy as np
from mathutils import Vector
BL, OUT, VW = SCRIPT_ARGS[:3]; TH = int(SCRIPT_ARGS[3]) if len(SCRIPT_ARGS) > 3 else 460; SM = int(SCRIPT_ARGS[4]) if len(SCRIPT_ARGS) > 4 else 12; F = np.float32
bpy.ops.wm.open_mainfile(filepath=BL); sc = bpy.context.scene; result = {}
if len(SCRIPT_ARGS) > 5: exec(open(SCRIPT_ARGS[5], encoding="utf-8").read())
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SM; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8; sc.view_settings.view_transform = 'AgX'; sc.render.use_persistent_data = True
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.30, .34, .40, 1); bg.inputs[1].default_value = .8; Ls = []
for e, r, a, c in ((4.8, (50, 0, -40), 5, (1, .94, .86)), (3.6, (62, 0, 150), 10, (.66, .80, 1)), (.9, (70, 0, 60), 30, (1, 1, 1))): l = bpy.data.lights.new("l", 'SUN'); l.energy = e; l.angle = math.radians(a); l.color = c; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); Ls.append((o, r))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = 'VERTICAL'; cam.data.clip_start = .01
fm = bpy.data.meshes.new("floor"); fm.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); fl = bpy.data.objects.new("floor", fm); sc.collection.objects.link(fl); m = bpy.data.materials.new("floor"); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs["Base Color"].default_value = (.16, .17, .18, 1); fm.materials.append(m)
rows = []
for r_ in VW.split("|"):
    row = []
    for v in r_.split(";"):
        yaw, pit, x, y_, z, size, asp = map(float, v.split(",")); y, p = math.radians(yaw), math.radians(pit); d = size * 2.6; T = Vector((x, y_, z)); cam.location = T + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * d; cam.rotation_euler = (T - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle_y = 2 * math.atan(size / 2 / d)
        for o, r in Ls: o.rotation_euler = (math.radians(r[0]), 0, y + math.radians(r[2]))
        sc.render.resolution_x, sc.render.resolution_y = int(TH * asp), TH; t = OUT + "_t.png"; sc.render.filepath = t; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(t, check_existing=False); a = np.empty(im.size[0] * im.size[1] * 4, F); im.pixels.foreach_get(a); row.append(a.reshape(im.size[1], im.size[0], 4).copy()); bpy.data.images.remove(im); os.remove(t)
    rows.append(np.concatenate([x for t in row for x in (t, np.full((TH, 6, 4), .02, F))][:-1], 1))
wd = max(r.shape[1] for r in rows); A = np.concatenate([np.pad(r, ((6, 0), (0, wd - r.shape[1]), (0, 0))) for r in rows][::-1], 0); A[..., 3] = 1; im = bpy.data.images.new("g", A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = OUT; im.file_format = 'JPEG'; sc.render.image_settings.quality = 90; im.save(); result["sheet"] = [A.shape[1], A.shape[0]]
