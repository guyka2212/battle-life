# md: small two-storey sci-fi outpost assembled only from the modular kit (8 x 8 m footprint, 2 x 3.5 m storeys),
# exterior stairs up to a second-floor door, roof parapet + rooftop unit. One merged mesh, pivot at ground centre.
# Needs the kit pieces in the open Blender file; builds them first if missing.
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/_bl_common.py", encoding="utf-8").read())

SCRIPTS = PROJECT + "/tools/blender_scripts/"
need = ["SM_Kit_Wall_4m", "SM_Kit_WallDoor_4m", "SM_Kit_WallWindow_4m", "SM_Kit_Pillar_Corner",
        "SM_Kit_Floor_4x4", "SM_Kit_Stairs_3m5"]
for scr, names in (("env_kit_walls.py", need[:4]), ("env_kit_floor_stairs_cover.py", need[4:])):
    if any(n not in bpy.data.objects for n in names):
        exec(open(SCRIPTS + scr, encoding="utf-8").read())

MATS = list(bpy.data.objects["SM_Kit_Floor_4x4"].data.materials)   # Body, Panel, Trim, Light, Accent, Olive
BODY, PANEL, TRIM, LIGHT, ACCENT, OLIVE = range(6)
NAME = "SM_Bld_SciFi_Outpost_2F"
coll = begin("BL_" + NAME)
mb = MB()
bm = mb.bm
placed = 0


def place(piece, x, y, z, rot_deg=0):
    global placed
    src = bpy.data.objects[piece].data
    tmp = src.copy()
    tmp.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot_deg), 4, 'Z'))
    bm.from_mesh(tmp)
    bpy.data.meshes.remove(tmp)
    placed += 1


S = 3.5
W4, DOOR, WIN = "SM_Kit_Wall_4m", "SM_Kit_WallDoor_4m", "SM_Kit_WallWindow_4m"
# (piece at x=-2 / y=-2, piece at x=+2 / y=+2) per side and storey
layout = {
    0: {"front": (WIN, DOOR), "back": (W4, WIN), "left": (WIN, W4), "right": (W4, WIN)},
    1: {"front": (WIN, WIN), "back": (W4, W4), "left": (W4, WIN), "right": (W4, DOOR)},
}
for storey, sides in layout.items():
    z = storey * S
    for i, c in enumerate((-2, 2)):
        place(sides["front"][i], c, -4, z, 0)
        place(sides["back"][i], c, 4, z, 180)
        place(sides["left"][i], -4, c, z, 90)
        place(sides["right"][i], 4, c, z, 90)
    for px in (-4, 4):
        for py in (-4, 4):
            place("SM_Kit_Pillar_Corner", px, py, z)
for z in (0.0, S, 2 * S):
    for fx in (-2, 2):
        for fy in (-2, 2):
            place("SM_Kit_Floor_4x4", fx, fy, z)

# exterior stairs on the right side, climbing toward +Y to a landing at the upper door (y=+2)
SX = 5.3
place("SM_Kit_Stairs_3m5", SX, -5.0, 0.0, 180)
mb.box((SX, 2.0, S - 0.12), (2.1, 2.1, 0.24), PANEL, bevel=0.015)
mb.box((SX, 2.0, S - 0.26), (2.2, 2.2, 0.06), TRIM, bevel=0.01)
for lx, ly in ((SX + 0.9, 1.15), (SX + 0.9, 2.85)):
    mb.box((lx, ly, (S - 0.3) / 2), (0.2, 0.2, S - 0.3), TRIM, bevel=0.02)            # landing legs
# landing guard rail (outer edge + back edge)
mb.box((SX + 1.0, 2.0, S + 0.55), (0.08, 2.1, 0.08), TRIM, bevel=0.01)
mb.box((SX, 3.0, S + 0.55), (2.1, 0.08, 0.08), TRIM, bevel=0.01)
for k in range(3):
    mb.box((SX + 1.0, 1.05 + k * 0.95, S + 0.28), (0.06, 0.06, 0.55), TRIM)
mb.box((SX + 1.0, 2.0, S + 0.6), (0.03, 1.9, 0.025), LIGHT)

# roof parapet ring + accents
RZ = 2 * S
for sx, sy, lx, ly in ((0, -4, 8.7, 0.45), (0, 4, 8.7, 0.45), (-4, 0, 0.45, 8.7), (4, 0, 0.45, 8.7)):
    mb.box((sx, sy, RZ + 0.25), (lx, ly, 0.5), BODY, bevel=0.03, seg=2)
    mb.box((sx, sy, RZ + 0.52), (lx + 0.04, ly + 0.04, 0.06), TRIM, bevel=0.01)
for sy in (-1, 1):
    mb.box((0, sy * 4.24, RZ + 0.25), (3.0, 0.02, 0.06), LIGHT)
    mb.box((-3.2, sy * 4.24, RZ + 0.25), (0.8, 0.02, 0.18), ACCENT)
# rooftop unit (comms / HVAC block) with an antenna for a readable skyline silhouette
mb.box((-1.6, 1.4, RZ + 0.6), (2.2, 1.6, 1.2), OLIVE, bevel=0.06, seg=2)
mb.box((-1.6, 1.4, RZ + 1.24), (2.0, 1.4, 0.08), TRIM, bevel=0.01)
for k in range(4):
    mb.box((-2.4 + k * 0.5, 0.58, RZ + 0.65), (0.3, 0.03, 0.6), TRIM, bevel=0.01)
mb.cyl((1.8, 2.0, RZ + 1.6), 0.05, 3.2, mi=TRIM, seg=8)
mb.cyl((1.8, 2.0, RZ + 0.1), 0.25, 0.2, mi=TRIM, seg=12)
mb.cyl((1.8, 2.0, RZ + 3.25), 0.06, 0.1, mi=LIGHT, seg=8)
mb.box((1.8, 2.0, RZ + 2.4), (0.8, 0.04, 0.04), TRIM)
mb.box((1.8, 2.0, RZ + 2.9), (0.5, 0.04, 0.04), TRIM)
# ground slab apron so the building sits on something
mb.box((0, 0, -0.25), (9.4, 9.4, 0.3), TRIM, bevel=0.03)

obj = finish(NAME, mb, MATS, coll)
st = Stage(NAME, coll, [obj])
st.shoot(LOG_BLENDER + "/" + NAME + ".png", yaw_deg=-38, pitch_deg=16)
st.turntable(LOG_BLENDER + "/" + NAME + "_turntable.png", views=(-38, 52, 142, 232), pitch=18)
st.cleanup()
fbx = export_fbx([obj], ART + "/Environment/Buildings/" + NAME + ".fbx")
result = {"object": NAME, "pieces_placed": placed, "tris": tris(obj), "size": [round(v, 2) for v in obj.dimensions], "fbx": rel(fbx)}
