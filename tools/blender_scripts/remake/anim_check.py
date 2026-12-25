# md remake: checks on the exported clips FBX. args: <SK_Player_Soldier_Anims.fbx> <json>
#  planted-foot slip, the speed gp's MeasureWalkSpeed will read, loop closure, hinge / chest rules, height, both feet, gun aim under the Fire layer
import bpy, json, math, numpy as np
from mathutils import Matrix, Vector
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene; sc.render.fps = 60; bpy.ops.import_scene.fbx(filepath=SCRIPT_ARGS[0]); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); pb = rig.pose.bones; J = json.load(open(SCRIPT_ARGS[1])); A = {a.name.split("|")[-1]: a for a in bpy.data.actions}; result = {"bones": len(pb), "takes": len(A)}
def play(n, f): a = A[n]; rig.animation_data_create(); rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; f += a.frame_range[0]; sc.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
for m in J["clips"]:
    n = m["clip"]
    if not m["remade"]: continue
    N = m["frames"]; r0, r1 = A[n].frame_range; o = {}; assert abs(r1 - r0 - N) < .01, (n, r0, r1, N); P = []; ch = 0
    for f in range(N + 1): play(n, f); P.append({b.name: b.matrix.copy() for b in pb}); q = pb["Chest"].matrix_basis.to_quaternion(); ch = max(ch, math.degrees(q.angle) if q.angle < 3.2 else 0)
    o["chest rotation deg"] = round(min(ch, 360 - ch), 3); o["head top m (game)"] = [round((min(p["Head"].translation.z for p in P) + .24) * .9, 2), round((max(p["Head"].translation.z for p in P) + .24) * .9, 2)]
    if m["loop"]: o["loop gap mm"] = round(max((P[0][b].translation - P[-1][b].translation).length for b in P[0]) * 1000, 3)
    if "speed" in m:
        sp = []; slip = 0; dt = 1 / 60
        for sd in ("Left", "Right"):
            y = np.array([p[sd + "Foot"].translation[:] for p in P]); lo = y[:, 2].min(); k = [i for i in range(1, N) if y[i, 2] < lo + .015]; sp += [(y[i + 1, 1] - y[i - 1, 1]) / 2 / dt for i in k]; c = m["contacts"][sd.lower()]; du = (c[1] - c[0]) % 1; g = {"Left": GA, "Right": GA}[sd] if False else None
            for i in range(N):                                                            # flat-foot part of the stance: must move at exactly the clip speed
                t = ((i / N - c[0]) % 1) / du; t2 = (((i + 1) / N - c[0]) % 1) / du
                if .17 < t < .39 and .17 < t2 < .39: slip = max(slip, abs(y[i + 1, 1] - y[i, 1] - m["speed"] * dt), abs(y[i + 1, 0] - y[i, 0]), abs(y[i + 1, 2] - y[i, 2]))
        o["speed json / measured"] = [m["speed"], round(float(np.median(sp)), 3)]; o["planted slip mm per frame"] = round(slip * 1000, 2)
    if n.endswith("Roll"):
        play(n, 0); i0 = n.replace("Roll", "Idle"); play(i0, 0); o["end vs idle start mm"] = round(max((P[-1][b.name].translation - b.matrix.translation).length for b in pb) * 1000, 2)
    result[n] = o
# aim: the Fire clip's spine and arms over each lower body, with the game's pitch turn on the spine (0.8 * pitch * 0.5, the avatar has no chest)
def G(): return pb["RightHand"].matrix @ rig.data.bones["RightHand"].matrix_local.inverted()
for ST_, FC in (("Rifle", "Fire"), ("Pistol", "Fire_R"), ("Smg", "Fire")):
    if "A_Soldier_" + ST_ + "CrouchIdle" not in A or "A_Soldier_" + ST_ + FC not in A: continue
    play("A_Soldier_" + ST_ + FC, 0); up = {b.name: b.matrix_basis.copy() for b in pb if not any(k in b.name for k in ("Hips", "Leg", "Foot", "Toes"))}; ref = G().to_3x3(); hipf = pb["Hips"].matrix.copy(); dirs = {}
    for n, f in (("Idle", 0), ("Walk", 10), ("Walk", 40), ("Run", 5), ("Run", 24), ("CrouchIdle", 0), ("CrouchWalk", 10), ("CrouchWalk", 34)):
        play("A_Soldier_" + ST_ + n, f); keep = {b.name: b.matrix_basis.copy() for b in pb}; rig.animation_data.action = None
        for b in pb: b.matrix_basis = up.get(b.name, keep[b.name])
        bpy.context.view_layer.update(); d = (G().to_3x3() @ ref.inverted()) @ Vector((0, -1, 0)); dirs[n + ":%d" % f] = [round(math.degrees(math.atan2(d.x, -d.y)), 1), round(math.degrees(math.asin(d.z)), 1)]
    result["Fire layer aim error deg (yaw, pitch up +) " + ST_] = dirs
