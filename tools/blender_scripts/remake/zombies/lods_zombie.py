# md remake: LOD1 and LOD2 of the Tank and the Runner, rebuilt from the finished pieces (method of lods_walker.py). LOD0, rig, weights and maps are taken from the .blend as they are.
#   args: <SK_Zombie_X_v2.blend> <out folder>
# Kept on purpose: the glowing eyes and the lids round them, clean cloth edges (only the outer cloth is reduced, the inside is added back after); Tank: helmet, stripes, cylinder, boils, wide shoulders.
import bpy, bmesh, math, os, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
F = np.float32; BL, OUTD = SCRIPT_ARGS[:2]; assert "Assets" not in OUTD; WHO = os.path.basename(BL).split("_")[2]; NAME = "SK_Zombie_" + WHO; D = "C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"; result = {}
bpy.ops.wm.open_mainfile(filepath=BL); exec(open(D + "zbake.py", encoding="utf-8").read()); OB = bpy.data.objects; lod0 = OB[NAME + "_LOD0"]; rig = OB[NAME + "_Rig"]; scol = lod0.users_collection[0]; PC = {o.name[3:]: o for o in OB if o.name.startswith("ZP_")}
for o in list(OB):
    o.hide_set(False); o.hide_viewport = o.hide_render = False
    if o.type == 'MESH' and o.name[-5:] in ("_LOD1", "_LOD2"): OB.remove(o, do_unlink=True)
for o in PC.values(): o.modifiers.clear()
_s = open(D + "lods_walker.py", encoding="utf-8").read(); exec(_s[_s.index("tri = lambda o"):_s.index("IMG = {}")])          # split_shell, decim, renorm, add_inside, comps: the Walker's own tools
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
CFG = {
 "Tank": dict(lim=(10800, 4500), cloth=("TurnoutCoat", "TurnoutTrousers"), occ=("TurnoutCoat", "TurnoutTrousers", "Body", "Head", "Helmet"), eyecut=-.3, eyein=.0022,
   t1=dict(TurnoutCoat=1650, TurnoutTrousers=900, Body=950, Head=1250, Teeth=260, GumsTongue=50, JawMuscle=70, Helmet=640, HelmetShield=44, ChinStrap=110, Hand_R=430, Glove_L=460, KnuckleBones_R=60, Nails_R=40, Nails_L=16, Boot_L=310, Boot_R=330, BootSole_L=90, BootSole_R=90, HarnessStraps=280, WaistBelt=150, AirCylinder=380, BackPlate=200, BreathingMask=270, AirHose=250, ChestLamp=80, FireHose_R=380, HoseCoupling_R=100, Growths=400),
   t2=dict(TurnoutCoat=980, TurnoutTrousers=430, Body=430, Head=520, Teeth=80, Helmet=270, HelmetShield=14, Hand_R=120, Glove_L=130, Boot_L=130, Boot_R=140, BootSole_L=30, BootSole_R=30, HarnessStraps=120, WaistBelt=50, AirCylinder=150, BackPlate=60, BreathingMask=90, AirHose=90, ChestLamp=20, FireHose_R=120, HoseCoupling_R=34, Growths=170))}[WHO]
ev = arr(PC["Eyes"].data, "vertices", "co", 3); EC = [ev[c].mean(0) for c in comps(PC["Eyes"])]; EC = sorted(EC, key=lambda e: e[1])[:2]; EC.append((EC[0] + EC[1]) / 2); RAD = {1: .008, 2: .020}
def lids(L): r0, r1, lo = ((.016, .034, .25), (.018, .040, .15))[L - 1]; ey = EC[-1][1]; return lambda co: np.maximum(lo * sst(ey + .05, ey - .03, co[:, 1]), np.max([sst(r1, r0, np.linalg.norm(co - e, axis=1)) for e in EC], 0))
def hems(o):
    """the edge of a cloth piece keeps its shape: holes and hems must not grow"""
    bm = bmesh.new(); bm.from_mesh(o.data); b = np.array([v.co[:] for v in bm.verts if v.is_boundary]); bm.free(); kd = KDTree(len(b)); [kd.insert(c, i) for i, c in enumerate(b)]; kd.balance(); return lambda co: np.array([.55 if kd.find(c)[2] < 1e-5 else 0. for c in co.tolist()])
def eyes(name, back):
    o = cp(PC["Eyes"], name); t = tri(o); v = arr(o.data, "vertices", "co", 3); n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); return keep_faces(o, -n[:, 1] > back)
def build(L, tab):
    out = []; cnt = {}; vs, ts = [], []
    for n in CFG["occ"]: q = tri(PC[n]); q = q[:split_shell(PC[n])[0]] if n in CFG["cloth"] else q; ts += (q + sum(map(len, vs))).tolist(); vs.append(arr(PC[n].data, "vertices", "co", 3))
    occ = BVHTree.FromPolygons(np.concatenate(vs).tolist(), ts); covers = [BVHTree.FromPolygons(arr(PC[n].data, "vertices", "co", 3).tolist(), tri(PC[n])[:split_shell(PC[n])[0]].tolist()) for n in CFG["cloth"]]
    for n, k in tab.items():
        src = PC[n]; nm = "L%d_%s" % (L, n)
        if n in CFG["cloth"]:
            s, r = split_shell(src); o = keep_faces(cp(src, nm), np.arange(len(src.data.polygons)) < s); decim(o, k, hems(o), 3); renorm(o, src, RAD[L]); i = add_inside(o, src, s, r, occ, (2, 5)[L - 1]); out += [o, i]; cnt[n] = (s, len(o.data.polygons), len(i.data.polygons)); continue
        o = cp(src, nm); o = decim(o, k, lids(L) if n == "Head" else None, 12 if L == 2 else 3)
        if n == "Body":                                                                     # big triangles cut corners: what lies under the cloth goes a little deeper, or skin shows through the sleeves
            o.data.update()
            for v, nn in [(v, v.normal.copy()) for v in o.data.vertices]:
                if any(c.ray_cast(v.co - nn * .01, nn, .05)[0] for c in covers): v.co -= nn * (.002, .008)[L - 1]
        renorm(o, src, RAD[L]); out.append(o); cnt[n] = len(o.data.polygons)
    e = eyes("L%d_Eyes" % L, CFG["eyecut"]); e.data.transform(Matrix.Translation((0, (0, -CFG["eyein"])[L - 1], 0))); out.append(e); cnt["Eyes"] = len(e.data.polygons); activate(out[0]); [x.select_set(True) for x in out]; bpy.ops.object.join(); j = out[0]; j.name = j.data.name = NAME + "_LOD%d" % L; cnt["total"] = len(j.data.polygons); result["LOD%d" % L] = cnt
    assert cnt["total"] <= CFG["lim"][L - 1], cnt; return j
l1, l2 = build(1, CFG["t1"]), build(2, CFG["t2"]); lods = [lod0, l1, l2]
for o in (l1, l2): activate(o); bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4); bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
for o in [l1, l2] + list(PC.values()): o.modifiers.clear(); x = o.modifiers.new("Armature", 'ARMATURE'); x.object = rig; o.parent = rig; o.matrix_parent_inverse = Matrix.Identity(4)
bpy.context.view_layer.update(); [o.select_set(False) for o in bpy.context.view_layer.objects if o]
for o in [rig] + lods: o.select_set(True)
bpy.context.view_layer.objects.active = rig; bpy.context.scene.render.fps, bpy.context.scene.render.fps_base = 30, 1.0; os.makedirs(OUTD, exist_ok=True)
bpy.ops.export_scene.fbx(filepath=OUTD + "/" + NAME + ".fbx", use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL', use_armature_deform_only=True, bake_anim=False, use_tspace=True, path_mode='RELATIVE')
for o in lods: o.hide_render = True; o.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "/" + NAME + "_v2.blend", compress=True)
