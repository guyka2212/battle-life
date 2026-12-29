# md remake buildings: review pictures of the sample building, read from the exported FBX. args: <kit folder> <texture folder> <out folder> <shot,shot,...> [height 620] [samples 32] [lod 0]
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"; PR = r"C:/Users/User/Documents/battle life/battle lifebattle life/"
import os, bpy, math, colorsys, numpy as np
from mathutils import Vector, Matrix
for f in ("_bl_tex.py", "remake/buildings/bld_parts.py", "remake/buildings/bld_layout.py"): exec(compile(open(D + f, encoding="utf-8").read(), f, "exec"))
KIT, TEX, OUT = SCRIPT_ARGS[:3]; SH = SCRIPT_ARGS[3].split(","); TH = int(SCRIPT_ARGS[4]) if len(SCRIPT_ARGS) > 4 else 620; SMP = int(SCRIPT_ARGS[5]) if len(SCRIPT_ARGS) > 5 else 32; os.makedirs(OUT, exist_ok=True); result = {}
LODN = int(SCRIPT_ARGS[6]) if len(SCRIPT_ARGS) > 6 else 0; OLD = PR + "Assets/_BattleLife/Art/Models/Environment/"; sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SMP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.use_persistent_data = True; sc.render.threads_mode = "FIXED"; sc.render.threads = 8; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
NEW = [kitmats(TEX, k)[0] for k in ("", "B", "C", "D")]; CACHE = {}
def oldmat(n):
    m = bpy.data.materials.get("OLD_" + n)
    if m: return m
    p = [OLD + "Textures/T_%s_%s.png" % (n[2:], k) for k in ("BaseColor", "MaskMap", "Normal")]
    if n.startswith("M_Ground"): p = [q.replace("Textures/", "Ground/Textures/") for q in p]
    if all(os.path.exists(q) for q in p):
        im = [bpy.data.images.load(q, check_existing=True) for q in p]; im[1].colorspace_settings.name = im[2].colorspace_settings.name = "Non-Color"; im[0].alpha_mode = im[1].alpha_mode = "CHANNEL_PACKED"; return hdrp_mat("OLD_" + n, *im)
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m = m.copy(); m.name = "OLD_" + n
    if n.endswith("_Light"): b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value = (.10, .45, 1, 1); b.inputs["Emission Strength"].default_value = 6
    return m
def mesh(n, new):
    if (n, new) in CACHE: return CACHE[n, new]
    base = KIT + "/" if new else OLD; p = next(q for q in (base + s + "/SM_Env_" + n + ".fbx" for s in ("Walls", "Buildings", "Ground")) if os.path.exists(q)); b = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p); ob = [o for o in bpy.data.objects if o not in b]; o = next((q for q in ob if q.type == "MESH" and q.name.split(".")[0].endswith("LOD%d" % (LODN if new else 0))), next(q for q in ob if q.type == "MESH")); me = o.data; me.transform(o.matrix_world)
    for i, m in enumerate(me.materials): q = m.name.split(".")[0]; me.materials[i] = NEW[0] if q.startswith("M_Bld") else oldmat(q)
    for q in ob: bpy.data.objects.remove(q)
    CACHE[n, new] = me; return me
def place(items, new, off=(0, 0), look=0):
    for n, p, y in items:
        o = bpy.data.objects.new(n, mesh(n, new)); sc.collection.objects.link(o)
        if new and look: o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = NEW[look]
        o.matrix_world = Matrix.Translation((-p[0] + off[0], -p[2] + off[1], p[1])) @ Matrix.Rotation(-math.radians(y), 4, "Z"); o["grp"] = "new" if new else "old"
VIL = any(s_.startswith("v_") for s_ in SH); items, (sx, h, sz) = layout(*SAMPLE); OX = 21.      # v_ shots: a small settlement with every new thing in it
if VIL:
    P0 = [((0, 0, 0), (10, 7, 12), 0, 0), ((-17, 0, 1), (12, 10, 10), 0, 1), ((17, 0, 1), (8, 7, 10), 0, 2), ((33, 0, 0), (14, 10, 8), 0, 3)]
    for c, s_, d, k in P0: place(layout(c, s_, d)[0], True, look=k)
    place([("Outpost_TwoStory", (-38, 0, 24), 0), ("Outpost_Wide", (-20, 0, 24), 0), ("WatchTower", (0, 0, 26), 0), ("Platform_Ramp", (24, 0, 24), 180)], True)
else: place(items, True)
result["pieces"] = {k: sum(1 for i in items if i[0] == k) for k in sorted({i[0] for i in items})}; result["tris"] = sum(len(mesh(i[0], True).loop_triangles) or len(mesh(i[0], True).polygons) for i in items)
if any(s.startswith(("vs", "corner_old", "window_old")) for s in SH):
    P, B, _ = modular(*SAMPLE); place([(n.replace("SM_Env_", ""), p, y) for n, p, y in P], False, (OX, 0)); bpy.ops.mesh.primitive_cube_add(size=1, location=(OX, 0, B[0][1][1])); o = bpy.context.object; o.scale = (B[0][2][0], B[0][2][2], B[0][2][1]); o.data.materials.append(oldmat("M_Env_ConcreteWall"))
G = [("Ground_DirtGravel_4x4", (4. * i, -.035, 4. * j), 0) for i in range(-14, 12) for j in range(-10, 13) if VIL or not (abs(4 * i) < sx / 2 - 1 and abs(4 * j) < sz / 2 - 1)]; place(G, False)
def soldier(x, y, yaw):
    b = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=D + "remake/final/SK_Player_Soldier.fbx"); s = [o for o in bpy.data.objects if o not in b]; d = D + "remake/final/Textures/T_Player_Soldier"; m = bpy.data.materials.new("s"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(d + "_Recruit_BaseColor.png"); nt.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .55; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(d + "_Normal.png"); t.image.colorspace_settings.name = "Non-Color"; nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    for o in s:
        if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(m); o.hide_render = "LOD0" not in o.name
        if o.type == "ARMATURE":
            for n, a in (("Upper", 24),):
                for pb in o.pose.bones:
                    q = pb.name.lower()
                    if "upperarm" in q.replace("_", "") or q.replace("_", "") in ("leftupperarm", "rightupperarm"): sg = 1 if (pb.bone.matrix_local.translation.x > 0) else -1; pb.rotation_mode = "QUATERNION"; M = pb.bone.matrix_local.to_3x3(); pb.rotation_quaternion = (M.inverted() @ Matrix.Rotation(sg * math.radians(a), 3, "Y") @ M).to_quaternion()
        if o.parent is None: o.location = Vector((x, y, 0)); o.rotation_euler.z += math.radians(yaw); SOL.append(o)
SOL = []; soldier(0, 0, 0)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0])
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun); cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .05; cam.data.sensor_fit = "VERTICAL"; LAMPS = []
def tod(night):
    e = rp.color_ramp.elements
    if night: e[0].color = (.030, .042, .075, 1); e[1].color = (.012, .020, .050, 1); bg.inputs[1].default_value = 1.; sun.data.energy = .32; sun.data.color = (.6, .75, 1); sun.data.angle = .02; sc.view_settings.exposure = 1.2
    else: e[0].color = (.62, .68, .74, 1); e[1].color = (.13, .27, .55, 1); bg.inputs[1].default_value = .85; sun.data.energy = 4.2; sun.data.color = (1, .93, .82); sun.data.angle = .009; sc.view_settings.exposure = -.1
    sun.rotation_euler = (math.radians(52), 0, math.radians(-38))
    for m, a, b in ((m_, 16, 7) for m_ in NEW): next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = a if night else b
def shot(name, eye, tgt, fov, night=False, sol=None, asp=1.6, ex=0):
    cam.location = eye; cam.rotation_euler = (Vector(tgt) - Vector(eye)).to_track_quat("-Z", "Y").to_euler(); cam.data.angle = math.radians(fov); tod(night); sc.view_settings.exposure += ex
    for o in SOL: o.location = Vector((sol[0], sol[1], sol[3] if sol and len(sol) > 3 else 0)) if sol else Vector((0, 0, -50)); o.rotation_euler.z = math.radians(sol[2]) if sol else 0
    for o in OLDB: o.hide_render = not name.startswith("vs")
    sc.render.resolution_x = int(TH * asp); sc.render.resolution_y = TH; sc.render.filepath = OUT + "/" + name + ".png"; sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True)
OLDB = [o for o in sc.objects if o.location.x > OX - 9 and o.location.x < OX + 9 and (o.get("grp") == "old" and not o.name.startswith("Ground") or o.name.startswith("Cube"))]
A, Y = sx / 2, sz / 2                                                                            # door side = Unity +Z = Blender -Y
T3 = h - 3.5; ST = [(-p[0], -p[2], p[1]) for n, p, y in items if n == "Stair_3m5"][0]; sx0, sy0 = ST[0], ST[1]; up = lambda x: .05 + (sx0 + 2.6 - x) / 4.6 * 3.5      # the sample's stair climbs towards Blender -X
S_ = dict(outside=((16, -23.5, 9.5), (0, 0, 4.9), 40, 0, (3.4, -9.5, 20)), eye=((-7.5, -18, 1.7), (-.4, -5, 4.7), 58, 0, (2.2, -8.2, 10)), back=((-18, 21, 8.5), (0, 0, 4.9), 40, 0, (-5, 9.5, 190)),
          floor0=((5.9, -4.9, 1.7), (-1.6, 2.0, 1.55), 66, 0, (sx0 + 4.0, sy0 - .2, -70)), floor1=((5.9, -4.9, 5.25), (-1.6, 2.0, 5.0), 66, 0, (-3.6, .6, 20, 3.55)), floor2=((5.9, -4.9, 8.75), (-1.6, 2.0, 8.4), 66, 0, (-3.6, .6, 20, 7.05)),
          stairs=((sx0 + 5.0, sy0 - 3.4, 1.7), (sx0 - .3, sy0, 1.75), 56, 0, (sx0 + .35, sy0, -90, up(sx0 + .35))), stairs_foot=((sx0 + 5.0, sy0 + .25, 1.75), (sx0, sy0, 2.0), 56, 0, None), stairs_top=((sx0 - 4.0, sy0 - 1.5, 5.4), (sx0 + .4, sy0, 2.9), 62, 0, None), stairs_under=((sx0 - 4.4, sy0 - 2.2, 1.7), (sx0 + .6, sy0, 1.9), 60, 0, None),
          corner=((-10.6, -9.2, 1.7), (-6.7, -5.9, 1.9), 48, 0, None), door=((1.6, -11.2, 1.7), (0, -6, 1.75), 42, 0, (1.35, -7.3, 15)), roof=((-1.0, -4.6, h + 2.6), (4.6, 5.0, h + .5), 62, 0, (2.6, -.6, -40, h + .3)), roof_edge=((5.4, -8.6, h + 2.), (6.9, -5.6, h + .4), 50, 0, (5.6, -4.6, 20, h + .3)),
          vs=((OX / 2, -38, 7.), (OX / 2, 0, 5.2), 34, 0, (OX / 2, -7, 0)), vs_corner=((OX / 2 + .2, -15.5, 1.7), (OX / 2, 0, 5.2), 66, 0, None))
def find(k, storey=0, side=None): return [(-p[0], -p[2], p[1], y) for n, p, y in items if n.startswith(k) and round(p[1] / 3.5) == storey and (side is None or y == side)]
def front(p, d, up, dx=0): a = -math.radians(p[3]); n = Vector((math.sin(a), -math.cos(a), 0)); t = Vector((math.cos(a), math.sin(a), 0)); return Vector((p[0], p[1], 0)) + n * d + t * dx + Vector((0, 0, up))
wn = (find("WallWindow_4m", 0) + find("WallWindow_4m", 1) + find("WallWindow", 0))[0]; S_["window"] = (tuple(front(wn, 3.4, wn[2] + 1.7, 1.1)), tuple(front(wn, 0, wn[2] + 1.72)), 46, 0, None); S_["window_in"] = (tuple(front(wn, -3.0, wn[2] + 1.65, .9)), tuple(front(wn, 0, wn[2] + 1.7)), 50, 0, None)
S_.update(v_row=((10.5, -23, 11.5), (-11, 2, 3.2), 58, 0, (-8, -9, 20)), v_eye=((9, -19, 1.7), (17, 0, 4.2), 62, 0, (12.5, -12, 20)), v_two=((25, -36, 5), (38, -23, 3.4), 42, 0, (34, -30.5, 10)), v_wide=((8, -39, 5), (19, -24, 1.6), 42, 0, (17, -31, 0)), v_tower=((-11, -37, 4.5), (1.2, -26, 4.6), 52, 0, (3.4, -31, 10)), v_stage=((-9, -41, 6.5), (-24, -26, 2.2), 48, 0, (-17, -37, 20)), v_all=((-6, -66, 27), (3, -10, 1), 56, 0, (0, -34, 0)))
for f in range(3): S_["room%d" % f] = ((sx0 + 4.4, 5.0, 1.75 + 3.5 * f), (-3.4, 1.2, 1.1 + 3.5 * f), 70, 0, None); S_["roomb%d" % f] = ((-6.0, 5.0, 1.75 + 3.5 * f), (3.4, 1.2, 1.1 + 3.5 * f), 70, 0, None)
br = find("WallDamaged", round(h / 3.5) - 1)
if br: b = br[0]; S_["broken"] = (tuple(front(b, 5.4, b[2] + 1.9, 1.8)), tuple(front(b, 0, b[2] + 1.7)), 42, 0, None)
result["windows"] = [tuple(round(float(v), 1) for v in q) for q in find("WallWindow", 0)]; result["broken"] = [tuple(round(float(v), 1) for v in q) for q in br]
for s in SH:
    if s == "none": continue
    k = s.replace("_night", ""); e, t, fv, _, so = S_[k]; shot(s, e, t, fv, s.endswith("_night"), so, 2.3 if k == "vs" else 1.6, (.9 if s.endswith("_night") else 3.1) if k.startswith(("floor", "room", "stairs", "window_in")) else 0)
