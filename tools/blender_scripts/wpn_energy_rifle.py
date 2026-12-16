# md: SM_Wpn_EnergyRifle ("Arc") - bullpup energy rifle, ~0.86 m. Original design: smooth sloped shell over a
# twin-rail emitter, three glowing coil rings along the barrel, open forked muzzle with an emissive focusing lens,
# glowing side channels and a battery cell (SM_Wpn_EnergyRifle_Mag) slotted behind the grip (bullpup).
# Origin = top of the pistol grip. Barrel along Blender -Y (Unity +Z). Glow slot = energy colour per skin.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_weapons.py", encoding="utf-8").read())

NAME = "SM_Wpn_EnergyRifle"
coll = begin("BL_" + NAME)
b = MB()
W = 0.064
# main shell: bullpup body from butt (+Y) to the emitter housing, sloped nose
side(b, [(0.36, -0.1), (0.36, 0.05), (0.32, 0.085), (0.02, 0.1), (-0.2, 0.095), (-0.3, 0.06), (-0.32, 0.02), (-0.3, -0.02),
         (-0.1, -0.03), (0.06, -0.03), (0.12, -0.11), (0.33, -0.12)], W, BODY, bevel=0.008, seg=2)
# lower chassis plate (METAL)
side(b, [(0.34, -0.03), (0.34, -0.06), (0.14, -0.06), (0.12, -0.03)], W + 0.004, METAL, bevel=0.003)
# glowing side channels + accent panels
for sx in (-1, 1):
    b.box((sx * (W / 2 + 0.0012), -0.05, 0.062), (0.003, 0.36, 0.006), GLOW)
    b.box((sx * (W / 2 + 0.0015), 0.22, 0.02), (0.004, 0.18, 0.05), ACCENT, bevel=0.002)
    b.box((sx * (W / 2 + 0.0015), -0.2, 0.025), (0.004, 0.12, 0.03), ACCENT, bevel=0.002)
# butt pad
side(b, [(0.355, 0.045), (0.38, 0.045), (0.38, -0.115), (0.355, -0.115)], 0.06, GRIP, bevel=0.005)
# twin emitter rails + coil rings + forked muzzle
for sx in (-1, 1):
    b.box((sx * 0.018, -0.45, 0.03), (0.01, 0.3, 0.022), METAL, bevel=0.003)
    b.box((sx * 0.022, -0.62, 0.03), (0.012, 0.06, 0.04), BODY, bevel=0.004)          # fork tines
b.cyl((0, -0.45, 0.03), 0.007, 0.3, axis='Y', mi=GLOW, seg=10)                         # energy core between the rails
for k in range(3):
    y = -0.36 - k * 0.075
    b.cyl((0, y, 0.03), 0.04, 0.018, axis='Y', mi=METAL, seg=20, bevel=0.003)
    b.cyl((0, y, 0.03), 0.042, 0.007, axis='Y', mi=GLOW, seg=20)
b.cyl((0, -0.6, 0.03), 0.014, 0.01, axis='Y', mi=GLOW, seg=14)                         # focusing lens
# underside fore-grip
side(b, [(-0.14, -0.03), (-0.26, -0.03), (-0.25, -0.06), (-0.16, -0.065)], 0.05, GRIP, bevel=0.005)
# pistol grip + trigger guard
side(b, [(0.045, -0.02), (-0.012, -0.02), (0.004, -0.125), (0.052, -0.13), (0.062, -0.11)], 0.034, GRIP, bevel=0.006, seg=2)
b.box((0, -0.035, -0.066), (0.012, 0.08, 0.008), METAL, bevel=0.002)
b.box((0, -0.074, -0.046), (0.012, 0.008, 0.044), METAL, bevel=0.002)
b.box((0, -0.03, -0.045), (0.006, 0.008, 0.03), METAL, rot=Matrix.Rotation(math.radians(-15), 3, 'X').to_euler())
# top: integrated sight bridge + open holo sight + charge display
b.box((0, -0.06, 0.106), (0.026, 0.2, 0.012), METAL, bevel=0.003)
ADS = open_sight(b, yc=-0.03, depth=0.06, base_z=0.112, zb=0.122, w=0.032, h=0.032, t=0.005)
b.box((0, 0.2, 0.084), (0.04, 0.08, 0.004), GLOW, rot=Matrix.Rotation(math.radians(-8), 3, 'X').to_euler())
# heat vents on the top rear
for k in range(4):
    b.box((0, 0.11 + k * 0.025, 0.098), (0.04, 0.01, 0.006), GRIP)

# battery cell behind the grip (bullpup magazine)
m = MB()
side(m, [(0.14, -0.06), (0.3, -0.06), (0.3, -0.15), (0.16, -0.15)], 0.05, METAL, bevel=0.006, seg=2)
m.box((0, 0.23, -0.105), (0.054, 0.1, 0.03), GLOW)
side(m, [(0.155, -0.145), (0.305, -0.145), (0.305, -0.165), (0.17, -0.165)], 0.056, ACCENT, bevel=0.003)
MAG_PIVOT = (0, 0.22, -0.06)

body, mag, objs = make_weapon(NAME, b, m, MAG_PIVOT, {
    "Socket_Muzzle": (0, -0.64, 0.03), "Socket_ADS": ADS, "Socket_LeftHand": (0, -0.2, -0.05),
    "Socket_Eject": (W / 2 + 0.01, 0.1, 0.05)}, coll, scale=0.84)   # 1.02 m design -> ~0.86 m
result = render_and_export(NAME, body, mag, objs, coll, yaw=62, pitch=10, zoom=0.6)
