# md remake: checks the front-boil draft of the Colossus against the current file. args: <draft folder>
#  old vertices, bones, slots unchanged; per clip: how far each candidate bone lets the new hitbox drift from the real boils; part of the new boils seen and hit (rule 0.6 m) from the front at 5, 12, 25 m, also before
import bpy, json, math, re, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D = "C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/draft_zombies/"; N = SCRIPT_ARGS[0] + "/"; sc = bpy.context.scene; result = {}
def load(p, a=False): old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p, use_anim=a); n = [o for o in bpy.data.objects if o not in old]; return next(o for o in n if o.type == 'ARMATURE'), {re.sub(r"\.\d+$", "", o.name)[-1]: o for o in n if o.type == 'MESH'}
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
load(D + "SK_Zombie_Colossus_Anims.fbx", True); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects)]; ACT = {re.sub(r"\.\d+$", "", a.name).split("|")[-1]: a for a in bpy.data.actions}; [setattr(a, "use_fake_user", True) for a in ACT.values()]
r0, M0 = load(D + "SK_Zombie_Colossus.fbx"); r1, M1 = load(N + "SK_Zombie_Colossus.fbx"); X = lambda o: np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices])
result["same bones"] = [b.name for b in r0.data.bones] == [b.name for b in r1.data.bones] and max((a.matrix_local - b.matrix_local).to_translation().length for a, b in zip(r0.data.bones, r1.data.bones)) < 1e-4
for k in "012":
    a, b = X(M0[k]), X(M1[k]); n = len(a); result["LOD" + k] = dict(triangles=[len(M0[k].data.polygons), len(M1[k].data.polygons)], old_vertices_moved_mm=round(float(np.abs(a - b[:n]).max() * 1000), 3), uv_same=bool(np.allclose([l.uv[:] for l in M0[k].data.uv_layers[0].data], [l.uv[:] for l in M1[k].data.uv_layers[0].data][:len(M0[k].data.loops)], atol=1e-4)), slots=len(M1[k].data.materials), more_than_4_weights=sum(len([g for g in v.groups if g.weight > .001]) > 4 for v in M1[k].data.vertices), unweighted=sum(sum(g.weight for g in v.groups) < .98 for v in M1[k].data.vertices))
o = M1["0"]; V = X(o); n0 = len(M0["0"].data.vertices); gn = [g.name for g in o.vertex_groups]; BN = [b.name for b in r1.data.bones]; R = {b.name: r1.matrix_world @ b.matrix_local for b in r1.data.bones}; WI = np.zeros((len(V), 4), int); WW = np.zeros((len(V), 4))
for i, v in enumerate(o.data.vertices):
    for j, g in enumerate(sorted(v.groups, key=lambda g: -g.weight)[:4]): WI[i, j] = BN.index(gn[g.group]); WW[i, j] = g.weight
WW /= WW.sum(1, keepdims=True); Vh = np.c_[V, np.ones(len(V))]; T = np.array([p.vertices[:] for p in o.data.polygons]); J = json.load(open(N + "SK_Zombie_Colossus_Anims.json")); HB = J["hitboxes"]
im = bpy.data.images.load(D + "Textures/T_Zombie_Colossus_Emission.png"); im.scale(1024, 1024); px = np.empty(1024 * 1024 * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(1024, 1024, 4)[..., :3].max(2); uv = np.array([l.uv[:] for l in o.data.uv_layers[0].data]).reshape(-1, 3, 2).mean(1) % 1; GL = px[(uv[:, 1] * 1023).astype(int), (uv[:, 0] * 1023).astype(int)] > .1; NEWT = T[:, 0] >= n0; HEADT = np.array([BN[WI[t[0], 0]].startswith(("Worm", "Head", "Jaw")) for t in T]); OLDB = GL & ~NEWT & ~HEADT; im.buffers_free()
if r1.animation_data is None: r1.animation_data_create()
def at(c, f): a = ACT[c]; r1.animation_data.action = a; r1.animation_data.action_slot = a.slots[0]; sc.frame_set(f); return {b: (r1.matrix_world @ r1.pose.bones[b].matrix) @ R[b].inverted() for b in BN}
def skin(P): A = np.array([np.array(P[b]) for b in BN]); return (np.einsum('nkij,nj->nki', A[WI], Vh)[..., :3] * WW[..., None]).sum(1)
SD = {"right": -1, "left": 1}; box = {h["name"]: h for h in HB}; dr = {s: {} for s in SD}; big = {}
for c, a in ACT.items():
    f0, f1 = map(int, a.frame_range)
    for f in range(f0, f1 + 1, max(1, (f1 - f0) // 14)):
        P = at(c, f); Y = skin(P)
        for s, g in SD.items():
            k = np.nonzero((np.arange(len(V)) >= n0) & (V[:, 0] * g > 0))[0]; h = box["Boils front " + s]; m0 = V[k].mean(0); m1 = Y[k].mean(0)
            for b in ("Shoulder_" + s[0].upper(), "FrontUpper_" + s[0].upper(), "Chest"): e = float(np.linalg.norm(np.array(P[b] @ Vector(m0)) - m1)); dr[s].setdefault(b, []).append((round(e, 3), c, f))
result["hitbox drift from the boils, worst m"] = {s: {b: max(v) for b, v in q.items()} for s, q in dr.items()}
def cap(o_, d, a, b, r):
    t = np.linspace(0, 1, 24)[:, None]; C = a * (1 - t) + b * t - o_; tc = C @ d; q = (C ** 2).sum(1) - tc ** 2; k = (q < r * r) & (tc > 0); return (tc[k] - np.sqrt(r * r - q[k])).min() if k.any() else None
def shots(c, f, d_, new=True):
    P = at(c, f); Y = skin(P); tri = np.nonzero(np.ones(len(T), bool) if new else ~NEWT)[0]; bv = BVHTree.FromPolygons(Y.tolist(), T[tri].tolist()); e = Vector((0, -d_, 1.65)); w = 80 / 1920; H = []; big_ = 0; step = .035 if d_ > 5 else .03
    for x in np.arange(-1.6, 1.6, step):
        for z in np.arange(1.9, 4.6, step):
            d = (Vector((x, -.9, z)) - e).normalized(); q = bv.ray_cast(e, d)
            if q[2] is not None and (NEWT | OLDB)[tri[q[2]]] and GL[tri[q[2]]]: H.append(d)
    ok = 0
    for d in H:
        L_ = []; dn_ = np.array(d)
        for h in HB:
            if h["bone"] not in P: continue
            if not new and h["name"].startswith("Boils front"): continue
            a, b = (h["centre"],) * 2 if h["shape"] == "sphere" else (h["start"], h["end"]); t = cap(np.array(e), dn_, np.array(P[h["bone"]] @ Vector(a)), np.array(P[h["bone"]] @ Vector(b)), h["radius"])
            if t is not None: L_.append((t, h["damage"]))
        L_.sort(); ok += bool(L_) and max(m for t, m in L_ if t < L_[0][0] + .6) == 2.
    A = step * step * ((d_ + 0.) / (d_ - .9)) ** 0; return dict(boil_area_seen_m2=round(len(H) * A, 3), counts_as_weak_spot_percent=round(100 * ok / max(1, len(H))))
def comps(tri):
    p = {}
    def f(i):
        p.setdefault(i, i)
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for t in tri: a, b, c = map(f, t); p[a] = b; p[f(b)] = f(c)
    g = {}; [g.setdefault(f(i), []).append(i) for i in p]; return sorted(g.values(), key=len)
CO = comps(T[NEWT].tolist()); result["new pieces, points each"] = [len(c) for c in CO]; OT = T[~NEWT]; TS_ = {}
def near(Y): return BVHTree.FromPolygons(Y.tolist(), OT.tolist())
def signed(bv, P): return np.array([(Vector(p) - q[0]).dot(q[1]) for p in P for q in [bv.find_nearest(Vector(p))]])
s0 = signed(near(V), V[n0:]); dome = np.nonzero(s0 > .03)[0]; SK_ = T[~NEWT & np.array([not BN[WI[t[0], 0]].startswith(("Rag", "Reach", "Head", "Jaw", "Worm")) for t in T])]; bk = BVHTree.FromPolygons(V.tolist(), SK_.tolist()); AT = [bk.find_nearest(Vector(p)) for p in V[n0:]]; hug = np.array([i for i, q in enumerate(AT) if q[3] < .045 and s0[i] < .03]); TI = np.array([SK_[q[2]] for q in AT]); from_rest = lambda Y: ((Y[n0:] - Y[TI].mean(1)) * nrm(Y)).sum(1); nrm = lambda Y: (lambda c: c / np.linalg.norm(c, axis=1)[:, None])(np.cross(Y[TI[:, 1]] - Y[TI[:, 0]], Y[TI[:, 2]] - Y[TI[:, 0]])); g0 = from_rest(V); W0 = {i + n0: k for k, c in enumerate(CO) for i in [j - n0 for j in c]}; bur, gap = {}, {}; dt = lambda P, b: P[b].to_3x3()
for c in ACT:
    f0, f1 = map(int, ACT[c].frame_range)
    for f in range(f0, f1 + 1, 12 if f1 - f0 > 60 else 6):
        Y = skin(at(c, f)); s1 = signed(near(Y), Y[n0:]); q = {}
        for i in dome: q.setdefault(W0[i + n0], []).append(s1[i] < -.004)
        for k, v in q.items(): bur[c] = max(bur.get(c, (0,)), (round(100 * np.mean(v)), f, V[CO[k]].mean(0).round(2).tolist()))
        h1 = from_rest(Y) - g0; k = hug[np.argmax(h1[hug])]; gap[c] = max(gap.get(c, (0,)), (round(1000 * float(h1[k])), f, V[n0 + k].round(2).tolist()))
result["most buried boil, % of its round part, frame, where"] = bur; result["bed or rim lifted off the skin, worst mm, frame, where"] = gap
BNT = np.array([BN[WI[t[0], 0]] for t in T])
def mask(c, f, d_):
    P = at(c, f); Y = skin(P); bv = BVHTree.FromPolygons(Y.tolist(), T.tolist()); e = Vector((0, -d_, 1.65)); tot = bad = 0; hh = [h for h in HB if h["bone"] in P]
    for x in np.arange(-1., 1., .05):
        for z in np.arange(1.6, 4.8, .05):
            d = (Vector((x, -1.5, z)) - e).normalized(); q = bv.ray_cast(e, d)
            if q[2] is None or BNT[q[2]] not in ("Head", "Jaw"): continue
            L_ = []
            for h in hh:
                a, b = (h["centre"],) * 2 if h["shape"] == "sphere" else (h["start"], h["end"]); t = cap(np.array(e), np.array(d), np.array(P[h["bone"]] @ Vector(a)), np.array(P[h["bone"]] @ Vector(b)), h["radius"])
                if t is not None: L_.append((t, h["damage"], h["name"]))
            L_.sort(); w = [n for t, m, n in L_ if t < L_[0][0] + .6 and m == 2.]; tot += 1; bad += any(n.startswith("Boils front") for n in w)
    return round(100 * bad / max(1, tot), 1)
result["shots at mask and jaw that count as a front boil, %"] = {"%s %d %d m" % (c, f, d): mask(c, f, d) for c, f, d in [("Idle", 0, 5), ("Idle", 0, 12), ("Idle", 0, 25), ("Walk", 48, 12), ("Turn_L", 66, 8), ("Turn_R", 66, 8), ("Hand_Slam", 18, 8), ("Roar", 150, 8)] if c in ACT}
result["clips"] = sorted(ACT); idl = next(c for c in ACT if c.endswith("Idle")); wk = next(c for c in ACT if c.endswith("Walk"))
result["seen from the front"] = {"%s %d, %d m, %s" % (c.split("_")[-1], f, d, "new" if n else "before"): shots(c, f, d, n) for c, f, d, n in [(idl, 0, d, n) for d in (5, 12, 25) for n in (0, 1)] + [(wk, 20, 12, 1), (wk, 50, 12, 1)]}
