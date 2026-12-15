# md: shared zombie generator v3 (loaded after _bl_common.py by chr_zombie_*.py). Not run on its own.
# Pipeline (all upright until the rig step):
#   skin-modifier body incl. skull nodes, 4 fingers + thumb per hand, 5 toes per foot (or boot block), subdiv 3
#   -> procedural sculpt (skull, face, muscles, ribs through wounds) -> torn cloth / boot shells        = MID mesh
#   -> HIGH = MID + fine displacement (wrinkles, pores, veins, wound depressions) + per-vertex colour/masks
#   -> LOW  = MID quadric-decimated to budget; hard-surface extras (teeth, nails, ears, eyes, plates, straps, chains,
#             rebar, soles, spurs) are built once at game resolution and added to both
#   -> UV LOW, Cycles bake HIGH->LOW: BaseColor, smoothness/metal, emission, tangent Normal, AO
#   -> Humanoid rig (21 bones), numpy nearest-bone weights, hunch baked into rest pose -> renders -> FBX.
import mathutils.noise as noise
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
import numpy as np

(KIND_SKIN, KIND_CLOTH, KIND_CLOTH2, KIND_BONE, KIND_GLOW, KIND_METAL, KIND_CHITIN,
 KIND_LEATHER, KIND_RUBBER, KIND_TOOTH, KIND_NAIL, KIND_EYE) = range(12)
LAYERS_F = ("gm", "dk", "gum", "edge", "hd")


def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return Vector(a).lerp(Vector(b), max(0.0, min(1.0, t)))


def _layers(bm):
    L = {"kind": bm.verts.layers.int.get("kind") or bm.verts.layers.int.new("kind")}
    for n in LAYERS_F:
        L[n] = bm.verts.layers.float.get(n) or bm.verts.layers.float.new(n)
    return L


def build_zombie(cfg):
    NAME = cfg["name"]
    SUF = cfg.get("suffix", "_v4")
    coll = begin("BL_" + NAME)
    rnd = random.Random(cfg.get("seed", 1))
    K, W, A, HS = cfg.get("K", 1.0), cfg.get("W", 1.0), cfg.get("A", 1.0), cfg.get("HS", 1.0)
    TR, AR, LR = cfg.get("torso_r", 1.0), cfg.get("arm_r", (1.0, 1.0)), cfg.get("leg_r", 1.0)
    HW = cfg.get("head_w", 1.0)
    HEAD0 = Vector((0, 0, 1.6))
    NECK_DROP = cfg.get("neck_drop", 0.0)
    hk = HS * K
    seedv = Vector((cfg.get("seed", 1) * 1.7, 3.1, 5.3))

    def T(p):
        return Vector((p[0] * W, p[1], p[2])) * K

    def ARM(s, p):
        sh = Vector((s * 0.17, 0.03, 1.45))
        return T(sh) + (Vector(p) - sh) * A * K

    def HEADP(p):
        return T(HEAD0) + Vector((0, 0, -NECK_DROP)) + Vector((p[0] * HW, p[1], p[2])) * hk

    # ------------------------------------------------------------ skeleton (Humanoid names)
    B = {"Hips": (T((0, 0, 0.96)), T((0, 0, 1.08)), None),
         "Spine": (T((0, 0, 1.08)), T((0, 0.01, 1.26)), "Hips"),
         "Chest": (T((0, 0.01, 1.26)), T((0, 0.02, 1.44)), "Spine"),
         "Neck": (T((0, 0.02, 1.48)), HEADP((0, 0, 0)), "Chest"),
         "Head": (HEADP((0, 0, 0)), HEADP((0, -0.02, 0.2)), "Neck")}
    for s, n in ((1, "Left"), (-1, "Right")):
        B[n + "Shoulder"] = (T((s * 0.03, 0.02, 1.43)), ARM(s, (s * 0.17, 0.03, 1.45)), "Chest")
        B[n + "UpperArm"] = (ARM(s, (s * 0.17, 0.03, 1.45)), ARM(s, (s * 0.416, 0.03, 1.224)), n + "Shoulder")
        B[n + "LowerArm"] = (ARM(s, (s * 0.416, 0.03, 1.224)), ARM(s, (s * 0.628, 0.0, 1.012)), n + "UpperArm")
        B[n + "Hand"] = (ARM(s, (s * 0.628, 0.0, 1.012)), ARM(s, (s * 0.77, -0.02, 0.87)), n + "LowerArm")
        B[n + "UpperLeg"] = (T((s * 0.1, 0.0, 0.93)), T((s * 0.11, -0.01, 0.52)), "Hips")
        B[n + "LowerLeg"] = (T((s * 0.11, -0.01, 0.52)), T((s * 0.12, 0.02, 0.09)), n + "UpperLeg")
        B[n + "Foot"] = (T((s * 0.12, 0.02, 0.09)), T((s * 0.12, -0.1, 0.03)), n + "LowerLeg")
        B[n + "Toes"] = (T((s * 0.12, -0.1, 0.03)), T((s * 0.12, -0.19, 0.02)), n + "Foot")
    BN = list(B.keys())

    def bone_dist_matrix(P):
        """numpy (N, nbones) distance to each bone segment, with side / shoulder rules."""
        D = np.empty((len(P), len(BN)), dtype=np.float64)
        chest_z = B["Chest"][0].z
        for j, n in enumerate(BN):
            a, b = np.array(B[n][0]), np.array(B[n][1])
            ab = b - a
            t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
            d = np.linalg.norm(P - (a + t[:, None] * ab), axis=1)
            if "Left" in n:
                d[P[:, 0] < -0.015] = 1e9
            if "Right" in n:
                d[P[:, 0] > 0.015] = 1e9
            if n.endswith("Shoulder"):
                d[P[:, 2] < chest_z] = 1e9
            D[:, j] = d
        return D

    # ------------------------------------------------------------ skin-modifier skeleton
    pts, rad, edges = [], [], []
    def P(co, r, m=1.0):
        r = r if isinstance(r, tuple) else (r, r)
        pts.append(Vector(co)); rad.append((r[0] * m * K, r[1] * m * K)); return len(pts) - 1
    tr = TR
    pel = P(T((0, 0.0, 0.94)), (0.15, 0.11), tr)
    bel = P(T((0, -0.02, 1.1)), cfg.get("belly_r", (0.15, 0.13)), tr)
    che = P(T((0, 0.01, 1.3)), (0.16, 0.105), tr)
    upc = P(T((0, 0.025, 1.44)), (0.11, 0.085), tr * cfg.get("upc_r", 1.0))
    nek = P(T((0, 0.02, 1.53)) + Vector((0, 0, -NECK_DROP * 0.5)), 0.048, cfg.get("neck_r", 1.0))
    edges += [(pel, bel), (bel, che), (che, upc), (upc, nek)]
    # skull: hinge level, cranium, elongated back, crown, brow, cheekbones, jaw angles, chin
    hs_ = HS
    cb, jd, br = cfg.get("cranium_back", 0.0), 0.0, cfg.get("brow", 1.0)
    # the skull itself is a separate dense mesh (see SKULL below); the skin skeleton only carries the neck into it
    hb = P(HEADP((0, 0.026, -0.004)), 0.045 * hs_)
    edges += [(nek, hb)]

    fingertips = []   # (tip position, direction, scale)
    toetips = []
    for s in (1, -1):
        ar = AR[0] if s > 0 else AR[1]
        hsc = cfg.get("hand_s", (1.0, 1.0))[0 if s > 0 else 1]
        sh = P(ARM(s, (s * 0.17, 0.03, 1.45)), 0.056, max(ar, tr * 0.8))
        bi = P(ARM(s, (s * 0.29, 0.03, 1.34)), 0.044, ar * cfg.get("bicep", 1.0))
        el = P(ARM(s, (s * 0.416, 0.03, 1.224)), 0.034, ar)
        fa = P(ARM(s, (s * 0.49, 0.02, 1.15)), 0.04, ar * cfg.get("forearm", 1.0))
        wpos = ARM(s, (s * 0.628, 0.0, 1.012))
        wr = P(wpos, 0.026, ar * 0.9)
        edges += [(upc, sh), (sh, bi), (bi, el), (el, fa), (fa, wr)]
        # hand frame
        fpos = ARM(s, (s * 0.77, -0.02, 0.87))
        d = (fpos - wpos).normalized()
        side = (Vector((0, 1, 0)) - d * d.y).normalized()          # finger spread axis (front/back)
        inward = Vector((-s, 0, 0)) - d * (-s * d.x)
        inward = (inward - side * inward.dot(side)).normalized()     # curl toward the palm side
        hS = K * hsc
        palm = P(wpos + d * 0.045 * hS, 0.025 * hsc)
        edges += [(wr, palm)]
        curl = cfg.get("curl", 1.0)
        for i, (off, L) in enumerate(((-0.025, 0.068), (-0.008, 0.08), (0.009, 0.076), (0.025, 0.06))):
            L *= cfg.get("finger_len", 1.0) * hS
            base = wpos + d * 0.085 * hS + side * off * hS
            cu = curl * rnd.uniform(0.7, 1.3)
            p1 = base + d * L * 0.42 + inward * L * 0.06 * cu
            pm = base + d * L * 0.58 + inward * L * 0.11 * cu
            p2 = base + d * L * 0.74 + inward * L * 0.18 * cu
            tip = base + d * L * 0.98 + inward * L * 0.38 * cu
            fr = hsc * cfg.get("finger_r", 1.0)
            i0 = P(base, 0.0086 * fr); ia = P(base.lerp(p1, 0.5), 0.0066 * fr); i1 = P(p1, 0.0078 * fr)
            im = P(pm, 0.006 * fr); i2 = P(p2, 0.0068 * fr); i3 = P(tip, 0.0052 * fr)
            edges += [(palm, i0), (i0, ia), (ia, i1), (i1, im), (im, i2), (i2, i3)]
            fingertips.append((tip, (tip - p2).normalized(), hsc))
        tb = wpos + d * 0.03 * hS - side * 0.024 * hS + inward * 0.012 * hS
        t1 = tb + (d * 0.55 - side * 0.55 + inward * 0.25).normalized() * 0.034 * hS
        t2 = t1 + (d * 0.8 - side * 0.25 + inward * 0.3).normalized() * 0.03 * hS
        j0 = P(tb, 0.0115 * hsc); ja = P(tb.lerp(t1, 0.5), 0.0085 * hsc); j1 = P(t1, 0.0092 * hsc)
        jb = P(t1.lerp(t2, 0.5), 0.007 * hsc); j2 = P(t2, 0.006 * hsc)
        edges += [(wr, j0), (j0, ja), (ja, j1), (j1, jb), (jb, j2)]
        fingertips.append((t2, (t2 - t1).normalized(), hsc))
        # legs + feet
        fs = cfg.get("foot_s", 1.0)
        hp = P(T((s * 0.1, 0.0, 0.9)), 0.08, LR)
        th = P(T((s * 0.105, -0.005, 0.72)), 0.064, LR)
        kn = P(T((s * 0.11, -0.012, 0.52)), 0.044, LR)
        ca = P(T((s * 0.115, 0.015, 0.34)), 0.05, LR * cfg.get("calf", 1.0))
        apos = T((s * 0.12, 0.02, 0.1))
        an = P(apos, 0.032, LR * 0.9)
        edges += [(pel, hp), (hp, th), (th, kn), (kn, ca), (ca, an)]
        FK = K * fs
        heel = P(apos + Vector((0, 0.03, -0.055)) * FK, 0.03 * fs)
        mid = P(apos + Vector((0, -0.05, -0.05)) * FK, (0.034 * fs, 0.026 * fs))
        ball = P(apos + Vector((0, -0.11, -0.072)) * FK, 0.03 * fs)
        edges += [(an, heel), (an, mid), (mid, ball)]
        if cfg.get("toes", True):
            for i, (ox, L, r, sp) in enumerate(((-0.026, 0.055, 0.0125, -0.05), (-0.011, 0.05, 0.0095, 0.0),
                                                (0.002, 0.045, 0.009, 0.06), (0.014, 0.04, 0.0085, 0.12), (0.025, 0.034, 0.008, 0.2))):
                ox *= s   # big toe on the medial side
                dirt_ = Vector((sp * s, -1, 0)).normalized()
                base = Vector(pts[ball]) + Vector((ox * FK, -0.018 * FK, -0.012 * FK))
                tm = base + dirt_ * L * 0.5 * FK + Vector((0, 0, 0.004 * FK))
                tt = base + dirt_ * L * FK + Vector((0, 0, -0.003 * FK))
                k0 = P(base, r * fs); kq = P(base.lerp(tm, 0.5), r * 0.8 * fs); k1 = P(tm, r * 0.92 * fs)
                kr = P(tm.lerp(tt, 0.5), r * 0.78 * fs); k2 = P(tt, r * 0.72 * fs)
                edges += [(ball, k0), (k0, kq), (kq, k1), (k1, kr), (kr, k2)]
                toetips.append((tt, dirt_, fs * r / 0.0125))
        else:
            toe = P(apos + Vector((0, -0.17, -0.07)) * FK, 0.036 * fs)
            edges += [(ball, toe)]

    sk_me = bpy.data.meshes.new(NAME + "_skel")
    sk_me.from_pydata([tuple(p) for p in pts], edges, [])
    sk = bpy.data.objects.new(NAME + "_skel", sk_me)
    coll.objects.link(sk)
    skm = sk.modifiers.new("Skin", 'SKIN')
    skm.branch_smoothing = 0.5
    for i, r in enumerate(rad):
        sk_me.skin_vertices[0].data[i].radius = r
    sk_me.skin_vertices[0].data[pel].use_root = True
    sub = sk.modifiers.new("Sub", 'SUBSURF')
    sub.levels = sub.render_levels = cfg.get("subd", 3)
    dg = bpy.context.evaluated_depsgraph_get()
    mid_me = bpy.data.meshes.new_from_object(sk.evaluated_get(dg))
    bpy.data.objects.remove(sk, do_unlink=True)
    bpy.data.meshes.remove(sk_me)

    bm = bmesh.new()
    bm.from_mesh(mid_me)
    bpy.data.meshes.remove(mid_me)
    L = _layers(bm)
    # ---- SKULL: dense icosphere projected onto a soft union of ellipsoids (cranium, maxilla, mandible, chin,
    #      brow ridge, cheekbones, jaw angles, occipital); per-type proportions come from cfg
    def Rr(r):
        return Vector((r[0] * HW * hk, r[1] * hk, r[2] * hk))
    GAPE = math.radians(cfg.get("gape", 12.0))
    HINGE = Vector((0.0, -0.004, 0.0))
    def jrot(q):      # open the lower jaw about the hinge axis (head-local)
        q = Vector(q); r_ = q - HINGE
        return HINGE + Vector((r_.x, r_.y * math.cos(GAPE) - r_.z * math.sin(GAPE), r_.y * math.sin(GAPE) + r_.z * math.cos(GAPE)))
    ELL = [(HEADP((0, 0.012 + cb * 0.5, 0.095)), Rr((0.074, 0.09 + cb * 0.6, 0.084))),
           (HEADP((0, 0.05 + cb, 0.085)), Rr((0.06, 0.05, 0.06))),
           (HEADP((0, -0.034, 0.05)), Rr((0.054, 0.048, 0.05))),             # maxilla / mid-face
           (HEADP((0, -0.058, 0.014)), Rr((0.03, 0.024, 0.016))),            # upper alveolar (muzzle)
           (HEADP((0, -0.063, 0.098)), Rr((0.064 * br ** 0.3, 0.02, 0.014 * br))),
           (HEADP((0.046, -0.044, 0.05)), Rr((0.021, 0.026, 0.014))), (HEADP((-0.046, -0.044, 0.05)), Rr((0.021, 0.026, 0.014))),
           (HEADP((0, 0.014, -0.03)), Rr((0.031, 0.032, 0.05)))]             # throat column, tucked under the jaw
    # mandible: a bony U - rami at the hinge in front of the ear, angles, a chain along each jaw body, chin, lower alveolar
    MJ = []
    for s_ in (1, -1):
        MJ += [((s_ * 0.047, -0.01, -0.01), (0.011, 0.015, 0.024)), ((s_ * 0.045, -0.01, -0.034), (0.012, 0.016, 0.012))]
        for t_ in (0.0, 0.25, 0.5, 0.75, 1.0):
            a_ = Vector((s_ * 0.044, -0.014, -0.038)); b_ = Vector((s_ * 0.016, -0.066, -0.044))
            q_ = a_.lerp(b_, t_)
            MJ.append((tuple(q_), (0.0095, 0.012, 0.012)))
    MJ += [((0, -0.07, -0.046), (0.021, 0.014, 0.017)), ((0, -0.058, -0.022), (0.027, 0.02, 0.013))]
    for q_, r_ in MJ:
        ELL.append((HEADP(jrot(q_)), Rr(r_)))
    # masseter and cheek fill: ties the opened mandible back to the cheekbone so the jaw never looks detached
    for s_ in (1, -1):
        for q_, r_ in (((s_ * 0.044, -0.018, 0.012), (0.014, 0.022, 0.032)), ((s_ * 0.033, -0.048, 0.0), (0.012, 0.018, 0.02))):
            qq = Vector(q_).lerp(jrot(q_), 0.5)
            ELL.append((HEADP(qq), Rr(r_)))
    Hc = HEADP((0, -0.005, 0.05))
    kk = 1.0 / (0.005 * hk)
    def skull_t(d):
        acc = []
        for c, R in ELL:
            o = Hc - c
            o = Vector((o.x / R.x, o.y / R.y, o.z / R.z)); dd = Vector((d.x / R.x, d.y / R.y, d.z / R.z))
            a = dd.dot(dd); b = 2 * o.dot(dd); c2 = o.dot(o) - 1
            disc = b * b - 4 * a * c2
            if disc < 0:
                continue
            t = (-b + math.sqrt(disc)) / (2 * a)
            if t > 0:
                acc.append(t)
        if not acc:
            return 0.04 * hk
        m = max(acc)
        return m + math.log(sum(math.exp(kk * (t - m)) for t in acc)) / kk
    res = bmesh.ops.create_icosphere(bm, subdivisions=cfg.get("skull_sub", 5), radius=1.0)
    for v in res["verts"]:
        d = v.co.normalized()
        v.co = Hc + d * skull_t(d)
        v[L["hd"]] = 1.0
    bm.verts.ensure_lookup_table()
    bm.normal_update()
    base_verts = list(bm.verts)
    kd = KDTree(len(base_verts))
    for i, v in enumerate(base_verts):
        kd.insert(v.co, i)
    kd.balance()
    normals0 = [v.normal.copy() for v in base_verts]

    def push(p, r, amt, mask=None, mval=1.0):
        co, i0, _ = kd.find(Vector(p))
        c = base_verts[i0].co.copy()
        for co, i, d in kd.find_range(c, r):
            f = (1 - (d / r) ** 2) ** 2
            base_verts[i].co += normals0[i] * amt * f
            if mask is not None:
                base_verts[i][L[mask]] = max(base_verts[i][L[mask]], f * mval)
        return c

    def wound_val(p):
        return sstep(cfg.get("wound_t", 0.35), cfg.get("wound_t", 0.35) + 0.12,
                     noise.noise(p * cfg.get("wound_f", 3.2) + seedv * 4))

    # ------------------------------------------------------------ skull + face sculpt (head-local coordinates)
    face_c = {}
    FACE = [
        ("sockL", (0.031, -0.066, 0.07), 0.03, -0.026, "dk"), ("sockR", (-0.031, -0.066, 0.07), 0.03, -0.026, "dk"),
        ("browL", (0.031, -0.074, 0.098), 0.026, 0.009 * br, None), ("browR", (-0.031, -0.074, 0.098), 0.026, 0.009 * br, None),
        ("templeL", (0.064, -0.028, 0.098), 0.034, -0.016, None), ("templeR", (-0.064, -0.028, 0.098), 0.034, -0.016, None),
        ("cheekL", (0.05, -0.052, 0.05), 0.02, 0.009, None), ("cheekR", (-0.05, -0.052, 0.05), 0.02, 0.009, None),
        ("hollowL", (0.045, -0.05, 0.014), 0.026, -0.015, None), ("hollowR", (-0.045, -0.05, 0.014), 0.026, -0.015, None),
        ("hingeL", (0.056, -0.004, -0.008), 0.02, 0.007, None), ("hingeR", (-0.056, -0.004, -0.008), 0.02, 0.007, None),
        ("nose", (0.0, -0.082, 0.045), 0.017, -0.022, "dk"), ("bridge", (0.0, -0.08, 0.072), 0.012, 0.005, None),
        ("philtrum", (0.0, -0.079, 0.027), 0.012, -0.004, None),
        ("earholeL", (0.07, 0.004, 0.055), 0.014, -0.008, "dk"), ("earholeR", (-0.07, 0.004, 0.055), 0.014, -0.008, "dk"),
    ]
    for key, p, r, a, m in FACE:
        face_c[key] = push(HEADP(p), r * hk, a * hk, m, 1.0)
    # neck: sternocleidomastoid ridges from behind the jaw hinge to the sternal notch, hollow throat under the jaw
    for s_ in (1, -1):
        a_ = HEADP((s_ * 0.046, 0.022, -0.012)); b_ = T((s_ * 0.022, -0.062, 1.455))
        for i_ in range(8):
            push(a_.lerp(b_, i_ / 7), 0.014 * K, 0.0055 * K * cfg.get("tendon", 1.0))
    push(HEADP((0, -0.03, -0.075)), 0.028 * hk, -0.009 * hk)
    if cfg.get("adams_apple", False):
        push(T((0, -0.045, 1.5)), 0.012 * K, 0.006 * K)
    # anatomy: pecs, delts, biceps, forearms, glutes, knees, calves, collarbones, spine, scapulae
    MS = cfg.get("muscle", 1.0)
    anat = []
    for s in (1, -1):
        ar = AR[0] if s > 0 else AR[1]
        anat += [(T((s * 0.07, -0.085, 1.34)), 0.075, 0.014), (ARM(s, (s * 0.19, 0.02, 1.43)), 0.06, 0.012 * ar),
                 (ARM(s, (s * 0.3, -0.01, 1.33)), 0.045, 0.009 * ar), (ARM(s, (s * 0.47, -0.005, 1.17)), 0.04, 0.008 * ar),
                 (T((s * 0.08, 0.1, 0.88)), 0.08, 0.018), (T((s * 0.11, -0.052, 0.52)), 0.03, 0.012),
                 (T((s * 0.115, 0.05, 0.36)), 0.06, 0.014), (T((s * 0.08, -0.068, 1.455)), 0.035, 0.01),
                 (T((s * 0.08, 0.09, 1.36)), 0.06, 0.01), (T((s * 0.07, -0.09, 1.12)), 0.04, 0.006)]
    for i in range(9):
        anat.append((T((0, 0.105, 1.1 + i * 0.042)), 0.026, 0.008))
    for p, r, a in anat + [(T(p), r, a) for p, r, a in cfg.get("muscles", [])]:
        push(p, r * K, a * K * MS)
    # rib cage: ridges on the flanks, stronger where the skin is torn open
    for v in base_verts:
        x, y, z = v.co / K
        if 1.18 < z < 1.42 and abs(x) > 0.05 * W and y < 0.05:
            w = wound_val(v.co / K)
            v.co += v.normal * K * cfg.get("ribs", 1.0) * (0.004 + 0.009 * w) * max(0.0, math.sin((z - 1.18) * 105))
    # blended growths
    nodule_pts = []
    for (p, r, a, lumps) in cfg.get("growths", []):
        c = push(T(p), r * K, a * K, "gm", 1.0)
        for j in range(lumps):
            off = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized() * r * K * 0.55
            cc = push(c + off, r * K * rnd.uniform(0.3, 0.5), a * K * rnd.uniform(0.3, 0.6), "gm", 1.0)
            if rnd.random() < 0.7:
                nodule_pts.append(cc)
    bm.normal_update()

    # ---- MOUTH: cut a real opening into the skull mesh, roll the rim inward into thick torn lips, then a dark pocket
    HO = T(HEAD0) + Vector((0, 0, -NECK_DROP))
    def to_loc(co):
        q = (co - HO) / hk
        return Vector((q.x / HW, q.y, q.z))
    zu = 0.009
    lowlip = jrot((0, -0.074, -0.014))
    zl = lowlip.z
    zc, mh = (zu + zl) / 2, (zu - zl) / 2 + 0.003
    mw = cfg.get("mouth_w", 0.027)
    tear = cfg.get("lip_tear", 0.3)
    hole = []
    for f in bm.faces:
        if f.verts[0][L["hd"]] < 0.5:
            continue
        c = to_loc(f.calc_center_median())
        if c.y > -0.025 or abs(c.x) > mw * 1.6:
            continue
        rr = math.sqrt((c.x / mw) ** 2 + ((c.z - zc) / mh) ** 2)
        if rr < 1.0 + tear * noise.noise(Vector((c.x * 150, 3.3, c.z * 150)) + seedv):
            hole.append(f)
    bmesh.ops.delete(bm, geom=hole, context='FACES')
    bedge = [e for e in bm.edges if e.is_boundary and e.verts[0][L["hd"]] > 0.5]
    rim0 = {v for e in bedge for v in e.verts}
    for v in rim0:
        v[L["gum"]] = 0.55
    ret = bmesh.ops.extrude_edge_only(bm, edges=bedge)
    nv1 = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
    for v in nv1:
        q = to_loc(v.co)
        q = Vector((q.x * 0.9, q.y + 0.009, zc + (q.z - zc) * 0.75))
        v.co = HEADP(q)
        v[L["gum"]] = 1.0; v[L["dk"]] = 0.25
    e1 = [e for e in bm.edges if e.is_boundary and all(x in set(nv1) for x in e.verts)]
    ret2 = bmesh.ops.extrude_edge_only(bm, edges=e1)
    nv2 = [g for g in ret2["geom"] if isinstance(g, bmesh.types.BMVert)]
    for v in nv2:
        q = to_loc(v.co)
        q = Vector((q.x * 0.78, -0.024 - 0.006 * (q.x / mw) ** 2, zc - 0.006 + (q.z - zc) * 0.85))
        v.co = HEADP(q)
        v[L["gum"]] = 0.0; v[L["dk"]] = 1.0
    sv2 = set(nv2)
    e2 = [e for e in bm.edges if e.is_boundary and all(x in sv2 for x in e.verts)]
    fill = bmesh.ops.holes_fill(bm, edges=e2, sides=0)
    for f in fill["faces"]:
        for v in f.verts:
            v[L["dk"]] = 1.0
    bm.normal_update()

    # vertex labels (nearest bone) for cloth regions
    Pn = np.array([tuple(v.co) for v in bm.verts])
    lab = np.argmin(bone_dist_matrix(Pn), axis=1)
    for i, v in enumerate(bm.verts):
        v.index = i
    label_of = lambda v: BN[lab[v.index]]
    foot_bounds = []
    for side_ in ("Left", "Right"):
        fv = [v.co.copy() for v in bm.verts if label_of(v) in (side_ + "Foot", side_ + "Toes") and v.co.z < 0.12 * K]
        if fv:
            xs = [p.x for p in fv]; ys = [p.y for p in fv]; zs = [p.z for p in fv]
            foot_bounds.append((min(xs), max(xs), min(ys), max(ys), min(zs)))

    # ------------------------------------------------------------ torn cloth / boot shells
    def shell(cl):
        faces = []
        for f in bm.faces:
            if any(v[L["kind"]] != KIND_SKIN for v in f.verts):
                continue
            bn = label_of(f.verts[0])
            if not any(bn.endswith(b) for b in cl["bones"]):
                continue
            c = f.calc_center_median()
            z = c.z / K
            hem = cl["hem"] + cl.get("hem_jag", 0.05) * noise.noise(c / K * 9.0) + cl.get("hem_tilt", 0.0) * (c.x / K)
            if hem < z < cl["top"] + 0.025 * noise.noise(c / K * 7.0):
                faces.append(f)
        if not faces:
            return
        res = bmesh.ops.duplicate(bm, geom=faces)
        nf = [g for g in res["geom"] if isinstance(g, bmesh.types.BMFace)]
        nv = [g for g in res["geom"] if isinstance(g, bmesh.types.BMVert)]
        bm.normal_update()
        th = cl.get("thick", 0.01)
        for v in nv:
            v.co += v.normal * th * K * (1 + 0.25 * noise.noise(v.co * 25))
            v[L["kind"]] = cl["kind"]
            for n in LAYERS_F:
                v[L[n]] = 0.0
        kill = []
        sd = cl.get("seed", 1.0)
        for f in nf:
            c = f.calc_center_median() / K
            if noise.noise(c * cl.get("hole_f", 6.0) + Vector((sd, sd * 2, sd * 3))) > cl["hole_t"]:
                kill.append(f)
            elif "cut_y" in cl and c.y < cl["cut_y"]:
                kill.append(f)
        bmesh.ops.delete(bm, geom=kill, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in nv if v.is_valid and not v.link_faces], context='VERTS')
    for cl in cfg.get("cloth", []):
        shell(cl)
    bm.normal_update()

    # ------------------------------------------------------------ hard-surface extras (game resolution)
    ex = bmesh.new()
    LE = _layers(ex)
    bvh = BVHTree.FromBMesh(bm)

    def snap(p):
        loc, nrm, idx, dist = bvh.find_nearest(Vector(p))
        return loc.copy(), nrm.copy()

    def tagv(verts, kind, **masks):
        for v in verts:
            v[LE["kind"]] = kind
            for k_, val in masks.items():
                v[LE[k_]] = val

    def sphere(c, r, kind, squash=(1, 1, 1), sub=1, frame=None, **m):
        res = bmesh.ops.create_icosphere(ex, subdivisions=sub, radius=1.0)
        F = frame or Matrix.Identity(3)
        for v in res["verts"]:
            d = v.co.copy()
            v.co = F @ Vector((d.x * r * squash[0], d.y * r * squash[1], d.z * r * squash[2])) + Vector(c)
        tagv(res["verts"], kind, **m)
        return res["verts"]

    def cone(base, dirv, ln, r0, kind, seg=6, r1=0.12):
        dirv = Vector(dirv).normalized()
        mm = Matrix.Translation(Vector(base) + dirv * ln / 2) @ dirv.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        res = bmesh.ops.create_cone(ex, cap_ends=True, segments=seg, radius1=r0, radius2=r0 * r1, depth=ln, matrix=mm)
        tagv(res["verts"], kind)
        return res["verts"]

    def cyl(a, b, r, kind, seg=8):
        a, b = Vector(a), Vector(b)
        return cone((a + b) / 2 - (b - a) / 2, b - a, (b - a).length, r, kind, seg=seg, r1=1.0)

    def frame_from(n, spin=0.0):
        t1 = n.cross(Vector((0, 0, 1)))
        if t1.length < 1e-3:
            t1 = n.cross(Vector((1, 0, 0)))
        t1.normalize()
        t2 = n.cross(t1).normalized()
        R = Matrix.Rotation(math.radians(spin), 3, n)
        return R @ t1, R @ t2

    # eyes: milky bloodshot eyeball with a glowing pupil, drooping upper lid and a lower lid inside each socket
    fwd = Vector((0, -1, 0))
    for key in ("sockL", "sockR"):
        c, n = snap(face_c[key])
        er = 0.0118 * hk
        ec = c - n * 0.0075 * hk
        sphere(ec, er, KIND_EYE, sub=2)
        sphere(ec + (n * 0.6 + fwd * 0.4).normalized() * er * 0.93, 0.0036 * hk, KIND_GLOW, squash=(1, 1, 0.6), sub=1,
               frame=Matrix((*frame_from((n * 0.6 + fwd * 0.4).normalized()), (n * 0.6 + fwd * 0.4).normalized())).transposed())
        lid = sphere(ec, er * 1.14, KIND_SKIN, sub=2, dk=0.3)
        droop = cfg.get("lid_droop", 0.1)
        kill = [v for v in lid if -0.55 * er < (v.co - ec).z < (0.05 + droop) * er * 1.14 or (v.co - ec).dot(n) < -0.2 * er]
        bmesh.ops.delete(ex, geom=kill, context='VERTS')

    # gums and teeth, built in head-local space; the lower set follows the opened jaw
    def map_new(verts, lower):
        for v in verts:
            q = Vector(v.co)
            v.co = HEADP(jrot(q) if lower else q)
    def sweep(pts, r, sq, kind, n=6, **m):
        rings = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            u = t.cross(Vector((0, 0, 1))).normalized(); w = t.cross(u).normalized()
            rings.append([ex.verts.new(p + (u * math.cos(a) + w * math.sin(a) * sq) * r) for a in
                          [math.tau * j / n for j in range(n)]])
        for i in range(len(rings) - 1):
            for j in range(n):
                ex.faces.new((rings[i][j], rings[i][(j + 1) % n], rings[i + 1][(j + 1) % n], rings[i + 1][j]))
        ex.faces.new(rings[0][::-1]); ex.faces.new(rings[-1])
        vs = [v for r_ in rings for v in r_]
        tagv(vs, kind, **m)
        return vs
    def tooth(base, axis, tang, ln, w, th, tip, seg):
        res = bmesh.ops.create_cone(ex, cap_ends=True, segments=seg, radius1=1.0, radius2=tip, depth=1.0)
        rad_ = axis.cross(tang).normalized()
        Mt = Matrix((tang * w, rad_ * th, axis * ln)).transposed()
        for v in res["verts"]:
            v.co = base + Mt @ (v.co + Vector((0, 0, 0.5)))
        tagv(res["verts"], KIND_TOOTH)
        return res["verts"]
    TYPES = [("inc", 0.0115, 0.0034, 0.0016, 0.55, 4), ("inc", 0.011, 0.0028, 0.0015, 0.55, 4), ("can", 0.0135, 0.0027, 0.0025, 0.15, 6),
             ("pm", 0.0095, 0.0031, 0.0029, 0.7, 6), ("pm", 0.009, 0.0033, 0.0031, 0.75, 6), ("mol", 0.0085, 0.0043, 0.0041, 0.85, 6)]
    ANG = [0.12, 0.36, 0.6, 0.84, 1.06, 1.27]
    for lower in (False, True):
        Rw, Rd, y0 = (0.0235, 0.03, -0.066) if not lower else (0.0215, 0.028, -0.063)
        zg = 0.006 if not lower else -0.012
        pts = []
        for i in range(-9, 10):
            a = 1.35 * i / 9
            pts.append(Vector((Rw * math.sin(a), y0 + Rd * (1 - math.cos(a)), zg)))
        gv = sweep(pts, 0.0048, 1.25, KIND_SKIN, n=6, gum=1.0)
        map_new(gv, lower)
        for s_ in (1, -1):
            for (tn_, ln, w, th, tip, seg), a in zip(TYPES, ANG):
                if rnd.random() < cfg.get("missing_teeth", 0.2):
                    continue
                aa = s_ * a
                base = Vector((Rw * math.sin(aa), y0 + Rd * (1 - math.cos(aa)), zg))
                tang = Vector((math.cos(aa), math.sin(aa) * Rd / Rw, 0)).normalized()
                axis = Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.15, 0.05), 1.0 if lower else -1.0)).normalized()
                ln_ = ln * (rnd.uniform(0.45, 0.7) if rnd.random() < 0.2 else rnd.uniform(0.9, 1.12))
                tv = tooth(base - axis * 0.002, axis, tang, ln_, w, th, tip, seg)
                map_new(tv, lower)
    # tongue lying in the floor of the mouth
    tg = sphere(Vector((0, -0.045, -0.017)), 1.0, KIND_SKIN, squash=(0.016, 0.024, 0.0065), sub=2, gum=1.0, dk=0.35)
    map_new(tg, True)
    # ears (torn / missing per cfg)
    for key, s in (("earholeL", 1), ("earholeR", -1)):
        torn = cfg.get("ears", (0.3, 0.3))[0 if s > 0 else 1]
        if torn >= 1.0:
            continue
        c, n = snap(face_c[key])
        up = Vector((0, 0, 1))
        t1 = (up - n * up.dot(n)).normalized()
        t2 = n.cross(t1)
        Fm = Matrix((t2, t1, n)).transposed()
        vs = sphere(c + n * 0.006 * hk + t1 * 0.008 * hk, 1.0, KIND_SKIN, squash=(0.016 * hk, 0.028 * hk, 0.005 * hk), sub=2, frame=Fm)
        kill = [v for v in vs if (v.co - c).dot(t1) > 0.0 and noise.noise(v.co * 90 + seedv) > 0.6 - torn]
        bmesh.ops.delete(ex, geom=kill, context='VERTS')
    # nails / claws
    for tip, dv, sc in fingertips:
        ln = cfg.get("claw_len", 0.02) * K * sc * (rnd.uniform(0.35, 0.6) if rnd.random() < 0.3 else rnd.uniform(0.85, 1.15))
        cone(tip - dv * 0.004 * K * sc, dv, ln, 0.0058 * K * sc, KIND_NAIL, seg=5, r1=0.15)
    for tip, dv, sc in toetips:
        cone(tip + Vector((0, 0.004, 0.003)) * K, (0, -1, -0.2), 0.008 * K * sc, 0.007 * K * sc, KIND_NAIL, seg=5, r1=0.5)
    # bone spurs
    for (p, dv, ln, r0) in cfg.get("spurs", []):
        c, n = snap(T(p))
        cone(c - Vector(dv).normalized() * 0.012 * K, dv, ln * K, r0 * K, KIND_BONE)
    # glowing nodules in the growths
    for c in nodule_pts:
        cc, n = snap(c)
        sphere(cc - n * 0.002 * K, rnd.uniform(0.006, 0.011) * K * cfg.get("nodule", 1.0), KIND_GLOW, sub=1)

    # conformed, bent, layered plates (scrap metal or chitin) with dents, rivets and rust edges
    def plate(p, w, h, thick, spin, kind, nu=7, nv=5, gap=0.004, dent=0.005, rivets=True):
        c, n = snap(T(p))
        t1, t2 = frame_from(n, spin)
        w, h, thick, gap, dent = w * K, h * K, thick * K, gap * K, dent * K
        top, bot = [], []
        for j in range(nv):
            rt, rb = [], []
            for i in range(nu):
                u = (i / (nu - 1) - 0.5) * w
                v_ = (j / (nv - 1) - 0.5) * h
                if kind == KIND_CHITIN:   # rounded scale outline
                    rr = math.hypot(i / (nu - 1) - 0.5, j / (nv - 1) - 0.5) * 2
                    u *= 1 - 0.18 * rr; v_ *= 1 - 0.18 * rr
                q = c + t1 * u + t2 * v_ + n * 0.05 * K
                loc, nrm, _, _ = bvh.find_nearest(q)
                dn = dent * (0.5 + 0.5 * noise.noise(Vector((u, v_, 0)) * 40 / K + c * 3))
                bulge = (thick * 0.8 if kind == KIND_CHITIN else 0.0) * (1 - (2 * i / (nu - 1) - 1) ** 2) * (1 - (2 * j / (nv - 1) - 1) ** 2)
                vt = ex.verts.new(loc + nrm * (gap + thick + bulge - dn))
                vb = ex.verts.new(loc + nrm * (gap - dn * 0.5))
                e = min(i, nu - 1 - i, j, nv - 1 - j) / max(1, (min(nu, nv) - 1) / 2)
                for vv in (vt, vb):
                    vv[LE["kind"]] = kind
                    vv[LE["edge"]] = e
                rt.append(vt); rb.append(vb)
            top.append(rt); bot.append(rb)
        fs_ = []
        for j in range(nv - 1):
            for i in range(nu - 1):
                fs_.append(ex.faces.new((top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i])))
                fs_.append(ex.faces.new((bot[j][i], bot[j + 1][i], bot[j + 1][i + 1], bot[j][i + 1])))
        ring = [(0, i) for i in range(nu)] + [(j, nu - 1) for j in range(1, nv)] + \
               [(nv - 1, i) for i in range(nu - 2, -1, -1)] + [(j, 0) for j in range(nv - 2, 0, -1)]
        for k_ in range(len(ring)):
            a, b = ring[k_], ring[(k_ + 1) % len(ring)]
            fs_.append(ex.faces.new((top[a[0]][a[1]], bot[a[0]][a[1]], bot[b[0]][b[1]], top[b[0]][b[1]])))
        bmesh.ops.recalc_face_normals(ex, faces=fs_)
        if rivets and kind == KIND_METAL:
            for (j, i) in ((0, 0), (0, nu - 1), (nv - 1, 0), (nv - 1, nu - 1), (0, nu // 2), (nv - 1, nu // 2)):
                jj = 1 if j == 0 else nv - 2
                ii = 1 if i == 0 else (nu - 2 if i == nu - 1 else i)
                pt = top[jj][ii].co
                nn = (top[jj][ii].co - bot[jj][ii].co).normalized()
                sphere(pt, 0.007 * K, KIND_METAL, squash=(1, 1, 0.55), sub=1,
                       frame=Matrix((*frame_from(nn), nn)).transposed())
        return c, n
    for pl in cfg.get("plates", []):
        plate(*pl)

    # straps around a bone (leather), optional buckle
    def strap(bone, t, width, thick, kind=KIND_LEATHER, seg=20, buckle=True):
        a, b = B[bone][0], B[bone][1]
        ax = (b - a).normalized()
        c = a + (b - a) * t
        t1, t2 = frame_from(ax)
        rings = []
        for k_ in range(seg):
            ang = math.tau * k_ / seg
            dv = t1 * math.cos(ang) + t2 * math.sin(ang)
            hit = bvh.ray_cast(c, dv)
            loc = hit[0] if hit[0] is not None else c + dv * 0.1 * K
            row = []
            for off, rr in ((-width / 2, 0.003), (width / 2, 0.003), (width / 2, 0.003 + thick), (-width / 2, 0.003 + thick)):
                vv = ex.verts.new(loc + dv * rr * K + ax * off * K)
                vv[LE["kind"]] = kind
                row.append(vv)
            rings.append(row)
        for k_ in range(seg):
            r0, r1 = rings[k_], rings[(k_ + 1) % seg]
            for q in range(4):
                ex.faces.new((r0[q], r1[q], r1[(q + 1) % 4], r0[(q + 1) % 4]))
        if buckle:
            dv = t1 * math.cos(0.6) + t2 * math.sin(0.6)
            loc = rings[3][2].co
            res = bmesh.ops.create_cube(ex, size=1.0)
            Fm = Matrix((*frame_from(dv), dv)).transposed()
            for v in res["verts"]:
                v.co = Fm @ Vector((v.co.x * width * 1.3 * K, v.co.y * width * 1.1 * K, v.co.z * 0.008 * K)) + loc
            tagv(res["verts"], KIND_METAL)
    for st_ in cfg.get("straps", []):
        strap(*st_)

    # chains: alternating torus links along a draped path over the body
    def chain(p0, p1, link=0.042, wire=0.0055, sag=0.0):
        a, _ = snap(T(p0)); b, _ = snap(T(p1))
        path = []
        nseg = 16
        for k_ in range(nseg + 1):
            q = a.lerp(b, k_ / nseg)
            loc, nrm = snap(q)
            path.append(loc + nrm * 0.022 * K - Vector((0, 0, sag * K * math.sin(math.pi * k_ / nseg))))
        # resample by arc length
        lens = [0.0]
        for k_ in range(1, len(path)):
            lens.append(lens[-1] + (path[k_] - path[k_ - 1]).length)
        step = link * K * 0.78
        s_ = 0.0
        idx = 0
        while s_ < lens[-1]:
            while idx < len(lens) - 2 and lens[idx + 1] < s_:
                idx += 1
            f = (s_ - lens[idx]) / max(lens[idx + 1] - lens[idx], 1e-6)
            c = path[idx].lerp(path[idx + 1], f)
            tdir = (path[idx + 1] - path[idx]).normalized()
            u = tdir.cross(Vector((0, 0, 1))).normalized() if abs(tdir.z) < 0.95 else tdir.cross(Vector((1, 0, 0))).normalized()
            if int(s_ / step) % 2:
                u = tdir.cross(u).normalized()
            wv = tdir.cross(u)
            Ra, Rb = link * K / 2, link * K * 0.32
            ringv = []
            for ia in range(10):
                al = math.tau * ia / 10
                rp = c + tdir * math.cos(al) * Ra + u * math.sin(al) * Rb
                rd = (tdir * math.cos(al) + u * math.sin(al)).normalized()
                ringv.append([ex.verts.new(rp + (rd * math.cos(be) + wv * math.sin(be)) * wire * K)
                              for be in (0, math.pi / 2, math.pi, 1.5 * math.pi)])
            for ia in range(10):
                r0, r1 = ringv[ia], ringv[(ia + 1) % 10]
                for q in range(4):
                    ex.faces.new((r0[q], r1[q], r1[(q + 1) % 4], r0[(q + 1) % 4]))
            tagv([v for r in ringv for v in r], KIND_METAL, edge=0.0)
            s_ += step
    for ch in cfg.get("chains", []):
        chain(*ch)

    # rebar: bent ribbed bars driven into the body
    for (p, d1, l1, d2, l2, r) in cfg.get("rebar", []):
        c, n = snap(T(p))
        d1 = Vector(d1).normalized(); d2 = Vector(d2).normalized()
        a = c - d1 * 0.06 * K
        b = a + d1 * l1 * K
        e = b + d2 * l2 * K
        vs = cyl(a, b, r * K, KIND_METAL) + cyl(b, e, r * K, KIND_METAL)
        sphere(b, r * K * 1.05, KIND_METAL, sub=1)
        for seg_a, seg_b in ((a, b), (b, e)):
            ln = (seg_b - seg_a).length
            for k_ in range(int(ln / (0.035 * K))):
                q = seg_a + (seg_b - seg_a) * ((k_ + 0.5) / max(1, int(ln / (0.035 * K))))
                dd = (seg_b - seg_a).normalized()
                cyl(q - dd * r * K * 0.4, q + dd * r * K * 0.4, r * K * 1.3, KIND_METAL, seg=8)

    # boot soles (thick, cracked rubber) under labelled foot verts
    if cfg.get("boots"):
        for (x0, x1, y0, y1, z0) in foot_bounds:
            zs = [z0]
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            w_, l_ = x1 - x0 + 0.012 * K, y1 - y0 + 0.012 * K
            res = bmesh.ops.create_cube(ex, size=1.0)
            for v in res["verts"]:
                v.co = Vector((v.co.x * w_ + cx, v.co.y * l_ + cy, v.co.z * 0.03 * K + min(zs) + 0.004 * K))
            tagv(res["verts"], KIND_RUBBER)
            rb = bmesh.ops.bevel(ex, geom=list({e for v in res["verts"] for e in v.link_edges}), offset=0.008 * K, segments=2,
                                 affect='EDGES', clamp_overlap=True)
            tagv(rb["verts"], KIND_RUBBER)
            for k_ in range(0):   # tread lugs (off: read as a separate slab)
                yy = cy - l_ / 2 + l_ * (k_ + 0.5) / 5
                r2 = bmesh.ops.create_cube(ex, size=1.0)
                for v in r2["verts"]:
                    v.co = Vector((v.co.x * w_ * 0.85 + cx, v.co.y * 0.018 * K + yy, v.co.z * 0.012 * K + min(zs) - 0.03 * K))
                tagv(r2["verts"], KIND_RUBBER)
    ex.normal_update()

    # ------------------------------------------------------------ colour / material per vertex
    C = cfg["colors"]
    SW = None
    if cfg.get("scalp_wound"):
        SW = (HEADP(cfg["scalp_wound"][0]), cfg["scalp_wound"][1] * hk)
    def colorize(bmx, Lx, detail):
        cl_ = bmx.verts.layers.float_color
        LC = cl_.get("BL_Col") or cl_.new("BL_Col")
        LM = cl_.get("BL_Mat") or cl_.new("BL_Mat")
        LEm = cl_.get("BL_Emit") or cl_.new("BL_Emit")
        for v in bmx.verts:
            p = v.co / K
            k = v[Lx["kind"]]
            metal, smooth, emi = 0.0, 0.3, Vector((0, 0, 0))
            if k == KIND_SKIN:
                SB = cfg.get("skin_bright", 1.3)
                col = lerp(Vector(C["skin_a"]) * SB, Vector(C["skin_b"]) * SB, sstep(-0.35, 0.55, noise.noise(p * 5 + seedv)))
                col = lerp(col, C["bruise"], 0.75 * sstep(0.2, 0.7, noise.noise(p * 2.3 + seedv * 2)))
                col = lerp(col, C.get("bruise2", (0.2, 0.17, 0.06)), 0.4 * sstep(0.3, 0.8, noise.noise(p * 3.1 + seedv * 7)))
                vein = 1 - sstep(0.0, 0.025, abs(noise.noise(p * 9 + seedv * 3)))
                vein2 = 1 - sstep(0.0, 0.02, abs(noise.noise(p * 21 + seedv * 6)))
                col = lerp(col, C.get("vein", (0.06, 0.04, 0.08)), 0.6 * vein + 0.3 * vein2)
                col = lerp(col, C.get("dirt", (0.06, 0.05, 0.035)), 0.5 * sstep(0.3, 0.02, p.z))
                n = noise.noise(p * cfg.get("wound_f", 3.2) + seedv * 4)
                wt = cfg.get("wound_t", 0.35)
                wm = sstep(wt, wt + 0.12, n) * (0 if p.z < 0.12 else 1)
                rim = sstep(wt - 0.1, wt, n) - wm
                head_ = v[Lx["hd"]] > 0.5
                bone_ = 0.0
                if head_:
                    wm, rim = 0.0, 0.0
                    if SW is not None:
                        dsw = (v.co - SW[0]).length + 0.25 * SW[1] * noise.noise(v.co * 160 / K + seedv)
                        wm = sstep(SW[1], SW[1] * 0.65, dsw)
                        rim = sstep(SW[1] * 1.35, SW[1], dsw) - wm
                        bone_ = sstep(SW[1] * 0.55, SW[1] * 0.25, dsw)
                col = lerp(col, (0.07, 0.025, 0.02), 0.75 * rim)
                raw = lerp((0.08, 0.012, 0.012), C["flesh"], sstep(-0.5, 0.3, noise.noise(p * 14 + seedv)))
                raw = lerp(raw, (0.45, 0.36, 0.25), 0.55 * sstep(0.45, 0.65, noise.noise(p * 26)))   # tendon / bone streaks
                col = lerp(col, raw, wm)
                col = lerp(col, lerp((0.55, 0.5, 0.38), (0.3, 0.24, 0.16), sstep(-0.2, 0.6, noise.noise(p * 80))), bone_)
                smooth = 0.3 + (0.15 if head_ else 0.5) * wm
                gm = v[Lx["gm"]]
                if gm > 0.05:
                    fung = lerp(C["flesh"], C["fungus"], sstep(-0.3, 0.5, noise.noise(p * 14 + seedv)))
                    fung = lerp(fung, Vector(fung) * 0.35, sstep(0.3, 0.6, abs(noise.noise(p * 40))))
                    col = lerp(col, fung, sstep(0.05, 0.55, gm))
                    smooth = max(smooth, 0.6 * gm)
                    spot = sstep(0.55, 0.75, noise.noise(p * 30 + seedv)) * sstep(0.4, 0.9, gm)
                    emi = Vector(C["glow"]) * spot * 0.7
                col = lerp(col, (0.3, 0.07, 0.07), 0.8 * sstep(0.1, 0.6, v[Lx["gum"]]))
                col = lerp(col, (0.015, 0.006, 0.006), sstep(0.15, 0.75, v[Lx["dk"]]))
            elif k in (KIND_CLOTH, KIND_CLOTH2, KIND_LEATHER):
                base = {KIND_CLOTH: C["cloth"], KIND_CLOTH2: C.get("cloth2", C["cloth"]), KIND_LEATHER: C.get("leather", (0.09, 0.06, 0.04))}[k]
                col = lerp(base, Vector(base) * 0.5, sstep(-0.3, 0.6, noise.noise(p * 6 + seedv)))
                if detail:
                    weave = 0.9 + 0.1 * noise.noise(p * 400)
                    col = Vector(col) * weave
                col = lerp(col, (0.12, 0.02, 0.02), 0.65 * sstep(0.45, 0.7, noise.noise(p * 3.5 + seedv * 5)))
                col = lerp(col, C.get("dirt", (0.06, 0.05, 0.035)), 0.45 * sstep(0.6, 0.05, p.z))
                smooth = 0.1 if k != KIND_LEATHER else 0.35
            elif k == KIND_EYE:
                col = lerp((0.5, 0.47, 0.36), (0.42, 0.08, 0.06), 0.7 * (1 - sstep(0.0, 0.05, abs(noise.noise(p * 300 + seedv)))))
                smooth = 0.8
            elif k in (KIND_BONE, KIND_TOOTH, KIND_NAIL):
                b0 = {KIND_BONE: C.get("bone", (0.5, 0.44, 0.3)), KIND_TOOTH: (0.5, 0.42, 0.24), KIND_NAIL: (0.3, 0.26, 0.17)}[k]
                col = lerp(b0, (0.12, 0.08, 0.04), sstep(-0.2, 0.7, noise.noise(p * 60)))
                smooth = 0.5
            elif k == KIND_GLOW:
                col = Vector(C["glow"]) * 0.8
                emi = Vector(C["glow"])
                smooth = 0.7
            elif k == KIND_METAL:
                rust = max(sstep(-0.3, 0.5, noise.noise(p * 9 + seedv)), 1 - sstep(0.0, 0.45, v[Lx["edge"]]))
                col = lerp(C.get("metal", (0.3, 0.31, 0.33)), C.get("rust", (0.26, 0.1, 0.04)), rust)
                col = lerp(col, (0.03, 0.025, 0.02), 0.5 * sstep(0.5, 0.8, noise.noise(p * 30)))   # grime spots
                metal = 0.9 * (1 - rust * 0.85)
                smooth = 0.55 - 0.4 * rust
            elif k == KIND_CHITIN:
                col = lerp(Vector(C["fungus"]) * 0.5, Vector(C.get("bone", (0.5, 0.44, 0.3))) * 0.6, sstep(-0.4, 0.6, noise.noise(p * 7 + seedv)))
                col = lerp(col, Vector(col) * 0.25, sstep(0.25, 0.6, abs(noise.noise(p * 16))))
                col = lerp(col, (0.05, 0.03, 0.025), 0.6 * (1 - sstep(0.0, 0.5, v[Lx["edge"]])))
                smooth = 0.55
            elif k == KIND_RUBBER:
                col = lerp((0.035, 0.033, 0.03), (0.07, 0.06, 0.05), sstep(-0.3, 0.6, noise.noise(p * 12)))
                smooth = 0.2
            else:
                col = Vector((0.5, 0.0, 0.5))
            # blood drips running down from wounds (skin + cloth)
            if detail and k in (KIND_SKIN, KIND_CLOTH, KIND_CLOTH2) and v[Lx["hd"]] < 0.5:
                drip = 0.0
                for j in range(1, 5):
                    q = p + Vector((0, 0, 0.03 * j))
                    wq = sstep(cfg.get("wound_t", 0.35), cfg.get("wound_t", 0.35) + 0.12, noise.noise(q * cfg.get("wound_f", 3.2) + seedv * 4))
                    stripe = 1 - sstep(0.0, 0.3, abs(noise.noise(Vector((q.x * 70, q.y * 70, 0.5)))))
                    drip = max(drip, wq * stripe * (1 - j / 5))
                col = lerp(col, (0.11, 0.008, 0.008), 0.85 * drip)
            v[LC] = (col.x, col.y, col.z, 1.0)
            v[LM] = (metal, smooth, 0.0, 1.0)
            v[LEm] = (min(emi.x, 1), min(emi.y, 1), min(emi.z, 1), 1.0)

    # ------------------------------------------------------------ MID -> HIGH (fine displacement) and LOW (decimated)
    def mesh_from(bmx, name):
        me = bpy.data.meshes.new(name)
        bmx.to_mesh(me)
        return me
    ex_me = mesh_from(ex, NAME + "_extras")
    mid_me = mesh_from(bm, NAME + "_mid")
    # HIGH: displace skin / cloth along normals with wrinkle, pore and vein detail
    hb_ = bm.copy()
    Lh = _layers(hb_)
    if cfg.get("high_cuts", 2):
        bmesh.ops.subdivide_edges(hb_, edges=hb_.edges[:], cuts=cfg.get("high_cuts", 2), use_grid_fill=True)
    hb_.normal_update()
    for v in hb_.verts:
        k = v[Lh["kind"]]
        p = v.co / K
        if k == KIND_SKIN:
            wr_ = (1 - abs(noise.noise(p * 38 + seedv))) ** 5
            pores = noise.noise(p * 260)
            vein = 1 - sstep(0.0, 0.025, abs(noise.noise(p * 9 + seedv * 3)))
            wv = wound_val(p) * (0 if p.z < 0.12 else 1)
            if v[Lh["hd"]] > 0.5:
                wv = 0.0
                fm = 0.0
                for fk, fr in (("sockL", 0.04), ("sockR", 0.04), ("nose", 0.03), ("philtrum", 0.045), ("browL", 0.03), ("browR", 0.03)):
                    fm = max(fm, sstep(fr * hk, 0.0, (v.co - face_c[fk]).length))
                crack = 1 - sstep(0.0, 0.035, abs(noise.noise(p * 55 + seedv * 2)))
                fold = (1 - abs(noise.noise(Vector((p.x * 140, p.y * 140, p.z * 40)) + seedv))) ** 6
                d0 = fm * (0.0016 * fold - 0.0012 * crack)
                if SW is not None:
                    d0 -= 0.004 * sstep(SW[1], SW[1] * 0.6, (v.co - SW[0]).length)
                v.co += v.normal * d0 * K
            d = 0.0011 * wr_ + 0.00035 * pores + 0.0009 * vein - 0.0035 * wv \
                + 0.0012 * wv * max(0.0, math.sin(p.z * 420)) + 0.0025 * v[Lh["gm"]] * noise.noise(p * 70)
            v.co += v.normal * d * K
        elif k in (KIND_CLOTH, KIND_CLOTH2, KIND_LEATHER):
            fold = noise.noise(Vector((p.x * 30, p.y * 30, p.z * 9)) + seedv)
            v.co += v.normal * (0.0018 * fold + 0.0003 * noise.noise(p * 500)) * K
    colorize(hb_, Lh, True)
    ex_c = ex.copy(); Lc = _layers(ex_c); colorize(ex_c, Lc, True)
    hi_me = bpy.data.meshes.new(NAME + "_HIGH")
    ex_c.to_mesh(ex_me)
    hb_.from_mesh(ex_me)
    hb_.to_mesh(hi_me)
    hb_.free(); ex_c.free()
    high = bpy.data.objects.new(NAME + "_HIGH", hi_me)
    coll.objects.link(high)
    for p in hi_me.polygons:
        p.use_smooth = True
    # LOW: quadric decimation of the organic mid to budget, then add the extras
    ext_tris = sum(len(f.verts) - 2 for f in ex.faces)
    head_budget = cfg.get("head_budget", 5500)
    lb = bmesh.new()
    for part, tgt in (("head", head_budget), ("body", cfg.get("budget", 17000) - ext_tris - head_budget)):
        pb = bm.copy(); Lp = _layers(pb)
        bmesh.ops.delete(pb, geom=[v for v in pb.verts if (v[Lp["hd"]] > 0.5) != (part == "head")], context='VERTS')
        tri_ = sum(len(f.verts) - 2 for f in pb.faces)
        pme = mesh_from(pb, NAME + "_" + part); pb.free()
        lo_tmp = bpy.data.objects.new(NAME + "_lotmp", pme)
        coll.objects.link(lo_tmp)
        dec = lo_tmp.modifiers.new("Dec", 'DECIMATE')
        dec.ratio = max(0.02, min(1.0, tgt / max(tri_, 1)))
        dec.use_collapse_triangulate = True
        dg = bpy.context.evaluated_depsgraph_get()
        lo_me = bpy.data.meshes.new_from_object(lo_tmp.evaluated_get(dg))
        bpy.data.objects.remove(lo_tmp, do_unlink=True)
        bpy.data.meshes.remove(pme)
        lb.from_mesh(lo_me)
        bpy.data.meshes.remove(lo_me)
    lb.from_mesh(ex_me)
    bm.free(); ex.free()
    body = finish(NAME, lb, [mat("M_" + NAME, (0.5, 0.5, 0.5), 0.0, 0.6)], coll, smooth_angle=75, weighted=False)
    for p in body.data.polygons:
        p.material_index = 0
    for n_ in list(body.data.attributes.keys()):
        if n_ in ("BL_Col", "BL_Mat", "BL_Emit"):
            body.data.attributes.remove(body.data.attributes[n_])
    hi_tris = sum(len(p.vertices) - 2 for p in hi_me.polygons)
    # remember a nose-tip and a back-of-skull vertex to aim the face cameras after the hunch is baked
    _vs = body.data.vertices
    _co = np.array([tuple(v.co) for v in _vs])
    face_i = int(np.argmin(np.linalg.norm(_co - np.array(HEADP((0, -0.085, 0.04))), axis=1)))
    back_i = int(np.argmin(np.linalg.norm(_co - np.array(HEADP((0, 0.07, 0.08))), axis=1)))
    head_tris_low = None

    # ------------------------------------------------------------ UV + bakes (HIGH -> LOW)
    vl = bpy.context.view_layer
    for o in vl.objects:
        o.select_set(False)
    body.select_set(True); vl.objects.active = body
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0.003)
    bpy.ops.object.mode_set(mode='OBJECT')
    TEX = ART + "/Characters/Textures"
    os.makedirs(TEX, exist_ok=True)
    RES = cfg.get("tex", 2048)
    scene = bpy.context.scene
    prev_engine = scene.render.engine
    scene.render.engine = 'CYCLES'
    try:
        scene.cycles.device = 'CPU'
    except Exception:
        pass
    if scene.world:
        scene.world.light_settings.distance = 0.12 * K
    lowmat = bpy.data.materials.get("BL_BakeLow") or bpy.data.materials.new("BL_BakeLow")
    lowmat.use_nodes = True
    lnt = lowmat.node_tree; lnt.nodes.clear()
    ltex = lnt.nodes.new("ShaderNodeTexImage")
    lnt.nodes.new("ShaderNodeOutputMaterial")
    body.data.materials.clear(); body.data.materials.append(lowmat)
    himat = bpy.data.materials.get("BL_BakeHigh") or bpy.data.materials.new("BL_BakeHigh")
    himat.use_nodes = True
    hnt = himat.node_tree; hnt.nodes.clear()
    hat = hnt.nodes.new("ShaderNodeAttribute"); hat.attribute_type = 'GEOMETRY'
    hem_ = hnt.nodes.new("ShaderNodeEmission")
    hout = hnt.nodes.new("ShaderNodeOutputMaterial")
    hnt.links.new(hat.outputs["Color"], hem_.inputs["Color"]); hnt.links.new(hem_.outputs[0], hout.inputs[0])
    high.data.materials.clear(); high.data.materials.append(himat)
    for o in vl.objects:
        o.select_set(False)
    high.select_set(True); body.select_set(True); vl.objects.active = body
    cage, maxd = 0.012 * K, 0.035 * K
    imgs = {}
    def bake(key, btype, data, attr=None, samples=1):
        img = bpy.data.images.get(NAME + "_" + key)
        if img is not None:
            bpy.data.images.remove(img)
        img = bpy.data.images.new(NAME + "_" + key, RES, RES, alpha=False, is_data=data)
        img.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
        ltex.image = img
        lnt.nodes.active = ltex
        if attr:
            hat.attribute_name = attr
        scene.cycles.samples = samples
        kw = dict(type=btype, use_selected_to_active=True, cage_extrusion=cage, max_ray_distance=maxd, margin=8, use_clear=True)
        if btype == 'NORMAL':
            kw["normal_space"] = 'TANGENT'
        bpy.ops.object.bake(**kw)
        imgs[key] = img
        return img
    bake("Col", 'EMIT', False, "BL_Col")
    bake("Mat", 'EMIT', True, "BL_Mat")
    bake("Emit", 'EMIT', False, "BL_Emit")
    bake("Normal", 'NORMAL', True)
    bake("AO", 'AO', True, samples=cfg.get("ao_samples", 24))
    scene.render.engine = prev_engine

    def px(img):
        a = np.empty(RES * RES * 4, dtype=np.float32)
        img.pixels.foreach_get(a)
        return a.reshape(RES * RES, 4)
    col, mt, ao = px(imgs["Col"]), px(imgs["Mat"]), px(imgs["AO"])
    aov = ao[:, 0:1]
    col[:, :3] *= (0.7 + 0.3 * aov)              # dirt / occlusion in the crevices
    imgs["Col"].pixels.foreach_set(col.ravel())
    mask = np.zeros_like(mt)
    mask[:, 0] = mt[:, 0]; mask[:, 1] = ao[:, 0]; mask[:, 2] = 0.0; mask[:, 3] = mt[:, 1]
    mi = bpy.data.images.get(NAME + "_MaskMap")
    if mi is not None:
        bpy.data.images.remove(mi)
    mi = bpy.data.images.new(NAME + "_MaskMap", RES, RES, alpha=True, is_data=True)
    mi.colorspace_settings.name = 'Non-Color'; mi.alpha_mode = 'CHANNEL_PACKED'
    mi.pixels.foreach_set(mask.ravel())
    tn = NAME[3:]
    paths = {}
    for key, img in (("BaseColor", imgs["Col"]), ("MaskMap", mi), ("Emission", imgs["Emit"]), ("Normal", imgs["Normal"])):
        pth = TEX + "/T_" + tn + "_" + key + ".png"
        img.filepath_raw = pth; img.file_format = 'PNG'; img.save()
        paths[key] = pth
    bpy.data.objects.remove(high, do_unlink=True)
    bpy.data.meshes.remove(hi_me)
    bpy.data.meshes.remove(ex_me)
    bpy.data.meshes.remove(mid_me)

    # final material
    fm = bpy.data.materials.get("M_" + NAME) or bpy.data.materials.new("M_" + NAME)
    fm.use_nodes = True
    nt = fm.node_tree; nt.nodes.clear()
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    tb = nt.nodes.new("ShaderNodeTexImage"); tb.image = imgs["Col"]
    te = nt.nodes.new("ShaderNodeTexImage"); te.image = imgs["Emit"]
    tm = nt.nodes.new("ShaderNodeTexImage"); tm.image = mi
    tnm = nt.nodes.new("ShaderNodeTexImage"); tnm.image = imgs["Normal"]
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(tb.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tm.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], bsdf.inputs["Metallic"])
    nt.links.new(tm.outputs["Alpha"], inv.inputs[1])
    nt.links.new(inv.outputs[0], bsdf.inputs["Roughness"])
    nt.links.new(te.outputs["Color"], bsdf.inputs["Emission Color"])
    nt.links.new(tnm.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs[0], bsdf.inputs["Normal"])
    bsdf.inputs["Emission Strength"].default_value = cfg.get("emit_strength", 5.0)
    body.data.materials.clear(); body.data.materials.append(fm)

    # ------------------------------------------------------------ armature + weights (numpy) on LOW
    arm_data = bpy.data.armatures.new(NAME + "_Rig")
    rig = bpy.data.objects.new(NAME + "_Rig", arm_data)
    coll.objects.link(rig)
    for o in vl.objects:
        o.select_set(False)
    rig.select_set(True); vl.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for n, (h, t, p) in B.items():
        b = arm_data.edit_bones.new(n); b.head, b.tail, b.roll = h, t, 0.0; eb[n] = b
    for n, (h, t, p) in B.items():
        if p:
            eb[n].parent = eb[p]
            eb[n].use_connect = (B[p][1] - h).length < 1e-4
    bpy.ops.object.mode_set(mode='OBJECT')
    groups = {n: body.vertex_groups.new(name=n) for n in BN}
    Pl = np.array([tuple(v.co) for v in body.data.vertices])
    D = bone_dist_matrix(Pl)
    # everything inside the skull region (face, jaw, teeth, eyes, ears) is rigid to the Head bone
    hc = np.array(Hc)
    dist_h = np.linalg.norm(Pl - hc, axis=1)
    inskull = (dist_h < 0.15 * hk) & ((Pl[:, 2] > hc[2] - 0.085 * hk) |
                                      ((Pl[:, 2] > hc[2] - 0.15 * hk) & (Pl[:, 1] < hc[1] + 0.005 * hk)))
    D[inskull, BN.index("Head")] = 0.0
    order = np.argsort(D, axis=1)[:, :3]
    for vi in range(len(Pl)):
        ds = D[vi, order[vi]]
        ws = 1.0 / np.maximum(ds, 0.008 * K) ** 3
        ws /= ws.sum()
        for j, w in zip(order[vi], ws):
            if w > 0.02:
                groups[BN[j]].add([vi], float(w), 'REPLACE')
    mod = body.modifiers.new("Armature", 'ARMATURE'); mod.object = rig
    body.parent = rig

    def set_pose(pose):
        for pb in rig.pose.bones:
            pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
        for n, (x, y, z) in pose.items():
            pb = rig.pose.bones[n]
            rest = pb.bone.matrix_local.to_3x3()
            W3 = (Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y')
                  @ Matrix.Rotation(math.radians(x), 3, 'X'))
            pb.rotation_quaternion = (rest.inverted() @ W3 @ rest).to_quaternion()
        bpy.context.view_layer.update()

    set_pose(cfg["hunch"])
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg)
    em = ev.to_mesh()
    cos = [0.0] * (len(em.vertices) * 3)
    em.vertices.foreach_get("co", cos)
    ev.to_mesh_clear()
    body.data.vertices.foreach_set("co", cos)
    body.data.update()
    for o in vl.objects:
        o.select_set(False)
    rig.select_set(True); vl.objects.active = rig
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    zmin = min(v.co.z for v in body.data.vertices)
    body.data.transform(Matrix.Translation((0, 0, -zmin)))
    bpy.ops.object.mode_set(mode='EDIT')
    for b in arm_data.edit_bones:
        b.head.z -= zmin; b.tail.z -= zmin
    bpy.ops.object.mode_set(mode='OBJECT')
    set_pose({})

    # ------------------------------------------------------------ renders
    out_r = {}
    st = Stage(NAME, coll, [body])
    out_r["beauty"] = st.shoot(LOG_BLENDER + "/" + NAME + SUF + ".png", yaw_deg=-28, pitch_deg=6, zoom=0.92)
    fv_ = body.data.vertices[face_i].co.copy(); bv_ = body.data.vertices[back_i].co.copy()
    fdir = (fv_ - bv_).normalized()
    ftgt = fv_.lerp(bv_, 0.35) + Vector((0, 0, -0.012 * hk))
    yaw0 = math.degrees(math.atan2(fdir.x, -fdir.y))
    pit0 = max(-10.0, min(25.0, math.degrees(math.asin(max(-1, min(1, fdir.z)))) + 4))
    for tag, dy, dp in (("front", 0, 0), ("34", -38, 0), ("profile", -90, cfg.get("profile_pitch", 0))):
        out_r["face_" + tag] = st.shoot(LOG_BLENDER + "/" + NAME + SUF + "_face_" + tag + ".png", yaw_deg=yaw0 + dy,
                                        pitch_deg=pit0 + dp, res=(960, 720), dist=0.52 * hk * (1.25 if dp else 1.0), target=ftgt)
    if not cfg.get("v4_only_face", True):
        out_r["turntable"] = st.turntable(LOG_BLENDER + "/" + NAME + SUF + "_turntable.png", views=(-28, 62, 152, 242), pitch=6, zoom=0.95)
    hand = rig.data.bones["RightHand"]
    foot = rig.data.bones["LeftFoot"]
    hsc = max(cfg.get("hand_s", (1.0, 1.0)))
    t_hand = st.shoot(LOG_BLENDER + "/" + NAME + "_hand_tmp.png", yaw_deg=-70, pitch_deg=5, res=(960, 720),
                      dist=0.42 * K * hsc, target=hand.head_local.lerp(hand.tail_local, 0.6))
    foot2 = rig.data.bones["RightFoot"]
    fmid = (foot.head_local.lerp(foot.tail_local, 0.6) + foot2.head_local.lerp(foot2.tail_local, 0.6)) / 2
    t_foot = st.shoot(LOG_BLENDER + "/" + NAME + "_foot_tmp.png", yaw_deg=-25, pitch_deg=20, res=(960, 720),
                      dist=0.85 * K * cfg.get("foot_s", 1.0), target=fmid + Vector((0, 0, -0.02 * K)))
    if not cfg.get("v4_only_face", True):
        out_r["hands_feet"] = stitch([t_hand, t_foot], LOG_BLENDER + "/" + NAME + SUF + "_handsfeet.png", cols=2)
        set_pose(cfg["attack"])
        out_r["posed"] = st.shoot(LOG_BLENDER + "/" + NAME + SUF + "_posed.png", yaw_deg=-55, pitch_deg=6, zoom=0.95)
        set_pose({})
    for p_ in (t_hand, t_foot):
        os.remove(p_)
    st.cleanup()

    # ------------------------------------------------------------ export
    path = ART + "/Characters/" + NAME + ".fbx"
    for o in vl.objects:
        o.select_set(False)
    rig.select_set(True); body.select_set(True); vl.objects.active = rig
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH'},
        apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
        axis_forward='-Z', axis_up='Y', bake_space_transform=False,
        mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False,
        primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL',
        use_armature_deform_only=True, bake_anim=False, use_tspace=True, path_mode='RELATIVE')
    return {"mesh": NAME, "tris": tris(body), "high_tris": hi_tris, "extras_tris": ext_tris, "bones": len(B),
            "height_m": round(body.dimensions.z, 3), "fbx": rel(path),
            "textures": [rel(p) for p in paths.values()], "renders": {k: rel(v) for k, v in out_r.items()}}
