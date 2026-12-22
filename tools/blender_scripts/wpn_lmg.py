# md: SM_Wpn_LMG ("Bulwark") - squad light machine gun, ~1.12 m. Original design: deep boxy receiver with a hinged top
# cover and carry handle, heavy barrel in a perforated cooling jacket, blocky flash hider, fixed bipod folded forward,
# 100-round box magazine under the receiver (SM_Wpn_LMG_Mag) with a belt-window accent.
# Origin = top of the pistol grip. Barrel along Blender -Y (Unity +Z).
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_weapons.py", encoding="utf-8").read())

NAME = "SM_Wpn_LMG"
coll = begin("BL_" + NAME)
b = MB()
W = 0.074
# receiver (deep, square)
side(b, [(0.15, 0.0), (0.15, 0.075), (0.12, 0.1), (-0.27, 0.1), (-0.3, 0.08), (-0.3, -0.045), (-0.04, -0.05),
         (0.02, -0.03), (0.15, -0.028)], W, BODY, bevel=0.007, seg=2)
# top cover (hinged feed tray cover) - stepped up, METAL with ribs
side(b, [(0.06, 0.1), (-0.24, 0.1), (-0.25, 0.122), (0.04, 0.128)], W - 0.01, METAL, bevel=0.004)
for k in range(5):
    b.box((0, -0.03 - k * 0.045, 0.128), (W - 0.004, 0.012, 0.006), METAL, bevel=0.0015)
for sx in (-1, 1):
    b.box((sx * (W / 2 + 0.0015), -0.1, 0.05), (0.004, 0.3, 0.02), ACCENT, bevel=0.0015)
    b.box((sx * (W / 2 + 0.0015), 0.08, 0.025), (0.004, 0.08, 0.06), METAL, bevel=0.0015)
# carry handle, low over the jacket: its top (0.116) stays under the sight line through the window (ADS z 0.161)
b.box((0, -0.335, 0.109), (0.024, 0.14, 0.014), GRIP, bevel=0.005, seg=2)
b.box((0, -0.285, 0.095), (0.02, 0.018, 0.024), METAL, bevel=0.003)
b.box((0, -0.39, 0.087), (0.02, 0.018, 0.04), METAL, bevel=0.003)
# cooling jacket with holes (holes = GRIP-coloured insets)
b.cyl((0, -0.47, 0.035), 0.036, 0.34, axis='Y', mi=BODY, seg=16, bevel=0.003)
for k in range(6):
    for a in range(4):
        ang = math.radians(45 + 90 * a)
        b.box((math.cos(ang) * 0.034, -0.34 - k * 0.05, 0.035 + math.sin(ang) * 0.034), (0.014, 0.02, 0.014), GRIP,
              rot=Matrix.Rotation(-ang, 3, 'Y').to_euler())
# barrel + flash hider + front sight post
b.cyl((0, -0.72, 0.035), 0.016, 0.18, axis='Y', mi=METAL, seg=12)
side(b, [(-0.79, 0.062), (-0.86, 0.062), (-0.86, 0.008), (-0.79, 0.008)], 0.05, METAL, bevel=0.004)
for k in range(3):
    for sx in (-1, 1):
        b.box((sx * 0.025, -0.805 - k * 0.02, 0.035), (0.006, 0.01, 0.04), GRIP)
b.box((0, -0.62, 0.075), (0.008, 0.012, 0.04), METAL, bevel=0.002)
# bipod folded forward under the jacket
b.box((0, -0.6, -0.005), (0.04, 0.04, 0.022), METAL, bevel=0.003)
for sx in (-1, 1):
    b.cyl((sx * 0.016, -0.48, -0.01), 0.007, 0.24, axis='Y', mi=METAL, seg=8)
    b.box((sx * 0.016, -0.355, -0.01), (0.016, 0.02, 0.016), GRIP, bevel=0.003)
# stock: solid, with a shoulder rest
side(b, [(0.14, 0.085), (0.4, 0.07), (0.43, 0.05), (0.43, -0.09), (0.39, -0.11), (0.3, -0.07), (0.16, -0.035), (0.14, -0.025)],
     0.052, BODY, bevel=0.007, seg=2)
side(b, [(0.42, 0.06), (0.45, 0.06), (0.45, -0.105), (0.42, -0.105)], 0.056, GRIP, bevel=0.005)
side(b, [(0.22, 0.04), (0.36, 0.036), (0.34, -0.04), (0.24, -0.02)], 0.058, ACCENT, bevel=0.003)
# pistol grip + trigger
side(b, [(0.045, -0.02), (-0.012, -0.02), (0.004, -0.13), (0.054, -0.136), (0.066, -0.116)], 0.036, GRIP, bevel=0.006, seg=2)
b.box((0, -0.04, -0.066), (0.014, 0.09, 0.008), METAL, bevel=0.002)
b.box((0, -0.082, -0.046), (0.014, 0.008, 0.044), METAL, bevel=0.002)
b.box((0, -0.035, -0.045), (0.006, 0.008, 0.03), METAL, rot=Matrix.Rotation(math.radians(-15), 3, 'X').to_euler())
# charging handle (left), ammo counter (back)
b.box((-W / 2 - 0.012, -0.18, 0.065), (0.024, 0.024, 0.016), METAL, bevel=0.004)
b.box((0, 0.1, 0.104), (0.04, 0.04, 0.006), GLOW, rot=Matrix.Rotation(math.radians(-12), 3, 'X').to_euler())
# low rear rail + compact open sight
b.box((0, -0.1, 0.134), (0.022, 0.1, 0.008), METAL, bevel=0.002)
ADS = open_sight(b, yc=-0.1, depth=0.05, base_z=0.138, zb=0.146, w=0.03, h=0.03, t=0.005)

# 100-rd box magazine, hangs under the receiver ahead of the grip
m = MB()
side(m, [(-0.08, -0.045), (-0.27, -0.045), (-0.27, -0.2), (-0.09, -0.2), (-0.07, -0.18)], 0.07, METAL, bevel=0.006, seg=2)
side(m, [(-0.1, -0.08), (-0.25, -0.08), (-0.25, -0.12), (-0.1, -0.12)], 0.074, ACCENT, bevel=0.003)   # label band
m.box((-0.0365, -0.16, -0.155), (0.004, 0.08, 0.05), GLASS)                                        # belt window
m.box((-0.0375, -0.16, -0.155), (0.002, 0.07, 0.04), GLOW)
m.box((0, -0.175, -0.21), (0.06, 0.04, 0.02), GRIP, bevel=0.004)                                    # carry tab
MAG_PIVOT = (0, -0.175, -0.045)

body, mag, objs = make_weapon(NAME, b, m, MAG_PIVOT, {
    "Socket_Muzzle": (0, -0.86, 0.035), "Socket_ADS": ADS, "Socket_LeftHand": (0, -0.335, 0.124),
    "Socket_Eject": (W / 2 + 0.01, -0.1, 0.05)}, coll, scale=0.86)   # 1.31 m design -> ~1.13 m
result = render_and_export(NAME, body, mag, objs, coll, yaw=62, pitch=10, zoom=0.6)
