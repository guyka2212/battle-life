# md remake: LOD1 and LOD2 of the Walker, rebuilt from the finished pieces. LOD0, rig, weights and maps are taken from the .blend as they are.
#   args: <SK_Zombie_Walker_v2.blend> <out folder> [LOD1 limit 8000] [LOD2 limit 3000]
# What the plain reduction lost and this keeps: the glowing eyes, the lids round them, the boils, clean shirt edges (only the outer cloth is reduced, the inside is added back after).
import bpy, bmesh, math, os, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import barycentric_transform
F = np.float32; BL, OUTD = SCRIPT_ARGS[:2]; assert "Assets" not in OUTD; LIM = [int(x) for x in SCRIPT_ARGS[2:4]] or [8000, 3000]; NAME = "SK_Zombie_Walker"; D = "C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"; result = {}
bpy.ops.wm.open_mainfile(filepath=BL); exec(open(D + "zbake.py", encoding="utf-8").read()); OB = bpy.data.objects; lod0 = OB[NAME + "_LOD0"]; rig = OB[NAME + "_Rig"]; scol = lod0.users_collection[0]; PC = {o.name[3:]: o for o in OB if o.name.startswith("ZP_")}
for o in list(OB):
    o.hide_set(False); o.hide_viewport = o.hide_render = False
    if o.type == 'MESH' and o.name[-5:] in ("_LOD1", "_LOD2"): OB.remove(o, do_unlink=True)
for o in PC.values(): o.modifiers.clear()
tri = lambda o: arr(o.data, "loops", "vertex_index", 1, np.int32).reshape(-1, 3)
def cp(o, n): c = o.copy(); c.data = o.data.copy(); scol.objects.link(c); c.name = n; return c
def keep_faces(o, ok): bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not ok[f.index]], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def split_shell(o):
    """a cloth piece is stored as outer side, inner side, rim: find the two borders from the vertex numbers"""
    t = tri(o); hi, lo = t.max(1), t.min(1); cm = np.maximum.accumulate(hi); sm = np.minimum.accumulate(lo[::-1])[::-1]
    for s in range(1, len(t)):
        nv = cm[s - 1] + 1; ins = lo >= nv; mix = (lo < nv) & (hi >= nv); r = s + int(np.argmin(np.r_[ins[s:], False]))
        if r > s and mix[r:].all() and len(t) - r > 100: return s, r
    raise RuntimeError("shell " + o.name)
def decim(o, n, guard=None):
    """guard: function of the vertex positions, 1 = keep"""
    if n >= len(o.data.polygons): return o
    if guard: co = arr(o.data, "vertices", "co", 3); g = o.vertex_groups.new(name="_g"); [g.add([i], float(1 - w), 'REPLACE') for i, w in enumerate(guard(co))]
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-5); bm.to_mesh(o.data); bm.free(); aim = n
    m = o.modifiers.new("d", 'DECIMATE'); m.ratio = aim / len(o.data.polygons); m.use_collapse_triangulate = True
    if guard: m.vertex_group = "_g"; m.vertex_group_factor = 3
    activate(o); bpy.ops.object.modifier_apply(modifier="d")
    if guard: o.vertex_groups.remove(o.vertex_groups["_g"])
    return o
def renorm(o, src, k=40):
    """normals of the full piece, by position and facing; where the full piece folds away from the big triangle the triangle's own normal is mixed in, so nothing goes black"""
    me = o.data; me.update(); n0 = np.array([c.vector[:] for c in src.data.corner_normals]); co = arr(src.data, "vertices", "co", 3)[arr(src.data, "loops", "vertex_index", 1, np.int32)]; kd = KDTree(len(co)); [kd.insert(c, i) for i, c in enumerate(co)]; kd.balance(); res = []
    for p in me.polygons:
        fn = p.normal
        for li in p.loop_indices:
            b = max(kd.find_n(me.vertices[me.loops[li].vertex_index].co, 8), key=lambda h: float(np.dot(n0[h[1]], fn)) - h[2] * k); n = Vector(n0[b[1]]); d = n.dot(fn); n = n + fn * max(0, .55 - d) * 1.3; res.append(n.normalized()[:])
    me.normals_split_custom_set(res)
_g = (np.arange(40) + .5) / 40; _p = np.pi * (1 + 5 ** .5) * np.arange(40); HEM = np.stack([np.sqrt(1 - _g ** 2) * np.cos(_p), np.sqrt(1 - _g ** 2) * np.sin(_p), _g], 1)
def add_inside(o, src, s, r, occ, need, th=.003):
    """the inner side of the cloth where the full model has one"""
    v0 = arr(src.data, "vertices", "co", 3); t0 = tri(src)[s:r]; tr = BVHTree.FromPolygons(v0.tolist(), t0.tolist()); v, t = arr(o.data, "vertices", "co", 3), tri(o); c = v[t].mean(1); n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); q = [tr.find_nearest(x.tolist()) for x in c]; ok = np.array([h[3] < .016 and np.dot(np.array(h[1]), f) < 0 for h, f in zip(q, n)])
    for k in np.nonzero(ok)[0]:                                                             # and only where light gets in
        f = -n[k]; a = np.cross(f, (0, 0, 1) if abs(f[2]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(f, a); og = Vector((c[k] + f * .008).tolist()); ok[k] = sum(occ.ray_cast(og, Vector((a * h[0] + b * h[1] + f * h[2]).tolist()), .9)[0] is None for h in HEM) >= need
    i = keep_faces(cp(o, o.name + "_in"), ok); bm = bmesh.new(); bm.from_mesh(i.data); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.normal_update()
    for w in bm.verts: w.co += w.normal * th * .6
    bm.to_mesh(i.data); bm.free(); fl = [p.normal[:] for p in i.data.polygons]; i.data.normals_split_custom_set([f for f in fl for _ in range(3)]); return i
def comps(o):
    p = list(range(len(o.data.vertices)))
    def f(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for e in o.data.edges: a, b = map(f, e.vertices); p[a] = b
    d = {}; [d.setdefault(f(i), []).append(i) for i in range(len(p))]; return list(d.values())
IMG = {}
def img(vn=""):
    if vn not in IMG: i = bpy.data.images.load(os.path.dirname(BL) + "/Textures/T_Zombie_Walker%s_Emission.png" % ("_" + vn if vn else "")); a = np.empty(i.size[0] * i.size[1] * 4, F); i.pixels.foreach_get(a); IMG[vn] = a.reshape(i.size[1], i.size[0], 4)[..., :3].max(2)
    return IMG[vn]
def samp(uv, vn=""): a = img(vn); uv = np.atleast_2d(uv); return a[np.clip((uv[:, 1] * a.shape[0]).astype(int), 0, a.shape[0] - 1), np.clip((uv[:, 0] * a.shape[1]).astype(int), 0, a.shape[1] - 1)]
def domes(src, sel, ring, seg, name):
    """each boil (or group of them) = one closed dome with its glowing texture spot; the skin weights of the boil it replaces"""
    me = src.data; co = arr(me, "vertices", "co", 3); vn = np.array([v.normal[:] for v in me.vertices]); t = tri(src); uv = np.empty(len(me.loops) * 2, F); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 3, 2); body = PC["Body"]; bt = BVHTree.FromPolygons(arr(body.data, "vertices", "co", 3).tolist(), tri(body).tolist()); V_, T_, U_, G_ = [], [], [], []
    for grp in sel:
        ix = np.array(grp); c = co[ix].mean(0); h = bt.find_nearest(c.tolist()); ax = Vector(h[1]); ax = (ax if ax.dot(Vector(vn[ix].mean(0).tolist()) + ax * .5) > 0 else -ax).normalized(); A = np.array(ax); s = np.cross(A, (0, 0, 1) if abs(A[2]) < .9 else (1, 0, 0)); s /= np.linalg.norm(s); q = np.cross(A, s); P = co[ix] - c; m = np.cov(np.stack([P @ s, P @ q])); w, e = np.linalg.eigh(m); s, q = s * e[0, 1] + q * e[1, 1], s * e[0, 0] + q * e[1, 0]
        if np.dot(np.cross(s, q), A) < 0: q = -q
        rs, rq = [np.abs(P @ d).max() * .97 for d in (s, q)]; top = (P @ A).max(); bot = (P @ A).min(); tf = np.isin(t, ix).all(1); fi = np.nonzero(tf)[0]; ft = uv[fi]; ce = ft.mean(1); a_ = np.abs(np.cross(ft[:, 1] - ft[:, 0], ft[:, 2] - ft[:, 0])); best = max(range(len(fi)), key=lambda k: float(samp(np.concatenate([ft[k] * .8 + ce[k] * .2, ce[k:k + 1]])).min()) + min(1, a_[k] / np.median(a_)) * .15)
        uc, ur = ce[best], .35 * min(np.linalg.norm(ft[best][i] - ce[best]) for i in range(3)); W = {}
        for i in ix:
            for g in me.vertices[int(i)].groups: W[src.vertex_groups[g.group].name] = W.get(src.vertex_groups[g.group].name, 0) + g.weight / len(ix)
        W = dict(sorted(W.items(), key=lambda x: -x[1])[:4]); W = {k: x / sum(W.values()) for k, x in W.items()}; b0 = len(V_); V_.append(c + A * top); U_.append(uc); G_.append(W)
        for r in range(1, ring + 1):
            an = math.pi / 2 * r / ring
            for k in range(seg): f = 2 * math.pi * k / seg; V_.append(c + A * (bot + (top - bot) * math.cos(an)) + (s * rs * math.cos(f) + q * rq * math.sin(f)) * math.sin(an)); U_.append(uc + ur * r / ring * np.array([math.cos(f), math.sin(f)])); G_.append(W)
        T_ += [(b0, b0 + 1 + k, b0 + 1 + (k + 1) % seg) for k in range(seg)]
        for r in range(ring - 1):
            for k in range(seg): i0, i1 = b0 + 1 + r * seg + k, b0 + 1 + r * seg + (k + 1) % seg; T_ += [(i0, i0 + seg, i1 + seg), (i0, i1 + seg, i1)]
    m = bpy.data.meshes.new(name); m.from_pydata([x.tolist() for x in V_], [], T_); m.materials.append(me.materials[0]); l = m.uv_layers.new(name="UVMap"); [setattr(l.data[i], "uv", U_[lp.vertex_index]) for i, lp in enumerate(m.loops)]; o = OB.new(name, m); scol.objects.link(o); o.matrix_world = src.matrix_world
    for g in src.vertex_groups: o.vertex_groups.new(name=g.name)
    for i, W in enumerate(G_): [o.vertex_groups[k].add([i], x, 'REPLACE') for k, x in W.items()]
    m.polygons.foreach_set("use_smooth", np.ones(len(m.polygons), bool)); m.update(); m.normals_split_custom_set([m.vertices[lp.vertex_index].normal[:] for lp in m.loops]); return o
def eyes(name, back):
    """the eyeballs as they are in LOD0, only the half that faces into the head is dropped"""
    o = cp(PC["Eyes"], name); t = tri(o); v = arr(o.data, "vertices", "co", 3); n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); return keep_faces(o, -n[:, 1] > back)
def thin_hair(step, nm):
    o = cp(PC["Hair"], nm); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); tm = {}; assert len(bm.verts) % 18 == 0
    for i in range(len(bm.verts) // 18):
        for j in range(3):
            for a, b in ((1, 0), (3, 2), (4, 5)): tm[bm.verts[i * 18 + a * 3 + j]] = bm.verts[i * 18 + b * 3 + j]
    dl = [bm.verts[k] for k in range(len(bm.verts)) if (k // 18) % step]; bmesh.ops.weld_verts(bm, targetmap=tm); bmesh.ops.delete(bm, geom=[v for v in dl if v.is_valid], context='VERTS'); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); return o
ev = arr(PC["Eyes"].data, "vertices", "co", 3); EC = [ev[c].mean(0) for c in comps(PC["Eyes"])]; sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def lids(r0, r1, lo=0.): return lambda co: np.maximum(lo * sst(-.16, -.24, co[:, 1]), np.max([sst(r1, r0, np.linalg.norm(co - e, axis=1)) for e in EC], 0))
def build(L, tab, hair, boil, eye):
    out = []; cnt = {}; vs, ts = [], []
    for n in ("WorkShirt", "Trousers", "Undershirt", "Body", "Head"): q = tri(PC[n]); q = q[:split_shell(PC[n])[0]] if n in ("WorkShirt", "Trousers", "Undershirt") else q; ts += (q + sum(map(len, vs))).tolist(); vs.append(arr(PC[n].data, "vertices", "co", 3))
    occ = BVHTree.FromPolygons(np.concatenate(vs).tolist(), ts)
    for n, k in tab.items():
        src = PC[n]; nm = "L%d_%s" % (L, n)
        if n in ("WorkShirt", "Trousers", "Undershirt"):
            s, r = split_shell(src); o = keep_faces(cp(src, nm), np.arange(len(src.data.polygons)) < s); decim(o, k); renorm(o, src); i = add_inside(o, src, s, r, occ, (6, 9)[L - 1]); out += [o, i]; cnt[n] = (s, len(o.data.polygons), len(i.data.polygons)); continue
        o = cp(src, nm)
        if n == "JawMuscle": o = keep_faces(o, [p.normal.x > .05 for p in o.data.polygons])   # a net of strands cannot be reduced: only its outer side stays
        o = decim(o, k, lids(.016, .034, .25) if n == "Head" else None); renorm(o, src); out.append(o); cnt[n] = len(o.data.polygons)
    h = thin_hair(hair, "L%d_Hair" % L); renorm(h, PC["Hair"]); e = eyes("L%d_Eyes" % L, eye); b = domes(PC["Boils"], *boil, "L%d_Boils" % L); out += [h, e, b]; cnt.update(Hair=len(h.data.polygons), Eyes=len(e.data.polygons), Boils=len(b.data.polygons)); activate(out[0]); [x.select_set(True) for x in out]; bpy.ops.object.join(); j = out[0]; j.name = j.data.name = NAME + "_LOD%d" % L; cnt["total"] = len(j.data.polygons); result["LOD%d" % L] = cnt
    bm = bmesh.new(); bm.from_mesh(j.data); bad = [f for f in bm.faces if f.calc_area() < 1e-9]; result["LOD%d thin faces" % L] = len(bad); bm.free(); assert cnt["total"] <= LIM[L - 1], cnt; return j
C_ = comps(PC["Boils"]); grpB = lambda *g: [sum((C_[i] for i in x), []) for x in g]
T1 = dict(WorkShirt=840, Trousers=560, Undershirt=130, Body=760, Head=1300, Teeth=240, GumsTongue=60, JawBone=50, JawMuscle=150, Hand_L=320, Hand_R=320, BareLeg_R=230, Toes_L=90, Ribs=110, ForearmBones_R=50, Nails_L=40, Nails_R=40, ToeNails_R=20, ToeNails_L=20, BrokenBoot_L=280, BootSole_L=60, Laces_L=60, Sock_L=40, Belt=130, Buckle=40, BeltEnd=40, IDBadge=30, Lanyard=60, Watch_L=80, Bandage_R=130, Rebar=60, ShirtCollar=200, Moss=130)
T2 = dict(WorkShirt=430, Trousers=250, Undershirt=70, Body=330, Head=520, Teeth=60, Hand_L=100, Hand_R=100, BareLeg_R=90, Toes_L=30, BrokenBoot_L=130, BootSole_L=30, Belt=40, IDBadge=12, Watch_L=30, Bandage_R=40, Rebar=20, ShirtCollar=100, Moss=60)
l1 = build(1, T1, 1, (grpB(*[(i,) for i in range(8)]), 2, 6), -.3); l2 = build(2, T2, 2, (grpB((0, 1, 2, 3), (4, 5, 6), (7,)), 1, 6), -.3); lods = [lod0, l1, l2]
for o in (l1, l2): activate(o); bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4); bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
for o in [l1, l2] + list(PC.values()): o.modifiers.clear(); x = o.modifiers.new("Armature", 'ARMATURE'); x.object = rig; o.parent = rig; o.matrix_parent_inverse = Matrix.Identity(4)
bpy.context.view_layer.update(); [o.select_set(False) for o in bpy.context.view_layer.objects if o]
for o in [rig] + lods: o.select_set(True)
bpy.context.view_layer.objects.active = rig; bpy.context.scene.render.fps, bpy.context.scene.render.fps_base = 30, 1.0; os.makedirs(OUTD, exist_ok=True)
bpy.ops.export_scene.fbx(filepath=OUTD + "/" + NAME + ".fbx", use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL', use_armature_deform_only=True, bake_anim=False, use_tspace=True, path_mode='RELATIVE')
for o in lods: o.hide_render = True; o.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "/" + NAME + "_v2.blend", compress=True)
