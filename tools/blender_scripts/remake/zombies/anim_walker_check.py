# md remake: checks on the exported Walker clips, read back from the file. args: <anims fbx> <json> <SK_Zombie_Walker_v2.blend>
#  hands: every frame of every take, deepest point of each hand in trousers and shirt; the script fails when it is over 2 mm
#
#  speed as gp's MeasureWalkSpeed will read it, slip of the planted feet, loop gap, chest rule, jumps between frames, 21 bones
import bpy, json, math, re, numpy as np
exec(open("C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/fbx_takes.py", encoding="utf-8").read())
AN = SCRIPT_ARGS[0]; J = json.load(open(SCRIPT_ARGS[1])); sc = bpy.context.scene; sc.render.fps = 60; tk, hd = fbx_times(AN); result = {"takes s": tk, "header": hd}; bpy.ops.import_scene.fbx(filepath=AN); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); pb = rig.pose.bones; result["bones"] = len(pb); A = {re.sub(r"\.\d+$", "", a.name.split("|")[-1]): a for a in bpy.data.actions}
exec(open("C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/hand_check.py", encoding="utf-8").read()); from mathutils import Vector; HC = Hands(SCRIPT_ARGS[2]); BAD = []; rest = {b.name: (rig.matrix_world @ b.matrix_local).inverted() for b in rig.data.bones}; result["rig scale"] = [round(x, 4) for x in rig.matrix_world.to_scale()]
for m in J["clips"]:
    n, N = m["clip"], m["frames"]; a = A[n]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; f0 = int(round(a.frame_range[0])); P = []; ch = 0
    for f in range(N + 1): sc.frame_set(f0 + f); P.append({b.name: b.matrix.copy() for b in pb}); q = pb["Chest"].matrix_basis.to_quaternion(); ch = max(ch, 2 * math.degrees(math.acos(min(1, abs(q.w)))))
    X = {b: np.array([p[b].translation[:] for p in P]) for b in P[0]}; E = {b: np.array([(p[b].translation + p[b].col[1].xyz * rig.data.bones[b].length)[:] for p in P]) for b in P[0]}; o = dict(chest_deg=round(ch, 3), ms_off=round(abs(tk[n] - m["seconds"]) * 1000, 3)); jump = {}
    if m["loop"]: o["loop_gap_mm"] = round(max(np.linalg.norm(E[b][0] - E[b][-1]) for b in E) * 1000, 4); Y = {b: np.concatenate([v[:-1], v[:3]]) for b, v in E.items()}
    else: Y = E
    for b, v in Y.items(): d = np.linalg.norm(v[2:] - 2 * v[1:-1] + v[:-2], axis=1) * 1000; jump[b] = (round(float(d.max()), 1), int(d.argmax()) + 1)
    o["sharpest change mm/frame2"] = sorted(((v[0], v[1], b) for b, v in jump.items()), reverse=True)[:4]
    if "speed" in m:
        sp, slip = [], {}
        for sd in ("Left", "Right"):
            y = X[sd + "Foot"]; lo = y[:, 2].min(); sp += [(y[i + 1, 1] - y[i - 1, 1]) * 30 for i in range(1, N) if y[i, 2] < lo + .015]; c0, c1 = m["contacts"][sd.lower()]; du = (c1 - c0) % 1; q1, q2 = ((.03, .50) if sd == "Left" else (.17, .49)); k = [i for i in range(N) if q1 <= ((i / N - c0) % 1) / du <= q2 and q1 <= (((i + 1) / N - c0) % 1) / du <= q2]; slip[sd] = [len(k), round(max(abs(y[i + 1, 1] - y[i, 1] - m["speed"] / 60) + abs(y[i + 1, 0] - y[i, 0]) for i in k) * 1000, 3)]
        o["speed json / as the game measures it"] = [m["speed"], round(float(np.median(sp)), 3), len(sp)]; o["planted frames, slip mm per frame"] = slip
    gp = [[HC.gap(T, k, c) for k in "LR"] for p in P for T in [{b: np.array(p[b] @ rest[b]) for b in p}] for c in [HC.cloth(T)]]; o["hand depth mm (minus = clear of the cloth by that much; -200 = far away) [mm, frame]"] = {w: [round(-min(g[a][b] for g in gp) * 1000, 1), min(range(len(gp)), key=lambda i: gp[i][a][b])] for w, a, b in (("L trousers", 0, 0), ("R trousers", 1, 0), ("L shirt", 0, 1), ("R shirt", 1, 1))}; BAD += [(n, w, v) for w, v in list(o.values())[-1].items() if v[0] > 2]; BAD += [(n, "take length", o["ms_off"])] if o["ms_off"] > 1 else []
    result[n] = o
result["FAILED"] = BAD; print("CHECK", "FAILED" if BAD else "PASSED", BAD)
if BAD: raise RuntimeError("clip check failed: %s" % BAD)
