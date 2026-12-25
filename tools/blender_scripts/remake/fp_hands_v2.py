# md remake: first-person left-hand pass on the long guns. Staging only (final/next_fp_hands), nothing is written to Assets.
#   args: <SK_FP_Arms_v2.blend> <SK_FP_Arms_v2_full.blend> <out folder>      (both blends come from chr_fp_arms_v2.py; the full one holds the arms before the unseen faces were dropped)
# A_FP_Shotgun_* and A_FP_Rifle_* (rifle, sniper, LMG, energy rifle): the wrist sits on the remade gun's Socket_Grip_L, fingers and thumb close onto the pump / handguard. A_FP_Shotgun_Fire works the pump and the
# hand rides on it. Right hand, gun, camera, magazine, clip lengths and every other clip stay as they are. Pump travel per frame goes to SK_FP_Arms_Anims.json.
import bpy, math, os, json, numpy as np
from mathutils import Vector, Matrix, Quaternion
RD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; SRC, FULL_, OUTD = SCRIPT_ARGS[:3]; assert "Assets" not in OUTD; os.makedirs(OUTD, exist_ok=True); result = {}
bpy.ops.wm.open_mainfile(filepath=SRC); sc = bpy.context.scene; vl = bpy.context.view_layer; rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); body_ = next(o for o in bpy.data.objects if o.type == 'MESH'); FPS = 60; sc.render.fps = 60; sc.render.fps_base = 1
exec(open(RD + "fp_hold.py", encoding="utf-8").read()); exec(open(RD + "fp_arm_solve.py", encoding="utf-8").read()); exec(open(RD + "fbx_takes.py", encoding="utf-8").read())
g = dict(globals()); exec(open(RD + "_sdf.py", encoding="utf-8").read(), g); exec(open(RD + "glove_grip.py", encoding="utf-8").read(), g)
def sm(a, b, x): t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)
RESTM = {b.name: rig.matrix_world @ b.matrix_local for b in rig.data.bones}; LEFT = [b.name for b in rig.data.bones if b.name.startswith("Left")]; PAR = {b.name: b.parent.name for b in rig.data.bones if b.parent}
J = [np.array((-t[1], t[0], -t[2])) for t in g["GRIP_THB"]]; DIRS = [(b - a) / np.linalg.norm(b - a) for a, b in zip(J, J[1:])]                                 # thumb along the near side like in third person, in the hand bone's axes
OLDC = dict(zip(SEGS, (48, 40, 24, 55, 45, 28, 58, 48, 28, 62, 50, 30, 12, 16, 10)))
F_SG = field("shotgun_parts.py", ["pump"]); F_AR = field("rifle_parts.py", ["hand"]); F_SN = field("sniper_parts.py", ["fore"]); F_RS = lambda P: np.minimum(F_AR(P), F_SN(P))
def sock(w): g["GRIP_WRIST"] = w; return np.array(g["grip_socket"]())
SETS = {"Shotgun": (F_SG, sock(F_SG.ns["PUMP_WRIST"]), "SM_Wpn_Shotgun"), "Rifle": (F_RS, sock((.052, -.277, -.0515)), "SM_Wpn_AssaultRifle")}; HOLD = {}
for k, (f, H, lib) in SETS.items():
    C = thumb(f, H, close(f, H, OLDC), DIRS); HOLD[k] = C; result[k] = {"before": gaps(f, np.array(GRIP_L[lib]), OLDC), "after": gaps(f, H, C), "curls": [round(C[n]) for n in SEGS[:12]], "thumb": C["_thumb"]}
result["Rifle"]["after on the rifle"] = gaps(F_AR, SETS["Rifle"][1], HOLD["Rifle"]); result["Rifle"]["after on the sniper"] = gaps(F_SN, SETS["Rifle"][1], HOLD["Rifle"])
FULL = {"Shotgun": field("shotgun_parts.py", ["pump", "barrel", "receiver", "lower"]) if {"receiver", "lower", "barrel"} <= set(F_SG.ns["PARTS"]) else F_SG, "Rifle": F_AR}
def stroke(f, n):
    """pump travel in metres at frame f: the shot at frame 0-2 on a closed action, back until 6, forward again by the last frame"""
    return .045 * sm(2, 6, f) * (1 - sm(6.5, n, f))
OPEN = {n: (v * .35 if "Proximal" in n else v * .45) for n, v in OLDC.items()}; PUMP = {}
def quat(M): return Matrix(M[:3, :3].tolist()).to_quaternion()
for nm, act in sorted((a.name, a) for a in bpy.data.actions):
    k = nm.split("_")[2]
    if k not in SETS or not nm.startswith("A_FP_"): continue
    f_, H1, lib = SETS[k]; C1 = HOLD[k]; rig.animation_data_create(); rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]; n = int(round(act.frame_range[1])); FR = []
    for f in range(n + 1): sc.frame_set(f); FR.append({b.name: (rig.matrix_world @ b.matrix).normalized() for b in rig.pose.bones})
    rl = "Reload" in nm; pv = {}; pen = []; far = []; off = []
    POSE = []
    for f, P in enumerate(FR):
        G = P["RightHand"] @ GRIP_R.inverted(); Gi = np.array(G.inverted()); L0 = Gi @ np.array(P["LeftHand"]); x = 60 * f / n; off.append(float(np.linalg.norm(L0[:3, 3] - np.array(GRIP_L[lib])[:3, 3])) * 1000)
        w = 1 - sm(1.5, 13, x) * (1 - sm(47, 57, x)) if rl else 1.; wf = 1 - sm(0, 5, x) * (1 - sm(55, 60, x)) if rl else 1.                                      # reload: fingers open first and close last
        tr = stroke(f, n) if nm == "A_FP_Shotgun_Fire" else 0
        if nm == "A_FP_Shotgun_Fire": PUMP.setdefault(nm, []).append(round(tr * 1000, 2))
        D = np.linalg.inv(np.array(GRIP_L[lib])); T1 = H1.copy(); T1[1, 3] += tr; Hh = np.eye(4); q = quat(L0).slerp(quat(T1), w); Hh[:3, :3] = np.array(q.to_matrix()); Hh[:3, 3] = L0[:3, 3] * (1 - w) + T1[:3, 3] * w
        bas = {}
        for s_ in SEGS:
            a = P[PAR[s_]].inverted() @ P[s_]; b0 = Matrix(LOC[s_].tolist()).inverted() @ a; b1 = Matrix(basis(s_, C1).tolist()); q0 = b0.to_quaternion(); q1 = b1.to_quaternion()
            if rl and "Thumb" not in s_: o_ = Matrix.Rotation(math.radians(-OPEN[s_]), 4, 'X').to_quaternion(); h_ = min(sm(0, 5, x) * (1 - sm(13, 22, x)) + sm(40, 47, x) * (1 - sm(54, 60, x)), 1); q0 = q0.slerp(o_, h_)
            bas[s_] = q0.slerp(q1, wf)
        dip = 0
        if rl and (x < 20 or x > 40):                                                                # on the way off and back on: just enough lower to clear the guard
            CC = {s_: np.array(bas[s_].to_matrix()) for s_ in SEGS}
            while dip < .07:
                Ht = Hh.copy(); Ht[2, 3] -= dip; Ht[0, 3] += dip * .25
                if float((F_AR if k == "Rifle" else F_SG)(skin(Ht, CC)).min()) > -.0012: break
                dip += .002
        POSE.append((G, Hh, tr, bas, dip))
    dp = np.array([p[4] for p in POSE]); dp = np.max([np.roll(dp, q) for q in (-1, 0, 1)], 0) if dp.max() > 0 else dp; dp[0] = dp[-1] = 0; ker = np.array([1, 3, 4, 3, 1]) / 12; dp = np.convolve(np.pad(dp, 2), ker, "valid"); dp[0] = dp[-1] = 0
    for f, (P, (G, Hh, tr, bas, _)) in enumerate(zip(FR, POSE)):
        Hh = Hh.copy(); Hh[2, 3] -= dp[f]; Hh[0, 3] += dp[f] * .25; Q = {"LeftHand": Matrix((np.array(G) @ Hh).tolist())}
        Um, Fm, _, el = solve_arm("Left", Q["LeftHand"]); Q["LeftUpperArm"], Q["LeftLowerArm"] = Um, Fm
        for b in LEFT:
            p = rig.pose.bones[b]; p.rotation_mode = 'QUATERNION'
            if b in bas: q, l = bas[b], Vector()
            else: pm = Q.get(PAR[b], P.get(PAR[b])); l, q, _ = ((pm @ RESTM[PAR[b]].inverted() @ RESTM[b]).inverted() @ Q[b]).decompose()
            q = q.copy()
            if b in pv and q.dot(pv[b]) < 0: q.negate()
            pv[b] = q; p.rotation_quaternion = q; p.keyframe_insert("rotation_quaternion", frame=f, group=b)
            if b == "LeftUpperArm": p.location = l; p.keyframe_insert("location", frame=f, group=b)
        CC = {s_: np.array(bas[s_].to_matrix()) for s_ in SEGS}; V_ = skin(Hh, CC); V_[:, 1] -= tr; d = F_AR(V_) if k == "Rifle" else F_SG(V_); pen.append(round(float(d.min()) * 1000, 1))
    result[nm] = {"frames": n, "old wrist off the old hold mm": [round(min(off), 1), round(max(off), 1)], "deepest in the pump/handguard mm": min(pen)}
    if rl: result[nm]["per frame"] = pen[:26] + ["..."] + pen[-26:]; result[nm]["largest dip mm"] = round(float(dp.max()) * 1000)
rig.animation_data.action = None
for p in rig.pose.bones: p.matrix_basis = Matrix.Identity(4)
vl.update(); ACTS = {a.name: a for a in bpy.data.actions if a.name.startswith("A_FP_")}; SECS = {nm: a.frame_range[1] / 60 for nm, a in ACTS.items()}
for t in list(rig.animation_data.nla_tracks): rig.animation_data.nla_tracks.remove(t)
# ---------------------------------------------------------------- the hand shows other faces now: drop the unseen ones again, from the full mesh and over the new clips
import bmesh
def fkeys(me): c = np.round(np.array([v.co[:] for v in me.vertices]) * 1e5).astype(int); return {tuple(sorted(map(tuple, c[list(p.vertices)]))) for p in me.polygons}
def mlerp(a, b, t): q = a.to_quaternion().slerp(b.to_quaternion(), t).to_matrix().to_4x4(); q.translation = a.translation.lerp(b.translation, t); return q
K0 = fkeys(body_.data)
with bpy.data.libraries.load(FULL_) as (s_, t_): t_.meshes = [m for m in s_.meshes if m == "SK_FP_Arms"]; t_.objects = [o for o in s_.objects if o == "SK_FP_Arms"]
fo = t_.objects[0]; assert [x.name for x in fo.vertex_groups] == [x.name for x in body_.vertex_groups]; old_ = body_.data; mats = list(old_.materials); body_.data = fo.data; body_.data.materials.clear(); [body_.data.materials.append(m) for m in mats]; bpy.data.objects.remove(fo, do_unlink=True); body_.data.name = "SK_FP_Arms"; KF = fkeys(body_.data); result["old mesh is part of the full one"] = K0 <= KF
exec(open(RD + "fp_trim.py", encoding="utf-8").read()); result["trim"] = trim_unseen(body_); K1 = fkeys(body_.data); result["trim"].update({"faces in the old staged mesh": len(K0), "newly needed": len(K1 - K0), "no longer needed": len(K0 - K1)})
rig.animation_data.action = None
for p in rig.pose.bones: p.matrix_basis = Matrix.Identity(4)
vl.update(); FX = dict(apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL', use_armature_deform_only=False, use_tspace=True, path_mode='STRIP')
for o in vl.objects: o.select_set(o in (rig, body_) or o.type == 'EMPTY')
vl.objects.active = rig; fps_for_export(FPS); bpy.ops.export_scene.fbx(filepath=OUTD + "/SK_FP_Arms.fbx", use_selection=True, object_types={'ARMATURE', 'MESH', 'EMPTY'}, bake_anim=False, **FX)
for nm, x in sorted(ACTS.items()): tr = rig.animation_data.nla_tracks.new(); tr.name = nm; st = tr.strips.new(nm, 0, x); st.name = nm; st.action_slot = x.slots[0]
for o in vl.objects: o.select_set(o in (rig, body_))
vl.objects.active = rig; fps_for_export(FPS)
bpy.ops.export_scene.fbx(filepath=OUTD + "/SK_FP_Arms_Anims.fbx", use_selection=True, object_types={'ARMATURE', 'MESH', 'EMPTY'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL', use_armature_deform_only=False, use_tspace=True, path_mode='STRIP', bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=True, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_step=1.0, bake_anim_simplify_factor=0.0)
result["take times"] = check_takes(OUTD + "/SK_FP_Arms_Anims.fbx", SECS); json.dump({"note": "pump travel of SM_Wpn_Shotgun_Pump along the gun's barrel axis toward the stock, millimetres at model scale 1, one value per frame; the left hand moves with it", "fps": 60, "clips": {k: {"seconds": round(SECS[k], 4), "pump_mm": v} for k, v in PUMP.items()}}, open(OUTD + "/SK_FP_Arms_Anims.json", "w"), indent=1); result["pump"] = PUMP
