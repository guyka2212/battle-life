# md: preview of the Colossus worms. args: <blend> <out folder for frames> <first> <last> [stride]. 450 frames at 30 fps = 15 s. Plays the exact keys of the clips, layered like the game will.
#   0-5.6 s head close-up, worm loop | 5.6-8.4 whole body idle | 8.4-11.8 strike, side | 11.8-15 strike through a door, from inside
import bpy, math, os, time, numpy as np
from mathutils import Matrix, Vector
R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; BL, OUT = SCRIPT_ARGS[:2]; F0, F1 = int(SCRIPT_ARGS[2]), int(SCRIPT_ARGS[3]); STP = int(SCRIPT_ARGS[4]) if len(SCRIPT_ARGS) > 4 else 1; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=BL); sc = bpy.context.scene; result = {}; cl0 = bpy.data.objects["SK_Zombie_Colossus_Rig"]; cl0.animation_data_clear()
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "colossus_parts.py", "colossus_rig.py", "colossus_motion.py"): exec(open(R_ + "zombies/" + f_, encoding="utf-8").read())
def mat(n, c, r=.8, e=0): m = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; return m
def box(n, lo, hi, m): v = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]; me = bpy.data.meshes.new(n); me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); return o
G_ = mat("ground", (.085, .088, .09), .9); C_ = mat("wall", (.20, .20, .19), .9); box("floor", (-40, -40, -.2), (40, 40, 0), G_); y0 = -4.0; WALL = [box("w1", (-5, y0 - .4, 0), (-.75, y0, 3.5), C_), box("w2", (.75, y0 - .4, 0), (5, y0, 3.5), C_), box("w3", (-.75, y0 - .4, 2.4), (.75, y0, 3.5), C_)]
before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=R_ + "final/SK_Player_Soldier.fbx"); new = [o for o in bpy.data.objects if o not in before]; SOL = bpy.data.objects.new("sol", None); sc.collection.objects.link(SOL)
for o in new:
    if o.parent is None: o.parent = SOL
    if o.type == 'MESH' and ("LOD1" in o.name or "LOD2" in o.name): o.hide_render = True
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.20, .25, .32, 1); bg.inputs[1].default_value = .75; Ls = []
for e, r, a, c in ((4.6, (50, 0, -40), 4, (1, .90, .78)), (4.0, (62, 0, 150), 10, (.55, .74, 1)), (.8, (70, 0, 60), 30, (1, 1, 1))): l = bpy.data.lights.new("l", 'SUN'); l.energy = e; l.angle = math.radians(a); l.color = c; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); Ls.append((o, r))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .03
ENG = []
for e in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try: sc.render.engine = e; ENG.append(e); break
    except TypeError: pass
sc.eevee.taa_render_samples = 24
try: sc.eevee.use_raytracing = False
except Exception: pass
sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
nl = [loop_line(i, 0.) for i in range(5)]
def loopk(t): return worm_keys([loop_line(i, t % TL) for i in range(5)])
def idlek(t): return trs(pose(idle(t % IDLE_T), nl))
def strikek(t): D = solve(strike(t)); ls = strike_lines(t, D); [ride(i, ls[i], D) for i in range(5)]; return trs(D)
def look(p, t, fov): cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(fov)
def strike_layer(u, loop0):
    """u = seconds since the clip started: idle before it, worm layer faded out over .15 s and in over the last .3 s, exactly as in the JSON"""
    if u < 0 or u >= STRIKE_T: K = idlek(u); K.update(loopk(loop0 + u)); return K
    K = strikek(u); lw = max(1 - u / .15, (u - STRIKE_T + .3) / .3, 0)
    if lw > 0: K.update(fade({n: K[n] for n in WORMB}, loopk(loop0 + u), lw))
    return K
t0 = time.time(); n = 0
for f in range(F0, F1 + 1, STP):
    p_ = OUT + "/f%04d.jpg" % f
    if os.path.exists(p_): continue
    t = f / 30; door = t >= 11.8
    for o in WALL: o.hide_render = not door
    for o in new:
        if o.type == 'MESH' and not ("LOD1" in o.name or "LOD2" in o.name): o.hide_render = door or t < 5.6
    if t < 5.6: K = idlek(t); K.update(loopk(t)); a = math.radians(-34 + 9 * t); look((3.1 * math.sin(a) - .05, -1.75 - 3.1 * math.cos(a), 3.0 + .1 * t), (-.05, -1.95, 3.2), 40); SOL.location = (9, 30, 0); yaw = -10
    elif t < 8.4: K = idlek(t); K.update(loopk(t)); a = math.radians(-42 + 5 * (t - 5.6)); look((13 * math.sin(a), -13 * math.cos(a), 1.75), (.2, -.3, 2.45), 40); SOL.location = (-2.7, -2.0, 0); yaw = -30
    elif t < 11.8: K = strike_layer(t - 8.5, 8.5); look((-10.2, -5.6, 2.0), (0, -3.1, 2.15), 54); SOL.location = (.05, -7.3, 0); SOL.rotation_euler = (0, 0, math.pi); yaw = -60
    else: K = strike_layer(t - 11.8, 3.); look((-.95, -9.6, 1.6), (.12, -4.0, 1.42), 46); SOL.location = (9, 30, 0); yaw = -20
    if t < 8.4: SOL.rotation_euler = (0, 0, 0)
    apply(K)
    for o, r in Ls: o.rotation_euler = (math.radians(r[0]), 0, math.radians(yaw + r[2]))
    sc.render.filepath = p_; bpy.ops.render.render(write_still=True); n += 1
result = dict(engine=ENG, frames=n, sec_per_frame=round((time.time() - t0) / max(n, 1), 2))
