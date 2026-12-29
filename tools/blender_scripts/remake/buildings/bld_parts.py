# md remake buildings: part library. Every part is one closed solid (prism, profile, ring, pipe, chunk) with chamfered worn rims; UVs go into the shared 4 x 4 sheet of bld_tex.py at 2 m per cell.
# Outside of a wall = Blender -Y, inside = +Y. "o" = distance outwards from the wall's middle line. Load with exec(); needs bpy, bmesh, np, math, random.
import bpy, bmesh, math, random, os, numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
ARM, ARD, MET, CON, LIN, WNS, FLR, ROF, ACC, BRK, REC, RST, VNT, LEF, DEC, MOS = range(16); LGT = 40; WRM = 41; EDGE = 16      # material index = cell, + EDGE = worn rim strip, 40 = blue light outside, 41 = warm light inside
FR = dict(out=(Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0))), inn=(Vector((-1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))), up=(Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))), along=(Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))))
def area(p): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2
def inset(p, d):
    n = len(p); out = []
    for i in range(n):
        a, b, c = Vector(p[i - 1]), Vector(p[i]), Vector(p[(i + 1) % n]); e, f = (b - a).normalized(), (c - b).normalized(); m = Vector((-e.y, e.x)); k = Vector((-f.y, f.x)); s = m + k; out.append(tuple(b + s * (d / max(.3, 1 + m.dot(k)))))
    return out
class Kit:
    def __init__(s, lod=0, seed=1): s.fit = False; s.lod, s.P, s.rnd = lod, [], random.Random(seed)            # P: list of dict(v, f, m, uv={face: [(u,v)..]} , xf)
    def raw(s, v, f, m, uv=None, tag=""): s.P.append(dict(v=[Vector(q) for q in v], f=f, m=m, uv=uv or {}, tag=tag, nr=None)); return s.P[-1]
    def prism(s, pts, n0, n1, cell, fr="out", b=.018, bb=0., side=None, back=None, at=None, decal=None, tag=""):
        """polygon pts (world x,z for out/inn; x,y for up; y,z for along) pushed from depth n0 to n1 along the frame's normal; b = chamfer of the n1 rim, bb = chamfer of the n0 rim"""
        U, V, N = FR[fr] if at is None else at; p = [(-x, y) for x, y in pts] if fr == "inn" and at is None else [tuple(q) for q in pts]
        if area(p) < 0: p = p[::-1]
        if s.lod >= 1: b = bb = 0.
        side = cell if side is None else side; back = side if back is None else back; n = len(p); rings = []; w = lambda q, d: U * q[0] + V * q[1] + N * d
        if bb: rings.append((inset(p, bb), n0))
        rings.append((p, n0 + bb)); rings.append((p, n1 - b))
        if b: rings.append((inset(p, b), n1))
        v = [w(q, d) for r, d in rings for q in r]; f = [list(range(n))[::-1]]; m = [back]; kinds = ([1] if bb else []) + [0] + ([1] if b else [])
        for k, bev in enumerate(kinds):
            for i in range(n): j = (i + 1) % n; q = [k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i]; f.append(q if not (bev and k == 0 and bb) else q[2:] + q[:2]); m.append((cell if bev else side) + (EDGE if bev and cell < 16 else 0))
        f.append([len(rings) * n - n + i for i in range(n)]); m.append(cell); uv = {}
        if decal: xs = [q[0] for q in rings[-1][0]]; ys = [q[1] for q in rings[-1][0]]; u0, v0, u1, v1 = decal; uv[len(f) - 1] = [((u0 + (q[0] - min(xs)) / (max(xs) - min(xs)) * (u1 - u0)) / 2, (v0 + (q[1] - min(ys)) / (max(ys) - min(ys)) * (v1 - v0)) / 2) for q in rings[-1][0]]
        return s.raw(v, f, m, uv, tag)
    def rect(s, x0, z0, x1, z1, n0, n1, cell, fr="out", c=0., **k):                              # rectangle, c = cut corners
        c = 0. if s.lod and c <= .06 else c; p = [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)] if c else [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; return s.prism(p, n0, n1, cell, fr, **k)
    def prof(s, pts, x0, x1, cell, b=.012, inside=False, **k): sg = 1 if inside else -1; return s.prism([(sg * o, z) for o, z in pts], x0, x1, cell, "along", b=b, bb=b, **k)   # (o, z) profile along x
    def ring(s, outer, inner, n0, n1, cell, fr="out", b=.02, side=None, tag=""):                 # closed frame round a hole; outer and inner have the same number of points
        U, V, N = FR[fr]; f2 = (lambda p: [(-x, y) for x, y in p]) if fr == "inn" else list; o, i = f2(outer), f2(inner)
        if area(o) < 0: o = o[::-1]; i = i[::-1]
        if s.lod >= 1: b = 0.
        side = cell if side is None else side; n = len(o); oi, ii = (inset(o, b), inset(i, -b)) if b else (o, i); w = lambda q, d: U * q[0] + V * q[1] + N * d; L = [(o, n0 + b), (o, n1 - b), (oi, n1), (ii, n1), (i, n1 - b), (i, n0 + b), (ii, n0), (oi, n0)]; K = [side, cell + EDGE, cell, cell + EDGE, side, cell + EDGE, cell, cell + EDGE]
        if not b: L = [L[0], L[1], L[4], L[5]]; K = [side, cell, side, cell]
        v = [w(q, d) for r, d in L for q in r]; f = []; m = []; R = len(L)
        for k in range(R):
            for a in range(n): c = (a + 1) % n; k2 = (k + 1) % R; f.append([k * n + a, k * n + c, k2 * n + c, k2 * n + a]); m.append(K[k])
        return s.raw(v, f, m, None, tag)
    def pipe(s, pts, r, cell=MET, seg=8, tag=""):                                                # tube along points
        P = [Vector(p) for p in pts]; seg = seg if s.lod == 0 else 4 if seg > 6 else 3; v = []; f = []; up = Vector((0, 0, 1)); D = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized() for i in range(len(P))]; a = D[0].cross(up if abs(D[0].z) < .9 else Vector((1, 0, 0))).normalized()
        for p, d in zip(P, D): a = (a - d * a.dot(d)).normalized(); c = d.cross(a); v += [p + (a * math.cos(2 * math.pi * k / seg) + c * math.sin(2 * math.pi * k / seg)) * r for k in range(seg)]
        for i in range(len(P) - 1): f += [[i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k] for k in range(seg)]
        f += [list(range(seg))[::-1], [(len(P) - 1) * seg + k for k in range(seg)]]; return s.raw(v, f, [cell] * len(f), None, tag)
    def bolts(s, pts, n1, fr="out", r=.016, h=.008, cell=MET):
        if s.lod: return
        for x, z in pts: s.prism([(x + r * math.cos(a * math.pi / 3), z + r * math.sin(a * math.pi / 3)) for a in range(6)], n1 - .01, n1 + h, cell, fr, b=.004, tag="bolt")
    def chunk(s, c, sz, cell=BRK):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); R = Matrix.Rotation(s.rnd.uniform(0, 6), 3, Vector((s.rnd.uniform(-1, 1), s.rnd.uniform(-1, 1), .3)).normalized())
        for v in bm.verts: q = Vector([max(-.72, min(.72, x)) for x in v.co]) * s.rnd.uniform(.8, 1.1); v.co = R @ Vector((q.x * sz[0], q.y * sz[1], q.z * sz[2])) + Vector(c)
        s.raw([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], [cell] * len(bm.faces)); bm.free()
    def quad(s, pts, cell, n, uv=None, tag="q"):                                                 # one open face looking towards n (far detail levels)
        p = [Vector(q) for q in pts]; c = sum(((b - p[0]).cross(d - p[0]) for b, d in zip(p[1:], p[2:])), Vector())
        if c.dot(Vector(n)) < 0: p = p[::-1]; uv = uv[::-1] if uv else None
        return s.raw(p, [list(range(len(p)))], [cell], {0: uv} if uv else None, tag)
    def run(s, x0, x1, a, b, cell, inside=False):                                                # strip along x between the profile points a and b = (o, z)
        g = 1 if inside else -1; q = [(x0, g * a[0], a[1]), (x1, g * a[0], a[1]), (x1, g * b[0], b[1]), (x0, g * b[0], b[1])]; d = Vector((0, g * (b[1] - a[1]), -(b[0] - a[0]))) if abs(b[1] - a[1]) > 1e-6 else Vector((0, 0, 1)); return s.quad(q, cell, d if d.length else (0, g, 0))
    def move(s, i0, M):
        for p in s.P[i0:]: p["v"] = [M @ v for v in p["v"]]
    def cut(s, polys, tags=None):                                                                # tear a ragged hole through parts: polys(part) -> outline in (x, z) or None; torn faces become broken concrete or bare metal
        for i, p in enumerate(s.P):
            o = polys(p)
            if not o: continue
            c = Kit(1); c.prism(o[0], -1, 1, o[1], o[2] if len(o) > 2 else "out"); A, B = tomesh([p], "a"), tomesh(c.P, "b"); md = A.modifiers.new("b", "BOOLEAN"); md.object = B; md.operation = "DIFFERENCE"; md.solver = "EXACT"; me = bpy.data.meshes.new_from_object(A.evaluated_get(bpy.context.evaluated_depsgraph_get())); q = dict(v=[v.co.copy() for v in me.vertices], f=[list(f.vertices) for f in me.polygons], m=[MATS.index(me.materials[f.material_index].name.split(".")[0]) for f in me.polygons], uv={}, tag=p["tag"], nr=None)
            for ob in (A, B): bpy.data.objects.remove(ob)
            s.P[i] = q
        s.P = [p for p in s.P if p["f"]]
MATS = ["_%d" % i for i in range(42)]
def tomesh(parts, name):
    me = bpy.data.meshes.new(name); v = []; f = []; m = []; used = sorted({k for p in parts for k in p["m"]})
    for p in parts: b = len(v); v += p["v"]; f += [[b + i for i in q] for q in p["f"]]; m += [used.index(k) for k in p["m"]]
    me.from_pydata(v, [], f)
    for k in used: me.materials.append(bpy.data.materials.get(MATS[k]) or bpy.data.materials.new(MATS[k]))
    me.polygons.foreach_set("material_index", m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); return o
V0, V1 = .105, 1.975                                                                             # usable field of a cell in metres
def uvframe(n):
    if abs(n.z) > .8: return Vector((1, 0, 0)), Vector((0, 1, 0)) * (1 if n.z > 0 else -1)
    u = Vector((0, 0, 1)).cross(n).normalized(); return u, n.cross(u)
def finish(kit, name, mats, uvs=True):
    """all parts -> one mesh object with atlas UVs. Faces larger than a cell are cut on the cell borders (through the whole part, so it stays closed)."""
    R = kit.rnd; out = bmesh.new(); uvl = out.loops.layers.uv.new("UVMap"); nrl = out.verts.layers.float_vector.new("nr")
    for p in kit.P:
        bm = bmesh.new(); L = bm.loops.layers.uv.new("UVMap"); nl = bm.verts.layers.float_vector.new("nr"); vs = [bm.verts.new(v) for v in p["v"]]; [vs[i].__setitem__(nl, v) for i, v in enumerate(p["nr"] or [])]; key = {}; fixed = bm.faces.layers.int.new("fx"); grp = bm.faces.layers.int.new("gr"); bm.verts.ensure_lookup_table(); G = {}
        for i, (q, m) in enumerate(zip(p["f"], p["m"])):
            try: f = bm.faces.new([vs[j] for j in q])
            except ValueError: continue
            f.material_index = m
            if i in p["uv"]:
                f[fixed] = 1; cx, cy = m % 4, m // 4
                for l, (u, v) in zip(f.loops, p["uv"][i]): l[L].uv = ((cx + u) / 4, (cy + v) / 4)
        bm.normal_update(); W = {}; cuts = []; half = R.choice((0., 1.)) if not kit.lod else 0.                            # long faces of one part share their cut lines
        for f in bm.faces:
            m = f.material_index
            if f[fixed] or m >= LGT: continue
            n = f.normal
            if m >= EDGE:                                                                        # worn rim: longest edge = along, v 0 at the outer side
                l = max(f.loops, key=lambda l: l.edge.calc_length()); a = (l.link_loop_next.vert.co - l.vert.co).normalized(); up = n.cross(a); k = ("e", tuple(round(x, 2) for x in a), tuple(round(x, 2) for x in n), round(f.calc_center_median().dot(up), 3))
            else: a, up = uvframe(n); k = ("f", m, tuple(round(x, 1) for x in n))
            G.setdefault(k, [a, up, []])[2].append(f); W[f] = k
        for j, (k, (a, up, fs)) in enumerate(G.items()):
            us = [v.co.dot(a) for f in fs for v in f.verts]; ws = [v.co.dot(up) for f in fs for v in f.verts]; du, dw = max(us) - min(us), max(ws) - min(ws)
            su = 2 / du if du > 2.001 and (kit.fit or kit.lod == 1 and k[1] not in (ARM, ARD)) and du < (4.6, 4.6, 6.6)[kit.lod] else 1.; H = V1 - V0; sw = H / dw if kit.lod and k[0] == "f" and H < dw <= (0, 2.2, 4.4)[kit.lod] * H else 1.; du *= su      # far detail levels may stretch the texture a little instead of cutting the face
            ou = R.uniform(0, max(0, 2 - du)) - min(us) * su if du <= 2.001 else half - min(us)
            if k[0] == "e": ow = None
            else:
                ow = R.uniform(0, H - dw) - min(ws) if dw <= H else -min(ws) * sw
                if dw > H and sw == 1: cuts += [(up, t * H - ow) for t in range(1, int(dw / H) + 2)]
            if du > 2.001: cuts += [(a, 2 * t - ou) for t in range(int(math.floor((min(us) + ou) / 2)) + 1, int(math.floor((max(us) + ou) / 2)) + 1)]
            G[k] = (a * su, up * sw, ou, ow, min(ws), dw)
            for f in fs: f[grp] = j + 1
        KEY = list(G)
        for d, t in cuts: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=d * t, plane_no=d, dist=1e-5)
        for f in bm.faces:
            if f[fixed] or f.material_index >= LGT or not f[grp]: continue
            a, up, ou, ow, w0, dw = G[KEY[f[grp] - 1]]; m = f.material_index % 16; cx, cy = m % 4, m // 4; c = f.calc_center_median(); cu = math.floor((c.dot(a) + ou) / 2) * 2
            for l in f.loops:
                u = min(1.997, max(.003, l.vert.co.dot(a) + ou - cu))
                if ow is None: v = .004 + .040 * (l.vert.co.dot(up) - w0) / max(dw, 1e-4)
                else: H = V1 - V0; t = l.vert.co.dot(up) + ow; b = math.floor((c.dot(up) + ow) / H); r = min(H, max(0, t - b * H)); v = V0 + (r if b % 2 == 0 else H - r)
                l[L].uv = ((cx + u / 2) / 4, (cy + v / 2) / 4)
        for f in bm.faces:                                                                         # light strips: a small bright field in the sign cell of the sheet, lit by the emission map
            if f.material_index >= LGT:
                a, up = uvframe(f.normal); c = f.calc_center_median(); x0 = 1.55 if f.material_index == LGT else 1.84; r = max(l.vert.co.dot(d) - c.dot(d) for l in f.loops for d in (a, up)); r = max(r, 1e-3)
                for l in f.loops: q = l.vert.co - c; l[L].uv = ((2 + (x0 + .08 * q.dot(a) / r) / 2) / 4, (3 + (1.74 + .08 * q.dot(up) / r) / 2) / 4)
            f.material_index = 0
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY"); me = bpy.data.meshes.new("t"); bm.to_mesh(me); bm.free(); out.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); out.to_mesh(me); out.free()
    for m in mats: me.materials.append(m)
    n = np.zeros(len(me.vertices) * 3, np.float32); me.attributes["nr"].data.foreach_get("vector", n); n = n.reshape(-1, 3)
    if np.abs(n).max(initial=0) > 0:                                                               # leaves carry their own soft normals; a zero vector keeps the normal face shading
        vi = np.zeros(len(me.loops), int); me.loops.foreach_get("vertex_index", vi); me.normals_split_custom_set(n[vi].tolist())
    me.attributes.remove(me.attributes["nr"])
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def kitmats(tex, style=""):
    def im(k, d): i = bpy.data.images.load(tex + "/T_Bld_Kit_%s.png" % k, check_existing=True); i.colorspace_settings.name = "Non-Color" if d else "sRGB"; i.alpha_mode = "CHANNEL_PACKED"; return i
    n = "M_Bld_Kit" + ("_" + style if style else ""); m = bpy.data.materials.get(n)
    return [m or hdrp_mat(n, im((style + "_" if style else "") + "BaseColor", 0), im("MaskMap", 1), im("Normal", 1), emis_img=im("Emission", 0), emis_strength=6.)]
