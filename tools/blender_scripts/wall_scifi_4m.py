# md: modular sci-fi wall, 4 m wide x 3.5 m tall x 0.4 m thick (Halo-style panels, blue light strip).
# Pivot at bottom-centre, 1 unit = 1 m. Builds into its own collection and leaves the rest of the scene alone.
import bpy, bmesh, math, os
from mathutils import Vector

PROJECT = r"C:/Users/User/Documents/battle life/battle lifebattle life"
NAME = "SM_Wall_SciFi_4m"
COLL = "BL_" + NAME
LOGDIR = os.environ.get("BL_LOGDIR") or PROJECT + "/" + "log/2026-12-15_0725"

# --- fresh collection --------------------------------------------------------
old = bpy.data.collections.get(COLL)
if old:
    for o in list(old.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(COLL)
bpy.context.scene.collection.children.link(coll)

def mat(name, color, metal=0.0, rough=0.5, emit=None, strength=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m

M_BODY  = mat("M_Wall_Body",  (0.55, 0.57, 0.60), 0.6, 0.45)
M_PANEL = mat("M_Wall_Panel", (0.32, 0.35, 0.40), 0.7, 0.35)
M_TRIM  = mat("M_Wall_Trim",  (0.10, 0.11, 0.13), 0.9, 0.30)
M_LIGHT = mat("M_Wall_Light", (0.05, 0.35, 1.00), 0.0, 0.20, emit=(0.15, 0.55, 1.0), strength=12.0)
MATS = [M_BODY, M_PANEL, M_TRIM, M_LIGHT]

bm = bmesh.new()

def box(cx, cy, cz, sx, sy, sz, mi, bevel=0.0):
    r = bmesh.ops.create_cube(bm, size=1.0)
    verts = r["verts"]
    for v in verts:
        v.co = Vector((v.co.x * sx + cx, v.co.y * sy + cy, v.co.z * sz + cz))
    faces = {f for v in verts for f in v.link_faces}
    for f in faces:
        f.material_index = mi
    if bevel > 0:
        edges = list({e for v in verts for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=2, profile=0.5, affect='EDGES')

W, H, T = 4.0, 3.5, 0.4
# Core slab (Y is thickness in Blender; exported as Z-forward for Unity)
box(0, 0, H / 2, W, T, H, 0, bevel=0.02)
# Base and top trims
box(0, 0, 0.12, W + 0.04, T + 0.12, 0.24, 2, bevel=0.015)
box(0, 0, H - 0.09, W + 0.04, T + 0.08, 0.18, 2, bevel=0.015)
# Raised armour panels on both faces, split by the light channel
for side in (-1, 1):
    y = side * (T / 2 + 0.03)
    for px in (-1.05, 1.05):
        box(px, y, 1.55, 1.6, 0.06, 2.3, 1, bevel=0.025)
        box(px, side * (T / 2 + 0.065), 2.45, 1.2, 0.02, 0.12, 2, bevel=0.005)   # panel seam strip
    # Vertical light strip in the channel
    box(0, side * (T / 2 + 0.012), 1.55, 0.08, 0.025, 2.3, 3)
    # Bolts
    for bx in (-1.75, -0.35, 0.35, 1.75):
        for bz in (0.5, 2.6):
            box(bx, side * (T / 2 + 0.07), bz, 0.07, 0.03, 0.07, 2)

me = bpy.data.meshes.new(NAME)
bm.to_mesh(me)
bm.free()
for m in MATS:
    me.materials.append(m)
for p in me.polygons:
    p.use_smooth = False
obj = bpy.data.objects.new(NAME, me)
coll.objects.link(obj)

# --- preview render ----------------------------------------------------------
scene = bpy.context.scene
cam_data = bpy.data.cameras.new(NAME + "_Cam")
cam = bpy.data.objects.new(NAME + "_Cam", cam_data)
coll.objects.link(cam)
cam.location = (4.6, -6.2, 2.6)
direction = Vector((0, 0, 1.6)) - cam.location
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
cam_data.lens = 40

sun_data = bpy.data.lights.new(NAME + "_Sun", 'SUN')
sun_data.energy = 4.0
sun = bpy.data.objects.new(NAME + "_Sun", sun_data)
sun.rotation_euler = (math.radians(50), 0, math.radians(35))
coll.objects.link(sun)

ground_me = bpy.data.meshes.new(NAME + "_Ground")
gbm = bmesh.new(); bmesh.ops.create_grid(gbm, x_segments=1, y_segments=1, size=8); gbm.to_mesh(ground_me); gbm.free()
ground_me.materials.append(mat("M_Preview_Ground", (0.08, 0.09, 0.1), 0.0, 0.8))
ground = bpy.data.objects.new(NAME + "_Ground", ground_me)
coll.objects.link(ground)

if scene.world is None:
    scene.world = bpy.data.worlds.new("World")
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.02, 0.04, 0.08, 1)
    bg.inputs[1].default_value = 0.6

prev_cam = scene.camera
scene.camera = cam
for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        scene.render.engine = engine
        break
    except TypeError:
        pass
try:
    scene.eevee.use_bloom = True
except AttributeError:
    pass
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
scene.render.image_settings.file_format = 'JPEG'
os.makedirs(LOGDIR + "/blender", exist_ok=True)
render_path = LOGDIR + "/blender/" + NAME + ".jpg"
scene.render.filepath = render_path
bpy.ops.render.render(write_still=True)
scene.camera = prev_cam

# --- export FBX (mesh only) ---------------------------------------------------
out_dir = PROJECT + "/Assets/_BattleLife/Art/Models/Environment"
os.makedirs(out_dir, exist_ok=True)
fbx_path = out_dir + "/" + NAME + ".fbx"
for o in bpy.context.view_layer.objects:
    o.select_set(False)
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
bpy.ops.export_scene.fbx(
    filepath=fbx_path, use_selection=True, object_types={'MESH'},
    apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS',
    axis_forward='-Z', axis_up='Y', bake_space_transform=True,
    mesh_smooth_type='FACE', use_mesh_modifiers=True, add_leaf_bones=False)

# --- save Blender source next to the repo (not inside Assets) ----------------
src_dir = PROJECT + "/art_source/environment"
os.makedirs(src_dir, exist_ok=True)

tris = sum(len(p.vertices) - 2 for p in me.polygons)
dims = obj.dimensions
result = {
    "object": NAME, "tris": tris,
    "size_m": [round(dims.x, 3), round(dims.y, 3), round(dims.z, 3)],
    "materials": [m.name for m in MATS],
    "render": render_path, "fbx": fbx_path,
}
