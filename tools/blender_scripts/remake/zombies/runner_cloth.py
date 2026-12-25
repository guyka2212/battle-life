# md remake: Runner clothes. Each garment starts as a sheet cut from an offset of the body (torn outline), is a little too big, and is draped
# over the body with Blender's own cloth solver. Saves v (draped), t (triangles), r (rest position, for the print, seams and stains).
#   args: <cache> <garment,...|all> [preview png]
import bpy, bmesh, math, os, time
from mathutils import Vector
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"
for f in ("zsdf.py", "runner_skin.py", "runner_head.py", "runner_garments.py"): exec(open(D + f, encoding="utf-8").read())
CACHE, WHAT = SCRIPT_ARGS[:2]; result = {}
def sheet(f, clip, lo, hi, h):
    """offset surface, triangulated and cut along clip = 0"""
    v, q = mesh(f, lo, hi, h); t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); c = clip(v); t = t[(c[t] < 0).any(1)]; full = t[(c[t] < 0).all(1)]; cut = t[~(c[t] < 0).all(1)]; V_ = [v]; n = [len(v)]; new = {}
    def ed(a, b):
        k = (min(a, b), max(a, b))
        if k not in new: u = c[a] / (c[a] - c[b]); new[k] = n[0]; n[0] += 1; V_.append((v[a] + (v[b] - v[a]) * u)[None])
        return new[k]
    out = []
    for a, b, d in cut:
        for _ in range(3):
            ins = (c[a] < 0, c[b] < 0, c[d] < 0)
            if ins in ((True, False, False), (True, True, False)): break
            a, b, d = b, d, a
        if ins == (True, False, False): out.append((a, ed(a, b), ed(a, d)))
        else: e, g = ed(b, d), ed(a, d); out += [(a, b, e), (a, e, g)]
    t = np.concatenate([full, np.array(out, np.int32).reshape(-1, 3)]); v = np.concatenate(V_)
    u, inv = np.unique(t, return_inverse=True); v, t = v[u], inv.reshape(t.shape)
    par = np.arange(len(v))                                                                   # keep only the big pieces of cloth
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for a, b, d in t: ra, rb, rd = find(a), find(b), find(d); par[rb] = ra; par[find(rd)] = find(ra)
    rt = np.array([find(i) for i in range(len(v))]); cnt = np.bincount(rt, minlength=len(v)); ok = cnt[rt] > .06 * len(v); t = t[ok[t].all(1)]; u, inv = np.unique(t, return_inverse=True); return v[u].astype(F), inv.reshape(t.shape).astype(np.int32)
def obj(n, v, t):
    me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], t.tolist()); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0004); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); return o
sc = bpy.context.scene; bfn = CACHE + "/collider.npz"
if not os.path.exists(bfn): v, q = mesh(collider_f, (-.56, -.30, .02), (.52, .14, 1.60), .007); np.savez(bfn, v=v, q=q)
d = np.load(bfn); body = obj("body", d["v"], d["q"])
for n, g in GARMENTS.items():
    if WHAT != "all" and n not in WHAT.split(","): continue
    t0 = time.time(); v, t = sheet(g["f"], g["clip"], g["lo"], g["hi"], g["h"]); o = obj(n, v, t); me = o.data; r = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get("co", r); r = r.reshape(-1, 3); me.shade_smooth()
    if g.get("frames"):
        body.modifiers.clear(); c = body.modifiers.new("c", 'COLLISION'); body.collision.thickness_outer = .0035; body.collision.cloth_friction = g.get("fric", 25)
        pin = o.vertex_groups.new(name="pin"); w = np.clip(g["pin"](r), 0, 1)
        for i in np.nonzero(w > 0)[0]: pin.add([int(i)], float(w[i]), 'REPLACE')
        m = o.modifiers.new("cloth", 'CLOTH'); s = m.settings; s.quality = 7; s.mass = .25; s.air_damping = 2; s.tension_stiffness = s.compression_stiffness = g.get("stiff", 14); s.shear_stiffness = 6; s.bending_stiffness = g.get("bend", .35); s.tension_damping = s.compression_damping = 6; s.vertex_group_mass = "pin"; s.pin_stiffness = 1; s.shrink_min = g.get("shrink", -.05)
        k = m.collision_settings; k.collision_quality = 3; k.distance_min = .0035; k.use_self_collision = g.get("selfc", False); k.self_distance_min = .003; m.point_cache.frame_end = g["frames"] + 1
        for f_ in range(1, g["frames"] + 1): sc.frame_set(f_)
        dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg).data; v = np.empty(len(ev.vertices) * 3, F); ev.vertices.foreach_get("co", v); v = v.reshape(-1, 3).copy(); o.modifiers.clear()
    else: v = r + 0
    far = np.linalg.norm(v - r, axis=1) > .16
    if g.get("post"): v = g["post"](v, r)
    tt = np.empty(len(me.polygons) * 3, np.int32); me.polygons.foreach_get("vertices", tt); tt = tt.reshape(-1, 3); tt = tt[~far[tt].any(1)]; u, inv = np.unique(tt, return_inverse=True); v, r, tt = v[u], r[u], inv.reshape(tt.shape).astype(np.int32)      # scraps that fell off
    e = np.sort(np.concatenate([tt[:, [0, 1]], tt[:, [1, 2]], tt[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True)      # gentle smoothing: removes solver jitter, keeps folds
    for _ in range(g.get("smooth", 3)): s_ = np.zeros_like(v); np.add.at(s_, u[:, 0], v[u[:, 1]]); np.add.at(s_, u[:, 1], v[u[:, 0]]); k_ = np.bincount(u.ravel(), minlength=len(v))[:, None]; v = v * .5 + s_ / np.maximum(k_, 1) * .5
    b = body_push(v, g.get("gap", .004)); v = v + b; v[:, 2] = np.maximum(v[:, 2], .006)
    np.savez(CACHE + "/cloth_%s.npz" % n, v=v, t=tt, r=r); result[n] = dict(verts=len(v), tris=len(tt), moved_mm=[round(float(x) * 1000, 1) for x in np.percentile(np.linalg.norm(v - r, axis=1), (50, 95, 100))], s=round(time.time() - t0, 1)); bpy.data.objects.remove(o)
if WHAT == "all" or "bib" in WHAT or "singlet" in WHAT:                                       # the paper number is cut out of the draped singlet, lifted off it and smoothed: paper bridges the folds
    d = np.load(CACHE + "/cloth_singlet.npz"); v, t, r = d["v"], d["t"], d["r"]; c = bib_c(r); c = np.where(canon(r)[:, 1] < .02, c, 9.); V2, R2, T2, new = [*v], [*r], [], {}
    def ed(a, b):
        k = (min(a, b), max(a, b))
        if k not in new: u = c[a] / (c[a] - c[b]); new[k] = len(V2); V2.append(v[a] + (v[b] - v[a]) * u); R2.append(r[a] + (r[b] - r[a]) * u)
        return new[k]
    for tr in t.tolist():
        i = [c[x] < 0 for x in tr]
        if all(i): T2.append(tr)
        elif any(i):
            a, b, e = tr
            for _ in range(3):
                if (c[a] < 0, c[b] < 0, c[e] < 0) in ((True, False, False), (True, True, False)): break
                a, b, e = b, e, a
            T2 += [(a, ed(a, b), ed(a, e))] if not c[b] < 0 else [(a, b, ed(b, e)), (a, ed(b, e), ed(a, e))]
    T2 = np.array(T2); u, inv = np.unique(T2, return_inverse=True); t = inv.reshape(T2.shape).astype(np.int32); r = np.array(R2, F)[u]; base = np.array(V2, F)[u]; e = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0); k_ = np.bincount(e.ravel(), minlength=len(r))[:, None]
    def nv(v): n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); o = np.zeros_like(v); [np.add.at(o, t[:, k], n) for k in range(3)]; return o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-12)
    n0 = nv(base); v = base + n0 * .0030
    for _ in range(60): s_ = np.zeros_like(v); np.add.at(s_, e[:, 0], v[e[:, 1]]); np.add.at(s_, e[:, 1], v[e[:, 0]]); v = v * .4 + s_ / k_ * .6; h = ((v - base) * n0).sum(1); v = v + n0 * np.maximum(.0026 - h, 0)[:, None]
    np.savez(CACHE + "/cloth_bib.npz", v=v.astype(F), t=t, r=r); result["bib"] = dict(verts=len(v), tris=len(t), lift_mm=[round(float(x) * 1000, 1) for x in np.percentile(((v - base) * n0).sum(1), (5, 50, 95, 100))])
