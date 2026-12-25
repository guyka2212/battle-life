# md: shared kit for the draft monsters (Colossus, Brood). exec'd by colossus.py / brood.py after zsdf.py. Metres, front -Y, his left +X, up Z.
# A part = signed-distance field + colour function. It is meshed, reduced, then coloured per vertex: rgb = base colour, alpha = glow.
import bpy, math, os, time
from mathutils import Vector
COLL = None; PARTS_TRIS = {}
def lin(h): c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(F)
SK, SKD, DIRT, RAW, RAWD, BONE_, BONED, AMB, CLOTH, DENIM, RUST, MOSS_, WORM, HAIR_, GUM_ = map(lin, ("8d8a76", "4c4a40", "2b261f", "8e2a1e", "3f100c", "d3c6a4", "6f5f45", "ffae2e", "7a2b22", "34435a", "6b3d22", "4c5f22", "b98a7c", "1d1916", "5c1c1c"))
def mixc(a, b, t): t = np.clip(t, 0, 1); return a + (b - a) * (t[:, None] if np.ndim(t) else t)
def seg(P, a, b):
    a, b = V(*a), V(*b); ab = b - a; t = np.clip((P - a) @ ab / ab.dot(ab), 0, 1); return np.linalg.norm(P - (a + t[:, None] * ab), axis=1), t
def chain(P, pts, rad, k=.05):
    """smooth tube through points. returns distance and 0..1 position along it"""
    d = None; best = np.full(len(P), 1e9, F); s = np.zeros(len(P), F); n = len(pts) - 1
    for i in range(n):
        r, t = seg(P, pts[i], pts[i + 1]); e = r - (rad[i] + (rad[i + 1] - rad[i]) * t); s = np.where(e < best, (i + t) / n, s); best = np.minimum(best, e); d = e if d is None else smin(d, e, k)
    return d, s
def bez(pts, n):
    """smooth curve (Catmull-Rom) through points -> n points"""
    p = np.array([2 * np.array(pts[0]) - np.array(pts[1])] + list(pts) + [2 * np.array(pts[-1]) - np.array(pts[-2])], float); o = []
    for u in np.linspace(0, len(pts) - 1 - 1e-6, n): i = int(u); t = u - i; a, b, c, d = p[i:i + 4]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)
def fibres(P, a, b, n=9, seed=0):
    """muscle strands running a->b: -1..1"""
    ax, f, s = frame(V(*b) - V(*a), (0.13, -1, .21)); q = P - V(*a); an = np.arctan2(q @ s, q @ f); return np.sin(an * n + 2.6 * noise(P, 5, seed) + 1.3 * noise(P, 14, seed + 1))
def obj(name, v, faces, colour, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v], [], faces); me.update(); o = bpy.data.objects.new(name, me); COLL.objects.link(o); me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), smooth)); paint(o, colour); return o
def paint(o, colour, field=None):
    me = o.data; n = len(me.vertices); P = np.empty(n * 3, F); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3); N = np.empty(n * 3, F); me.vertex_normals.foreach_get("vector", N); N = N.reshape(-1, 3)
    c, g = colour(P, N) if callable(colour) else (np.tile(colour[0], (n, 1)), np.full(n, colour[1]))
    if field is not None:                                     # grime in the creases, paler edges
        for e, w in ((.02, .5), (.07, .6)): ao = np.clip(field((P + N * e).astype(F)) / e, 0, 1); c = c * (1 - w * (1 - ao) * (1 - np.clip(g, 0, 1)))[:, None]
    a = np.ones((n, 4), F); a[:, :3] = np.clip(c, 0, 1); a[:, 3] = np.clip(g, 0, 1); at = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT'); at.data.foreach_set("color", a.ravel()); me.materials.clear(); me.materials.append(MAT); PARTS_TRIS[o.name] = sum(len(p.vertices) - 2 for p in me.polygons)
def part(name, f, colour, lo, hi, h, tris):
    t0 = time.time(); v, q = mesh(f, lo, hi, h); assert len(v), name + " is empty"
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4)); me.update(calc_edges=True); o = bpy.data.objects.new(name, me); COLL.objects.link(o)
    if len(q) * 2 > tris: m = o.modifiers.new("d", 'DECIMATE'); m.ratio = tris / (len(q) * 2); dg = bpy.context.evaluated_depsgraph_get(); n = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = n; bpy.data.meshes.remove(me); n.name = name
    o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool)); paint(o, colour, f); print("PART", name, len(q) * 2, "->", PARTS_TRIS[name], round(time.time() - t0, 1), "s", flush=True); return o
def tubes(name, items, colour):
    """many swept tubes in one object. item = (points, radii, sides, flatness, flat direction)"""
    V_, Q_ = [], []
    for pts, rad, sides, flat, fd in items:
        p = np.asarray(pts, float); b = len(V_); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; s = np.asarray(fd, float)
        for i in range(len(p)):
            s = s - T[i] * s.dot(T[i]); s /= np.linalg.norm(s); u = np.cross(T[i], s)
            for j in range(sides): a = 2 * math.pi * j / sides; V_.append(p[i] + s * math.cos(a) * rad[i] + u * math.sin(a) * rad[i] * flat)
        for i in range(len(p) - 1):
            for j in range(sides): Q_.append((b + i * sides + j, b + i * sides + (j + 1) % sides, b + (i + 1) * sides + (j + 1) % sides, b + (i + 1) * sides + j))
        Q_.append(tuple(b + j for j in range(sides))[::-1]); Q_.append(tuple(b + (len(p) - 1) * sides + j for j in range(sides)))
    return obj(name, V_, Q_, colour)
def rag(rng, a, d, L, w, wob=.10, n=9, fd=(1, 0, 0), flat=.12):
    """one torn strip of skin or cloth hanging from a, first leaning along d"""
    a, d = np.array(a, float), np.array(d, float); u = np.linspace(0, 1, n); ph = rng.uniform(0, 6, 2)
    p = a + np.outer(np.minimum(u * 2, 1) ** .7, d) + np.outer(u, (0, 0, -L)) + np.stack([np.sin(u * 5 + ph[0]) * wob * u, np.sin(u * 4 + ph[1]) * wob * u, u * 0], 1) * L
    return p, w * (1 - u ** 1.6) * (1 + .35 * np.sin(u * 17 + ph[0])) + .003, 6, flat, fd
def links(pts, r, wire):
    """chain links along a curve"""
    out = []; p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = int(s[-1] / (r * 2.15)); at = lambda x: np.array([np.interp(x, s, p[:, i]) for i in range(3)])
    for i in range(n):
        x = (i + .5) * s[-1] / n; c = at(x); t = at(min(x + r, s[-1])) - at(max(x - r, 0)); t /= np.linalg.norm(t); a = np.cross(t, (0.2, 1, .1)); a /= np.linalg.norm(a); b = np.cross(t, a); q = a if i % 2 else b
        an = np.linspace(0, 2 * math.pi, 11); out.append((c + np.outer(np.cos(an) * r * 1.35, t) + np.outer(np.sin(an) * r * .8, q), [wire] * 11, 5, 1, np.cross(t, q)))
    return out
def boils(P, L_): return np.minimum.reduce([np.linalg.norm(P - V(*c), axis=1) - r for *c, r in L_])
def rig(name, bones):
    """draft skeleton: every limb, finger, worm and leg is its own chain. bones: name, head, tail, parent"""
    a = bpy.data.armatures.new(name); o = bpy.data.objects.new(name, a); COLL.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
    for n, h, t, p in bones:
        b = a.edit_bones.new(n); b.head, b.tail = Vector(map(float, h)), Vector(map(float, t))
        if p: b.parent = a.edit_bones[p]; b.use_connect = (b.head - b.parent.tail).length < 1e-4
    bpy.ops.object.mode_set(mode='OBJECT'); a.display_type = 'STICK'; o.show_in_front = True; return o
def start(name):
    global COLL, MAT
    COLL = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(COLL); MAT = bpy.data.materials.new("M_Draft_Monster"); MAT.use_nodes = True; nt = MAT.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"
    m = nt.nodes.new("ShaderNodeMath"); m.operation = 'MULTIPLY'; m.inputs[1].default_value = 5; tc = nt.nodes.new("ShaderNodeTexCoord"); n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 9; n1.inputs["Detail"].default_value = 9; n1.inputs["Roughness"].default_value = .68; nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])      # draft surface: pores, blotches
    rp = nt.nodes.new("ShaderNodeMapRange"); rp.inputs["From Min"].default_value = .32; rp.inputs["From Max"].default_value = .68; rp.inputs["To Min"].default_value = .38; rp.inputs["To Max"].default_value = 1.25; nt.links.new(n1.outputs[0], rp.inputs[0]); vm = nt.nodes.new("ShaderNodeVectorMath"); vm.operation = 'SCALE'; nt.links.new(a.outputs[0], vm.inputs[0]); nt.links.new(rp.outputs[0], vm.inputs["Scale"]); nt.links.new(vm.outputs[0], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = .03; nt.links.new(n1.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); nt.links.new(a.outputs[0], b.inputs["Emission Color"]); nt.links.new(a.outputs[1], m.inputs[0]); nt.links.new(m.outputs[0], b.inputs["Emission Strength"]); b.inputs["Roughness"].default_value = .62
def finish(path, name):
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for o in COLL.objects:
        if o.type == 'MESH' and "Worm" not in o.name: c = np.array([v.co for v in o.data.vertices]); lo, hi = np.minimum(lo, c.min(0)), np.maximum(hi, c.max(0))
    for m in list(bpy.data.materials):
        if m.users == 0: bpy.data.materials.remove(m)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    return dict(size_xyz=[round(float(x), 2) for x in hi - lo], low=[round(float(x), 2) for x in lo], high=[round(float(x), 2) for x in hi], tris=PARTS_TRIS, total=sum(PARTS_TRIS.values()), bones=sum(len(o.data.bones) for o in COLL.objects if o.type == 'ARMATURE'))
