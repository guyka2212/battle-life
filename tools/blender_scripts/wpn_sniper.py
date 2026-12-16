# md: SM_Wpn_Sniper ("Longbow") - long-range precision rifle, ~1.27 m. Original design: slab-sided chassis with a
# skeleton stock and cheek riser, fluted heavy barrel inside a short shroud, two-port brake, long scope with a hooded
# objective and a thin Glass lens, folded bipod legs, 5-round box magazine (SM_Wpn_Sniper_Mag).
# Origin = top of the pistol grip. Barrel along Blender -Y (Unity +Z).
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_weapons.py", encoding="utf-8").read())

NAME = "SM_Wpn_Sniper"
coll = begin("BL_" + NAME)
b = MB()
W = 0.058
# chassis / receiver
side(b, [(0.12, 0.0), (0.12, 0.055), (0.09, 0.08), (-0.26, 0.08), (-0.3, 0.06), (-0.3, -0.012), (-0.22, -0.03),
         (0.02, -0.03), (0.12, -0.02)], W, BODY, bevel=0.006, seg=2)
# long forend with lightening slots
side(b, [(-0.3, 0.066), (-0.66, 0.06), (-0.7, 0.04), (-0.7, 0.0), (-0.66, -0.02), (-0.3, -0.024)], W - 0.004, BODY, bevel=0.005, seg=2)
for sx in (-1, 1):
    for k in range(5):
        b.box((sx * (W / 2 - 0.0005), -0.35 - k * 0.065, 0.024), (0.006, 0.042, 0.022), METAL, bevel=0.002)
    b.box((sx * (W / 2 + 0.0015), -0.1, 0.05), (0.004, 0.24, 0.016), ACCENT, bevel=0.0015)        # accent stripe
    b.box((sx * (W / 2 + 0.0015), -0.5, -0.012), (0.004, 0.3, 0.008), ACCENT, bevel=0.0015)
# bolt handle (right side) + bolt shroud at the back
b.box((W / 2 + 0.02, 0.03, 0.055), (0.04, 0.012, 0.012), METAL, bevel=0.003)
b.cyl((W / 2 + 0.042, 0.03, 0.055), 0.012, 0.018, axis='X', mi=GRIP, seg=12, bevel=0.002)
b.cyl((0, 0.13, 0.045), 0.02, 0.03, axis='Y', mi=METAL, seg=12, bevel=0.002)
# heavy fluted barrel + brake
b.cyl((0, -0.86, 0.03), 0.014, 0.34, axis='Y', mi=METAL, seg=14)
for a in range(6):
    ang = a * math.pi / 3
    b.box((math.cos(ang) * 0.0135, -0.86, 0.03 + math.sin(ang) * 0.0135), (0.003, 0.26, 0.003), GRIP,
          rot=Matrix.Rotation(-ang, 3, 'Y').to_euler())
side(b, [(-1.02, 0.05), (-1.1, 0.05), (-1.1, 0.01), (-1.02, 0.01)], 0.044, METAL, bevel=0.004)
for k in range(2):
    for sx in (-1, 1):
        b.box((sx * 0.022, -1.045 - k * 0.03, 0.03), (0.006, 0.016, 0.028), GRIP)
# skeleton stock + cheek riser + butt pad
side(b, [(0.11, 0.07), (0.44, 0.064), (0.47, 0.05), (0.47, -0.1), (0.43, -0.11), (0.37, -0.06), (0.2, -0.04), (0.11, -0.03)],
     0.046, BODY, bevel=0.006, seg=2)
side(b, [(0.24, 0.035), (0.38, 0.032), (0.36, -0.035), (0.25, -0.025)], 0.052, METAL, bevel=0.002)    # skeleton hole insert
side(b, [(0.2, 0.068), (0.42, 0.064), (0.42, 0.092), (0.22, 0.094)], 0.04, ACCENT, bevel=0.004)      # cheek riser
side(b, [(0.465, 0.055), (0.49, 0.055), (0.49, -0.108), (0.465, -0.108)], 0.05, GRIP, bevel=0.004)
b.box((0, 0.405, -0.12), (0.016, 0.022, 0.05), METAL, bevel=0.003)                                       # monopod spike
# pistol grip, trigger guard, trigger
side(b, [(0.045, -0.02), (-0.01, -0.02), (0.006, -0.13), (0.055, -0.136), (0.066, -0.116)], 0.034, GRIP, bevel=0.006, seg=2)
b.box((0, -0.04, -0.066), (0.012, 0.09, 0.008), METAL, bevel=0.002)
b.box((0, -0.082, -0.046), (0.012, 0.008, 0.044), METAL, bevel=0.002)
b.box((0, -0.035, -0.045), (0.006, 0.008, 0.03), METAL, rot=Matrix.Rotation(math.radians(-15), 3, 'X').to_euler())
# folded bipod under the forend
b.box((0, -0.64, -0.032), (0.03, 0.03, 0.016), METAL, bevel=0.003)
for sx in (-1, 1):
    b.cyl((sx * 0.012, -0.52, -0.042), 0.0065, 0.22, axis='Y', mi=METAL, seg=8)
    b.box((sx * 0.012, -0.41, -0.042), (0.012, 0.02, 0.012), GRIP, bevel=0.002)
# top rail + scope
b.box((0, -0.1, 0.086), (0.024, 0.36, 0.012), METAL, bevel=0.002)
for k in range(13):
    b.box((0, 0.06 - k * 0.026, 0.094), (0.026, 0.012, 0.005), METAL)
for y in (0.0, -0.17):
    b.box((0, y, 0.108), (0.03, 0.026, 0.028), METAL, bevel=0.003)                                    # rings
SZ = 0.135
b.cyl((0, -0.085, SZ), 0.021, 0.3, axis='Y', mi=BODY, seg=20, bevel=0.002)                             # tube
b.cyl((0, -0.27, SZ), 0.034, 0.1, axis='Y', mi=BODY, seg=20, r2=0.022, bevel=0.003)                    # objective bell
b.cyl((0, -0.33, SZ), 0.035, 0.03, axis='Y', mi=METAL, seg=20, bevel=0.002)                            # hood
b.cyl((0, 0.08, SZ), 0.026, 0.05, axis='Y', mi=METAL, seg=20, r2=0.022, bevel=0.002)                   # eyepiece
b.cyl((0, -0.085, SZ + 0.03), 0.011, 0.022, axis='Z', mi=ACCENT, seg=12, bevel=0.002)                  # turret top
b.cyl((0.03, -0.085, SZ), 0.011, 0.022, axis='X', mi=ACCENT, seg=12, bevel=0.002)                      # turret side
b.box((0, -0.346, SZ), (0.06, 0.0012, 0.06), GLASS)                                                    # front lens
b.cyl((0, 0.106, SZ), 0.019, 0.002, axis='Y', mi=GLOW, seg=16)                                         # rear lens glow
b.box((-0.022, -0.17, SZ + 0.005), (0.004, 0.08, 0.006), GLOW)                                         # range strip
ADS = (0, 0.11, SZ)

# 5-round box magazine, pivot at its top in the magwell
m = MB()
side(m, [(-0.09, -0.028), (-0.17, -0.028), (-0.175, -0.11), (-0.085, -0.11)], 0.034, METAL, bevel=0.003)
side(m, [(-0.08, -0.108), (-0.18, -0.108), (-0.182, -0.124), (-0.078, -0.124)], 0.04, ACCENT, bevel=0.003)
for sx in (-1, 1):
    m.box((sx * 0.0175, -0.13, -0.07), (0.002, 0.05, 0.05), GRIP)
MAG_PIVOT = (0, -0.13, -0.028)

body, mag, objs = make_weapon(NAME, b, m, MAG_PIVOT, {
    "Socket_Muzzle": (0, -1.1, 0.03), "Socket_ADS": ADS, "Socket_LeftHand": (0, -0.42, -0.02),
    "Socket_Eject": (W / 2 + 0.01, -0.04, 0.05)}, coll, scale=0.8)   # 1.59 m design -> ~1.27 m
result = render_and_export(NAME, body, mag, objs, coll, yaw=62, pitch=10, zoom=0.6)
