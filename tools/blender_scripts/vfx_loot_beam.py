# md: loot glow beam.
#   T_VFX_LootBeam.png          256x1024 RGBA, neutral white beam (RGB = intensity, A = intensity), additive
#   T_VFX_LootBeam_TintMask.png 256x1024, R = rarity tint amount (halo 1 -> core ~0.15, keeps a white-hot core),
#                               G = core mask, B = base flare mask, A = 1 (linear, sRGB off)
#   final colour = beam.rgb * lerp(white, rarityColour, mask.r) * intensity
#   SM_VFX_LootBeam.fbx         two crossed vertical quads 0.6 m x 3 m, pivot at the base centre, V 0 bottom -> 1 top
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/_bl_vfx.py", encoding="utf-8").read())

OUT = VFX + "/Loot"
Wt, Ht = 256, 1024
xs = np.linspace(-1, 1, Wt, dtype=np.float32)[None, :]
vs = np.linspace(1, 0, Ht, dtype=np.float32)[:, None]        # image row 0 = top = V 1
core = np.exp(-(xs / 0.07) ** 2)
halo = np.exp(-(xs / 0.38) ** 2)
streaks = noise2(Ht, 2, 21, 3, m=Wt)
streaks = np.repeat(streaks[::32], 32, axis=0)[:Ht]        # long vertical streaks
streaks = gblur(streaks, 3)
vert = sstep(1.0, 0.25, vs) * sstep(0.0, 0.03, vs)         # fades out towards the top, clean bottom edge
flare = np.exp(-((vs - 0.035) / 0.045) ** 2) * np.exp(-(xs / 0.6) ** 2)
i = (core * (0.9 + 0.1 * vert) + halo * 0.45 * (0.7 + 0.6 * streaks)) * vert + flare * 0.8
i = np.clip(i, 0, 1) * sstep(1.0, 0.94, np.abs(xs))
beam = np.concatenate([np.repeat(i[..., None], 3, -1), i[..., None]], -1)
save_png(beam, OUT + "/T_VFX_LootBeam.png")
tint = np.clip(1 - core * 0.85, 0, 1) * np.ones_like(vs)
mask = np.stack([tint, core * np.ones_like(vs), np.clip(flare, 0, 1), np.ones((Ht, Wt), np.float32)], -1)
save_png(mask, OUT + "/T_VFX_LootBeam_TintMask.png")

# preview of rarity tints (common grey, uncommon green, rare blue, epic purple, legendary gold) over dark
rar = [(0.75, 0.78, 0.8), (0.3, 0.9, 0.35), (0.25, 0.6, 1.0), (0.7, 0.35, 1.0), (1.0, 0.72, 0.2)]
cols = []
for c in rar:
    tcol = lerp(np.ones(3), np.array(c), mask[..., :1])
    cols.append(np.clip(0.06 + beam[..., :3] * tcol, 0, 1))
save_png(np.concatenate(cols, 1), LOGV + "/loot_beam_rarity_preview.png")

clear_scene()
coll = new_coll("BL_SM_VFX_LootBeam")
bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
Wm, Hm = 0.6, 3.0
for ang in (0.0, math.pi / 2):
    ca, sa = math.cos(ang) * Wm / 2, math.sin(ang) * Wm / 2
    vv = [bm.verts.new(p) for p in ((-ca, -sa, 0), (ca, sa, 0), (ca, sa, Hm), (-ca, -sa, Hm))]
    f = bm.faces.new(vv)
    for l, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uvl].uv = uv
m = tex_mat("M_VFX_LootBeam", OUT + "/T_VFX_LootBeam.png", emit=True, strength=4, alpha=True)
obj = mesh_obj("SM_VFX_LootBeam", bm, [m], coll, smooth=False)
fbx = export_fbx([obj], OUT + "/SM_VFX_LootBeam.fbx")
result = {"tris": tri_count(obj), "fbx": fbx, "bytes": os.path.getsize(fbx)}
