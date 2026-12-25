# md remake: clean low versions of the pieces that decimation ruins (exec'd by wpn_rifle_lods.py). Belt rounds become prisms or flat strips, perforated / ribbed tubes become plain lathes.
# Every new face takes one point of the gun's own atlas (the centre of a LOD0 face of the same piece, slot and place), so all skins keep working. Works in Blender gun space, metres.
def islands(me):
    """vertex sets of the connected pieces"""
    p = list(range(len(me.vertices)))
    def f(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for e in me.edges: a, b = f(e.vertices[0]), f(e.vertices[1]); p[a] = b
    return np.array([f(i) for i in range(len(p))])
def gun_mesh(o):      # LOD0 object -> its mesh in gun space
    me = o.data.copy(); me.transform(o.matrix_world); return me
def pieces(me):
    lab = islands(me); co = np.array([v.co[:] for v in me.vertices]); return {int(l): (np.nonzero(lab == l)[0], co[lab == l].min(0) * 1000, co[lab == l].max(0) * 1000) for l in np.unique(lab)}
def find(me, y0, y1, z0=-999, z1=999, tol=4):
    """vertices of all pieces whose y (and z) range matches, mm"""
    return np.concatenate([i for i, lo, hi in pieces(me).values() if abs(lo[1] - y0) < tol and abs(hi[1] - y1) < tol and lo[2] > z0 and hi[2] < z1] or [np.zeros(0, int)])
class Low:
    def __init__(s, o): s.me = gun_mesh(o); s.uv = np.empty(len(s.me.loops) * 2, np.float32); s.me.uv_layers["UVMap"].data.foreach_get("uv", s.uv); s.uv = s.uv.reshape(-1, 2); s.names = [m.name.split(".")[0] for m in s.me.materials]; s.V, s.F, s.dead = [], [], np.zeros(len(s.me.vertices), bool); s.C = np.array([p.center[:] for p in s.me.polygons]); s.A = np.array([p.area for p in s.me.polygons]); s.S = np.array([p.material_index for p in s.me.polygons]); s.N = np.array([p.normal[:] for p in s.me.polygons])
    def pt(s, verts, slot, y0, y1, out=None):
        """atlas point: the largest LOD0 face of these vertices with this slot between two y values (optional: facing `out`)"""
        inn = np.zeros(len(s.me.vertices), bool); inn[verts] = True; k = np.array([inn[p.vertices[0]] for p in s.me.polygons]) & (s.S == s.names.index(slot)) & (s.C[:, 1] > y0) & (s.C[:, 1] < y1)
        if out is not None: k &= s.N @ np.array(out) > .5
        assert k.any(), (slot, y0, y1); i = int(np.argmax(np.where(k, s.A, -1))); return s.uv[list(s.me.polygons[i].loop_indices)].mean(0)
    def poly(s, pts, slot, uv, out):
        """one convex face, turned to look along `out`"""
        n = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0])); pts = pts if n @ np.array(out) > 0 else pts[::-1]; b = len(s.V); s.V += [tuple(p) for p in pts]; s.F.append((list(range(b, b + len(pts))), s.names.index(slot), uv))
    def lathe(s, prof, seg, x=0., z=0., phase=0.):
        """prof: [(y, r, slot, uv)]; each entry's look covers the band to the next point"""
        for (y0, r0, sl, uv), (y1, r1, *_) in zip(prof, prof[1:]):
            for i in range(seg):
                a, b = [2 * math.pi * (i + phase + q) / seg for q in (0, 1)]; f = lambda y, r, t: (x + math.cos(t) * r, y, z + math.sin(t) * r); m = (a + b) / 2; P = [f(y0, r0, a), f(y0, r0, b)] + ([f(y1, r1, b), f(y1, r1, a)] if r1 > 1e-6 else [f(y1, 0, a)])
                if r0 < 1e-6: P = P[1:]
                dy, dr = y1 - y0, r1 - r0; s.poly(P, sl, uv, (math.cos(m) * abs(dy), -dr * np.sign(dy), math.sin(m) * abs(dy)))
    def slab(s, pts, hw, slot, uv):
        """side profile (y, z), convex, both flanks and the rim"""
        c = np.mean(pts, 0)
        for sg in (1, -1): s.poly([(sg * hw, y, z) for y, z in pts], slot, uv, (sg, 0, 0))
        for (a, b), (e, f) in zip(pts, pts[1:] + pts[:1]): s.poly([(hw, a, b), (hw, e, f), (-hw, e, f), (-hw, a, b)], slot, uv, (0, (a + e) / 2 - c[0], (b + f) / 2 - c[1]))
    def drop(s, verts): assert len(verts), "piece not found"; s.dead[verts] = True
    def tris(s): return sum(len(f[0]) - 2 for f in s.F)
    def stripped(s, o):
        """copy of the LOD0 object without the dropped pieces"""
        c = o.copy(); c.data = o.data.copy(); bm = bmesh.new(); bm.from_mesh(c.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(s.dead)[0]], context='VERTS'); bm.to_mesh(c.data); bm.free(); return c
    def add(s, o, pivot):
        """join the new faces onto a decimated object (Blender axes, local to its pivot)"""
        if not s.F: return
        me = bpy.data.meshes.new("low"); me.from_pydata([tuple(Vector(v) - pivot) for v in s.V], [], [f[0] for f in s.F]); [me.materials.append(m) for m in o.data.materials]; u, t = me.uv_layers.new(name="UVMap"), me.uv_layers.new(name="UVTile")
        for p, (_, m, uv) in zip(me.polygons, s.F):
            p.material_index = m; p.use_smooth = False
            for l in p.loop_indices: u.data[l].uv = uv; t.data[l].uv = me.vertices[me.loops[l].vertex_index].co.yz * 8
        q = bpy.data.objects.new("low", me); sc.collection.objects.link(q); only(o); q.select_set(True); bpy.ops.object.join()
def lmg_low(L0, BD, k):
    """-> Low(body), Low(magazine) for LOD k of SM_Wpn_LMG"""
    b, m = Low(L0[BD]), Low(L0[BD + "_Mag"]); BRS, ACC, MET = "M_Wpn_Accent", "M_Wpn_Accent", "M_Wpn_Metal"
    PC = pieces(m.me); rnd = np.concatenate([i for i, lo, hi in PC.values() if hi[1] - lo[1] < 90]); m.drop(rnd); lowz = np.array([v.co.z for v in m.me.vertices])[rnd] < -.070; case, cop = m.pt(rnd[lowz], BRS, -.182, -.154), m.pt(rnd[lowz], BRS, -.2005, -.1885); link = m.pt(rnd[~lowz], MET, -.180, -.158)
    P = np.array(((.0200, -.0520), (.0235, -.0340), (.0290, -.0160), (.0330, .0020), (.0330, .0180), (.0290, .0310), (.0215, .0395))); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); T = np.linspace(0, d[-1], 9); CT = [(np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])) for t in T]      # belt path of lmg_parts.py
    RW = [(sg * .0245, -.0800 - j * .0125) for sg in (1, -1) for j in range(6)]
    for x, z in (CT[2:] if k == 1 else CT[2:]) + RW:
        sg = 1 if x > 0 else -1
        if k == 1: m.lathe([(-.1505, 0, BRS, case), (-.1505, .0047, BRS, case), (-.1860, .0047, BRS, cop), (-.2030, 0, BRS, cop)], 5, x, z)
        else: q = x + sg * .003; m.poly([(q, -.1505, z - .0046), (q, -.1860, z - .0046), (q, -.1860, z + .0046), (q, -.1505, z + .0046)], BRS, case, (sg, 0, 0)); m.poly([(q, -.1860, z - .0046), (q, -.2030, z), (q, -.1860, z + .0046)], BRS, cop, (sg, 0, 0))
    m.poly([(.0300, y, z) for y, z in ((-.1590, -.0300), (-.1790, -.0300), (-.1790, .0350), (-.1590, .0350))], MET, link, (1, 0, 0))      # links behind the rounds
    if k == 2:
        J, B, K = find(b.me, -617, -454), find(b.me, -740, -440), find(b.me, 100, 314); [b.drop(q) for q in (J, B, K)]; Z = .0301; BO = "M_Wpn_Body"; jb, jm, ja = b.pt(J, BO, -.598, -.467), b.pt(J, MET, -.62, -.598), b.pt(J, ACC, -.612, -.604); bm_, ba = b.pt(B, MET, -.70, -.60), b.pt(B, ACC, -.668, -.656)
        b.lathe([(-.4540, .0262, MET, jm), (-.4660, .0262, BO, jb), (-.5985, .0262, MET, jm), (-.5990, .0284, MET, jm), (-.6050, .0284, ACC, ja), (-.6110, .0284, MET, jm), (-.6170, .0284, MET, jm), (-.6170, .0140, MET, jm)], 8, 0, Z, .5)
        b.lathe([(-.6170, .0140, MET, bm_), (-.6570, .0150, ACC, ba), (-.6670, .0150, MET, bm_), (-.6780, .0140, MET, bm_), (-.6780, .0212, MET, bm_), (-.7396, .0212, MET, bm_), (-.7396, .0070, MET, bm_), (-.7200, 0, MET, bm_)], 8, 0, Z, .5)
        sm_, sb, sa = b.pt(K, MET, .24, .31), b.pt(K, BO, .13, .217), b.pt(K, ACC, .219, .237); b.lathe([(.1250, .0142, BO, sb), (.2190, .0142, BO, sb), (.2195, .0156, ACC, sa), (.2365, .0156, MET, sm_), (.2370, .0104, MET, sm_), (.3080, .0104, MET, sm_)], 8, 0, .0510, .5)
        b.slab([(.1020, .0560), (.1020, .0040), (.1120, .0040), (.1260, .0300), (.1260, .0620), (.1120, .0650)], .0215, MET, sm_)
    return b, m
def energy_low(L0, BD, k):
    """-> Low(body), Low(cell) for LOD k of SM_Wpn_EnergyRifle: wound cell for both LODs; coil line, core, emitter, capacitors and gauge for LOD2"""
    b, m = Low(L0[BD]), Low(L0[BD + "_Mag"]); BO, ME, AC, GL, GR = ["M_Wpn_" + q for q in ("Body", "Metal", "Accent", "Glow", "Grip")]
    def upright(L, prof, seg, y, ph=.5): n = len(L.V); L.lathe(prof, seg, 0, 0, ph); L.V[n:] = [(x, y - z, w) for x, w, z in L.V[n:]]      # a lathe whose axis is Z
    A = np.arange(len(m.me.vertices)); m.drop(A); g, me_, bo = m.pt(A, GL, -.14, -.08), m.pt(A, ME, -.14, -.08), m.pt(A, BO, -.14, -.08); ac = m.pt(A, AC, -.14, -.08); CY = -.113; q = 8 if k == 1 else 6; nw = 6 if k == 1 else 3; p = .074 / nw; W_ = []
    for i in range(nw): z = -.050 - i * p; W_ += [(z, .0162, GL, g), (z - p * .62, .0162, ME, me_), (z - p * .81, .0195, ME, me_)]
    upright(m, [(-.0130, .0, ME, me_), (-.0130, .0222, ME, me_), (-.0425, .0225, AC, ac), (-.0475, .0225, ME, me_), (-.0500, .0225, ME, me_)] + W_ + [(-.1240, .0162, BO, bo), (-.1240, .0225, BO, bo), (-.1490, .0225, BO, bo), (-.1500, 0, BO, bo)], q, CY)
    if k == 1:
        for sx in (1, -1):
            for sy in (1, -1):
                u, v = np.array((sx, sy)) * .7071, np.array((-sx * 0 - sy, sx)) * .7071; c = np.array((0, CY)); f = [c + u * r + v * w for r, w in ((.0225, -.003), (.0225, .003), (.0160, .003), (.0160, -.003))]
                for (a, e), o in (((0, 1), u), ((1, 2), v), ((3, 0), -v)): m.poly([(*f[a], -.0500), (*f[e], -.0500), (*f[e], -.1240), (*f[a], -.1240)], BO, bo, (*o, 0))
        return b, m
    F = lambda y0, y1: find(b.me, y0, y1); LN, CO, EM, CA, GA = F(-449, -176), F(-119, 10), F(-546, -438), F(144, 276), F(48, 88); [b.drop(x) for x in (LN, CO, EM, CA, GA)]
    lg, lm, la = b.pt(LN, GL, -.45, -.18), b.pt(LN, ME, -.24, -.18), b.pt(LN, AC, -.45, -.18); n = len(b.V); b.lathe([(-.4490, 0, ME, lm), (-.4490, .0130, ME, lm), (-.4400, .0062, GL, lg), (-.2150, .0062, GL, lg)], 5)
    for j in range(5): y = -.2460 - j * .0450; b.lathe([(y + .0070, .0060, ME, lm), (y + .0060, .0140, AC if j % 2 == 0 else ME, la if j % 2 == 0 else lm), (y - .0060, .0140, ME, lm), (y - .0070, .0060, ME, lm)], 6, 0, 0, .5)
    b.V[n:] = [(x, y, z + .0460 + (y + .4550) * .0800) for x, y, z in b.V[n:]]; b.slab([(-.2300, .0480), (-.2300, .0740), (-.2240, .0800), (-.1760, .0560), (-.1760, .0480)], .0140, ME, lm)
    cg, cm, ca = b.pt(CO, GL, -.12, .01), b.pt(CO, ME, -.12, .01), b.pt(CO, AC, -.12, .01); P = [(.0050, .0078, GL, cg)]
    for j in range(5): y = -.0130 - j * .0200; P += [(y + .0040, .0078, AC, ca), (y, .0128, AC, ca), (y - .0040, .0078, GL, cg)]
    b.lathe(P + [(-.1160, .0078, GL, cg)], 5, 0, .0400)
    eg, em, ea, eb = b.pt(EM, GL, -.55, -.43), b.pt(EM, ME, -.55, -.43), b.pt(EM, AC, -.55, -.43), b.pt(EM, BO, -.55, -.43); P = [(-.4380, .0115, GL, eg)]
    for y, r in ((-.4560, .0270), (-.4720, .0300), (-.4870, .0290)): P += [(y + .0060, .0115, ME, em), (y, r, ME, em), (y - .0060, .0115, GL, eg)]
    b.lathe(P + [(-.4935, .0115, ME, em), (-.4935, .0250, AC, ea), (-.5040, .0250, ME, em), (-.5040, .0110, GL, eg), (-.5120, 0, GL, eg)], 8, 0, .0252, .5)
    for t in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6): u, v = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t))) * .005; c = np.array((0, .0252)) + u * .0305; b.poly([(c[0] + s * v[0], y, c[1] + s * v[1]) for s, y in ((1, -.4460), (-1, -.4460), (-1, -.4980), (1, -.4980))], BO, eb, (u[0], 0, u[1]))
    for sg in (1, -1):
        f = lambda y, o, w: (sg * o, y, .0252 + w); a, e = (-.5000, .0225, .0170), (-.5455, .0170, .0080)
        b.poly([f(a[0], a[1], a[2]), f(e[0], e[1], e[2]), f(e[0], e[1], -e[2]), f(a[0], a[1], -a[2])], ME, em, (sg, 0, 0)); b.poly([f(a[0], .0110, a[2]), f(e[0], .0080, e[2]), f(e[0], .0080, -e[2]), f(a[0], .0110, -a[2])], ME, em, (-sg, 0, 0)); b.poly([f(e[0], e[1], e[2]), f(e[0], .0080, e[2]), f(e[0], .0080, -e[2]), f(e[0], e[1], -e[2])], ME, em, (0, -1, 0))
        for w in (1, -1): b.poly([f(a[0], a[1], w * a[2]), f(e[0], e[1], w * e[2]), f(e[0], .0080, w * e[2]), f(a[0], .0110, w * a[2])], ME, em, (0, 0, w))
        b.poly([f(-.5150, .0215, .0018), f(-.5370, .0190, .0018), f(-.5370, .0190, -.0018), f(-.5150, .0215, -.0018)], GL, eg, (sg, 0, 0))
    pg, pm = b.pt(CA, GL, .14, .28), b.pt(CA, ME, .14, .28)
    for y in (.1760, .2110, .2460):
        for sg in (1, -1): b.poly([(sg * .0076, y + u, .0530 + w) for u, w in ((-.0145, -.0078), (.0145, -.0078), (.0145, .0078), (-.0145, .0078))], GL, pg, (sg, 0, 0))
    gg, gm = b.pt(GA, GL, .04, .09), b.pt(GA, ME, .04, .09); n = len(b.V); b.lathe([(-.0190, .0150, ME, gm), (.0010, .0150, ME, gm), (.0010, .0112, GL, gg), (.0010, .0060, ME, gm), (.0010, 0, ME, gm)], 8, 0, 0, .5); N, U = np.array((.906, .423)), np.array((-.423, .906))
    b.V[n:] = [(x, *(np.array((.0760, .0720)) + N * y + U * z)) for x, y, z in b.V[n:]]; return b, m
def smg_low(L0, BD, k):
    """-> Low(body), Low(magazine) for SM_Wpn_SMG: the magazine as three slanted eight-sided prisms with flat witness marks, both LODs"""
    b, m = Low(L0[BD]), Low(L0[BD + "_Mag"]); GR, ME, AC, GL = ["M_Wpn_" + q for q in ("Grip", "Metal", "Accent", "Glow")]; A = np.arange(len(m.me.vertices)); m.drop(A); u = [m.pt(A, s, -1, 1, (1, 0, 0)) for s in (GR, ME, AC)] + [m.pt(A, GL, -1, 1)]; yc = lambda z: .0115 - .15 * z
    def prism(z0, z1, hw, hd, c, slot, uv, sk=0.):
        P = [(hw, hd - c), (hw - c, hd), (c - hw, hd), (-hw, hd - c), (-hw, c - hd), (c - hw, -hd), (hw - c, -hd), (hw, c - hd)]; at = lambda p, z: (p[0], yc(z) + p[1], z - sk * p[1])
        for p, q in zip(P, P[1:] + P[:1]): m.poly([at(p, z0), at(q, z0), at(q, z1), at(p, z1)], slot, uv, (p[0] + q[0], p[1] + q[1], 0))
        m.poly([at(p, z0) for p in P], slot, uv, (0, 0, 1)); m.poly([at(p, z1) for p in P], slot, uv, (0, 0, -1))
    prism(-.0100, -.1450, .0100, .0132, .0030, ME, u[1]); prism(-.1370, -.2000, .0136, .0172, .0055, GR, u[0], .2 if k == 1 else 0.); prism(-.1995, -.2120, .0158, .0195, .0055, AC, u[2])
    for j in range(4):
        for s in (1, -1): z = -.0420 - j * .0230; m.poly([(s * .0103, yc(z) + v, z + w + .3 * v) for v, w in ((-.005, -.004), (.007, -.004), (.007, .004), (-.005, .004))], GL, u[3], (s, 0, 0))
    return b, m
