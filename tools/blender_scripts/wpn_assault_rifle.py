# md: SM_Wpn_AssaultRifle - Halo MA40-flavoured assault rifle, grounded proportions (about 0.95 m long).
# Chunky upper with ammo counter, holo sight, curved 32-rd magazine as a separate object (SM_Wpn_AssaultRifle_Mag).
# Origin = top of pistol grip. Barrel along Blender -Y (Unity +Z).
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_weapons.py", encoding="utf-8").read())

NAME = "SM_Wpn_AssaultRifle"
coll = begin("BL_" + NAME)
b = MB()
W = 0.056
# upper receiver: tall chunky shell, sloped front
side(b, [(0.15, 0.0), (0.15, 0.06), (0.12, 0.092), (-0.20, 0.092), (-0.29, 0.075), (-0.30, 0.0)], W, BODY, bevel=0.006, seg=2)
# lower receiver / magwell block
side(b, [(0.12, 0.002), (0.12, -0.025), (0.02, -0.03), (-0.13, -0.03), (-0.15, -0.055), (-0.25, -0.055), (-0.27, -0.02), (-0.28, 0.002)],
     W - 0.008, METAL, bevel=0.004)
# handguard with a stepped nose
side(b, [(-0.28, 0.07), (-0.50, 0.066), (-0.56, 0.045), (-0.56, -0.005), (-0.52, -0.028), (-0.28, -0.028)], W + 0.006, BODY, bevel=0.006, seg=2)
# handguard vents both sides + under-rail
for sx in (-1, 1):
    for k in range(4):
        b.box((sx * (W / 2 + 0.003), -0.33 - k * 0.042, 0.022), (0.006, 0.026, 0.05), METAL, bevel=0.002)
    # accent panel on the upper
    b.box((sx * (W / 2 + 0.0015), -0.13, 0.06), (0.004, 0.17, 0.022), ACCENT, bevel=0.0015)
    b.box((sx * (W / 2 + 0.0015), 0.07, 0.03), (0.004, 0.08, 0.05), ACCENT, bevel=0.0015)
b.box((0, -0.43, -0.033), (0.024, 0.2, 0.012), METAL, bevel=0.002)
# stock
side(b, [(0.14, 0.075), (0.38, 0.062), (0.415, 0.04), (0.415, -0.085), (0.37, -0.1), (0.29, -0.055), (0.17, -0.03), (0.14, -0.025)],
     0.046, BODY, bevel=0.006, seg=2)
side(b, [(0.405, 0.045), (0.432, 0.045), (0.432, -0.095), (0.405, -0.095)], 0.05, GRIP, bevel=0.004)          # butt pad
side(b, [(0.30, 0.02), (0.36, 0.02), (0.33, -0.05), (0.29, -0.04)], 0.05, METAL, bevel=0.002)                    # stock cut-out insert
# pistol grip, raked back
side(b, [(0.04, -0.02), (-0.012, -0.02), (0.002, -0.125), (0.05, -0.132), (0.062, -0.112)], 0.034, GRIP, bevel=0.006, seg=2)
# trigger guard + trigger
b.box((0, -0.04, -0.066), (0.012, 0.085, 0.008), METAL, bevel=0.002)
b.box((0, -0.08, -0.045), (0.012, 0.008, 0.045), METAL, bevel=0.002)
b.box((0, -0.035, -0.045), (0.006, 0.008, 0.03), METAL, rot=Matrix.Rotation(math.radians(-15), 3, 'X').to_euler())
# barrel, gas block, muzzle brake
b.cyl((0, -0.62, 0.025), 0.011, 0.14, axis='Y', mi=METAL, seg=12)
b.cyl((0, -0.565, 0.025), 0.017, 0.03, axis='Y', mi=METAL, seg=12, bevel=0.002)
b.cyl((0, -0.715, 0.025), 0.02, 0.07, axis='Y', mi=METAL, seg=12, bevel=0.003)
for sx in (-1, 1):
    b.box((sx * 0.018, -0.715, 0.025), (0.01, 0.04, 0.008), GRIP)
# top rail with teeth
b.box((0, -0.09, 0.098), (0.024, 0.37, 0.012), METAL, bevel=0.002)
for k in range(14):
    b.box((0, 0.08 - k * 0.025, 0.106), (0.026, 0.012, 0.006), METAL)
# holo sight: base, hood, lens with glowing reticle
b.box((0, -0.11, 0.118), (0.034, 0.07, 0.016), METAL, bevel=0.003)
side(b, [(-0.075, 0.126), (-0.145, 0.126), (-0.145, 0.176), (-0.125, 0.186), (-0.085, 0.186), (-0.075, 0.172)], 0.038, BODY, bevel=0.003)
b.box((0, -0.1, 0.152), (0.026, 0.004, 0.034), GLOW)                     # reticle glass (emissive)
b.box((0, -0.11, 0.152), (0.03, 0.03, 0.03), METAL)                       # hollow look: dark inner block
# ammo counter display on the back of the upper, tilted toward the player
b.box((0, 0.095, 0.098), (0.036, 0.045, 0.006), GLOW, rot=Matrix.Rotation(math.radians(-12), 3, 'X').to_euler())
b.box((0, 0.095, 0.094), (0.044, 0.053, 0.006), METAL, bevel=0.002, rot=Matrix.Rotation(math.radians(-12), 3, 'X').to_euler())
# charging handle + ejection port (right side)
b.box((W / 2 + 0.008, 0.02, 0.07), (0.016, 0.02, 0.014), METAL, bevel=0.003)
b.box((W / 2 + 0.001, -0.08, 0.045), (0.004, 0.07, 0.022), GRIP)

# magazine (separate), curved 32-rounder; pivot at its top centre in the magwell
m = MB()
side(m, [(-0.152, -0.012), (-0.238, -0.012), (-0.272, -0.12), (-0.302, -0.215), (-0.218, -0.232), (-0.188, -0.13)], 0.03, METAL, bevel=0.004)
side(m, [(-0.296, -0.212), (-0.31, -0.24), (-0.212, -0.256), (-0.208, -0.228)], 0.036, ACCENT, bevel=0.003)   # base plate
for sx in (-1, 1):
    m.box((sx * 0.0155, -0.205, -0.08), (0.002, 0.04, 0.09), GRIP, rot=Matrix.Rotation(math.radians(17), 3, 'X').to_euler())
MAG_PIVOT = (0, -0.195, -0.012)

body, mag, objs = make_weapon(NAME, b, m, MAG_PIVOT, {
    "Socket_Muzzle": (0, -0.755, 0.025), "Muzzle": (0, -0.755, 0.025), "Socket_ADS": (0, -0.11, 0.152), "Socket_LeftHand": (0, -0.43, -0.02),
    "Socket_Eject": (W / 2 + 0.01, -0.08, 0.045)}, coll, scale=0.82)   # 1.18 m design -> ~0.97 m
res = render_and_export(NAME, body, mag, objs, coll)
res["skins_json"] = rel(write_skins_json())
result = res
