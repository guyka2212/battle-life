# md: team-tint mask for SK_Player_Soldier (T_Player_Soldier_TeamMask.png, same UVs as every soldier skin texture).
#   R = primary armour plates (the "ArmorA" slot: olive on Recruit, red on Crimson Vanguard...), worn edges fade out
#   G = accent lights (the "Light" emissive strips; the visor is excluded)
#   B = 0, A = 1
# The mask is derived from two existing skin bakes whose slot colours are unique: Crimson Vanguard's ArmorA is the only
# saturated red base colour, and its Light emission is a red with low green (the visor emission is amber).
# Unity (HDRP shader graph or a material property block):
#   albedo  = lerp(albedo, teamColor * max(luminance(albedo) * 2.2, 0.12), mask.r)
#   emissive = lerp(emissive, teamColor * luminance(emissive) * 1.6, mask.g)
# Renders one blue and one red Recruit to log/blender/SK_Player_Soldier_team_blue_red.png.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
import numpy as np

NAME = "SK_Player_Soldier"
TEX = ART + "/Characters/Textures/"
TEAMS = {"Blue": (0.05, 0.28, 1.0), "Red": (1.0, 0.06, 0.04)}


def load(fn, data):
    im = bpy.data.images.load(TEX + fn, check_existing=False)
    im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4), (w, h)


def s2l(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def l2s(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


# read raw (sRGB-encoded) values: load as Non-Color so pixels are the stored bytes
cb, (W, H) = load("T_Player_Soldier_CrimsonVanguard_BaseColor.png", True)
ce, _ = load("T_Player_Soldier_CrimsonVanguard_Emission.png", True)
lb = s2l(cb[..., :3]); le = s2l(ce[..., :3])
emis = le.max(-1)
red = lb[..., 0] - np.maximum(lb[..., 1], lb[..., 2])                # ArmorA crimson: ~0.40, worn/grimed less
mask_r = sstep(0.12, 0.3, red) * (emis < 0.05)
mask_g = sstep(0.08, 0.25, emis) * (le[..., 1] < 0.35 * np.maximum(le[..., 0], 1e-4))
out = np.zeros((H, W, 4), dtype=np.float32)
out[..., 0] = mask_r; out[..., 1] = mask_g; out[..., 3] = 1.0
mi = bpy.data.images.new("T_Player_Soldier_TeamMask", W, H, alpha=True, is_data=True)
mi.colorspace_settings.name = 'Non-Color'; mi.alpha_mode = 'CHANNEL_PACKED'
mi.pixels.foreach_set(out.ravel())
mi.filepath_raw = TEX + "T_Player_Soldier_TeamMask.png"; mi.file_format = 'PNG'; mi.save()
cover = {"armour_px_pct": round(float((mask_r > 0.5).mean() * 100), 2), "lights_px_pct": round(float((mask_g > 0.5).mean() * 100), 2)}

# ---- tinted Recruit renders (blue / red)
rb, _ = load("T_Player_Soldier_Recruit_BaseColor.png", True)
reb, _ = load("T_Player_Soldier_Recruit_Emission.png", True)
alb = s2l(rb[..., :3]); emi = s2l(reb[..., :3])
lum = (alb * np.array([0.2126, 0.7152, 0.0722])).sum(-1, keepdims=True)
elum = (emi * np.array([0.2126, 0.7152, 0.0722])).sum(-1, keepdims=True)
lod0 = bpy.data.objects[NAME + "_LOD0"]; crest = bpy.data.objects[NAME + "_Crest"]
nodes = lod0.active_material.node_tree.nodes
nb, ne = nodes["Image Texture"], nodes["Image Texture.001"]
orig = (nb.image, ne.image)
coll = bpy.data.collections["BL_" + NAME]
st = Stage(NAME + "_Team", coll, [lod0], floor_z=0.0)
tiles, tmp_imgs = [], []
crest_h = crest.hide_render; crest.hide_render = True
try:
    for team, col in TEAMS.items():
        tc = np.array(col, dtype=np.float32)
        a2 = alb * (1 - mask_r[..., None]) + (tc * np.maximum(lum * 2.2, 0.12)) * mask_r[..., None]
        e2 = emi * (1 - mask_g[..., None]) + (tc * elum * 1.6) * mask_g[..., None]
        for arr, node, nm in ((a2, nb, "Team_" + team + "_Base"), (e2, ne, "Team_" + team + "_Emit")):
            im = bpy.data.images.new(nm, W, H, alpha=True)
            px = np.ones((H, W, 4), dtype=np.float32); px[..., :3] = l2s(arr)
            im.colorspace_settings.name = 'sRGB'   # before writing pixels: changing it later resets the buffer
            im.pixels.foreach_set(px.ravel())
            im.update(); im.pack()
            node.image = im; tmp_imgs.append(im)
        for k, yaw in enumerate((-30, 150)):
            tiles.append(st.shoot(LOG_BLENDER + "/_team_%s_%d.png" % (team, k), yaw_deg=yaw, pitch_deg=6, res=(420, 640),
                                  dist=3.3, target=Vector((0, 0, 0.95))))
    sheet = stitch(tiles, LOG_BLENDER + "/" + NAME + "_team_blue_red.png", cols=4)
finally:
    st.cleanup()
    nb.image, ne.image = orig
    crest.hide_render = crest_h
    for p in tiles:
        os.remove(p)
    for im in tmp_imgs:
        bpy.data.images.remove(im)
result = {"mask": rel(TEX + "T_Player_Soldier_TeamMask.png"), "coverage": cover, "render": rel(sheet)}
