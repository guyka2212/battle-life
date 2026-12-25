# md: shot test of the hitboxes. args: <blend> [clip frame]. Shots from player height at what is really visible: which ones count, which boxes are too fat
import bpy, math, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"; bpy.ops.wm.open_mainfile(filepath=SCRIPT_ARGS[0]); bpy.data.objects["SK_Zombie_Colossus_Rig"].animation_data_clear()
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "colossus_parts.py", "colossus_rig.py", "colossus_motion.py", "colossus_hits.py"): exec(open(R_ + f_, encoding="utf-8").read())
result = {}; rg = np.random.default_rng(1)
def segd(o, d, a, b):                                          # distance ray - segment, and where on the ray
    u = b - a; w = o - a; A, B, C, D_, E_ = 1., d @ u, u @ u, d @ w, u @ w; q = A * C - B * B; t = (A * E_ - B * D_) / q if q > 1e-9 else 0.; t = min(1, max(0, t)); s = max(0, B * t - D_); t = min(1, max(0, (E_ + s * B) / C)) if C > 1e-9 else 0.; s = max(0, B * t - D_); return np.linalg.norm(w + d * s - u * t), s
for tag, q in [("Idle 0", idle(0.)), ("Strike 90", strike(1.5))] + [("Strike %d" % k, strike(k / 60)) for k in (80, 100, 113)]:
    nl = [loop_line(i, 0.) for i in range(5)]; D = pose(q, nl); me = bpy.data.objects["SK_Zombie_Colossus_LOD0"]; P0 = arr(me.data, "vertices", "co", 3); T = arr(me.data, "loops", "vertex_index", 1, np.int32).reshape(-1, 3); gn = [g.name for g in me.vertex_groups]; X = np.zeros_like(P0); top = [None] * len(P0); P4 = np.c_[P0, np.ones(len(P0))]
    for i, v in enumerate(me.data.vertices):
        b = 0
        for g in v.groups:
            X[i] += g.weight * (D[gn[g.group]] @ P4[i])[:3]
            if g.weight > b: b = g.weight; top[i] = gn[g.group]
    tree = BVHTree.FromPolygons(X.tolist(), T.tolist()); ar = np.linalg.norm(np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]), axis=1); bx = []
    for h in HITB:
        if h["name"] == "Worms":
            for i in range(5):
                for k in range(3, NW, 2): b0, b1 = "Worm%d_%02d" % (i + 1, k), "Worm%d_%02d" % (i + 1, min(k + 2, NW)); a = ap(D[b0], HEADP[b0]); b = ap(D[b1], HEADP[b1] + (WD[i] * WL[i] / NW if k + 2 > NW else 0)); bx.append(("Worms", a, b, .10, 1.5))
        elif h["shape"] == "sphere": c = ap(D[h["bone"]], np.array(h["centre"])); bx.append((h["name"], c, c, h["radius"], h["damage"]))
        else: bx.append((h["name"], ap(D[h["bone"]], np.array(h["start"])), ap(D[h["bone"]], np.array(h["end"])), h["radius"], h["damage"]))
    bo = {n: ap(D[b], np.array(c)) for n, b, c in (("side", "Shoulder_R", (-.73, .36, 3.64)), ("hip", "Hip_L", (.54, .96, 2.96)), ("belly", "Spine", (0, .55, 2.40)))}; n_ = 0; miss = {}; seen = {k: [0, 0, 0] for k in bo}; air = [0, 0]; glow = np.minimum.reduce([np.linalg.norm(P0 - V(*c), axis=1) - r for *c, r in BO]) < .012
    for k in range(9000):
        an, r = rg.uniform(0, 6.283), rg.uniform(4, 18); o = np.array((math.sin(an) * r, math.cos(an) * r, 1.7))
        if k % 3 == 2: c = X[T[rg.choice(len(T))]].mean(0) + rg.normal(0, .25, 3)                                  # near misses
        elif k % 3 == 1: i = rg.choice(np.nonzero(glow)[0]); c = X[i]                                              # aimed at the boils
        else: c = X[T[rg.choice(len(T), p=ar / ar.sum())]].mean(0)
        d = (c - o) / np.linalg.norm(c - o); loc, _, f, _ = tree.ray_cast(Vector(o), Vector(d)); hs = []
        for n, a, b, rad, dm in bx:
            e, s = segd(o, d, a, b)
            if e < rad: hs.append((s - math.sqrt(rad * rad - e * e), dm, n))
        hs.sort()
        if loc is None: air[0] += 1; air[1] += bool(hs); continue
        if k % 3 == 1 and glow[T[f]].any():
            z = min(bo, key=lambda j: np.linalg.norm(bo[j] - np.array(loc))); seen[z][0] += 1; seen[z][1] += bool(hs) and hs[0][2].startswith("Boils"); seen[z][2] += bool(hs) and max(h for h in hs if h[0] < hs[0][0] + .6)[1] >= 0 and max(h[1] for h in hs if h[0] < hs[0][0] + .6) == 2.0
        elif k % 3 == 0:
            n_ += 1
            if not hs: b = top[T[f][0]].split("_Digit")[0]; miss[b] = miss.get(b, 0) + 1
    pa_ = ar / ar.sum(); inside = {}; shots_ = 0                                         # inside faces that can be seen from anywhere at player height (open ends)
    for k in range(20000):
        an, r = rg.uniform(0, 6.283), rg.uniform(3, 14); o = Vector((math.sin(an) * r, math.cos(an) * r, rg.uniform(.6, 3.))); c = Vector(X[T[rg.choice(len(T), p=pa_)]].mean(0)); d = (c - o).normalized(); loc, nn, f, _ = tree.ray_cast(o, d)
        if loc is not None:
            shots_ += 1
            if nn.dot(d) > .05: b = top[T[f][0]]; inside[b] = inside.get(b, 0) + 1
    result["inside faces seen " + tag] = [sum(inside.values()), shots_, dict(sorted(inside.items(), key=lambda x: -x[1])[:5])]
    result[tag] = {"visible hits that count for nothing %": round(100 * sum(miss.values()) / n_, 1), "where": dict(sorted(miss.items(), key=lambda x: -x[1])[:8]), "shots past the body that still count %": round(100 * air[1] / max(1, air[0]), 1), "boil shots: seen, first box, with the 0.6 m rule": seen}
