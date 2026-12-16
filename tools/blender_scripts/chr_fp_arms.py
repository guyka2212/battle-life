# md: SK_FP_Arms - first-person arms (gloved armoured hands, forearms with plates and bracers, sleeves past the elbow).
# Own rig: FP_Root at the camera (eye) -> Left/Right UpperArm, LowerArm, Hand, 5 fingers x 3 bones; Prop_Mag (non-deform,
# carries the weapon's magazine during reloads); sockets Socket_Camera (eye, child of FP_Root) and Socket_Weapon (child of
# RightHand: put the SM_Wpn_* root there with an identity local transform). Unity: camera looks +Z, Y up, metres.
# Blender: camera at the origin looking -Y, up +Z.
# Hands are placed on md's guns through the shared hand frames in _bl_fp_grips.py (also exported as Socket_Grip_R/L on
# every weapon FBX); arms are solved with analytic 2-bone IK every frame, fingers keyed per grip.
# Textures (HDRP): T_FP_Arms_<Skin>_BaseColor / _Emission per character skin, shared _MaskMap (R metal, G AO, B detail,
# A smoothness), _Normal, _TeamMask (R = armour accents to tint per team, G = accent lights to tint per team).
# Clips (30 fps, in place; Idle/Walk loop): A_FP_<W>_Idle, _Walk, _Fire, _Reload for W in Rifle, SMG, Shotgun, Pistol.
# Needs the four wpn_*.py builds in this Blender session.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_gait.py", encoding="utf-8").read())      # smooth, snap, bump
exec(open(D + "_bl_fp_grips.py", encoding="utf-8").read())  # GRIP_R, GRIP_L, hand_frame, PALM
import numpy as np

NAME = "SK_FP_Arms"
FPS = 30
scene = bpy.context.scene; vl = bpy.context.view_layer
scene.render.fps = FPS; scene.render.fps_base = 1.0
coll = begin("BL_" + NAME)
CHAR = ART + "/Characters"; TEXD = CHAR + "/Textures"; ANIM = ART.replace("/Models", "/Animations")
RX90 = Matrix.Rotation(math.radians(90), 4, 'X')

WEAPONS = {   # clip key -> weapon object, hip placement (camera space: pos, yaw, pitch, roll), ADS eye distance
    "Rifle": dict(obj="SM_Wpn_AssaultRifle", hip=((-0.12, -0.17, -0.168), 2.0, 1.0, 4.0), ads=0.19, fire_n=5, kick=(0.028, 3.0)),
    "SMG": dict(obj="SM_Wpn_SMG", hip=((-0.12, -0.24, -0.16), 2.5, 1.0, 4.0), ads=0.17, fire_n=4, kick=(0.02, 2.2)),
    "Shotgun": dict(obj="SM_Wpn_Shotgun", hip=((-0.12, -0.17, -0.172), 2.0, 1.0, 4.0), ads=0.2, fire_n=6, kick=(0.05, 6.5)),
    "Pistol": dict(obj="SM_Wpn_Pistol", hip=((-0.075, -0.34, -0.145), 3.0, 1.0, 3.0), ads=0.3, fire_n=5, kick=(0.022, 7.0)),
}


def place(pos, yaw=0.0, pitch=0.0, roll=0.0):
    return (Matrix.Translation(pos) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(pitch), 4, 'X')
            @ Matrix.Rotation(math.radians(roll), 4, 'Y'))


def hip_matrix(w):
    p, y, pi, r = WEAPONS[w]["hip"]
    return place(Vector(p), y, pi, r)


def ads_matrix(w):
    body = bpy.data.objects[WEAPONS[w]["obj"]]
    ads = [c for c in body.children if c.name.startswith("Socket_ADS")][0].matrix_local.translation
    return Matrix.Translation(Vector((0, -WEAPONS[w]["ads"], 0)) - ads)


# ====================================================================== skeleton
SH = {"Left": Vector((0.15, -0.02, -0.23)), "Right": Vector((-0.18, 0.04, -0.235))}
L1, L2 = 0.32, 0.3
SX = {"Left": 1.0, "Right": -1.0}
THUMB_SIDE = {"Left": 1.0, "Right": -1.0}          # thumb on hand-local +X (left hand) / -X (right hand)
FING = {  # name: (knuckle x (times thumb side), knuckle y, spread deg (times thumb side), segment lengths, width)
    "Index": (0.028, 0.088, 4.0, (0.042, 0.026, 0.022), 0.0205),
    "Middle": (0.009, 0.092, 0.0, (0.046, 0.029, 0.023), 0.021),
    "Ring": (-0.01, 0.089, -4.0, (0.043, 0.027, 0.022), 0.0198),
    "Pinky": (-0.028, 0.081, -9.0, (0.034, 0.021, 0.019), 0.0178),
}
THUMB = ((0.03, 0.02, -0.016), (0.6, 0.7, -0.38), (0.042, 0.032, 0.026), 0.022)
SEGN = ("Proximal", "Intermediate", "Distal")


def ik2(H, A, l1, l2, hint):
    u = A - H; dist = u.length
    dd = max(abs(l1 - l2) + 1e-4, min(dist, (l1 + l2) * 0.9995)); un = u / dist
    w = (hint - un * hint.dot(un)).normalized()
    a = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd); h = math.sqrt(max(0.0, l1 * l1 - a * a))
    K = H + un * a + w * h; Aa = H + un * dd
    n = un.cross(w).normalized()
    mats = []
    for head, tail in ((H, K), (K, Aa)):
        Y = (tail - head).normalized(); X = (n - Y * n.dot(Y)).normalized(); Z = X.cross(Y)
        M = Matrix((X, Y, Z)).transposed().to_4x4(); M.translation = head
        mats.append(M)
    return mats[0], mats[1], (A - Aa).length


def frame_from(Y, Zhint, head):
    Y = Y.normalized(); Z = (Zhint - Y * Zhint.dot(Y)).normalized(); X = Y.cross(Z)
    M = Matrix((X, Y, Z)).transposed().to_4x4(); M.translation = head
    return M


def finger_rest(side, Mh):
    """rest frames (armature space) of the 15 finger bones given the hand frame."""
    t = THUMB_SIDE[side]
    out = {}
    R = Mh.to_3x3()
    for fn, (kx, ky, spread, lens, wd) in FING.items():
        d = Matrix.Rotation(math.radians(spread * t), 3, 'Z') @ Vector((0, 1, 0))
        p = Mh @ Vector((kx * t, ky, -0.004))
        for i, L in enumerate(lens):
            M = frame_from(R @ d, R @ Vector((0, 0, 1)), p)
            out[side + fn + SEGN[i]] = (M, L, wd)
            p = p + (R @ d) * L
    (bx, by, bz), dv, lens, wd = THUMB
    d = Vector((dv[0] * t, dv[1], dv[2])).normalized()
    p = Mh @ Vector((bx * t, by, bz))
    for i, L in enumerate(lens):
        M = frame_from(R @ d, R @ Vector((0, 0, 1)), p)
        out[side + "Thumb" + SEGN[i]] = (M, L, wd)
        p = p + (R @ d) * L
    return out


HINT = {"Left": Vector((0.75, 0.1, -1.0)), "Right": Vector((-0.75, 0.1, -1.0))}


def arm_pose(side, Mhand):
    U, F, err = ik2(SH[side], Mhand.translation, L1, L2, HINT[side])
    return U, F, err


# rest pose = rifle at the hip, fingers straight
W0 = hip_matrix("Rifle")
REST = {}
hands0 = {"Right": W0 @ GRIP_R, "Left": W0 @ GRIP_L["SM_Wpn_AssaultRifle"]}
for side in ("Left", "Right"):
    U, F, _ = arm_pose(side, hands0[side])
    REST[side + "UpperArm"] = (U, L1, None)
    REST[side + "LowerArm"] = (F, L2, None)
    REST[side + "Hand"] = (hands0[side], 0.09, None)
    REST.update(finger_rest(side, hands0[side]))
ar_body = bpy.data.objects["SM_Wpn_AssaultRifle"]; ar_mag = bpy.data.objects["SM_Wpn_AssaultRifle_Mag"]
MAG0 = W0 @ ar_mag.matrix_local
PARENT = {"FP_Root": None, "Prop_Mag": "FP_Root"}
for side in ("Left", "Right"):
    PARENT[side + "UpperArm"] = "FP_Root"; PARENT[side + "LowerArm"] = side + "UpperArm"; PARENT[side + "Hand"] = side + "LowerArm"
    for fn in list(FING) + ["Thumb"]:
        PARENT[side + fn + "Proximal"] = side + "Hand"
        PARENT[side + fn + "Intermediate"] = side + fn + "Proximal"
        PARENT[side + fn + "Distal"] = side + fn + "Intermediate"

arm_data = bpy.data.armatures.get(NAME + "_Rig") or bpy.data.armatures.new(NAME + "_Rig")
rig = bpy.data.objects.new(NAME + "_Rig", arm_data); coll.objects.link(rig)
for o in vl.objects:
    o.select_set(False)
vl.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm_data.edit_bones
for b in list(eb):
    eb.remove(b)
def add_bone(name, M, L, deform=True):
    b = eb.new(name); b.head = (0, 0, 0); b.tail = (0, L, 0); b.matrix = M; b.length = L; b.use_deform = deform
    return b
add_bone("FP_Root", Matrix.Identity(4), 0.05)
add_bone("Prop_Mag", MAG0, 0.05, deform=False)
order = ["UpperArm", "LowerArm", "Hand"] + [fn + s for fn in list(FING) + ["Thumb"] for s in SEGN]
for side in ("Left", "Right"):
    for k in order:
        M, L, _ = REST[side + k]
        add_bone(side + k, M, L)
for n, p in PARENT.items():
    if p:
        eb[n].parent = eb[p]
        eb[n].use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')
BONES = rig.data.bones
RESTM = {b.name: b.matrix_local.copy() for b in BONES}

# ====================================================================== mesh
SLOTN = ["Suit", "ArmorA", "ArmorB", "Frame", "Rubber", "Visor", "Light", "Webbing", "Trim", "Glove"]
SUIT, ARMA, ARMB, FRAME, RUBBER, VISOR, LIGHT, WEB, TRIM, GLOVE = range(10)


def tube(mb, ys, rs, seg, mi, sx=1.0, sz=1.0, cap=(True, True), arc=None, thick=0.0, ox=0.0, oz=0.0):
    """ring-swept tube along local Y. arc=(a0,a1) radians around Y measured from +X toward +Z -> open shell, closed by
    `thick` (inner radius = r - thick) into a solid plate."""
    bm = mb.bm
    full = arc is None
    if full:
        angs = [2 * math.pi * i / seg for i in range(seg)]
    else:
        angs = [arc[0] + (arc[1] - arc[0]) * i / seg for i in range(seg + 1)]
    def ring(y, r):
        return [bm.verts.new((ox + math.cos(a) * r * sx, y, oz + math.sin(a) * r * sz)) for a in angs]
    outer = [ring(y, r) for y, r in zip(ys, rs)]
    faces = []
    n = len(angs)
    def bridge(A, B, flip=False):
        m = n if full else n - 1
        for i in range(m):
            j = (i + 1) % n
            q = (A[i], A[j], B[j], B[i]) if not flip else (A[i], B[i], B[j], A[j])
            faces.append(bm.faces.new(q))
    for k in range(len(ys) - 1):
        bridge(outer[k], outer[k + 1])
    if full:
        if cap[0]:
            faces.append(bm.faces.new(outer[0][::-1]))
        if cap[1]:
            faces.append(bm.faces.new(outer[-1]))
    else:
        inner = [ring(y, r - thick) for y, r in zip(ys, rs)]
        for k in range(len(ys) - 1):
            bridge(inner[k], inner[k + 1], flip=True)
        for k in range(len(ys) - 1):            # side walls
            for e, (a, b) in enumerate(((0, 0), (n - 1, n - 1))):
                q = (outer[k][a], inner[k][a], inner[k + 1][a], outer[k + 1][a])
                faces.append(bm.faces.new(q if e == 0 else q[::-1]))
        for k, flip in ((0, True), (len(ys) - 1, False)):   # end walls
            for i in range(n - 1):
                q = (outer[k][i], outer[k][i + 1], inner[k][i + 1], inner[k][i])
                faces.append(bm.faces.new(q[::-1] if flip else q))
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    for f in faces:
        f.material_index = mi
    return faces


def part_upper(L):
    m = MB()
    tube(m, [-0.02, 0.1, 0.2, L + 0.015], [0.058, 0.056, 0.052, 0.049], 28, SUIT, sz=0.94)
    for y in (0.1, 0.2):                                     # fabric seams
        tube(m, [y - 0.004, y + 0.004], [0.0575 - (y > 0.15) * 0.004, 0.0575 - (y > 0.15) * 0.004], 20, WEB, sz=0.94)
    return m


def part_fore(L):
    m = MB()
    tube(m, [-0.025, 0.04, 0.14, 0.23, L + 0.005], [0.05, 0.048, 0.044, 0.037, 0.033], 28, SUIT, sz=0.92)
    # elbow pad on the elbow side (+Z), forearm plate on the top (-Z, seen by the camera), lit strip, bracer
    tube(m, [-0.03, 0.0, 0.045], [0.054, 0.058, 0.054], 8, ARMB, arc=(math.radians(25), math.radians(155)), thick=0.008, sz=0.95)
    tube(m, [0.05, 0.1, 0.16, 0.215], [0.054, 0.053, 0.049, 0.045], 10, ARMA, arc=(math.radians(195), math.radians(345)),
         thick=0.007, sz=0.92)
    tube(m, [0.07, 0.2], [0.0575, 0.049], 2, LIGHT, arc=(math.radians(262), math.radians(278)), thick=0.004, sz=0.92)
    tube(m, [0.06, 0.205], [0.056, 0.047], 3, FRAME, arc=(math.radians(200), math.radians(212)), thick=0.004, sz=0.92)
    tube(m, [0.06, 0.205], [0.056, 0.047], 3, FRAME, arc=(math.radians(328), math.radians(340)), thick=0.004, sz=0.92)
    tube(m, [0.212, 0.222, 0.255, 0.265], [0.04, 0.0445, 0.042, 0.038], 20, FRAME, sz=0.9)          # bracer cuff
    m.box((0, 0.238, -0.045), (0.03, 0.026, 0.012), TRIM, bevel=0.003)                            # cuff module
    m.box((0, 0.238, -0.0515), (0.018, 0.014, 0.003), LIGHT)
    return m


def part_hand():
    m = MB()
    tube(m, [-0.03, 0.0, 0.02], [0.034, 0.032, 0.03], 16, GLOVE, sz=0.75)                            # glove wrist
    m.box((0, 0.05, -0.004), (0.084, 0.09, 0.03), GLOVE, bevel=0.009, seg=2)                         # palm
    m.box((0, 0.047, 0.013), (0.068, 0.058, 0.008), ARMB, bevel=0.003, seg=1)                        # back plate
    m.box((0, 0.084, 0.012), (0.082, 0.016, 0.012), FRAME, bevel=0.004, seg=1)                       # knuckle guard
    m.box((0, 0.047, -0.02), (0.06, 0.06, 0.004), RUBBER, bevel=0.0015)                              # palm grip pad
    m.box((0, 0.012, 0.02), (0.05, 0.016, 0.006), TRIM, bevel=0.002)                                 # strap buckle
    return m


def part_finger(L, wd, distal):
    m = MB()
    r = wd / 2
    ys = [-0.004, L * 0.12, L * 0.5, L * 0.88, L + (0.004 if not distal else 0.0)]
    rs = [r * 0.9, r, r * 0.97, r * 0.92, r * (0.6 if distal else 0.85)]
    tube(m, ys, rs, 14, GLOVE, sz=0.88)
    if distal:
        tube(m, [L, L + 0.006], [r * 0.6, r * 0.2], 14, GLOVE, sz=0.88, cap=(False, True))
    m.box((0, L * 0.5, r * 0.82), (wd * 0.78, L * 0.62, 0.0035), ARMB, bevel=0.0012)                 # dorsal plate
    return m


LIM = []
groups = []
main = bmesh.new()
dl = main.verts.layers.deform.verify()
def add_part(mb, bone):
    M = RESTM[bone]
    bmesh.ops.transform(mb.bm, matrix=M, verts=mb.bm.verts)
    tmpme = bpy.data.meshes.new("_fp_tmp"); mb.bm.to_mesh(tmpme); mb.bm.free()
    n0 = len(main.verts)
    main.from_mesh(tmpme); bpy.data.meshes.remove(tmpme)
    main.verts.ensure_lookup_table()
    if bone not in groups:
        groups.append(bone)
    gi = groups.index(bone)
    for v in main.verts[n0:]:
        v[dl][gi] = 1.0
for side in ("Left", "Right"):
    add_part(part_upper(L1), side + "UpperArm")
    add_part(part_fore(L2), side + "LowerArm")
    add_part(part_hand(), side + "Hand")
    for fn in list(FING) + ["Thumb"]:
        for i, s in enumerate(SEGN):
            _, L, wd = REST[side + fn + s]
            add_part(part_finger(L, wd * (1.0 - 0.06 * i), i == 2), side + fn + s)

# swatch-atlas UVs: 4x4 cells, one per slot; faces keep a small world-scale box projection inside their cell
CELLS = 4
uvl = main.loops.layers.uv.verify()
rng = random.Random(7)
for f in main.faces:
    n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
    cs = [(l.vert.co.y, l.vert.co.z) if ax == 0 else (l.vert.co.x, l.vert.co.z) if ax == 1 else (l.vert.co.x, l.vert.co.y)
          for l in f.loops]
    cu = sum(c[0] for c in cs) / len(cs); cv = sum(c[1] for c in cs) / len(cs)
    mi = f.material_index
    cx, cy = (mi % CELLS + 0.5) / CELLS, (mi // CELLS + 0.5) / CELLS
    jx, jy = rng.uniform(-0.25, 0.25) / CELLS, rng.uniform(-0.25, 0.25) / CELLS
    for l, (u, v) in zip(f.loops, cs):
        du = max(-0.12, min(0.12, (u - cu) * 1.2)) / CELLS; dv = max(-0.12, min(0.12, (v - cv) * 1.2)) / CELLS
        l[uvl].uv = (cx + jx + du, cy + jy + dv)
fm = mat("M_" + NAME, (0.5, 0.5, 0.5), 0.0, 0.5)
mesh_obj = finish(NAME, main, [fm], coll, smooth_angle=45, weighted=False, keep_uv=True)
for g in groups:
    mesh_obj.vertex_groups.new(name=g)
mesh_obj.parent = rig
mod = mesh_obj.modifiers.new("Armature", 'ARMATURE'); mod.object = rig
TRIS = tris(mesh_obj)

# ====================================================================== textures
RES = 512
SK = {}
cs_path = CHAR + "/CharacterSkins.json"
for s_ in json.load(open(cs_path, encoding="utf-8"))["skins"]:
    SK[s_["id"]] = s_
MET = {SUIT: (0.0, 0.35), ARMA: (0.25, 0.58), ARMB: (0.6, 0.55), FRAME: (0.85, 0.5), RUBBER: (0.0, 0.2), VISOR: (0.3, 0.9),
       LIGHT: (0.0, 0.6), WEB: (0.0, 0.25), TRIM: (0.9, 0.62), GLOVE: (0.0, 0.32)}
yy, xx = np.mgrid[0:RES, 0:RES].astype(np.float32)
cell = (np.floor(xx / (RES / CELLS)) + CELLS * np.floor(yy / (RES / CELLS))).astype(np.int32)   # Blender rows: v up
nrng = np.random.default_rng(3)
def vnoise(scale):
    g = nrng.random((scale + 1, scale + 1)).astype(np.float32); g[-1, :] = g[0, :]; g[:, -1] = g[:, 0]
    fx = xx / RES * scale; fy = yy / RES * scale
    x0 = np.floor(fx).astype(int); y0 = np.floor(fy).astype(int); tx = fx - x0; ty = fy - y0
    tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty)
    a = g[y0, x0]; b = g[y0, x0 + 1]; c = g[y0 + 1, x0]; d = g[y0 + 1, x0 + 1]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty
grime = 0.55 * vnoise(8) + 0.3 * vnoise(32) + 0.15 * vnoise(128)
fine = vnoise(128)
def save_img(name, arr, data):
    im = bpy.data.images.get(name)
    if im is not None:
        bpy.data.images.remove(im)
    im = bpy.data.images.new(name, RES, RES, alpha=True, is_data=data)
    im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    if data:
        im.alpha_mode = 'CHANNEL_PACKED'
    im.pixels.foreach_set(arr.astype(np.float32).ravel())
    os.makedirs(TEXD, exist_ok=True)
    im.filepath_raw = TEXD + "/" + name + ".png"; im.file_format = 'PNG'; im.save()
    return im
def lin2srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)
cid = np.clip(cell, 0, 9)
valid = cell < 10
# mask map
met = np.array([MET[i][0] for i in range(10)], dtype=np.float32)[cid]
smo = np.array([MET[i][1] for i in range(10)], dtype=np.float32)[cid] - 0.12 * grime * np.isin(cid, [ARMA, ARMB, FRAME, TRIM])
det = np.isin(cid, [SUIT, WEB, GLOVE, RUBBER]).astype(np.float32)
ao = 0.82 + 0.18 * grime
mask = np.stack([met, ao, det, smo], -1)
files = {}
im_mask = save_img("T_FP_Arms_MaskMap", mask, True); files["MaskMap"] = rel(im_mask.filepath_raw)
# normal: fine fabric/glove grain, flat on hard plates
amp = np.where(np.isin(cid, [SUIT, GLOVE, WEB, RUBBER]), 0.35, 0.06)
gx = np.gradient(fine, axis=1) * RES / 128 * amp; gy = np.gradient(fine, axis=0) * RES / 128 * amp
nrm = np.stack([-gx, -gy, np.ones_like(gx)], -1); nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
im_n = save_img("T_FP_Arms_Normal", np.concatenate([nrm * 0.5 + 0.5, np.ones_like(gx)[..., None]], -1), True)
files["Normal"] = rel(im_n.filepath_raw)
team = np.stack([(cid == ARMA).astype(np.float32), (cid == LIGHT).astype(np.float32), np.zeros_like(gx), np.ones_like(gx)], -1)
team[~valid] = 0; team[..., 3] = 1
im_t = save_img("T_FP_Arms_TeamMask", team, True); files["TeamMask"] = rel(im_t.filepath_raw)
skin_imgs = {}
for sid, sk in SK.items():
    pal = np.array([sk["slotColors"][n] for n in SLOTN], dtype=np.float32)
    col = pal[cid] * (0.8 + 0.25 * grime[..., None])
    col = col * (1 - 0.18 * grime[..., None] * np.isin(cid, [GLOVE, SUIT])[..., None])
    emi = np.zeros_like(col)
    emi[cid == LIGHT] = np.array(sk["lightColor"], dtype=np.float32)
    a1 = np.ones(col.shape[:2] + (1,), dtype=np.float32)
    ib = save_img("T_FP_Arms_%s_BaseColor" % sid, np.concatenate([lin2srgb(col), a1], -1), False)
    ie = save_img("T_FP_Arms_%s_Emission" % sid, np.concatenate([lin2srgb(emi), a1], -1), False)
    files[sid] = {"baseColor": rel(ib.filepath_raw), "emission": rel(ie.filepath_raw), "emissionIntensity": 3.0}
    skin_imgs[sid] = (ib, ie)
# preview material
nt = fm.node_tree; nt.nodes.clear()
bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); out = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(bsdf.outputs[0], out.inputs[0])
tb = nt.nodes.new("ShaderNodeTexImage"); te = nt.nodes.new("ShaderNodeTexImage"); tmk = nt.nodes.new("ShaderNodeTexImage")
tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = im_n; tmk.image = im_mask
for t_ in (tb, te, tmk, tn):
    t_.interpolation = 'Closest'
nmap = nt.nodes.new("ShaderNodeNormalMap"); sep = nt.nodes.new("ShaderNodeSeparateColor")
inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
ems = nt.nodes.new("ShaderNodeMath"); ems.operation = 'MULTIPLY'
nt.links.new(tb.outputs["Color"], bsdf.inputs["Base Color"]); nt.links.new(tmk.outputs["Color"], sep.inputs[0])
nt.links.new(sep.outputs[0], bsdf.inputs["Metallic"]); nt.links.new(tmk.outputs["Alpha"], inv.inputs[1])
nt.links.new(inv.outputs[0], bsdf.inputs["Roughness"]); nt.links.new(te.outputs["Color"], bsdf.inputs["Emission Color"])
bsdf.inputs["Emission Strength"].default_value = 4.0
nt.links.new(tn.outputs["Color"], nmap.inputs["Color"]); nt.links.new(nmap.outputs[0], bsdf.inputs["Normal"])
tb.image, te.image = skin_imgs["Recruit"]

# ====================================================================== sockets
def bone_empty(name, bone, Mworld):
    e = bpy.data.objects.get(name)
    if e is not None:
        bpy.data.objects.remove(e, do_unlink=True)
    e = bpy.data.objects.new(name, None); coll.objects.link(e)
    e.empty_display_type = 'ARROWS'; e.empty_display_size = 0.05
    e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = bone
    vl.update()
    e.matrix_world = Mworld
    return e
for p in rig.pose.bones:
    p.rotation_mode = 'QUATERNION'; p.matrix_basis = Matrix.Identity(4)
vl.update()
sock_cam = bone_empty("Socket_Camera", "FP_Root", RX90.copy())
sock_w = bone_empty("Socket_Weapon", "RightHand", W0 @ RX90)
vl.update()

# ====================================================================== animation
CURL = {   # (proximal, intermediate, distal) degrees per finger
    "R_grip": {"Index": (22, 36, 20), "Middle": (84, 88, 42), "Ring": (86, 90, 44), "Pinky": (88, 86, 40), "Thumb": (14, 28, 22)},
    "L_support": {"Index": (48, 40, 24), "Middle": (55, 45, 28), "Ring": (58, 48, 28), "Pinky": (62, 50, 30), "Thumb": (12, 16, 10)},
    "L_foregrip": {"Index": (80, 84, 40), "Middle": (84, 88, 42), "Ring": (86, 88, 42), "Pinky": (88, 84, 40), "Thumb": (18, 24, 18)},
    "L_cup": {"Index": (58, 56, 30), "Middle": (60, 58, 32), "Ring": (62, 58, 32), "Pinky": (64, 56, 30), "Thumb": (6, 10, 6)},
    "L_open": {"Index": (10, 8, 4), "Middle": (12, 8, 4), "Ring": (14, 10, 6), "Pinky": (16, 12, 6), "Thumb": (4, 4, 2)},
    "L_mag": {"Index": (40, 50, 30), "Middle": (55, 60, 35), "Ring": (58, 62, 35), "Pinky": (60, 60, 35), "Thumb": (20, 30, 20)},
}
LPOSE = {"Rifle": "L_support", "SMG": "L_foregrip", "Shotgun": "L_support", "Pistol": "L_cup"}


def lerp_curl(a, b, w):
    return {k: tuple(a[k][i] + (b[k][i] - a[k][i]) * w for i in range(3)) for k in a}


def mlerp(A, B, w):
    la, qa, _ = A.decompose(); lb, qb, _ = B.decompose()
    return Matrix.Translation(la.lerp(lb, w)) @ qa.slerp(qb, w).to_matrix().to_4x4()


def pose_frame(Wm, Lhand, curlR, curlL, magM):
    """armature-space pose matrices -> local basis matrices for every bone."""
    Pm = {"FP_Root": Matrix.Identity(4), "Prop_Mag": magM}
    errs = []
    for side, Mh in (("Right", Wm @ GRIP_R), ("Left", Lhand)):
        U, F, e = arm_pose(side, Mh); errs.append(e)
        Pm[side + "UpperArm"] = U; Pm[side + "LowerArm"] = F
        Mh2 = Mh.copy(); Mh2.translation = F.translation + F.to_3x3() @ Vector((0, L2, 0))   # wrist = forearm tip
        Pm[side + "Hand"] = Mh2
    loc = {}
    for b in BONES:
        n = b.name
        if n in Pm:
            if b.parent is None:
                loc[n] = RESTM[n].inverted() @ Pm[n]
            else:
                pp = b.parent.name
                loc[n] = (Pm[pp] @ RESTM[pp].inverted() @ RESTM[n]).inverted() @ Pm[n]
        else:   # finger: pure curl about the bone's own X axis
            side = "Left" if n.startswith("Left") else "Right"
            rest_name = n[len(side):]
            fn = [f for f in list(FING) + ["Thumb"] if rest_name.startswith(f)][0]
            i = SEGN.index(rest_name[len(fn):])
            c = (curlR if side == "Right" else curlL)[fn][i]
            loc[n] = Matrix.Rotation(math.radians(-c), 4, 'X')
    return loc, max(errs)


def key_clip(name, frames):
    a_ = bpy.data.actions.get(name)
    if a_ is not None:
        bpy.data.actions.remove(a_)
    ad = rig.animation_data_create(); ad.action = None
    prev = {}
    for f, Ls in enumerate(frames):
        for bn, Bm in Ls.items():
            p = rig.pose.bones[bn]
            q = Bm.to_quaternion()
            if bn in prev and q.dot(prev[bn]) < 0:
                q.negate()
            prev[bn] = q
            p.rotation_quaternion = q; p.keyframe_insert("rotation_quaternion", frame=f, group=bn)
            if bn == "Prop_Mag":
                p.location = Bm.translation; p.keyframe_insert("location", frame=f, group=bn)
    act = ad.action; act.name = name; act.use_fake_user = True
    ad.action = None
    return act


def mag_grab_frame(w):
    """left-hand frame on the magazine (weapon space) + the magazine's weapon-space matrix."""
    body = bpy.data.objects[WEAPONS[w]["obj"]]; mag = bpy.data.objects[WEAPONS[w]["obj"] + "_Mag"]
    lo, hi = bbox_world([mag])
    c = (lo + hi) / 2
    if w == "Pistol":   # palm under the grip base
        Mh = hand_frame((c.x, c.y, lo.z - 0.004), (0.0, -1.0, 0.15), (0.0, 0.0, -1.0))
    else:               # palm on the magazine's left side, fingers down and around the front
        Mh = hand_frame((hi.x + 0.003, c.y, c.z + 0.01), (0.0, -0.35, -0.94), (1.0, 0.0, 0.0))
    return Mh, mag.matrix_local.copy()


def build_clips(w):
    cfg = WEAPONS[w]
    wobj = cfg["obj"]
    Lgrip = GRIP_L[wobj]
    Hip = hip_matrix(w)
    curlR = CURL["R_grip"]; curlL0 = CURL[LPOSE[w]]
    Mgrab, Mmag = mag_grab_frame(w)
    clips, errs = {}, {}
    # ---- idle 2.5 s
    n = 75; fr_ = []; e_ = 0.0
    for f in range(n + 1):
        p = 2 * math.pi * (f % n) / n
        Wm = Hip @ place(Vector((0.0015 * math.sin(p + 0.7), 0.002 * math.sin(p), 0.003 * math.sin(p))),
                         0.3 * math.sin(p + 1.2), 0.5 * math.sin(p + 0.5), 0.4 * math.sin(p + 2.0))
        loc, e = pose_frame(Wm, Wm @ Lgrip, curlR, curlL0, Wm @ Mmag); fr_.append(loc); e_ = max(e_, e)
    clips["A_FP_%s_Idle" % w] = fr_; errs["Idle"] = e_
    # ---- walk 1.0 s (matches the third-person walk cycle: one dip per step)
    n = 30; fr_ = []; e_ = 0.0
    for f in range(n + 1):
        t = (f % n) / n; p = 2 * math.pi * t
        dz = -0.0055 * (1 - math.cos(2 * p - 0.5)) * 0.5 - 0.002 * (bump(t, 0.14, 0.05) + bump(t, 0.64, 0.05))
        Wm = Hip @ place(Vector((0.008 * math.sin(p - 0.3), 0.003 * math.sin(2 * p), dz)),
                         0.9 * math.sin(p - 0.3), 0.6 * math.sin(2 * p - 0.8), 1.4 * math.sin(p - 0.6))
        loc, e = pose_frame(Wm, Wm @ Lgrip, curlR, curlL0, Wm @ Mmag); fr_.append(loc); e_ = max(e_, e)
    clips["A_FP_%s_Walk" % w] = fr_; errs["Walk"] = e_
    # ---- fire (kick back + muzzle climb, trigger squeeze, recover; ends on the first frame)
    n = cfg["fire_n"]; back, climb = cfg["kick"]; fr_ = []; e_ = 0.0
    for f in range(n + 1):
        k = f / n
        env = (k / 0.25) if k < 0.25 else max(0.0, 1 - (k - 0.25) / 0.75) ** 2
        env = 0.0 if f == n else env
        Wm = Hip @ place(Vector((0.0, back * env, 0.004 * env)), 0.0, climb * env, 0.6 * env)
        cr = dict(curlR); cr["Index"] = tuple(v + 14 * (1.0 if 0 < f < n - 1 else 0.0) for v in curlR["Index"])
        loc, e = pose_frame(Wm, Wm @ Lgrip, cr, curlL0, Wm @ Mmag); fr_.append(loc); e_ = max(e_, e)
    clips["A_FP_%s_Fire" % w] = fr_; errs["Fire"] = e_
    # ---- reload ~2 s: tilt in, grab mag, pull, drop out of view, bring new mag, insert, slap, back to the hold
    n = 54 if w == "Pistol" else 60
    s = n / 60.0
    K = lambda x: round(x * s)
    tilt = place(Vector((-0.07, -0.02, 0.05)), -12.0, 10.0, 34.0) if w != "Pistol" else place(Vector((0.05, 0.06, 0.03)), 6.0, 18.0, -12.0)
    wkeys = [(0, Matrix.Identity(4)), (K(10), tilt), (K(46), tilt),
             (K(49), tilt @ place(Vector((0, 0, 0.012)), 0, 3.0, 0)), (K(52), tilt), (K(60), Matrix.Identity(4))]
    OFF = Vector((0.03, -0.22, -0.6))                    # out of view below the camera
    down = Matrix.Translation((0, 0, -0.07))
    lkeys = [(0, "grip"), (K(9), "grab"), (K(13), "grab"), (K(18), "pulled"), (K(28), "off"), (K(35), "off"),
             (K(41), "below"), (K(46), "grab"), (K(49), "slap"), (K(52), "grab"), (K(58), "grip"), (K(60), "grip")]
    ckeys = {"grip": curlL0, "grab": CURL["L_mag"], "pulled": CURL["L_mag"], "off": CURL["L_mag"], "below": CURL["L_mag"],
             "slap": CURL["L_open"]}
    detach, attach = K(13), K(46)
    def wmat(f):
        for (fa, A), (fb, B) in zip(wkeys, wkeys[1:]):
            if fa <= f <= fb:
                return Hip @ mlerp(A, B, smooth((f - fa) / max(1, fb - fa)))
        return Hip
    def lmat(tag, Wm):
        if tag == "grip":
            return Wm @ Lgrip
        if tag == "grab":
            return Wm @ Mgrab
        if tag == "slap":
            return Wm @ Matrix.Translation((0, 0, 0.012)) @ Mgrab
        if tag == "pulled":
            return Wm @ down @ Mgrab
        if tag == "below":
            return Wm @ Matrix.Translation((0, 0, -0.09)) @ Mgrab
        return Matrix.Translation(OFF) @ (Wm @ Mgrab).to_quaternion().to_matrix().to_4x4() @ Matrix.Rotation(math.radians(40), 4, 'X')
    fr_ = []; e_ = 0.0
    mag_in_hand = None
    for f in range(n + 1):
        Wm = wmat(f)
        for (fa, ta), (fb, tb_) in zip(lkeys, lkeys[1:]):
            if fa <= f <= fb:
                wgt = smooth((f - fa) / max(1, fb - fa))
                Lh = mlerp(lmat(ta, Wm), lmat(tb_, Wm), wgt)
                cl = lerp_curl(ckeys[ta], ckeys[tb_], wgt)
                break
        if f == detach:
            mag_in_hand = Lh.inverted() @ (Wm @ Mmag)
        magM = (Lh @ mag_in_hand) if (mag_in_hand is not None and detach <= f < attach) else (Wm @ Mmag)
        loc, e = pose_frame(Wm, Lh, curlR, cl, magM); fr_.append(loc); e_ = max(e_, e)
    clips["A_FP_%s_Reload" % w] = fr_; errs["Reload"] = e_
    return clips, {k: round(v, 4) for k, v in errs.items()}, dict(detach=detach, attach=attach, frames=n)


# ====================================================================== renders
def fp_render(w, act_name, frame, path, ads=False, res=(960, 540)):
    """first-person shot from Socket_Camera (vertical FOV 78) with the weapon on Socket_Weapon."""
    cfg = WEAPONS[w]
    body = bpy.data.objects[cfg["obj"]]; mag = bpy.data.objects[cfg["obj"] + "_Mag"]
    gun = body.copy(); coll.objects.link(gun); gmag = mag.copy(); coll.objects.link(gmag)
    gun.parent = sock_w; gun.matrix_parent_inverse = Matrix.Identity(4); gun.matrix_basis = RX90.inverted()
    gmag.parent = gun; gmag.matrix_parent_inverse = Matrix.Identity(4); gmag.matrix_basis = mag.matrix_local.copy()
    ad = rig.animation_data_create(); ad.action = bpy.data.actions[act_name]
    scene.frame_set(frame); vl.update()
    shift = Matrix.Identity(4)
    if ads:   # whole arms rig moved so the weapon sits at its ADS placement
        Wcur = sock_w.matrix_world @ RX90.inverted()
        shift = ads_matrix(w) @ Wcur.inverted()
        rig.matrix_world = shift; vl.update()
    # reload: between detach and attach the magazine rides on Prop_Mag (its pose matrix is the magazine's matrix)
    pm = rig.pose.bones["Prop_Mag"]
    if "Reload" in act_name and RELOAD[w]["detach"] <= frame < RELOAD[w]["attach"]:
        gmag.parent = None
        gmag.matrix_world = rig.matrix_world @ pm.matrix
    cd = bpy.data.cameras.new("FP_Cam"); cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(78); cd.clip_start = 0.01
    cam = bpy.data.objects.new("FP_Cam", cd); coll.objects.link(cam)
    cam.matrix_world = Vector((0, -1, 0)).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    # environment: floor, a wall, sun + fill
    gm = bpy.data.meshes.new("FP_Floor"); gb = bmesh.new()
    bmesh.ops.create_grid(gb, x_segments=1, y_segments=1, size=20)
    for v in gb.verts:
        v.co.z = -1.62
    gb.to_mesh(gm); gb.free(); gm.materials.append(mat("M_FP_Floor", (0.16, 0.15, 0.13), 0.0, 0.85))
    floor = bpy.data.objects.new("FP_Floor", gm); coll.objects.link(floor)
    wl = bpy.data.meshes.new("FP_Wall"); wb = bmesh.new()
    bmesh.ops.create_cube(wb, size=1.0)
    for v in wb.verts:
        v.co.x *= 14; v.co.y = v.co.y * 0.4 - 9.0; v.co.z = v.co.z * 6 + 1.4
    wb.to_mesh(wl); wb.free(); wl.materials.append(mat("M_FP_Wall", (0.3, 0.32, 0.35), 0.0, 0.7))
    wall = bpy.data.objects.new("FP_Wall", wl); coll.objects.link(wall)
    sd = bpy.data.lights.new("FP_Sun", 'SUN'); sd.energy = 3.5; sd.angle = math.radians(2)
    sun = bpy.data.objects.new("FP_Sun", sd); coll.objects.link(sun); sun.rotation_euler = (math.radians(50), math.radians(-20), math.radians(-30))
    ld = bpy.data.lights.new("FP_Fill", 'AREA'); ld.energy = 40; ld.size = 1.5; ld.color = (0.75, 0.85, 1.0)
    fill = bpy.data.objects.new("FP_Fill", ld); coll.objects.link(fill); fill.location = (0.6, 0.4, 0.5)
    fill.rotation_euler = (Vector((0, -0.3, -0.2)) - fill.location).to_track_quat('-Z', 'Y').to_euler()
    helpers = [cam, floor, wall, sun, fill]
    _setup_render(scene, res)
    scene.view_settings.exposure = -0.6
    keep = {mesh_obj, gun, gmag} | set(helpers)
    hidden = [o for o in scene.objects if o not in keep and not o.hide_render]
    for o in hidden:
        o.hide_render = True
    prev = scene.camera; scene.camera = cam
    scene.render.filepath = path
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        scene.camera = prev
        for o in hidden:
            o.hide_render = False
        rig.matrix_world = Matrix.Identity(4)
        ad.action = None; scene.frame_set(0)
        for o in [gmag, gun] + helpers:
            d = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if isinstance(d, bpy.types.Camera): bpy.data.cameras.remove(d)
            elif isinstance(d, bpy.types.Light): bpy.data.lights.remove(d)
            elif isinstance(d, bpy.types.Mesh) and d.users == 0: bpy.data.meshes.remove(d)
    return path


ALL, RELOAD, ERRS = {}, {}, {}
for w in WEAPONS:
    clips, errs, rinfo = build_clips(w)
    RELOAD[w] = rinfo; ERRS[w] = errs
    ALL.update(clips)
acts = {nm: key_clip(nm, frs) for nm, frs in ALL.items()}

renders = {}
for w in WEAPONS:
    a = LOG_BLENDER + "/_fp_%s_hip.png" % w; b = LOG_BLENDER + "/_fp_%s_ads.png" % w
    fp_render(w, "A_FP_%s_Idle" % w, 0, a)
    fp_render(w, "A_FP_%s_Idle" % w, 0, b, ads=True)
    renders[w] = rel(stitch([a, b], LOG_BLENDER + "/fp_arms_%s.png" % w.lower(), cols=2))
    os.remove(a); os.remove(b)
    n = RELOAD[w]["frames"]
    tiles = []
    for i, f in enumerate([0, round(n * 0.15), round(n * 0.3), round(n * 0.5), round(n * 0.75), round(n * 0.86)]):
        tiles.append(fp_render(w, "A_FP_%s_Reload" % w, f, LOG_BLENDER + "/_fp_r%d.png" % i, res=(480, 270)))
    renders[w + "_reload"] = rel(stitch(tiles, LOG_BLENDER + "/fp_arms_%s_reload.png" % w.lower(), cols=3))
    for t_ in tiles:
        os.remove(t_)

# ====================================================================== export
ad = rig.animation_data_create(); ad.action = None
for t in list(ad.nla_tracks):
    ad.nla_tracks.remove(t)
for p in rig.pose.bones:
    p.matrix_basis = Matrix.Identity(4)
vl.update()
def fbx(path, anim):
    for o in vl.objects:
        o.select_set(False)
    objs = [rig, mesh_obj] + ([] if anim else [sock_cam, sock_w])
    for o in objs:
        o.select_set(True)
    vl.objects.active = rig
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH', 'EMPTY'},
        apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False,
        mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X',
        armature_nodetype='NULL', use_armature_deform_only=False, use_tspace=True, path_mode='RELATIVE',
        bake_anim=anim, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=True, bake_anim_use_all_actions=False,
        bake_anim_force_startend_keying=True, bake_anim_step=1.0, bake_anim_simplify_factor=0.0)
    for o in objs:
        o.select_set(False)
    return rel(path)
out_mesh = fbx(CHAR + "/" + NAME + ".fbx", False)
for nm, act in acts.items():
    tr = ad.nla_tracks.new(); tr.name = nm
    st_ = tr.strips.new(nm, 0, act); st_.name = nm
out_anim = fbx(ANIM + "/" + NAME + "_Anims.fbx", True)
for t in list(ad.nla_tracks):
    ad.nla_tracks.remove(t)

clipinfo = {nm: dict(frames=[0, len(fr) - 1], seconds=round((len(fr) - 1) / FPS, 3),
                     loop=nm.endswith(("Idle", "Walk"))) for nm, fr in ALL.items()}
ads_info = {}
for w in WEAPONS:
    d = ads_matrix(w) @ hip_matrix(w).inverted()
    l_, q_, _ = d.decompose()
    ads_info[w] = dict(note="multiply onto the arms root (camera space, Blender axes: x left, y back(-forward), z up) to "
                            "bring the weapon from hip to the sight", pos_blender=[round(x, 4) for x in l_],
                       euler_deg_blender=[round(math.degrees(a), 2) for a in q_.to_euler()])
meta = {"note": "First-person arms. Root FP_Root = camera eye. Put the weapon prefab (SM_Wpn_*) under Socket_Weapon with an "
                "identity local transform. During A_FP_*_Reload parent the weapon's *_Mag object to bone Prop_Mag at "
                "frame 'detach' keeping its world transform, and back to the weapon at 'attach'. Textures: per-skin "
                "BaseColor/Emission (same skin ids as CharacterSkins.json), shared MaskMap (HDRP R metal, G AO, B detail, A "
                "smoothness), Normal, TeamMask (R armour accents, G accent lights).",
        "mesh": NAME, "tris": TRIS, "sockets": ["Socket_Camera", "Socket_Weapon"], "magBone": "Prop_Mag",
        "fbx": out_mesh, "animsFbx": out_anim, "clips": clipinfo, "reload": RELOAD, "ads": ads_info,
        "textures": files, "weaponGrips": "Socket_Grip_R / Socket_Grip_L on every SM_Wpn_* (hand bone pivot + orientation)"}
with open(CHAR + "/FPArms.json", "w", encoding="utf-8") as f_:
    json.dump(meta, f_, indent=2)
result = {"tris": TRIS, "fbx": out_mesh, "anims": out_anim, "ik_err_m": ERRS, "reload": RELOAD, "renders": renders,
          "clips": {k: v["seconds"] for k, v in clipinfo.items()}}
