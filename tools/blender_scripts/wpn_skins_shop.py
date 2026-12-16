# md: shop weapon skins (seed.sql weapon_skin items) - original procedural patterns, tileable 512 px:
#   CarbonWeave (wskin_ar_carbon), TigerStripe (wskin_ar_tiger), NeonPulse (wskin_smg_neon), ArcticCamo (wskin_sniper_arctic),
#   Riftline (fp_s1_ar_riftline, emissive rift lines), EmberWasp (fp_s1_smg_ember, glowing embers).
# Writes Weapons/Textures/T_WpnSkin_<Skin>_BaseColor.png (+ _Emission.png) and rewrites Weapons/WeaponSkins.json with the
# base skins (Gunmetal, Spartan, NeonCyan) + these, each slot carrying optional "baseMap"/"emissionMap"/"tiling" (UV0 of
# the SM_Wpn_* meshes is a world box projection, 1 UV unit = 0.125 m), plus "items": shop item id -> weapon mesh + skin.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_weapons.py", encoding="utf-8").read())
import numpy as np

WT = ART + "/Weapons/Textures"
os.makedirs(WT, exist_ok=True)
R = 512
rng = np.random.default_rng(11)
yy, xx = np.mgrid[0:R, 0:R].astype(np.float32) / R          # 0..1, tileable domain


def pnoise(freq, seed):
    """periodic value noise (tiles at 1.0)."""
    g = np.random.default_rng(seed).random((freq, freq)).astype(np.float32)
    fx, fy = xx * freq, yy * freq
    x0 = np.floor(fx).astype(int); y0 = np.floor(fy).astype(int); tx = fx - x0; ty = fy - y0
    tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty)
    x1 = (x0 + 1) % freq; y1 = (y0 + 1) % freq; x0 %= freq; y0 %= freq
    return (g[y0, x0] * (1 - tx) + g[y0, x1] * tx) * (1 - ty) + (g[y1, x0] * (1 - tx) + g[y1, x1] * tx) * ty


def fbm(base, seed, oct=4):
    s, a, tot = 0.0, 1.0, 0.0
    for o in range(oct):
        s = s + a * pnoise(base * 2 ** o, seed + o); tot += a; a *= 0.5
    return s / tot


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def l2s(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def save(name, lin_rgb):
    im = bpy.data.images.new(name, R, R, alpha=True)
    px = np.ones((R, R, 4), dtype=np.float32); px[..., :3] = l2s(lin_rgb)
    im.pixels.foreach_set(px.ravel()); im.filepath_raw = WT + "/" + name + ".png"; im.file_format = 'PNG'; im.save()
    p = im.filepath_raw
    bpy.data.images.remove(im)
    return p


def mix(a, b, m):
    return a * (1 - m[..., None]) + np.array(b, dtype=np.float32) * m[..., None]


TEXS = {}
# --- carbon weave: 2x2 twill of 16 tows per tile, each tow with fibre sheen across it
n = 16
ci, cj = np.floor(xx * n), np.floor(yy * n)
fu, fv = xx * n - ci, yy * n - cj
horiz = ((ci - cj) % 4) < 2
across = np.where(horiz, fv, fu)
sheen = np.sin(np.pi * across) ** 0.6 * (0.75 + 0.25 * np.sin(np.where(horiz, fu, fv) * np.pi * 14) ** 2)
c = np.full((R, R, 3), 0.018, dtype=np.float32) + (0.06 * sheen * np.where(horiz, 1.0, 0.7))[..., None]
TEXS["CarbonWeave"] = {"base": save("T_WpnSkin_CarbonWeave_BaseColor", c)}
# --- tiger stripe: tapered dark bands across the gun (vary along U = gun length), warped by noise
warp = fbm(3, 21) - 0.5
band = np.sin(2 * np.pi * (xx * 5 + warp * 0.9 + 0.15 * np.sin(2 * np.pi * yy)))
taper = fbm(4, 33)
stripe = sstep(0.35, 0.5, band - 0.35 * (taper - 0.5) * 2)
base = mix(np.full((R, R, 3), 0.0, dtype=np.float32) + np.array((0.78, 0.26, 0.025), dtype=np.float32),
           (0.95, 0.45, 0.08), sstep(0.5, 0.9, fbm(6, 5)) * 0.5)
c = mix(base, (0.012, 0.01, 0.009), stripe)
TEXS["TigerStripe"] = {"base": save("T_WpnSkin_TigerStripe_BaseColor", c)}
# --- arctic splinter camo: periodic Voronoi cells, 4 tones
pts = rng.random((22, 2)).astype(np.float32)
tones = np.array([(0.72, 0.75, 0.78), (0.42, 0.46, 0.5), (0.2, 0.25, 0.31), (0.07, 0.08, 0.09)], dtype=np.float32)
which = rng.choice(4, size=22, p=[0.4, 0.3, 0.2, 0.1])
best = np.full((R, R), 9.0, dtype=np.float32); idx = np.zeros((R, R), dtype=int)
ang = 0.5
ux = xx * math.cos(ang) - yy * math.sin(ang); uy = xx * math.sin(ang) + yy * math.cos(ang)
for k, (px_, py_) in enumerate(pts):
    dx = np.abs(xx - px_); dx = np.minimum(dx, 1 - dx); dy = np.abs(yy - py_); dy = np.minimum(dy, 1 - dy)
    d = np.maximum(dx * 1.6, dy * 0.7) + 0.6 * np.minimum(dx, dy)      # angular cells -> splinter look
    m = d < best; best[m] = d[m]; idx[m] = k
c = tones[which[idx]] * (0.92 + 0.08 * fbm(16, 9)[..., None])
TEXS["ArcticCamo"] = {"base": save("T_WpnSkin_ArcticCamo_BaseColor", c)}
# --- riftline: deep indigo shell, thin cyan rift lines (ridges of fbm) that glow
f = fbm(3, 44, 5)
ridge = 1 - np.abs(2 * f - 1)
line = sstep(0.93, 0.975, ridge)
halo = sstep(0.8, 0.95, ridge)
base = np.zeros((R, R, 3), dtype=np.float32) + np.array((0.012, 0.012, 0.05), dtype=np.float32)
base = mix(base, (0.06, 0.02, 0.2), halo * 0.8)
base = mix(base, (0.3, 0.85, 1.0), line)
TEXS["Riftline"] = {"base": save("T_WpnSkin_Riftline_BaseColor", base),
                    "emit": save("T_WpnSkin_Riftline_Emission", np.zeros_like(base) + line[..., None] * np.array((0.0, 0.8, 1.0)))}
# --- ember: charcoal with glowing cracks and hot spots
f = fbm(5, 71, 5)
ridge = 1 - np.abs(2 * f - 1)
crack = sstep(0.9, 0.97, ridge)
hot = sstep(0.62, 0.8, fbm(4, 90)) * sstep(0.7, 0.9, ridge)
glow = np.clip(crack + 0.5 * hot, 0, 1)
base = np.zeros((R, R, 3), dtype=np.float32) + (0.022 + 0.02 * fbm(24, 3))[..., None]
base = mix(base, (0.25, 0.04, 0.0), sstep(0.75, 0.92, ridge) * 0.7)
base = mix(base, (1.0, 0.45, 0.08), crack)
TEXS["EmberWasp"] = {"base": save("T_WpnSkin_EmberWasp_BaseColor", base),
                     "emit": save("T_WpnSkin_EmberWasp_Emission", np.zeros_like(base) + glow[..., None] * np.array((1.0, 0.32, 0.04)))}

# slot values (base colour multiplies the map when one is given)
SHOP_SKINS = {
    "CarbonWeave": {"M_Wpn_Body": ((1, 1, 1), 0.35, 0.28, None, 0), "M_Wpn_Metal": ((0.05, 0.05, 0.055), 0.9, 0.28, None, 0),
                    "M_Wpn_Grip": ((0.02, 0.02, 0.022), 0.0, 0.7, None, 0), "M_Wpn_Accent": ((0.75, 0.04, 0.03), 0.3, 0.35, None, 0),
                    "M_Wpn_Glow": ((1.0, 0.2, 0.08), 0.0, 0.3, (1.0, 0.18, 0.06), 6.0)},
    "TigerStripe": {"M_Wpn_Body": ((1, 1, 1), 0.1, 0.45, None, 0), "M_Wpn_Metal": ((0.03, 0.03, 0.032), 0.85, 0.32, None, 0),
                    "M_Wpn_Grip": ((0.02, 0.018, 0.016), 0.0, 0.75, None, 0), "M_Wpn_Accent": ((0.015, 0.013, 0.012), 0.2, 0.4, None, 0),
                    "M_Wpn_Glow": ((1.0, 0.5, 0.05), 0.0, 0.3, (1.0, 0.45, 0.05), 6.0)},
    "NeonPulse": {"M_Wpn_Body": ((0.015, 0.012, 0.02), 0.5, 0.22, None, 0), "M_Wpn_Metal": ((0.06, 0.06, 0.08), 0.9, 0.25, None, 0),
                  "M_Wpn_Grip": ((0.02, 0.016, 0.024), 0.0, 0.6, None, 0), "M_Wpn_Accent": ((1.0, 0.05, 0.7), 0.0, 0.3, (1.0, 0.05, 0.7), 8.0),
                  "M_Wpn_Glow": ((0.75, 0.1, 1.0), 0.0, 0.3, (0.75, 0.1, 1.0), 10.0)},
    "ArcticCamo": {"M_Wpn_Body": ((1, 1, 1), 0.1, 0.5, None, 0), "M_Wpn_Metal": ((0.3, 0.32, 0.35), 0.8, 0.35, None, 0),
                   "M_Wpn_Grip": ((0.1, 0.11, 0.12), 0.0, 0.7, None, 0), "M_Wpn_Accent": ((0.5, 0.78, 0.95), 0.2, 0.35, None, 0),
                   "M_Wpn_Glow": ((0.5, 0.85, 1.0), 0.0, 0.3, (0.45, 0.8, 1.0), 6.0)},
    "Riftline": {"M_Wpn_Body": ((1, 1, 1), 0.45, 0.25, (1, 1, 1), 5.0), "M_Wpn_Metal": ((0.03, 0.03, 0.05), 0.9, 0.25, None, 0),
                 "M_Wpn_Grip": ((0.015, 0.015, 0.03), 0.0, 0.6, None, 0), "M_Wpn_Accent": ((0.35, 0.05, 1.0), 0.2, 0.3, (0.35, 0.05, 1.0), 4.0),
                 "M_Wpn_Glow": ((0.0, 0.85, 1.0), 0.0, 0.3, (0.0, 0.85, 1.0), 10.0)},
    "EmberWasp": {"M_Wpn_Body": ((1, 1, 1), 0.2, 0.6, (1, 1, 1), 5.0), "M_Wpn_Metal": ((0.04, 0.035, 0.03), 0.85, 0.35, None, 0),
                  "M_Wpn_Grip": ((0.02, 0.016, 0.014), 0.0, 0.75, None, 0), "M_Wpn_Accent": ((0.95, 0.3, 0.02), 0.1, 0.4, (1.0, 0.3, 0.02), 4.0),
                  "M_Wpn_Glow": ((1.0, 0.35, 0.03), 0.0, 0.3, (1.0, 0.35, 0.03), 10.0)},
}
TILING = {"CarbonWeave": 1.6, "TigerStripe": 0.45, "ArcticCamo": 0.5, "Riftline": 0.5, "EmberWasp": 0.6}
ITEMS = {   # shop item id -> (weapon mesh, skin)
    "wpn_pistol_m9": ("SM_Wpn_Pistol", "Gunmetal"), "wpn_smg_wasp": ("SM_Wpn_SMG", "Gunmetal"),
    "wpn_ar_vanguard": ("SM_Wpn_AssaultRifle", "Gunmetal"), "wpn_shotgun_breach": ("SM_Wpn_Shotgun", "Gunmetal"),
    "wpn_sniper_longbow": ("SM_Wpn_Sniper", "Gunmetal"), "wpn_lmg_bulwark": ("SM_Wpn_LMG", "Gunmetal"),
    "wpn_energy_arc": ("SM_Wpn_EnergyRifle", "NeonCyan"),
    "wskin_ar_carbon": ("SM_Wpn_AssaultRifle", "CarbonWeave"), "wskin_ar_tiger": ("SM_Wpn_AssaultRifle", "TigerStripe"),
    "wskin_smg_neon": ("SM_Wpn_SMG", "NeonPulse"), "wskin_sniper_arctic": ("SM_Wpn_Sniper", "ArcticCamo"),
    "fp_s1_ar_riftline": ("SM_Wpn_AssaultRifle", "Riftline"), "fp_s1_smg_ember": ("SM_Wpn_SMG", "EmberWasp"),
}

out = {}
for skin, slots in list(SKINS.items()) + list(SHOP_SKINS.items()):
    d = {}
    for n_, v in slots.items():
        e = {"baseColor": list(v[0]), "metallic": v[1], "smoothness": round(1 - v[2], 3),
             "emission": (list(v[3]) if v[3] else [0, 0, 0]), "emissionIntensity": v[4]}
        if n_ == "M_Wpn_Body" and skin in TEXS:
            e["baseMap"] = "Textures/" + os.path.basename(TEXS[skin]["base"])
            e["tiling"] = TILING[skin]
            if "emit" in TEXS[skin]:
                e["emissionMap"] = "Textures/" + os.path.basename(TEXS[skin]["emit"])
        d[n_] = e
    out[skin] = d
with open(ART + "/Weapons/WeaponSkins.json", "w", encoding="utf-8") as f_:
    json.dump({"note": "Material slot values per weapon skin (linear colour, HDRP Lit). Slots are shared by all SM_Wpn_* meshes. "
                       "baseMap/emissionMap (paths relative to Art/Models/Weapons) multiply baseColor/emission on M_Wpn_Body; "
                       "tiling = UV scale (UV0 is a world box projection, 1 unit = 0.125 m). items: shop item id -> mesh + skin.",
               "skins": out, "items": {k: {"mesh": m, "skin": s} for k, (m, s) in ITEMS.items()}}, f_, indent=2)
result = {"textures": {k: {kk: rel(vv) for kk, vv in v.items()} for k, v in TEXS.items()}, "json": rel(ART + "/Weapons/WeaponSkins.json")}
