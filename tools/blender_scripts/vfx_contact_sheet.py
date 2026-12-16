# md: contact sheet of every VFX asset -> log/blender/vfx_sheet.png (dark panel on top, light panel below).
# Additive textures are composited additively, alpha textures with straight alpha-over, meshes from the
# RGBA review renders made by vfx_mesh_review.py (run that first).
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/_bl_vfx.py", encoding="utf-8").read())

PW = 2560                    # panel width
CLASSES = ["Pistol", "Rifle", "Shotgun", "Heavy", "Energy"]
FLIP = [("Sparks", True), ("DustPuff", False), ("SmokeWisp", False), ("BloodSpray", False), ("Explosion", False)]
DECALS = ["BulletHole_%s_%02d" % (m, v) for m in ("Concrete", "Metal", "Wood", "Dirt") for v in (1, 2)] + \
         ["Blood_%02d" % v for v in range(1, 5)] + ["Scorch_01", "Scorch_02"]
MESHES = ["SM_VFX_MuzzleFlash", "SM_VFX_Casing_9mm", "SM_VFX_Casing_556", "SM_VFX_Casing_12Gauge",
          "SM_VFX_Casing_Sniper", "SM_VFX_TeleportRing", "SM_VFX_LootBeam"]

cache = {}


def img(path, h, w=None):
    key = (path, h, w)
    if key not in cache:
        a = load_png(path)
        if w is None:
            w = int(round(a.shape[1] * h / a.shape[0]))
        cache[key] = resize(a, h, w)
    return cache[key]


def comp(bg, a, additive):
    if additive:
        return np.clip(bg + a[..., :3], 0, 1)
    return bg * (1 - a[..., 3:4]) + a[..., :3] * a[..., 3:4]


def strip_row(tiles, bgv, h, gap=8):
    out = []
    for a, add in tiles:
        bg = np.full(a.shape[:2] + (3,), bgv, np.float32)
        out.append(comp(bg, a, add))
        out.append(np.full((h, gap, 3), bgv, np.float32))
    row = np.concatenate(out, 1)
    if row.shape[1] < PW:
        row = np.concatenate([row, np.full((h, PW - row.shape[1], 3), bgv, np.float32)], 1)
    return row[:, :PW]


def bar(bgv, h=14):
    return np.full((h, PW, 3), bgv, np.float32)


def label_bar(bgv, accent, h=10):
    b = bar(bgv, h)
    b[3:7, 8:260] = accent
    return b


def panel(bgv):
    acc = np.array(CYAN) if bgv < 0.5 else np.array((0.1, 0.35, 0.55))
    rows = [bar(bgv, 16)]
    # muzzle flashes: one row per class, 4 front + 4 side
    th = 150
    for cl in CLASSES:
        tiles = [(img(VFX + "/MuzzleFlash/T_VFX_MuzzleFlash_%s_%s_%02d.png" % (cl, k, v), th), True)
                 for k in ("Front", "Side") for v in range(1, 5)]
        rows.append(strip_row(tiles, bgv, th, gap=6))
    rows.append(label_bar(bgv, acc))
    # flipbooks: full atlases
    fh = 500
    rows.append(strip_row([(img(VFX + "/Flipbooks/T_VFX_%s_Flipbook8x8.png" % n, fh), add) for n, add in FLIP], bgv, fh, gap=12))
    rows.append(label_bar(bgv, acc))
    # decals: base colour (alpha over) and normal maps
    dh = 176
    rows.append(strip_row([(img(VFX + "/Decals/T_VFX_Decal_%s_BaseColor.png" % d, dh), False) for d in DECALS], bgv, dh, gap=6))
    rows.append(strip_row([(img(VFX + "/Decals/T_VFX_Decal_%s_Normal.png" % d, dh), False) for d in DECALS], bgv, dh, gap=6))
    rows.append(label_bar(bgv, acc))
    # meshes (re-imported FBX renders) + teleport / loot textures
    mh = 262
    rows.append(strip_row([(img(LOGV + "/%s_beauty_rgba.png" % m, mh), False) for m in MESHES], bgv, mh, gap=8))
    rows.append(label_bar(bgv, acc))
    ring = img(VFX + "/Teleport/T_VFX_TeleportRing_Emissive.png", 300)
    beam = img(VFX + "/Loot/T_VFX_LootBeam.png", 300)
    tint = img(VFX + "/Loot/T_VFX_LootBeam_TintMask.png", 300).copy(); tint[..., 3] = 1
    cas = img(VFX + "/Casings/T_VFX_Casing_BaseColor.png", 300).copy(); cas[..., 3] = 1
    rar = img(LOGV + "/loot_beam_rarity_preview.png", 300).copy(); rar[..., 3] = 1
    rows.append(strip_row([(ring, True), (beam, True), (tint, False), (rar, False), (cas, False)], bgv, 300, gap=12))
    rows.append(bar(bgv, 16))
    return np.concatenate(rows, 0)


sheet = np.concatenate([panel(0.06), np.full((24, PW, 3), 0.35, np.float32), panel(0.78)], 0)
out = save_png(sheet, PROJECT + "/log/blender/vfx_sheet.png")
result = {"sheet": out, "size": [int(sheet.shape[1]), int(sheet.shape[0])]}
