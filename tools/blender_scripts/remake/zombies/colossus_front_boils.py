# md remake: the Colossus gets boils that can be seen from the front (qa 2026-12-29, number 8). DRAFT: writes new files only. args: <out folder>
#   Every new boil is a copy of one of his own (mesh, texture spot, glow), set on the chest left and right of the mask. Skeleton, clips, old hitboxes, textures and all old vertices stay as they are.
import bpy, bmesh, json, math, os, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D = "C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/draft_zombies/"; OUTD = SCRIPT_ARGS[0]; assert "Assets" not in OUTD and os.path.abspath(OUTD) != os.path.abspath(D); os.makedirs(OUTD, exist_ok=True); result = {}
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=D + "SK_Zombie_Colossus.fbx", use_anim=False); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); L = {o.name[-1]: o for o in bpy.data.objects if o.type == 'MESH'}
SRC = [((-.74, .22, 3.60), .13), ((-.68, .56, 3.50), .10), ((.10, .55, 2.40), .11), ((.52, .95, 3.02), .10)]                        # his own boils that glow best: centre, radius (colossus.py, BO)
# new boils: (x left, z up) seen from the front, radius, source, turn
NEW = {"right": [(-.70, 3.36, .165, 0, 20), (-.80, 3.60, .125, 1, 80), (-.65, 3.13, .115, 2, 140), (-.65, 3.61, .090, 0, 200), (-.78, 3.15, .085, 2, 30), (-.86, 3.42, .070, 1, 260), (-.89, 3.27, .065, 1, 120)],
       "left": [(.76, 3.28, .155, 2, 60), (.73, 3.55, .130, 0, 170), (.89, 3.47, .095, 1, 300), (.72, 3.05, .085, 0, 110), (.84, 3.68, .080, 2, 220), (.91, 3.33, .065, 1, 10), (.86, 3.08, .065, 1, 90)]}
def arr(o): M = np.array(o.matrix_world); v = np.array([x.co[:] for x in o.data.vertices]); return v @ M[:3, :3].T + M[:3, 3]
o0 = L["0"]; V = arr(o0); gn = [g.name for g in o0.vertex_groups]; dom = [gn[max(v.groups, key=lambda g: g.weight).group] for v in o0.data.vertices]; o0.data.calc_loop_triangles(); T = np.array([t.vertices[:] for t in o0.data.loop_triangles])
BODY = {"Chest", "Spine", "Shoulder_L", "Shoulder_R", "Pelvis", "Hip_L", "Hip_R", "FrontUpper_L", "FrontUpper_R"}; T0 = T; T = T[[all(dom[i] in BODY for i in t) for t in T0]]; TN = T0[[all(dom[i] in BODY | {"Neck"} for i in t) for t in T0]]; bs = BVHTree.FromPolygons(V.tolist(), TN.tolist()); bv = BVHTree.FromPolygons(V.tolist(), T.tolist())
result["bones"] = sorted({d for d in dom if not d.startswith(("Worm", "Hand", "Foot"))}); spots = []
for side, B in NEW.items():
    for x, z, r, k, a in B:
        hits = []; p = Vector((x, -3., z))
        h = bv.ray_cast(p, Vector((0, 1, 0)))
        if h[0] is None: print("CHK no body at", side, x, z); continue
        n = Vector((0, 0, 0)); c = h[0]                                                                                          # smooth direction: mean of the surface around
        for q in bv.find_nearest_range(c, .22): n += q[1]
        n.normalize(); near = min(T.ravel()[:0].tolist() or range(len(V)), key=lambda i: np.linalg.norm(V[i] - np.array(c)) + (0 if dom[i] in BODY else 9)); spots.append(dict(side=side, c=c, n=n, r=r, k=k, a=a, w={gn[g.group]: g.weight for g in o0.data.vertices[near].groups if g.weight > .01}))
        print("CHK", side, [round(t, 2) for t in c], "normal", [round(t, 2) for t in n], spots[-1]["w"])
GLW = bpy.data.images.load(D + "Textures/T_Zombie_Colossus_Emission.png"); GLW.scale(1024, 1024); GPX = np.empty(1024 * 1024 * 4, np.float32); GLW.pixels.foreach_get(GPX); GPX = GPX.reshape(1024, 1024, 4)[..., :3].max(2)
def patch(s, d, r0, uv):
    """one boil with its raw bed: no glowing bits of the neighbouring boils, only the piece connected to the boil itself"""
    def glows(t): q = [uv[l].uv for l in t.loops]; c = (q[0] + q[1] + q[2]) / 3; return max(GPX[int(x.y % 1 * 1023), int(x.x % 1 * 1023)] for x in [c] + [(c + k) / 2 for k in q]) > .08
    tr = [t for t in s.loop_triangles if all(d[i] < r0 * 2.1 for i in t.vertices) and (min(d[i] for i in t.vertices) < r0 * 1.22 or not glows(t))]; at = {}
    for t in tr: [at.setdefault(i, []).append(t) for i in t.vertices]
    todo = [min(at, key=lambda i: d[i])]; seen = set(todo)
    while todo: [(seen.add(j), todo.append(j)) for t in at[todo.pop()] for j in t.vertices if j not in seen]
    return [t for t in tr if t.vertices[0] in seen]
def skinw(p):
    """weights of the old skin at the point nearest to p"""
    q = bs.find_nearest(Vector(p)); a = [Vector(V[i]) for i in TN[q[2]]]; n = (a[1] - a[0]).cross(a[2] - a[0]); k = [max(0, (a[(i + 1) % 3] - q[0]).cross(a[(i + 2) % 3] - q[0]).dot(n)) for i in range(3)]; w = {}
    for i, x in zip(TN[q[2]], k):
        for g in o0.data.vertices[i].groups: w[gn[g.group]] = w.get(gn[g.group], 0) + x * g.weight
    return norm(w)
def norm(w): w = dict(sorted(w.items(), key=lambda x: -x[1])[:4]); z = sum(w.values()); return {g: x / z for g, x in w.items()}
def grow(o, src):
    """append the copies of src's boil patches to the mesh of o; src: LOD to copy from"""
    s = src.data; SV = arr(src); s.calc_loop_triangles(); uv = s.uv_layers.active.data; N = np.array([v.normal[:] for v in s.vertices]) @ np.array(src.matrix_world)[:3, :3].T; N /= np.linalg.norm(N, axis=1)[:, None]; vs, fs, us, ws = [], [], [], []
    for iq, q in enumerate(spots):
        c0, r0 = np.array(SRC[q["k"]][0]), SRC[q["k"]][1]; d = np.linalg.norm(SV - c0, axis=1); tr = patch(s, d, r0, uv); ids = sorted({i for t in tr for i in t.vertices}); n0 = Vector(N[[i for i in ids if d[i] < r0 * 1.3]].mean(0)).normalized(); f = q["r"] / r0
        Q = Matrix.Rotation(math.radians(q["a"]), 3, q["n"]) @ n0.rotation_difference(q["n"]).to_matrix(); P = (SV[ids] - c0) @ np.array(Q).T * f + np.array(q["c"]) + np.array(q["n"]) * q["r"] * .30; at = {i: len(vs) + j for j, i in enumerate(ids)}; vs += P.tolist(); ws += [norm(q["w"])] * len(ids)
        cnt = {}; [cnt.__setitem__(e, cnt.get(e, 0) + 1) for t in tr for e in map(tuple, map(sorted, zip(t.vertices[:], t.vertices[1:] + t.vertices[:1])))]; rim = {i for e, k in cnt.items() if k == 1 for i in e}
        for j, i in enumerate(ids):                                                                                              # his raw red bed lies on the skin, the rim of the patch goes under it
            if d[i] < r0 * 1.22: continue
            l_, n_, *_ = bs.find_nearest(Vector(P[j])); vs[at[i]] = (l_ + n_ * (-.035 if i in rim else .007 + .003 * iq))[:]; ws[at[i]] = skinw(P[j])                                                     # bed and rim follow the skin under them, the round part stays stiff
        for t in tr: fs.append([at[i] for i in t.vertices]); us += [uv[l].uv[:] for l in t.loops]
    me = bpy.data.meshes.new("b"); me.from_pydata((np.array(vs) @ np.linalg.inv(np.array(o.matrix_world))[:3, :3].T + np.linalg.inv(np.array(o.matrix_world))[:3, 3]).tolist(), [], fs); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", np.array(us, np.float32).ravel()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(o.data.materials[0]); 
    b = bpy.data.objects.new("b", me); bpy.context.scene.collection.objects.link(b); [b.vertex_groups.new(name=g.name) for g in o.vertex_groups]
    for i, w in enumerate(ws):
        for g, x in w.items(): b.vertex_groups[g].add([i], x, 'REPLACE')
    if o.name.endswith("LOD0"):                                                                                                 # big boils near the camera: one smooth subdivision, weights in between are mixed
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, smooth=1., use_grid_fill=True); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
        for v in me.vertices:
            w = norm({g.group: g.weight for g in v.groups}); [b.vertex_groups[g].remove([v.index]) for g in [g.group for g in v.groups]]; [b.vertex_groups[g].add([v.index], x, 'REPLACE') for g, x in w.items()]
    n = len(o.data.polygons); old = arr(o); bpy.ops.object.select_all(action='DESELECT'); b.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); assert np.abs(arr(o)[:len(old)] - old).max() < 1e-6; result[o.name] = [n, len(o.data.polygons)]
grow(L["2"], L["1"]); grow(L["1"], L["1"]); grow(L["0"], L["0"])
# ---- hitboxes: one slim upright capsule per side (fitted in colossus_front_check: a sphere also caught 2 to 7 % of the shots at the mask), only the names are new
HB = [dict(name="Boils front right", bone="FrontUpper_R", shape="capsule", start=[-.82, -.89, 3.15], end=[-.82, -.82, 3.61], radius=.23, damage=2.0), dict(name="Boils front left", bone="FrontUpper_L", shape="capsule", start=[.86, -.88, 3.05], end=[.87, -.78, 3.65], radius=.23, damage=2.0)]
J = json.load(open(D + "SK_Zombie_Colossus_Anims.json")); k = [h["name"] for h in J["hitboxes"]].index("Worms"); J["hitboxes"][k:k] = HB; J["lods"]["tris"] = [len(L[i].data.polygons) for i in "012"]; json.dump(J, open(OUTD + "/SK_Zombie_Colossus_Anims.json", "w"), indent=1); result["new hitboxes"] = HB
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); [o.select_set(True) for o in L.values()]; bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.fbx(filepath=OUTD + "/SK_Zombie_Colossus.fbx", use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False, mesh_smooth_type='OFF', add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL', use_mesh_modifiers=False, use_armature_deform_only=True, use_tspace=True, path_mode="STRIP", bake_anim=False)
