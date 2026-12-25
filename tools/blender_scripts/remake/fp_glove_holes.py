# md remake: closes small open holes in the gloves of the untrimmed first-person arms (SK_FP_Arms_v2_full.blend) before fp_hands_v2.py trims and exports them.
#   args: <SK_FP_Arms_v2_full.blend> <out blend, or - to only look> [largest hole in mm = 4]
# A hole = a closed ring of open edges on LeftHand / RightHand that can be seen from outside. Every old vertex, face, UV and normal stays; only the lid's triangles are added.
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SRC, OUTB = SCRIPT_ARGS[:2]; MM = float(SCRIPT_ARGS[2]) if len(SCRIPT_ARGS) > 2 else 4.; result = {"holes": []}
bpy.ops.wm.open_mainfile(filepath=SRC); o = bpy.data.objects["SK_FP_Arms"]; me = o.data; n0 = [c.vector[:] for c in me.corner_normals]; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table(); bv = BVHTree.FromBMesh(bm); dl = bm.verts.layers.deform.active; GN = {g.index: g.name for g in o.vertex_groups}
key = {}; wid = [key.setdefault(tuple(np.round(np.array(v.co) * 2e4).astype(int)), len(key)) for v in bm.verts]; ec = {}; NL = {}; k = 0
for f in bm.faces:
    for l in f.loops: NL[l] = Vector(n0[k]); k += 1
    for l in f.loops:
        a, b = wid[l.vert.index], wid[l.link_loop_next.vert.index]
        if a != b: ec.setdefault((min(a, b), max(a, b)), []).append((l, a, b))
nxt, bad = {}, set()
for (l, a, b) in (v[0] for v in ec.values() if len(v) == 1):
    if b in nxt: bad.add(b)
    nxt[b] = (a, l)                                  # the lid runs against its neighbour's edge
used, lids = set(), []
for s in list(nxt):
    if s in used: continue
    ring, q = [], s
    while q in nxt and q not in used: used.add(q); ring.append((q, nxt[q][1])); q = nxt[q][0]
    if q != s or not 3 <= len(ring) <= 12 or bad & {r for r, _ in ring}: continue
    P = [l.link_loop_next.vert.co.copy() for _, l in ring]; c = sum(P, Vector()) / len(P); size = max((a - b).length for a in P for b in P) * 1000; grp = {GN[g] for _, l in ring for g in l.vert[dl].keys()}
    if size > MM or not grp & {"LeftHand", "RightHand"}: continue
    n = sum(((P[i] - c).cross(P[(i + 1) % len(P)] - c) for i in range(len(P))), Vector()).normalized(); s1 = n.orthogonal().normalized(); s2 = n.cross(s1); free = 0
    for i in range(80):
        z = (i + .5) / 80; r = math.sqrt(1 - z * z); t = i * 2.39996; d = (s1 * math.cos(t) + s2 * math.sin(t)) * r + n * z; free += bv.ray_cast(c + n * 2e-4, d, .15)[0] is None
    near = bv.find_nearest(c); result["holes"].append(dict(edges=len(ring), mm=round(size, 2), at=[round(x, 4) for x in c], groups=sorted(grp), sky_percent=round(free / .8), agrees_with_neighbours=round(min(n.dot(NL[l]) for _, l in ring), 2), tris=len(ring) - 2)); lids.append((free, ring, n))
uvs = list(bm.loops.layers.uv.values()); new = []
for free, ring, n in lids:
    if free < 4: continue
    R_ = [(l.link_loop_next.vert, l.link_loop_next, l.face) for _, l in ring]
    for i in range(1, len(R_) - 1):
        T = (R_[0], R_[i], R_[i + 1]); f = bm.faces.new([t[0] for t in T]); f.smooth = True; f.material_index = T[0][2].material_index
        for l, t in zip(f.loops, T):
            for u in uvs: l[u].uv = t[1][u].uv
            NL[l] = NL[t[1]]
        new.append(f)
result["triangles added"] = len(new)
if OUTB != "-":
    bm.faces.index_update(); N = [NL[l][:] for f in bm.faces for l in f.loops]; nf = len(me.polygons); bm.to_mesh(me); me.normals_split_custom_set(N); me.update(); d = max((Vector(a) - c.vector).length for a, c in zip(n0, me.corner_normals)); result.update({"faces": [nf, len(me.polygons)], "largest change of an old normal": round(d, 5)}); bpy.ops.wm.save_as_mainfile(filepath=OUTB, copy=True)
bm.free()
