# md remake: key, check, export (exec'd at the end of chr_soldier_anims_v3.py)
BN = [b.name for b in S.B]
def skin_data(obs):
    """rest vertices and bone weights of the LOD2 body plus the glove this set shows"""
    V, Wt = [], []
    for lod in obs:
        w = np.zeros((len(lod.data.vertices), len(BN)), np.float32)
        for v in lod.data.vertices:
            for g in v.groups:
                n = lod.vertex_groups[g.group].name
                if n in BN: w[v.index, BN.index(n)] = g.weight
        Wt.append(w / np.maximum(w.sum(1, keepdims=True), 1e-6)); V.append(np.array([[*(rig.matrix_world.inverted() @ lod.matrix_world @ v.co), 1] for v in lod.data.vertices], np.float32))
    return np.concatenate(V), np.concatenate(Wt)
_L = lambda *n: [bpy.data.objects[SN + x] for x in n if SN + x in bpy.data.objects]; SKIN = {"Rifle": skin_data(_L("_LOD2", "_GloveL_Open_LOD2")), "Pistol": skin_data(_L("_LOD2", "_GloveL_Closed_LOD2"))}; SKIN["Smg"] = SKIN["Rifle"]; V0, W_ = SKIN["Rifle"]; RI = np.array([np.array(S.ri[n]) for n in BN])
GV = np.array([[*(o.matrix_world @ v.co), 1] for o in GUN if o.type == 'MESH' for v in list(o.data.vertices)[::3]], np.float32)
def skin(M): A = np.einsum('bij,bjk->bik', np.array([np.array(M[n]) for n in BN]), RI); return np.einsum('vb,bij,vj->vi', W_, A[:, :3], V0)
def gverts(G): return GV @ np.array(G)[:3].T
def gun_low(): return min(gverts(G)[:, 2].min() for G in (S.G, S.GL) if G is not None)
def build(name, spec):
    f, n, loop, info = spec; S.stat = {}; fr = []; worst = {}; low = []; polys = {"Left": [], "Right": []}
    for i in range(n + 1): P = f((i % n) / n if loop else i / n); S.solve(P); [polys[k].append(S.swv[k]) for k in polys]
    sm = {}                                                                                              # elbow swivel: smoothed over the clip, periodic for loops
    for k, v in polys.items():
        v = np.array(v[:-1] if loop else v, float); r = 6; w = np.hanning(2 * r + 3)[1:-1]; w /= w.sum(); e = np.concatenate([v[-r:], v, v[:r]]) if loop else np.pad(v, r, 'edge'); s_ = np.convolve(e, w, 'valid'); sm[k] = np.append(s_, s_[0]) if loop else s_
    S.stat = {}; Ms = []
    for i in range(n + 1):
        P = f((i % n) / n if loop else i / n); M = S.solve(P, {k: float(sm[k][i]) for k in sm}); Ms.append((M, S.G.copy(), S.GL.copy() if S.GL is not None else None))
        for k, v in S.err.items(): worst[k] = max(worst.get(k, 0), v)
        low.append(min(skin(M)[:, 2].min(), gun_low()))
    st = {k: np.array(v) for k, v in S.stat.items()}; rep = dict(reach_mm={k: round(v * 1000, 1) for k, v in worst.items() if v > .0005}, lowest_mm=[round(min(low) * 1000), round(max(low) * 1000)], knees=[round(float(min(st["kneeL"].min(), st["kneeR"].min()))), round(float(max(st["kneeL"].max(), st["kneeR"].max())))])
    for sd in ("Left", "Right"): a = st[sd]; rep[sd[0] + " wrist bend/twist, elbow"] = [round(float(a[:, 0].max())), [round(float(a[:, 1].min())), round(float(a[:, 1].max()))], [round(float(a[:, 2].min())), round(float(a[:, 2].max()))]]
    acc = np.array([[M[b].translation[:] for b in BN] for M, *_ in Ms]); d2 = np.linalg.norm(np.diff(np.concatenate([acc, acc[1:3]]) if loop else acc, 2, axis=0), axis=2); j = np.unravel_index(d2.argmax(), d2.shape); rep["max jerk"] = [round(float(d2.max()) * 1000, 1), int(j[0]) + 1, BN[j[1]]]
    return [S.basis(M) for M, *_ in Ms], rep, Ms
def key(name, frames):
    act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act; pv = {}
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
    for i, B_ in enumerate(frames):
        for n, m in B_.items():
            l, q, _ = m.decompose(); q = -q if n in pv and q.dot(pv[n]) < 0 else q; pv[n] = q; p = rig.pose.bones[n]; p.rotation_quaternion = q; p.keyframe_insert("rotation_quaternion", frame=i, group=n)
            if n == "Hips": p.location = l; p.keyframe_insert("location", frame=i, group=n)
    for c in act.layers[0].strips[0].channelbags[0].fcurves:
        for k in c.keyframe_points: k.interpolation = 'LINEAR'
    return act
ONLY = [x for x in os.environ.get("BL_CLIPS", "").split(",") if x]; ACTS = {}; META = []; SOLVED = {}
BANK = {"Rifle": (S, CL, GV), **({"Pistol": (SP, CLP, GVP)} if "Pistol" in SETS else {}), **({"Smg": (SM, CLS, GVS)} if "Smg" in SETS else {})}
for W in [w for w in SETS if w in os.environ.get("BL_SETS", ",".join(SETS)).split(",")]:                # BL_SETS + BL_CLIPS: quick partial runs
    S, CK_, GV = BANK[W]; V0, W_ = SKIN[W]
    for k, spec in CK_.items():
        if ONLY and k not in ONLY: continue
        nm = "A_Soldier_" + W + k; fr, rep, SOLVED[nm] = build(nm, spec); ACTS[nm] = key(nm, fr); result[nm] = rep; META.append(dict(clip=nm, frames=spec[1], fps=FPS, seconds=round(spec[1] / FPS, 4), loop=spec[2], **spec[3]))
rig.animation_data.action = None
for p in rig.pose.bones: p.matrix_basis = Matrix.Identity(4)
