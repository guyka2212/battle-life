# md remake: moves one node of a gun through a list of poses and reports how deep any point of it goes into each closed part of the other nodes, plus open edges of every node's parts.
#   args: <gun fbx> <job> [<job> ...]    job = node:turn:<axis x|y|z>:<from deg>:<to deg>:<steps>[:<slide axis><mm>]  or  node:slide:<dx,dy,dz mm>:<steps>      (gun space: barrel -Y, up +Z; turns about the node's pivot, right-handed)
import bpy, numpy as np, math
from mathutils import *
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=SCRIPT_ARGS[0]); bpy.context.view_layer.update(); OB = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; result = {"open edges": {}}
def tri(o):
    o.data.calc_loop_triangles(); return np.array([o.matrix_world @ v.co for v in o.data.vertices]), np.array([t.vertices[:] for t in o.data.loop_triangles])
def parts(o):
    V, T = tri(o); key = np.round(V * 2e5).astype(np.int64); _, w = np.unique(key, axis=0, return_inverse=True); w = w.ravel(); T = w[T]; U = np.zeros((w.max() + 1, 3)); U[w] = V; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; lab = np.arange(len(U)); out = []
    while True:
        m = lab[T].min(1); k = lab.copy(); [np.minimum.at(k, T[:, i], m) for i in range(3)]; k = k[k]
        if (k == lab).all(): break
        lab = k
    for c in np.unique(lab[T[:, 0]]):
        t = T[lab[T[:, 0]] == c]; e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); _, n = np.unique(e, axis=0, return_counts=True); p = U[np.unique(t)]; lo, hi = p.min(0), p.max(0); nm = o.name.replace("SM_Wpn_", "") + " x%d..%d y%d..%d z%d..%d" % tuple(round(q * 1000) for q in (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
        if (n == 1).any(): result["open edges"][nm] = int((n == 1).sum())
        out.append((nm, BVHTree.FromPolygons(U.tolist(), t.tolist()), lo, hi))
    return out
PT = {n: parts(o) for n, o in OB.items()}; RAY = [Vector(r).normalized() for r in ((.13, .31, .94), (-.77, .21, -.6), (.3, -.9, .31))]
def depth(P, me):
    out = {}
    for n, L in PT.items():
        if n == me: continue
        for nm, bv, lo, hi in L:
            k = np.nonzero(((P > lo) & (P < hi)).all(1))[0]; d = 0; at = None
            for i in k:
                p = Vector(P[i]); votes = 0
                for r in RAY:
                    c = 0; o = p.copy()
                    while True:
                        h = bv.ray_cast(o, r)
                        if h[0] is None: break
                        c += 1; o = h[0] + r * 1e-6
                    votes += c % 2
                if votes >= 2:
                    q = bv.find_nearest(p)
                    if q[3] > d: d = q[3]; at = [round(x * 1000) for x in P[i]]
            if d > .0002: out[nm] = [round(d * 1000, 1), at]
    return out
for job in SCRIPT_ARGS[1:]:
    q = job.split(":"); o = OB[q[0]]; V, T = tri(o); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; P0 = np.concatenate([V] + [a * (i / 4) + b * (j / 4) + c * (1 - (i + j) / 4) for i in range(4) for j in range(4 - i)]); pv = np.array(o.matrix_world.translation); W_ = {}
    if q[1] == "turn": n = int(q[5]); W_ = {"%g deg" % t: (np.array(Matrix.Rotation(math.radians(t), 3, q[2].upper())), np.zeros(3)) for t in np.linspace(float(q[3]), float(q[4]), n + 1)}
    else: n = int(q[3]); s = np.array([float(x) for x in q[2].split(",")]) / 1000; W_ = {"%d %%" % round(100 * i / n): (np.eye(3), s * i / n) for i in range(n + 1)}
    r = {}
    for nm, (R_, s) in W_.items():
        d = depth((P0 - pv) @ R_.T + pv + s, q[0])
        if d: r[nm] = d
    result[job] = r or "free in all %d positions" % len(W_)
