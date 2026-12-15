# md: Battle Life kit part 2 - floor tile 4x4, straight stairs (one storey 3.5 m), low cover crate, cover barrier 2 m.
# Shares the M_Kit_* materials with env_kit_walls.py. Pivots: floor = top-centre (walk surface at 0),
# stairs = bottom of the first step, centred (climbs toward Blender -Y = Unity +Z), props = bottom-centre.
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/_bl_common.py", encoding="utf-8").read())

M_BODY = mat("M_Kit_Body", (0.42, 0.45, 0.49), 0.55, 0.42)
M_PANEL = mat("M_Kit_Panel", (0.30, 0.33, 0.38), 0.65, 0.33)
M_TRIM = mat("M_Kit_Trim", (0.075, 0.08, 0.095), 0.85, 0.32)
M_LIGHT = mat("M_Kit_Light", (0.02, 0.25, 1.0), 0.0, 0.2, emit=(0.03, 0.35, 1.0), strength=6.0)
M_ACCENT = mat("M_Kit_Accent", (0.9, 0.28, 0.02), 0.2, 0.4)
M_OLIVE = mat("M_Kit_Olive", (0.16, 0.2, 0.12), 0.35, 0.5)   # UNSC olive drab for props
MATS = [M_BODY, M_PANEL, M_TRIM, M_LIGHT, M_ACCENT, M_OLIVE]
BODY, PANEL, TRIM, LIGHT, ACCENT, OLIVE = range(6)


def floor_tile():
    mb = MB()
    S, TH = 4.0, 0.2
    mb.box((0, 0, -TH / 2 - 0.02), (S, S, TH - 0.04), TRIM, bevel=0.01)          # dark base, grooves read dark
    for ix in (-1, 1):
        for iy in (-1, 1):
            cx, cy = ix * S / 4, iy * S / 4
            mb.box((cx, cy, -0.02), (S / 2 - 0.08, S / 2 - 0.08, 0.04), PANEL, bevel=0.012)
            # anti-slip ribs, flush-ish (3 mm)
            for k in range(-2, 3):
                mb.box((cx + k * 0.3, cy, 0.0015), (0.06, S / 2 - 0.5, 0.003), BODY)
    # centre light cross, recessed so it is not a step
    mb.box((0, 0, -0.03), (0.05, S - 0.3, 0.04), LIGHT)
    mb.box((0, 0, -0.031), (S - 0.3, 0.05, 0.04), LIGHT)
    return finish("SM_Kit_Floor_4x4", mb, MATS, coll)


def stairs():
    mb = MB()
    N, RISE, RUN, W = 20, 3.5 / 20, 0.30, 2.0
    pts = [(0.0, 0.0)]
    for i in range(N):
        y = -i * RUN
        pts.append((y, (i + 1) * RISE))
        pts.append((y - RUN, (i + 1) * RISE))
    pts.append((-N * RUN, 3.5 - 0.35))
    pts.append((-1.2, 0.0))
    # profile() wants (a,b) where plane 'YZ' -> (y,z), extruded along X
    mb.profile(pts, -W / 2 + 0.12, W / 2 - 0.12, BODY, plane='YZ')
    # stringers both sides, rising 0.3 above the step line, chamfered ends
    for sx in (-1, 1):
        x0, x1 = (sx * (W / 2 - 0.12), sx * W / 2)
        sp = [(0.25, 0.0), (0.25, 0.45), (-N * RUN, 3.5 + 0.3), (-N * RUN - 0.05, 3.5 + 0.3),
              (-N * RUN - 0.05, 3.5 - 0.45), (-1.4, -0.0)]
        mb.profile(sp, min(x0, x1), max(x0, x1), TRIM, bevel=0.01, plane='YZ')
        # light strip along the stringer top
        L = math.hypot(N * RUN + 0.25, 3.5 - 0.15)
        ang = math.atan2(3.5 - 0.15, N * RUN + 0.25)
        mid = Vector((sx * (W / 2 - 0.06), (0.25 - N * RUN) / 2, (0.45 + 3.5 + 0.3) / 2 + 0.012))
        mb.box(mid, (0.04, L * 0.92, 0.02), LIGHT, rot=Matrix.Rotation(-ang, 3, 'X').to_euler())
    # step nosings: dark metal edge on each tread, accent on first and last
    for i in range(N):
        y = -i * RUN - 0.025
        z = (i + 1) * RISE - 0.012
        mi = ACCENT if i in (0, N - 1) else TRIM
        mb.box((0, y, z), (W - 0.26, 0.05, 0.03), mi)
    return finish("SM_Kit_Stairs_3m5", mb, MATS, coll)


def crate():
    mb = MB()
    L, D, Hh = 1.3, 0.85, 0.95
    c = 0.14
    prof = [(-D / 2 + c, 0.04), (D / 2 - c, 0.04), (D / 2, c + 0.04), (D / 2, Hh - c), (D / 2 - c, Hh),
            (-D / 2 + c, Hh), (-D / 2, Hh - c), (-D / 2, c + 0.04)]
    mb.profile(prof, -L / 2 + 0.08, L / 2 - 0.08, OLIVE, bevel=0.012, plane='YZ')
    # end caps (dark, slightly bigger) at both ends
    cap = [(-D / 2 + c - 0.02, 0.0), (D / 2 - c + 0.02, 0.0), (D / 2 + 0.03, c + 0.02), (D / 2 + 0.03, Hh - c + 0.01),
           (D / 2 - c + 0.02, Hh + 0.03), (-D / 2 + c - 0.02, Hh + 0.03), (-D / 2 - 0.03, Hh - c + 0.01), (-D / 2 - 0.03, c + 0.02)]
    for sx in (-1, 1):
        x0 = sx * (L / 2 - 0.08)
        x1 = sx * L / 2
        mb.profile(cap, min(x0, x1), max(x0, x1), TRIM, bevel=0.015, plane='YZ')
        # handle recess bars
        mb.box((sx * (L / 2 + 0.02), 0, Hh * 0.62), (0.05, 0.36, 0.06), PANEL, bevel=0.01)
    # middle reinforcement band
    band = [(p[0] * 1.03, p[1] * 1.0) for p in prof]
    mb.profile([(y * 1.04, (z - Hh / 2) * 1.04 + Hh / 2) for y, z in prof], -0.08, 0.08, TRIM, bevel=0.01, plane='YZ')
    # orange hazard stripes on the long faces + small holo panel
    for sy in (-1, 1):
        y = sy * (D / 2 + 0.004)
        for k in range(3):
            mb.box((-0.38 + k * 0.1, y, Hh * 0.55), (0.05, 0.01, 0.28), ACCENT, rot=Matrix.Rotation(math.radians(25), 3, 'Y').to_euler())
        mb.box((0.36, y, Hh * 0.62), (0.22, 0.014, 0.12), TRIM, bevel=0.008)
        mb.box((0.36, sy * (D / 2 + 0.011), Hh * 0.62), (0.17, 0.004, 0.07), LIGHT)
    # lid seam + latches on top
    mb.box((0, 0, Hh + 0.003), (L - 0.3, 0.02, 0.01), TRIM)
    for lx in (-0.3, 0.3):
        mb.box((lx, 0, Hh + 0.012), (0.12, 0.08, 0.03), PANEL, bevel=0.008)
    return finish("SM_Prop_Crate_Cover", mb, MATS, coll)


def barrier():
    mb = MB()
    L, Hh = 2.0, 1.1
    prof = [(-0.42, 0.0), (0.42, 0.0), (0.42, 0.12), (0.2, 0.32), (0.16, Hh - 0.08), (0.08, Hh), (-0.08, Hh),
            (-0.16, Hh - 0.08), (-0.2, 0.32), (-0.42, 0.12)]
    mb.profile(prof, -L / 2 + 0.06, L / 2 - 0.06, BODY, bevel=0.012, plane='YZ')
    for sx in (-1, 1):
        x0, x1 = sx * (L / 2 - 0.06), sx * L / 2
        mb.profile([(y * 1.06, z * 1.01) for y, z in prof], min(x0, x1), max(x0, x1), TRIM, bevel=0.01, plane='YZ')
    # side armour plates following the slope, light slit, forklift slots at the bottom
    for sy in (-1, 1):
        ang = math.atan2(0.04, Hh - 0.4) * sy
        mb.box((0, sy * 0.192, 0.72), (L - 0.4, 0.03, 0.62), PANEL, bevel=0.012, rot=Matrix.Rotation(-ang, 3, 'X').to_euler())
        mb.box((0, sy * 0.2, 0.55), (L - 0.7, 0.03, 0.035), LIGHT, rot=Matrix.Rotation(-ang, 3, 'X').to_euler())
        mb.box((0.62, sy * 0.21, 0.86), (0.18, 0.02, 0.08), ACCENT, rot=Matrix.Rotation(-ang, 3, 'X').to_euler())
    for sx in (-0.5, 0.5):
        mb.box((sx, 0, 0.05), (0.28, 0.9, 0.08), TRIM)
    return finish("SM_Prop_Barrier_2m", mb, MATS, coll)


coll = begin("BL_Kit_FloorStairsCover")
pieces = {"SM_Kit_Floor_4x4": floor_tile(), "SM_Kit_Stairs_3m5": stairs(),
          "SM_Prop_Crate_Cover": crate(), "SM_Prop_Barrier_2m": barrier()}
views = {"SM_Kit_Floor_4x4": (-30, 35), "SM_Kit_Stairs_3m5": (-125, 20), "SM_Prop_Crate_Cover": (-35, 20),
         "SM_Prop_Barrier_2m": (-40, 15)}
out = {}
for n, o in pieces.items():
    cat = "Environment" if n.startswith("SM_Kit") else "Environment/Props"
    st = Stage(n, coll, [o], floor_z=(-0.2 if n == "SM_Kit_Floor_4x4" else None))
    yaw, pitch = views[n]
    st.shoot(LOG_BLENDER + "/" + n + ".png", yaw_deg=yaw, pitch_deg=pitch)
    st.cleanup()
    fbx = export_fbx([o], ART + "/" + cat + "/" + n + ".fbx")
    out[n] = {"tris": tris(o), "size": [round(v, 3) for v in o.dimensions], "fbx": rel(fbx)}
result = out
