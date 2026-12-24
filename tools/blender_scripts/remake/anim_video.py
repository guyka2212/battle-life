# md remake: old/new preview frames on the final soldier. args: <staging> <new anims fbx> <old anims fbx> <out folder> [set=Rifle] [segments=all] [fps=30] [frame step=1]
# Every tile is what the game plays: chest rotation dropped (the avatar has no Chest), left hand on the grip by the game's IK, playback rate from the ground speed,
# floor scrolling at the true ground speed. Old crouch / roll = the game's stand-in (crouch offset over the standing clips).
import sys, os
_A = list(SCRIPT_ARGS); SCRIPT_ARGS = [_A[3], _A[0], "none", "480", "8"]; RD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; exec(open(RD + "sheet.py", encoding="utf-8").read())
SET = _A[4] if len(_A) > 4 else "Rifle"; ONLY = _A[5].split(",") if len(_A) > 5 and _A[5] != "all" else None; VF = 30; FS = int(_A[7]) if len(_A) > 7 else 1; sc.render.fps = 60; up = lambda: bpy.context.view_layer.update()
def acts(p):
    a = set(bpy.data.actions); ob = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o not in ob]; return {x.name.split("|")[-1].split(".")[0]: x for x in bpy.data.actions if x not in a}
NEW, OLD_ = acts(_A[1]), acts(_A[2]); r = soldier(1); hold(r, 1); rig = r["rig"]; pb = rig.pose.bones
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16; sc.render.use_persistent_data = False
fm = bpy.data.materials.new("floor"); fm.use_nodes = True; nt = fm.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); ck = nt.nodes.new("ShaderNodeTexChecker"); tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], ck.inputs["Vector"]); ck.inputs["Scale"].default_value = 2.0; ck.inputs["Color1"].default_value = (.10, .11, .125, 1); ck.inputs["Color2"].default_value = (.17, .185, .205, 1); nt.links.new(ck.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .8
bpy.ops.mesh.primitive_plane_add(size=40); fl = bpy.context.object; fl.data.materials.append(fm); bg.inputs[0].default_value = (.20, .23, .28, 1)
for (o, q), e in zip(L, (3.6, 2.2, .8)): o.data.energy = e
TW, TH_ = 640, 520; sc.render.resolution_x, sc.render.resolution_y = TW, TH_; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
def view(yaw, pit):
    y, p = math.radians(yaw), math.radians(pit); t = Vector((0, -.05, .93)); d = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))); cam.data.lens = 70; cam.data.sensor_height = 24; D = 2.25 / 2 / (12 / 70); cam.location = t + d * D; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    for o, q in L: o.rotation_euler = (math.radians(q[0]), 0, math.radians(-30 + q[2]))
def pose(ac, ph, new, crouch=0):
    f0, f1 = ac.frame_range; f = f0 + (f1 - f0) * ph
    for x in pb: x.matrix_basis = Matrix.Identity(4)
    rig.animation_data_create(); rig.animation_data.action = ac; rig.animation_data.action_slot = ac.slots[0]; sc.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); keep = {x.name: x.matrix_basis.copy() for x in pb}; rig.animation_data.action = None
    for n, m in keep.items(): pb[n].matrix_basis = m
    pb["Chest"].matrix_basis = Matrix.Identity(4); up()
    if crouch:                                                                                    # CharacterAnimator.CrouchPose: thigh, knee, foot, spine lean, body drop
        def rx(n, d): up(); x = pb[n]; M = x.matrix.copy(); T = Matrix.Translation(M.translation); x.matrix = T @ Matrix.Rotation(math.radians(d), 4, 'X') @ T.inverted() @ M
        for sd in ("Left", "Right"): rx(sd + "UpperLeg", -38 * crouch); rx(sd + "LowerLeg", 72 * crouch); rx(sd + "Foot", -30 * crouch)
        rx("Spine", 9 * crouch); up(); M = pb["Hips"].matrix.copy(); M.translation.z += 0 * crouch; lo = min(pb[s + "Toes"].matrix.translation.z for s in ("Left", "Right")); M.translation.z -= max(0, lo - .035); pb["Hips"].matrix = M; up()
    if SET == "Rifle": grip_ik(r)
K = lambda s: "A_Soldier_" + SET + s
SEG = [("idle", 4.0, 0), ("walk", 3.0, 1.35), ("back", 1.6, -1.35), ("run", 2.6, 5.0), ("fire", 1.2, 0), ("cidle", 3.0, 0), ("cwalk", 2.8, 2.4), ("roll", 2.7, 0), ("rollslow", 3.0, 0)]
os.makedirs(_A[3], exist_ok=True)
for seg, sec, sp in SEG:
    if ONLY and seg not in ONLY: continue
    v = sp / .9; n = round(sec * VF); x = 0.
    for i in range(0, n, FS):
        t = i / VF; dist = v * t; T = {}
        if seg in ("roll", "rollslow"): u = (t % .9) if seg == "roll" else t / 4; dist = 11 / .9 * min(u, .45)
        for new in (0, 1):
            A = NEW if new else OLD_; cr = 0
            if seg == "idle": a, ph = K("Idle"), t / (4 if new else 2)
            elif seg == "fire": a, ph = K("Fire"), t / .6
            elif seg in ("walk", "back"): a, ph = K("Walk"), dist / (1.5 if new else 1.35)
            elif seg == "run": a, ph = K("Run"), dist / (5.6 * 38 / 60 if new else 5.0 * .7)
            elif seg == "cidle": a, ph, cr = (K("CrouchIdle"), t / 4, 0) if new else (K("Idle"), t / 2, 1)
            elif seg == "cwalk": a, ph, cr = (K("CrouchWalk"), dist / 1.6, 0) if new else (K("Walk"), dist / 1.35, 1)
            else: a, ph, cr = (K("Roll"), min(1, u / .75), 0) if new else ((K("Run"), min(u, .45) * 2.4 / .7, min(1, 5 * u) if u < .45 else max(0, 1 - 5 * (u - .45))) if u < .45 else (K("Idle"), (u - .45) / 2, max(0, 1 - 5 * (u - .45))))
            pose(A[a], ph % 1 if seg not in ("roll", "rollslow") or not new else ph, new, cr); fl.location.y = dist % 1.0
            for k, (yw, pt) in enumerate(((0, 6), (-90, 4), (-40, 12))): view(yw, pt); sc.render.filepath = _A[3] + "/%s_%d%d_%04d.jpg" % (seg, new, k, i // FS); bpy.ops.render.render(write_still=True)
result["done"] = [s[0] for s in SEG]
