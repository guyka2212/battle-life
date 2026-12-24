# md remake: elbows and arm clearance of the soldier clips, from the exported files. args: <soldier fbx> <anims fbx> <clip[,clip]> [frame step=2]
# optional 5th arg: gun model for the Smg clips (SMG, Shotgun)
# per clip: elbow swing (deg from straight down, + = outwards, seen from the front of the chest) and the deepest overlap in mm: arm into thigh, forearm into torso, rifle into right forearm, left pistol into thigh
import bpy, math, json, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
RD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; exec(open(RD + "pistol_hold.py", encoding="utf-8").read())
A_ = SCRIPT_ARGS; STEP = int(A_[3]) if len(A_) > 3 else 2
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene; a0 = set(bpy.data.actions); bpy.ops.import_scene.fbx(filepath=A_[1]); ACT = {a.name.split("|")[-1]: a for a in bpy.data.actions if a not in a0}
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=A_[0], use_anim=False); vl = bpy.context.view_layer; vl.update(); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); RI = {b.name: b.matrix_local.inverted() for b in rig.data.bones}; BN = list(RI)
def part(objs, bones, rigid=.6):
    """triangles whose vertices hang mostly on the given bones"""
    V, F_, W_ = [], [], []; k0 = 0
    for o in objs:
        me = o.data; M = rig.matrix_world.inverted() @ o.matrix_world; w = np.zeros((len(me.vertices), len(BN)), np.float32)
        for v in me.vertices:
            for g in v.groups:
                n = o.vertex_groups[g.group].name
                if n in RI: w[v.index, BN.index(n)] = g.weight
        w /= np.maximum(w.sum(1, keepdims=True), 1e-6); ok = w[:, [BN.index(b) for b in bones]].sum(1) > rigid; V.append(np.array([[*(M @ v.co), 1] for v in me.vertices])); W_.append(w); me.calc_loop_triangles(); F_ += [[k0 + i for i in t.vertices] for t in me.loop_triangles if all(ok[i] for i in t.vertices)]; k0 += len(me.vertices)
    F_ = np.array(F_); u, inv = np.unique(F_, return_inverse=True); return np.concatenate(V)[u], np.concatenate(W_)[u], inv.reshape(-1, 3)
def obj(n): return bpy.data.objects["SK_Player_Soldier" + n]
def sets(pist):
    ob = [obj("_LOD0"), obj("_GloveL_%s_LOD0" % ("Closed" if pist else "Open"))]; return {"legs": part(ob, ["LeftUpperLeg", "LeftLowerLeg", "RightUpperLeg", "RightLowerLeg"]), "armR": part(ob, ["RightLowerArm", "RightHand"]), "handarmL": part(ob, ["LeftLowerArm", "LeftHand"]), "body": part(ob, ["Chest", "Spine", "Hips", "LeftShoulder", "RightShoulder", "Neck", "Head"]), "thighL": part(ob, ["LeftUpperLeg"]), "armL": part(ob, ["LeftUpperArm", "LeftLowerArm", "LeftHand"]), "foreL": part(ob, ["LeftLowerArm"]), "foreR": part(ob, ["RightLowerArm"]), "torso": part(ob, ["Chest", "Spine", "Hips"])}
def imp_gun(p):
    a = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p); vl.update(); V, T = [], []; k = 0
    for o in [o for o in bpy.data.objects if o not in a]:
        if o.type == 'MESH' and "LOD1" not in o.name and "LOD2" not in o.name: o.data.calc_loop_triangles(); V += [[*(o.matrix_world @ v.co), 1] for v in o.data.vertices]; T += [[k + i for i in t.vertices] for t in o.data.loop_triangles]; k += len(o.data.vertices)
    return np.array(V), T
RIF = imp_gun(RD + "final/SM_Wpn_AssaultRifle.fbx"); PIS = imp_gun(RD + "../../../Assets/_BattleLife/Art/Models/Weapons/SM_Wpn_Pistol.fbx"); SMG = imp_gun(RD + "../../../Assets/_BattleLife/Art/Models/Weapons/SM_Wpn_%s.fbx" % (A_[4] if len(A_) > 4 else "SMG")); SETS_ = {True: sets(True), False: sets(False)}
def deep(P, bvh, lim=.045):
    """deepest point of P behind the surface; judged by the sign at the nearest face and by a ray count so open plates don't fool it"""
    d = 0
    for p in P:
        h = bvh.find_nearest(p, lim)
        if h[0] is None or h[3] <= d or (Vector(p) - h[0]).dot(h[1]) >= 0: continue
        out = 0
        for r in (Vector((0, 0, 1)), Vector((.8, .1, .6)), Vector((-.7, -.4, .59))):
            q = Vector(p); n = 0
            for _ in range(20):
                x = bvh.ray_cast(q + r * 1e-5, r)
                if x[0] is None: break
                n += 1 if x[1].dot(r) > 0 else -1; q = x[0]
            out += n > 0
        if out >= 2: d = h[3]
    return d * 1000
result = {}
for cl in A_[2].split(","):
    nm = "A_Soldier_" + cl; pist = cl.startswith("Pistol"); SS = SETS_[pist]; act = ACT[nm]; rig.animation_data_create(); rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]; f0, f1 = act.frame_range; el = {"Left": [], "Right": []}; dp = {}; wr = {"Left": [], "Right": []}; ew = {"Left": [], "Right": []}
    for f in range(int(f0), int(round(f1)) + 1, STEP):
        sc.frame_set(f); M = {b.name: b.matrix.copy() for b in rig.pose.bones}; A = np.array([np.array(M[n] @ RI[n]) for n in BN]); sk = lambda p: np.einsum('vb,bij,vj->vi', p[1], A[:, :3], p[0]); C = (M["Chest"] @ RI["Chest"]).to_3x3().transposed()
        for sd, s in (("Left", 1), ("Right", -1)): v = C @ (M[sd + "LowerArm"].translation - M[sd + "UpperArm"].translation); el[sd].append(math.degrees(math.atan2(s * v.x, -v.z))); vw = M[sd + "LowerArm"].translation - M[sd + "UpperArm"].translation; ew[sd].append(math.degrees(math.atan2(s * vw.x, -vw.z))); wr[sd].append(math.degrees((M[sd + "Hand"].to_3x3().col[1]).angle(M[sd + "Hand"].translation - M[sd + "LowerArm"].translation)))
        bv = lambda p: BVHTree.FromPolygons(sk(p).tolist(), p[2].tolist()); T = {}
        th = bv(SS["thighL"]); T["armL in thigh"] = max(deep(sk(SS["armL"])[::2], th), deep(sk(SS["thighL"])[::2], bv(SS["armL"]))); to = bv(SS["torso"]); T["foreL in torso"] = deep(sk(SS["foreL"])[::3], to); T["foreR in torso"] = deep(sk(SS["foreR"])[::3], to)
        if cl.startswith("Smg"):                                             # both forearms and the gun against the whole body, whatever the pose
            lg = bv(SS["legs"]); bo = bv(SS["body"]); T["armR in legs"] = deep(sk(SS["armR"])[::2], lg); T["armL in legs"] = deep(sk(SS["handarmL"])[::2], lg); T["armR in body"] = deep(sk(SS["armR"])[::2], bo); T["armL in body"] = deep(sk(SS["handarmL"])[::2], bo); G = np.array(M["RightHand"] @ KRS.inverted()); g_ = (SMG[0] @ G.T)[:, :3]; T["gun in body"] = deep(g_, bo, .3); T["gun in legs"] = deep(g_, lg, .3); T["gun in foreR"] = deep(g_, bv(SS["foreR"])); T["gun in foreL"] = deep(g_, bv(SS["foreL"]))
        elif pist: G = np.array(M["LeftHand"] @ KLC.inverted()); T["pistolL in thigh"] = deep((PIS[0] @ G.T)[::3, :3], th)
        else: G = np.array(M["RightHand"] @ KRG.inverted()); T["rifle in foreR"] = deep((RIF[0] @ G.T)[::2, :3], bv(SS["foreR"]))
        for k, v in T.items(): dp.setdefault(k, []).append((round(v, 1), f - int(f0)))
    result[cl] = {"elbow L": [round(min(el["Left"]), 1), round(max(el["Left"]), 1)], "elbow R": [round(min(el["Right"]), 1), round(max(el["Right"]), 1)], "from the world front L, R": [round(min(ew["Left"]), 1), round(max(ew["Left"]), 1), round(min(ew["Right"]), 1), round(max(ew["Right"]), 1)], "wrist L/R max": [round(max(wr["Left"])), round(max(wr["Right"]))], **{k: {"max": max(v)[0], "at": max(v)[1], "frames over 1 mm": sum(x[0] > 1 for x in v), "of": len(v)} for k, v in dp.items() if max(v)[0] > 0}}
