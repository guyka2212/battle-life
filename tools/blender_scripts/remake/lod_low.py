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
