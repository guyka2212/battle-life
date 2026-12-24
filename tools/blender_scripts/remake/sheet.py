# md remake: old/new comparison renders. Same camera and light for every tile. CPU Cycles, small by default.
#   args: <out folder> <staging folder> <job,job,...> [tile height]
import bpy, math, os, json, numpy as np
from mathutils import Vector, Matrix, Quaternion
ROOT = r"C:/Users/User/Documents/battle life/battle lifebattle life/"; ART = ROOT + "Assets/_BattleLife/Art/"; OUT, ST = SCRIPT_ARGS[:2]; JOBS = SCRIPT_ARGS[2].split(","); TH = int(SCRIPT_ARGS[3]) if len(SCRIPT_ARGS) > 3 else 480; SMP = int(SCRIPT_ARGS[4]) if len(SCRIPT_ARGS) > 4 else 24; os.makedirs(OUT, exist_ok=True); result = {}
F = np.float32; OLD = os.environ.get("BL_OLD_MODELS", ART + "Models") + "/"      # folder with the original Characters/ and Weapons/ (Assets holds the new soldier since the import)
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SMP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.render.use_persistent_data = True; sc.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.30, .34, .40, 1); bg.inputs[1].default_value = .8
L = []
for e, r, a, c in ((4.6, (50, 0, -40), 6, (1, .95, .88)), (3.2, (62, 0, 150), 12, (.68, .82, 1)), (.9, (70, 0, 60), 30, (1, 1, 1))):
    l = bpy.data.lights.new("l", 'SUN'); l.energy = e; l.angle = math.radians(a); l.color = c; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); L.append((o, r))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = 'VERTICAL'; cam.data.clip_start = .01
def shot(yaw, pit, tgt, size, asp, dist=None, th=None, bright=1.0):
    """size = visible height in metres at the target"""
    th = th or TH; y, p = math.radians(yaw), math.radians(pit); d = dist or max(size * 2.6, .5); T = Vector(tgt); cam.location = T + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * d; cam.rotation_euler = (T - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle_y = 2 * math.atan(size / 2 / d)
    bg.inputs[1].default_value = .8 * bright
    for (o, r), e_ in zip(L, (4.6, 3.2, .9)): o.data.energy = e_ * bright
    for o, r in L: o.rotation_euler = (math.radians(r[0]), 0, y + math.radians(r[2]))
    sc.render.resolution_x, sc.render.resolution_y = int(th * asp), th; sc.render.filepath = OUT + "/_t%d.png" % os.getpid(); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); a = np.empty(im.size[0] * im.size[1] * 4, F); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4).copy(); bpy.data.images.remove(im); os.remove(sc.render.filepath); return a
def grid(rows, name, gap=6):
    wd = max(sum(t.shape[1] + gap for t in r) - gap for r in rows); out = []
    for r in rows:
        line = np.concatenate([x for t in r for x in (t, np.ones((t.shape[0], gap, 4), F) * .02)][:-1], 1); line = np.pad(line, ((0, gap), (0, wd - line.shape[1]), (0, 0))); line[..., 3] = 1; out.append(line)
    A = np.concatenate(out[::-1], 0); im = bpy.data.images.new("g", A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = OUT + "/" + name; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im); result[name] = [A.shape[1], A.shape[0]]
def tex(nt, p, data): t = nt.nodes.new("ShaderNodeTexImage"); i = bpy.data.images.load(p, check_existing=True); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; i.alpha_mode = 'CHANNEL_PACKED'; t.image = i; return t
def pbr(name, bc, msk, nor, emi=None, es=4.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); K = nt.links.new
    K(tex(nt, bc, False).outputs[0], b.inputs["Base Color"]); t = tex(nt, msk, True); s = nt.nodes.new("ShaderNodeSeparateColor"); K(t.outputs[0], s.inputs[0]); K(s.outputs[0], b.inputs["Metallic"]); i = nt.nodes.new("ShaderNodeMath"); i.operation = 'SUBTRACT'; i.inputs[0].default_value = 1; K(t.outputs[1], i.inputs[1]); K(i.outputs[0], b.inputs["Roughness"])
    n = nt.nodes.new("ShaderNodeNormalMap"); K(tex(nt, nor, True).outputs[0], n.inputs["Color"]); K(n.outputs[0], b.inputs["Normal"])
    if emi: K(tex(nt, emi, False).outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = es
    return m
def imp(p):
    a = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p, use_anim=False); return [o for o in bpy.data.objects if o not in a]
def sold_mat(new, sid="Recruit"):
    d = (ST if new else OLD + "Characters") + "/Textures/T_Player_Soldier"; ap = "_ApexWarden" if sid == "ApexWarden" else ""; return pbr("ms_%d_%s" % (new, sid), d + "_%s_BaseColor.png" % sid, d + ap + "_MaskMap.png", d + "_Normal.png", d + "_%s_Emission.png" % sid)
def soldier(new, sid="Recruit"):
    ob = imp(ST + "/SK_Player_Soldier.fbx" if new else OLD + "Characters/SK_Player_Soldier.fbx"); m = sold_mat(new, sid); r = dict(all=ob, new=new)
    for o in ob:
        if o.type == 'ARMATURE': r["rig"] = o
        if o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(m); keep = "LOD0" in o.name or ("Crest" in o.name and sid == "ApexWarden"); keep = keep and "Closed" not in o.name; o.hide_render = not keep
            if "LOD0" in o.name and "Glove" not in o.name: r["lod0"] = o
        if o.name.startswith("Socket_Weapon_R_Rifle"): r["mount"] = o
    return r
def vis(r, on):
    for o in r["all"]:
        if o.type == 'MESH': o.hide_render = "Closed" in o.name or not (on and ("LOD0" in o.name or "SM_Wpn" in o.name))
WC = {"M_Wpn_Body": ((.17, .18, .2), .7, .36, 0), "M_Wpn_Metal": ((.06, .062, .068), .9, .3, 0), "M_Wpn_Grip": ((.025, .025, .027), 0, .75, 0), "M_Wpn_Accent": ((.75, .28, .03), .3, .4, 0), "M_Wpn_Glow": ((.1, .8, 1), 0, .5, 3), "Glass": ((.55, .8, .85), 0, .04, 0)}
WS = json.load(open(ART + 'Models/Weapons/WeaponSkins.json'))['skins']; GM = WS['Gunmetal']
for k_ in list(WC):
    if k_ in GM: g_ = GM[k_]; WC[k_] = (tuple(g_['baseColor']) if max(g_['baseColor']) > 0 else tuple(g_['emission']), g_['metallic'], 1 - g_['smoothness'], g_['emissionIntensity'])
INT = {k: max(q["emissionIntensity"] for q in v.values()) for k, v in WS.items()}
def display_mat(txt="27"):
    """review only: stands in for the live counter gp draws; also proves the quad's UVs are upright and not mirrored"""
    m = bpy.data.materials.get("disp") or bpy.data.materials.new("disp")
    if m.use_nodes and any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes): return m
    W_, H_ = 148, 184; a = np.zeros((H_, W_, 4), F); a[..., :3] = (.004, .006, .008); a[..., 3] = 1; SG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}; w, h, k = 44, 76, 9
    for i, ch in enumerate(txt):
        x, y = 22 + i * 60, 70; R_ = {"a": (x, y + h - k, w, k), "g": (x, y + h // 2 - k // 2, w, k), "d": (x, y, w, k), "f": (x, y + h // 2, k, h // 2), "b": (x + w - k, y + h // 2, k, h // 2), "e": (x, y, k, h // 2), "c": (x + w - k, y, k, h // 2)}
        for q in SG[ch]: X, Y, w_, h_ = R_[q]; a[Y:Y + h_, X:X + w_, :3] = (1, .42, .08)
    for i in range(9): a[26:40, 18 + i * 13:27 + i * 13, :3] = (1, .42, .08) if i < 8 else (.10, .04, .01)
    im = bpy.data.images.new("dispim", W_, H_); im.pixels.foreach_set(a.ravel()); im.pack(); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; nt.links.new(tx.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 2; b.inputs["Base Color"].default_value = (.004, .005, .006, 1); return m
def rifle(new, skin="Gunmetal"):
    ob = imp((ST if new else OLD + "Weapons") + "/SM_Wpn_AssaultRifle.fbx")
    for o in ob:
        if o.type != 'MESH': continue
        for s in o.material_slots:
            n = s.material.name.split(".")[0]; d = ST + "/Textures/T_Wpn_AssaultRifle"
            if n == "M_Wpn_Display": s.material = display_mat(); continue
            if new and n != "Glass": k = "ar_new" + skin; s.material = bpy.data.materials.get(k) or pbr(k, d + "_%s_BaseColor.png" % skin, d + "_MaskMap.png", d + "_Normal.png", d + "_%s_Emission.png" % skin, INT.get(skin, 6)); s.material.name = k; continue
            c, me, ro, em = WC[n]; m = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Metallic"].default_value = me; b.inputs["Roughness"].default_value = ro
            if em: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = em
            if n == "Glass": b.inputs["Alpha"].default_value = .14
            s.material = m
    return ob
def root(ob, n): return next(o for o in ob if o.type == 'MESH' and not o.name.split(".")[0].endswith("_Mag"))
def hold(r, new):
    """rifle under Socket_Weapon_R_Rifle with identity rotation, exactly as CharacterAnimator does in the game"""
    g = rifle(new); b = root(g, 0); b.parent = r["mount"]; b.matrix_parent_inverse = Matrix.Identity(4); b.matrix_basis = Matrix.Diagonal((*b.scale, 1)); r["all"] += g; return g
HAND_FROM_GRIP = Quaternion((.657152, -.657152, -.261059, .261059))   # imported-in-Blender version of CharacterAnimMath.HandFromGrip: hand = socket * this (remade guns only)
def grip_ik(r):
    """CharacterAnimMath.ReachWithClavicle + SolveTwoBone on the left arm, as CharacterAnimator.LateUpdate runs them for rifle clips"""
    up = bpy.context.view_layer.update; up(); rig = r["rig"]; pb = rig.pose.bones; WM_ = rig.matrix_world; tg = WM_.inverted() @ next(o for o in r["all"] if o.name.startswith("Socket_Grip_L")).matrix_world.translation; C, U, L_, H = [pb["Left" + n] for n in ("Shoulder", "UpperArm", "LowerArm", "Hand")]
    def turn(b, q): M = b.matrix.copy(); T = Matrix.Translation(M.translation); b.matrix = T @ q.to_matrix().to_4x4() @ T.inverted() @ M; up()
    g0 = (H.matrix.translation - tg).length; reach = ((L_.matrix.translation - U.matrix.translation).length + (H.matrix.translation - L_.matrix.translation).length) * .985; cp = C.matrix.translation.copy(); fr = U.matrix.translation - cp; swing = 0
    if (tg - U.matrix.translation).length > reach:
        to = tg - cp; an = fr.angle(to); ax = fr.cross(to).normalized(); mx = min(math.radians(30), an); lo, hi = 0, 1
        for _ in range(12): mid = (lo + hi) / 2; p = cp + Matrix.Rotation(mx * mid, 3, ax) @ fr; lo, hi = (lo, mid) if (tg - p).length <= reach else (mid, hi)
        from mathutils import Quaternion; swing = math.degrees(mx * hi); turn(C, Quaternion(ax, mx * hi))
    from mathutils import Quaternion
    HR = H.matrix.to_quaternion(); a, b, c = [x.matrix.translation.copy() for x in (U, L_, H)]; ab, cb = (b - a).length, (c - b).length; at = max(1e-4, min((tg - a).length, ab + cb - 1e-4)); A0, B0 = (c - a).angle(b - a), (a - b).angle(c - b); cl = lambda v: max(-1, min(1, v)); A1 = math.acos(cl((cb * cb - ab * ab - at * at) / (-2 * ab * at))); B1 = math.acos(cl((at * at - ab * ab - cb * cb) / (-2 * ab * cb))); ax = (c - a).cross(b - a).normalized()
    turn(L_, Quaternion(ax, B1 - B0)); turn(U, Quaternion(ax, A1 - A0)); turn(U, (H.matrix.translation - a).rotation_difference(tg - a)); SR = (WM_.inverted() @ next(o for o in r["all"] if o.name.startswith("Socket_Grip_L")).matrix_world).to_quaternion(); HR = SR @ HAND_FROM_GRIP if r.get("new") else HR; M = HR.to_matrix().to_4x4(); M.translation = H.matrix.translation; H.matrix = M; up()
    keep = {b.name: b.matrix_basis.copy() for b in pb}; rig.animation_data.action = None                # else the render re-applies the clip over the IK pose
    for n, m_ in keep.items(): pb[n].matrix_basis = m_
    up()
    return dict(clip_gap_mm=round(g0 * 1000, 1), left_mm=round((H.matrix.translation - tg).length * 1000, 2), clavicle_deg=round(swing, 1))
def clips():
    a = set(bpy.data.actions); ob = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=ART + "Animations/SK_Player_Soldier_Anims.fbx"); new = [o for o in bpy.data.objects if o not in ob]
    for o in new: o.hide_render = True
    return {x.name.split("|")[1] if "|" in x.name else x.name: x for x in bpy.data.actions if x not in a}, next(o for o in new if o.type == 'ARMATURE')
def play(rig, act, fr):
    rig.animation_data_create(); rig.animation_data.action = act
    try: rig.animation_data.action_slot = act.slots[0]
    except Exception: pass
    sc.frame_set(fr)
FULL = (0, 0, .95)
if "sold" in JOBS or "head" in JOBS:
    for tag, S_ in (("sold", [(0, 3, FULL, 2.02, .82), (180, 3, FULL, 2.02, .82), (-90, 3, FULL, 2.02, .5), (-32, 6, FULL, 2.02, .82)]), ("head", [(-32, 5, (0, -.01, 1.70), .50, 1.0), (148, 8, (0, 0, 1.60), .72, 1.0), (-28, 8, (0, 0, 1.32), .74, 1.0)])):
        if tag not in JOBS: continue
        rows = []
        for new in (0, 1): r = soldier(new); rows.append([shot(*s) for s in S_]); [bpy.data.objects.remove(o, do_unlink=True) for o in r["all"]]
        grid(rows, "soldier_%s_old_top_new_bottom.png" % ("body" if tag == "sold" else "closeups"))
if "detail" in JOBS:
    r = soldier(1); grid([[shot(60, 10, (.77, 0, .95), .36, 1), shot(-75, 10, (-.77, 0, .95), .36, 1), shot(-50, 18, (-.13, -.05, .12), .40, 1)], [shot(-40, 10, (-.42, 0, 1.3), .62, 1), shot(-28, 6, (0, 0, .62), .9, 1), shot(150, 8, (0, 0, .62), .9, 1)]], "soldier_details.png"); [bpy.data.objects.remove(o, do_unlink=True) for o in r["all"]]
if "skins" in JOBS:
    row = []
    for sid in ("Recruit", "Arctic", "DesertOps", "CrimsonVanguard", "NeonCyan", "ApexWarden"): r = soldier(1, sid); row.append(shot(-28, 5, FULL, 2.02, .56)); [bpy.data.objects.remove(o, do_unlink=True) for o in r["all"]]
    grid([row], "soldier_skins.png")
if "lods" in JOBS:
    r = soldier(1); ms = [next(o for o in r["all"] if o.name.split(".")[0].endswith("LOD%d" % i)) for i in range(3)]; row = []
    for m in ms:
        for o in ms: o.hide_render = o is not m
        row.append(shot(-28, 5, FULL, 2.02, .6))
    grid([row], "soldier_lods.png"); [bpy.data.objects.remove(o, do_unlink=True) for o in r["all"]]
if any(j in JOBS for j in ("anim", "hold", "stress")):
    A, crig = clips(); result["clips"] = {k: [int(x) for x in v.frame_range] for k, v in A.items()}; rows = {0: [], 1: []}; hr = []
    for new in ((0, 1) if "anim" in JOBS or "hold" in JOBS else (1,)):
        r = soldier(new); hold(r, new)
        if "anim" in JOBS:
            for c, fr, yw in (("RifleIdle", 1, -30), ("RifleWalk", 8, -60), ("RifleRun", 6, -60), ("RifleRun", 15, 140), ("RifleFire", 3, -30), ("RifleWalk", 23, 140)): play(r["rig"], A["A_Soldier_" + c], fr); grip_ik(r); rows[new].append(shot(yw, 5, (0, -.08, .95), 2.05, .72))
        if "hold" in JOBS: play(r["rig"], A["A_Soldier_RifleIdle"], 1); grip_ik(r); hr.append([shot(-32, 5, (0, -.12, 1.2), 1.35, .9), shot(35, 5, (0, -.12, 1.2), 1.35, .9), shot(150, 6, (0, 0, 1.2), 1.35, .9)])
        if "stress" in JOBS and new:
            play(r["rig"], A["A_Soldier_RifleRun"], 6); grip_ik(r); t1 = [shot(-60, 5, (0, -.05, 1.25), .9, 1), shot(60, 5, (0, -.05, 1.25), .9, 1), shot(-60, 5, (0, -.05, .55), .95, 1), shot(140, 5, (0, 0, .55), .95, 1)]
            r["rig"].animation_data.action = None; pb = r["rig"].pose.bones
            for b in pb: b.matrix_basis = Matrix.Identity(4)
            def rot(n, ax, deg):
                bpy.context.view_layer.update(); b = pb[n]; M = b.matrix.copy(); R3 = Matrix.Rotation(math.radians(deg), 4, ax); b.matrix = Matrix.Translation(M.translation) @ R3 @ Matrix.Translation(-M.translation) @ M; bpy.context.view_layer.update()
            for sd in ("Left", "Right"): rot(sd + "UpperLeg", 'X', -88); rot(sd + "LowerLeg", 'X', 112); rot(sd + "Foot", 'X', -24)
            rot("Spine", 'X', 22); [rot(s_ + "UpperArm", 'X', -48) for s_ in ("Left", "Right")]
            vis(r, True); [setattr(o, "hide_render", True) for o in r["all"] if "Wpn" in o.name]; t2 = [shot(-50, 5, (0, -.1, 1.0), 1.7, 1), shot(-90, 5, (0, -.1, 1.0), 1.7, 1), shot(140, 5, (0, -.1, 1.0), 1.7, 1), shot(-20, 25, (0, -.2, .9), 1.0, 1)]
            for b in pb: b.matrix_basis = Matrix.Identity(4)
            rot("LeftUpperLeg", 'X', -75); rot("LeftLowerLeg", 'X', 12); rot("RightUpperLeg", 'X', -62); rot("RightLowerLeg", 'X', 105); rot("Spine", 'X', -20); rot("Chest", 'X', 25); rot("LeftUpperArm", 'X', 25); rot("RightUpperArm", 'X', -45)
            t2b = [shot(-50, 8, (0, -.2, 1.0), 1.7, 1), shot(-90, 5, (0, -.2, 1.0), 1.7, 1), shot(140, 8, (0, -.1, 1.0), 1.7, 1), shot(-10, 20, (0, -.2, .95), 1.1, 1)]; vis(r, True); play(r["rig"], A["A_Soldier_RifleWalk"], 8); grip_ik(r); t0 = [shot(-60, 5, (0, -.05, 1.25), .9, 1), shot(60, 5, (0, -.05, 1.25), .9, 1), shot(-60, 5, (0, -.05, .55), .95, 1), shot(140, 5, (0, 0, .55), .95, 1)]; grid([t0, t1, t2, t2b], "soldier_walk_run_crouch_slide_check.png")
        [bpy.data.objects.remove(o, do_unlink=True) for o in r["all"]]
    if "anim" in JOBS: grid([rows[0], rows[1]], "soldier_clips_old_top_new_bottom.png")
    if "hold" in JOBS: grid(hr, "soldier_holding_rifle_old_top_new_bottom.png")
if "dusk" in JOBS:                                                                  # dark light, and the size a player sees at 15 m (60 degree view, 1080p) enlarged 3x
    A, crig = clips(); rows = []
    for new in (0, 1):
        r = soldier(new); hold(r, new); play(r["rig"], A["A_Soldier_RifleIdle"], 1); grip_ik(r); a_ = [shot(yw, 4, FULL, 2.02, .75, bright=.16) for yw in (-30, 150)]
        for yw in (-30, 150): s_ = shot(yw, 2, FULL, 2.02, .75, dist=15, th=126, bright=.5); a_.append(np.pad(np.repeat(np.repeat(s_, 3, 0), 3, 1), ((0, max(0, TH - 378)), (0, 0), (0, 0)))[:TH])
        rows.append(a_); [bpy.data.objects.remove(o, do_unlink=True) for o in r["all"]]
    grid(rows, "soldier_dark_and_15m_old_top_new_bottom.png")
if "rifle" in JOBS or "gunclose" in JOBS:
    C = (0, -.13, -.02); rows = []; cl = []
    for new in (0, 1):
        g = rifle(new)
        if "rifle" in JOBS: rows.append([shot(90, 0, C, .42, 2.45), shot(-90, 0, C, .42, 2.45)]); rows.append([shot(52, 14, C, .46, 2.24), shot(130, 16, C, .46, 2.24)])
        if "gunclose" in JOBS: cl.append([shot(62, 14, (0, -.03, .02), .26, 1.5), shot(152, 24, (0, 0, .09), .20, 1.5), shot(40, 10, (0, -.47, .02), .22, 1.5)])
        [bpy.data.objects.remove(o, do_unlink=True) for o in g]
    if rows: grid(rows, "rifle_old_top_new_bottom.png")
    if cl: grid(cl, "rifle_closeups_old_top_new_bottom.png")

if "gunskins" in JOBS:
    row = []
    for sk_ in WS: g = rifle(1, sk_); row.append(shot(52, 14, (0, -.13, -.02), .46, 1.9)); [bpy.data.objects.remove(o, do_unlink=True) for o in g]
    grid([row[i:i + 3] for i in range(0, 9, 3)], "rifle_skins.png")
if "display" in JOBS:
    g = rifle(1); grid([[shot(180, 55, (0, .085, .078), .10, 1.2), shot(180, 12, (0, .06, .09), .16, 1.2), shot(128, 26, (0, .07, .075), .16, 1.2)]], "rifle_display.png"); [bpy.data.objects.remove(o, do_unlink=True) for o in g]
if "grip" in JOBS:
    A, crig = clips(); r = soldier(1); hold(r, 1); rows = []; pb = r["rig"].pose.bones
    for c, fr in (("RifleIdle", 1), ("RifleWalk", 8), ("RifleRun", 6), ("RifleFire", 3), ("Crouch", 1)):
        for b in pb: b.matrix_basis = Matrix.Identity(4)
        play(r["rig"], A["A_Soldier_" + c.replace("Crouch", "RifleIdle")], fr); bpy.context.view_layer.update()
        if c == "Crouch":
            r["rig"].animation_data.action = None
            for n, d in (("LeftUpperLeg", -88), ("RightUpperLeg", -88), ("LeftLowerLeg", 112), ("RightLowerLeg", 112), ("Spine", 22)): bpy.context.view_layer.update(); b = pb[n]; M = b.matrix.copy(); T = Matrix.Translation(M.translation); b.matrix = T @ Matrix.Rotation(math.radians(d), 4, "X") @ T.inverted() @ M
        result["grip " + c] = grip_ik(r); p = r["rig"].matrix_world @ pb["LeftHand"].matrix.translation + Vector((-.04, -.04, .02)); rows.append([shot(yw, pt, p, s_, 1.0) for yw, pt, s_ in ((60, 4, .36), (0, -8, .36), (-60, 4, .36), (60, -50, .36), (25, 8, 1.0))])
    grid(rows, "soldier_left_hand_grip.png")
if "slots" in JOBS:                                                                 # material slots as flat colours over the baked skin: both must show the same areas
    FC = {"M_Wpn_Body": (.30, .32, .36), "M_Wpn_Metal": (.02, .05, .30), "M_Wpn_Grip": (.02, .25, .03), "M_Wpn_Accent": (.9, .25, .01), "M_Wpn_Glow": (.9, .01, .7), "Glass": (.2, .8, .9), "M_Wpn_Display": (.9, .9, .1)}; rows = []
    for fl in (1, 0):
        g = rifle(1, "Spartan") if not fl else imp(ST + "/SM_Wpn_AssaultRifle.fbx")
        for o in g:
            if fl and o.type == "MESH":
                for s_ in o.material_slots: c_ = FC[s_.material.name.split(".")[0]]; mm = bpy.data.materials.new("flat"); mm.use_nodes = True; next(x for x in mm.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*c_, 1); s_.material = mm
        rows.append([shot(90, 0, (0, -.13, -.02), .42, 2.2), shot(130, 16, (0, -.13, -.02), .46, 2.0)]); [bpy.data.objects.remove(o, do_unlink=True) for o in g]
    grid(rows, "rifle_slots_top_baked_bottom.png")
if "others" in JOBS:                                                                # the same left glove with the pistol, the SMG and nothing in the hand
    A, crig = clips(); r = soldier(1); pb = r["rig"].pose.bones; G_ = {}; rows = []
    for nm, sl_ in (("SM_Wpn_Pistol", "Pistol"), ("SM_Wpn_SMG", "Smg")):
        ob = imp(ART + "Models/Weapons/%s.fbx" % nm); b = root(ob, 0); b.parent = next(o for o in r["all"] if o.name.startswith("Socket_Weapon_R_" + sl_)); b.matrix_parent_inverse = Matrix.Identity(4); b.matrix_basis = Matrix.Diagonal((*b.scale, 1)); G_[sl_] = [o for o in ob if o.type == "MESH"]
        for o in G_[sl_]:
            for s_ in o.material_slots: c_, me_, ro_, _e = WC.get(s_.material.name.split(".")[0], WC["M_Wpn_Body"]); mm = bpy.data.materials.new("w"); mm.use_nodes = True; q = next(x for x in mm.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); q.inputs["Base Color"].default_value = (*c_, 1); q.inputs["Metallic"].default_value = me_; q.inputs["Roughness"].default_value = ro_; s_.material = mm
    for cl, fr in (("PistolIdle", 1), ("PistolFire", 3), ("SmgIdle", 1), ("SmgRun", 6), (None, 1)):
        for k_ in G_:
            for o in G_[k_]: o.hide_render = not (cl and cl.startswith(k_))
        for b in pb: b.matrix_basis = Matrix.Identity(4)
        if cl: play(r["rig"], A["A_Soldier_" + cl], fr)
        else: r["rig"].animation_data.action = None
        bpy.context.view_layer.update(); p = r["rig"].matrix_world @ pb["LeftHand"].matrix.translation + Vector((0, -.04, -.02 if cl else -.06)); rows.append([shot(yw, pt, p, .36, 1.0) for yw, pt in ((60, 4), (0, -5), (-70, 4), (140, 10))])
    grid(rows, "soldier_left_hand_pistol_smg_empty.png")
