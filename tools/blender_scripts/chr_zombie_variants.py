# md: zombie variety - 2 material variants per zombie type (texture recolours of the baked BaseColor / Emission; MaskMap
# and Normal are shared with the base material). Variants are graded in linear space: desaturate toward a tinted
# luminance, gain, optional large-scale blotches; saturated blood reds are protected; emission (eyes, wounds, glows) is
# recoloured by luminance. Writes Characters/Textures/T_Zombie_<Type>_<Variant>_BaseColor.png / _Emission.png,
# Characters/ZombieVariants.json, renders log/blender/SK_Zombie_<Type>_variants.png (base + 2 variants, front + back).
# Needs the zombie builds (chr_zombie_walker/runner/tank.py) in this Blender session.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
import numpy as np

TEX = ART + "/Characters/Textures/"
LUMW = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
VARIANTS = {
    "Walker": {
        "Drowned": dict(tint=(0.55, 0.68, 0.78), desat=0.75, gain=1.05, blotch=((0.25, 0.32, 0.4), 0.35), emit=(0.1, 0.85, 1.0), ek=1.2),
        "Toxic": dict(tint=(0.62, 0.78, 0.3), desat=0.6, gain=1.0, blotch=((0.35, 0.45, 0.08), 0.45), emit=(0.45, 1.0, 0.1), ek=1.4),
    },
    "Runner": {
        "Burnt": dict(tint=(0.5, 0.36, 0.28), desat=0.7, gain=0.42, blotch=((0.03, 0.022, 0.018), 0.8), emit=(1.0, 0.28, 0.04), ek=1.6, keep_blood=0.3),
        "Frostbitten": dict(tint=(0.8, 0.88, 1.0), desat=0.8, gain=1.35, blotch=((0.45, 0.55, 0.85), 0.3), emit=(0.55, 0.85, 1.0), ek=1.2, keep_blood=0.3),
    },
    "Tank": {
        "Rotten": dict(tint=(0.6, 0.62, 0.36), desat=0.55, gain=0.85, blotch=((0.2, 0.24, 0.08), 0.5), emit=(0.85, 1.0, 0.15), ek=1.3),
        "Irradiated": dict(tint=(0.72, 0.5, 0.78), desat=0.6, gain=0.95, blotch=((0.45, 0.1, 0.5), 0.4), emit=(1.0, 0.15, 0.85), ek=1.5),
    },
}


def s2l(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def l2s(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def read(img):
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32); img.pixels.foreach_get(a)   # byte images: stored (sRGB) values
    return a.reshape(h, w, 4)


def blotches(h, w, seed, freq=6):
    rng = np.random.default_rng(seed)
    g = rng.random((freq + 1, freq + 1)).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    fx, fy = xx / w * freq, yy / h * freq
    x0, y0 = np.floor(fx).astype(int), np.floor(fy).astype(int); tx, ty = fx - x0, fy - y0
    tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty)
    v = (g[y0, x0] * (1 - tx) + g[y0, x0 + 1] * tx) * (1 - ty) + (g[y0 + 1, x0] * (1 - tx) + g[y0 + 1, x0 + 1] * tx) * ty
    return sstep(0.55, 0.85, v)


def new_img(name, arr_lin, path=None):
    """arr_lin: HxWx3 linear. colourspace is set BEFORE writing pixels (setting it later resets a generated buffer)."""
    h, w = arr_lin.shape[:2]
    im = bpy.data.images.get(name)
    if im is not None:
        bpy.data.images.remove(im)
    im = bpy.data.images.new(name, w, h, alpha=True)
    im.colorspace_settings.name = 'sRGB'
    px = np.ones((h, w, 4), dtype=np.float32); px[..., :3] = l2s(arr_lin)
    im.pixels.foreach_set(px.ravel())
    if path:
        im.filepath_raw = path; im.file_format = 'PNG'; im.save()
    im.update(); im.pack()
    return im


manifest, renders = {}, {}
for zi, (zt, vars_) in enumerate(VARIANTS.items()):
    zn = "SK_Zombie_" + zt
    obj = bpy.data.objects[zn]
    nodes = obj.active_material.node_tree.nodes
    nb, ne = nodes["Image Texture"], nodes["Image Texture.001"]
    orig = (nb.image, ne.image)
    col = s2l(read(orig[0])[..., :3]); emi = s2l(read(orig[1])[..., :3])
    h, w = col.shape[:2]
    lum = (col * LUMW).sum(-1, keepdims=True)
    elum = (emi * LUMW).sum(-1, keepdims=True)
    mx = col.max(-1); mn = col.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    blood = (sstep(0.35, 0.6, sat) * (col[..., 0] > 1.6 * np.maximum(col[..., 1], col[..., 2]))).astype(np.float32)[..., None]
    manifest[zt] = {"base": {"baseColor": rel(TEX + "T_Zombie_%s_BaseColor.png" % zt), "emission": rel(TEX + "T_Zombie_%s_Emission.png" % zt)}}
    imgs = {"Base": orig}
    for vi, (vn, v) in enumerate(vars_.items()):
        tint = np.array(v["tint"], dtype=np.float32)
        graded = (col * (1 - v["desat"]) + lum * tint * v["desat"] * 1.6) * v["gain"]
        bc, bamt = v["blotch"]
        b = blotches(h, w, 100 + 10 * zi + vi)[..., None] * bamt
        graded = graded * (1 - b) + np.array(bc, dtype=np.float32) * np.maximum(lum, 0.02) * 2.0 * b
        kb = blood * v.get("keep_blood", 1.0)
        out = graded * (1 - kb) + (col * 0.8) * kb                     # keep the blood, a touch darker
        eo = np.array(v["emit"], dtype=np.float32) * np.clip(elum * v["ek"] * 1.8, 0, 1)
        pb = TEX + "T_Zombie_%s_%s_BaseColor.png" % (zt, vn); pe = TEX + "T_Zombie_%s_%s_Emission.png" % (zt, vn)
        ib = new_img("ZV_%s_%s_Col" % (zt, vn), out, pb); ie = new_img("ZV_%s_%s_Emit" % (zt, vn), eo, pe)
        imgs[vn] = (ib, ie)
        manifest[zt][vn] = {"baseColor": rel(pb), "emission": rel(pe)}
    # renders: base + variants, front and back
    lc = None
    for c in obj.users_collection:
        def find(l):
            if l.collection == c:
                return l
            for ch in l.children:
                r_ = find(ch)
                if r_:
                    return r_
        lc = find(bpy.context.view_layer.layer_collection)
    saved = (lc.exclude, lc.hide_viewport) if lc else None
    if lc:
        lc.exclude = False; lc.hide_viewport = False
    hr = obj.hide_render; obj.hide_render = False
    bpy.context.view_layer.update()
    tiles = []
    st = Stage(zn + "_Var", obj.users_collection[0], [obj], floor_z=0.0)
    try:
        for vn, (ib, ie) in imgs.items():
            nb.image, ne.image = ib, ie
            for k, yaw in enumerate((-25, 155)):
                tiles.append(st.shoot(LOG_BLENDER + "/_zv_%s_%d.png" % (vn, k), yaw_deg=yaw, pitch_deg=5, res=(380, 560), zoom=0.9))
    finally:
        st.cleanup()
        nb.image, ne.image = orig
        obj.hide_render = hr
        if lc:
            lc.exclude, lc.hide_viewport = saved
    renders[zt] = rel(stitch(tiles, LOG_BLENDER + "/%s_variants.png" % zn, cols=6))
    for p in tiles:
        os.remove(p)
    for vn, (ib, ie) in imgs.items():
        if vn != "Base":
            bpy.data.images.remove(ib); bpy.data.images.remove(ie)

with open(ART + "/Characters/ZombieVariants.json", "w", encoding="utf-8") as f_:
    json.dump({"note": "Material variants per zombie type. Each variant swaps BaseColor + Emission on the zombie's material; "
                       "MaskMap and Normal stay the base ones (T_Zombie_<Type>_MaskMap / _Normal). Pick one per spawn.",
               "variants": manifest}, f_, indent=2)
result = {"renders": renders, "json": rel(ART + "/Characters/ZombieVariants.json")}
