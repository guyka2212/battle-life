# md: SK_Player_Soldier - original armored sci-fi soldier (player character) with 6 texture skins.
# Undersuit: skin-modifier body (A-pose, gloved separate fingers), skinned. Armor: angular plates wrapped onto the suit by
# ray casting from each bone (chamfered rims, wall thickness, optional trim band), rigid to their bone. Helmet: projected
# ellipsoid shell with a recessed visor and ear modules; crest/antenna is a separate toggleable child mesh.
# One HIGH (panel lines, bolts, scratches, suit ribbing) is baked onto the LOW: shared Normal + AO; BaseColor/Emission per skin
# from per-vertex slot colours; MaskMap (HDRP: R metal, G AO, B detail mask, A smoothness) shared + one for Apex Warden.
# Same 21-bone Humanoid skeleton and names as the zombies. LOD0/LOD1/LOD2 in one FBX, sockets as bone-parented empties.
import json
import mathutils.noise as noise
from mathutils.bvhtree import BVHTree
import numpy as np

D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())

NAME = "SK_Player_Soldier"
TEXN = "T_Player_Soldier"
coll = begin("BL_" + NAME)
rnd = random.Random(7)
K, W = 1.04, 1.06
SUIT, ARM_A, ARM_B, FRAME, RUBBER, VISOR, LIGHT, WEB, TRIM, GLOVE = range(10)
SLOTN = ["Suit", "ArmorA", "ArmorB", "Frame", "Rubber", "Visor", "Light", "Webbing", "Trim", "Glove"]
BUDGET = 29500
HELMET_TRIS = 4200


def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def T(p):
    return Vector((p[0] * W, p[1], p[2])) * K


def HEADP(p):
    return T((0, 0, 1.6)) + Vector(p) * K


# ------------------------------------------------------------------ skeleton (identical names/hierarchy to the zombies)
B = {"Hips": (T((0, 0, 0.96)), T((0, 0, 1.08)), None),
     "Spine": (T((0, 0, 1.08)), T((0, 0.01, 1.26)), "Hips"),
     "Chest": (T((0, 0.01, 1.26)), T((0, 0.02, 1.44)), "Spine"),
     "Neck": (T((0, 0.02, 1.48)), HEADP((0, 0, 0)), "Chest"),
     "Head": (HEADP((0, 0, 0)), HEADP((0, -0.02, 0.2)), "Neck")}
def ARM(s, p):
    return T(p)
for s, n in ((1, "Left"), (-1, "Right")):
    B[n + "Shoulder"] = (T((s * 0.03, 0.02, 1.43)), T((s * 0.17, 0.03, 1.45)), "Chest")
    B[n + "UpperArm"] = (T((s * 0.17, 0.03, 1.45)), T((s * 0.416, 0.03, 1.224)), n + "Shoulder")
    B[n + "LowerArm"] = (T((s * 0.416, 0.03, 1.224)), T((s * 0.628, 0.0, 1.012)), n + "UpperArm")
    B[n + "Hand"] = (T((s * 0.628, 0.0, 1.012)), T((s * 0.77, -0.02, 0.87)), n + "LowerArm")
    B[n + "UpperLeg"] = (T((s * 0.1, 0.0, 0.93)), T((s * 0.11, -0.01, 0.52)), "Hips")
    B[n + "LowerLeg"] = (T((s * 0.11, -0.01, 0.52)), T((s * 0.12, 0.02, 0.09)), n + "UpperLeg")
    B[n + "Foot"] = (T((s * 0.12, 0.02, 0.09)), T((s * 0.12, -0.1, 0.03)), n + "LowerLeg")
    B[n + "Toes"] = (T((s * 0.12, -0.1, 0.03)), T((s * 0.12, -0.19, 0.02)), n + "Foot")
BN = list(B.keys())


def bone_dist_matrix(P):
    Dm = np.empty((len(P), len(BN)))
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
        Dm[:, j] = d
    return Dm


def layers(bm):
    Lr = {"slot": bm.verts.layers.int.get("slot") or bm.verts.layers.int.new("slot"),
          "rb": bm.verts.layers.int.get("rb") or bm.verts.layers.int.new("rb")}
    for n in ("u", "v", "pw", "ph", "trim", "crest", "hl"):
        Lr[n] = bm.verts.layers.float.get(n) or bm.verts.layers.float.new(n)
    return Lr


def tag(bm, Lr, verts, slot, bone=None, crest=0.0, hl=0.0, uv=None):
    rb = (BN.index(bone) + 1) if bone else 0
    for v in verts:
        v[Lr["slot"]] = slot; v[Lr["rb"]] = rb; v[Lr["crest"]] = crest; v[Lr["hl"]] = hl
        v[Lr["pw"]] = 0.0; v[Lr["ph"]] = 0.0


# ------------------------------------------------------------------ undersuit (skin modifier)
pts, rad, edges = [], [], []
def P(co, r):
    r = r if isinstance(r, tuple) else (r, r)
    pts.append(Vector(co)); rad.append((r[0] * K, r[1] * K)); return len(pts) - 1
pel = P(T((0, 0.0, 0.95)), (0.162, 0.118)); bel = P(T((0, 0.0, 1.1)), (0.158, 0.112))
che = P(T((0, 0.0, 1.3)), (0.2, 0.138)); upc = P(T((0, 0.014, 1.44)), (0.165, 0.116))
nek = P(T((0, 0.015, 1.54)), 0.06); hed = P(HEADP((0, 0.0, 0.06)), 0.07)
edges += [(pel, bel), (bel, che), (che, upc), (upc, nek), (nek, hed)]
fingertips = []
for s in (1, -1):
    sh = P(T((s * 0.17, 0.03, 1.45)), 0.076); bi = P(T((s * 0.29, 0.03, 1.34)), 0.067)
    el = P(T((s * 0.416, 0.03, 1.224)), 0.05); fa = P(T((s * 0.49, 0.02, 1.15)), 0.058)
    wpos = T((s * 0.628, 0.0, 1.012)); wr = P(wpos, 0.034)
    edges += [(upc, sh), (sh, bi), (bi, el), (el, fa), (fa, wr)]
    fpos = T((s * 0.77, -0.02, 0.87))
    d = (fpos - wpos).normalized()
    side = (Vector((0, 1, 0)) - d * d.y).normalized()
    inward = Vector((-s, 0, 0)) - d * (-s * d.x)
    inward = (inward - side * inward.dot(side)).normalized()
    palm = P(wpos + d * 0.045 * K, (0.03, 0.022)); edges += [(wr, palm)]
    for i, (off, L) in enumerate(((-0.026, 0.072), (-0.009, 0.082), (0.009, 0.078), (0.026, 0.064))):
        L *= K
        base = wpos + d * 0.088 * K + side * off * K
        p1 = base + d * L * 0.42 + inward * L * 0.08; pm = base + d * L * 0.6 + inward * L * 0.16
        p2 = base + d * L * 0.74 + inward * L * 0.24; tip = base + d * L * 0.95 + inward * L * 0.4
        i0 = P(base, 0.0105); ia = P(base.lerp(p1, 0.5), 0.0095); i1 = P(p1, 0.0102)
        im = P(pm, 0.009); i2 = P(p2, 0.0092); i3 = P(tip, 0.0078)
        edges += [(palm, i0), (i0, ia), (ia, i1), (i1, im), (im, i2), (i2, i3)]
    tb = wpos + d * 0.03 * K - side * 0.026 * K + inward * 0.012 * K
    t1 = tb + (d * 0.55 - side * 0.55 + inward * 0.3).normalized() * 0.036 * K
    t2 = t1 + (d * 0.8 - side * 0.25 + inward * 0.35).normalized() * 0.032 * K
    j0 = P(tb, 0.013); j1 = P(t1, 0.0112); j2 = P(t2, 0.0088)
    edges += [(wr, j0), (j0, j1), (j1, j2)]
    hp = P(T((s * 0.1, 0.0, 0.9)), 0.1); th_ = P(T((s * 0.108, -0.005, 0.72)), 0.088)
    kn = P(T((s * 0.11, -0.012, 0.52)), 0.058); ca = P(T((s * 0.115, 0.012, 0.34)), 0.067)
    apos = T((s * 0.12, 0.02, 0.1)); an = P(apos, 0.046)
    edges += [(pel, hp), (hp, th_), (th_, kn), (kn, ca), (ca, an)]
    heel = P(apos + Vector((0, 0.032, -0.05)) * K, 0.04); mid = P(apos + Vector((0, -0.05, -0.05)) * K, (0.047, 0.036))
    ball = P(apos + Vector((0, -0.115, -0.058)) * K, (0.044, 0.038)); toe = P(apos + Vector((0, -0.172, -0.06)) * K, (0.04, 0.034))
    edges += [(an, heel), (an, mid), (mid, ball), (ball, toe)]
sk_me = bpy.data.meshes.new(NAME + "_skel")
sk_me.from_pydata([tuple(p) for p in pts], edges, [])
sk = bpy.data.objects.new(NAME + "_skel", sk_me); coll.objects.link(sk)
skm = sk.modifiers.new("Skin", 'SKIN'); skm.branch_smoothing = 0.5
for i, r in enumerate(rad):
    sk_me.skin_vertices[0].data[i].radius = r
sk_me.skin_vertices[0].data[pel].use_root = True
sub = sk.modifiers.new("Sub", 'SUBSURF'); sub.levels = sub.render_levels = 2
dg = bpy.context.evaluated_depsgraph_get()
sme = bpy.data.meshes.new_from_object(sk.evaluated_get(dg))
bpy.data.objects.remove(sk, do_unlink=True); bpy.data.meshes.remove(sk_me)
suit = bmesh.new(); suit.from_mesh(sme); bpy.data.meshes.remove(sme)
LS = layers(suit)
# remove the part of the suit hidden inside the helmet
bmesh.ops.delete(suit, geom=[v for v in suit.verts if v.co.z > HEADP((0, 0, 0.012)).z], context='VERTS')
Pn = np.array([tuple(v.co) for v in suit.verts])
lab = np.argmin(bone_dist_matrix(Pn), axis=1)
for i, v in enumerate(suit.verts):
    bn = BN[lab[i]]
    tag(suit, LS, [v], GLOVE if bn.endswith("Hand") else SUIT)
suit.normal_update()
suit_bvh = BVHTree.FromBMesh(suit)

# ------------------------------------------------------------------ armor plates
arm = bmesh.new(); LA = layers(arm)
def frame_for(bone, ref=None):
    h, tl = B[bone][0], B[bone][1]
    ax = (tl - h).normalized()
    sd = -1 if bone.startswith("Right") else 1
    refv = Vector(ref) if ref else (Vector((0, 0, 1)) if ("Foot" in bone or "Toes" in bone) else Vector((0, -1, 0)))
    f = (refv - ax * refv.dot(ax)).normalized()
    s_ = ax.cross(f).normalized()
    lat = Vector((sd, 0, 0))
    if s_.dot(lat) < 0:
        s_ = -s_
    return h, tl, ax, f, s_


def wrap(bone, t0, t1, a0, a1, nt, na, gap, th, slot, bulge=0.0, cham=0.006, trim=False, target="suit", ref=None,
         crest=0.0, rbone=None, bm=None, Lr=None, rough=0.0):
    bm = bm or arm; Lr = Lr or LA
    h, tl, ax, f, s_ = frame_for(bone, ref)
    Lb = (tl - h).length
    closed = (a1 - a0) >= 359.0
    et = cham / Lb
    ts = [t0, t0 + et] + [t0 + et + (t1 - t0 - 2 * et) * k / nt for k in range(1, nt)] + [t1 - et, t1]
    bvh = suit_bvh if target == "suit" else arm_bvh
    def ray(c, d):
        if target == "suit":
            hit = bvh.ray_cast(c, d)
            return (hit[0] - c).length if hit[0] is not None else None
        o = c + d * 0.5
        hit = bvh.ray_cast(o, -d, 0.6)
        return (hit[0] - c).length if hit[0] is not None else None
    r_est = 0.07
    ea = math.degrees(cham / r_est)
    if closed:
        As = [a0 + 360.0 * k / na for k in range(na)]
    else:
        As = [a0, a0 + ea] + [a0 + ea + (a1 - a0 - 2 * ea) * k / na for k in range(1, na)] + [a1 - ea, a1]
    R = [[None] * len(As) for _ in ts]
    dirs = [[None] * len(As) for _ in ts]
    for i, t in enumerate(ts):
        c = h + ax * Lb * t
        for j, a in enumerate(As):
            ar = math.radians(a)
            d = (f * math.cos(ar) + s_ * math.sin(ar)).normalized()
            dirs[i][j] = d
            R[i][j] = ray(c, d)
    vals = [r for row in R for r in row if r is not None]
    med = sorted(vals)[len(vals) // 2] if vals else 0.06
    for i in range(len(ts)):
        for j in range(len(As)):
            if R[i][j] is None or R[i][j] > med * 2.2:
                R[i][j] = med
    raw = [row[:] for row in R]
    for it in range(3 if target == "suit" else 1):     # smooth, but never sink into the suit
        Rn = [row[:] for row in R]
        for i in range(len(ts)):
            for j in range(len(As)):
                nb = [R[i][j]]
                for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ii, jj = i + di, j + dj
                    if closed:
                        jj %= len(As)
                    if 0 <= ii < len(ts) and 0 <= jj < len(As):
                        nb.append(R[ii][jj])
                Rn[i][j] = max(sum(nb) / len(nb), raw[i][j])
        R = Rn
    nI, nJ = len(ts), len(As)
    rim = lambda i, j: i in (0, nI - 1) or (not closed and j in (0, nJ - 1))
    top = [[None] * nJ for _ in range(nI)]; bot = {}
    pw = (t1 - t0) * Lb; ph = math.radians(a1 - a0) * med
    for i, t in enumerate(ts):
        c = h + ax * Lb * t
        for j, a in enumerate(As):
            d = dirs[i][j]
            u = (t - t0) / (t1 - t0); vv = (a - a0) / (a1 - a0)
            bl = bulge * math.sin(math.pi * min(1, max(0, u))) * (math.sin(math.pi * min(1, max(0, vv))) if not closed else 1.0)
            rr = R[i][j] + gap
            hgt = th * (0.45 if rim(i, j) else 1.0) + (0 if rim(i, j) else bl)
            if rough:
                hgt += rough * noise.noise(c * 30 + d * 3)
            vt = bm.verts.new(c + d * (rr + hgt))
            vt[Lr["u"]] = u; vt[Lr["v"]] = vv; top[i][j] = vt
            if rim(i, j):
                vb = bm.verts.new(c + d * rr); vb[Lr["u"]] = u; vb[Lr["v"]] = vv; bot[(i, j)] = vb
    fs = []
    for i in range(nI - 1):
        for j in range(nJ if closed else nJ - 1):
            j2 = (j + 1) % nJ
            fs.append(bm.faces.new((top[i][j], top[i][j2], top[i + 1][j2], top[i + 1][j])))
    loop = []
    if closed:
        for i in (0, nI - 1):
            ring = [(i, j) for j in range(nJ)] + [(i, 0)]
            for k in range(nJ):
                a_, b_ = ring[k], ring[k + 1]
                fs.append(bm.faces.new((top[a_[0]][a_[1]], bot[a_], bot[b_], top[b_[0]][b_[1]])))
    else:
        ring = [(0, j) for j in range(nJ)] + [(i, nJ - 1) for i in range(1, nI)] + \
               [(nI - 1, j) for j in range(nJ - 2, -1, -1)] + [(i, 0) for i in range(nI - 2, 0, -1)]
        for k in range(len(ring)):
            a_, b_ = ring[k], ring[(k + 1) % len(ring)]
            fs.append(bm.faces.new((top[a_[0]][a_[1]], bot[a_], bot[b_], top[b_[0]][b_[1]])))
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    # make sure the plate faces outward (away from the bone axis)
    f0 = fs[len(fs) // 4]
    cc = f0.calc_center_median()
    tproj = (cc - h).dot(ax)
    if f0.normal.dot(cc - (h + ax * tproj)) < 0:
        bmesh.ops.reverse_faces(bm, faces=fs)
    vs = [v for row in top for v in row] + list(bot.values())
    tag(bm, Lr, vs, slot, rbone or bone, crest=crest)
    for v in vs:
        v[Lr["pw"]] = pw; v[Lr["ph"]] = ph; v[Lr["trim"]] = 1.0 if trim else 0.0
    return vs


A_, B_ = ARM_A, ARM_B
wrap("Chest", -0.32, 1.08, -88, 88, 6, 8, 0.012, 0.03, A_, bulge=0.034, trim=True)              # chest plate
wrap("Chest", -0.28, 1.04, 104, 256, 5, 7, 0.012, 0.026, A_, bulge=0.022)                      # upper back plate
wrap("Spine", 0.06, 0.82, 124, 236, 3, 6, 0.008, 0.018, B_, bulge=0.01)                        # lower back plate
wrap("Spine", 0.04, 0.43, -62, 62, 2, 6, 0.008, 0.016, B_, bulge=0.008)                        # ab bands
wrap("Spine", 0.49, 0.84, -66, 66, 2, 6, 0.008, 0.016, B_, bulge=0.008)
wrap("Neck", -0.15, 0.3, -180, 180, 1, 12, 0.006, 0.016, FRAME)                                # collar
wrap("Hips", -0.32, 0.2, -180, 180, 2, 18, 0.005, 0.02, WEB, bulge=0.004)                      # heavy belt
for sd, n in ((1, "Left"), (-1, "Right")):
    wrap(n + "UpperArm", -0.22, 0.47, -132, 132, 5, 9, 0.022, 0.034, A_, bulge=0.036, trim=True)   # pauldron
    wrap(n + "UpperArm", 0.3, 0.58, -100, 100, 2, 6, 0.016, 0.018, B_, bulge=0.01)                   # lower pauldron layer
    wrap(n + "UpperArm", 0.6, 0.9, -70, 115, 2, 5, 0.008, 0.015, B_, bulge=0.008)                    # bicep plate
    wrap(n + "LowerArm", 0.2, 0.93, -60, 175, 5, 8, 0.01, 0.02, A_, bulge=0.012, trim=True)         # forearm guard
    wrap(n + "LowerArm", -0.12, 0.14, 115, 245, 2, 4, 0.01, 0.016, FRAME, bulge=0.008)               # elbow cap
    wrap(n + "UpperLeg", -0.06, 0.26, 10, 120, 2, 5, 0.016, 0.016, B_, bulge=0.008)                  # tasset
    wrap(n + "UpperLeg", -0.04, 0.22, 150, 250, 2, 4, 0.014, 0.014, B_, bulge=0.006)                 # rear tasset
    wrap(n + "UpperLeg", 0.24, 0.82, -90, 98, 5, 7, 0.012, 0.022, A_, bulge=0.022, trim=True)       # thigh
    wrap(n + "UpperLeg", 0.28, 0.8, 120, 240, 4, 5, 0.01, 0.018, B_, bulge=0.012)                    # rear thigh plate
    wrap(n + "LowerLeg", -0.12, 0.15, -62, 62, 3, 5, 0.014, 0.028, FRAME, bulge=0.016)               # knee pad
    wrap(n + "LowerLeg", 0.16, 0.76, -90, 90, 5, 7, 0.012, 0.022, A_, bulge=0.018, trim=True)       # shin
    wrap(n + "LowerLeg", 0.2, 0.7, 118, 242, 4, 5, 0.01, 0.018, B_, bulge=0.012)                     # calf plate
    wrap(n + "LowerLeg", 0.72, 1.04, -180, 180, 2, 12, 0.008, 0.018, RUBBER)                         # boot cuff
    wrap(n + "Foot", -0.45, 1.1, -180, 180, 5, 12, 0.008, 0.018, RUBBER)                             # boot
    wrap(n + "Toes", -0.15, 1.08, -128, 128, 3, 8, 0.006, 0.016, FRAME, bulge=0.006)                 # toe cap
arm.normal_update()
arm_bvh = BVHTree.FromBMesh(arm)
# light strips on top of the armor (snap to armor surface from outside)
for n in ("Left", "Right"):
    wrap(n + "Foot", 0.05, 0.45, -70, 70, 2, 4, 0.002, 0.008, WEB, target="armor")   # instep strap
    wrap(n + "LowerArm", 0.35, 0.8, 58, 66, 3, 1, 0.0006, 0.004, LIGHT, cham=0.002, target="armor")
    wrap(n + "UpperLeg", 0.4, 0.72, 62, 70, 3, 1, 0.0006, 0.004, LIGHT, cham=0.002, target="armor")
for a in (-40, 40):
    wrap("Chest", 0.42, 0.88, a - 4, a + 4, 3, 1, 0.0006, 0.004, LIGHT, cham=0.002, target="armor")
arm.normal_update()


# ------------------------------------------------------------------ boxes: pouches, buckle, backpack, soles
def box(c, X, Y, Z, size, slot, bone, bevel=0.006, crest=0.0, bm=None, Lr=None):
    bm = bm or arm; Lr = Lr or LA
    res = bmesh.ops.create_cube(bm, size=1.0)
    M = Matrix((X * size[0], Y * size[1], Z * size[2])).transposed()
    for v in res["verts"]:
        v.co = c + M @ v.co
    tag(bm, Lr, res["verts"], slot, bone, crest=crest)
    for v in res["verts"]:
        v[Lr["pw"]] = 0.0
    if bevel:
        rb_ = bmesh.ops.bevel(bm, geom=list({e for v in res["verts"] for e in v.link_edges}), offset=bevel, segments=2,
                              affect='EDGES', clamp_overlap=True)
        tag(bm, Lr, rb_["verts"], slot, bone, crest=crest)
    return res


def cyl(c, axis, r, ln, slot, bone, seg=12, crest=0.0, bm=None, Lr=None):
    bm = bm or arm; Lr = Lr or LA
    axis = Vector(axis).normalized()
    mm = Matrix.Translation(c) @ axis.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=ln, matrix=mm)
    tag(bm, Lr, res["verts"], slot, bone, crest=crest)
    return res


def surf_frame(bone, t, a, ref=None, bvh=None, out=0.0):
    h, tl, ax, f, s_ = frame_for(bone, ref)
    c = h + (tl - h) * t
    ar = math.radians(a)
    d = (f * math.cos(ar) + s_ * math.sin(ar)).normalized()
    hit = (bvh or arm_bvh).ray_cast(c + d * 0.5, -d, 0.6)
    p = hit[0] if hit[0] is not None else c + d * 0.15
    up = Vector((0, 0, 1)); Z = (up - d * up.dot(d)).normalized(); X = Z.cross(d).normalized()
    return p + d * out, X, d, Z


for a, sz in ((-62, (0.07, 0.042, 0.085)), (-100, (0.06, 0.042, 0.075)), (62, (0.07, 0.042, 0.085)), (100, (0.06, 0.042, 0.075)),
              (160, (0.085, 0.046, 0.08)), (200, (0.085, 0.046, 0.08))):
    p, X, Y, Z = surf_frame("Hips", 0.0, a)
    box(p + Y * sz[1] * 0.5 + Z * -0.012, X, Y, Z, sz, WEB, "Hips", bevel=0.007)
    box(p + Y * sz[1] * 1.0 + Z * (sz[2] * 0.33 - 0.012), X, Y, Z, (sz[0] * 1.04, 0.008, sz[2] * 0.32), WEB, "Hips", bevel=0.003)  # flap
p, X, Y, Z = surf_frame("Hips", 0.0, 0)
box(p + Y * 0.01, X, Y, Z, (0.085, 0.02, 0.055), FRAME, "Hips", bevel=0.004)                           # buckle
box(p + Y * 0.021, X, Y, Z, (0.036, 0.004, 0.014), LIGHT, "Hips", bevel=0.0)
# backpack / power pack on the chest back plate
p, X, Y, Z = surf_frame("Chest", 0.45, 180)
bc = p + Y * 0.055
box(bc, X, Y, Z, (0.25, 0.09, 0.3), ARM_B, "Chest", bevel=0.012)
box(bc + Y * 0.05 + Z * 0.02, X, Y, Z, (0.16, 0.02, 0.2), FRAME, "Chest", bevel=0.006)
for sx in (-1, 1):
    cc = bc + X * sx * 0.14 + Y * 0.01
    cyl(cc, Z, 0.034, 0.27, FRAME, "Chest", seg=12)
    cyl(cc + Z * 0.05, Z, 0.036, 0.018, LIGHT, "Chest", seg=12)
    cyl(cc - Z * 0.06, Z, 0.036, 0.018, LIGHT, "Chest", seg=12)
box(bc + Z * 0.17 + Y * -0.005, X, Y, Z, (0.18, 0.07, 0.04), FRAME, "Chest", bevel=0.006)
for k in range(3):
    box(bc + Y * 0.062 + Z * (0.06 - k * 0.04), X, Y, Z, (0.11, 0.006, 0.012), LIGHT if k == 1 else FRAME, "Chest", bevel=0.0)
BACK_SOCKET = (bc + Y * 0.08, X, Y, Z)
# rugged boot soles: midsole + transverse tread lugs + heel block (sized from the skeleton)
for sx_, n in ((1, "Left"), (-1, "Right")):
    apos = T((sx_ * 0.12, 0.02, 0.1))
    y0, y1 = apos.y + 0.085 * K, apos.y - 0.235 * K
    wdt = 0.112 * K
    X3, Y3, Z3 = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
    box(Vector((apos.x, (y0 + y1) / 2, 0.026)), X3, Y3, Z3, (wdt, (y0 - y1), 0.03), RUBBER, n + "Foot", bevel=0.008)
    box(Vector((apos.x, (y0 + y1) / 2, 0.042)), X3, Y3, Z3, (wdt + 0.006, (y0 - y1) + 0.004, 0.008), FRAME, n + "Foot", bevel=0.002)  # welt
    nl = 9
    for k in range(nl):
        yy = y1 + 0.02 + (y0 - y1 - 0.04) * k / (nl - 1)
        if 0.38 < k / (nl - 1) < 0.6:
            continue                                                  # arch gap
        box(Vector((apos.x, yy, 0.0055)), X3, Y3, Z3, (wdt - 0.008, 0.016, 0.011), RUBBER, n + "Foot", bevel=0.0)
    for sx2 in (-1, 1):                                               # side lugs
        box(Vector((apos.x + sx2 * (wdt / 2 - 0.004), (y0 + y1) / 2, 0.014)), X3, Y3, Z3, (0.01, (y0 - y1) * 0.8, 0.012), RUBBER,
            n + "Foot", bevel=0.0)
arm.normal_update()

# ------------------------------------------------------------------ helmet
hel = bmesh.new(); LH = layers(hel)
ELL = [((0, 0.004, 0.083), (0.112, 0.128, 0.118)),     # cranium dome
       ((0, -0.03, 0.006), (0.09, 0.098, 0.076)),      # face / jaw block
       ((0, 0.044, 0.004), (0.098, 0.084, 0.08)),      # back / nape guard
       ((0, -0.074, -0.006), (0.056, 0.048, 0.054))]   # mouth guard
ELL = [(HEADP(c), Vector(r) * K) for c, r in ELL]
Hc = HEADP((0, -0.008, 0.06))
kk = 1.0 / (0.011 * K)
def shell_t(d):
    acc = []
    for c, Rr in ELL:
        o = Hc - c
        o = Vector((o.x / Rr.x, o.y / Rr.y, o.z / Rr.z)); dd = Vector((d.x / Rr.x, d.y / Rr.y, d.z / Rr.z))
        a = dd.dot(dd); b = 2 * o.dot(dd); c2 = o.dot(o) - 1
        disc = b * b - 4 * a * c2
        if disc >= 0:
            t = (-b + math.sqrt(disc)) / (2 * a)
            if t > 0:
                acc.append(t)
    if not acc:
        return 0.08 * K
    m = max(acc)
    return m + math.log(sum(math.exp(kk * (t - m)) for t in acc)) / kk
shell_s = shell_t
FACETS = []
for nrm, fr in (((0, 0, 1), 0.95), ((0, -0.62, 0.78), 0.955), ((0, 0.6, 0.8), 0.955), ((1, 0, 0.12), 0.95), ((-1, 0, 0.12), 0.95),
                ((0.72, 0, 0.7), 0.955), ((-0.72, 0, 0.7), 0.955), ((0.62, -0.62, 0.45), 0.955), ((-0.62, -0.62, 0.45), 0.955),
                ((0.75, -0.55, -0.35), 0.95), ((-0.75, -0.55, -0.35), 0.95), ((0, -1, -0.3), 0.955), ((0.6, -0.8, -0.05), 0.96),
                ((-0.6, -0.8, -0.05), 0.96), ((0, 1, 0), 0.96), ((0.7, 0.7, 0.1), 0.955), ((-0.7, 0.7, 0.1), 0.955),
                ((0.45, -0.55, -0.7), 0.95), ((-0.45, -0.55, -0.7), 0.95)):
    nv_ = Vector(nrm).normalized()
    FACETS.append((nv_, shell_s(nv_) * fr))
def shell_t(d):
    r = shell_s(d)
    for nv_, o in FACETS:
        c_ = d.dot(nv_)
        if c_ > 0.05:
            r = min(r, o / c_)
    return r
res = bmesh.ops.create_icosphere(hel, subdivisions=5, radius=1.0)
for v in res["verts"]:
    d = v.co.normalized()
    v.co = Hc + d * shell_t(d)
tag(hel, LH, res["verts"], ARM_A, "Head", hl=1.0)
def hloc(co):
    return (co - HEADP((0, 0, 0))) / K
# secondary-colour lower face/jaw guard and back guard band
for v in hel.verts:
    q = hloc(v.co)
    if q.z < 0.03 or (q.y > 0.05 and q.z < 0.055):
        v[LH["slot"]] = ARM_B
# helmet shell area under the visor reads as dark frame (visible as a thin border around the visor patch)
VA = 70.0
def vband(az):
    k = min(1.0, abs(az) / VA)
    return -7.0 + 11.0 * k ** 1.6, 21.0 - 5.0 * k ** 2
def hdir(az, el):
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
for v in hel.verts:
    d = (v.co - Hc).normalized()
    az = math.degrees(math.atan2(d.x, -d.y)); el = math.degrees(math.asin(max(-1, min(1, d.z))))
    if abs(az) < VA + 4:
        lo, hi_ = vband(max(-VA, min(VA, az)))
        if lo + 1.0 < el < hi_ - 1.0:   # only under the visor patch (hidden), no jagged border
            v[LH["slot"]] = FRAME
hel.normal_update()
# visor: separate smooth patch following the shell (clean edge, chamfered rim)
nu, nv = 18, 6
cu = [-1.0, -0.97] + [-0.97 + 1.94 * k / nu for k in range(1, nu)] + [0.97, 1.0]
cv = [0.0, 0.06] + [0.06 + 0.88 * k / nv for k in range(1, nv)] + [0.94, 1.0]
vtop, vbot = [], {}
for i, uu in enumerate(cu):
    row = []
    az = uu * VA
    lo, hi_ = vband(az)
    for j, vv_ in enumerate(cv):
        el = lo + (hi_ - lo) * vv_
        d = hdir(az, el)
        r0 = shell_t(d)
        rim_ = i in (0, len(cu) - 1) or j in (0, len(cv) - 1)
        bulge_ = 0.0035 * math.sin(math.pi * vv_) * math.cos(math.pi * 0.5 * uu)
        vt = hel.verts.new(Hc + d * (r0 + (0.0018 if rim_ else 0.0042 + bulge_) * K))
        row.append(vt)
        if rim_:
            vbot[(i, j)] = hel.verts.new(Hc + d * (r0 - 0.002 * K))
    vtop.append(row)
nI, nJ = len(cu), len(cv)
vfs = []
for i in range(nI - 1):
    for j in range(nJ - 1):
        vfs.append(hel.faces.new((vtop[i][j], vtop[i + 1][j], vtop[i + 1][j + 1], vtop[i][j + 1])))
ring = [(0, j) for j in range(nJ)] + [(i, nJ - 1) for i in range(1, nI)] + \
       [(nI - 1, j) for j in range(nJ - 2, -1, -1)] + [(i, 0) for i in range(nI - 2, 0, -1)]
for k in range(len(ring)):
    a_, b_ = ring[k], ring[(k + 1) % len(ring)]
    vfs.append(hel.faces.new((vtop[a_[0]][a_[1]], vbot[a_], vbot[b_], vtop[b_[0]][b_[1]])))
bmesh.ops.recalc_face_normals(hel, faces=vfs)
fc = vfs[len(vfs) // 3]
if fc.normal.dot(fc.calc_center_median() - Hc) < 0:
    bmesh.ops.reverse_faces(hel, faces=vfs)
tag(hel, LH, [v for r in vtop for v in r], VISOR, "Head")
tag(hel, LH, list(vbot.values()), FRAME, "Head")
hel.normal_update()
hel_bvh = BVHTree.FromBMesh(hel)
for sx in (1, -1):
    hit = hel_bvh.ray_cast(HEADP((sx * 0.3, 0.0, 0.07)), Vector((-sx, 0, 0)))
    pe = hit[0]
    cyl(pe + Vector((sx * 0.006 * K, 0, 0)), (sx, 0, 0), 0.03 * K, 0.016 * K, FRAME, "Head", seg=16, bm=hel, Lr=LH)
    cyl(pe + Vector((sx * 0.015 * K, 0, 0)), (sx, 0, 0), 0.018 * K, 0.006 * K, LIGHT, "Head", seg=12, bm=hel, Lr=LH)
    hit2 = hel_bvh.ray_cast(HEADP((sx * 0.3, -0.06, 0.0)), Vector((-sx, 0.2, 0)).normalized())
    if hit2[0] is not None:
        box(hit2[0], Vector((0, 1, 0)), Vector((sx, 0, 0)), Vector((0, 0, 1)), (0.03 * K, 0.006 * K, 0.012 * K), FRAME, "Head",
            bevel=0.0015, bm=hel, Lr=LH)
# chin vent
hit = hel_bvh.ray_cast(HEADP((0, -0.3, -0.01)), Vector((0, 1, 0)))
if hit[0] is not None:
    for k in range(3):
        box(hit[0] + Vector((0, 0.001, (k - 1) * 0.011 * K)), Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)),
            (0.04 * K, 0.006 * K, 0.004 * K), FRAME, "Head", bevel=0.0, bm=hel, Lr=LH)
# crest (Apex Warden toggle piece): swept fin along the helmet top + antenna on the right ear module
fin_pts = []
for k in range(9):
    yy = -0.07 + 0.17 * k / 8
    hit = hel_bvh.ray_cast(HEADP((0, yy, 0.4)), Vector((0, 0, -1)))
    if hit[0] is not None:
        fin_pts.append((hit[0], math.sin(math.pi * (k + 0.5) / 9.5)))
rows = []
for p, hgt in fin_pts:
    hh = (0.006 + 0.026 * hgt) * K
    w0, w1 = 0.011 * K, 0.004 * K
    rows.append([hel.verts.new(p + Vector((-w0, 0, -0.002))), hel.verts.new(p + Vector((-w1, 0, hh))),
                 hel.verts.new(p + Vector((w1, 0, hh))), hel.verts.new(p + Vector((w0, 0, -0.002)))])
cf = []
for i in range(len(rows) - 1):
    for q in range(3):
        cf.append(hel.faces.new((rows[i][q], rows[i][q + 1], rows[i + 1][q + 1], rows[i + 1][q])))
cf.append(hel.faces.new(rows[0][::-1])); cf.append(hel.faces.new(rows[-1]))
bmesh.ops.recalc_face_normals(hel, faces=cf)
tag(hel, LH, [v for r in rows for v in r], TRIM, "Head", crest=1.0)
hit = hel_bvh.ray_cast(HEADP((-0.3, 0.0, 0.07)), Vector((1, 0, 0)))
pa = hit[0] + Vector((-0.02 * K, 0.0, 0.0))
cyl(pa + Vector((0, 0.01, 0.09)) * K, (0, 0.12, 1), 0.0035 * K, 0.19 * K, FRAME, "Head", seg=6, crest=1.0, bm=hel, Lr=LH)
r_ = bmesh.ops.create_icosphere(hel, subdivisions=1, radius=0.007 * K)
for v in r_["verts"]:
    v.co += pa + Vector((0, 0.021, 0.185)) * K
tag(hel, LH, r_["verts"], LIGHT, "Head", crest=1.0)
hel.normal_update()

# ------------------------------------------------------------------ HIGH (detail) + per-vertex features
def merged(parts):
    out = bmesh.new()
    for bm_, cuts in parts:
        c_ = bm_.copy()
        if cuts:
            bmesh.ops.subdivide_edges(c_, edges=c_.edges[:], cuts=cuts, use_grid_fill=True)
        me_ = bpy.data.meshes.new("tmp"); c_.to_mesh(me_); c_.free(); out.from_mesh(me_); bpy.data.meshes.remove(me_)
    return out
hi = merged([(suit, 1), (arm, 5), (hel, 1)])
LHI = layers(hi)
hi.normal_update()
F = {n: hi.verts.layers.float.new(n) for n in ("camo", "grime", "scr", "ed")}
seed = Vector((3.1, 7.7, 1.3))
for v in hi.verts:
    p = v.co / K
    sl = v[LHI["slot"]]
    d = 0.0
    ed = 1.0
    if v[LHI["pw"]] > 0:
        x = v[LHI["u"]] * v[LHI["pw"]]; y = v[LHI["v"]] * v[LHI["ph"]]
        pw_, ph_ = v[LHI["pw"]], v[LHI["ph"]]
        ed = min(x, pw_ - x, y, ph_ - y)
        if sl in (ARM_A, ARM_B, FRAME):
            g = 0.0
            for lx in (0.3, 0.7):
                g = max(g, 1 - sstep(0.0007, 0.0017, abs(x - lx * pw_)))
            g = max(g, 1 - sstep(0.0007, 0.0017, abs(y - 0.4 * ph_)))
            d -= 0.0011 * g * sstep(0.01, 0.02, ed)
            for bx in (0.014, pw_ - 0.014):
                for by in (0.014, ph_ - 0.014):
                    rr = math.hypot(x - bx, y - by)
                    if rr < 0.0045:
                        d += 0.0016 * (1 - (rr / 0.0045) ** 2)
    if v[LHI["hl"]] > 0.5 and sl in (ARM_A, ARM_B):
        q = hloc(v.co)
        g = max(1 - sstep(0.0007, 0.0017, abs(abs(q.x) - 0.062)) * (1 if q.z > 0.1 else 0),
                1 - sstep(0.0007, 0.0017, abs(q.z - 0.04)) * (1 if q.y > 0.0 else 0))
        d -= 0.001 * g
    scr = (1 - sstep(0.0, 0.014, abs(noise.noise(Vector((p.x * 60, p.y * 60, p.z * 14)) + seed)))) * sstep(0.25, 0.6, noise.noise(p * 5 + seed))
    if sl in (ARM_A, ARM_B, FRAME, TRIM):
        d -= 0.00035 * scr
    elif sl in (SUIT, GLOVE):
        d += 0.0005 * math.sin(p.z * 520 + p.x * 40) + 0.0003 * noise.noise(p * 250)
    elif sl == WEB:
        d += 0.0004 * math.sin((p.x + p.y) * 900) * math.sin(p.z * 900)
    elif sl == RUBBER:
        d += 0.0004 * noise.noise(p * 200)
    v.co += v.normal * d * K
    v[F["camo"]] = noise.noise(p * Vector((7, 7, 4)) + seed * 2) + 0.35 * noise.noise(p * 20)
    v[F["grime"]] = sstep(0.4, 0.0, p.z) * 0.6 + 0.4 * sstep(0.1, 0.6, noise.noise(p * 3 + seed))
    v[F["scr"]] = scr
    v[F["ed"]] = ed
hi_me = bpy.data.meshes.new(NAME + "_HIGH"); hi.to_mesh(hi_me); hi.free()
high = bpy.data.objects.new(NAME + "_HIGH", hi_me); coll.objects.link(high)
for pl in hi_me.polygons:
    pl.use_smooth = True
NH = len(hi_me.vertices)
def attr(n, kind="value", dtype=np.float32):
    a = np.empty(NH, dtype=dtype); hi_me.attributes[n].data.foreach_get(kind, a); return a
H_slot = attr("slot", dtype=np.int32); H_trim = attr("trim"); H_camo = attr("camo"); H_grime = attr("grime")
H_scr = attr("scr"); H_ed = attr("ed")
hi_tris = sum(len(pl.vertices) - 2 for pl in hi_me.polygons)

# ------------------------------------------------------------------ skins
SK = {
    "Recruit": dict(name="Recruit", rarity="common",
                    col={SUIT: (0.03, 0.033, 0.035), ARM_A: (0.15, 0.17, 0.095), ARM_B: (0.2, 0.21, 0.22), FRAME: (0.05, 0.055, 0.06),
                         RUBBER: (0.02, 0.02, 0.02), WEB: (0.085, 0.08, 0.055), TRIM: (0.2, 0.21, 0.22), GLOVE: (0.035, 0.035, 0.036),
                         VISOR: (0.55, 0.3, 0.05), LIGHT: (1.0, 0.6, 0.2)},
                    light=((1.0, 0.6, 0.2), 3.0), visor=((0.9, 0.5, 0.1), 0.25), camo=None, wear=0.15, grime=0.35),
    "Arctic": dict(name="Arctic", rarity="common",
                   col={SUIT: (0.05, 0.055, 0.06), ARM_A: (0.62, 0.64, 0.66), ARM_B: (0.33, 0.35, 0.38), FRAME: (0.08, 0.085, 0.09),
                        RUBBER: (0.03, 0.03, 0.032), WEB: (0.42, 0.43, 0.44), TRIM: (0.33, 0.35, 0.38), GLOVE: (0.06, 0.062, 0.065),
                        VISOR: (0.12, 0.3, 0.55), LIGHT: (0.6, 0.85, 1.0)},
                   light=((0.6, 0.85, 1.0), 3.0), visor=((0.3, 0.6, 1.0), 0.3), camo=((0.16, 0.17, 0.19), 0.18), wear=0.1, grime=0.15),
    "DesertOps": dict(name="Desert Ops", rarity="rare",
                      col={SUIT: (0.06, 0.05, 0.035), ARM_A: (0.42, 0.32, 0.18), ARM_B: (0.24, 0.19, 0.12), FRAME: (0.07, 0.06, 0.05),
                           RUBBER: (0.035, 0.03, 0.025), WEB: (0.28, 0.22, 0.13), TRIM: (0.24, 0.19, 0.12), GLOVE: (0.08, 0.065, 0.045),
                           VISOR: (0.45, 0.25, 0.05), LIGHT: (1.0, 0.7, 0.3)},
                      light=((1.0, 0.7, 0.3), 2.5), visor=((0.8, 0.45, 0.1), 0.2), camo=None, wear=0.85, grime=0.6),
    "CrimsonVanguard": dict(name="Crimson Vanguard", rarity="epic",
                            col={SUIT: (0.02, 0.02, 0.022), ARM_A: (0.42, 0.018, 0.02), ARM_B: (0.022, 0.022, 0.025), FRAME: (0.03, 0.03, 0.033),
                                 RUBBER: (0.015, 0.015, 0.015), WEB: (0.03, 0.028, 0.028), TRIM: (0.9, 0.62, 0.24), GLOVE: (0.025, 0.022, 0.022),
                                 VISOR: (0.8, 0.55, 0.15), LIGHT: (1.0, 0.18, 0.05)},
                            light=((1.0, 0.18, 0.05), 5.0), visor=((1.0, 0.6, 0.15), 0.35), camo=None, wear=0.1, grime=0.1),
    "NeonCyan": dict(name="Neon Cyan", rarity="epic",
                     col={SUIT: (0.012, 0.014, 0.018), ARM_A: (0.018, 0.02, 0.026), ARM_B: (0.04, 0.045, 0.055), FRAME: (0.07, 0.08, 0.09),
                          RUBBER: (0.012, 0.012, 0.014), WEB: (0.02, 0.022, 0.028), TRIM: (0.0, 0.7, 0.9), GLOVE: (0.015, 0.016, 0.02),
                          VISOR: (0.0, 0.75, 0.9), LIGHT: (0.0, 0.85, 1.0)},
                     light=((0.0, 0.85, 1.0), 8.0), visor=((0.0, 0.85, 1.0), 0.8), trim_emit=0.6, camo=None, wear=0.05, grime=0.05),
    "ApexWarden": dict(name="Apex Warden", rarity="legendary",
                       col={SUIT: (0.02, 0.021, 0.024), ARM_A: (0.3, 0.31, 0.33), ARM_B: (0.1, 0.105, 0.115), FRAME: (0.06, 0.062, 0.068),
                            RUBBER: (0.015, 0.015, 0.016), WEB: (0.03, 0.03, 0.032), TRIM: (0.95, 0.66, 0.25), GLOVE: (0.03, 0.03, 0.034),
                            VISOR: (1.0, 0.7, 0.2), LIGHT: (1.0, 0.72, 0.25)},
                       light=((1.0, 0.72, 0.25), 6.0), visor=((1.0, 0.7, 0.2), 1.0), camo=None, wear=0.05, grime=0.05, crest=True,
                       mask="apex"),
}
MET = {"default": {SUIT: (0, 0.3), ARM_A: (0.15, 0.55), ARM_B: (0.3, 0.5), FRAME: (0.85, 0.5), RUBBER: (0, 0.18), VISOR: (0.7, 0.95),
                   LIGHT: (0, 0.6), WEB: (0, 0.2), TRIM: (0.85, 0.68), GLOVE: (0, 0.35)},
       "apex": {SUIT: (0, 0.3), ARM_A: (0.92, 0.78), ARM_B: (0.88, 0.62), FRAME: (0.9, 0.55), RUBBER: (0, 0.18), VISOR: (0.9, 0.97),
                LIGHT: (0, 0.6), WEB: (0, 0.2), TRIM: (1.0, 0.82), GLOVE: (0, 0.35)}}
trim_band = (H_trim > 0.5) & (H_ed < 0.011) & np.isin(H_slot, [ARM_A, ARM_B])
eff_slot = np.where(trim_band, TRIM, H_slot)
wear_m = np.clip(np.maximum(1 - np.clip(H_ed / 0.007, 0, 1), H_scr), 0, 1) * np.isin(eff_slot, [ARM_A, ARM_B, TRIM, FRAME])
def skin_cols(sk):
    pal = np.array([sk["col"][i] for i in range(10)], dtype=np.float32)
    col = pal[eff_slot]
    if sk.get("camo"):
        cc, thr = sk["camo"]
        m = ((H_camo > thr) & np.isin(eff_slot, [ARM_A, ARM_B])).astype(np.float32)[:, None]
        col = col * (1 - m) + np.array(cc, dtype=np.float32) * m
    w = (wear_m * sk["wear"])[:, None]
    col = col * (1 - w) + np.array((0.45, 0.45, 0.46), dtype=np.float32) * w
    g = (H_grime * sk["grime"] * 0.45)[:, None]
    col = col * (1 - g) + np.array((0.05, 0.04, 0.03), dtype=np.float32) * g
    emi = np.zeros_like(col)
    lc, li = sk["light"]
    emi[eff_slot == LIGHT] = np.array(lc, dtype=np.float32)
    vc, vi = sk["visor"]
    emi[eff_slot == VISOR] = np.array(vc, dtype=np.float32) * vi
    if sk.get("trim_emit"):
        emi[eff_slot == TRIM] = np.array(sk["col"][TRIM], dtype=np.float32) * sk["trim_emit"]
    return col, emi
def mask_cols(kind):
    mt = MET[kind]
    m = np.array([mt[i][0] for i in range(10)], dtype=np.float32)[eff_slot]
    s = np.array([mt[i][1] for i in range(10)], dtype=np.float32)[eff_slot]
    s = s - 0.15 * H_scr * np.isin(eff_slot, [ARM_A, ARM_B, TRIM])
    det = np.isin(eff_slot, [SUIT, WEB, GLOVE, RUBBER]).astype(np.float32)
    return np.stack([m, s, det], axis=1)
def set_color_attr(name, rgb):
    a = hi_me.color_attributes.get(name) or hi_me.color_attributes.new(name, 'FLOAT_COLOR', 'POINT')
    arr = np.ones((NH, 4), dtype=np.float32); arr[:, :3] = rgb
    a.data.foreach_set("color", arr.ravel())

# ------------------------------------------------------------------ LOW
def to_mesh(bm_, name):
    me_ = bpy.data.meshes.new(name); bm_.to_mesh(me_); return me_
def decimated(bm_, name, target):
    me_ = to_mesh(bm_, name)
    tri_ = sum(len(pl.vertices) - 2 for pl in me_.polygons)
    o = bpy.data.objects.new(name, me_); coll.objects.link(o)
    dm = o.modifiers.new("Dec", 'DECIMATE'); dm.ratio = max(0.02, min(1.0, target / max(tri_, 1))); dm.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me_)
    return out
arm_tris = sum(len(f.verts) - 2 for f in arm.faces)
hel_keep = bmesh.new()
# helmet: decimate the shell, keep the small hard-surface pieces (crest, ear modules) as built
hel_tris = sum(len(f.verts) - 2 for f in hel.faces)
suit_target = BUDGET - arm_tris - HELMET_TRIS
low = bmesh.new()
hel_shell = hel.copy(); Ls_ = layers(hel_shell)
bmesh.ops.delete(hel_shell, geom=[v for v in hel_shell.verts if v[Ls_["hl"]] < 0.5], context='VERTS')
hel_parts = hel.copy(); Lp_ = layers(hel_parts)
bmesh.ops.delete(hel_parts, geom=[v for v in hel_parts.verts if v[Lp_["hl"]] > 0.5], context='VERTS')
parts_tris = sum(len(f.verts) - 2 for f in hel_parts.faces)
suit_target = BUDGET - arm_tris - HELMET_TRIS - parts_tris
for me_ in (decimated(suit, NAME + "_suitlow", suit_target), decimated(hel_shell, NAME + "_hellow", HELMET_TRIS),
            to_mesh(hel_parts, NAME + "_helparts"), to_mesh(arm, NAME + "_armlow")):
    low.from_mesh(me_); bpy.data.meshes.remove(me_)
suit.free(); arm.free(); hel.free(); hel_keep.free(); hel_shell.free(); hel_parts.free()
body = finish(NAME + "_LOD0", low, [mat("M_" + NAME, (0.5, 0.5, 0.5), 0.0, 0.5)], coll, smooth_angle=42, weighted=False)

# ------------------------------------------------------------------ UV + bakes
vl = bpy.context.view_layer
for o in vl.objects:
    o.select_set(False)
body.select_set(True); vl.objects.active = body
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0.0025)
bpy.ops.object.mode_set(mode='OBJECT')
TEX = ART + "/Characters/Textures"; os.makedirs(TEX, exist_ok=True)
RES = 2048
scene = bpy.context.scene
prev_engine = scene.render.engine
scene.render.engine = 'CYCLES'
try:
    scene.cycles.device = 'CPU'
except Exception:
    pass
if scene.world:
    scene.world.light_settings.distance = 0.1
lowmat = bpy.data.materials.get("BL_BakeLow") or bpy.data.materials.new("BL_BakeLow")
lowmat.use_nodes = True; lnt = lowmat.node_tree; lnt.nodes.clear()
ltex = lnt.nodes.new("ShaderNodeTexImage"); lnt.nodes.new("ShaderNodeOutputMaterial")
body.data.materials.clear(); body.data.materials.append(lowmat)
himat = bpy.data.materials.get("BL_BakeHigh") or bpy.data.materials.new("BL_BakeHigh")
himat.use_nodes = True; hnt = himat.node_tree; hnt.nodes.clear()
hat = hnt.nodes.new("ShaderNodeAttribute"); hat.attribute_type = 'GEOMETRY'
hem = hnt.nodes.new("ShaderNodeEmission"); hout = hnt.nodes.new("ShaderNodeOutputMaterial")
hnt.links.new(hat.outputs["Color"], hem.inputs["Color"]); hnt.links.new(hem.outputs[0], hout.inputs[0])
high.data.materials.clear(); high.data.materials.append(himat)
for o in vl.objects:
    o.select_set(False)
high.select_set(True); body.select_set(True); vl.objects.active = body
def bake(key, btype, data, attr_name=None, samples=1):
    img = bpy.data.images.get(key)
    if img is not None:
        bpy.data.images.remove(img)
    img = bpy.data.images.new(key, RES, RES, alpha=False, is_data=data)
    img.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    ltex.image = img; lnt.nodes.active = ltex
    if attr_name:
        hat.attribute_name = attr_name
    scene.cycles.samples = samples
    kw = dict(type=btype, use_selected_to_active=True, cage_extrusion=0.007, max_ray_distance=0.02, margin=8, use_clear=True)
    if btype == 'NORMAL':
        kw["normal_space"] = 'TANGENT'
    bpy.ops.object.bake(**kw)
    return img
def px(img):
    a = np.empty(RES * RES * 4, dtype=np.float32); img.pixels.foreach_get(a); return a.reshape(-1, 4)
def save(img, fname):
    pth = TEX + "/" + fname; img.filepath_raw = pth; img.file_format = 'PNG'; img.save(); return pth
img_n = bake("PS_Normal", 'NORMAL', True, samples=1)
img_ao = bake("PS_AO", 'AO', True, samples=24)
AO = px(img_ao)[:, 0:1]
files = {"Normal": save(img_n, TEXN + "_Normal.png")}
masks = {}
for mk in ("default", "apex"):
    set_color_attr("BL_Mat", mask_cols(mk))
    im = bake("PS_Mat_" + mk, 'EMIT', True, "BL_Mat")
    a = px(im); out = np.zeros_like(a)
    out[:, 0] = a[:, 0]; out[:, 1] = AO[:, 0]; out[:, 2] = a[:, 2]; out[:, 3] = a[:, 1]
    mi = bpy.data.images.new("PS_MaskMap_" + mk, RES, RES, alpha=True, is_data=True)
    mi.colorspace_settings.name = 'Non-Color'; mi.alpha_mode = 'CHANNEL_PACKED'
    mi.pixels.foreach_set(out.ravel())
    fn = TEXN + "_MaskMap.png" if mk == "default" else TEXN + "_ApexWarden_MaskMap.png"
    files["MaskMap_" + mk] = save(mi, fn); masks[mk] = mi
skin_imgs = {}
for sid, sk in SK.items():
    col, emi = skin_cols(sk)
    set_color_attr("BL_Col", col)
    ib = bake("PS_Col_" + sid, 'EMIT', False, "BL_Col")
    a = px(ib); a[:, :3] *= (0.75 + 0.25 * AO); ib.pixels.foreach_set(a.ravel())
    set_color_attr("BL_Emit", np.clip(emi, 0, 1))
    ie = bake("PS_Emit_" + sid, 'EMIT', False, "BL_Emit")
    if sid == "Recruit":
        files["BaseColor"] = save(ib, TEXN + "_BaseColor.png"); files["Emission"] = save(ie, TEXN + "_Emission.png")
    files[sid + "_BaseColor"] = save(ib, TEXN + "_" + sid + "_BaseColor.png")
    files[sid + "_Emission"] = save(ie, TEXN + "_" + sid + "_Emission.png")
    skin_imgs[sid] = (ib, ie)
scene.render.engine = prev_engine
bpy.data.objects.remove(high, do_unlink=True); bpy.data.meshes.remove(hi_me)

# final material
fm = bpy.data.materials.get("M_" + NAME) or bpy.data.materials.new("M_" + NAME)
fm.use_nodes = True; nt = fm.node_tree; nt.nodes.clear()
bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); out = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(bsdf.outputs[0], out.inputs[0])
tb = nt.nodes.new("ShaderNodeTexImage"); te = nt.nodes.new("ShaderNodeTexImage"); tm = nt.nodes.new("ShaderNodeTexImage")
tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img_n
nmap = nt.nodes.new("ShaderNodeNormalMap"); sep = nt.nodes.new("ShaderNodeSeparateColor")
inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
nt.links.new(tb.outputs["Color"], bsdf.inputs["Base Color"]); nt.links.new(tm.outputs["Color"], sep.inputs[0])
nt.links.new(sep.outputs[0], bsdf.inputs["Metallic"]); nt.links.new(tm.outputs["Alpha"], inv.inputs[1])
nt.links.new(inv.outputs[0], bsdf.inputs["Roughness"]); nt.links.new(te.outputs["Color"], bsdf.inputs["Emission Color"])
nt.links.new(tn.outputs["Color"], nmap.inputs["Color"]); nt.links.new(nmap.outputs[0], bsdf.inputs["Normal"])
def use_skin(sid):
    tb.image, te.image = skin_imgs[sid]
    tm.image = masks[SK[sid].get("mask", "default")]
    bsdf.inputs["Emission Strength"].default_value = 4.0
use_skin("Recruit")
body.data.materials.clear(); body.data.materials.append(fm)

# ------------------------------------------------------------------ split off the crest as its own child mesh
def split(src, keep_crest, name):
    me_ = src.data.copy(); me_.name = name
    bm_ = bmesh.new(); bm_.from_mesh(me_)
    cl = bm_.verts.layers.float.get("crest")
    bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if (sum(v[cl] for v in f.verts) / len(f.verts) > 0.5) != keep_crest], context='FACES')
    bmesh.ops.delete(bm_, geom=[v for v in bm_.verts if not v.link_faces], context='VERTS')
    bm_.to_mesh(me_); bm_.free()
    o = bpy.data.objects.new(name, me_); coll.objects.link(o)
    return o
crest = split(body, True, NAME + "_Crest")
lod0 = split(body, False, NAME + "_LOD0")
bpy.data.objects.remove(body, do_unlink=True)
lod0.name = NAME + "_LOD0"; lod0.data.name = NAME + "_LOD0"

# ------------------------------------------------------------------ rig + weights
arm_data = bpy.data.armatures.new(NAME + "_Rig")
rig = bpy.data.objects.new(NAME + "_Rig", arm_data); coll.objects.link(rig)
for o in vl.objects:
    o.select_set(False)
rig.select_set(True); vl.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = {}
for n, (h, t, p) in B.items():
    b = arm_data.edit_bones.new(n); b.head, b.tail, b.roll = h, t, 0.0; eb[n] = b
for n, (h, t, p) in B.items():
    if p:
        eb[n].parent = eb[p]; eb[n].use_connect = (B[p][1] - h).length < 1e-4
bpy.ops.object.mode_set(mode='OBJECT')
def weight(obj):
    groups = {n: obj.vertex_groups.new(name=n) for n in BN}
    me_ = obj.data
    Pl = np.array([tuple(v.co) for v in me_.vertices])
    rb = np.empty(len(Pl), dtype=np.int32); me_.attributes["rb"].data.foreach_get("value", rb)
    Dm = bone_dist_matrix(Pl)
    order = np.argsort(Dm, axis=1)[:, :3]
    for vi in range(len(Pl)):
        if rb[vi] > 0:
            groups[BN[rb[vi] - 1]].add([vi], 1.0, 'REPLACE'); continue
        ds = Dm[vi, order[vi]]
        ws = 1.0 / np.maximum(ds, 0.008) ** 3; ws /= ws.sum()
        for j, w in zip(order[vi], ws):
            if w > 0.02:
                groups[BN[j]].add([vi], float(w), 'REPLACE')
    mod = obj.modifiers.new("Armature", 'ARMATURE'); mod.object = rig
    obj.parent = rig
weight(lod0); weight(crest)

# ------------------------------------------------------------------ LOD1 / LOD2
lods = [lod0]
for li, ratio in ((1, 0.5), (2, 0.2)):
    me_ = lod0.data.copy()
    o = bpy.data.objects.new("tmp_lod", me_); coll.objects.link(o)
    if len(o.vertex_groups) == 0:
        for g in lod0.vertex_groups:
            o.vertex_groups.new(name=g.name)
    dm = o.modifiers.new("Dec", 'DECIMATE'); dm.ratio = ratio; dm.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    lme = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me_)
    lme.name = NAME + "_LOD%d" % li
    lo = bpy.data.objects.new(lme.name, lme); coll.objects.link(lo)
    if len(lo.vertex_groups) == 0:
        for g in lod0.vertex_groups:
            lo.vertex_groups.new(name=g.name)
    m2 = lo.modifiers.new("Armature", 'ARMATURE'); m2.object = rig
    lo.parent = rig
    lods.append(lo)

# ------------------------------------------------------------------ sockets
def socket(name, bone, pos, rot3=None):
    e = bpy.data.objects.new(name, None); e.empty_display_type = 'ARROWS'; e.empty_display_size = 0.08
    coll.objects.link(e)
    e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = bone
    vl.update()
    M = (rot3 or Matrix.Identity(3)).to_4x4(); M.translation = pos
    e.matrix_world = M
    return e
socks = []
for n, sd in (("Right", -1), ("Left", 1)):
    hb_ = B[n + "Hand"]
    dirh = (hb_[1] - hb_[0]).normalized()
    palm_n = Vector((-sd, 0, 0)); palm_n = (palm_n - dirh * palm_n.dot(dirh)).normalized()
    pos = hb_[0] + (hb_[1] - hb_[0]) * 0.75 + palm_n * 0.025
    Yv = dirh; Zv = palm_n; Xv = Yv.cross(Zv).normalized()
    socks.append(socket("Socket_Weapon_" + n[0], n + "Hand", pos, Matrix((Xv, Yv, Zv)).transposed()))
bp, bX, bY, bZ = BACK_SOCKET
socks.append(socket("Socket_Back", "Chest", bp, Matrix((bX, bY, bZ)).transposed()))

# ------------------------------------------------------------------ renders
lt = [sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o in lods]
crest_tris = sum(len(pl.vertices) - 2 for pl in crest.data.polygons)
for o in lods[1:]:
    o.hide_render = True
LB = LOG_BLENDER + "/" + NAME
st = Stage(NAME, coll, [lod0, crest])
R_ = {}
use_skin("Recruit"); crest.hide_render = True
R_["beauty"] = st.shoot(LB + ".png", yaw_deg=-30, pitch_deg=8, zoom=0.9)
R_["front"] = st.shoot(LB + "_front.png", yaw_deg=0, pitch_deg=4, zoom=0.92)
R_["back"] = st.shoot(LB + "_back.png", yaw_deg=180, pitch_deg=4, zoom=0.92)
R_["side"] = st.shoot(LB + "_side.png", yaw_deg=90, pitch_deg=4, zoom=0.92)
R_["turntable"] = st.turntable(LB + "_turntable.png", views=(-30, 60, 150, 240), pitch=6, zoom=0.95)
hc_ = HEADP((0, -0.01, 0.08))
R_["helmet"] = st.shoot(LB + "_helmet_closeup.png", yaw_deg=-32, pitch_deg=6, res=(960, 720), dist=0.75, target=hc_)
th_ = []
for n, yw in (("Right", -70), ("Left", 70)):
    hb_ = B[n + "Hand"]
    th_.append(st.shoot(LB + "_hand_%s_tmp.png" % n, yaw_deg=yw, pitch_deg=10, res=(800, 720), dist=0.5,
                        target=hb_[0].lerp(hb_[1], 0.8)))
R_["hands"] = stitch(th_, LB + "_hands.png", cols=2)
for p_ in th_:
    os.remove(p_)
tiles = []
for sid, sk in SK.items():
    use_skin(sid); crest.hide_render = not sk.get("crest", False)
    tiles.append(st.shoot(LB + "_skin_%s_tmp.png" % sid, yaw_deg=-25, pitch_deg=6, res=(420, 720), zoom=0.9))
R_["skins"] = stitch(tiles, LB + "_skins_lineup.png", cols=6)
for p_ in tiles:
    os.remove(p_)
use_skin("Recruit"); crest.hide_render = False
use_skin("ApexWarden")
R_["apex"] = st.shoot(LB + "_apex_helmet.png", yaw_deg=-32, pitch_deg=6, res=(960, 720), dist=0.75, target=hc_)
use_skin("Recruit"); crest.hide_render = False
st.cleanup()

# ------------------------------------------------------------------ export + skins json
path = ART + "/Characters/" + NAME + ".fbx"
for o in vl.objects:
    o.select_set(False)
for o in [rig, crest] + lods + socks:
    o.hide_render = False
    o.select_set(True)
vl.objects.active = rig
bpy.ops.export_scene.fbx(
    filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH', 'EMPTY'},
    apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False,
    mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X',
    armature_nodetype='NULL', use_armature_deform_only=True, bake_anim=False, use_tspace=True, path_mode='RELATIVE')
rel_t = lambda k: "Textures/" + os.path.basename(files[k])
js = {"note": "Character skins for SK_Player_Soldier (HDRP Lit). All skins share the mesh, UVs and the Normal map. "
              "maskMap uses the HDRP layout (R metallic, G AO, B detail mask, A smoothness). Paths are relative to Art/Models/Characters. "
              "emissionIntensity multiplies the emission map; the visor is in the emission map so it can be animated.",
      "mesh": NAME, "lods": [o.name for o in lods], "crestMesh": crest.name,
      "sockets": ["Socket_Weapon_R", "Socket_Weapon_L", "Socket_Back"],
      "shared": {"normal": rel_t("Normal"), "maskMap": rel_t("MaskMap_default")},
      "default": "Recruit", "skins": []}
for sid, sk in SK.items():
    js["skins"].append({"id": sid, "displayName": sk["name"], "rarity": sk["rarity"],
                        "baseColor": rel_t(sid + "_BaseColor"), "emission": rel_t(sid + "_Emission"),
                        "maskMap": rel_t("MaskMap_apex") if sk.get("mask") == "apex" else rel_t("MaskMap_default"),
                        "normal": rel_t("Normal"), "emissionIntensity": sk["light"][1],
                        "lightColor": list(sk["light"][0]), "visorColor": list(sk["visor"][0]),
                        "showCrest": bool(sk.get("crest", False)),
                        "slotColors": {SLOTN[i]: list(sk["col"][i]) for i in range(10)}})
jp = ART + "/Characters/CharacterSkins.json"
with open(jp, "w", encoding="utf-8") as f_:
    json.dump(js, f_, indent=2)
height = max(v.co.z for v in lod0.data.vertices) - min(v.co.z for v in lod0.data.vertices)
result = {"lod_tris": lt, "crest_tris": crest_tris, "high_tris": hi_tris, "armor_tris": arm_tris, "height_m": round(height, 3),
          "fbx": rel(path), "json": rel(jp), "textures": sorted(os.path.basename(p) for p in files.values()),
          "renders": {k: rel(v) for k, v in R_.items()}}
