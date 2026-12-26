# md remake buildings: can everybody walk the upper floors? For every footprint and door side the maps can make (and the real buildings of both modes) it checks on the real meshes:
#   head room on the stair, at its foot and top and on every floor; nothing in the way of a 0.54 m body on the route; no stair or opening in front of a door or window; layout draws unchanged.
#   blender -b --factory-startup -P bld_walk.py -- <kit folder> [quick]
import sys, itertools
a = sys.argv[sys.argv.index("--") + 1:]; D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"
exec(compile(open(D + "buildings/bld_layout.py", encoding="utf-8").read(), "lay", "exec")); C = _g; from mathutils import Vector; from mathutils.bvhtree import BVHTree
C["SHIPPED"] = D + "../../Assets/_BattleLife/Art/Models/Environment"; X0, X1, R = -2.6, 2.0, 3.5; bad = []; low = 9.; wmin = 9.; none = []; tested = 0; door_free = 9.
B = [(c, s, d, "zombies " + k) for k, (c, s, d) in C["ZB"].items()] + [(c, s, d, "battle %d" % i) for i, (c, s, d) in enumerate(C["battle"]())]
B += [((0, 0, 0), (x, h, z), d, "size %dx%d door %d" % (x, z, d)) for x in range(6, 17, 2) for z in range(6, 17, 2) for h in (10,) for d in range(4)] if len(a) < 2 else []
for c, s, d, name in B:
    it, (sx, h, sz) = layout(c, s, d, props=False, ivy=False); n = round(h / 3.5); st = stairs(sx, sz, n, d); nm = [(k, y) for k, p, y in it if k.startswith("Wall")]; base = [(k.replace("SM_Env_", ""), y) for k, p, y in modular(c, s, d)[0]]
    if [y for _, y in nm] != [y for _, y in base] or any(q != b and "Damaged" not in b[0] for q, b in zip(nm, base)): bad.append(name + ": wall draws changed")
    if n < 2: continue
    if not st: none.append("%dx%d" % (sx, sz)); continue
    S = C["Soup"](); tested += 1
    for k, p, y in it: C["put"](S, "SM_Env_" + k, np.array(p, float) - np.array(c, float), y, a[0], 0)
    S.done(); V = S.T.reshape(-1, 3); T = BVHTree.FromPolygons([tuple(p) for p in V], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(S.T))]); yaw, (ox, oz), hole = st; t = math.radians(yaw); dx, dz = math.cos(t), -math.sin(t)
    W = lambda u, v, y: Vector((-(ox + dx * u - dz * v), -(oz + dz * u + dx * v), y))                       # u along the climb, v across, y height -> Blender
    for f in range(n - 1):
        for u in np.arange(X0 - .9, X1 + .95, .1):                                                 # up the lane, 0.9 m before and behind
            g = 3.5 * f + .05 + min(R, max(0, (u - X0) / (X1 - X0) * R))
            for v in (-.54, 0, .54):
                hit = T.ray_cast(W(u, v, g + .25), Vector((0, 0, 1)), 9)[0]; q = 9 if hit is None else hit.z - g; low = min(low, q)
                if q < 2.7: bad.append("%s: %.2f m head room at u %.1f v %.1f floor %d" % (name, q, u, v, f))
            for z in (.45, 1.2, 2.0):                                                             # width
                w = sum(min(9, (T.ray_cast(W(u, 0, g + z), (W(u, s_, 0) - W(u, 0, 0)).normalized(), 3)[3] or 3)) for s_ in (-1, 1)); wmin = min(wmin, w)
                if w < 1.6: bad.append("%s: only %.2f m wide at u %.1f" % (name, w, u))
    for k, p, y in it:                                                                            # doors and windows: 1.3 m behind a window and 1.8 m behind a door stay free of stair and opening
        if not k.startswith(("WallDoor", "WallWindow")): continue
        r = math.radians(y); nin = (-math.sin(r), -math.cos(r)); al = (math.cos(r), -math.sin(r)); q = np.array(p, float) - np.array(c, float); hw = .75 if "Door" in k else .8 if "4m" in k else .5
        for e in np.linspace(-hw, hw, 5):
            for dist in (.45, 1.0, 1.3) + ((1.8,) if "Door" in k else ()):
                wx, wz = q[0] + al[0] * e + nin[0] * dist, q[2] + al[1] * e + nin[1] * dist; u = (wx - ox) * dx + (wz - oz) * dz; v = -(wx - ox) * dz + (wz - oz) * dx
                if X0 - .06 < u < X1 and abs(v) < 1.0: door_free = min(door_free, dist); bad.append("%s: stair %.1f m behind %s" % (name, dist, k))
print("WALK %d buildings with upper floors, lowest head room %.2f m, narrowest stair %.2f m, too small for a stair: %s" % (tested, low, wmin, sorted(set(none))))
for b in sorted(set(bad))[:20]: print("WALK BAD", b)
print("WALK", "FAIL %d" % len(bad) if bad else "PASS"); sys.exit(1 if bad else 0)
