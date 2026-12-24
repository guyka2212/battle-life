# md remake: how deep does the rifle cut into the soldier? args: <review .blend> [frame step] [clip filter] [anims fbx instead of the blend's own actions]
# gun vertices tested against the skinned LOD0 (signed ray crossings, so overlapping parts are fine); hands are left out, they are meant to touch
import bpy, os, math, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=SCRIPT_ARGS[0]); STEP = int(SCRIPT_ARGS[1]) if len(SCRIPT_ARGS) > 1 else 4; FL_ = SCRIPT_ARGS[2] if len(SCRIPT_ARGS) > 2 else "A_"; sc = bpy.context.scene; rig = bpy.data.objects["SK_Player_Soldier_Rig"]; lod = bpy.data.objects["SK_Player_Soldier_LOD0"]
if len(SCRIPT_ARGS) > 3:
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    bpy.ops.import_scene.fbx(filepath=SCRIPT_ARGS[3])
g = bpy.data.objects["SM_Wpn_AssaultRifle"]; g.parent = bpy.data.objects["Socket_Weapon_R_Rifle"]; g.matrix_parent_inverse = Matrix.Identity(4); g.matrix_basis = Matrix.Identity(4); GO = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("SM_Wpn_AssaultRifle")]
if "Pistol" in FL_:                                                    # both pistols on their own sockets
    GO = []
    for n, k in (("PistolR", "R"), ("PistolL", "L")): q = bpy.data.objects[n]; q.parent = bpy.data.objects["Socket_Weapon_%s_Pistol" % k]; q.matrix_parent_inverse = Matrix.Identity(4); q.matrix_basis = Matrix.Identity(4); GO += [q] + [c for c in q.children if c.type == 'MESH']
me = lod.data; me.calc_loop_triangles(); gn = {v.index: v.name for v in lod.vertex_groups}
dom = [gn[max(v.groups, key=lambda x: x.weight).group] if v.groups else "" for v in me.vertices]; T = [tuple(t.vertices) for t in me.loop_triangles]; own = [dom[t[0]] for t in T]; P = [(o, [v.co.copy() for v in list(o.data.vertices)[::4]]) for o in GO]; D = [Vector((.31, .8, .52)).normalized(), Vector((-.62, .2, .76)).normalized(), Vector((.1, -.9, .42)).normalized()]; result = {}
def inside(B, p):
    n = 0
    for d in D:
        o, c = p.copy(), 0
        for _ in range(40):
            h = B.ray_cast(o, d)
            if h[0] is None: break
            c += 1 if h[1].dot(d) > 0 else -1; o = h[0] + d * 1e-5
        n += c > 0
    return n >= 2
for a in sorted(bpy.data.actions, key=lambda a: a.name):
    nm = a.name.split("|")[-1]
    if FL_ not in nm: continue
    rig.animation_data_create(); rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; w = {}
    for f in range(int(a.frame_range[0]), int(a.frame_range[1]) + 1, STEP * (8 if "Idle" in nm else 1)):
        sc.frame_set(f)
        if len(SCRIPT_ARGS) > 3: rig.pose.bones["Chest"].rotation_quaternion = (1, 0, 0, 0); bpy.context.view_layer.update()
        e = lod.evaluated_get(bpy.context.evaluated_depsgraph_get()); M = e.matrix_world; B = BVHTree.FromPolygons([M @ v.co for v in e.data.vertices], T)
        for o, V in P:
            for v in V:
                p = o.matrix_world @ v
                if inside(B, p):
                    n = B.find_nearest(p); k = own[n[2]]
                    if "Hand" in k or (p - n[0]).dot(n[1]) > 0: continue
                    w[k] = max(w.get(k, (0, 0)), (round(n[3] * 1000), f))
    result[nm] = {k: v for k, v in sorted(w.items(), key=lambda x: -x[1][0]) if v[0] > 2}
