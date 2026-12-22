# md remake, step 1: mesh the parts (cached as .npz) and render quick clay/slot-colour previews on the CPU.
#   blender -b -t 6 --factory-startup --python ../_headless.py -- soldier_clay.py <cache> <out.png> [parts|all] [views] [res]
import bpy, os, sys, time, math, json
from mathutils import Vector
import numpy as np
RD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"
exec(open(RD + "_sdf.py").read()); exec(open(RD + "soldier_parts.py").read())
CACHE, OUT, WHICH = SCRIPT_ARGS[:3]; VIEWS = SCRIPT_ARGS[3] if len(SCRIPT_ARGS) > 3 else "front,q,side,back"; RESX = int(SCRIPT_ARGS[4]) if len(SCRIPT_ARGS) > 4 else 420
os.makedirs(CACHE, exist_ok=True); result = {}
todo = [] if WHICH == "none" else list(PARTS) if WHICH == "all" else WHICH.split(",")
for n in todo:
    f, p, (lo, hi), h, *_ = PARTS[n]; t0 = time.time(); FINE = False; v, q = mesh(f, lo, hi, h); FINE = True; s = p(v).astype(np.int8)
    np.savez(CACHE + "/" + n + ".npz", v=v, q=q, s=s); result[n] = [len(q), round(time.time() - t0, 1)]
COL = {0: (.035, .042, .050), 1: (.17, .20, .095), 2: (.34, .35, .35), 3: (.055, .06, .068), 4: (.014, .014, .015), 5: (.60, .30, .04), 6: (1, .6, .2), 7: (.24, .19, .11), 8: (.80, .33, .05), 9: (.075, .068, .058)}
mats = []
for i in range(10):
    m = bpy.data.materials.new("s%d" % i); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs["Base Color"].default_value = (*COL[i], 1); b.inputs["Roughness"].default_value = [.8, .5, .45, .4, .75, .08, .5, .8, .35, .7][i]
    b.inputs["Metallic"].default_value = [0, .15, .3, .7, 0, .6, 0, 0, .8, 0][i]
    if i == 6: b.inputs["Emission Color"].default_value = (1, .6, .2, 1); b.inputs["Emission Strength"].default_value = 3
    mats.append(m)
def add(n, v, q, s):
    me = bpy.data.meshes.new(n); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4))
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set("material_index", s[q[:, 0]].astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(q), bool)); me.update(); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o)
for n in PARTS:
    fn = CACHE + "/" + n + ".npz"
    if not os.path.exists(fn) or n == "crest": continue
    d = np.load(fn); v, q, s = d["v"], d["q"], d["s"]; mirr, flip = PARTS[n][6], PARTS[n][7]
    if not flip: add(n, v, q, s)
    if mirr or flip: add(n + "_R", v * V(-1, 1, 1), q[:, ::-1], s)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.32, .36, .42, 1); bg.inputs[1].default_value = .7
def lamp(e, rot, ang=8, col=(1, 1, 1)):
    l = bpy.data.lights.new("l", 'SUN'); l.energy = e; l.angle = math.radians(ang); l.color = col; o = bpy.data.objects.new("l", l); o.rotation_euler = [math.radians(a) for a in rot]; sc.collection.objects.link(o); return o
L = [lamp(4.5, (52, 0, -38)), lamp(3, (60, 0, 150), 12, (.7, .85, 1))]
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
VW = {"front": (0, 3, (0, 0, .95), 4.6, 1.75), "q": (-32, 6, (0, 0, .95), 4.6, 1.75), "side": (-90, 3, (0, 0, .95), 4.6, 1.75), "back": (180, 3, (0, 0, .95), 4.6, 1.75), "bq": (150, 6, (0, 0, .95), 4.6, 1.75), "head": (-30, 5, (0, -.01, 1.735), 1.3, 1.1), "headb": (145, 8, (0, 0, 1.735), 1.3, 1.1), "headf": (0, 0, (0, 0, 1.735), 1.3, 1.1), "heads": (-90, 0, (0, 0, 1.735), 1.3, 1.1),
      "chest": (-25, 8, (0, 0, 1.33), 2.3, 1.1), "backc": (155, 8, (0, 0, 1.33), 2.3, 1.1), "handL": (60, 10, (.77, 0, .97), 1.1, 1.1), "handR": (-75, 10, (-.77, 0, .97), 1.1, 1.1), "handLi": (-60, 5, (.77, 0, .97), 1.1, 1.1), "legs": (-28, 8, (0, 0, .5), 2.6, 1.3), "boot": (-50, 18, (-.13, -.05, .12), 1.2, 1.0), "arm": (-40, 10, (-.42, 0, 1.3), 1.9, 1.1), "belt": (-25, 5, (0, 0, 1.03), 1.6, 1.0)}
ims = []; sc.view_settings.view_transform = 'AgX'
for vn in VIEWS.split(","):
    yaw, pit, tg, dist, asp = VW[vn]; y, p = math.radians(yaw), math.radians(pit); cam.location = Vector(tg) + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * dist; cam.rotation_euler = (Vector(tg) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 70
    cam.data.sensor_fit = 'VERTICAL'; cam.data.angle_y = 2 * math.atan((1.02 if dist > 4 else dist * .185) / dist)
    L[0].rotation_euler[2] = y + math.radians(-38); L[1].rotation_euler[2] = y + math.radians(150)
    H = int(RESX * 1.75); sc.render.resolution_x, sc.render.resolution_y = (RESX if asp > 1.5 else int(H / asp)), H; sc.render.filepath = OUT[:-4] + "_%s.png" % vn; bpy.ops.render.render(write_still=True); ims.append(sc.render.filepath)
arrs = []
for p in ims:
    im = bpy.data.images.load(p); a = np.empty(im.size[0] * im.size[1] * 4, F); im.pixels.foreach_get(a); arrs.append(a.reshape(im.size[1], im.size[0], 4)); os.remove(p)
A = np.concatenate(arrs, 1); im = bpy.data.images.new("o", A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = OUT; im.file_format = 'PNG'; im.save()
