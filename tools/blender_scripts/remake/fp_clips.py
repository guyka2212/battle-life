# md remake: the shipped first-person clips with re-solved arm bones, then both FBX (exec'd by chr_fp_arms_v2.py)
a0 = set(bpy.data.actions); ob0 = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=AST + "Animations/SK_FP_Arms_Anims.fbx"); nob = [o for o in bpy.data.objects if o not in ob0]; r0 = next(o for o in nob if o.type == 'ARMATURE'); OACT = {x.name.split("|")[-1].split(".")[0]: x for x in bpy.data.actions if x not in a0}; ARMB = {s + k for s in ("Left", "Right") for k in ("UpperArm", "LowerArm")}
ACTS = {}; info = {}
for nm, ac in sorted(OACT.items()):
    r0.animation_data_create(); r0.animation_data.action = ac; r0.animation_data.action_slot = ac.slots[0]; f0, f1 = [int(round(v)) for v in ac.frame_range]; act = bpy.data.actions.new(nm + "_v2"); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act; pv = {}; wr = {"Left": 0, "Right": 0}; el = {"Left": 0, "Right": 0}
    for f in range(f0, f1 + 1):
        sc.frame_set(f); P = {b.name: (r0.matrix_world @ b.matrix).normalized() for b in r0.pose.bones}
        for sd in ("Left", "Right"): P[sd + "UpperArm"], P[sd + "LowerArm"], w, e = solve_arm(sd, P[sd + "Hand"]); wr[sd] = max(wr[sd], w); el[sd] = max(el[sd], e)
        for b in rig.data.bones:
            n = b.name; B = (RESTM[n].inverted() @ P[n]) if b.parent is None else (P[b.parent.name] @ RESTM[b.parent.name].inverted() @ RESTM[n]).inverted() @ P[n]; l, q, _ = B.decompose(); q = -q if n in pv and q.dot(pv[n]) < 0 else q; pv[n] = q; p = rig.pose.bones[n]; p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = q; p.keyframe_insert("rotation_quaternion", frame=f - f0, group=n)
            if n == "Prop_Mag" or n.endswith("UpperArm"): p.location = l; p.keyframe_insert("location", frame=f - f0, group=n)
            elif l.length > .0006: info.setdefault("bone offset not kept mm", {})[nm + ":" + n] = round(l.length * 1000, 2)
    ACTS[nm] = act; info[nm] = [f1 - f0, "wrist", round(wr["Left"]), round(wr["Right"]), "elbow", round(el["Left"]), round(el["Right"])]
rig.animation_data.action = None
for o in nob: bpy.data.objects.remove(o, do_unlink=True)
for x in OACT.values(): bpy.data.actions.remove(x)
for nm, x in ACTS.items(): x.name = nm
for p in rig.pose.bones: p.matrix_basis = Matrix.Identity(4)
vl.update()
def fbx(path, anim):
    for o in vl.objects: o.select_set(False)
    for o in [rig, body_] + ([] if anim else socks): o.select_set(True)
    vl.objects.active = rig
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH', 'EMPTY'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL', use_armature_deform_only=False, use_tspace=True, path_mode='STRIP', bake_anim=anim, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=True, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_step=1.0, bake_anim_simplify_factor=0.0)
fbx(OUTD + "/SK_FP_Arms.fbx", False)
for nm, x in ACTS.items(): tr = rig.animation_data.nla_tracks.new(); tr.name = nm; st = tr.strips.new(nm, 0, x); st.name = nm
fbx(OUTD + "/SK_FP_Arms_Anims.fbx", True)
for t in list(rig.animation_data.nla_tracks): rig.animation_data.nla_tracks.remove(t)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "/SK_FP_Arms_v2.blend", compress=True); result["tris"] = len(body_.data.polygons); result["clips"] = info
