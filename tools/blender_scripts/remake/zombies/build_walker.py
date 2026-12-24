# md remake: SK_Zombie_Walker v2, staging only (nothing is written to Assets).
#   run cloth.py first. args: <cache> <out folder> [res=2048] [ss=2] [stage: all | low] Afterwards run lods_walker.py: it replaces LOD1 and LOD2 (eyes, boils, collar).
# Rig = the shipped one, imported read only from the shipped FBX, so bone names, parents and rest pose cannot drift.
import bpy, bmesh, math, os, json, time
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
CACHE, OUTD = SCRIPT_ARGS[:2]; assert "Assets" not in OUTD; RES = int(SCRIPT_ARGS[2]) if len(SCRIPT_ARGS) > 2 else 2048; SS = int(SCRIPT_ARGS[3]) if len(SCRIPT_ARGS) > 3 else 2
ROOT = r"C:/Users/User/Documents/battle life/battle lifebattle life/"; D = ROOT + "tools/blender_scripts/remake/zombies/"; NAME = "SK_Zombie_Walker"; TEXD = OUTD + "/Textures"; os.makedirs(TEXD, exist_ok=True); log = {}; result = {}; T00 = time.time()
for f in ("zsdf.py", "walker_skin.py", "walker_head.py", "garments.py", "walker_parts.py", "hair.py", "zbake.py", "zpaint.py"): exec(open(D + f, encoding="utf-8").read())
def tick(n): log[n] = round(time.time() - T00)
scol = bpy.data.collections.new("BL_Walker_v2"); bpy.context.scene.collection.children.link(scol)
CL = {n: dict(np.load(CACHE + "/cloth_%s.npz" % n)) for n in GARMENTS}; CB = {"jacket": (1950, .9), "pants": (1750, .9), "tee": (520, .5)}; CSLOT = {"jacket": JACKET, "pants": PANTS, "tee": TEE}; THICK = {"jacket": .0026, "pants": .0024, "tee": .0016}
BUD = dict(head=4050, teeth=680, gums=240, eyes=80, jawbone=110, masseter=240, body=1850, handL=1120, handR=1120, lowleg=900, toesL=260, ribs=300, forebones=110, nailL=110, nailR=110, tnailR=60, tnailL=60, boot=820, sole=220, laces=240, sock=150, belt=380, buckle=130, belttail=130, badge=90, cord=180, watch=210, bandage=290, rebar=190, collar=360, pus=400, moss=320)
# ---------------------------------------------------------------- dense meshes of the fields
MS = {}
for n, p in PARTS.items():
    fn = CACHE + "/" + n + ".npz"
    if not os.path.exists(fn): v, q = mesh(p["f"], p["lo"], p["hi"], p["h"]); np.savez(fn, v=v, q=q)
    d = np.load(fn); MS[n] = (d["v"], d["q"])
tick("mesh")
# ---------------------------------------------------------------- what nobody can ever see is dropped (with a margin for movement)
def bvh(vs):
    V_, T_, k = [], [], 0
    for v, t in vs: V_.append(v); T_ += (t + k).tolist(); k += len(v)
    return BVHTree.FromPolygons(np.concatenate(V_).tolist(), T_)
_g = (np.arange(40) + .5) / 40; _ph = np.pi * (1 + 5 ** .5) * np.arange(40); HEM = np.stack([np.sqrt(1 - _g ** 2) * np.cos(_ph), np.sqrt(1 - _g ** 2) * np.sin(_ph), _g], 1)
def visible(c, n, tree, margin, cell=.012, eps=.0022, need=4):
    key = np.concatenate([np.floor(c / cell).astype(int), (n > 0).astype(int)], 1); u, ix = np.unique(key, axis=0, return_index=True); kd = KDTree(len(u)); m = 0
    for i in ix:
        nn = n[i]; s = np.cross(nn, (0, 0, 1) if abs(nn[2]) < .9 else (1, 0, 0)); s /= np.linalg.norm(s); t = np.cross(nn, s); o = Vector((c[i] + nn * eps).tolist())
        if sum(tree.ray_cast(o, Vector((s * h[0] + t * h[1] + nn * h[2]).tolist()), .9)[0] is None for h in HEM) >= need: kd.insert(c[i].tolist(), 0); m += 1
    kd.balance(); out = np.zeros(len(c), bool)
    if not m: return out
    k2, ix2, inv = np.unique(np.floor(c / (cell * .5)).astype(int), axis=0, return_index=True, return_inverse=True); ok = np.array([kd.find(c[i].tolist())[2] < margin for i in ix2]); return ok[inv.ravel()]
cl = [(CL[n]["v"], CL[n]["t"]) for n in CL]; TREE_C = bvh(cl)
def quadn(v, q): n = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]]); return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
src, INFO = {}, {}
for n, (v, q) in MS.items():
    if n in ("body", "lowleg", "sock", "belt", "toesL", "head", "cord", "collar"):
        occ = TREE_C if n not in ("sock", "toesL") else bvh(cl + [(MS["boot"][0], np.concatenate([MS["boot"][1][:, :3], MS["boot"][1][:, [0, 2, 3]]]))]); k = visible(v[q].mean(1), quadn(v, q), occ, {"body": .030, "lowleg": .035, "head": .02, "sock": .02, "toesL": .008}.get(n, .02)); k |= (n == "body") & (np.linalg.norm(v[q].mean(1) - JNT["LKne"], axis=1) < .125); INFO["cull_" + n] = round(float(1 - k.mean()), 2); q = q[k]
    if n == "moss": k = quadn(v, q); c = v[q].mean(1); d_ = jacket_f(c); q = q[d_ > -.016]
    src[n] = low_part(n, v, q, BUD[n], False, scol)
tick("low")
# ---------------------------------------------------------------- cloth: outer sheet now, inner side and rim after the bake (they share its texture)
def near_rest(v, hv, ht, hr, tree=None):
    tree = tree or BVHTree.FromPolygons(hv.tolist(), ht.tolist()); i = np.empty(len(v), int); L = np.empty((len(v), 3))
    for k, p in enumerate(v.tolist()): h = tree.find_nearest(p); i[k] = h[2]; L[k] = h[0]
    a, b, c = hv[ht[i, 0]], hv[ht[i, 1]], hv[ht[i, 2]]; e1, e2, w = b - a, c - a, L - a; d00, d01, d11, d20, d21 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1), (w * e1).sum(1), (w * e2).sum(1); de = np.maximum(d00 * d11 - d01 * d01, 1e-16); y = (d11 * d20 - d01 * d21) / de; z = (d00 * d21 - d01 * d20) / de; bc = np.clip(np.stack([1 - y - z, y, z], 1), 0, 1); bc /= bc.sum(1, keepdims=True); return i, bc, L
def vnorm(v, t):
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); o = np.zeros_like(v)
    for k in range(3): np.add.at(o, t[:, k], n)
    return (o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-12)).astype(F)
for n, g in CL.items():
    v, t, r = g["v"], g["t"], g["r"]; fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); g["n"] = vnorm(v, t); rc = r[t].mean(1); g["d"] = None
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); av = np.zeros_like(v); np.add.at(av, e[:, 0], v[e[:, 1]]); np.add.at(av, e[:, 1], v[e[:, 0]]); k_ = np.bincount(e.ravel(), minlength=len(v)); cvv = -((av / k_[:, None] - v) * g["n"]).sum(1) / .0012
    for _ in range(3): av = np.zeros(len(v)); np.add.at(av, e[:, 0], cvv[e[:, 1]]); np.add.at(av, e[:, 1], cvv[e[:, 0]]); cvv = .5 * cvv + .5 * av / k_
    g["cv"] = np.clip(cvv, -1, 1).astype(F); tt = t
    if n in ("tee", "pants"):
        occ = bvh([(CL["jacket"]["v"], CL["jacket"]["t"])] + ([(CL["pants"]["v"], CL["pants"]["t"])] if n == "tee" else [])); k = visible(v[t].mean(1), fn, occ, .030); INFO["cull_" + n] = round(float(1 - k.mean()), 2); tt = t[k]
    u, inv = np.unique(tt, return_inverse=True); o = mesh_obj(n, v[u], inv.reshape(tt.shape).astype(np.int32), scol); m = o.modifiers.new("d", 'DECIMATE'); m.ratio = CB[n][0] / len(tt); m.use_collapse_triangulate = True; activate(o); bpy.ops.object.modifier_apply(modifier="d")
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.delete(bm, geom=[w for w in bm.verts if not w.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free(); g["tree"] = BVHTree.FromPolygons(v.tolist(), t.tolist()); lv = arr(o.data, "vertices", "co", 3); i, bc, _ = near_rest(lv, v, t, r, g["tree"]); a = o.data.attributes.new("rest", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", (r[t[i]] * bc[:, :, None]).sum(1).astype(F).ravel()); src[n] = o
(hv, ht), hr_ = locks(); o = mesh_obj("hair", hv, ht, scol); a = o.data.attributes.new("rest", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", hr_.ravel()); src["hair"] = o
NM = list(src); objs = [src[n] for n in NM]; result["tris_outer"] = {n: len(src[n].data.polygons) for n in NM}; tick("cloth low")
# ---------------------------------------------------------------- UVs: cloth is unfolded in its undraped shape
def restv(o): a = np.empty(len(o.data.vertices) * 3, F); o.data.attributes["rest"].data.foreach_get("vector", a); return a.reshape(-1, 3)
keep = {n: arr(src[n].data, "vertices", "co", 3) for n in CL}
for n in CL: src[n].data.vertices.foreach_set("co", restv(src[n]).ravel()); src[n].data.update()
unwrap(objs, dict(head=1.75, teeth=1.7, eyes=1.9, gums=1.0, masseter=1.3, jawbone=1.2, body=.92, handL=1.3, handR=1.3, lowleg=.80, toesL=1.0, nailL=1.4, nailR=1.4, jacket=.80, pants=.68, tee=.80, boot=.9, sole=.55, laces=.8, sock=.6, belt=.9, belttail=.9, badge=1.6, cord=.9, watch=1.2, bandage=.95, rebar=.8, collar=.85, pus=1.2, moss=.85, hair=.75, ribs=1.1, forebones=1.1), margin=.0011)
for n in CL: src[n].data.vertices.foreach_set("co", keep[n].ravel()); src[n].data.update()
for n in NM: shade(src[n], False)
tick("uv")
# ---------------------------------------------------------------- bake: sparse texel lists (memory), fields where there are fields, the dense sheet for cloth
R = RES * SS; COVER = np.zeros((R, R), bool); LST = []
def tang(n): s = np.cross(n, np.where(np.abs(n[:, 2:]) < .9, V(0, 0, 1), V(1, 0, 0))); s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9); return s, np.cross(n, s)
def bump(n, P, s, r, e):
    a, b = tang(n); h0 = zmicro(P, s, r); g1 = (zmicro(P + a * e, s, r + a * e) - h0) / e; g2 = (zmicro(P + b * e, s, r + b * e) - h0) / e; lim = 1.2; n = n - a * np.clip(g1, -lim, lim)[:, None] - b * np.clip(g2, -lim, lim)[:, None]; return n / np.linalg.norm(n, axis=1, keepdims=True)
for k, (nm, o) in enumerate(zip(NM, objs)):
    t0 = time.time(); me = o.data; me.calc_tangents(); vi = arr(me, "loops", "vertex_index", 1, np.int32); co = arr(me, "vertices", "co", 3)[vi].reshape(-1, 3, 3); nl = np.array([c.vector for c in me.corner_normals], F).reshape(-1, 3, 3); tl = arr(me, "loops", "tangent", 3).reshape(-1, 3, 3); sg = arr(me, "loops", "bitangent_sign", 1).reshape(-1, 3); uv = np.empty(len(me.loops) * 2, F); me.uv_layers[0].data.foreach_get("uv", uv); me.free_tangents(); rl = restv(o)[vi].reshape(-1, 3, 3) if "rest" in me.attributes else None
    tid, bc = raster(uv.reshape(-1, 3, 2), R); tid[COVER] = -1; yx = np.argwhere(tid >= 0).astype(np.int16); T = tid[yx[:, 0], yx[:, 1]]; b = np.clip(bc[yx[:, 0], yx[:, 1]], 0, 1); b /= np.maximum(b.sum(1, keepdims=True), 1e-6); COVER[yx[:, 0], yx[:, 1]] = True; del tid, bc
    for I in np.array_split(np.arange(len(yx)), max(1, len(yx) // 300000 + 1)):
        t, w = T[I], b[I][:, :, None]; P = (co[t] * w).sum(1); N = (nl[t] * w).sum(1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); TA = (tl[t] * w).sum(1); BT = np.cross(N, TA) * sg[t][:, :1]
        if nm in PARTS:
            f, p_ = PARTS[nm]["f"], PARTS[nm]["p"]; Q, n, s, cv, ao = sample(f, p_, lambda P, s: 0, P, N, 1.0); Rr = Q; n = bump(n.astype(F), Q, s, Q, .0003)
        elif nm in CL:
            g = CL[nm]; i, bcy, L = near_rest(P, g["v"], g["t"], g["r"], g["tree"]); ti = g["t"][i]; n = (g["n"][ti] * bcy[:, :, None]).sum(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); bad = (n * N).sum(1) < .2; n[bad] = N[bad]; Rr = (g["r"][ti] * bcy[:, :, None]).sum(1).astype(F); cv = (g["cv"][ti] * bcy).sum(1); Q = P; s = np.full(len(P), CSLOT[nm]); ao = np.clip(1 + np.minimum(cv, 0) * .7, .2, 1); n = bump(n.astype(F), Rr, s, Rr, .0004)
        else:
            Rr = (rl[t] * w).sum(1); Q = P; s = np.full(len(P), HAIR); cv = np.zeros(len(P), F); ao = np.ones(len(P), F); lw = np.maximum(np.abs(rl[t][:, :, 0]).max(1), .003); n = N - .55 * np.sin(Rr[:, 0] * 5200 + 3 * np.sin(Rr[:, 1] * 60 + Rr[:, 2]))[:, None] * np.cross(N, V(0, 0, 1)); n /= np.linalg.norm(n, axis=1, keepdims=True)
        M = np.stack([TA, BT, N], 1).astype(np.float64); det = np.linalg.det(M); M[np.abs(det) < 1e-3] = np.eye(3); tn = np.linalg.solve(M.transpose(0, 2, 1), n[:, :, None].astype(np.float64))[:, :, 0]; tn[:, 2] = np.maximum(tn[:, 2], .08); tn /= np.linalg.norm(tn, axis=1, keepdims=True)
        LST.append((yx[I], tn.astype(np.float16), np.asarray(s).astype(np.int8), np.asarray(cv).astype(np.float16), np.asarray(ao).astype(np.float16), Q.astype(F), Rr.astype(F)))
    log["bake_" + nm] = [len(yx), round(time.time() - t0, 1)]
YX, TN, SL, CV, FAO, PP, RR = [np.concatenate([x[i] for x in LST]) for i in range(7)]; del LST; SL = SL.astype(int); tick("bake")
# ---------------------------------------------------------------- finish the cloth: inner side where it can be seen, and a rim that gives the edge its thickness
def shell(n):
    o = src[n]; me = o.data; v = arr(me, "vertices", "co", 3); t = arr(me, "loops", "vertex_index", 1, np.int32).reshape(-1, 3); uv = np.empty(len(me.loops) * 2, F); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 3, 2); nl = np.array([c.vector for c in me.corner_normals], F).reshape(-1, 3, 3); vn_ = vnorm(v, t); rv = restv(o); th = THICK[n]; vi_ = v - vn_ * th
    fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); occ = bvh(cl + [(MS["body"][0], np.concatenate([MS["body"][1][:, :3], MS["body"][1][:, [0, 2, 3]]]))]); vis = np.array([sum(occ.ray_cast(Vector((c - f * .008).tolist()), Vector((-(s_ * h[0] + t_ * h[1] + f * h[2])).tolist()), .9)[0] is None for h in HEM) >= 5 for c, f, s_, t_ in zip(v[t].mean(1), fn, *tang(fn.astype(F)))])
    if n == "jacket":                                                                       # the arm holes fold over when the arms swing: the inside must exist there
        for sd in "LR": a_, b_, _ = armframe(sd); vis |= np.linalg.norm((v[t].mean(1) - (a_ + V(0, .01, -.16))) * V(1, .8, .75), axis=1) < .165
    if n == "pants": vis |= np.linalg.norm(v[t].mean(1) - JNT["LKne"], axis=1) < .20      # the knee hole opens when the leg bends
    e = {}; [e.setdefault((min(a, b), max(a, b)), []).append((i, k)) for i, tr in enumerate(t.tolist()) for k, (a, b) in enumerate(((tr[0], tr[1]), (tr[1], tr[2]), (tr[2], tr[0])))]; bd = [x[0] for x in e.values() if len(x) == 1]
    if n in ("tee", "pants"):                                                               # an edge that only exists because the hidden part was dropped needs no rim
        g = CL[n]; ee = np.sort(np.concatenate([g["t"][:, [0, 1]], g["t"][:, [1, 2]], g["t"][:, [2, 0]]]), 1); u, c_ = np.unique(ee, axis=0, return_counts=True); bv = np.unique(u[c_ == 1]); kd = KDTree(len(bv)); [kd.insert(g["v"][i].tolist(), 0) for i in bv]; kd.balance(); bd = [(i, k) for i, k in bd if kd.find(((v[t[i, k]] + v[t[i, (k + 1) % 3]]) / 2).tolist())[2] < .008]
    nv = len(v); T_ = [t, t[vis][:, ::-1] + nv]; U_ = [uv, uv[vis][:, ::-1]]; N_ = [nl, -nl[vis][:, ::-1]]
    for i, k in bd:
        a, b, c = t[i, k], t[i, (k + 1) % 3], t[i, (k + 2) % 3]; ua, ub, uc = uv[i, k], uv[i, (k + 1) % 3], uv[i, (k + 2) % 3]; q = .12; ua2, ub2 = ua + (uc - ua) * q, ub + (uc - ub) * q; en = np.cross(v[b] - v[a], vn_[a]); en = en / max(np.linalg.norm(en), 1e-9)
        T_ += [np.array([[b, a, a + nv], [b, a + nv, b + nv]])]; U_ += [np.array([[ub, ua, ua2], [ub, ua2, ub2]])]; N_ += [np.tile(en, (2, 3, 1))]
    T_, U_, N_ = np.concatenate(T_), np.concatenate(U_), np.concatenate(N_); V_ = np.concatenate([v, vi_]); RV = np.concatenate([rv, rv]); u, inv = np.unique(T_, return_inverse=True); ob = mesh_obj(n + "_shell", V_[u], inv.reshape(-1, 3).astype(np.int32), scol); m2 = ob.data; l = m2.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", U_.astype(F).ravel()); m2.polygons.foreach_set("use_smooth", np.ones(len(T_), bool)); m2.normals_split_custom_set(N_.reshape(-1, 3).tolist()); a = m2.attributes.new("rest", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", RV[u].astype(F).ravel()); INFO[n] = dict(outer=len(t), inner=int(vis.sum()), rim=2 * len(bd)); bpy.data.objects.remove(o, do_unlink=True); ob.name = n; return ob
for n in CL: src[n] = shell(n)
pc = {n: src[n] for n in NM}; tick("shell")
# ---------------------------------------------------------------- rig and weights
_b = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=ROOT + "Assets/_BattleLife/Art/Models/Characters/SK_Zombie_Walker.fbx" if not os.environ.get("BL_OLD_WALKER") else os.environ["BL_OLD_WALKER"], use_anim=False); new = [o for o in bpy.data.objects if o not in _b]; rig = next(o for o in new if o.type == 'ARMATURE'); BNS = [g.name for g in next(o for o in new if o.type == 'MESH').vertex_groups]
for o in new:
    if o.type == 'MESH': bpy.data.objects.remove(o, do_unlink=True)
for c in list(rig.users_collection): c.objects.unlink(rig)
scol.objects.link(rig); rig.name = NAME + "_Rig"; BN = [b.name for b in rig.data.bones]
def weights(P):
    n = len(P); w = {b: np.zeros(n, F) for b in BN}; q = canon(P); s = q[:, 2]; x, y, z = P.T; dT = np.minimum(trunk0(q), neck_f(P)); left = sstep(-.022, .022, x); tr = np.ones(n, F); h = hd(P)
    hb = np.full(n, 9., F); k = np.linalg.norm(P - HO, axis=1) < .26; hb[k] = headbase(h[k])[0]; wH = np.where(k, np.maximum(sstep(-.004, .016, neck_f(P) - hb), sstep(1.500, 1.560, s) * (np.abs(q[:, 0]) < .1)), 0) * sstep(-.19, -.15, h[:, 2]); wN = sstep(1.420, 1.500, s) * sstep(.110, .070, np.abs(q[:, 0])) * (1 - wH)
    for sd, nm, sg in (("L", "Left", 1), ("R", "Right", -1)):
        a, b, c = armframe(sd); m = x * sg > 0; d1, d2 = nrm(b - a), nrm(c - b); t1 = (P - a) @ d1; bis = nrm(d1 + d2); dL = np.minimum(dT, leg_f(P, sd)); wa = sstep(-.034, .046, dL - arm_f(P, sd)) * sstep(-.045, .060, t1) * m; wa = np.where(((P - b) @ d2 > -.03) & m, np.maximum(wa, sstep(.0, .05, dL - .02) * sstep(.08, .03, np.minimum(arm_f(P, sd), np.linalg.norm(P - c - d2 * .09, axis=1) - .11))), wa); wl = sstep(-.038, .038, (P - b) @ bis); hf = HF[sd]; wh = sstep(-.020, .020, (P - c) @ nrm(d2 + hf[1]))
        wsh = sstep(.035, .130, x * sg) * sstep(1.30, 1.40, s) * .75 * (1 - wa) * m; w[nm + "UpperArm"] = wa * (1 - wl); w[nm + "LowerArm"] = wa * wl * (1 - wh); w[nm + "Hand"] = wa * wl * wh; w[nm + "Shoulder"] = wsh; tr = tr * (1 - wa) * (1 - wsh)
        a, b, c = JNT[sd + "Hip"], JNT[sd + "Kne"], JNT[sd + "Ank"]; ff = sstep(.980, .850, z + .30 * np.maximum(.08 - np.abs(x), 0) + .25 * np.maximum(y, 0)) * (left if sg > 0 else 1 - left) * (tr > .5); k_ = sstep(b[2] + .050, b[2] - .050, z); f_ = sstep(c[2] + .055, c[2] - .012, z - .20 * np.maximum(-(y - c[1]) - .02, 0)); ty = JNT[sd + "Ank"][1] - .120; to = sstep(ty + .022, ty - .018, y) * (z < .10); w["_" + nm] = ff
        w[nm + "UpperLeg"] = ff * (1 - k_); w[nm + "LowerLeg"] = ff * k_ * (1 - f_); w[nm + "Foot"] = ff * k_ * f_ * (1 - to); w[nm + "Toes"] = ff * k_ * f_ * to
    lg = w.pop("_Left") + w.pop("_Right"); tr = tr * (1 - lg); c1, c2 = sstep(.990, 1.100, s), sstep(1.165, 1.275, s); body_ = tr * (1 - wH) * (1 - wN)
    for b_ in list(w):
        if "Arm" in b_ or "Shoulder" in b_ or "Hand" in b_: w[b_] = w[b_] * (1 - wH) * (1 - wN)
    w["Hips"] += body_ * (1 - c1); w["Spine"] += body_ * c1 * (1 - c2); w["Chest"] += body_ * c1 * c2; w["Neck"] += tr * wN; w["Head"] += wH; return w
def flow(o, A, n):
    """weights spread along the cloth, not through the air: without it the shirt turns inside out under the arms. Outer and inner side share the undraped position, so they stay together"""
    me = o.data; key = np.unique(np.round(restv(o), 5), axis=0, return_inverse=True)[1].ravel(); m = key.max() + 1; v = arr(me, "vertices", "co", 3); e = key[arr(me, "edges", "vertices", 2, np.int32).reshape(-1, 2)]; e = np.unique(np.sort(e, 1), axis=0); e = e[e[:, 0] != e[:, 1]]; X = np.zeros((m, A.shape[1])); X[key[::-1]] = A[::-1]; q = np.zeros((m, 3)); q[key[::-1]] = v[::-1]; w = 1 / np.maximum(np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1), .002); dg = np.maximum(np.bincount(e.ravel(), np.repeat(w, 2), m), 1e-9)[:, None]
    for _ in range(n): Y = np.zeros_like(X); np.add.at(Y, e[:, 0], X[e[:, 1]] * w[:, None]); np.add.at(Y, e[:, 1], X[e[:, 0]] * w[:, None]); X = .5 * X + .5 * Y / dg
    return X[key].astype(F)
SHIRT = []
def follow(co, A):
    """what lies against the shirt moves with the shirt, or it pokes through when the arms swing"""
    v, t, W_ = SHIRT; tr = BVHTree.FromPolygons(v.tolist(), t.tolist()); i, bc, L = near_rest(co, v, t, v, tr); B = (W_[t[i]] * bc[:, :, None]).sum(1); k = sstep(.045, .022, np.linalg.norm(co - L, axis=1)) * sstep(1.440, 1.410, canon(co)[:, 2]); return A * (1 - k[:, None]) + B * k[:, None]
def skin_(o, bone, rigid=False, soft=0, foll=False):
    co = arr(o.data, "vertices", "co", 3); o.vertex_groups.clear(); A = np.zeros((len(co), len(BNS)), F)
    if bone: A[:, BNS.index(bone)] = 1
    else:
        w = weights(co); A = np.stack([w[b] for b in BNS], 1); A = flow(o, A, soft) if soft else follow(co, A) if foll else A
        if soft: me_ = o.data; me_.calc_loop_triangles(); SHIRT[:] = [co, arr(me_, "loop_triangles", "vertices", 3, np.int32).reshape(-1, 3), A.copy()]
        kth = np.sort(A, axis=1)[:, -4][:, None]; A = np.where((A >= kth) & (A > .02), A, 0); A /= np.maximum(A.sum(1, keepdims=True), 1e-6)
    if rigid:                                                                               # each boil or crumb moves as one piece, it must not stretch
        lab = np.arange(len(co)); ed = arr(o.data, "edges", "vertices", 2, np.int32).reshape(-1, 2)
        while True:
            m_ = np.minimum(lab[ed[:, 0]], lab[ed[:, 1]]); l2 = lab.copy(); np.minimum.at(l2, ed[:, 0], m_); np.minimum.at(l2, ed[:, 1], m_)
            if (l2 == lab).all(): break
            lab = l2
        for u in np.unique(lab): k = lab == u; A[k] = A[k].mean(0); x = A[k][0]; x = np.where(x >= np.sort(x)[-4], x, 0); A[k] = x / x.sum()
    gs = [o.vertex_groups.new(name=b) for b in BNS]
    for j in range(len(BNS)):
        for i in np.nonzero(A[:, j] > 0)[0]: gs[j].add([int(i)], float(A[i, j]), 'REPLACE')
    if "rest" in o.data.attributes: o.data.attributes.remove(o.data.attributes["rest"])
PNAME = dict(head="Head", teeth="Teeth", gums="GumsTongue", eyes="Eyes", jawbone="JawBone", masseter="JawMuscle", hair="Hair", body="Body", handL="Hand_L", handR="Hand_R", lowleg="BareLeg_R", toesL="Toes_L", ribs="Ribs", forebones="ForearmBones_R", nailL="Nails_L", nailR="Nails_R", tnailR="ToeNails_R", tnailL="ToeNails_L", boot="BrokenBoot_L", sole="BootSole_L", laces="Laces_L", sock="Sock_L", belt="Belt", buckle="Buckle", belttail="BeltEnd", badge="IDBadge", cord="Lanyard", watch="Watch_L", bandage="Bandage_R", rebar="Rebar", collar="ShirtCollar", pus="Boils", moss="Moss", jacket="WorkShirt", pants="Trousers", tee="Undershirt")
for n, o in sorted(pc.items(), key=lambda x: x[0] != "jacket"): skin_(o, PARTS[n]["bone"] if n in PARTS else ("Head" if n == "hair" else None), n == "pus", 15 if n == "jacket" else 0, n in ("body", "tee", "pus", "moss")); o.name = o.data.name = "ZP_" + PNAME[n]
tick("weights")
# ---------------------------------------------------------------- maps
YX = YX.astype(np.int32); aoL = contact_ao(list(pc.values()), list(pc.values()), min(1024, RES), dist=.12, samples=20); nA = aoL.shape[0]; aoL = np.mean([np.roll(aoL, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)], 0); fy, fx = [np.clip((YX[:, i] + .5) * nA / R - .5, 0, nA - 1.001) for i in (0, 1)]; iy, ix = fy.astype(int), fx.astype(int); fy, fx = fy - iy, fx - ix; ca = np.clip((aoL[iy, ix] * (1 - fx) + aoL[iy, ix + 1] * fx) * (1 - fy) + (aoL[iy + 1, ix] * (1 - fx) + aoL[iy + 1, ix + 1] * fx) * fy, 0, 1).astype(F); del fy, fx, iy, ix; AO = np.clip(FAO.astype(F) * (.25 + .75 * ca), 0, 1); y_, x_ = YX[:, 0].astype(int), YX[:, 1].astype(int); lin = (y_ // SS) * RES + x_ // SS; cnt = np.bincount(lin, minlength=RES * RES).astype(F); mk = (cnt > 0).reshape(RES, RES); tick("ao")
def tex_of(v): a = np.stack([np.bincount(lin, weights=v[:, i], minlength=RES * RES) for i in range(v.shape[1])], 1).astype(F) / np.maximum(cnt, 1)[:, None]; return dilate(a.reshape(RES, RES, -1), mk, 8)
nn = tex_of(TN.astype(F)); nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-6); nn[np.linalg.norm(nn, axis=2) < .5] = (0, 0, 1); I_ = {"n": save_png(TEXD + "/T_Zombie_Walker_Normal.png", nn * .5 + .5)}; del nn, TN
CH = np.array_split(np.arange(len(SL)), max(1, len(SL) // 700000 + 1)); out = {vn: (np.zeros((len(SL), 3), F), np.zeros((len(SL), 3), F)) for vn in VAR}; mm = np.zeros((len(SL), 4), F); rg = np.zeros(20, F); [rg.__setitem__(k, v) for k, v in ROUGHV.items()]
for I in CH:
    M = prep(SL[I], PP[I], RR[I], CV[I].astype(F), AO[I])
    for vn in VAR: out[vn][0][I], out[vn][1][I] = colour(SL[I], PP[I], RR[I], M, vn)
    s = SL[I]; g = rg[s]; wet = M["blood"] * np.where(np.isin(s, (SKIN, FLESH, GUM, BONE, TOOTH)), .85, .35); g = g + (.74 - g) * np.clip(wet, 0, 1) * .8; g = g + .05 * M["n1"] + .05 * M["n2"] - .22 * M["dirt"] * ~np.isin(s, (EYE, PUS, FLESH)); met = np.where(s == METAL, .80 * (1 - .8 * sstep(-.1, .25, M["n1"] + .5 * M["n2"])), 0); bx, by, bz = badge_uv(PP[I]); met = np.where((np.abs(bx) < .030) & (np.abs(by) < .043) & (np.abs(bz) < .008), 0, met); mm[I] = np.stack([met, AO[I], np.isin(s, (SKIN, JACKET, PANTS, TEE)).astype(F), np.clip(g, .04, .95)], 1)
a = tex_of(mm); I_["m"] = save_png(TEXD + "/T_Zombie_Walker_MaskMap.png", a[..., :3], a[..., 3]); fm = {}
for vn in VAR:
    k = "_" + vn if vn else ""; bc_ = save_png(TEXD + "/T_Zombie_Walker%s_BaseColor.png" % k, l2s(tex_of(out[vn][0])), data=False); em = save_png(TEXD + "/T_Zombie_Walker%s_Emission.png" % k, l2s(tex_of(out[vn][1])), data=False); fm[vn] = pbr("M_SK_Zombie_Walker" + k, bc_, I_["m"], I_["n"], em, 4.0)
result["cover"] = round(float(mk.mean()), 3); del out, mm, PP, RR; tick("maps")
for o in pc.values(): o.data.materials.clear(); o.data.materials.append(fm[""])
# ---------------------------------------------------------------- game meshes and export
lod0 = join_copy(list(pc.values()), NAME + "_LOD0", scol); KEEP = {"Head": 1.5, "Teeth": .55, "Laces": .3, "ToeNails": .4, "Nails": .7, "Hair": 99, "JawMuscle": .6, "Gums": .5, "Belt": .8, "Watch": 1.0, "Bandage": 1.4, "Boot": 1.6, "Boils": .6, "WorkShirt": 1.3, "Trousers": 1.2, "Hand": .85, "Badge": .9}
def thin_hair(step, nm):                                                                    # whole locks with fewer rings; decimating them gives spikes
    o = pc["hair"].copy(); o.data = o.data.copy(); scol.objects.link(o); o.name = nm; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); tm = {}
    for i in range(len(bm.verts) // 18):
        for j in range(3):
            for a, b in ((1, 0), (3, 2), (4, 5)): tm[bm.verts[i * 18 + a * 3 + j]] = bm.verts[i * 18 + b * 3 + j]
    dl = [bm.verts[k] for k in range(len(bm.verts)) if (k // 18) % step]; bmesh.ops.weld_verts(bm, targetmap=tm); bmesh.ops.delete(bm, geom=[v for v in dl if v.is_valid], context='VERTS'); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); return o
h1, h2 = thin_hair(1, "ZH1_Hair"), thin_hair(2, "ZH2_Hair")
lods = [lod0, lod_parts([h1 if n == "hair" else o for n, o in pc.items()], NAME + "_LOD1", 8000, scol, KEEP), lod_parts([h2 if n == "hair" else o for n, o in pc.items() if n not in ("laces", "tnailR", "tnailL", "gums", "jawbone", "forebones", "buckle", "cord", "belttail", "ribs", "masseter", "sock", "nailL", "nailR")], NAME + "_LOD2", 2500, scol, dict(KEEP, Body=1.8, Boot=2.6, Hand=1.0, Moss=.6, WorkShirt=1.05, Trousers=1.0, Head=1.25, Boils=.4, Rebar=.5))]
for o in (h1, h2): bpy.data.objects.remove(o, do_unlink=True)
for o in lods: activate(o); bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4); bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
for o in lods + list(pc.values()): o.modifiers.clear(); x = o.modifiers.new("Armature", 'ARMATURE'); x.object = rig; o.parent = rig; o.matrix_parent_inverse = Matrix.Identity(4)
vl = bpy.context.view_layer
vl.update()
for o in list(vl.objects):
    if o: o.select_set(False)
for o in [rig] + lods: o.hide_render = False; o.select_set(True)
vl.objects.active = rig
bpy.context.scene.render.fps, bpy.context.scene.render.fps_base = 30, 1.0                   # the rate the zombie clips are authored at; check takes with fbx_takes.py
bpy.ops.export_scene.fbx(filepath=OUTD + "/" + NAME + ".fbx", use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL', use_armature_deform_only=True, bake_anim=False, use_tspace=True, path_mode='RELATIVE')
for o in lods: o.hide_render = True; o.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "/" + NAME + "_v2.blend", compress=True); z_ = arr(lod0.data, "vertices", "co", 3); tick("export")
result.update(lods=[len(o.data.polygons) for o in lods], pieces=len(pc), info=INFO, tris={n: len(o.data.polygons) for n, o in pc.items()}, size=(z_.max(0) - z_.min(0)).round(3).tolist(), zmin=float(z_[:, 2].min()), log=log)
