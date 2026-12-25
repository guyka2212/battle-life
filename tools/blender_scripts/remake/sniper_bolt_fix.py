# md remake: room for the moving bolt, cut into the finished SM_Wpn_Sniper (mt, 2026-12-25), so UVs, textures, sockets and every other face stay as they are. args: <SM_Wpn_Sniper_v2.blend from wpn_sniper_v2.py> <out folder>
#   raceway: lower edge z 42.5 -> 31 mm behind the locking notch; stock: channel around the bolt up to z 43.6 mm, y 102..178 mm; open edges of the barrel removed (slivers in its symmetry plane). New faces use a plain metal patch of the same atlas.
import bpy, bmesh, math, os, numpy as np
from mathutils import Matrix, Vector
SRC, OUTD = SCRIPT_ARGS[:2]; assert "Assets" not in OUTD; os.makedirs(OUTD, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=SRC); vl = bpy.context.view_layer; TD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"; result = {}
exec(open(TD + "_bl_common.py", encoding="utf-8").read())
body = bpy.data.objects["SM_Wpn_Sniper"]; me = body.data; me.calc_loop_triangles(); NM = [m.name for m in me.materials]; METAL = 1; n0 = len(me.polygons)
nn = me.attributes.new("nn", 'FLOAT_VECTOR', 'CORNER'); nn.data.foreach_set("vector", np.array([x.vector[:] for x in me.corner_normals], np.float32).ravel())
at = me.attributes.new("cutf", 'FLOAT', 'FACE'); names_ = [u.name for u in me.uv_layers]; UVA, UVT = me.uv_layers["UVMap"], me.uv_layers["UVTile"]
# a plain metal spot: the biggest metal triangle (in the atlas) on the raceway's inner faces
best = (0,)
for p in me.polygons:
    c = p.center
    if p.material_index == METAL and .008 < c.y < .10 and .004 < c.x < .0205 and .030 < c.z < .054:
        q = [Vector(UVA.data[i].uv) for i in p.loop_indices[:3]]; ar = abs((q[1] - q[0]).cross(q[2] - q[0])) / 2; per = sum((q[i] - q[i - 1]).length for i in range(3)); r = 2 * ar / max(per, 1e-9)
        if r > best[0]: l = [(q[1] - q[2]).length, (q[0] - q[2]).length, (q[0] - q[1]).length]; best = (r, (q[0] * l[0] + q[1] * l[1] + q[2] * l[2]) / sum(l))
result["metal patch inradius px"] = round(best[0] * 2048, 1); RAD, CEN = best[0] * .55, best[1]
def split(o):
    """indices of the vertices of every connected part"""
    m = o.data; w = np.arange(len(m.vertices)); e = np.empty(len(m.edges) * 2, np.int32); m.edges.foreach_get("vertices", e); e = e.reshape(-1, 2)
    while True:
        a = np.minimum(w[e[:, 0]], w[e[:, 1]]); k = w.copy(); np.minimum.at(k, e[:, 0], a); np.minimum.at(k, e[:, 1], a); k = k[k]
        if (k == w).all(): return w
        w = k
co = np.array([v.co[:] for v in me.vertices]); lab = split(body)
def part(lo, hi):
    """label of the part whose bounds match (mm)"""
    for c in np.unique(lab):
        p = co[lab == c] * 1000
        if abs(p[:, 1].min() - lo) < 2 and abs(p[:, 1].max() - hi) < 2: return c
    raise SystemExit("part not found")
def take(c):
    """part c as its own object, removed from the body"""
    o = body.copy(); o.data = me.copy(); bpy.context.scene.collection.objects.link(o)
    for ob, keep in ((o, True), (body, False)):
        bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); L_ = split(ob); target = L_ == (c if ob is o else c2[0]); bmesh.ops.delete(bm, geom=[v for v in bm.verts if target[v.index] != keep], context='VERTS'); bm.to_mesh(ob.data); bm.free()
    return o
def cutter(bm):
    m = bpy.data.meshes.new("cut"); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(m); bm.free(); [m.materials.append(x) for x in me.materials]; m.polygons.foreach_set("material_index", [METAL] * len(m.polygons)); a = m.uv_layers.new(name="UVMap"); b = m.uv_layers.new(name="UVTile")
    f = m.attributes.new("cutf", 'FLOAT', 'FACE'); f.data.foreach_set("value", [1.] * len(m.polygons)); k = m.attributes.new("nn", 'FLOAT_VECTOR', 'CORNER'); cc = sum((v.co for v in m.vertices), Vector()) / len(m.vertices); ex = max((v.co - cc).length for v in m.vertices)
    for p in m.polygons:
        ax = max(range(3), key=lambda j: abs(p.normal[j])); s = -p.normal                                    # the cut surface faces into the void
        for i in p.loop_indices:
            q = m.vertices[m.loops[i].vertex_index].co; d = (q - cc) / ex; uv = [(d.y, d.z), (d.x, d.z), (d.x, d.y)][ax]; a.data[i].uv = CEN + Vector(uv) * RAD; g = 1 if s[ax] >= 0 else -1; b.data[i].uv = [(q.y * 8 * g, q.z * 8), (-q.x * 8 * g, q.z * 8), (q.x * 8, q.y * 8 * g)][ax]
    o = bpy.data.objects.new("cut", m); bpy.context.scene.collection.objects.link(o); return o
def prism(prof, y0, y1):
    """(x, z) outline swept along Y"""
    bm = bmesh.new(); A = [bm.verts.new((x, y0, z)) for x, z in prof]; B = [bm.verts.new((x, y1, z)) for x, z in prof]; n = len(prof); bm.faces.new(A); bm.faces.new(B)
    for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    return cutter(bm)
def carve(o, c):
    m = o.modifiers.new("b", 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = c; dg = bpy.context.evaluated_depsgraph_get(); d = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = d; bpy.data.objects.remove(c, do_unlink=True)
rcv = part(-250.4, 106); c2 = [rcv]; R_ = take(rcv); stk_y = (102.5, 316)
co = np.array([v.co[:] for v in body.data.vertices]); lab = split(body); s_ = part(*stk_y); me = body.data; c2 = [s_]; K_ = take(s_)
carve(R_, prism([(.0040, .0310), (.0400, .0310), (.0400, .0440), (.0040, .0440)], .0236, .0997))
r = .0135; arc = [(r * math.cos(t), .030 + r * math.sin(t)) for t in np.linspace(0, math.pi, 13)]; carve(K_, prism([(r, .0165)] + arc + [(-r, .0165)], .0990, .1780))
for o in vl.objects: o.select_set(False)
for o in (R_, K_, body): o.hide_set(False); o.select_set(True)
vl.objects.active = body; bpy.ops.object.join(); me = body.data
# barrel: the open edges
bm = bmesh.new(); bm.from_mesh(me); lab = split(body); bar = None
for c in np.unique(lab):
    y = [v.co.y for v in bm.verts if lab[v.index] == c]
    if min(y) < -.879: bar = c
bm.verts.ensure_lookup_table(); vs = [v for v in bm.verts if lab[v.index] == bar]; result["barrel"] = {"open before": sum(1 for e in {e for v in vs for e in v.link_edges} if e.is_boundary)}
fl = [f for f in {f for v in vs for f in v.link_faces} if all(abs(v.co.x) < 1e-6 for v in f.verts)]; result["barrel"]["slivers in the symmetry plane removed"] = len(fl); bmesh.ops.delete(bm, geom=fl, context='FACES')      # left by the mirrored halves, inside the barrel
result["barrel"]["open after"] = sum(1 for e in {e for v in vs if v.is_valid for e in v.link_edges} if e.is_boundary)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(me); bm.free()
nm = np.empty(len(me.loops) * 3, np.float32); me.attributes["nn"].data.foreach_get("vector", nm); nm = nm.reshape(-1, 3); cf = np.empty(len(me.polygons), np.float32); me.attributes["cutf"].data.foreach_get("value", cf)
for p in me.polygons:
    if cf[p.index] > .5:
        for i in p.loop_indices: nm[i] = p.normal
    p.use_smooth = True
nm /= np.maximum(np.linalg.norm(nm, axis=1, keepdims=True), 1e-9); me.normals_split_custom_set(nm.tolist()); [me.attributes.remove(me.attributes[x]) for x in ("nn", "cutf")]
for x in [a.name for a in me.attributes if a.name in ("material_index_", "bool")]: me.attributes.remove(me.attributes[x])
result["triangles"] = [n0, len(me.polygons), "cut faces %d" % int((cf > .5).sum())]; result["uv layers"] = [u.name for u in me.uv_layers]; result["materials"] = [m.name for m in me.materials]
gobj = [body] + list(body.children_recursive); result["objects"] = [o.name for o in gobj]
for o in gobj: o.hide_set(False)
export_fbx(gobj, OUTD + "/SM_Wpn_Sniper.fbx")
for o in gobj:
    if o.type == 'MESH': o.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "/SM_Wpn_Sniper_v2_boltfix.blend", compress=True)
