# md: SM_Wpn_Shotgun - magazine-fed combat shotgun (Halo Infinite Bulldog vibe, CS2-grounded size ~0.98 m).
# Heavy receiver, ribbed pump/handguard, thick barrel with vented shroud and box brake,
# 8-shell box magazine as a separate object (SM_Wpn_Shotgun_Mag).
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_weapons.py", encoding="utf-8").read())

NAME = "SM_Wpn_Shotgun"
coll = begin("BL_" + NAME)
b = MB()
W = 0.07
# receiver
side(b, [(0.16, 0.0), (0.16, 0.07), (0.13, 0.102), (-0.2, 0.102), (-0.25, 0.085), (-0.26, 0.0), (-0.24, -0.035),
         (-0.08, -0.04), (-0.05, -0.03), (0.16, -0.028)], W, BODY, bevel=0.007, seg=2)
for sx in (-1, 1):
    b.box((sx * (W / 2 + 0.0015), -0.07, 0.07), (0.004, 0.26, 0.02), ACCENT, bevel=0.0015)
    b.box((sx * (W / 2 + 0.0015), 0.09, 0.04), (0.004, 0.06, 0.05), METAL, bevel=0.0015)
# barrel + top vented shroud
b.cyl((0, -0.46, 0.058), 0.019, 0.42, axis='Y', mi=METAL, seg=14)
side(b, [(-0.25, 0.098), (-0.6, 0.09), (-0.62, 0.075), (-0.62, 0.062), (-0.25, 0.062)], 0.052, BODY, bevel=0.004)
for k in range(5):
    for sx in (-1, 1):
        b.box((sx * 0.026, -0.32 - k * 0.055, 0.078), (0.004, 0.03, 0.012), GRIP)
# box muzzle brake
b.box((0, -0.675, 0.06), (0.05, 0.07, 0.046), METAL, bevel=0.006, seg=2)
for sx in (-1, 1):
    for k in range(2):
        b.box((sx * 0.025, -0.66 - k * 0.025, 0.06), (0.004, 0.012, 0.03), GRIP)
# ribbed pump / handguard under the barrel
side(b, [(-0.3, 0.06), (-0.52, 0.06), (-0.54, 0.035), (-0.54, -0.002), (-0.52, -0.02), (-0.3, -0.02)], 0.074, GRIP, bevel=0.006, seg=2)
for k in range(6):
    b.box((0, -0.33 - k * 0.035, -0.022), (0.076, 0.012, 0.006), METAL)
# chunky stock + pad
side(b, [(0.15, 0.085), (0.4, 0.068), (0.435, 0.04), (0.435, -0.1), (0.385, -0.115), (0.29, -0.055), (0.16, -0.032)],
     0.056, BODY, bevel=0.007, seg=2)
side(b, [(0.425, 0.045), (0.455, 0.045), (0.455, -0.11), (0.425, -0.11)], 0.06, GRIP, bevel=0.005)
for sx in (-1, 1):
    b.box((sx * 0.0285, 0.31, 0.0), (0.004, 0.1, 0.02), ACCENT, bevel=0.0015)
# pistol grip, guard, trigger
side(b, [(0.045, -0.02), (-0.01, -0.02), (0.003, -0.13), (0.05, -0.136), (0.062, -0.116)], 0.036, GRIP, bevel=0.006, seg=2)
b.box((0, -0.04, -0.072), (0.012, 0.085, 0.008), METAL, bevel=0.002)
b.box((0, -0.08, -0.055), (0.012, 0.008, 0.035), METAL, bevel=0.002)
b.box((0, -0.035, -0.05), (0.006, 0.008, 0.03), METAL, rot=Matrix.Rotation(math.radians(-15), 3, 'X').to_euler())
# ghost-ring rear sight + glowing front blade
b.box((0, 0.08, 0.112), (0.03, 0.02, 0.02), METAL, bevel=0.003)
b.cyl((0, 0.08, 0.13), 0.012, 0.006, axis='Y', mi=METAL, seg=12)
b.box((0, -0.6, 0.1), (0.006, 0.014, 0.018), METAL)
b.box((0, -0.6, 0.111), (0.004, 0.006, 0.005), GLOW)
# shell-count glow strip on the left side of the receiver
b.box((-(W / 2 + 0.003), -0.15, 0.04), (0.003, 0.06, 0.008), GLOW)
# charging handle + port
b.box((W / 2 + 0.008, 0.0, 0.075), (0.016, 0.022, 0.016), METAL, bevel=0.003)
b.box((W / 2 + 0.001, -0.1, 0.045), (0.004, 0.08, 0.026), GRIP)

# 8-shell box magazine in front of the trigger
m = MB()
side(m, [(-0.1, -0.03), (-0.205, -0.03), (-0.222, -0.175), (-0.108, -0.18)], 0.052, METAL, bevel=0.004)
side(m, [(-0.104, -0.176), (-0.226, -0.17), (-0.228, -0.19), (-0.102, -0.196)], 0.058, ACCENT, bevel=0.003)
for sx in (-1, 1):   # shell-window slots
    for k in range(3):
        m.box((sx * 0.0262, -0.16, -0.06 - k * 0.035), (0.002, 0.06, 0.012), GRIP)
MAG_PIVOT = (0, -0.152, -0.03)

body, mag, objs = make_weapon(NAME, b, m, MAG_PIVOT, {
    "Socket_Muzzle": (0, -0.715, 0.06), "Socket_ADS": (0, 0.08, 0.13), "Socket_LeftHand": (0, -0.42, 0.0),
    "Socket_Eject": (W / 2 + 0.01, -0.1, 0.045)}, coll, scale=0.85)   # 1.165 m design -> ~0.99 m
result = render_and_export(NAME, body, mag, objs, coll, yaw=62, pitch=10, zoom=0.6)
