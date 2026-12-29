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
 "Tank": dict(lim=(10800, 4500), need=(2, 2), cloth=("TurnoutCoat", "TurnoutTrousers"), occ=("TurnoutCoat", "TurnoutTrousers", "Body", "Head", "Helmet"), eyecut=-.3, eyein=.0022,
   t1=dict(TurnoutCoat=1650, TurnoutTrousers=900, Body=950, Head=1250, Teeth=260, GumsTongue=50, JawMuscle=70, Helmet=640, HelmetShield=44, ChinStrap=110, Hand_R=400, Glove_L=400, KnuckleBones_R=60, Nails_R=40, Nails_L=16, Boot_L=280, Boot_R=300, BootSole_L=70, BootSole_R=70, HarnessStraps=280, WaistBelt=150, AirCylinder=340, BackPlate=170, BreathingMask=240, AirHose=210, ChestLamp=60, FireHose_R=330, HoseCoupling_R=100, Growths=340),
   t2=dict(TurnoutCoat=815, TurnoutTrousers=400, Body=410, Head=440, Teeth=60, Helmet=230, HelmetShield=14, Hand_R=120, Glove_L=130, Boot_L=130, Boot_R=140, BootSole_L=40, BootSole_R=40, HarnessStraps=100, WaistBelt=50, AirCylinder=110, BackPlate=50, BreathingMask=62, AirHose=80, ChestLamp=20, FireHose_R=100, HoseCoupling_R=30, Growths=104)),
 "Runner": dict(lim=(10800, 4500), need=(1, 1), fine=True, cloth=("Singlet", "Shorts", "Tights", "RaceNumber"), occ=("Singlet", "Shorts", "Tights", "Body", "Head"), eyecut=-.3, eyein=.0022,
   t1=dict(Singlet=900, Shorts=520, Tights=450, RaceNumber=110, Body=1200, Head=1450, Teeth=300, GumsTongue=50, JawBone=90, JawMuscle=130, Hair=450, HairCap=330, HeadBand=130, HairTie=40, Hand_L=430, Hand_R=430, LowerLeg_L=270, LowerLeg_R=230, Toes_R=110, Ribs=160, Spine=200, ElbowBone_R=60, ShinBone_L=50, Nails_L=50, Nails_R=50, ToeNails_R=24, RunningShoe_L=290, RunningShoe_R=290, ShoeSole_L=120, ShoeSole_R=120, Laces_L=60, Laces_R=60, Sock_L=80, Sock_R=80, Waistband=100, WristBand_L=64, ArmStrap_L=40, Phone_L=70, Cable_L=30, Cysts=170),
   t2=dict(Singlet=490, Shorts=270, Tights=220, RaceNumber=50, Body=520, Head=560, Teeth=80, JawBone=60, JawMuscle=40, Hair=200, HairCap=110, HeadBand=44, Hand_L=140, Hand_R=140, LowerLeg_L=110, LowerLeg_R=90, Toes_R=40, Ribs=60, Spine=70, ElbowBone_R=20, RunningShoe_L=120, RunningShoe_R=120, ShoeSole_L=50, ShoeSole_R=50, Sock_L=40, Sock_R=40, Waistband=40, WristBand_L=24, Phone_L=20, Cysts=40))}[WHO]
ev = arr(PC["Eyes"].data, "vertices", "co", 3); EC = [ev[c].mean(0) for c in comps(PC["Eyes"])]; EC = sorted(EC, key=lambda e: e[1])[:2]; EC.append((EC[0] + EC[1]) / 2); RAD = {1: .008, 2: .020}
def lids(L): r0, r1, lo = ((.016, .034, .25), (.018, .040, .15))[L - 1]; ey = EC[-1][1]; return lambda co: np.maximum(lo * sst(ey + .05, ey - .03, co[:, 1]), np.max([sst(r1, r0, np.linalg.norm(co - e, axis=1)) for e in EC], 0))
def hems(o):
    """the edge of a cloth piece keeps its shape: holes and hems must not grow"""
    bm = bmesh.new(); bm.from_mesh(o.data); b = np.array([v.co[:] for v in bm.verts if v.is_boundary]); bm.free(); kd = KDTree(len(b)); [kd.insert(c, i) for i, c in enumerate(b)]; kd.balance(); return lambda co: np.array([.55 if kd.find(c)[2] < 1e-5 else 0. for c in co.tolist()])
def eyes(name, back):
    o = cp(PC["Eyes"], name); t = tri(o); v = arr(o.data, "vertices", "co", 3); n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); return keep_faces(o, -n[:, 1] > back)
def outer(o, near):
    """boots are double-walled: reduced together the walls push through each other. Keep the outer wall only (near = the pieces that hide the inner side: sole, body, coat); cap() closes the boot top again"""
    v, t = arr(o.data, "vertices", "co", 3), tri(o); c = v[t].mean(1); n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); vs, ts, k = [v], [t], len(v)
    for p in near: q = arr(PC[p].data, "vertices", "co", 3); vs.append(q); ts.append(tri(PC[p]) + k); k += len(q)
    tr = BVHTree.FromPolygons(np.concatenate(vs).tolist(), np.concatenate(ts).tolist())
    free = np.array([sum(tr.ray_cast(Vector((x + m * .002).tolist()), Vector((m + d).tolist()).normalized(), .4)[0] is None for d in np.array(((0, 0, 0), (.35, 0, 0), (-.35, 0, 0), (0, .35, 0), (0, -.35, 0)))) for x, m in zip(c, n)]); return keep_faces(o, (free >= 2))
def turn(o, ref):
    """reduced triangles that folded over (they face away from the full piece's outer wall right under them) are turned round, so no hole shows"""
    v, t = arr(o.data, "vertices", "co", 3), tri(o); a, b = arr(ref.data, "vertices", "co", 3), tri(ref); tr = BVHTree.FromPolygons(a.tolist(), b.tolist()); bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bad = [i for i, f in enumerate(t) if tr.find_nearest(v[f].mean(0).tolist())[1].dot(Vector(np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]]).tolist()).normalized()) < -.05]
    bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in bad]); bm.to_mesh(o.data); bm.free(); FL[o.name] = len(bad); return o
FL = result["turned"] = {}; ONEWALL = dict(Boot_L=("BootSole_L", "Body"), Boot_R=("BootSole_R", "Body"), HarnessStraps=("TurnoutCoat", "Body", "BackPlate"), RunningShoe_L=("ShoeSole_L", "Sock_L", "LowerLeg_L"), RunningShoe_R=("ShoeSole_R", "Sock_R", "LowerLeg_R", "Toes_R"), WristBand_L=("Hand_L", "Body")); SEAL = dict(RunningShoe_L=("Sock_L", .055), RunningShoe_R=("Sock_R", .055), WristBand_L=("Hand_L", 0))
def cap(o):
    """floor inside the boot top, 25 mm below the rim, turned up: nobody looks through the boot"""
    v = arr(o.data, "vertices", "co", 3); top = v[:, 2].max(); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); g = bm.verts.layers.deform.verify(); q = [w for w in bm.verts if w.co.z > top - .035]; c = sum((w.co for w in q), Vector()) / len(q); src = min(q, key=lambda w: w.co.z); uvl = bm.loops.layers.uv.active; uv = src.link_loops[0][uvl].uv.copy(); ring = []
    for k in range(10):
        a = 2 * math.pi * k / 10; d = Vector((math.cos(a), math.sin(a), 0)); rad = max((w.co - c).to_2d().dot(d.to_2d()) for w in q) - .004; w = bm.verts.new((c + d * rad)[:2] + (top - .025,)); w[g].clear(); [w[g].__setitem__(i, x) for i, x in src[g].items()]; ring.append(w)
    f = bm.faces.new(ring); f.normal_update(); f.normal.z < 0 and f.normal_flip(); [l.__getitem__(uvl).__setattr__("uv", uv) for l in f.loops]; bmesh.ops.triangulate(bm, faces=[f]); bm.to_mesh(o.data); bm.free(); return o
if CFG.get("fine"):
    _im = bpy.data.images.load(os.path.dirname(BL) + "/Textures/T_Zombie_Runner_BaseColor.png"); TW, TH_ = _im.size; TX = np.empty(TW * TH_ * 4, F); _im.pixels.foreach_get(TX); TX = TX.reshape(TH_, TW, 4)[:, :, :3]
def tex(uv): uv = np.asarray(uv, float); return TX[np.clip((uv[..., 1] * TH_).astype(int), 0, TH_ - 1), np.clip((uv[..., 0] * TW).astype(int), 0, TW - 1)]
def hull(o):
    """a lattice of muscle strands (many small holes) cannot be collapsed: far away its convex hull stands in, one flesh colour, the weights of the points it keeps"""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); u = bm.loops.layers.uv.active; uv = {v: v.link_loops[0][u].uv.copy() for v in bm.verts}; mi = bm.faces[0].material_index; old = bm.faces[:]; bmesh.ops.delete(bm, geom=old, context='FACES_ONLY'); bmesh.ops.delete(bm, geom=bm.edges[:], context='EDGES_FACES')
    cs = tex(np.array([q[:] for q in uv.values()])); one = list(uv.values())[int(np.abs(cs - np.median(cs, 0)).sum(1).argmin())]; bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.material_index = mi; f.smooth = True
        for l in f.loops: l[u].uv = one
    bm.to_mesh(o.data); bm.free(); return o
def rings(o):
    """hair locks are open three-sided tubes with 6 rings: far away 3 rings are enough (a collapse makes spikes of them)"""
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); tm = {}; n = 0
    for v in bm.verts:
        if v in seen: continue
        c, st = [], [v]; seen.add(v)
        while st:
            a = st.pop(); c.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen: seen.add(b); st.append(b)
        c.sort(key=lambda a: a.index)
        if len(c) != 18: continue
        n += 1
        for a, b in ((1, 0), (3, 2), (4, 5)): tm.update({c[3 * a + k]: c[3 * b + k] for k in range(3)})
    bmesh.ops.weld_verts(bm, targetmap=tm); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-6); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); result["locks"] = n; return o
def seal(o, n):
    """the open upper edge lies down on what is inside it, so nobody looks between them"""
    ref, zmin = SEAL[n]; r = PC[ref]; tr = BVHTree.FromPolygons(arr(r.data, "vertices", "co", 3).tolist(), tri(r).tolist()); bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts:
        if v.is_boundary and v.co.z > zmin:
            h = tr.find_nearest(v.co, .022)
            if h[0]: v.co = h[0] - h[1] * .002
    bm.to_mesh(o.data); bm.free(); return o
def reuv(o, ref):
    """a collapse across a texture seam smears another part of the map over the triangle. For each triangle: compare its colours with the full piece under it and take the best of: the UV it has, its corners looked up again on each island under it, the same drawn in towards the middle"""
    v, t = arr(ref.data, "vertices", "co", 3).astype(float), tri(ref); U = np.zeros(len(ref.data.loops) * 2, F); ref.data.uv_layers.active.data.foreach_get("uv", U); U = U.reshape(-1, 3, 2).astype(float); par = list(range(len(t)))
    def fd(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    key = {}
    for i, f in enumerate(t):
        for k in range(3): j = key.setdefault((int(f[k]),) + tuple(np.round(U[i, k], 5)), i); par[fd(i)] = fd(j)
    isl = np.array([fd(i) for i in range(len(t))]); al = BVHTree.FromPolygons(v.tolist(), t.tolist()); sub = {}
    def at(h, j): a, b, c = v[t[j]]; m = np.linalg.lstsq(np.array([b - a, c - a]).T, np.array(h[0]) - a, rcond=None)[0]; return U[j, 0] + (U[j, 1] - U[j, 0]) * m[0] + (U[j, 2] - U[j, 0]) * m[1]
    g = 6; B = np.array([((i + 1 / 3) / g, (j + 1 / 3) / g) for i in range(g) for j in range(g - i)]); B = np.c_[B, 1 - B.sum(1)]; co, tt = arr(o.data, "vertices", "co", 3).astype(float), tri(o); L_ = o.data.uv_layers.active.data; ch = 0; er = [0., 0.]
    for i, f in enumerate(tt):
        p = co[f]; n = np.cross(p[1] - p[0], p[2] - p[0]); ln = np.linalg.norm(n)
        if ln < 1e-12: continue
        n = Vector((n / ln).tolist()); q = []
        for x in B @ p:
            h = al.ray_cast(Vector(x.tolist()) + n * .02, -n, .04)
            q.append(h if h[0] and h[1].dot(n) > 0 else al.find_nearest(x.tolist()))
        want = tex(np.array([at(h, h[2]) for h in q])); ids = [isl[h[2]] for h in q]; old = np.array([L_[3 * i + k].uv[:] for k in range(3)], float); cand = [(old, 0.)]
        for s in sorted(set(ids), key=ids.count)[::-1][:3]:
            if s not in sub: ix = np.nonzero(isl == s)[0]; sub[s] = (BVHTree.FromPolygons(v.tolist(), t[ix].tolist()), ix)
            T, ix = sub[s]; hs = [T.find_nearest(x.tolist()) for x in p]; new = np.array([at(h, ix[h[2]]) for h in hs]); hm = T.find_nearest(p.mean(0).tolist()); mid = at(hm, ix[hm[2]]); cand += [(mid + (new - mid) * w, c) for w, c in ((1, .002), (.6, .008), (.3, .014), (.08, .02))]
        k = int(np.abs(want - np.median(want, 0)).sum(1).argmin()); cand.append((np.tile(at(q[k], q[k][2]), (3, 1)), .022)); cost = [np.abs(tex(B @ c) - want).mean() + e + .5 * (tex(B @ c).sum(1) < .02).mean() for c, e in cand]; b = int(np.argmin(cost)); er[0] += cost[0] * ln; er[1] += cost[b] * ln; ch += b > 0
        for k in range(3): L_[3 * i + k].uv = cand[b][0][k].tolist()
    result.setdefault("texture repaired (triangles, colour error before/after)", {})[o.name] = (int(ch), len(tt), round(er[0] / max(sum(np.linalg.norm(np.cross(co[f[1]] - co[f[0]], co[f[2]] - co[f[0]])) for f in tt), 1e-9), 3), round(er[1] / max(sum(np.linalg.norm(np.cross(co[f[1]] - co[f[0]], co[f[2]] - co[f[0]])) for f in tt), 1e-9), 3)); return o
def build(L, tab):
    out = []; cnt = {}; vs, ts = [], []
    for n in CFG["occ"]: q = tri(PC[n]); q = q[:split_shell(PC[n])[0]] if n in CFG["cloth"] else q; ts += (q + sum(map(len, vs))).tolist(); vs.append(arr(PC[n].data, "vertices", "co", 3))
    occ = BVHTree.FromPolygons(np.concatenate(vs).tolist(), ts); covers = [BVHTree.FromPolygons(arr(PC[n].data, "vertices", "co", 3).tolist(), tri(PC[n])[:split_shell(PC[n])[0]].tolist()) for n in CFG["cloth"]]
    for n, k in tab.items():
        src = PC[n]; nm = "L%d_%s" % (L, n)
        if n in CFG["cloth"]:
            s, r = split_shell(src); o = keep_faces(cp(src, nm), np.arange(len(src.data.polygons)) < s); decim(o, k, hems(o), 3); turn(o, keep_faces(cp(src, nm + "r"), np.arange(len(src.data.polygons)) < s)) if L == 2 else 0; reuv(o, keep_faces(cp(src, nm + "u"), np.arange(len(src.data.polygons)) < s)) if CFG.get("fine") else 0; renorm(o, src, RAD[L]); i = add_inside(o, src, s, r, occ, CFG.get("need", (2, 5))[L - 1]); out += [o, i]; cnt[n] = (s, len(o.data.polygons), len(i.data.polygons)); continue
        o = cp(src, nm); boot = n in ("Boot_L", "Boot_R"); shoe = n.startswith("RunningShoe")
        if boot or shoe or (L == 2 and n in ONEWALL): o = outer(o, ONEWALL[n]); ref = cp(o, nm + "r")
        if L == 2 and WHO == "Runner" and n == "JawMuscle": hull(o)
        if L == 2 and WHO == "Runner" and n == "Hair": rings(o); k = 10 ** 6
        if WHO == "Runner" and n == "HairCap": cc = sorted(comps(o), key=len)[-1]; tt = tri(o); keep_faces(o, np.isin(tt[:, 0], list(cc)))
        o = decim(o, k - 8 * boot, lids(L) if n == "Head" else hems(o) if boot or shoe else None, 12 if L == 2 else 3)
        if (L == 2 or shoe) and n in ONEWALL: turn(o, ref)
        if CFG.get("fine") and n in SEAL: seal(o, n)
        if CFG.get("fine") and n not in ("Hair", "JawMuscle", "Teeth", "Cysts"): reuv(o, src)
        if boot:                                                                            # the lower edge goes down into the sole
            bm = bmesh.new(); bm.from_mesh(o.data); sv = arr(PC[ONEWALL[n][0]].data, "vertices", "co", 3); st, mid = sv[:, 2].max(), sv.mean(0)
            for w in bm.verts:
                if w.is_boundary and w.co.z < st + .05: w.co.z = min(w.co.z, st) - .012; w.co.x, w.co.y = mid[0] + (w.co.x - mid[0]) * .97, mid[1] + (w.co.y - mid[1]) * .98
            bm.to_mesh(o.data); bm.free(); cap(o)
        if n == "Body":                                                                     # big triangles cut corners: what lies under the cloth goes a little deeper, or skin shows through the sleeves
            o.data.update()
            for v, nn in [(v, v.normal.copy()) for v in o.data.vertices]:
                if any(c.ray_cast(v.co - nn * .01, nn, .05)[0] for c in covers): v.co -= nn * (.002, .008)[L - 1]
            for b in ("Boot_L", "Boot_R") if L == 2 else ():                                   # the shin stays inside the boot
                if b not in PC: continue
                q = arr(PC[b].data, "vertices", "co", 3); top = q[:, 2].max(); c = q[q[:, 2] > top - .04].mean(0)
                for v in o.data.vertices:
                    d = v.co.to_2d() - Vector(c[:2])
                    if .12 < v.co.z < top + .004 and d.length < .16: v.co.x, v.co.y = c[0] + d.x * .86, c[1] + d.y * .86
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
