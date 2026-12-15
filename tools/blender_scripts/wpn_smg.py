# md: SM_Wpn_SMG - compact PDW (~0.56 m with stock collapsed). Halo M7 / MP7 mix: boxy upper, shrouded barrel,
# vertical fore-grip, retracted wire stock, long magazine through the pistol grip (SM_Wpn_SMG_Mag).
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_weapons.py", encoding="utf-8").read())

NAME = "SM_Wpn_SMG"
coll = begin("BL_" + NAME)
b = MB()
W = 0.05
side(b, [(0.1, 0.0), (0.1, 0.05), (0.08, 0.078), (-0.16, 0.078), (-0.2, 0.055), (-0.2, -0.008), (0.1, -0.008)], W, BODY, bevel=0.005, seg=2)
side(b, [(0.07, 0.0), (-0.19, 0.0), (-0.19, -0.028), (-0.13, -0.036), (0.07, -0.026)], W - 0.008, METAL, bevel=0.003)
for sx in (-1, 1):
    b.box((sx * (W / 2 + 0.0015), -0.06, 0.05), (0.004, 0.18, 0.016), ACCENT, bevel=0.0015)
    for k in range(3):
        b.box((sx * (W / 2 + 0.002), -0.13 - k * 0.022, 0.02), (0.004, 0.012, 0.03), METAL)
# barrel shroud with vent holes + muzzle
b.cyl((0, -0.255, 0.035), 0.02, 0.11, axis='Y', mi=METAL, seg=14, bevel=0.002)
for k in range(3):
    for sx in (-1, 1):
        b.box((sx * 0.0195, -0.225 - k * 0.028, 0.035), (0.004, 0.014, 0.012), GRIP)
b.cyl((0, -0.325, 0.035), 0.012, 0.035, axis='Y', mi=METAL, seg=12)
b.cyl((0, -0.348, 0.035), 0.016, 0.014, axis='Y', mi=METAL, seg=12, bevel=0.002)
# vertical fore-grip
b.box((0, -0.15, -0.04), (0.03, 0.03, 0.02), METAL, bevel=0.003)
b.cyl((0, -0.15, -0.085), 0.016, 0.085, axis='Z', mi=GRIP, seg=12, r2=0.014, bevel=0.003)
# pistol grip (mag goes through it)
side(b, [(0.045, 0.0), (-0.01, 0.0), (0.0, -0.12), (0.048, -0.125), (0.058, -0.11)], 0.035, GRIP, bevel=0.004, seg=2)
b.box((0, -0.03, -0.05), (0.01, 0.07, 0.006), METAL, bevel=0.0015)
b.box((0, -0.064, -0.034), (0.01, 0.006, 0.036), METAL, bevel=0.0015)
b.box((0, -0.025, -0.03), (0.005, 0.006, 0.022), METAL, rot=Matrix.Rotation(math.radians(-12), 3, 'X').to_euler())
# collapsed wire stock: two rods + butt plate
for sx in (-1, 1):
    b.cyl((sx * 0.017, 0.16, 0.045), 0.005, 0.12, axis='Y', mi=METAL, seg=8)
    b.cyl((sx * 0.017, 0.16, 0.005), 0.005, 0.12, axis='Y', mi=METAL, seg=8)
side(b, [(0.215, 0.06), (0.235, 0.06), (0.235, -0.025), (0.215, -0.025)], 0.05, GRIP, bevel=0.004)
# top rail + mini reflex sight with emissive lens
b.box((0, -0.04, 0.082), (0.022, 0.2, 0.01), METAL, bevel=0.0015)
for k in range(8):
    b.box((0, 0.05 - k * 0.022, 0.089), (0.024, 0.01, 0.005), METAL)
side(b, [(-0.02, 0.092), (-0.075, 0.092), (-0.075, 0.13), (-0.06, 0.135), (-0.03, 0.135), (-0.02, 0.122)], 0.032, BODY, bevel=0.003)
b.box((0, -0.035, 0.115), (0.022, 0.004, 0.026), GLOW)
b.box((0, -0.045, 0.115), (0.024, 0.016, 0.026), METAL)
# ejection port right side
b.box((W / 2 + 0.001, -0.05, 0.035), (0.004, 0.05, 0.02), GRIP)

# long magazine through the grip, sticks out under it
m = MB()
side(m, [(0.034, -0.01), (0.004, -0.01), (0.026, -0.2), (0.058, -0.2)], 0.026, METAL, bevel=0.002)
side(m, [(0.023, -0.198), (0.062, -0.198), (0.064, -0.212), (0.02, -0.212)], 0.032, ACCENT, bevel=0.002)
for sx in (-1, 1):
    m.box((sx * 0.0135, 0.04, -0.16), (0.002, 0.02, 0.05), GRIP, rot=Matrix.Rotation(math.radians(-7), 3, 'X').to_euler())
MAG_PIVOT = (0, 0.02, -0.01)

body, mag, objs = make_weapon(NAME, b, m, MAG_PIVOT, {
    "Socket_Muzzle": (0, -0.356, 0.035), "Socket_ADS": (0, -0.035, 0.115), "Socket_LeftHand": (0, -0.15, -0.08),
    "Socket_Eject": (W / 2 + 0.01, -0.05, 0.035)}, coll)
result = render_and_export(NAME, body, mag, objs, coll, yaw=62, pitch=10, zoom=0.6)
