# md remake: Tank review sheets, old model above or left of the new one, same camera and light. Reads the exported FBX, not the .blend (except parts).
#   args: <out folder> <staging folder> <job,job,...> [tile height] [samples] [video args]
import bpy, math, os, re, colorsys, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ROOT = r"C:/Users/User/Documents/battle life/battle lifebattle life/"; ART = ROOT + "Assets/_BattleLife/Art/"; OUT, ST = SCRIPT_ARGS[:2]; JOBS = SCRIPT_ARGS[2].split(","); TH = int(SCRIPT_ARGS[3]) if len(SCRIPT_ARGS) > 3 else 520; SMP = int(SCRIPT_ARGS[4]) if len(SCRIPT_ARGS) > 4 else 24; os.makedirs(OUT, exist_ok=True); result = {}; F = np.float32
OLD = os.environ.get("BL_OLD_MODELS", ART + "Models") + "/Characters/"; N = "SK_Zombie_Tank"
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SMP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 64; sc.render.use_persistent_data = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8; sc.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.30, .34, .40, 1); L = []
for e, r, a, c in ((4.6, (50, 0, -40), 6, (1, .95, .88)), (3.2, (62, 0, 150), 12, (.68, .82, 1)), (.9, (70, 0, 60), 30, (1, 1, 1))): l = bpy.data.lights.new("l", 'SUN'); l.energy = e; l.angle = math.radians(a); l.color = c; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); L.append((o, r))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = 'VERTICAL'; cam.data.clip_start = .01
def aim(yaw, pit, tgt, size, dist=None): y, p = math.radians(yaw), math.radians(pit); d = dist or max(size * 2.6, .5); T = Vector(tgt); cam.location = T + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * d; cam.rotation_euler = (T - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle_y = 2 * math.atan(size / 2 / d); [setattr(o, "rotation_euler", (math.radians(r[0]), 0, y + math.radians(r[2]))) for o, r in L]
def shot(yaw, pit, tgt, size, asp, dist=None, th=None, bright=1.0):
    th = th or TH; aim(yaw, pit, tgt, size, dist); bg.inputs[1].default_value = .8 * bright
    for (o, r), e_ in zip(L, (4.6, 3.2, .9)): o.data.energy = e_ * bright
    sc.render.resolution_x, sc.render.resolution_y = int(th * asp), th; sc.render.filepath = OUT + "/_t%d.png" % os.getpid(); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); a = np.empty(im.size[0] * im.size[1] * 4, F); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4).copy(); bpy.data.images.remove(im); os.remove(sc.render.filepath); return a
def grid(rows, name, gap=6):
    wd = max(sum(t.shape[1] + gap for t in r) - gap for r in rows); out = []
    for r in rows: line = np.concatenate([x for t in r for x in (t, np.ones((t.shape[0], gap, 4), F) * .02)][:-1], 1); line = np.pad(line, ((0, gap), (0, wd - line.shape[1]), (0, 0))); line[..., 3] = 1; out.append(line)
    A = np.concatenate(out[::-1], 0); im = bpy.data.images.new("g", A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = OUT + "/" + name; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im); result[name] = [A.shape[1], A.shape[0]]
def tex(nt, p, data): t = nt.nodes.new("ShaderNodeTexImage"); i = bpy.data.images.load(p, check_existing=True); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; i.alpha_mode = 'CHANNEL_PACKED'; t.image = i; return t
def mat(new, vn="", cull=False, es=4.0):
    d = (ST if new else OLD) + "/Textures/T_Zombie_Tank"; k = "_" + vn if vn else ""; m = bpy.data.materials.new("z%d%s%d" % (new, vn, cull)); m.use_nodes = True; nt = m.node_tree; K = nt.links.new; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); K(tex(nt, d + k + "_BaseColor.png", False).outputs[0], b.inputs["Base Color"]); t = tex(nt, d + "_MaskMap.png", True); s = nt.nodes.new("ShaderNodeSeparateColor"); K(t.outputs[0], s.inputs[0]); K(s.outputs[0], b.inputs["Metallic"])
    i = nt.nodes.new("ShaderNodeMath"); i.operation = 'SUBTRACT'; i.inputs[0].default_value = 1; K(t.outputs[1], i.inputs[1]); K(i.outputs[0], b.inputs["Roughness"]); n = nt.nodes.new("ShaderNodeNormalMap"); K(tex(nt, d + "_Normal.png", True).outputs[0], n.inputs["Color"]); K(n.outputs[0], b.inputs["Normal"]); K(tex(nt, d + k + "_Emission.png", False).outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = es
    if cull: g = nt.nodes.new("ShaderNodeNewGeometry"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); K(g.outputs["Backfacing"], mx.inputs[0]); K(b.outputs[0], mx.inputs[1]); K(tr.outputs[0], mx.inputs[2]); K(mx.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
    return m
def imp(p, anim=False): a = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p, use_anim=anim); return [o for o in bpy.data.objects if o not in a]
def walker():
    """the approved Walker, for comparison"""
    global mat; ob = imp(ROOT + "tools/blender_scripts/remake/draft_zombies/SK_Zombie_Walker.fbx"); d = ROOT + "tools/blender_scripts/remake/draft_zombies/Textures/T_Zombie_Walker"; m = bpy.data.materials.new("w"); m.use_nodes = True; nt = m.node_tree; K = nt.links.new; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); K(tex(nt, d + "_BaseColor.png", False).outputs[0], b.inputs["Base Color"]); t = tex(nt, d + "_MaskMap.png", True); i = nt.nodes.new("ShaderNodeMath"); i.operation = 'SUBTRACT'; i.inputs[0].default_value = 1; K(t.outputs[1], i.inputs[1]); K(i.outputs[0], b.inputs["Roughness"]); n = nt.nodes.new("ShaderNodeNormalMap"); K(tex(nt, d + "_Normal.png", True).outputs[0], n.inputs["Color"]); K(n.outputs[0], b.inputs["Normal"]); K(tex(nt, d + "_Emission.png", False).outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 4
    for o in ob:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(m); o.hide_render = not o.name.split(".")[0].endswith("LOD0")
    return dict(all=ob, rig=next(o for o in ob if o.type == 'ARMATURE'))
def soldier():
    s = imp(ROOT + "tools/blender_scripts/remake/final/SK_Player_Soldier.fbx"); d = ROOT + "tools/blender_scripts/remake/final/Textures/T_Player_Soldier"; m = bpy.data.materials.new("s"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); nt.links.new(tex(nt, d + "_Recruit_BaseColor.png", False).outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .55; nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex(nt, d + "_Normal.png", True).outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    for o in s:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(m); o.hide_render = "LOD0" not in o.name
    return dict(all=s, rig=next(o for o in s if o.type == 'ARMATURE'))
def shift(r, x):
    for o in r["all"]:
        if o.parent is None: o.location.x += x
def zed(new, vn="", cull=False, lod=0):
    ob = imp((ST + "/" if new else OLD) + N + ".fbx"); r = dict(all=ob, new=new, rig=next(o for o in ob if o.type == 'ARMATURE')); m = mat(new, vn, cull)
    for o in ob:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(m); o.hide_render = bool(new) and not o.name.split(".")[0].endswith("LOD%d" % lod); r["mesh"] = o if not o.hide_render else r.get("mesh")
    return r
def kill(r): [bpy.data.objects.remove(o, do_unlink=True) for o in r["all"]]
CLIPS = {}
def clips():
    if not CLIPS: a = set(bpy.data.actions); ob = imp(ART + "Animations/SK_Zombie_Tank_Anims.fbx", True); [bpy.data.objects.remove(o, do_unlink=True) for o in ob]; CLIPS.update({re.sub(r"\.\d+$", "", x.name.split("|")[-1]): x for x in bpy.data.actions if x not in a})
    for x in CLIPS.values(): x.use_fake_user = True
    return CLIPS
def play(rig, act, fr):
    rig.animation_data_create(); rig.animation_data.action = act
    try: rig.animation_data.action_slot = act.slots[0]
    except Exception: pass
    sc.frame_set(int(fr), subframe=fr % 1)
FULL = (0, -.02, 1.10); H = (0, -.26, 2.005); SZ = 2.42
def walkact():
    a = set(bpy.data.actions); ob = imp(ST + "/" + N + "_Anims.fbx", True); [bpy.data.objects.remove(o, do_unlink=True) for o in ob]; x = next(x for x in bpy.data.actions if x not in a and "Walk" in x.name); x.use_fake_user = True; return x
if "body" in JOBS: r = zed(1); grid([[shot(*s) for s in ((0, 3, FULL, SZ, .92), (-38, 5, FULL, SZ, .92), (38, 5, FULL, SZ, .92), (-90, 3, FULL, SZ, .62), (180, 3, FULL, SZ, .92))]], "tank_body.png"); kill(r)
if "oldnew" in JOBS:
    rows = []
    for new in (0, 1): r = zed(new); rows.append([shot(*s) for s in ((-32, 5, FULL, SZ, .92), (90, 3, FULL, SZ, .92), (150, 5, FULL, SZ, .92))] + [shot(-12, 2, H, .52, .92)]); kill(r)
    grid(rows, "tank_old_top_new_bottom.png")
if "face" in JOBS: r = zed(1); grid([[shot(y, p, H, .46, 1.0) for y, p in ((-7, 0), (-45, 4), (38, 0), (150, 10))]], "tank_face.png"); kill(r)
if "detail" in JOBS:
    r = zed(1); grid([[shot(-4, 3, (0, -.18, 1.56), .80, 1), shot(-62, 4, (-.40, -.18, 1.68), .66, 1), shot(172, 14, (0, .20, 1.74), .86, 1), shot(150, 6, (.05, .30, 1.42), .80, 1)], [shot(-92, 4, (-.72, -.18, 1.20), .62, 1), shot(-60, 4, (-.93, -.29, .86), .46, 1), shot(80, 4, (.88, -.28, .88), .50, 1), shot(-30, 14, (-.21, -.06, .30), .80, 1)]], "tank_details.png"); kill(r)
if "variants" in JOBS:
    rows = [[], []]
    for vn in ("", "Irradiated", "Rotten"): r = zed(1, vn); rows[0] += [shot(-32, 5, FULL, SZ, .92), shot(148, 5, FULL, SZ, .92)]; rows[1] += [shot(-18, 2, (0, -.18, 1.78), .84, 1.84)]; kill(r)
    grid(rows, "tank_variants_base_irradiated_rotten.png")
def runner():
    d = ROOT + "tools/blender_scripts/remake/draft_zombies/"; ob = imp(d + "SK_Zombie_Runner.fbx"); m = bpy.data.materials.new("rn"); m.use_nodes = True; nt = m.node_tree; K = nt.links.new; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); d += "Textures/T_Zombie_Runner"; K(tex(nt, d + "_BaseColor.png", False).outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .7; n = nt.nodes.new("ShaderNodeNormalMap"); K(tex(nt, d + "_Normal.png", True).outputs[0], n.inputs["Color"]); K(n.outputs[0], b.inputs["Normal"]); K(tex(nt, d + "_Emission.png", False).outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 4
    for o in ob:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(m); o.hide_render = not o.name.split(".")[0].endswith("LOD0")
    return dict(all=ob, rig=next(o for o in ob if o.type == 'ARMATURE'))
if "beside" in JOBS:                                                                     # all at the size the game draws them (scale 1)
    r = zed(1); w_ = walker(); n_ = runner(); s = soldier(); shift(w_, -1.35); shift(n_, 1.35); shift(s, 2.55); grid([[shot(-8, 4, (.55, -.05, 1.08), 2.50, 1.95), shot(16, 4, (.55, -.05, 1.08), 2.50, 1.95)]], "tank_next_to_walker_runner_soldier.png"); [kill(x) for x in (r, w_, n_, s)]
def freeze(z, path, fr):
    a0 = set(bpy.data.actions); ob = imp(path, True); [bpy.data.objects.remove(o, do_unlink=True) for o in ob]; a = next(x for x in bpy.data.actions if x not in a0 and "Walk" in x.name); play(z["rig"], a, a.frame_range[0] + fr); P_ = [pb.matrix_basis.copy() for pb in z["rig"].pose.bones]; z["rig"].animation_data.action = None
    for pb, M in zip(z["rig"].pose.bones, P_): pb.matrix_basis = M
if "far" in JOBS:                                                                        # in motion, seen from 15 and 30 m through the game's 60 degree view, 1080p pixels, enlarged
    DR = ROOT + "tools/blender_scripts/remake/draft_zombies/SK_Zombie_"; z = [walker(), zed(1), runner()]; freeze(z[0], DR + "Walker_Anims.fbx", 12); freeze(z[1], ST + "/" + N + "_Anims.fbx", 8); freeze(z[2], DR + "Runner_Anims.fbx", 8); row = []
    for q, x in zip(z, (-1.25, 0, 1.25)): q["rig"].location = (x, 0, 0)
    for d in (15, 30):
        h = 2.6; px = int(1080 * h / (2 * d * math.tan(math.radians(30)))); k = 3 if d == 15 else 6
        for y in (-20, 25): x = shot(y, 3, (0, 0, 1.08), h, 1.55, dist=d, th=px); row.append(np.repeat(np.repeat(x, k, 0), k, 1))
    H_ = min(x.shape[0] for x in row); grid([[x[:H_] for x in row]], "tank_far_15m_and_30m.png"); [kill(q) for q in z]
if "lods" in JOBS:                                                                       # LOD0, LOD1, LOD2 from left to right: large, then at 12 m and 28 m as the game shows them (enlarged)
    rows = [[], [], []]
    for l in (0, 1, 2):
        r = zed(1, lod=l); rows[0] += [shot(y, 5, FULL, SZ, .92) for y in (-32, 148)]; rows[1] += [shot(-14, 2, (0, -.16, 1.76), .95, 1.84)]
        for d in (12, 28): px = int(1080 * 2.6 / (2 * d * math.tan(math.radians(30)))); k = 3 if d == 12 else 7; x = shot(-30, 3, (0, 0, 1.08), 2.6, 1.0, dist=d, th=px); rows[2].append(np.repeat(np.repeat(x, k, 0), k, 1)[-480:])
        kill(r)
    grid(rows, "tank_lods.png")
if "cull" in JOBS:
    r = zed(1, cull=True); act = walkact(); rows = [[shot(y, 5, FULL, SZ, .92) for y in (-32, 148)] + [shot(0, -25, (0, -.1, .9), 1.7, .9)]]; play(r["rig"], act, act.frame_range[0] + 10); rows += [[shot(y, 5, (0, -.10, 1.06), SZ, .92) for y in (-50, 60, 160)]]; grid(rows, "tank_culled.png"); kill(r)
if "walk" in JOBS:
    r = zed(1, cull=True); act = walkact(); f0 = act.frame_range[0]; n = act.frame_range[1] - f0; grid([[(play(r["rig"], act, f0 + f / 6 * n), shot(y, 4, (0, -.06, 1.06), 2.42, .82))[1] for f in range(6)] for y in (90, -35)], "tank_walk_poses.png"); kill(r)
