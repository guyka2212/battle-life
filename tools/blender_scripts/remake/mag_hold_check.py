# md remake: is the magazine really held in a first-person reload? Smallest signed gap (mm) of every left-hand segment to the _Mag node while it follows Prop_Mag.
#   args: <SK_FP_Arms_v2.blend> <anims fbx> <clip> <gun fbx> [<gun fbx> ...]
import bpy, math, numpy as np
from mathutils import *
from mathutils.bvhtree import BVHTree
RD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; bpy.ops.wm.open_mainfile(filepath=SCRIPT_ARGS[0]); result = {}; rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); body_ = next(o for o in bpy.data.objects if o.type == 'MESH'); old = set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=SCRIPT_ARGS[1]); r2 = next(o for o in bpy.data.objects if o.type == 'ARMATURE' and o not in old); exec(open(RD + "fp_hold.py", encoding="utf-8").read()); sc = bpy.context.scene; a = next(x for x in bpy.data.actions if x.name.endswith("|" + SCRIPT_ARGS[2])); r2.animation_data.action = a; r2.animation_data.action_slot = a.slots[0]; n = int(round(a.frame_range[1])); f0 = int(a.frame_range[0])
RM = np.linalg.inv(np.array([(r2.matrix_world @ r2.data.bones[b].matrix_local).normalized() for b in SB])); FR = {}
for f in range(f0, n + 1, 3):
    sc.frame_set(f); P = {b.name: (r2.matrix_world @ b.matrix).normalized() for b in r2.pose.bones}; Gi = (P["RightHand"] @ GRIP_R.inverted()).inverted(); T = np.einsum('bij,bjk->bik', np.array([Gi @ P[b] for b in SB]), RM); FR[f] = (np.einsum('vb,bij,vj->vi', SW, T, SCO)[:, :3], Gi @ P["Prop_Mag"])
M0 = FR[f0][1]
for g in SCRIPT_ARGS[3:]:
    s = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=g); bpy.context.view_layer.update(); m = next(o for o in bpy.data.objects if o not in s and o.name.split(".")[0].endswith("_Mag")); m.data.calc_loop_triangles(); V0 = [m.matrix_world @ v.co for v in m.data.vertices]; bv = BVHTree.FromPolygons(V0, [t.vertices[:] for t in m.data.loop_triangles]); out = {}; pv = m.matrix_world.translation.copy()
    for f, (V, Mm) in FR.items():
        D = (Mm @ M0.inverted()); mv = (D @ pv - pv).length
        if mv < .001: continue
        Di = D.inverted(); d = {}
        for i, b in enumerate(SB):
            best = 99.
            for p in V[DOM == i]:
                p = Di @ Vector(p); q, nn, _, l = bv.find_nearest(p); l = -l if (p - q).dot(nn) < 0 else l; best = min(best, l)
            d[b[4:]] = round(best * 1000)
        out[f] = {"moved mm": round(mv * 1000), "hand": d["Hand"], "fingers": [min(d[k + s] for s in SEG) for k in HF], "thumb": min(d["Thumb" + s] for s in SEG)}
    result["/".join(g.replace("\\", "/").split("/")[-2:])] = out
