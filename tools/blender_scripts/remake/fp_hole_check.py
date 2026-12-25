# md remake: are there holes in the trimmed first-person arms? The full arms and the trimmed ones are posed by the same clip and seen from the game's hip camera with back faces culled; every ray that meets the full arms must meet the trimmed ones at the same depth.
#   args: <SK_FP_Arms_v2_full.blend> <folder with SK_FP_Arms.fbx + _Anims.fbx> <clip,clip,...> [step=4] [fov,fov=78,100] [HipNudge x,y,z=0,0,0]
import bpy, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
FB, D, CL = SCRIPT_ARGS[:3]; ST = int(SCRIPT_ARGS[3]) if len(SCRIPT_ARGS) > 3 else 4; FV = [float(q) for q in (SCRIPT_ARGS[4] if len(SCRIPT_ARGS) > 4 else "78,100").split(",")]; result = {}; NU = [float(q) for q in (SCRIPT_ARGS[5] if len(SCRIPT_ARGS) > 5 else "0,0,0").split(",")]; EYE = Vector((-NU[0], NU[2], -NU[1]))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def imp(p): old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p); return [o for o in bpy.data.objects if o not in old]
def data(o):
    me = o.data; me.calc_loop_triangles(); M = np.array(o.matrix_world); co = np.array([v.co[:] for v in me.vertices]); g = {q.index: q.name for q in o.vertex_groups}; Wt = np.zeros((len(co), len(NM)), np.float32)
    for v in me.vertices:
        for q in v.groups:
            if g[q.group] in NM: Wt[v.index, NM.index(g[q.group])] = q.weight
    return np.c_[co @ M[:3, :3].T + M[:3, 3], np.ones(len(co))], np.array([t.vertices[:] for t in me.loop_triangles]).tolist(), Wt / np.maximum(Wt.sum(1, keepdims=True), 1e-6)
A = imp(D + "/SK_FP_Arms_Anims.fbx"); rig = next(o for o in A if o.type == 'ARMATURE'); NM = [b.name for b in rig.data.bones]; REST = {b.name: (rig.matrix_world @ b.matrix_local).inverted() for b in rig.data.bones}
B = imp(D + "/SK_FP_Arms.fbx")
with bpy.data.libraries.load(FB) as (s, t): t.objects = list(s.objects)
for o in t.objects:
    if o and o.name not in sc.collection.objects: sc.collection.objects.link(o)
bpy.context.view_layer.update(); TR = data(next(o for o in B if o.type == 'MESH')); FU = data(max((o for o in t.objects if o and o.type == 'MESH'), key=lambda o: len(o.data.vertices)))
key = lambda V: set(map(tuple, np.round(V[:, :3] * 2000).astype(int).tolist())); kf = key(FU[0]); q = key(TR[0]); result["trimmed points found in the full arms"] = round(sum(any((a + i, b + j, c + k) in kf for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)) for a, b, c in q) / len(q), 4); result["triangles"] = [len(TR[1]), len(FU[1])]
def first(bv, r):
    o = EYE.copy(); d = 0.
    for _ in range(12):
        h = bv.ray_cast(o, r)
        if h[0] is None: return None
        d += h[3]
        if h[1].dot(r) < 0 and d > .01: return d
        o = h[0] + r * 1e-5; d += 1e-5
for nm in CL.split(","):
    a = next(x for x in bpy.data.actions if x.name.endswith("|" + nm)); rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; f0, f1 = [int(round(v)) for v in a.frame_range]; hit = bad = 0; worst = (0, 0)
    for f in range(f0, f1 + 1, ST):
        sc.frame_set(f); P = np.array([np.array(rig.matrix_world @ rig.pose.bones[n].matrix @ REST[n]) for n in NM])[:, :3]; bv = [BVHTree.FromPolygons(np.einsum('vb,bij,vj->vi', w, P, c).tolist(), T) for c, T, w in (FU, TR)]
        for fv in FV:
            h = math.tan(math.radians(fv / 2)); k = 0
            for i in range(160):
                for j in range(90):
                    r = Vector(((i + .5) / 80 - 1, 0, (j + .5) / 45 - 1)); r = Vector((r.x * h * 16 / 9, -1, r.z * h)).normalized(); x = first(bv[0], r)
                    if x is not None:
                        hit += 1; y = first(bv[1], r)
                        if y is None or abs(y - x) > .0015: bad += 1; k += 1
            worst = max(worst, (k, f))
    result[nm] = dict(rays_on_arms=hit, holes=bad, worst_frame=worst)
