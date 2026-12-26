# md: Brood walk on the real skinned mesh: foot slip, stretched edges, ground, loop. args: <blend>
import bpy, math, os, time, numpy as np
from mathutils import Matrix, Vector
R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"; bpy.ops.wm.open_mainfile(filepath=SCRIPT_ARGS[0])
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "brood_parts.py", "brood_rig.py", "brood_motion.py"): exec(open(R_ + f_, encoding="utf-8").read())
m = bpy.data.objects["SK_Zombie_Brood_LOD0"]; P = arr(m.data, "vertices", "co", 3).astype(float); P4 = np.c_[P, np.ones(len(P))]; gn = [g.name for g in m.vertex_groups]; W = np.zeros((len(P), len(gn)))
for v in m.data.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
E = arr(m.data, "edges", "vertices", 2, np.int32); L0 = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1); own = np.array(gn)[W.argmax(1)]; skin = lambda D: sum(W[:, i:i + 1] * (P4 @ D[n].T)[:, :3] for i, n in enumerate(gn) if W[:, i].any())
result = {}; N = round(WALK_T * FPS); slip, low, st_, old = 0., (9, 0, ""), [], {}
for k in range(N + 1):
    t = k / FPS; D = solve(walk(t))
    for n in LEGS:
        e = ap(D["Leg_%s_3" % n], LEGS[n][3]) - (0, WALK_V * t, 0)
        if stance(n, t) and n in old: slip = max(slip, float(np.linalg.norm(e - old[n])))
        if stance(n, t): old[n] = e if n not in old else old[n]
        else: old.pop(n, None)
    if k % 3 == 0:
        v = skin(D); i = v[:, 2].argmin(); low = min(low, (round(float(v[i, 2]), 3), k, str(own[i]))); l = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1); x = l / np.maximum(L0, .012); j = np.argsort(-x)[:3]; st_ += [(round(float(x[i]), 2), k, str(own[E[i, 0]]), str(own[E[i, 1]]), np.round(P[E[i, 0]], 2).tolist()) for i in j]
A, B = trs(solve(walk(0.))), trs(solve(walk(WALK_T))); result.update(over=OVER[:4], n_over=len(OVER), fold=len(FOLD), slip_mm=round(slip * 1000, 2), lowest=low, stretch=sorted(st_, reverse=True)[:8], loop_mm=round(1000 * max(float(np.linalg.norm(A[n][0] - B[n][0])) for n in A), 3), loop_deg=round(max(2 * math.degrees(math.acos(min(1, abs(float(A[n][1].dot(B[n][1])))))) for n in A), 3), speed=WALK_V, step=round(STEP, 3))
