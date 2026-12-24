# md remake: carry the shipped clips of the sets not remade yet, export FBX + JSON (exec'd by chr_soldier_anims_v3.py)
OLDF = os.environ.get("BL_OLD_ANIMS", r"C:/Users/User/Documents/battle life/battle lifebattle life/Assets/_BattleLife/Art/Animations/SK_Player_Soldier_Anims.fbx")
exec(open(RD + "fbx_takes.py", encoding="utf-8").read())
exec(open(RD + "pistol_hold.py", encoding="utf-8").read())
def regrip(Ms, KN):
    """shipped clips on the corrected socket: gun path, left arm, torso and legs stay exactly; only the right arm goes to the grip, elbow kept on its side with one swivel per clip"""
    ks = []; S.stat = {}; S.err = {}; b0 = S.B["RightHand"]
    for ps in (0, 1):
        S.stat = {}
        for M in Ms:
            G = M["gun"]; T = G @ KN; H = M["RightUpperArm"].translation; pref = M["elbow"] - (H + T.translation) / 2; S.swp = {"Right": (40, .4)}; S.swv = {}; S.force = {} if ps == 0 else {"Right": float(np.median(ks))}
            S.arm(M, "Right", T.translation.copy(), T.to_3x3().normalized(), pref, "armR"); ks.append(S.swv["Right"]) if ps == 0 else 0
    a = np.array(S.stat["Right"]); return dict(wrist=round(float(a[:, 0].max())), twist=[round(float(a[:, 1].min())), round(float(a[:, 1].max()))], elbow=[round(float(a[:, 2].min())), round(float(a[:, 2].max()))], reach_mm=round(S.err.get("armR", 0) * 1000, 1))
if not ONLY:
    OSEC = fbx_times(OLDF)[0]                                             # real lengths of the shipped clips, from the file
    a0 = set(bpy.data.actions); ob = imp(OLDF, True); ro = next(o for o in ob if o.type == 'ARMATURE')
    for a in sorted((a for a in bpy.data.actions if a not in a0), key=lambda a: a.name):
        nm = a.name.split("|")[-1]
        if nm in ACTS or not nm.startswith("A_Soldier_") or any(nm[10:].startswith(w) for w in SETS): continue
        ro.animation_data_create(); ro.animation_data.action = a; ro.animation_data.action_slot = a.slots[0]; r0, r1 = a.frame_range; sec = OSEC[nm]; n = round(sec * FPS); fr = []
        for i in range(n + 1):
            x = r0 + (r1 - r0) * i / n; sc.frame_set(int(x), subframe=x - int(x)); fr.append({b.name: ro.pose.bones[b.name].matrix @ ro.data.bones[b.name].matrix_local.inverted() @ S.rest[b.name] for b in S.B})
        for M in fr: M["gun"] = M["RightHand"].normalized() @ KRO.inverted(); M["elbow"] = M["RightLowerArm"].translation.copy()
        result[nm + " regrip"] = regrip(fr, KRS); ACTS[nm] = key(nm, [S.basis(M) for M in fr]); META.append(dict(clip=nm, frames=n, fps=FPS, seconds=round(n / FPS, 4), loop=True, remade=False))
    rig.animation_data.action = None
    for o in ob: bpy.data.objects.remove(o, do_unlink=True)
    for a in [a for a in bpy.data.actions if a not in a0 and a not in ACTS.values()]: bpy.data.actions.remove(a)
    ad = rig.animation_data
    for nm, a in sorted(ACTS.items()): t = ad.nla_tracks.new(); t.name = nm; q = t.strips.new(nm, 0, a); q.name = nm; q.action_slot = a.slots[0]
    sc.frame_set(0); bpy.ops.object.select_all(action='DESELECT'); L2 = bpy.data.objects[SN + "_LOD2"]; rig.select_set(True); L2.select_set(True); vl.objects.active = rig
    fps_for_export(FPS)                                                   # the import above switched the scene to the shipped file's 30 fps
    bpy.ops.export_scene.fbx(filepath=OUT + "/SK_Player_Soldier_Anims.fbx", use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL', use_armature_deform_only=True, path_mode='RELATIVE', bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=True, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_step=1., bake_anim_simplify_factor=0.)
    for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
    result["take times"] = check_takes(OUT + "/SK_Player_Soldier_Anims.fbx", {m["clip"]: m["seconds"] for m in META})
    json.dump(dict(fps=FPS, note="speeds are m/s at model scale 1 (the game shows the soldier at 0.9); contacts are clip phases 0..1 [down, up], except in Roll where they are frames", clips=[dict(dict(remade=True), **m) for m in META]), open(OUT + "/SK_Player_Soldier_Anims.json", "w"), indent=1); result["fbx MB"] = round(os.path.getsize(OUT + "/SK_Player_Soldier_Anims.fbx") / 1e6, 2); result["clips"] = sorted(ACTS)
