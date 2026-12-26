# md remake: WHERE are the holes? Like tank_hole_check.py, for any clip, frame and LOD, with more low views; lists the spots on the body (rest position) where one sees into or through him.
# args: <staging> <SK_Zombie_Tank> <LOD 0-2> <clip:frame+frame+...,clip:... | rest> [pixel m=.006] [out png of the worst views] ; a clip without frames = 7 frames spread over it
import bpy, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ST, NM_, LOD, WHAT = SCRIPT_ARGS[:4]; PX = float(SCRIPT_ARGS[4]) if len(SCRIPT_ARGS) > 4 else .006; OUT = SCRIPT_ARGS[5] if len(SCRIPT_ARGS) > 5 else ""; sc = bpy.context.scene
bpy.ops.import_scene.fbx(filepath=ST + "/" + NM_ + "_Anims.fbx"); ACT = {a.name.split("|")[-1].split("_")[-1].split(".")[0]: a for a in bpy.data.actions}; [setattr(a, "use_fake_user", True) for a in ACT.values()]; [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects)]
bpy.ops.import_scene.fbx(filepath=ST + "/" + NM_ + ".fbx", use_anim=False); ob = list(bpy.data.objects); rig = next(o for o in ob if o.type == 'ARMATURE'); mesh = next(o for o in ob if o.type == 'MESH' and "LOD" + LOD in o.name); rig.animation_data_create(); JOBS = [("rest", 0)]
for w in WHAT.split(","):
    if w == "rest": continue
    n, _, fr = w.partition(":"); f0, f1 = ACT[n].frame_range; JOBS += [(n, int(f)) for f in fr.split("+")] if fr else [(n, round((f1 - f0) * k / 6)) for k in range(7)]
def verts():
    e = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); M = np.array(mesh.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); e.to_mesh_clear(); return v, t.reshape(-1, 3)
R0, _ = verts(); spots = {}; rows, tiles = [], []
for n, f in JOBS:
    if n != "rest": a = ACT[n]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; sc.frame_set(int(a.frame_range[0]) + f)
    v, t = verts(); bv = BVHTree.FromPolygons(v.tolist(), t.tolist()); c = (v.min(0) + v.max(0)) / 2
    for az, el in [(a, 5) for a in range(0, 360, 45)] + [(a, -30) for a in range(0, 360, 45)] + [(a, 45) for a in range(20, 380, 90)]:
        a, b = math.radians(az), math.radians(el); d = np.array((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); s = np.array((math.cos(a), math.sin(a), 0)); u = np.cross(d, s); p, q = (v - c) @ s, (v - c) @ u; X, Y = np.arange(p.min(), p.max(), PX), np.arange(q.min(), q.max(), PX)[::-1]; I = np.zeros((len(Y), len(X)), np.uint8); D_ = Vector((-d).tolist())
        for j, y in enumerate(Y):
            for i, x in enumerate(X):
                o = Vector((c + s * x + u * y + d * 2.5).tolist()); h = bv.ray_cast(o, D_)
                if h[0] is None: continue
                if h[1].dot(D_) < 0: I[j, i] = 1; continue
                z = h[3]; hit = 3
                while True:
                    h2 = bv.ray_cast(o + D_ * (z + 1e-4), D_)
                    if h2[0] is None: break
                    z += h2[3] + 1e-4
                    if h2[1].dot(D_) < 0: hit = 2 if z - h[3] > .035 else 1; break
                I[j, i] = hit
                if hit > 1: g = R0[t[h[2]]].mean(0); k = tuple(np.round(g / .07).astype(int)); q_ = spots.setdefault(k, [0, 0, np.zeros(3), {}]); q_[hit - 2] += 1; q_[2] += g; w = "%s %d az%d el%d" % (n, f, az, el); q_[3][w] = q_[3].get(w, 0) + 1
        rows.append((int((I == 3).sum()), int((I == 2).sum()), int((I > 0).sum()), n, f, az, el)); tiles.append(I)
tot = sum(r[2] for r in rows); per = {}
for r in rows: x = per.setdefault(r[3], [0, 0, 0]); x[0] += r[0]; x[1] += r[1]; x[2] += r[2]
print("PER CLIP permille (through, inside)", {k: (round(1000 * x[0] / x[2], 2), round(1000 * x[1] / x[2], 2)) for k, x in per.items()})
for k, q in sorted(spots.items(), key=lambda x: -max(x[1][3].values()))[:16]: m = max(q[3], key=q[3].get); print("SPOT at", np.round(q[2] / (q[0] + q[1]), 2).tolist(), "inside px", q[0], "through px", q[1], "| worst", m, "= %.1f cm2" % (q[3][m] * PX * PX * 1e4), flush=True)
result = dict(see_through_permille=round(1000 * sum(r[0] for r in rows) / tot, 2), see_inside_permille=round(1000 * sum(r[1] for r in rows) / tot, 2), views=len(rows))
if OUT:
    k = sorted(range(len(rows)), key=lambda i: -rows[i][0] - rows[i][1])[:8]; H = max(tiles[i].shape[0] for i in k); im = np.concatenate([np.pad(tiles[i], ((0, H - tiles[i].shape[0]), (0, 6))) for i in k], 1)[::-1]; C = np.array([(.25, .27, .3, 1), (.7, .7, .7, 1), (1, .7, 0, 1), (1, 0, 0, 1)], np.float32)[im]; I = bpy.data.images.new("h", C.shape[1], C.shape[0]); I.pixels.foreach_set(C.ravel()); I.filepath_raw = OUT; I.file_format = 'PNG'; I.save(); print("TILES", [rows[i][3:] for i in k])
