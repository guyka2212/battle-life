# md remake: how deep a long gun on Socket_Weapon_R_Rifle goes into the soldier over the Rifle clips (mm, chest rotation as in the clip). args: <soldier fbx> <anims fbx> <clips> <step> <gun fbx,gun fbx>
A0 = list(SCRIPT_ARGS); SCRIPT_ARGS = A0[:4]; src = open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/elbow_check.py", encoding="utf-8").read(); exec(src[:src.index("result = {}")]); result = {}
_o = [obj("_LOD0")]; PT = {"upper arm R": part(_o, ["RightUpperArm"]), "forearm R": part(_o, ["RightLowerArm"]), "body": part(_o, ["Chest", "Spine", "Hips", "LeftShoulder", "RightShoulder", "Neck", "Head"]), "legs": part(_o, ["LeftUpperLeg", "LeftLowerLeg", "RightUpperLeg", "RightLowerLeg"])}
for gp_ in A0[4].split(","):
    GV, GT = imp_gun(gp_); rs = result[gp_.rsplit("/", 2)[-2] + "/" + gp_.rsplit("/", 1)[-1]] = {}
    for cl in A0[2].split(","):
        act = ACT["A_Soldier_" + cl]; rig.animation_data_create(); rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]; f0, f1 = act.frame_range; d_ = {k: (0, 0) for k in PT}
        for f in range(int(f0), int(round(f1)) + 1, STEP):
            sc.frame_set(f); M = {b.name: b.matrix.copy() for b in rig.pose.bones}; A = np.array([np.array(M[n] @ RI[n]) for n in BN]); G = np.array(M["RightHand"] @ KRG.inverted()); g_ = (GV @ G.T)[:, :3]; gb = BVHTree.FromPolygons(g_.tolist(), GT)
            for k, p in PT.items():
                P = np.einsum('vb,bij,vj->vi', p[1], A[:, :3], p[0]); v = deep(g_[::2], BVHTree.FromPolygons(P.tolist(), p[2].tolist()), .06)
                if v > d_[k][0]: d_[k] = (round(v, 1), f - int(f0))
        rs[cl] = {k: v for k, v in d_.items() if v[0] > 0}
