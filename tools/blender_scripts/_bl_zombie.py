# md: shared zombie generator (loaded after _bl_common.py by chr_zombie_*.py). Not run on its own.
# Pipeline: skin-modifier body (upright) -> procedural sculpt (face, ribs, spine, blended growths) -> torn cloth shells
# -> teeth / eyes / claws / spurs / plates -> per-vertex colour, mask and emission -> Humanoid rig (21 bones)
# -> smooth nearest-bone weights -> hunched pose baked into the rest pose -> UV + Cycles bake to textures
# (BaseColor, HDRP MaskMap, Emission) -> renders -> FBX. Faces Blender -Y (Unity +Z).
import mathutils.noise as noise
from mathutils.kdtree import KDTree

KIND_SKIN, KIND_CLOTH, KIND_CLOTH2, KIND_BONE, KIND_GLOW, KIND_METAL, KIND_CHITIN = range(7)


def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return Vector(a).lerp(Vector(b), max(0.0, min(1.0, t)))


def build_zombie(cfg):
    NAME = cfg["name"]
    coll = begin("BL_" + NAME)
    random.seed(cfg.get("seed", 1))
    K, W, A, HS = cfg.get("K", 1.0), cfg.get("W", 1.0), cfg.get("A", 1.0), cfg.get("HS", 1.0)
    TR, AR, LR = cfg.get("torso_r", 1.0), cfg.get("arm_r", (1.0, 1.0)), cfg.get("leg_r", 1.0)
    HEAD0 = Vector((0, 0, 1.6))
    NECK_DROP = cfg.get("neck_drop", 0.0)

    def T(p):
        return Vector((p[0] * W, p[1], p[2])) * K

    def ARM(s, p):  # arm joint relative to the shoulder, scaled by arm length
        sh = Vector((s * 0.17, 0.03, 1.45))
        return T(sh) + (Vector(p) - sh) * A * K     # body width W moves the shoulder, not the arm length

    def HEADP(p):   # head-local point (relative to head base)
        return T(HEAD0) + Vector((0, 0, -NECK_DROP)) + Vector(p) * HS * K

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

    # ------------------------------------------------------------ skin-modifier body
    pts, rad, edges = [], [], []
    def P(co, r, m=1.0):
        r = r if isinstance(r, tuple) else (r, r)
        pts.append(Vector(co)); rad.append((r[0] * m * K, r[1] * m * K)); return len(pts) - 1
    tr = TR
    pel = P(T((0, 0.0, 0.94)), (0.15, 0.11), tr)
    bel = P(T((0, -0.02, 1.1)), cfg.get("belly_r", (0.15, 0.13)), tr)
    che = P(T((0, 0.01, 1.3)), (0.16, 0.105), tr)
    upc = P(T((0, 0.025, 1.44)), (0.11, 0.085), tr * cfg.get("upc_r", 1.0))
    nek = P(T((0, 0.02, 1.53)) + Vector((0, 0, -NECK_DROP * 0.5)), 0.05, cfg.get("neck_r", 1.0))
    hb = P(HEADP((0, 0, 0)), (0.07 * HS, 0.08 * HS))
    hm = P(HEADP((0, -0.01, 0.09)), (0.085 * HS, 0.1 * HS))
    ht = P(HEADP((0, 0.005, 0.17)), (0.06 * HS, 0.07 * HS))
    jaw = P(HEADP(cfg.get("jaw", (0, -0.07, -0.015))), (0.045 * HS, 0.035 * HS))
    edges += [(pel, bel), (bel, che), (che, upc), (upc, nek), (nek, hb), (hb, hm), (hm, ht), (hb, jaw)]
    for s in (1, -1):
        ar = AR[0] if s > 0 else AR[1]
        sh = P(ARM(s, (s * 0.17, 0.03, 1.45)), 0.055, max(ar, tr * 0.8))
        el = P(ARM(s, (s * 0.416, 0.03, 1.224)), 0.036, ar)
        fa = P(ARM(s, (s * 0.52, 0.02, 1.12)), 0.042, ar * cfg.get("forearm", 1.0))
        wr = P(ARM(s, (s * 0.628, 0.0, 1.012)), 0.028, ar)
        ha = P(ARM(s, (s * 0.69, -0.01, 0.95)), (0.045, 0.02), ar)
        fi = P(ARM(s, (s * 0.77, -0.02, 0.87)), (0.03, 0.012), ar)
        hp = P(T((s * 0.1, 0.0, 0.9)), 0.08, LR)
        th = P(T((s * 0.105, -0.005, 0.72)), 0.062, LR)
        kn = P(T((s * 0.11, -0.01, 0.52)), 0.045, LR)
        ca = P(T((s * 0.115, 0.01, 0.32)), 0.045, LR)
        an = P(T((s * 0.12, 0.02, 0.1)), 0.035, LR)
        to = P(T((s * 0.12, -0.15, 0.035)), (0.042, 0.03), LR)
        edges += [(upc, sh), (sh, el), (el, fa), (fa, wr), (wr, ha), (ha, fi),
                  (pel, hp), (hp, th), (th, kn), (kn, ca), (ca, an), (an, to)]
    sk_me = bpy.data.meshes.new(NAME + "_skel")
    sk_me.from_pydata([tuple(p) for p in pts], edges, [])
    sk = bpy.data.objects.new(NAME + "_skel", sk_me)
    coll.objects.link(sk)
    skm = sk.modifiers.new("Skin", 'SKIN')
    skm.branch_smoothing = 0.7
    for i, r in enumerate(rad):
        sk_me.skin_vertices[0].data[i].radius = r
    sk_me.skin_vertices[0].data[pel].use_root = True
    sub = sk.modifiers.new("Sub", 'SUBSURF')
    sub.levels = sub.render_levels = cfg.get("subd", 2)
    if cfg.get("decimate"):
        dec = sk.modifiers.new("Dec", 'DECIMATE')
        dec.ratio = cfg["decimate"]
    dg = bpy.context.evaluated_depsgraph_get()
    body_me = bpy.data.meshes.new_from_object(sk.evaluated_get(dg))
    bpy.data.objects.remove(sk, do_unlink=True)
    bpy.data.meshes.remove(sk_me)

    bm = bmesh.new()
    bm.from_mesh(body_me)
    bpy.data.meshes.remove(body_me)
    L_KIND = bm.verts.layers.int.new("kind")
    L_GM = bm.verts.layers.float.new("gm")      # growth / fungus mask
    L_DK = bm.verts.layers.float.new("dk")      # dark cavity mask (sockets, mouth, nose)
    L_GL = bm.verts.layers.float.new("gl")      # glow mask
    L_COL = bm.verts.layers.float_color.new("BL_Col")
    L_MAT = bm.verts.layers.float_color.new("BL_Mat")
    L_EMI = bm.verts.layers.float_color.new("BL_Emit")
    bm.verts.ensure_lookup_table()
    bm.normal_update()
    base_verts = list(bm.verts)
    kd = KDTree(len(base_verts))
    for i, v in enumerate(base_verts):
        kd.insert(v.co, i)
    kd.balance()
    normals0 = [v.normal.copy() for v in base_verts]

    snap_pos = None   # frozen copies after sculpting (BMVert refs are not safe once new geometry is added)
    def snap(p):
        co, i, d = kd.find(Vector(p))
        if snap_pos is not None:
            return snap_pos[i][0].copy(), snap_pos[i][1].copy()
        return base_verts[i].co.copy(), normals0[i].copy()

    def push(p, r, amt, mask=None, mval=1.0, do_snap=True, dirv=None):
        c = snap(p)[0] if do_snap else Vector(p)
        for co, i, d in kd.find_range(c, r):
            f = (1 - (d / r) ** 2) ** 2
            n = dirv if dirv is not None else normals0[i]
            base_verts[i].co += n * amt * f
            if mask is not None:
                base_verts[i][mask] = max(base_verts[i][mask], f * mval)
        return c

    # ------------------------------------------------------------ face
    hk = HS * K
    FACE = [  # (head-local point, radius, amount, mask)
        ((0.032, -0.077, 0.065), 0.03, -0.02, L_DK), ((-0.032, -0.077, 0.065), 0.03, -0.02, L_DK),   # sockets
        ((0.03, -0.088, 0.094), 0.03, 0.009, None), ((-0.03, -0.088, 0.094), 0.03, 0.009, None),     # brow
        ((0.056, -0.058, 0.04), 0.026, 0.01, None), ((-0.056, -0.058, 0.04), 0.026, 0.01, None),     # cheekbones
        ((0.047, -0.055, 0.006), 0.028, -0.012, None), ((-0.047, -0.055, 0.006), 0.028, -0.012, None),  # hollow cheeks
        ((0.0, -0.1, 0.045), 0.018, -0.013, L_DK),                                                     # rotted nose
        ((0.0, -0.095, 0.004), 0.024, -0.022, L_DK),                                                   # mouth
    ]
    face_c = {}
    for k_, (p, r, a, m) in enumerate(FACE):
        face_c[k_] = push(HEADP(p), r * hk, a * hk, m, 1.0)
    # body anatomy: spine bumps, collarbones, rib ridges
    for i in range(8):
        push(T((0, 0.11, 1.12 + i * 0.045)), 0.03 * K, 0.008 * K)
    for s in (1, -1):
        push(T((s * 0.08, -0.07, 1.45)), 0.035 * K, 0.008 * K)
    for v in base_verts:
        x, y, z = v.co / K
        if 1.2 < z < 1.4 and abs(x) > 0.06 * W and y < 0.03:
            v.co += v.normal * 0.007 * K * cfg.get("ribs", 1.0) * max(0.0, math.sin((z - 1.2) * 110))
    # blended growths: (point, radius, amount, lumpiness)
    nodule_pts = []
    for (p, r, a, lumps) in cfg.get("growths", []):
        c = push(T(p), r * K, a * K, L_GM, 1.0)
        for j in range(lumps):
            off = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized() * r * K * 0.55
            cc = push(c + off, r * K * random.uniform(0.3, 0.5), a * K * random.uniform(0.3, 0.6), L_GM, 1.0)
            if random.random() < 0.6:
                nodule_pts.append(cc)
    for (p, r, a) in cfg.get("muscles", []):
        push(T(p), r * K, a * K)
    bm.normal_update()
    snap_pos = [(v.co.copy(), v.normal.copy()) for v in base_verts]

    # ------------------------------------------------------------ nearest bone per vertex (for cloth regions + weights)
    bones = {n: (Vector(h), Vector(t)) for n, (h, t, _) in B.items()}
    def seg_d(p, a, b):
        ab = b - a
        tt = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
        return (p - (a + ab * tt)).length
    def nearest_bone(p):
        best, bn = 1e9, None
        for n, (a, b) in bones.items():
            if ("Left" in n and p.x < -0.02) or ("Right" in n and p.x > 0.02):
                continue
            d = seg_d(p, a, b)
            if d < best:
                best, bn = d, n
        return bn

    # ------------------------------------------------------------ torn cloth shells
    def shell(pred, kind, thick, hole_t, hole_f, seed):
        faces = [f for f in bm.faces if all(v[L_KIND] == KIND_SKIN for v in f.verts) and pred(f)]
        if not faces:
            return
        res = bmesh.ops.duplicate(bm, geom=faces)
        nf = [g for g in res["geom"] if isinstance(g, bmesh.types.BMFace)]
        nv = [g for g in res["geom"] if isinstance(g, bmesh.types.BMVert)]
        bm.normal_update()
        for v in nv:
            v.co += v.normal * thick * K * (1 + 0.2 * noise.noise(v.co * 20))
            v[L_KIND] = kind
            v[L_GM] = 0.0; v[L_DK] = 0.0
        kill = []
        for f in nf:
            c = f.calc_center_median() / K
            n = noise.noise(c * hole_f + Vector((seed, seed * 2, seed * 3)))
            if n > hole_t:
                kill.append(f)
        bmesh.ops.delete(bm, geom=kill, context='FACES')
        loose = [v for v in nv if v.is_valid and not v.link_faces]   # only the shell's own verts
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
    for cl in cfg.get("cloth", []):
        def pred(f, cl=cl):
            c = f.calc_center_median()
            bn = nearest_bone(c)
            if bn is None or not any(bn.endswith(b) for b in cl["bones"]):
                return False
            z = c.z / K
            hem = cl["hem"] + cl.get("hem_jag", 0.06) * noise.noise(c / K * 9.0) + (cl.get("hem_tilt", 0.0) * (c.x / K))
            return hem < z < cl["top"] + 0.03 * noise.noise(c / K * 7.0)
        shell(pred, cl["kind"], cl.get("thick", 0.012), cl["hole_t"], cl.get("hole_f", 6.0), cl.get("seed", 1.0))

    # ------------------------------------------------------------ extra geometry
    def tag(verts, kind, gl=0.0):
        for v in verts:
            v[L_KIND] = kind
            v[L_GL] = gl
    def sphere(c, r, kind, squash=(1, 1, 1), sub=2, gl=0.0):
        res = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
        for v in res["verts"]:
            d = v.co.copy()
            v.co = Vector((d.x * squash[0], d.y * squash[1], d.z * squash[2])) + Vector(c)
        tag(res["verts"], kind, gl)
        return res["verts"]
    def cone(base, dirv, ln, r0, kind, seg=6):
        dirv = Vector(dirv).normalized()
        m = Matrix.Translation(Vector(base) + dirv * ln / 2) @ dirv.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0, radius2=r0 * 0.12, depth=ln, matrix=m)
        tag(res["verts"], kind)
        return res["verts"]
    # eyes: glowing pinpoints deep in the sockets
    for k_ in (0, 1):
        c = face_c[k_]
        n = snap(c)[1]
        sphere(c - n * 0.006 * hk, 0.0065 * hk, KIND_GLOW, sub=2, gl=1.0)
    # broken teeth around the mouth
    mc = face_c[9]
    mn = snap(mc)[1]
    for k_ in range(6):
        x = (-0.025 + k_ * 0.01) * hk
        if random.random() < 0.2:
            continue
        cone(mc + Vector((x, 0, 0.014 * hk)) + mn * 0.004, (0, -0.15, -1), (0.012 + random.uniform(0, 0.008)) * hk, 0.0045 * hk, KIND_BONE, seg=4)
        cone(mc + Vector((x, 0, -0.012 * hk)) + mn * 0.004, (0, -0.15, 1), (0.01 + random.uniform(0, 0.007)) * hk, 0.004 * hk, KIND_BONE, seg=4)
    # claws
    for s in (1, -1):
        big = (AR[0] if s > 0 else AR[1]) * cfg.get("claw", 1.0)
        tip = ARM(s, (s * 0.77, -0.02, 0.87))
        d = (ARM(s, (s * 0.77, -0.02, 0.87)) - ARM(s, (s * 0.628, 0.0, 1.012))).normalized()
        for k_, off in enumerate((-0.022, 0.0, 0.022)):
            dv = (d + Vector((0, off * 4, -0.2))).normalized()
            cone(tip + Vector((0, off * big * K, 0)) - d * 0.02 * K, dv, (0.1 if k_ == 1 else 0.08) * big * K, 0.011 * big * K, KIND_BONE)
    # bone spurs / exposed bone spikes
    for (p, dv, ln, r0) in cfg.get("spurs", []):
        c = snap(T(p))[0]
        cone(c - Vector(dv).normalized() * 0.01 * K, dv, ln * K, r0 * K, KIND_BONE)
    # glowing nodules sitting in the growths
    for c in nodule_pts:
        n = snap(c)[1]
        sphere(c - n * 0.002 * K, random.uniform(0.006, 0.011) * K * cfg.get("nodule", 1.0), KIND_GLOW, sub=1, gl=1.0)
    # plates: (point, (w, h, t), kind, spin_deg) oriented to the surface normal
    for (p, size, kind, spin) in cfg.get("plates", []):
        c, n = snap(T(p))
        w, h, t = (size[0] * K, size[1] * K, size[2] * K)
        q = n.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(math.radians(spin), 4, 'Z')
        if kind == KIND_METAL:
            res = bmesh.ops.create_cube(bm, size=1.0)
            vs = res["verts"]
            for v in vs:
                v.co = (Matrix.Translation(c + n * (t / 2 - 0.018 * K)) @ q) @ Vector((v.co.x * w, v.co.y * h, v.co.z * t))
            tag(vs, KIND_METAL)
            rb = bmesh.ops.bevel(bm, geom=list({e for v in vs for e in v.link_edges}), offset=min(w, h, t) * 0.18, segments=1,
                                 affect='EDGES', clamp_overlap=True)
            tag(rb["verts"], KIND_METAL)
            for cx in (-0.4, 0.4):          # rivets
                for cy in (-0.4, 0.4):
                    rv = sphere((Matrix.Translation(c + n * (t - 0.004 * K)) @ q) @ Vector((cx * w, cy * h, 0)), 0.008 * K, KIND_METAL, sub=1)
        else:
            vs = sphere((0, 0, 0), 1.0, kind, sub=2)
            for v in vs:
                d = v.co.copy()
                lump = 1 + 0.15 * noise.noise(d * 3 + c * 7)
                v.co = (Matrix.Translation(c + n * (t * 0.3)) @ q) @ Vector((d.x * w / 2 * lump, d.y * h / 2 * lump, d.z * t / 2))
    # rebar / spikes stuck in the body
    for (p, dv, ln, r0) in cfg.get("rebar", []):
        c = snap(T(p))[0]
        res = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r0 * K, radius2=r0 * K, depth=ln * K,
                                    matrix=Matrix.Translation(c + Vector(dv).normalized() * (ln * K * 0.35)) @ Vector(dv).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4())
        tag(res["verts"], KIND_METAL)
    bm.normal_update()

    # ------------------------------------------------------------ colour / mask / emission per vertex
    C = cfg["colors"]
    seed = Vector((cfg.get("seed", 1) * 1.7, 3.1, 5.3))
    wt = cfg.get("wound_t", 0.35)
    for v in bm.verts:
        p = v.co / K
        k = v[L_KIND]
        metal, smooth, emi = 0.0, 0.3, Vector((0, 0, 0))
        if k in (KIND_SKIN,):
            col = lerp(C["skin_a"], C["skin_b"], sstep(-0.35, 0.55, noise.noise(p * 5 + seed)))
            col = lerp(col, C["bruise"], 0.7 * sstep(0.25, 0.7, noise.noise(p * 2.3 + seed * 2)))
            vein = 1 - sstep(0.0, 0.03, abs(noise.noise(p * 8.5 + seed * 3)))
            col = lerp(col, C.get("vein", (0.05, 0.04, 0.06)), 0.55 * vein)
            col = lerp(col, C.get("dirt", (0.07, 0.055, 0.04)), 0.75 * sstep(0.55, 0.05, p.z))
            n = noise.noise(p * cfg.get("wound_f", 3.2) + seed * 4)
            wm = sstep(wt, wt + 0.12, n) * (0 if p.z < 0.15 else 1)
            rim = sstep(wt - 0.1, wt, n) - wm
            col = lerp(col, (0.06, 0.03, 0.025), 0.7 * rim)
            raw = lerp((0.09, 0.015, 0.015), C["flesh"], sstep(-0.5, 0.3, noise.noise(p * 14 + seed)))
            raw = lerp(raw, (0.42, 0.33, 0.22), 0.5 * sstep(0.45, 0.65, noise.noise(p * 26)))   # pale fat / tendon streaks
            col = lerp(col, raw, wm)
            smooth = 0.32 + 0.45 * wm
            gm = v[L_GM]
            if gm > 0.05:
                fung = lerp(C["flesh"], C["fungus"], sstep(-0.3, 0.5, noise.noise(p * 14 + seed)))
                col = lerp(col, fung, sstep(0.05, 0.6, gm))
                smooth = max(smooth, 0.55 * gm)
                spot = sstep(0.55, 0.75, noise.noise(p * 30 + seed)) * sstep(0.4, 0.9, gm)
                emi = Vector(C["glow"]) * spot * 0.6
            col = lerp(col, (0.02, 0.008, 0.008), sstep(0.15, 0.8, v[L_DK]))
        elif k in (KIND_CLOTH, KIND_CLOTH2):
            base = C["cloth"] if k == KIND_CLOTH else C["cloth2"]
            col = lerp(base, Vector(base) * 0.55, sstep(-0.3, 0.6, noise.noise(p * 6 + seed)))
            col = lerp(col, (0.12, 0.03, 0.025), 0.6 * sstep(0.45, 0.7, noise.noise(p * 3.5 + seed * 5)))  # blood
            col = lerp(col, C.get("dirt", (0.07, 0.055, 0.04)), 0.6 * sstep(0.7, 0.1, p.z))
            smooth = 0.12
        elif k == KIND_BONE:
            col = lerp(C.get("bone", (0.5, 0.44, 0.3)), (0.25, 0.18, 0.1), sstep(-0.2, 0.6, noise.noise(p * 25)))
            smooth = 0.45
        elif k == KIND_GLOW:
            col = Vector(C["glow"]) * 0.8
            emi = Vector(C["glow"])
            smooth = 0.7
        elif k == KIND_METAL:
            rust = sstep(-0.3, 0.5, noise.noise(p * 9 + seed))
            col = lerp(C.get("metal", (0.3, 0.3, 0.32)), C.get("rust", (0.25, 0.1, 0.04)), rust)
            metal = 0.85 * (1 - rust * 0.8)
            smooth = 0.5 - 0.35 * rust
        elif k == KIND_CHITIN:
            col = lerp(Vector(C["fungus"]) * 0.55, Vector(C.get("bone", (0.5, 0.44, 0.3))) * 0.7, sstep(-0.4, 0.6, noise.noise(p * 7 + seed)))
            col = lerp(col, Vector(col) * 0.3, sstep(0.25, 0.6, abs(noise.noise(p * 16))))   # dark cracks
            smooth = 0.5
        v[L_COL] = (col.x, col.y, col.z, 1.0)
        v[L_MAT] = (metal, smooth, 0.0, 1.0)
        v[L_EMI] = (min(emi.x, 1), min(emi.y, 1), min(emi.z, 1), 1.0)

    M_BAKE = mat("M_" + NAME, (0.5, 0.5, 0.5), 0.0, 0.6)
    body = finish(NAME, bm, [M_BAKE], coll, smooth_angle=70, weighted=False, uv_scale=1.0)
    for p in body.data.polygons:
        p.material_index = 0

    # ------------------------------------------------------------ armature (upright)
    arm_data = bpy.data.armatures.new(NAME + "_Rig")
    rig = bpy.data.objects.new(NAME + "_Rig", arm_data)
    coll.objects.link(rig)
    vl = bpy.context.view_layer
    for o in vl.objects:
        o.select_set(False)
    rig.select_set(True); vl.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for n, (h, t, p) in B.items():
        b = arm_data.edit_bones.new(n)
        b.head, b.tail, b.roll = h, t, 0.0
        eb[n] = b
    for n, (h, t, p) in B.items():
        if p:
            eb[n].parent = eb[p]
            eb[n].use_connect = (B[p][1] - h).length < 1e-4
    bpy.ops.object.mode_set(mode='OBJECT')

    # weights: 3 nearest bones, smooth inverse-distance falloff
    groups = {n: body.vertex_groups.new(name=n) for n in B}
    for v in body.data.vertices:
        p = v.co
        cand = []
        for n, (a, b) in bones.items():
            if ("Left" in n and p.x < -0.015) or ("Right" in n and p.x > 0.015):
                continue
            if n.endswith("Shoulder") and p.z < B["Chest"][0].z:
                continue
            cand.append((seg_d(p, a, b), n))
        cand.sort()
        top = cand[:3]
        ws = [1.0 / max(d, 0.008 * K) ** 3 for d, _ in top]
        tot = sum(ws)
        for (d, n), w in zip(top, ws):
            if w / tot > 0.02:
                groups[n].add([v.index], w / tot, 'REPLACE')
    mod = body.modifiers.new("Armature", 'ARMATURE')
    mod.object = rig
    body.parent = rig

    def set_pose(pose):
        for pb in rig.pose.bones:
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = (1, 0, 0, 0)
        for n, (x, y, z) in pose.items():
            pb = rig.pose.bones[n]
            rest = pb.bone.matrix_local.to_3x3()
            W3 = (Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y')
                  @ Matrix.Rotation(math.radians(x), 3, 'X'))
            pb.rotation_quaternion = (rest.inverted() @ W3 @ rest).to_quaternion()
        bpy.context.view_layer.update()

    # ------------------------------------------------------------ hunch: bake the pose into mesh + rest pose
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
    # feet back on the ground
    zmin = min(v.co.z for v in body.data.vertices)
    body.data.transform(Matrix.Translation((0, 0, -zmin)))
    bpy.ops.object.mode_set(mode='EDIT')
    for b in arm_data.edit_bones:
        b.head.z -= zmin; b.tail.z -= zmin
    bpy.ops.object.mode_set(mode='OBJECT')
    set_pose({})

    # ------------------------------------------------------------ UV + bake textures
    for o in vl.objects:
        o.select_set(False)
    body.select_set(True); vl.objects.active = body
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004)
    bpy.ops.object.mode_set(mode='OBJECT')
    TEX = ART + "/Characters/Textures"
    os.makedirs(TEX, exist_ok=True)
    res_px = cfg.get("tex", 1024)
    scene = bpy.context.scene
    prev_engine = scene.render.engine
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 1
    scene.render.bake.margin = 8
    body.modifiers["Armature"].show_render = False
    baked = {}
    for attr, data in (("BL_Col", False), ("BL_Mat", True), ("BL_Emit", False)):
        img = bpy.data.images.get(NAME + "_" + attr) or bpy.data.images.new(NAME + "_" + attr, res_px, res_px, alpha=False, is_data=data)
        img.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
        bm_mat = bpy.data.materials.get("BL_BakeTmp") or bpy.data.materials.new("BL_BakeTmp")
        bm_mat.use_nodes = True
        nt = bm_mat.node_tree
        nt.nodes.clear()
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = attr; at.attribute_type = 'GEOMETRY'
        em_ = nt.nodes.new("ShaderNodeEmission")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(at.outputs["Color"], em_.inputs["Color"])
        nt.links.new(em_.outputs[0], out.inputs[0])
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
        nt.nodes.active = tex
        body.data.materials.clear(); body.data.materials.append(bm_mat)
        bpy.ops.object.bake(type='EMIT', margin=8, use_clear=True)
        baked[attr] = img
    body.modifiers["Armature"].show_render = True
    scene.render.engine = prev_engine
    import numpy as np
    def save(img, path):
        img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    p_base = TEX + "/T_" + NAME[3:] + "_BaseColor.png"
    p_emit = TEX + "/T_" + NAME[3:] + "_Emission.png"
    p_mask = TEX + "/T_" + NAME[3:] + "_MaskMap.png"
    save(baked["BL_Col"], p_base)
    save(baked["BL_Emit"], p_emit)
    a = np.array(baked["BL_Mat"].pixels[:], dtype=np.float32).reshape(-1, 4)
    mask = np.zeros_like(a)
    mask[:, 0] = a[:, 0]          # R metallic
    mask[:, 1] = 1.0              # G ambient occlusion (none baked)
    mask[:, 2] = 0.0              # B detail mask
    mask[:, 3] = a[:, 1]          # A smoothness
    mi = bpy.data.images.get(NAME + "_MaskMap") or bpy.data.images.new(NAME + "_MaskMap", res_px, res_px, alpha=True, is_data=True)
    mi.colorspace_settings.name = 'Non-Color'
    mi.alpha_mode = 'CHANNEL_PACKED'
    mi.pixels[:] = mask.ravel()
    save(mi, p_mask)
    for im in (baked["BL_Col"], baked["BL_Emit"]):
        im.source = 'FILE'
    # final material (Principled, textures)
    fm = bpy.data.materials.get("M_" + NAME) or bpy.data.materials.new("M_" + NAME)
    fm.use_nodes = True
    nt = fm.node_tree
    nt.nodes.clear()
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    tb = nt.nodes.new("ShaderNodeTexImage"); tb.image = baked["BL_Col"]
    te = nt.nodes.new("ShaderNodeTexImage"); te.image = baked["BL_Emit"]
    tm = nt.nodes.new("ShaderNodeTexImage"); tm.image = mi
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(tb.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tm.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], bsdf.inputs["Metallic"])
    nt.links.new(tm.outputs["Alpha"], inv.inputs[1])
    nt.links.new(inv.outputs[0], bsdf.inputs["Roughness"])
    nt.links.new(te.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = cfg.get("emit_strength", 5.0)
    body.data.materials.clear(); body.data.materials.append(fm)

    # ------------------------------------------------------------ renders
    st = Stage(NAME, coll, [body])
    st.shoot(LOG_BLENDER + "/" + NAME + ".png", yaw_deg=-28, pitch_deg=6, zoom=0.92)
    st.turntable(LOG_BLENDER + "/" + NAME + "_turntable.png", views=(-28, 62, 152, 242), pitch=6, zoom=0.95)
    st.shoot(LOG_BLENDER + "/" + NAME + "_face.png", yaw_deg=-22, pitch_deg=4, res=(960, 720), zoom=0.95,
             dist=0.9 * K * HS, target=rig.data.bones["Head"].head_local + Vector((0, -0.02, 0.07 * K * HS)))
    set_pose(cfg["attack"])
    st.shoot(LOG_BLENDER + "/" + NAME + "_posed.png", yaw_deg=-55, pitch_deg=6, zoom=0.95)
    set_pose({})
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
    return {"mesh": NAME, "tris": tris(body), "bones": len(B), "height_m": round(body.dimensions.z, 3),
            "fbx": rel(path), "textures": [rel(p_base), rel(p_mask), rel(p_emit)],
            "renders": [rel(LOG_BLENDER + "/" + NAME + s + ".png") for s in ("", "_turntable", "_face", "_posed")]}
