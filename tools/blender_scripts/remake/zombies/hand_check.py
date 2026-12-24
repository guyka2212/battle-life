# md remake: how deep do the hands go into the clothes? exec'd by anim_walker.py (while posing) and anim_walker_check.py (on the finished file).
# The outer side of the trousers and of the shirt's body is skinned per frame; every vertex of the hand (nails and bandage too) gets its signed distance to it.
from mathutils.bvhtree import BVHTree
class Hands:
    def __init__(s, blend):
        """blend = SK_Zombie_Walker_v2.blend, it still has the separate pieces"""
        with bpy.data.libraries.load(blend) as (a, d): d.objects = [n for n in a.objects if n in ("ZP_Trousers", "ZP_WorkShirt") or n.startswith(("ZP_Hand_", "ZP_Nails_", "ZP_Bandage_R", "ZP_Watch_L"))]
        s.P = {}
        for o in d.objects:
            me = o.data; v = np.array([x.co[:] for x in me.vertices]); g = {x.index: x.name for x in o.vertex_groups}; bn = sorted(g.values()); W = np.zeros((len(v), len(bn)))
            for i, x in enumerate(me.vertices):
                for q in x.groups: W[i, bn.index(g[q.group])] = q.weight
            W /= np.maximum(W.sum(1, keepdims=True), 1e-9); t = np.array([p.vertices[:] for p in me.polygons]); n = o.name.split(".")[0]
            if n in ("ZP_Trousers", "ZP_WorkShirt"): t = t[:s.outer(t)]; arm = W[:, [i for i, b in enumerate(bn) if "Arm" in b or "Hand" in b or "Shoulder" in b]].sum(1); t = t[(arm[t].max(1) < .25)]
            s.P[n] = (np.c_[v, np.ones(len(v))], bn, W, t); bpy.data.objects.remove(o, do_unlink=True)
    @staticmethod
    def outer(t):
        """the piece is stored outer side, inner side, rim"""
        hi, lo = t.max(1), t.min(1); cm = np.maximum.accumulate(hi)
        for k in range(1, len(t)):
            nv = cm[k - 1] + 1; ins = lo >= nv; mix = (lo < nv) & (hi >= nv); r = k + int(np.argmin(np.r_[ins[k:], False]))
            if r > k and mix[r:].all() and len(t) - r > 100: return k
        raise RuntimeError("shell")
    def skin(s, n, T): v, bn, W, _ = s.P[n]; return np.einsum('nk,kij,nj->ni', W, np.stack([T[b] for b in bn]), v)[:, :3]
    def cloth(s, T): return {n: BVHTree.FromPolygons(s.skin(n, T).tolist(), s.P[n][3].tolist()) for n in ("ZP_Trousers", "ZP_WorkShirt")}
    def gap(s, T, k, cl=None):
        """T = {bone: 4x4 skin matrix}, k = 'L' or 'R'. smallest signed distance in m of that hand to (trousers, shirt), minus = inside"""
        cl = cl or s.cloth(T); p = np.concatenate([s.skin(n, T) for n in s.P if n in ("ZP_Hand_" + k, "ZP_Nails_" + k)]); r = []
        for n in ("ZP_Trousers", "ZP_WorkShirt"):
            m = .2
            for q in p.tolist():
                h = cl[n].find_nearest(q, .2)
                if h[0]: c = (Vector(q) - h[0]).dot(h[1]); m = min(m, h[3] if c > -.6 * h[3] else -h[3])   # beside an open hem or waistband is not inside
            r.append(m)
        return r
