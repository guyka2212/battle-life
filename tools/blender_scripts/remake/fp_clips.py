# md remake: first-person clips, then both FBX (exec'd by chr_fp_arms_v2.py). Rifle, SMG and Shotgun: the shipped clips with re-solved arm bones. Pistol: the new dual set
# (fp_dual.py). Everything is keyed and exported at 60 fps and the take lengths are read back from the finished file (fbx_takes.py).
exec(open(RD + "fbx_takes.py", encoding="utf-8").read()); exec(open(RD + "fp_dual.py", encoding="utf-8").read()); FPS = 60; OF = AST + "Animations/SK_FP_Arms_Anims.fbx"; OSEC = fbx_times(OF)[0]
a0 = set(bpy.data.actions); ob0 = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=OF); nob = [o for o in bpy.data.objects if o not in ob0]; r0 = next(o for o in nob if o.type == 'ARMATURE'); OACT = {x.name.split("|")[-1].split(".")[0]: x for x in bpy.data.actions if x not in a0}
ACTS = {}; info = {}; SECS = {}
def key_clip(nm, frames, rep):
    """frames: [(world matrices, finger curls or None)]; writes the action, solving both arms from the hands"""
    act = bpy.data.actions.new(nm + "_v2"); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act; pv = {}; wr = {"Left": 0, "Right": 0}; el = {"Left": 0, "Right": 0}
    for f, (P, C) in enumerate(frames):
        for sd in ("Left", "Right"): P[sd + "UpperArm"], P[sd + "LowerArm"], w, e = solve_arm(sd, P[sd + "Hand"]); wr[sd] = max(wr[sd], w); el[sd] = max(el[sd], e)
        for b in rig.data.bones:
            n = b.name; p = rig.pose.bones[n]; p.rotation_mode = 'QUATERNION'
            if C is not None and n in C: l, q = Vector(), Matrix.Rotation(math.radians(-C[n]), 4, 'X').to_quaternion()
            else:
                if n not in P: P[n] = RESTM[n]
                B = (RESTM[n].inverted() @ P[n]) if b.parent is None else (P[b.parent.name] @ RESTM[b.parent.name].inverted() @ RESTM[n]).inverted() @ P[n]; l, q, _ = B.decompose()
            q = -q if n in pv and q.dot(pv[n]) < 0 else q; pv[n] = q; p.rotation_quaternion = q; p.keyframe_insert("rotation_quaternion", frame=f, group=n)
            if n.startswith("Prop_Mag") or n.endswith("UpperArm"): p.location = l; p.keyframe_insert("location", frame=f, group=n)
            elif l.length > .0006: info.setdefault("bone offset not kept mm", {})[nm + ":" + n] = round(l.length * 1000, 2)
    ACTS[nm] = act; SECS[nm] = (len(frames) - 1) / FPS; rep[nm] = [len(frames) - 1, "wrist", round(wr["Left"]), round(wr["Right"]), "elbow", round(el["Left"]), round(el["Right"])]
def natural_grab(P, f):
    """shipped reloads grab the magazine with the fingers pointing down, which forces the elbow up into the view: turn the hand about its palm so the fingers wrap the front (f in 60ths of the clip)"""
    w = sm(0, 9, f) * (1 - sm(52, 59, f)); q = Matrix.Rotation(math.radians(-58) * w, 4, 'Z'); H = P["LeftHand"]; D = H @ Matrix.Translation(PALM) @ q @ Matrix.Translation(-PALM) @ H.inverted()
    for n in P:
        if n.startswith("Left") and "Arm" not in n: P[n] = D @ P[n]
    return P
for nm, ac in sorted(OACT.items()):
    if "_Pistol_" in nm: continue
    r0.animation_data_create(); r0.animation_data.action = ac; r0.animation_data.action_slot = ac.slots[0]; f0, f1 = ac.frame_range; n_ = round(OSEC[nm] * FPS); fr = []
    for i in range(n_ + 1): x = f0 + (f1 - f0) * i / n_; sc.frame_set(int(x), subframe=x - int(x)); fr.append(({b.name: (r0.matrix_world @ b.matrix).normalized() for b in r0.pose.bones}, None))
    if nm.endswith("Reload"): fr = [(natural_grab(P, 60 * i / n_), C) for i, (P, C) in enumerate(fr)]
    key_clip(nm, fr, info)
for k, (fn, n) in DUAL.items(): key_clip("A_FP_Pistol_" + k, [dual_pose(fn, n, i / 2, k in ("Idle", "Walk", "ADS")) for i in range(2 * n + 1)], info)
rig.animation_data.action = None
for o in nob: bpy.data.objects.remove(o, do_unlink=True)
for x in OACT.values(): bpy.data.actions.remove(x)
for nm, x in ACTS.items(): x.name = nm
for p in rig.pose.bones: p.matrix_basis = Matrix.Identity(4)
vl.update()
if os.environ.get("BL_FP_NOTRIM") != "1": exec(open(RD + "fp_trim.py", encoding="utf-8").read()); result["trim"] = trim_unseen(body_)
rig.animation_data.action = None
for p in rig.pose.bones: p.matrix_basis = Matrix.Identity(4)                 # the model file is saved at rest
vl.update()
def fbx(path, anim):
    for o in vl.objects: o.select_set(False)
    for o in [rig, body_] + ([] if anim else socks): o.select_set(True)
    vl.objects.active = rig; fps_for_export(FPS)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH', 'EMPTY'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL', use_armature_deform_only=False, use_tspace=True, path_mode='STRIP', bake_anim=anim, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=True, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_step=1.0, bake_anim_simplify_factor=0.0)
fbx(OUTD + "/SK_FP_Arms.fbx", False)
for nm, x in ACTS.items(): tr = rig.animation_data.nla_tracks.new(); tr.name = nm; st = tr.strips.new(nm, 0, x); st.name = nm; st.action_slot = x.slots[0]
fbx(OUTD + "/SK_FP_Arms_Anims.fbx", True); result["take times"] = check_takes(OUTD + "/SK_FP_Arms_Anims.fbx", SECS); result["shipped lengths kept"] = {k: round(abs(SECS[k] - OSEC[k]) * 1000, 2) for k in OSEC if k in SECS and abs(SECS[k] - OSEC[k]) > .0005}
for t in list(rig.animation_data.nla_tracks): rig.animation_data.nla_tracks.remove(t)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "/SK_FP_Arms_v2.blend", compress=True); result["tris"] = len(body_.data.polygons); result["clips"] = info
