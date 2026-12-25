# md remake: works the sniper's bolt through its whole movement (turn 0..55 degrees up, then 0..60 mm back) and reports how deep any point of it goes into each closed part of the gun. args: <SM_Wpn_Sniper.fbx> [turn] [back mm]
import bpy, numpy as np, math
from mathutils import *
from mathutils.bvhtree import BVHTree
TURN = float(SCRIPT_ARGS[1]) if len(SCRIPT_ARGS) > 1 else 55; BACK = float(SCRIPT_ARGS[2]) / 1000 if len(SCRIPT_ARGS) > 2 else .060
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=SCRIPT_ARGS[0]); ob = {o.name: o for o in bpy.data.objects}; inv = Matrix.Rotation(-math.pi / 2, 4, 'X') if 0 else Matrix.Identity(4)
def tri(o):
    o.data.calc_loop_triangles(); return np.array([o.matrix_world @ v.co for v in o.data.vertices]), np.array([t.vertices[:] for t in o.data.loop_triangles])
V, T = tri(ob["SM_Wpn_Sniper"]); key = np.round(V * 2e5).astype(np.int64); _, w = np.unique(key, axis=0, return_inverse=True); w = w.ravel(); T = w[T]; U = np.zeros((w.max() + 1, 3)); U[w] = V; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
lab = np.arange(len(U))
while True:
    m = lab[T].min(1); k = lab.copy(); [np.minimum.at(k, T[:, i], m) for i in range(3)]; k = k[k]
    if (k == lab).all(): break
    lab = k
result = {"parts": {}}; PT = []
for c in np.unique(lab[T[:, 0]]):
    t = T[lab[T[:, 0]] == c]; e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); _, n = np.unique(e, axis=0, return_counts=True); p = U[np.unique(t)]; lo, hi = p.min(0) * 1000, p.max(0) * 1000
    nm = "x%d..%d y%d..%d z%d..%d" % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]); PT.append((nm, BVHTree.FromPolygons(U.tolist(), t.tolist()), lo / 1000, hi / 1000))
    if (n == 1).any() or len(t) > 300: result["parts"][nm] = [len(t), "open edges %d" % (n == 1).sum(), "over-shared %d" % (n > 2).sum()]
BV, BT = tri(ob["SM_Wpn_Sniper_Bolt"]); a, b, c = BV[BT[:, 0]], BV[BT[:, 1]], BV[BT[:, 2]]; S_ = [BV]
for i in range(5):
    for j in range(5 - i): S_.append(a * (i / 5) + b * (j / 5) + c * (1 - (i + j) / 5))
S_ = np.concatenate(S_); PV = np.array(ob["SM_Wpn_Sniper_Bolt"].matrix_world.translation)
def depth(P):
    out = {}
    for nm, bv, lo, hi in PT:
        k = np.nonzero(((P > lo) & (P < hi)).all(1))[0]; d = 0; at = None
        for i in k:
            p = Vector(P[i]); votes = 0
            for r in (Vector((.13, .31, .94)), Vector((-.77, .21, -.6)), Vector((.3, -.9, .31))):
                n = 0; o = p.copy(); r = r.normalized()
                while True:
                    h = bv.ray_cast(o, r)
                    if h[0] is None: break
                    n += 1; o = h[0] + r * 1e-6
                votes += n % 2
            if votes >= 2:
                q = bv.find_nearest(p)
                if q[3] > d: d = q[3]; at = [round(x * 1000) for x in P[i]]
        if d > .0002: out[nm] = [round(d * 1000, 1), at]
    return out
W_ = {}
for f in range(0, 12): W_["turn %d" % round(TURN * f / 11)] = (TURN * f / 11, 0)
for f in range(1, 16): W_["back %d" % round(BACK * 1000 * f / 15)] = (TURN, BACK * f / 15)
for n, (t, bk) in W_.items():
    a = math.radians(-t); R_ = np.array(Matrix.Rotation(a, 3, 'Y')); P = (S_ - PV) @ R_.T + PV + np.array((0, bk, 0)); d = depth(P)
    if d: result[n] = d
result["samples on the bolt"] = len(S_)
