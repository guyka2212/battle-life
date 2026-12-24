# md remake: Walker review sheets, old model above or left of the new one, same camera and light. Reads the exported FBX, not the .blend (except parts).
#   args: <out folder> <staging folder> <job,job,...> [tile height] [samples] [video args]
import bpy, math, os, re, colorsys, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ROOT = r"C:/Users/User/Documents/battle life/battle lifebattle life/"; ART = ROOT + "Assets/_BattleLife/Art/"; OUT, ST = SCRIPT_ARGS[:2]; JOBS = SCRIPT_ARGS[2].split(","); TH = int(SCRIPT_ARGS[3]) if len(SCRIPT_ARGS) > 3 else 520; SMP = int(SCRIPT_ARGS[4]) if len(SCRIPT_ARGS) > 4 else 24; os.makedirs(OUT, exist_ok=True); result = {}; F = np.float32
OLD = os.environ.get("BL_OLD_MODELS", ART + "Models") + "/Characters/"; N = "SK_Zombie_Walker"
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
    d = (ST if new else OLD) + "/Textures/T_Zombie_Walker"; k = "_" + vn if vn else ""; m = bpy.data.materials.new("z%d%s%d" % (new, vn, cull)); m.use_nodes = True; nt = m.node_tree; K = nt.links.new; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); K(tex(nt, d + k + "_BaseColor.png", False).outputs[0], b.inputs["Base Color"]); t = tex(nt, d + "_MaskMap.png", True); s = nt.nodes.new("ShaderNodeSeparateColor"); K(t.outputs[0], s.inputs[0]); K(s.outputs[0], b.inputs["Metallic"])
    i = nt.nodes.new("ShaderNodeMath"); i.operation = 'SUBTRACT'; i.inputs[0].default_value = 1; K(t.outputs[1], i.inputs[1]); K(i.outputs[0], b.inputs["Roughness"]); n = nt.nodes.new("ShaderNodeNormalMap"); K(tex(nt, d + "_Normal.png", True).outputs[0], n.inputs["Color"]); K(n.outputs[0], b.inputs["Normal"]); K(tex(nt, d + k + "_Emission.png", False).outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = es
    if cull: g = nt.nodes.new("ShaderNodeNewGeometry"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); K(g.outputs["Backfacing"], mx.inputs[0]); K(b.outputs[0], mx.inputs[1]); K(tr.outputs[0], mx.inputs[2]); K(mx.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
    return m
def imp(p, anim=False): a = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p, use_anim=anim); return [o for o in bpy.data.objects if o not in a]
def zed(new, vn="", cull=False, lod=0):
    ob = imp((ST + "/" if new else OLD) + N + ".fbx"); r = dict(all=ob, new=new, rig=next(o for o in ob if o.type == 'ARMATURE')); m = mat(new, vn, cull)
    for o in ob:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(m); o.hide_render = bool(new) and not o.name.split(".")[0].endswith("LOD%d" % lod); r["mesh"] = o if not o.hide_render else r.get("mesh")
    return r
def kill(r): [bpy.data.objects.remove(o, do_unlink=True) for o in r["all"]]
CLIPS = {}
def clips():
    if not CLIPS: a = set(bpy.data.actions); ob = imp(ART + "Animations/SK_Zombie_Walker_Anims.fbx", True); [bpy.data.objects.remove(o, do_unlink=True) for o in ob]; CLIPS.update({re.sub(r"\.\d+$", "", x.name.split("|")[-1]): x for x in bpy.data.actions if x not in a})
    for x in CLIPS.values(): x.use_fake_user = True
    return CLIPS
def play(rig, act, fr):
    rig.animation_data_create(); rig.animation_data.action = act
    try: rig.animation_data.action_slot = act.slots[0]
    except Exception: pass
    sc.frame_set(int(fr), subframe=fr % 1)
FULL = (0, -.08, .86); H = (.0, -.27, 1.55)
if "body" in JOBS:
    rows = []
    for new in (0, 1): r = zed(new); rows.append([shot(*s) for s in ((0, 3, FULL, 1.86, .66), (-35, 5, FULL, 1.86, .66), (38, 5, FULL, 1.86, .66), (-90, 3, FULL, 1.86, .60), (180, 3, FULL, 1.86, .66))]); kill(r)
    grid(rows, "walker_body_old_top_new_bottom.png")
if "face" in JOBS:
    rows = []
    for new in (0, 1): r = zed(new); rows.append([shot(y, p, H, .34, 1.0) for y, p in ((9, 0), (-35, 4), (50, 0), (170, 10))]); kill(r)
    grid(rows, "walker_face_old_top_new_bottom.png")
if "close" in JOBS:
    rows = []
    for new in (0, 1): r = zed(new); rows.append([shot(20, 4, (.02, -.12, 1.20), .62, 1), shot(-70, 2, (-.45, -.04, .66), .34, 1), shot(-55, 5, (-.38, -.07, .90), .40, 1), shot(-20, 28, (0, -.06, .07), .42, 1)]); kill(r)
    grid(rows, "walker_closeups_old_top_new_bottom.png")
if "detail" in JOBS:
    r = zed(1); grid([[shot(70, 2, (.42, 0, .66), .34, 1), shot(5, 6, (0, -.05, .96), .44, 1), shot(150, 14, (.02, .0, 1.35), .60, 1), shot(-40, 6, (-.17, -.18, 1.38), .34, 1)], [shot(45, 14, (.12, -.05, .08), .32, 1), shot(-45, 14, (-.12, -.06, .10), .34, 1), shot(14, 2, (.01, -.33, 1.47), .13, 1), shot(-15, 3, (0, -.05, .45), .74, 1)]], "walker_details.png"); kill(r)
if "variants" in JOBS:
    rows = [[], []]
    for vn in ("", "Toxic", "Drowned"): r = zed(1, vn); rows[0] += [shot(-32, 5, FULL, 1.86, .62), shot(148, 5, FULL, 1.86, .62)]; rows[1] += [shot(-22, 2, (0, -.24, 1.46), .50, 1.24)]; kill(r)
    grid(rows, "walker_variants_base_toxic_drowned.png")
if "lods" in JOBS:
    row = [];
    for l_ in range(3): r = zed(1, lod=l_); row += [shot(-32, 5, FULL, 1.86, .62), shot(150, 5, FULL, 1.86, .62)]; result["lod%d" % l_] = sum(len(p.vertices) - 2 for p in r["mesh"].data.polygons); kill(r)
    grid([row], "walker_lods_0_1_2.png")
WF = (1, 7, 14, 21, 28, 35); DF = (6, 12, 18, 25, 37)
if "clips" in JOBS:
    A = clips(); result["clips"] = {k: list(v.frame_range) for k, v in A.items()}; W_ = {0: [], 1: []}; Dd = {0: [], 1: []}
    for new in (0, 1):
        r = zed(new); W_[new] = [(play(r["rig"], A["A_Zombie_Walk"], f), shot(-58, 5, (0, -.12, .86), 1.9, .70))[1] for f in WF]; Dd[new] = [(play(r["rig"], A["A_Zombie_Death"], f), shot(-70, 8, (0, .40, .62), 2.3, .84))[1] for f in DF]; kill(r)
    grid([W_[0], W_[1]], "walker_walk_clip_old_top_new_bottom.png"); grid([Dd[0], Dd[1]], "walker_death_clip_old_top_new_bottom.png")
if "stress" in JOBS:                                                                    # the new body only, back faces culled as in the game, close to every joint
    A = clips(); r = zed(1, cull=True); rows = []
    for c, f in (("Walk", 7), ("Walk", 21), ("Walk", 35), ("Death", 12), ("Death", 37)):
        play(r["rig"], A["A_Zombie_" + c], f); pb = r["rig"].pose.bones; P_ = lambda b: r["rig"].matrix_world @ pb[b].head; up = (P_("Chest") + P_("Neck")) / 2; lo = (P_("LeftLowerLeg") + P_("RightLowerLeg")) / 2; rows.append([shot(-50, 6, up, .95, 1), shot(130, 6, up, .95, 1), shot(-50, 6, lo, 1.0, 1), shot(130, 6, lo, 1.0, 1), shot(-20, 0, P_("LeftHand"), .5, 1), shot(-60, 0, P_("RightHand"), .5, 1)])
    grid(rows, "walker_joints_in_clips_culled.png"); kill(r)
if "pits" in JOBS:                                                                      # arm holes, collar and shoulder in the poses that open them most
    A = clips(); rows = []
    for cu in (False, True):
        r = zed(1, cull=cu); row = []
        for c, f in (("Walk", 21), ("Walk", 35), ("Death", 12)):
            play(r["rig"], A["A_Zombie_" + c], f); pb = r["rig"].pose.bones
            for b, y in (("RightUpperArm", -70), ("LeftUpperArm", 130)): row.append(shot(y, 0, r["rig"].matrix_world @ pb[b].head + Vector((0, 0, -.10)), .46, 1))
        rows.append(row); kill(r)
    grid(rows, "walker_armpits_doublesided_top_culled_bottom.png")
if "cull" in JOBS:
    r = zed(1); a = [shot(y, 5, FULL, 1.86, .62) for y in (-32, 148)]; kill(r); r = zed(1, cull=True); b = [shot(y, 5, FULL, 1.86, .62) for y in (-32, 148)] + [shot(0, -25, (0, -.1, .55), 1.3, .8), shot(-10, 40, (0, -.2, 1.3), .8, .8)]; grid([a + b], "walker_doublesided_left_culled_right.png"); kill(r)
if "dusk" in JOBS:
    A = clips(); rows = []
    for new in (0, 1):
        r = zed(new); play(r["rig"], A["A_Zombie_Walk"], 14); a_ = [shot(yw, 4, FULL, 1.95, .72, bright=.14) for yw in (-30, 150)]
        for yw in (-30, 30): s_ = shot(yw, 2, FULL, 2.02, .72, dist=15, th=126, bright=.5); a_.append(np.pad(np.repeat(np.repeat(s_, 3, 0), 3, 1), ((0, max(0, TH - 378)), (0, 0), (0, 0)))[:TH])
        rows.append(a_); kill(r)
    grid(rows, "walker_dark_and_15m_old_top_new_bottom.png")
if "beside" in JOBS:                                                                   # next to the approved soldier
    r = zed(1); s = imp(ROOT + "tools/blender_scripts/remake/final/SK_Player_Soldier.fbx"); d = ROOT + "tools/blender_scripts/remake/final/Textures/T_Player_Soldier"; m = bpy.data.materials.new("s"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); nt.links.new(tex(nt, d + "_Recruit_BaseColor.png", False).outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .55; nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex(nt, d + "_Normal.png", True).outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    for o in s:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(m); o.hide_render = "LOD0" not in o.name
        if o.parent is None: o.location.x += 1.15
    grid([[shot(-15, 4, (.55, -.05, .95), 2.05, 1.25), shot(12, 4, (.55, -.05, .95), 2.05, 1.25)]], "walker_next_to_soldier.png"); kill(r); kill(dict(all=s))
if "parts" in JOBS:
    with bpy.data.libraries.load(ST + "/" + N + "_v2.blend") as (s, d): d.objects = [n for n in s.objects if n.startswith("ZP_")]
    ob = [o for o in d.objects if o]
    for o in ob: sc.collection.objects.link(o); M = o.matrix_basis.copy(); o.parent = None; o.modifiers.clear(); o.matrix_world = M; o.hide_render = False
    names = sorted({re.sub(r"_[LR]$", "", o.name) for o in ob}); sv = [list(o.data.materials) for o in ob]; VW = [(0, 3, FULL, 1.86, .66), (180, 3, FULL, 1.86, .66), (-35, 5, FULL, 1.86, .66)]
    def flat():
        for o in ob: i = names.index(re.sub(r"_[LR]$", "", o.name)); c = colorsys.hsv_to_rgb((i * .381966) % 1, .45 + .35 * (i % 3) / 2, .35 + .5 * ((i * 7) % 5) / 4); m = bpy.data.materials.new("f"); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .7; o.data.materials.clear(); o.data.materials.append(m)
    def real():
        for o, m in zip(ob, sv): o.data.materials.clear(); [o.data.materials.append(x) for x in m]
    flat(); A_ = [shot(*v) for v in VW]; grid([A_], "walker_part_colours.png"); real(); result["pieces"] = len(ob)
    EX = dict(Head=(0, 0, .34), Teeth=(0, -.24, .30), GumsTongue=(0, -.24, .18), Eyes=(0, -.30, .42), JawBone=(.26, -.10, .26), JawMuscle=(.26, 0, .40), Hair=(0, .16, .62), Hand_L=(.12, 0, -.16), Hand_R=(-.12, 0, -.16), Nails_L=(.20, 0, -.28), Nails_R=(-.20, 0, -.28), BareLeg_R=(-.10, 0, -.12), ToeNails_R=(-.10, -.16, -.12), Toes_L=(.10, -.18, -.12), ToeNails_L=(.10, -.30, -.12), Ribs=(.20, -.34, .0), ForearmBones_R=(-.20, 0, .0), BrokenBoot_L=(.12, 0, -.20), BootSole_L=(.12, 0, -.32), Laces_L=(.26, 0, -.08), Sock_L=(.12, 0, -.04), Belt=(0, 0, -.02), Buckle=(0, -.26, -.02), BeltEnd=(.05, -.30, -.10), IDBadge=(0, -.52, .02), Lanyard=(0, -.46, .06), Watch_L=(.22, 0, .02), Bandage_R=(-.22, 0, .02), Rebar=(.22, .16, .32), ShirtCollar=(0, 0, .16), Boils=(-.26, -.10, .18), Moss=(.24, .0, .20), WorkShirt=(0, .62, .06), Trousers=(0, -.52, -.10), Undershirt=(0, -.30, .0))
    for o in ob: o.location = EX.get(o.name[3:].split(".")[0], (0, 0, 0))
    V2 = [(-52, 8, (0, -.05, 1.02), 2.75, 1.0), (128, 8, (0, .05, 1.02), 2.75, 1.0)]; A_ = [shot(*v) for v in V2]; flat(); A_.append(shot(*V2[0])); grid([A_], "walker_exploded.png")
if "video" in JOBS:                                                                     # frames for ffmpeg: turntable, then the walk clip; args: first last
    a, b = int(SCRIPT_ARGS[5]), int(SCRIPT_ARGS[6]); A = clips(); r = zed(1, cull=True); fl = bpy.data.meshes.new("fl"); fl.from_pydata([(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [], [(0, 1, 2, 3)]); fo = bpy.data.objects.new("fl", fl); sc.collection.objects.link(fo); fm = bpy.data.materials.new("fl"); fm.use_nodes = True; next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs["Base Color"].default_value = (.12, .13, .14, 1); fl.materials.append(fm); T1, WL = 96, 42; bg.inputs[1].default_value = .55
    sc.render.resolution_x, sc.render.resolution_y = int(TH * .8), TH
    for f in range(a, b):
        fn = OUT + "/f_%04d.png" % f
        if os.path.exists(fn): continue
        if f < T1: play(r["rig"], A["A_Zombie_Walk"], 1 + 0); aim(-30 + 360 * f / T1, 6, (0, -.08, .86), 2.0)
        else: k = f - T1; play(r["rig"], A["A_Zombie_Walk"], 1 + k % WL); aim((-55, 25, 140)[min(k // (WL * 2), 2)], 6, (0, -.10, .86), 2.05)
        sc.render.filepath = fn; bpy.ops.render.render(write_still=True)
