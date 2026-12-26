# md: LOD1 (15k) and LOD2 (5k) of the Colossus from the finished pieces in the .blend; LOD0, rig, weights, clips and maps stay as they are. args: <SK_Zombie_Colossus.blend> <out folder>
#   the plaid and blue cloth keeps nearly all its pieces: losing a coloured patch shows at the switch.
#   strips (hair, rags, wraps): whole strips are left out first, longest kept, then the rest is reduced, so none turns into shreds. Worms and joints keep rings to bend with.
import bpy, bmesh, math, os, numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
BL, OUTD = SCRIPT_ARGS[:2]; assert "Assets" not in OUTD; N_ = "SK_Zombie_Colossus"; R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"; result = {}
bpy.ops.wm.open_mainfile(filepath=BL)
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "colossus_parts.py", "colossus_rig.py"): exec(open(R_ + f_, encoding="utf-8").read())
OBJ = bpy.data.objects; l0 = OBJ[N_ + "_LOD0"]; RIG = OBJ[N_ + "_Rig"]; SC = l0.users_collection[0]; PCS = {o.name[3:]: o for o in OBJ if o.name.startswith("ZC_")}
for o in list(OBJ):
    o.hide_set(False); o.hide_viewport = o.hide_render = False
    if o.type == 'MESH' and o.name[-5:] in ("_LOD1", "_LOD2"): OBJ.remove(o, do_unlink=True)
LR = lambda n, k: {n + "_L": k, n + "_R": k}
T1 = dict(Body=2450, Spine=400, **LR("FrontArm", 900), **LR("HindLeg", 580), **LR("Hand", 760), **LR("Foot", 320), Mask=1900, Jaw=470, **{"Reach_%d" % i: 165 for i in range(1, 5)}, Sign=60, Hair=480, RagsHead=400, RagsBelly=480, JawStrings=110, ClothScraps=400, ArmSkin=190, ArmWrap=200, **{"Worm_%d" % i: 330 for i in range(1, 6)})
T2 = dict(Body=1070, Spine=130, **LR("FrontArm", 360), **LR("HindLeg", 230), **LR("Hand", 250), **LR("Foot", 90), Mask=560, Jaw=170, **{"Reach_%d" % i: 40 for i in range(1, 5)}, Sign=24, Hair=80, RagsHead=100, RagsBelly=160, ClothScraps=140, ArmSkin=50, **{"Worm_%d" % i: 122 for i in range(1, 6)})
STR_ = ("Hair", "RagsHead", "RagsBelly", "JawStrings", "ClothScraps", "ArmSkin", "ArmWrap")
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
def make(L, T, rad, fac):
    out = []; cnt = {}
    for n, k in T.items():
        s = PCS[n]; o = s.copy(); o.data = s.data.copy(); SC.objects.link(o); o.modifiers.clear(); st_ = thin(o, k, 4.5 if n == "ClothScraps" else fac) if n in STR_ else None; reduce_(o, k); normals_from(o, s, rad); out.append(o); cnt[n] = [len(o.data.polygons)] + (["%d of %d strips" % st_] if st_ else [])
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
