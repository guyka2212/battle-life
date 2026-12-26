# md remake: looks at the exported mesh (back faces invisible, as in the game) from all sides and in the walk poses and counts pixels where one sees INTO him or through him. args: <staging> [name=SK_Zombie_Tank] [pixel m=.006] [out png of the worst views]
import bpy, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ST = SCRIPT_ARGS[0]; NM_ = SCRIPT_ARGS[1] if len(SCRIPT_ARGS) > 1 else "SK_Zombie_Tank"; PX = float(SCRIPT_ARGS[2]) if len(SCRIPT_ARGS) > 2 else .006; OUT = SCRIPT_ARGS[3] if len(SCRIPT_ARGS) > 3 else ""; sc = bpy.context.scene
bpy.ops.import_scene.fbx(filepath=ST + "/" + NM_ + "_Anims.fbx"); act = next(a for a in bpy.data.actions if "Walk" in a.name); act.use_fake_user = True; [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects)]
bpy.ops.import_scene.fbx(filepath=ST + "/" + NM_ + ".fbx", use_anim=False); ob = list(bpy.data.objects); rig = next(o for o in ob if o.type == 'ARMATURE'); mesh = next(o for o in ob if o.type == 'MESH' and "LOD0" in o.name); rig.animation_data_create(); f0, f1 = act.frame_range; rows = []; tiles = []
for ps in (None, 0, .17, .33, .5, .67, .83):
    if ps is not None: rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]; x = f0 + (f1 - f0) * ps; sc.frame_set(int(x), subframe=x % 1)
    e = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); M = np.array(mesh.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); e.to_mesh_clear(); bv = BVHTree.FromPolygons(v.tolist(), t.tolist()); c = (v.min(0) + v.max(0)) / 2
    for az, el in [(a, 5) for a in range(0, 360, 45)] + [(a, -35) for a in range(20, 380, 90)] + [(30, 50), (210, 50)]:
        a, b = math.radians(az), math.radians(el); d = np.array((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); s = np.array((math.cos(a), math.sin(a), 0)); u = np.cross(d, s); p, q = (v - c) @ s, (v - c) @ u; X, Y = np.arange(p.min(), p.max(), PX), np.arange(q.min(), q.max(), PX)[::-1]; I = np.zeros((len(Y), len(X)), np.uint8); D_ = Vector((-d).tolist())
        for j, y in enumerate(Y):
            for i, x in enumerate(X):
                o = Vector((c + s * x + u * y + d * 2).tolist()); h = bv.ray_cast(o, D_)
                if h[0] is None: continue
                if h[1].dot(D_) < 0: I[j, i] = 1; continue
                z = h[3]; hit = 3                                                # first thing on the ray is a back face: how deep is it before a front face covers it?
                while True:
                    h2 = bv.ray_cast(o + D_ * (z + 1e-4), D_)
                    if h2[0] is None: hit = 3; break
                    z += h2[3] + 1e-4
                    if h2[1].dot(D_) < 0: hit = 2 if z - h[3] > .035 else 1; break
                I[j, i] = hit
        rows.append((int((I == 3).sum()), int((I == 2).sum()), int((I > 0).sum()), "rest" if ps is None else ps, az, el)); tiles.append(I)
tot = sum(r[2] for r in rows); result = dict(see_through_permille=round(1000 * sum(r[0] for r in rows) / tot, 2), see_inside_permille=round(1000 * sum(r[1] for r in rows) / tot, 2), worst_through=sorted(rows, reverse=True)[:6], worst_inside=sorted(rows, key=lambda r: -r[1])[:6])
if OUT:
    k = sorted(range(len(rows)), key=lambda i: -rows[i][0] - rows[i][1])[:8]; H = max(tiles[i].shape[0] for i in k); im = np.concatenate([np.pad(tiles[i], ((0, H - tiles[i].shape[0]), (0, 6))) for i in k], 1)[::-1]; C = np.array([(.25, .27, .3, 1), (.7, .7, .7, 1), (1, .7, 0, 1), (1, 0, 0, 1)], np.float32)[im]; I = bpy.data.images.new("h", C.shape[1], C.shape[0]); I.pixels.foreach_set(C.ravel()); I.filepath_raw = OUT; I.file_format = 'PNG'; I.save()
