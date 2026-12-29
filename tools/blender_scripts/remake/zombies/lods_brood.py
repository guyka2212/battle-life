# md: LOD1 (10k) and LOD2 (3.5k) of the Brood from the finished pieces in the .blend; LOD0, rig, weights, clips and maps stay as they are. args: <SK_Zombie_Brood.blend> <out folder>
#   the pieces already stand in the stance that is the rest pose. The chain does not get simpler than about 420 triangles without falling to pieces, so LOD2 keeps that and saves elsewhere
import bpy, bmesh, math, os, numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
BL, OUTD = SCRIPT_ARGS[:2]; assert "Assets" not in OUTD; N_ = "SK_Zombie_Brood"; R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"; result = {}
bpy.ops.wm.open_mainfile(filepath=BL)
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "brood_parts.py", "brood_rig.py"): exec(open(R_ + f_, encoding="utf-8").read())
OBJ = bpy.data.objects; l0 = OBJ[N_ + "_LOD0"]; RIG = OBJ[N_ + "_Rig"]; SC = l0.users_collection[0]; PCS = {o.name[3:]: o for o in OBJ if o.name.startswith("ZB_")}
for o in list(OBJ):
    o.hide_set(False); o.hide_viewport = o.hide_render = False
    if o.type == 'MESH' and o.name[-5:] in ("_LOD1", "_LOD2"): OBJ.remove(o, do_unlink=True)
LR = lambda n, k: {n + "_L": k, n + "_R": k}
T1 = dict(Skull=1010, Jaw=330, Horns=430, Eyes=72, Body=1560, Shirt=760, ArmR=980, ArmL=860, Blade=190, Sac=1010, Belt=190, Skirt=800, Chain=420, JawStrings=60, Spurs=180, **{"Leg_%s_%s" % (a, b): 190 for a in ("Front", "Mid", "Rear") for b in "LR"})
T2 = dict(Skull=340, Jaw=115, Horns=150, Eyes=40, Body=520, Shirt=350, ArmR=300, ArmL=245, Blade=60, Sac=340, Belt=60, Skirt=230, Chain=420, Spurs=60, **{"Leg_%s_%s" % (a, b): 48 for a in ("Front", "Mid", "Rear") for b in "LR"})
STR_ = ("JawStrings",)
def islands_(o):
    p = list(range(len(o.data.vertices)))
    def f(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for e in o.data.edges: a, b = map(f, e.vertices); p[a] = b
    return np.array([f(i) for i in range(len(p))])
def thin(o, aim, fac):
    """leaves out whole strips until about fac x aim triangles are left; the longest stay"""
    r = islands_(o); t = arr(o.data, "loops", "vertex_index", 1, np.int32).reshape(-1, 3); fr_ = r[t[:, 0]]; co = arr(o.data, "vertices", "co", 3); ids = np.unique(r); sz = {i: float(np.linalg.norm(np.ptp(co[r == i], axis=0))) for i in ids}; n = {i: int((fr_ == i).sum()) for i in ids}; keep, s = set(), 0
    for i in sorted(ids, key=lambda i: -sz[i]):
        if s >= aim * fac: break
        keep.add(i); s += n[i]
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if r[v.index] not in keep], context='VERTS'); bm.to_mesh(o.data); bm.free(); return len(keep), len(ids)
def reduce_(o, n):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-5); bm.to_mesh(o.data); bm.free()
    for _ in range(3):
        c = len(o.data.polygons)
        if c <= n * 1.03: break
        m = o.modifiers.new("d", 'DECIMATE'); m.ratio = n / c; m.use_collapse_triangulate = True; activate(o); bpy.ops.object.modifier_apply(modifier="d")
def normals_from(o, src, rad):
    """shading of the full piece on the reduced one: its normals averaged round each corner, half and half with the reduced mesh's own"""
    me = o.data; me.update(); n0 = np.array([c.vector[:] for c in src.data.corner_normals]); co = arr(src.data, "vertices", "co", 3)[arr(src.data, "loops", "vertex_index", 1, np.int32)]; kd = KDTree(len(co)); [kd.insert(c, i) for i, c in enumerate(co)]; kd.balance(); P = me.polygons; by = {}; [by.setdefault(v, []).append(p.index) for p in P for v in p.vertices]; res = []
    for p in P:
        for v in p.vertices:
            own = sum((P[k].normal * P[k].area for k in by[v] if P[k].normal.dot(p.normal) > .35), p.normal * 1e-9).normalized(); h = kd.find_range(me.vertices[v].co, rad)[:200] or kd.find_n(me.vertices[v].co, 6); m = n0[[x[1] for x in h]]; w = np.maximum(m @ np.array(own) - .2, 0); a = Vector((m * w[:, None]).sum(0).tolist()); res.append((own + a.normalized() if a.length > 1e-6 else own).normalized()[:])
    me.normals_split_custom_set(res)
BND = {n: np.array(RIG["bind"][n], float).reshape(4, 4) for n in RIG["bind"].keys()}; RSP = lambda bone, p: (np.array(RIG.data.bones[bone].matrix_local) @ np.linalg.inv(BND[bone]) @ np.r_[np.array(p, float), 1])[:3]
def leg_tube(n, src):
    """LOD2 legs: the reduced leg collapses into flat sheets, so it is a four-sided tube along the bones instead. Every triangle takes a tiny patch of the texture from the nearest spot of the full leg"""
    from mathutils.bvhtree import BVHTree
    b1, b2, b3 = ["Leg_%s_%d" % (n[4:], i) for i in (1, 2, 3)]; a, b, c, e = LEGS[n[4:]]; A, B, C, E_ = RSP(b1, a), RSP(b1, b), RSP(b2, c), RSP(b3, e); co = arr(src.data, "vertices", "co", 3).astype(float); ring = [(A, B - A), (A * .5 + B * .5, B - A), (B, C - A), (B * .5 + C * .5, C - B), (C, E_ - B), (C * .45 + E_ * .55, E_ - C)]; V_, T_l = [], []
    for q, d in ring:
        d = d / np.linalg.norm(d); u = np.cross(d, (0, 0, 1.)) if abs(d[2]) < .95 else np.cross(d, (0, 1., 0)); u /= np.linalg.norm(u); w = np.cross(d, u); r = co - q; near = np.abs(r @ d) < .06; x, y = r[near] @ u, r[near] @ w; ok = np.hypot(x, y) < .24; x, y = x[ok], y[ok]; ru, rl, wu, wl = [max(.018, float(np.percentile(v, 93))) for v in (x, -x, y, -y)]; V_ += [q + u * ru, q + w * wu, q - u * rl, q - w * wl]
    V_.append(E_); m = len(ring)
    for i in range(m - 1):
        for j in range(4): p0, p1, p2, p3 = i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j; T_l += [(p0, p1, p2), (p0, p2, p3)]
    T_l += [((m - 1) * 4 + j, (m - 1) * 4 + (j + 1) % 4, m * 4) for j in range(4)]; me = bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V_], [], T_l); me.update()
    cen = np.mean(V_, 0); bv = BVHTree.FromPolygons(co.tolist(), [p.vertices[:] for p in src.data.polygons]); su = src.data.uv_layers[0].data; uv = me.uv_layers.new(name=src.data.uv_layers[0].name)
    for p in me.polygons:
        h = bv.find_nearest(p.center)[2]; f = src.data.polygons[h]; c_ = np.mean([su[k].uv[:] for k in f.loop_indices], 0)
        for i, k in enumerate(p.loop_indices): uv.data[k].uv = (c_ * .7 + np.array(su[f.loop_indices[i]].uv[:]) * .3).tolist()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); RC = np.array([q for q, d in ring])
    if sum(float(np.dot(f.normal, np.array(f.calc_center_median()) - RC[np.linalg.norm(RC - np.array(f.calc_center_median()), axis=1).argmin()])) * f.calc_area() for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])          # an open tube can come out inside out
    bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.materials.append(src.data.materials[0]); o = bpy.data.objects.new("lt", me); SC.objects.link(o); kd = KDTree(len(co)); [kd.insert(v, i) for i, v in enumerate(co)]; kd.balance(); W = {}
    for i in range(len(V_)):
        k = min(i // 4, 6)
        w = {b1: 1.} if k < 2 else {b1: .5, b2: .5} if k == 2 else {b2: 1.} if k == 3 else {b2: .5, b3: .5} if k == 4 else {b3: 1.}
        for g, x in w.items(): W.setdefault(g, []).append((i, x))
    for g, l in W.items(): vg = o.vertex_groups.new(name=g); [vg.add([i], x, 'REPLACE') for i, x in l]
    return o
def make(L, T, rad, fac):
    out = []; cnt = {}
    for n, k in T.items():
        s = PCS[n]; o = s.copy(); o.data = s.data.copy(); SC.objects.link(o); o.modifiers.clear(); st_ = thin(o, k, 4.5 if n == "ClothScraps" else fac) if n in STR_ else None; 
        if L == 2 and n[:4] == "Leg_": OBJ.remove(o, do_unlink=True); o = leg_tube(n, s)
        else: reduce_(o, k)
        normals_from(o, s, rad); out.append(o); cnt[n] = [len(o.data.polygons)] + (["%d of %d strips" % st_] if st_ else [])
    activate(out[0]); [o.select_set(True) for o in out]; bpy.ops.object.join(); j = out[0]; j.name = j.data.name = N_ + "_LOD%d" % L; ng = len(j.data.polygons); j.data.validate(); activate(j); bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4); bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
    j.parent = RIG; j.matrix_parent_inverse = Matrix.Identity(4); m = j.modifiers.new("Armature", 'ARMATURE'); m.object = RIG; bm = bmesh.new(); bm.from_mesh(j.data); thin_ = sum(f.calc_area() < 1e-9 for f in bm.faces); bm.free()
    result["LOD%d" % L] = dict(tris=len(j.data.polygons), verts=len(j.data.vertices), double_faces_removed=ng - len(j.data.polygons), empty_faces=thin_, most_bones=max(len(v.groups) for v in j.data.vertices), least_bones=min(len(v.groups) for v in j.data.vertices), pieces=cnt); return j
LS_ = [l0, make(1, T1, .012, 1.9), make(2, T2, .035, 2.2)]
for o in PCS.values(): o.hide_render = True; o.hide_set(True)
os.makedirs(OUTD, exist_ok=True); RIG.data.pose_position = 'REST'; bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in [RIG] + LS_]; bpy.context.view_layer.objects.active = RIG
bpy.ops.export_scene.fbx(filepath=OUTD + "/" + N_ + ".fbx", use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL', use_armature_deform_only=True, use_tspace=True, path_mode='STRIP', bake_anim=False)
RIG.data.pose_position = 'POSE'
for o in LS_[1:]: o.hide_render = True; o.hide_set(True)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=OUTD + "/" + N_ + ".blend", compress=True, relative_remap=True)
