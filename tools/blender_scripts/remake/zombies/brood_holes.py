# md: holes in the skin, on moments of every Brood clip. Rays from all sides, back faces invisible as in the game. 3 = sees right through a surface that should be there, 2 = sees more than 3.5 cm into him before a front face. args: <blend> [LOD 0-2] [pixel m] [clips,comma] [moments per clip]
import bpy, math, os, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"; bpy.ops.wm.open_mainfile(filepath=SCRIPT_ARGS[0])
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "brood_parts.py", "brood_rig.py", "brood_motion.py", "brood_clips.py"): exec(open(R_ + f_, encoding="utf-8").read())
LOD = int(SCRIPT_ARGS[1]) if len(SCRIPT_ARGS) > 1 else 0; PX = float(SCRIPT_ARGS[2]) if len(SCRIPT_ARGS) > 2 else .02; SEL = SCRIPT_ARGS[3].split(",") if len(SCRIPT_ARGS) > 3 and SCRIPT_ARGS[3] != "all" else list(CLIPS); NM = int(SCRIPT_ARGS[4]) if len(SCRIPT_ARGS) > 4 else 4
m = bpy.data.objects["SK_Zombie_Brood_LOD%d" % LOD]; P = arr(m.data, "vertices", "co", 3).astype(float); P4 = np.c_[P, np.ones(len(P))]; gn = [g.name for g in m.vertex_groups]; W = np.zeros((len(P), len(gn)))
for v in m.data.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
own = np.array(gn)[W.argmax(1)]; m.data.calc_loop_triangles(); T3 = np.array([t.vertices[:] for t in m.data.loop_triangles])
def skin(D): o = np.zeros((len(P), 3)); [np.add(o, W[:, i:i + 1] * (P4 @ (D[n] @ IRS[n]).T)[:, :3], out=o) for i, n in enumerate(gn) if W[:, i].any()]; return o
pc = {o.name[3:]: BVHTree.FromPolygons(arr(o.data, "vertices", "co", 3).tolist(), [p.vertices[:] for p in o.data.polygons]) for o in bpy.data.objects if o.name[:3] == "ZB_"}; pn = [min(pc, key=lambda n: pc[n].find_nearest(Vector(c.tolist()))[3]) for c in P[T3].mean(1)]
VIEWS = [(a, 5) for a in (0, 45, 90, 135, 180, 225, 270, 315)] + [(30, 45), (210, 45), (20, -30)]
def test(v):
    bv = BVHTree.FromPolygons(v.tolist(), T3.tolist()); c = (v.min(0) + v.max(0)) / 2; n3 = n2 = na = 0; wh = {}; big = (0, 0, 0)
    for az, el in VIEWS:
        a, b = math.radians(az), math.radians(el); d = np.array((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); s = np.array((math.cos(a), math.sin(a), 0)); u = np.cross(d, s); p, q = (v - c) @ s, (v - c) @ u; D_ = Vector((-d).tolist()); k3 = k2 = 0
        for y in np.arange(q.min(), q.max(), PX):
            for x in np.arange(p.min(), p.max(), PX):
                o = Vector((c + s * x + u * y + d * 4).tolist()); h = bv.ray_cast(o, D_)
                if h[0] is None: continue
                na += 1
                if h[1].dot(D_) < 0: continue
                z, first, hit = h[3], h[2], 3
                while True:
                    h2 = bv.ray_cast(o + D_ * (z + 1e-4), D_)
                    if h2[0] is None: break
                    z += h2[3] + 1e-4
                    if h2[1].dot(D_) < 0: hit = 2 if z - h[3] > .035 else 1; break
                if hit > 1: wh[(pn[first], hit)] = wh.get((pn[first], hit), 0) + 1; k3 += hit == 3; k2 += hit == 2
        n3 += k3; n2 += k2; big = max(big, (k3 + k2, az, el))
    return round(1000 * n3 / na, 2), round(1000 * n2 / na, 2), big, sorted(wh.items(), key=lambda i: -i[1])[:4]
result = {}; b = test(P); print("HOLES rest", b, flush=True); result["rest"] = b[:2]
for n in SEL:
    DS = build(n)[2]; N = len(DS) - 1; r = []
    for f in (sorted({round(N * (i + .5) / NM) for i in range(NM)})): t = test(skin(DS[f])); r.append((f, *t))
    w = max(r, key=lambda x: x[1] + x[2]); print("HOLES", n, [x[:3] for x in r], "worst", w, flush=True); result[n] = w[:3]
