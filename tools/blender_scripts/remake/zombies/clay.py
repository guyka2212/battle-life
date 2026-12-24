# md remake: quick clay / flat-colour look at Walker fields while modelling. args: <out png> <cache dir> <view set> <part,part,...> [h scale]
import bpy, math, os, sys, time
from mathutils import Vector, Matrix
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"
for f in ("zsdf.py", "walker_skin.py", "walker_head.py", "garments.py", "walker_parts.py"):
    if os.path.exists(D + f): exec(open(D + f, encoding="utf-8").read())
OUT, CACHE, VS, PL = SCRIPT_ARGS[:4]; HS = float(SCRIPT_ARGS[4]) if len(SCRIPT_ARGS) > 4 else 1; os.makedirs(CACHE, exist_ok=True); result = {}
COL = {SKIN: (.36, .35, .29), FLESH: (.30, .035, .03), BONE: (.55, .47, .33), TOOTH: (.50, .42, .24), GUM: (.24, .06, .07), EYE: (.7, .7, .6), IRIS: (.9, .6, .1), HAIR: (.03, .025, .02), NAIL: (.20, .16, .08), TEE: (.45, .42, .35), JACKET: (.30, .07, .05), PANTS: (.05, .07, .11), LEATHER: (.10, .05, .025), METAL: (.3, .3, .3), SOLE: (.02, .02, .02), SOCK: (.25, .25, .27), MOSS: (.10, .18, .03), PUS: (.8, .6, .1), LINING: (.12, .08, .06), CORD: (.3, .25, .1)}
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 14; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8; sc.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.30, .34, .40, 1); bg.inputs[1].default_value = .7
m = bpy.data.materials.new("c"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "c"; nt.links.new(at.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .6
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .01; Ls = []
for e, r, a, c in ((4.4, (50, 0, -40), 6, (1, .95, .88)), (3.0, (62, 0, 150), 12, (.68, .82, 1)), (.8, (70, 0, 60), 30, (1, 1, 1))): l = bpy.data.lights.new("l", 'SUN'); l.energy = e; l.angle = math.radians(a); l.color = c; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); Ls.append((o, r))
for n in PL.split(","):
    p = PARTS[n]; h = p["h"] * HS; t0 = time.time(); v, q = mesh(p["f"], p["lo"], p["hi"], h)
    if not len(v): result[n] = "EMPTY"; continue
    s = p["p"](v).astype(int); me = bpy.data.meshes.new(n); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(q), bool))
    ca = me.color_attributes.new("c", 'FLOAT_COLOR', 'POINT'); c = np.ones((len(v), 4), F); c[:, :3] = np.array([COL[i] for i in range(20)], F)[s]; ca.data.foreach_set("color", c.ravel()); me.materials.append(m); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); result[n] = [len(q), round(time.time() - t0, 1)]
hc = tuple(HO.tolist()); VW = {"head": [(9 + y, p, (hc[0], hc[1] - .01, hc[2] - .02), .30, 1.0) for y, p in ((0, 0), (-40, 5), (42, 0), (95, 0), (200, 12))], "body": [(y, 4, (0, -.06, .86), 1.80, .62) for y in (0, -38, 38, 90, 180)], "chest": [(y, 4, (0, -.12, 1.22), .62, 1.0) for y in (0, 35, -40, 90, 160)],
      "hands": [(y, 0, (sx, -.03, .66), .30, .8) for sx, y in ((.41, 90), (.41, -20), (.41, -90), (-.455, -90), (-.455, 20), (-.455, 90))], "feet": [(y, p, (sx, -.05, .06), .32, 1.1) for sx, y, p in ((-.12, -40, 30), (-.12, -90, 8), (-.12, 90, 8), (.12, 40, 30), (.12, 90, 8))]}[VS]; TH = 460 if VS != "body" else 720; im_ = []
for yaw, pit, tgt, size, asp in VW:
    y, p = math.radians(yaw), math.radians(pit); d = max(size * 2.6, .5); T_ = Vector(tgt); cam.location = T_ + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * d; cam.rotation_euler = (T_ - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.sensor_fit = 'VERTICAL'; cam.data.angle_y = 2 * math.atan(size / 2 / d)
    for o, r in Ls: o.rotation_euler = (math.radians(r[0]), 0, y + math.radians(r[2]))
    sc.render.resolution_x, sc.render.resolution_y = int(TH * asp), TH; sc.render.filepath = OUT + "_t.png"; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); a = np.empty(im.size[0] * im.size[1] * 4, F); im.pixels.foreach_get(a); im_.append(a.reshape(im.size[1], im.size[0], 4)); bpy.data.images.remove(im)
os.remove(OUT + "_t.png"); A = np.concatenate(im_, 1); im = bpy.data.images.new("g", A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = OUT; im.file_format = 'PNG'; im.save()
