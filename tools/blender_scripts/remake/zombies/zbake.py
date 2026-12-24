# md remake: distance fields -> game mesh + maps. Low mesh = Blender decimate + smart UV; maps are sampled per texel straight
# from the same field (position is pushed along the low normal onto the true surface), so there is no cage or ray leakage.
import bpy, bmesh, math, time, os
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
def mesh_obj(name, v, q, coll):
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(F).ravel()); n = q.shape[1]
    me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, n)); me.update(calc_edges=True)
    o = bpy.data.objects.new(name, me); coll.objects.link(o); return o
def arr(me, what, attr, k, dt=F): a = np.empty(len(getattr(me, what)) * k, dt); getattr(me, what).foreach_get(attr, a); return a.reshape(-1, k) if k > 1 else a
def activate(o):
    bpy.context.view_layer.update()
    for x in list(bpy.context.view_layer.objects):
        if x: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
def low_part(name, v, q, target, half, coll, cull=None, snap=None):
    """dense quads -> decimated triangles; symmetric parts keep only the +X half; faces nobody can see are dropped"""
    c = v[q].mean(1)
    if half: k = (v[q][:, :, 0].max(1) > 0); q = q[k]; c = c[k]
    if cull is not None:
        nrmv = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]]); nrmv /= np.maximum(np.linalg.norm(nrmv, axis=1, keepdims=True), 1e-12); k = ~cull(c, nrmv)
        if k.sum() > 200: q = q[k]
    u, inv = np.unique(q, return_inverse=True); o = mesh_obj(name, v[u], inv.reshape(q.shape).astype(np.int32), coll); me = o.data
    if half:
        bm = bmesh.new(); bm.from_mesh(me); g = bm.verts[:] + bm.edges[:] + bm.faces[:]; bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True, dist=2e-5); bm.to_mesh(me); bm.free()
    full = 2 if half else 1; tris = sum(len(p.vertices) - 2 for p in me.polygons); m = o.modifiers.new("d", 'DECIMATE'); m.ratio = min(1, target / full / tris); m.use_collapse_triangulate = True
    m2 = o.modifiers.new("t", 'TRIANGULATE'); dg = bpy.context.evaluated_depsgraph_get(); lme = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = lme; bpy.data.meshes.remove(me); lme.name = name
    bm = bmesh.new(); bm.from_mesh(lme)
    if half:
        for w in bm.verts:
            if abs(w.co.x) < 4e-4 and w.is_boundary: w.co.x = 0
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.delete(bm, geom=[w for w in bm.verts if not w.link_faces], context='VERTS'); bm.to_mesh(lme); bm.free(); return o
def unwrap(objs, weights, margin=.0013, angle=70):
    """smart UV per piece, texel density x weight, then one packed atlas"""
    for o in objs:
        o.data.uv_layers.new(name="UVMap"); activate(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0, area_weight=.3, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        me = o.data; uv = np.empty(len(me.loops) * 2, F); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 3, 2); co = arr(me, "vertices", "co", 3)[arr(me, "loops", "vertex_index", 1, np.int32)].reshape(-1, 3, 3)
        A3 = np.linalg.norm(np.cross(co[:, 1] - co[:, 0], co[:, 2] - co[:, 0]), axis=1).sum(); e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; A2 = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum()
        uv *= math.sqrt(A3 / max(A2, 1e-12)) * weights.get(o.name, 1); me.uv_layers[0].data.foreach_set("uv", uv.ravel())
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=margin, shape_method='CONCAVE', scale=True); bpy.ops.object.mode_set(mode='OBJECT')
def shade(o, half):
    """smooth, hard only where a UV seam and a real edge coincide; normals across x=0 stay in the mirror plane"""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv[0]
    for f in bm.faces: f.smooth = True
    for e in bm.edges:
        if len(e.link_loops) == 2:
            a, b = e.link_loops; sp = (a[uv].uv - b.link_loop_next[uv].uv).length > 1e-5 or (a.link_loop_next[uv].uv - b[uv].uv).length > 1e-5; e.smooth = not (sp and e.calc_face_angle(0) > math.radians(48))
    bm.to_mesh(me); bm.free(); n = np.array([c.vector for c in me.corner_normals], F)
    if half:
        vi = arr(me, "loops", "vertex_index", 1, np.int32); on = arr(me, "vertices", "co", 3)[vi][:, 0] == 0; n[on, 0] = 0
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); me.normals_split_custom_set(n.tolist())
def raster(uv, R):
    """uv (T,3,2) -> per covered texel: triangle id + barycentrics"""
    tid = np.full((R, R), -1, np.int32); bc = np.zeros((R, R, 3), F); p = uv * R - .5
    for i, t in enumerate(p):
        x0, y0 = np.floor(t.min(0) - .01).astype(int); x1, y1 = np.ceil(t.max(0) + .01).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, R - 1), min(y1, R - 1)
        a, b, c = t; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9 or x1 < x0 or y1 < y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); w1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d; w0 = 1 - w1 - w2
        e = -.6 / max(np.sqrt(abs(d)), 1); k = (w0 >= e) & (w1 >= e) & (w2 >= e); sub = tid[y0:y1 + 1, x0:x1 + 1]; k &= (sub < 0) | ((w0 >= 0) & (w1 >= 0) & (w2 >= 0)); sub[k] = i; bc[y0:y1 + 1, x0:x1 + 1][k] = np.stack([w0, w1, w2], -1)[k]
    return tid, bc
E4 = np.array([(1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)], F)
def sample(f, paint, micro, P, N, ts):
    """push onto the surface; return normal, slot, convexity, fine occlusion"""
    P0 = P; t = np.zeros(len(P), F)
    for _ in range(7): t = np.clip(t - .85 * f(P0 + N * t[:, None]), -.0045 * ts, .0045 * ts)
    P = P0 + N * t[:, None]; s = paint(P + 0).astype(np.int32); G = np.zeros((len(P), 3), F); cv = np.zeros(len(P), F); e = .00035 * ts; r = .0014 * ts; c0 = f(P)
    for d in E4: G += d * (f(P + d * e) - micro(P + d * e, s))[:, None]; cv += f(P + d * r)
    n = G / np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9); bad = (n * N).sum(1) < .05; n[bad] = N[bad]; cv = (cv / 4 - c0) / r; g = N
    ao = np.minimum(np.clip((f(P + n * .005 * ts) - c0) / (.005 * ts), 0, 1), .25 + np.clip((f(P + n * .014 * ts) - c0) / (.014 * ts), 0, 1)); return P, n, s, cv, ao
def bake_fields(objs, parts, micro, RES, SS, ts=1.0, log=None):
    """all pieces -> dict of (RES*SS)^2 texel arrays"""
    R = RES * SS; out = dict(mask=np.zeros((R, R), bool), slot=np.zeros((R, R), np.int8), n=np.zeros((R, R, 3), F), cv=np.zeros((R, R), F), ao=np.ones((R, R), F), P=np.zeros((R, R, 3), F), N=np.zeros((R, R, 3), F), part=np.full((R, R), -1, np.int16))
    for k, o in enumerate(objs):
        t0 = time.time(); me = o.data; me.calc_tangents(); vi = arr(me, "loops", "vertex_index", 1, np.int32); co = arr(me, "vertices", "co", 3)[vi].reshape(-1, 3, 3); nl = np.array([c.vector for c in me.corner_normals], F).reshape(-1, 3, 3)
        tl = arr(me, "loops", "tangent", 3).reshape(-1, 3, 3); sg = arr(me, "loops", "bitangent_sign", 1).reshape(-1, 3); uv = np.empty(len(me.loops) * 2, F); me.uv_layers[0].data.foreach_get("uv", uv); me.free_tangents()
        tid, bc = raster(uv.reshape(-1, 3, 2), R); yx = np.argwhere(tid >= 0); T = tid[yx[:, 0], yx[:, 1]]; b = np.clip(bc[yx[:, 0], yx[:, 1]], 0, 1); b /= b.sum(1, keepdims=True)
        f, paint = parts[k]
        for I in np.array_split(np.arange(len(yx)), max(1, len(yx) // 600000 + 1)):
            t, w = T[I], b[I][:, :, None]; P = (co[t] * w).sum(1); N = (nl[t] * w).sum(1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); TA = (tl[t] * w).sum(1); BT = np.cross(N, TA) * sg[t][:, :1]
            Q, n, s, cv, ao = sample(f, paint, micro, P, N, ts); M = np.stack([TA, BT, N], 1); y, x = yx[I, 0], yx[I, 1]
            det = np.linalg.det(M); M[np.abs(det) < 1e-3] = np.eye(3); tn = np.linalg.solve(M.transpose(0, 2, 1), n[:, :, None])[:, :, 0]; tn[:, 2] = np.maximum(tn[:, 2], .05); tn /= np.linalg.norm(tn, axis=1, keepdims=True)
            out["mask"][y, x] = True; out["slot"][y, x] = s; out["n"][y, x] = tn; out["cv"][y, x] = cv; out["ao"][y, x] = ao; out["P"][y, x] = Q; out["N"][y, x] = N; out["part"][y, x] = k
        if log is not None: log[o.name] = [len(me.polygons), len(yx), round(time.time() - t0, 1)]
    return out
def down(a, mask, SS):
    """coverage-weighted downsample"""
    R = a.shape[0] // SS; m = mask.reshape(R, SS, R, SS).astype(F); w = m.sum((1, 3)); s = (a.reshape(R, SS, R, SS, -1) * m[..., None]).sum((1, 3)); return s / np.maximum(w, 1)[..., None], w > 0
def dilate(a, m, n=10):
    a = a.copy(); m = m.copy()
    for _ in range(n):
        acc = np.zeros_like(a); c = np.zeros(m.shape, F)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            mm = np.roll(m, (dy, dx), (0, 1)); acc += np.roll(a, (dy, dx), (0, 1)) * mm[..., None]; c += mm
        k = ~m & (c > 0); a[k] = acc[k] / c[k][:, None]; m |= k
    return a
def l2s(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def save_png(path, rgb, alpha=None, data=True):
    """rgb already in file encoding; stored as raw values"""
    H, Wd = rgb.shape[:2]; im = bpy.data.images.new(os.path.basename(path)[:-4], Wd, H, alpha=alpha is not None, is_data=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'
    a = np.ones((H, Wd, 4), F); a[..., :3] = np.clip(rgb, 0, 1)
    if alpha is not None: a[..., 3] = np.clip(alpha, 0, 1)
    im.pixels.foreach_set(a.ravel()); im.filepath_raw = path; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im); im = bpy.data.images.load(path); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; im.alpha_mode = 'CHANNEL_PACKED'; return im
def contact_ao(targets, occluders, RES, dist=.10, samples=24):
    """ambient occlusion between the assembled pieces (Cycles on the CPU, small map)"""
    sc = bpy.context.scene; e0 = sc.render.engine; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.light_settings.distance = dist
    im = bpy.data.images.new("ao", RES, RES, is_data=True); m = bpy.data.materials.new("aobake"); m.use_nodes = True; n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = im; m.node_tree.nodes.active = n
    old = []
    for o in targets: old.append((list(o.data.materials), arr(o.data, "polygons", "material_index", 1, np.int32))); o.data.materials.clear(); o.data.materials.append(m)
    first = True
    for o in targets: activate(o); bpy.ops.object.bake(type='AO', margin=6, use_clear=first); first = False
    a = np.empty(RES * RES * 4, F); im.pixels.foreach_get(a); sc.render.engine = e0
    for o, (ms, mi) in zip(targets, old):
        o.data.materials.clear()
        for x in ms: o.data.materials.append(x)
        o.data.polygons.foreach_set("material_index", mi); o.data.update()                          # clear() resets every face to slot 0
    return a.reshape(RES, RES, 4)[..., 0]
def upsample(a, k): return np.repeat(np.repeat(a, k, 0), k, 1)
def pbr(name, bc, msk, nor, emi=None, estr=3.0, blend_ao=True):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links.new
    def tex(i): t = nt.nodes.new("ShaderNodeTexImage"); t.image = i; return t
    if bc: L(tex(bc).outputs[0], b.inputs["Base Color"])
    tm = tex(msk); s = nt.nodes.new("ShaderNodeSeparateColor"); L(tm.outputs[0], s.inputs[0]); L(s.outputs[0], b.inputs["Metallic"]); i = nt.nodes.new("ShaderNodeMath"); i.operation = 'SUBTRACT'; i.inputs[0].default_value = 1; L(tm.outputs[1], i.inputs[1]); L(i.outputs[0], b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); L(tex(nor).outputs[0], nm.inputs["Color"]); L(nm.outputs[0], b.inputs["Normal"])
    if emi: L(tex(emi).outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = estr
    return m
def join_copy(objs, name, coll, mats=None):
    """copies of the pieces joined into one mesh (custom normals and weights kept)"""
    cp = []
    for o in objs: c = o.copy(); c.data = o.data.copy(); coll.objects.link(c); cp.append(c)
    activate(cp[0])
    for c in cp: c.select_set(True)
    bpy.ops.object.join(); j = cp[0]; j.name = j.data.name = name; return j
def lod_parts(parts, name, target, coll, keep):
    """decimate stops short on open borders, so aim lower until the real count fits"""
    aim_ = target
    for _ in range(6):
        o = lod_once(parts, name, aim_, coll, keep); n = len(o.data.polygons)
        if n <= target * 1.02: break
        aim_ *= target / n * .97; bpy.data.objects.remove(o, do_unlink=True)
    else: o = lod_once(parts, name, aim_, coll, keep)
    return o
def lod_once(parts, name, target, coll, keep):
    """each piece reduced on its own, so big flat armour keeps its planes; keep = {piece: weight in the budget}"""
    n = {o.name: len(o.data.polygons) for o in parts}; k_ = {o.name: next((v for a, v in keep.items() if a in o.name), 1.0) for o in parts}; r = target / sum(n.values()); full = lambda s: sum(min(1, s * k_[a]) * n[a] for a in n)
    lo, hi = 0.0, 1.0
    for _ in range(40): s = (lo + hi) / 2; lo, hi = (s, hi) if full(s) < target else (lo, s)
    cp = []; srcs = join_copy(parts, name + "_src", coll)
    for o in parts:
        c = o.copy(); c.data = o.data.copy(); c.modifiers.clear(); coll.objects.link(c); q = min(1, lo * k_[o.name])
        if q < 1: m = c.modifiers.new("d", 'DECIMATE'); m.ratio = q; m.use_collapse_triangulate = True; activate(c); bpy.ops.object.modifier_apply(modifier="d")
        cp.append(c)
    activate(cp[0])
    for c in cp: c.select_set(True)
    bpy.ops.object.join(); j = cp[0]; j.name = j.data.name = name; renormal(j, srcs); bpy.data.objects.remove(srcs, do_unlink=True); return j
def renormal(o, src):
    """the full model's normals on the reduced one, picked by position and facing"""
    me = o.data; n0 = np.array([c.vector for c in src.data.corner_normals], F); vi = arr(src.data, "loops", "vertex_index", 1, np.int32); co = arr(src.data, "vertices", "co", 3)[vi]; kd = KDTree(len(co))
    for i, c in enumerate(co): kd.insert(c, i)
    kd.balance(); me.normals_split_custom_set([(0, 0, 0)] * len(me.loops)); res = []
    for p in me.polygons:
        fn = p.normal.copy()
        for li in p.loop_indices: best = max(kd.find_n(me.vertices[me.loops[li].vertex_index].co, 8), key=lambda h: float(np.dot(n0[h[1]], fn)) - h[2] * 40); res.append(tuple(n0[best[1]]))
    me.normals_split_custom_set(res)
def lod(src, name, target, coll):
    o = src.copy(); o.data = src.data.copy(); o.modifiers.clear(); coll.objects.link(o); o.name = o.data.name = name; t = len(o.data.polygons); n0 = np.array([c.vector for c in o.data.corner_normals], F); vi = arr(o.data, "loops", "vertex_index", 1, np.int32); co = arr(o.data, "vertices", "co", 3)[vi]
    m = o.modifiers.new("d", 'DECIMATE'); m.ratio = target / t; m.use_collapse_triangulate = True; activate(o); bpy.ops.object.modifier_apply(modifier="d"); me = o.data
    kd = KDTree(len(co) // 1)
    for i, c in enumerate(co): kd.insert(c, i)
    kd.balance(); me.normals_split_custom_set([(0, 0, 0)] * len(me.loops)); fn = [p.normal.copy() for p in me.polygons]; res = []
    for p in me.polygons:
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co; best = max(kd.find_n(c, 6), key=lambda h: float(np.dot(n0[h[1]], fn[p.index])) - h[2] * 40); res.append(tuple(n0[best[1]]))
    me.normals_split_custom_set(res); return o
