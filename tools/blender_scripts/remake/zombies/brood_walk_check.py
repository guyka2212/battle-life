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
# joint speed: same limits as for the giant (no knee or elbow above 10 m/s, no change above 10 cm per frame)
_s = open(R_ + "colossus_checklib.py", encoding="utf-8").read(); _i = _s.index("def joint_speed("); exec(_s[_i:_s.index("def check(", _i)])
DS = [solve(walk(k / FPS)) for k in range(N + 1)]; DS += DS[1:4]; result["joints m/s, change cm, bad frames"] = joint_speed(DS, ["Leg_%s_2" % n for n in LEGS] + ["Leg_%s_3" % n for n in LEGS] + ["LowerArm_R", "LowerArm_L", "Hand_R", "Hand_L"], HEADP)
# holes: rays from all sides, back faces invisible as in the game. 3 = sees right through, 2 = sees more than 3.5 cm into him before a front face
if len(SCRIPT_ARGS) > 1:
    from mathutils.bvhtree import BVHTree
    PX = float(SCRIPT_ARGS[1]); m.data.calc_loop_triangles(); T3 = np.array([t.vertices[:] for t in m.data.loop_triangles]); rows, tiles, where = [], [], {}; GO = own[T3[:, 0]]; pc = {}
    for o_ in bpy.data.objects:
        if "piece" in o_: pc[o_["piece"]] = BVHTree.FromPolygons(arr(o_.data, "vertices", "co", 3).tolist(), [p.vertices[:] for p in o_.data.polygons])
    pn = [min(pc, key=lambda n: pc[n].find_nearest(Vector(c.tolist()))[3]) for c in P[T3].mean(1)]
    for ps in (None, .1, .45, .75):
        v = P if ps is None else skin(solve(walk(ps * WALK_T))); bv = BVHTree.FromPolygons(v.tolist(), T3.tolist()); c = (v.min(0) + v.max(0)) / 2
        for az, el in [(a, 5) for a in range(0, 360, 45)] + [(a, -35) for a in (20, 110, 200, 290)] + [(30, 45), (210, 45)]:
            a, b = math.radians(az), math.radians(el); d = np.array((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); s = np.array((math.cos(a), math.sin(a), 0)); u = np.cross(d, s); p, q = (v - c) @ s, (v - c) @ u; X, Y = np.arange(p.min(), p.max(), PX), np.arange(q.min(), q.max(), PX)[::-1]; I = np.zeros((len(Y), len(X)), np.uint8); D_ = Vector((-d).tolist())
            for j, y in enumerate(Y):
                for i, x in enumerate(X):
                    o = Vector((c + s * x + u * y + d * 3).tolist()); h = bv.ray_cast(o, D_)
                    if h[0] is None: continue
                    if h[1].dot(D_) < 0: I[j, i] = 1; continue
                    z, first, hit = h[3], h[2], 3
                    while True:
                        h2 = bv.ray_cast(o + D_ * (z + 1e-4), D_)
                        if h2[0] is None: break
                        z += h2[3] + 1e-4
                        if h2[1].dot(D_) < 0: hit = 2 if z - h[3] > .035 else 1; break
                    I[j, i] = hit
                    if hit > 1: k = (hit, pn[first]); where[k] = where.get(k, 0) + 1
            rows.append((int((I == 3).sum()), int((I == 2).sum()), int((I > 0).sum()), str(ps), az, el)); tiles.append(I)
    tot = sum(r[2] for r in rows); result.update(see_through_permille=round(1000 * sum(r[0] for r in rows) / tot, 2), see_inside_permille=round(1000 * sum(r[1] for r in rows) / tot, 2), hole_pieces=sorted(((n, str(k)) for k, n in where.items()), reverse=True)[:12], worst=sorted(rows, key=lambda r: -r[0] - r[1])[:5])
    k = sorted(range(len(rows)), key=lambda i: -rows[i][0] - rows[i][1])[:6]; H = max(tiles[i].shape[0] for i in k); im = np.concatenate([np.pad(tiles[i], ((0, H - tiles[i].shape[0]), (0, 6))) for i in k], 1)[::-1]; C = np.array([(.25, .27, .3, 1), (.7, .7, .7, 1), (1, .7, 0, 1), (1, 0, 0, 1)], np.float32)[im]; J_ = bpy.data.images.new("h", C.shape[1], C.shape[0]); J_.pixels.foreach_set(C.ravel()); J_.filepath_raw = SCRIPT_ARGS[2]; J_.file_format = 'PNG'; J_.save()
