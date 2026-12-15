# md: SM_Wpn_Pistol - chunky Halo M6-flavoured sidearm at real handgun size (~0.22 m).
# Magazine (SM_Wpn_Pistol_Mag) slides out of the grip; only its base plate shows when seated.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_weapons.py", encoding="utf-8").read())

NAME = "SM_Wpn_Pistol"
coll = begin("BL_" + NAME)
b = MB()
# slide with a stepped, chamfered nose
side(b, [(0.04, 0.0), (0.04, 0.03), (0.03, 0.042), (-0.14, 0.042), (-0.165, 0.032), (-0.17, 0.012), (-0.165, 0.0)], 0.031, BODY, bevel=0.003, seg=2)
# slide top flat + cut window (dark) showing the barrel
b.box((0, -0.09, 0.0425), (0.018, 0.07, 0.004), METAL, bevel=0.001)
# rear serrations + side accent line + small glow cell (Halo-style energy hint)
for sx in (-1, 1):
    for k in range(5):
        b.box((sx * 0.0158, 0.03 - k * 0.006, 0.02), (0.002, 0.0028, 0.03), METAL)
    b.box((sx * 0.0158, -0.07, 0.03), (0.002, 0.11, 0.004), ACCENT)
    b.box((sx * 0.0158, -0.13, 0.015), (0.002, 0.018, 0.01), GLOW)
# frame / dust cover with a short accessory rail
side(b, [(0.035, 0.001), (-0.16, 0.001), (-0.16, -0.02), (-0.075, -0.022), (-0.06, -0.016), (0.035, -0.016)], 0.029, GRIP, bevel=0.003)
for k in range(4):
    b.box((0, -0.105 - k * 0.012, -0.024), (0.022, 0.006, 0.006), METAL)
# barrel muzzle visible at the nose
b.cyl((0, -0.168, 0.02), 0.0075, 0.012, axis='Y', mi=METAL, seg=12)
# grip (polymer) with a beaver tail
side(b, [(0.048, 0.0), (0.04, -0.012), (-0.012, -0.012), (0.004, -0.112), (0.045, -0.116), (0.055, -0.1), (0.048, -0.02)], 0.033, GRIP, bevel=0.004, seg=2)
for sx in (-1, 1):   # stippling panels
    b.box((sx * 0.0168, 0.026, -0.06), (0.002, 0.022, 0.05), ACCENT, rot=Matrix.Rotation(math.radians(-10), 3, 'X').to_euler())
# trigger guard + trigger
b.box((0, -0.03, -0.046), (0.01, 0.068, 0.006), METAL, bevel=0.0015)
b.box((0, -0.063, -0.032), (0.01, 0.006, 0.03), METAL, bevel=0.0015)
b.box((0, -0.025, -0.03), (0.005, 0.006, 0.022), METAL, rot=Matrix.Rotation(math.radians(-12), 3, 'X').to_euler())
# sights with glowing dots
ADS = open_sight(b, yc=0.018, depth=0.03, base_z=0.042, zb=0.048, w=0.02, h=0.017, t=0.003)       # slide-mounted mini red dot
b.box((0, -0.155, 0.047), (0.006, 0.01, 0.009), METAL)                                               # front post (below the dot line)
b.box((0, -0.1595, 0.05), (0.003, 0.002, 0.003), GLOW)
# hammer
b.box((0, 0.043, 0.028), (0.01, 0.01, 0.014), METAL, bevel=0.002)

# magazine: body hidden in the grip, base plate exposed
m = MB()
side(m, [(0.036, -0.014), (0.006, -0.014), (0.019, -0.113), (0.046, -0.113)], 0.024, METAL, bevel=0.002)
side(m, [(0.017, -0.112), (0.05, -0.112), (0.052, -0.124), (0.014, -0.124)], 0.034, ACCENT, bevel=0.002)
MAG_PIVOT = (0, 0.021, -0.014)

body, mag, objs = make_weapon(NAME, b, m, MAG_PIVOT, {
    "Socket_Muzzle": (0, -0.176, 0.02), "Socket_ADS": ADS, "Socket_Eject": (0.017, -0.04, 0.035)}, coll)
result = render_and_export(NAME, body, mag, objs, coll, yaw=62, pitch=10, zoom=0.8)
