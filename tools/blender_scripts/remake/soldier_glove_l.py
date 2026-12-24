# md remake: a closed left glove for the dual pistols, as its own object. args: <in folder with SK_Player_Soldier_v2.blend> <out folder>
# The left glove is already a loose piece of every LOD. It moves out, unchanged, into SK_Player_Soldier_GloveL_Open_LOD0..2; the closed right glove, mirrored (the rest
# pose is an exact mirror), becomes SK_Player_Soldier_GloveL_Closed_LOD0..2: same material, the right glove's UVs, all weight on LeftHand. Show one of the two, never both.
# Socket_Weapon_L_Pistol moves to the mirror of the right pistol hold. Everything else is untouched (checked at the end, corner by corner).
import os, collections, numpy as np
RD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; IN_, OUT_ = SCRIPT_ARGS[:2]; assert "Assets" not in OUT_
_s = open(RD + "soldier_sockets.py", encoding="utf-8").read(); _a = _s.index("def hold_socket"); _b = _s.index('hold_socket("Right", KRP)'); _c = _s.index("for o in vl.objects: o.select_set(False)")
exec(_s[:_a]); exec(_s[_a:_b]); COL = bpy.data.objects[NAME + "_LOD0"].users_collection[0]
def pieces(m):
    """loose pieces, welded by position (UV seams do not split them): a label per vertex"""
    par = list(range(len(m.vertices))); at = {}
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for e in m.edges: par[f(e.vertices[0])] = f(e.vertices[1])
    for v in m.vertices: k = tuple(round(c, 5) for c in v.co); par[f(v.index)] = f(at.setdefault(k, v.index))
    return np.array([f(i) for i in range(len(par))])
def corners(o):
    m = o.data; uv = np.empty(len(m.loops) * 2, np.float32); m.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); W = [tuple(sorted((o.vertex_groups[g.group].name, round(g.weight, 4)) for g in v.groups)) for v in m.vertices]
    return collections.Counter(tuple(sorted((tuple(round(c, 4) + 0. for c in m.vertices[m.loops[l].vertex_index].co), tuple(round(float(c), 4) + 0. for c in uv[l]), tuple(round(c, 1) + 0. for c in m.corner_normals[l].vector), W[m.loops[l].vertex_index]) for l in p.loop_indices)) for p in m.polygons)
def cut(o, keep, name=None):
    """the faces in `keep` as a new object (name) or in place, with exactly the same corner normals"""
    m = o.data; n0 = [m.corner_normals[l].vector.copy() for p in m.polygons if keep[p.index] for l in p.loop_indices]; q = o if name is None else o.copy()
    if name: q.data = m.copy(); q.name = q.data.name = name; COL.objects.link(q)
    import bmesh; b = bmesh.new(); b.from_mesh(q.data); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[f for f in b.faces if not keep[f.index]], context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if name and not v.link_faces], context='VERTS'); b.to_mesh(q.data); b.free(); q.data.normals_split_custom_set(n0); q.data.update(); return q
new = []; result = {}
for i in range(3):
    o = bpy.data.objects[NAME + "_LOD%d" % i]; m = o.data; before = corners(o); lab = pieces(m); nf = collections.Counter(int(lab[p.vertices[0]]) for p in m.polygons); HX = {sd: o.vertex_groups[sd + "Hand"].index for sd in ("Left", "Right")}; pick = {}
    for sd in HX:
        only = {int(lab[v.index]) for v in m.vertices if any(g.group == HX[sd] and g.weight > .999 for g in v.groups)}; big = max(only, key=lambda k: nf[k]); pick[sd] = np.array([lab[p.vertices[0]] == big for p in m.polygons])
        if sd == "Left": tiny = {k for k in only if nf[k] <= 4}; pick[sd] |= np.array([int(lab[p.vertices[0]]) in tiny for p in m.polygons])                # loose thread ends, 1 mm
    op = cut(o, pick["Left"], NAME + "_GloveL_Open_LOD%d" % i); cl = cut(o, pick["Right"], NAME + "_GloveL_Closed_LOD%d" % i)
    c = cl.data; n = [c.corner_normals[l].vector.copy() for l in range(len(c.loops))]; co = np.empty(len(c.vertices) * 3, np.float32); c.vertices.foreach_get("co", co); co[::3] *= -1; c.vertices.foreach_set("co", co)
    order = {}                                                        # flip_normals turns the winding; the normals follow by (face, vertex)
    for p in c.polygons:
        for l in p.loop_indices: order[(p.index, c.loops[l].vertex_index)] = n[l]
    c.flip_normals(); ns = [None] * len(c.loops)
    for p in c.polygons:
        for l in p.loop_indices: v = order[(p.index, c.loops[l].vertex_index)]; ns[l] = (-v.x, v.y, v.z)
    c.normals_split_custom_set(ns); c.update(); g = cl.vertex_groups["RightHand"]; ids = list(range(len(c.vertices))); g.remove(ids); cl.vertex_groups["LeftHand"].add(ids, 1., 'REPLACE'); cut(o, ~pick["Left"]); new += [op, cl]
    result["LOD%d" % i] = dict(body_plus_open_equals_before=(corners(o) + corners(op)) == before, tris={q.name: sum(len(p.vertices) - 2 for p in q.data.polygons) for q in (o, op, cl)}, closed_facing=round(float(np.mean([np.dot(p.normal, c.corner_normals[p.loop_start].vector) for p in c.polygons])), 3))
hold_socket("Left", KLC); vl.update()
_t = _s[_c - _s[:_c][::-1].index("\n"):]; lods = [bpy.data.objects[NAME + "_LOD%d" % i] for i in range(3)] + new; crest = bpy.data.objects[NAME + "_Crest"]; socks = [o for o in bpy.data.objects if o.name.startswith("Socket_")]; hid = {o: (o.hide_get(), o.hide_render) for o in lods + [crest]}
_r = result; exec(_t); result = _r; result["objects"] = sorted(o.name for o in bpy.data.objects if o.name.startswith("SK_"))
