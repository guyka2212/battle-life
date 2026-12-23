# md remake: the numbers behind the left-hand support grip, from the exported FBXs. args: <staging folder> [out png folder]
#  1. HandFromGrip for CharacterAnimMath (hand.rotation = Socket_Grip_L.rotation * HandFromGrip), from the raw FBX node transforms Unity imports
#  2. every 2nd frame of the rifle clips + pitch / crouch lean: reach error, wrist twist and bend, elbow side, glove depth inside the rifle mesh
import os, sys, bpy, math, numpy as np
from mathutils import Matrix, Vector, Euler, Quaternion
from io_scene_fbx import parse_fbx
_A = list(SCRIPT_ARGS); RD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"
def raw(path):
    """node name -> global rotation (3x3) exactly as written: Lcl Rotation, parent chain, no Blender conversion"""
    root_, _ = parse_fbx.parse(path); el = lambda e, n: next((x for x in e.elems if x.id == n), None); M = {}; par = {}
    for m in el(root_, b"Objects").elems:
        if m.id != b"Model": continue
        r = (0, 0, 0); pre = None
        for p in el(m, b"Properties70").elems:
            if p.props[0] == b"Lcl Rotation": r = p.props[4:7]
            if p.props[0] == b"PreRotation": pre = p.props[4:7]
        assert not pre or max(map(abs, pre)) < 1e-6; M[m.props[0]] = (m.props[1].split(b"\0")[0].decode(), np.array(Euler([math.radians(x) for x in r], 'XYZ').to_matrix()))
    for c in el(root_, b"Connections").elems:
        if c.props[0] == b"OO" and c.props[1] in M and c.props[2] in M: par[c.props[1]] = c.props[2]
    def g(i): return (g(par[i]) if i in par else np.eye(3)) @ M[i][1]
    return {M[i][0]: g(i) for i in M}
S_, G_ = raw(_A[0] + "/SK_Player_Soldier.fbx"), raw(_A[0] + "/SM_Wpn_AssaultRifle.fbx")
SCRIPT_ARGS = [_A[1] if len(_A) > 1 else _A[0], _A[0], "none"]; exec(open(RD + "sheet.py", encoding="utf-8").read()); _sv = {k_: globals()[k_] for k_ in ("TH", "L", "OUT", "ST", "ART", "FULL")}
for f_ in ("_sdf.py", "soldier_parts.py", "glove_grip.py"): exec(open(RD + f_, encoding="utf-8").read())
globals().update(_sv); C_ = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]])            # Blender axes -> FBX axes (Y up)
def hf(d, i): Y = np.asarray(d, float); Z = -np.asarray(i, float); return np.stack([np.cross(Y, Z), Y, Z], 1)
Kb = hf(C_ @ HD, C_ @ HI).T @ S_["LeftHand"]; Ks = hf(C_ @ np.array(GRIP_DIR), C_ @ np.array(GRIP_PALM)).T @ G_["Socket_Grip_L"]; O_ = Ks.T @ Kb; qo = Matrix(O_.tolist()).to_quaternion().normalized()
u = np.diag([-1., 1, 1]); result["HandFromGrip Unity (x,y,z,w)"] = [round(v, 6) for v in (qo.x, -qo.y, -qo.z, qo.w)]; result["hand bone axes in Unity: knuckles, palm normal"] = [(u @ S_["LeftHand"].T @ C_ @ w_).round(3).tolist() for w_ in (HD, HI)]; result["socket axes in Unity: knuckles, palm normal"] = [(u @ G_["Socket_Grip_L"].T @ C_ @ np.array(w_)).round(3).tolist() for w_ in (GRIP_DIR, GRIP_PALM)]
from mathutils.bvhtree import BVHTree
A, _ = clips(); r = soldier(1); hold(r, 1); rig = r["rig"]; pb = rig.pose.bones; up = bpy.context.view_layer.update; m = r["lod0"]; gi = m.vertex_groups["LeftHand"].index; HV = [v.index for v in m.data.vertices if len(v.groups) == 1 and v.groups[0].group == gi]
nR = lambda M: (lambda a: a / np.linalg.norm(a, axis=0))(np.array(M)[:3, :3]); Rh, Rl = nR(rig.data.bones["LeftHand"].matrix_local), nR(rig.data.bones["LeftLowerArm"].matrix_local); GO = [o for o in r["all"] if o.type == 'MESH' and "Wpn" in o.name]
def inside(B, p):
    n = 0
    for d in (Vector((.3, .8, .5)).normalized(), Vector((-.6, .2, .77)).normalized(), Vector((.1, -.9, .4)).normalized()):
        c, o = 0, p.copy()
        while c < 60:
            h = B.ray_cast(o, d)
            if h[0] is None: break
            c += 1; o = h[0] + d * 1e-5
        n += c % 2
    return n >= 2
def wrist():
    d = nR(pb["LeftHand"].matrix) @ Rh.T @ Rl @ nR(pb["LeftLowerArm"].matrix).T; ax = nR(pb["LeftLowerArm"].matrix)[:, 1]; f = d @ ax; b = math.degrees(math.acos(max(-1, min(1, f @ ax)))); x = np.cross(f, ax); s = np.linalg.norm(x); t = (np.array(Matrix.Rotation(math.atan2(s, f @ ax), 3, Vector(x / s))) if s > 1e-6 else np.eye(3)) @ d
    return math.degrees(math.atan2(ax @ np.array([t[2, 1] - t[1, 2], t[0, 2] - t[2, 0], t[1, 0] - t[0, 1]]) / 2, (np.trace(t) - 1) / 2)), b
def elbow():
    """elbow bend direction off the shoulder-wrist line, in the chest's frame"""
    a, b, c = [np.array(pb["Left" + n].matrix.translation) for n in ("UpperArm", "LowerArm", "Hand")]; l = (c - a) / np.linalg.norm(c - a); v = b - a - l * ((b - a) @ l); return nR(pb["Chest"].matrix).T @ (v / np.linalg.norm(v)), math.degrees(math.acos((a - b) @ (c - b) / np.linalg.norm(a - b) / np.linalg.norm(c - b)))
def lean(n, deg): up(); b = pb[n]; M = b.matrix.copy(); T = Matrix.Translation(M.translation); b.matrix = T @ Matrix.Rotation(math.radians(deg), 4, 'X') @ T.inverted() @ M; up()
JOB = [(c, f, 0) for c in ("RifleIdle", "RifleWalk", "RifleRun", "RifleFire") for f in range(1, int(A["A_Soldier_" + c].frame_range[1]) + 1, 10 if c == "RifleIdle" else 2)] + [("RifleIdle", 1, 22), ("RifleWalk", 8, 22), ("RifleFire", 3, 22), ("RifleFire", 3, -45), ("RifleFire", 3, 45)]
sm = {}
for c, f, ln in JOB:
    for b in pb: b.matrix_basis = Matrix.Identity(4)
    play(rig, A["A_Soldier_" + c], f); up()
    if ln: rig.animation_data.action = None; lean("Spine", ln)
    e0, _x = elbow(); i_ = grip_ik(r); e1, ea = elbow(); tw, be = wrist(); dg = bpy.context.evaluated_depsgraph_get(); V_ = []; T_ = []
    for o in GO:
        k = len(V_); V_ += [o.matrix_world @ v.co for v in o.data.vertices]; o.data.calc_loop_triangles(); T_ += [tuple(k + j for j in t.vertices) for t in o.data.loop_triangles]
    B = BVHTree.FromPolygons(V_, T_); e = m.evaluated_get(dg); P_ = [e.matrix_world @ e.data.vertices[j].co for j in HV]; dp = max([B.find_nearest(p)[3] for p in P_ if inside(B, p)], default=0) * 1000; near = sum(B.find_nearest(p)[3] < .003 for p in P_)
    s = sm.setdefault(c + (" lean %d" % ln if ln else ""), dict(reach_error_mm=0, clavicle_deg=0, wrist_twist=[999, -999], wrist_bend=[999, -999], elbow_angle=[999, -999], elbow_turn_vs_clip_deg=0, glove_depth_mm=0, verts_touching=999))
    s["reach_error_mm"] = max(s["reach_error_mm"], i_["left_mm"]); s["clavicle_deg"] = max(s["clavicle_deg"], i_["clavicle_deg"]); s["glove_depth_mm"] = max(s["glove_depth_mm"], round(dp, 1)); s["verts_touching"] = min(s["verts_touching"], near); s["elbow_turn_vs_clip_deg"] = max(s["elbow_turn_vs_clip_deg"], round(math.degrees(math.acos(max(-1, min(1, float(e0 @ e1))))), 1))
    for k_, v_ in (("wrist_twist", tw), ("wrist_bend", be), ("elbow_angle", ea)): s[k_] = [round(min(s[k_][0], v_), 1), round(max(s[k_][1], v_), 1)]
result["poses"] = sm
