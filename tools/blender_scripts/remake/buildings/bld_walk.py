# md remake buildings: can everybody walk the upper floors? For every footprint and door side the maps can make (and the real buildings of both modes) it checks on the real meshes:
#   head room on the stair, at its foot and top and on every floor; nothing in the way of a 0.54 m body on the route; no stair or opening in front of a door or window; layout draws unchanged.
#   blender -b --factory-startup -P bld_walk.py -- <kit folder> [quick | 8x8]
import sys, itertools
a = ARG = sys.argv[sys.argv.index("--") + 1:]; D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"
exec(compile(open(D + "buildings/bld_layout.py", encoding="utf-8").read(), "lay", "exec")); C = _g; from mathutils import Vector; from mathutils.bvhtree import BVHTree
C["SHIPPED"] = D + "../../Assets/_BattleLife/Art/Models/Environment"; X0, X1, R = -2.6, 2.0, 3.5; bad = []; low = 9.; wmin = 9.; none = []; tested = 0; door_free = 9.
B = [(c, s, d, "zombies " + k) for k, (c, s, d) in C["ZB"].items()] + [(c, s, d, "battle %d" % i) for i, (c, s, d) in enumerate(C["battle"]())]
B += [((0, 0, 0), (x, h, z), d, "size %dx%d door %d" % (x, z, d)) for x in range(6, 17, 2) for z in range(6, 17, 2) for h in (10,) for d in range(4)] if len(a) < 2 else []
if len(a) > 1 and "x" in a[1]: q = [int(v) for v in a[1].split("x")]; B = [((0, 0, 0), (q[0], h, q[1]), d, "size %dx%d h %d door %d" % (*q, h, d)) for h in (7, 10) for d in range(4)]          # one footprint only, for example 8x8
for c, s, d, name in B:
    it, (sx, h, sz) = layout(c, s, d, props=False, ivy=False, room=False); n = round(h / 3.5); st = stairs(sx, sz, n, d); nm = [(k, y) for k, p, y in it if k.startswith("Wall")]; base = [(k.replace("SM_Env_", ""), y) for k, p, y in modular(c, s, d)[0]]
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
exec(compile(open(D + "remake/buildings/bld_nav.py", encoding="utf-8").read(), "nav", "exec")); worst = {}; cnt = 0                    # the same buildings again, on the box colliders: bodies of .36 m and .5 m radius
for c, s, d, name in B:
    it, (sx, h, sz) = layout((0, 0, 0) if "size" in name else c, s, d); it = [(k, np.array(p, float) - (0 if "size" in name else np.array(c, float)), y) for k, p, y in it]; n = round(h / 3.5); has = stairs(sx, sz, n, d) is not None; bx = boxes(it, C["SHIPPED"] + "/EnvColliders.json", a[0] + "/BldColliders.json"); dr = next((p, y) for k, p, y in it if k.startswith("WallDoor")); t = math.radians(dr[1]); st = dr[0] + np.array((math.sin(t), 0, math.cos(t))) * 1.3; cnt += 1
    for r in (.36, .5):
        N = nav(bx, (-sx / 2 - 2, -sz / 2 - 2), (sx / 2 + 2, sz / 2 + 2), st, r); fl = floors(N, [.05 + 3.5 * q for q in range(n if has else 1)], (-sx / 2, -sz / 2, sx / 2, sz / 2)); m = min(q[0] for q in fl)
        if m < worst.get(r, (9,))[0]: worst[r] = (m, name)
        if m < .97 or min(q[1] for q in fl) < 3 or not N["start"]: bad.append("%s: colliders, body %.2f m: floors reached %s start %d" % (name, r, fl, N["start"]))
for k in OUTPOST:                                                                                # the ready-made outposts, from their own collider list
    it, (sx, h, sz) = outpost(k); dr = next((p, y) for q, p, y in it if q.startswith("WallDoor")); t = math.radians(dr[1]); bx = boxes([("Outpost_" + k, np.zeros(3), 0)], C["SHIPPED"] + "/EnvColliders.json", a[0] + "/BldColliders.json")
    for r in (.36, .5):
        N = nav(bx, (-sx / 2 - 2, -sz / 2 - 2), (sx / 2 + 2, sz / 2 + 2), dr[0] + np.array((math.sin(t), 0, math.cos(t))) * 1.3, r); fl = floors(N, [.05 + 3.5 * q for q in range(round(h / 3.5))], (-sx / 2, -sz / 2, sx / 2, sz / 2)); print("WALK Outpost", k, r, fl)
        if min(q[0] for q in fl) < .97: bad.append("Outpost %s: body %.2f m: %s" % (k, r, fl))
for k, st, y, b in (("WatchTower", (4.1, 0, 3.2), 6.0, (-2.2, -2.2, 2.2, 2.2)), ("Platform_Ramp", (0, 0, -13.9), 4.3, (-5, -4, 5, 4))):
    bx = boxes([(k, np.zeros(3), 0)], C["SHIPPED"] + "/EnvColliders.json", a[0] + "/BldColliders.json"); fl = [floors(nav(bx, (-7, -15), (7, 6), st, r), [y], b)[0] for r in (.36, .5)]; print("WALK", k, "share and m2 reached on top:", fl)
    if fl[0][0] < .97: bad.append("%s: top not reached %s" % (k, fl))
print("WALK colliders: %d buildings, smallest reached share of the free floor per body radius: %s" % (cnt, worst))
for b in sorted(set(bad))[:20]: print("WALK BAD", b)
print("WALK", "FAIL %d" % len(bad) if bad else "PASS"); sys.exit(1 if bad else 0)
