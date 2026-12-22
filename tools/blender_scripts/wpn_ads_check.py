# md: aim-down-sights check on exported weapon FBXs, using the game's numbers (ViewModel.cs / WeaponViews.cs):
# camera 0.13 m behind Socket_ADS looking along the barrel, near clip 0.05, vertical FOV per weapon, and Unity's own red dot
# (1.2 mm quad, 3 mm on the eye side of the socket). A 1.8 m target stands 20 m and 50 m away, its head on the sight line.
#   blender -b --factory-startup --python _headless.py -- wpn_ads_check.py <folder with SM_Wpn_*.fbx> <out folder> <tag> [guns]
# Also ray-casts the view against the opaque parts: "clear_deg" = radius of the unobstructed circle around the aim point.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_weapons.py", encoding="utf-8").read())
SRC, OUT, TAG = SCRIPT_ARGS[:3]
FOV = {"SM_Wpn_Sniper": 22, "SM_Wpn_LMG": 52, "SM_Wpn_AssaultRifle": 52, "SM_Wpn_EnergyRifle": 52, "SM_Wpn_SMG": 58,
       "SM_Wpn_Shotgun": 64, "SM_Wpn_Pistol": 62}
GUNS = SCRIPT_ARGS[3].split(",") if len(SCRIPT_ARGS) > 3 else list(FOV)
DOT = float(os.environ.get("BL_DOT", "0.0012"))
RELIEF, EYE_Z = 0.13, 1.68
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def add(mb, name, m):
    return finish(name, mb, [m], scene.collection, weighted=False)


def world(dist):
    b = MB(); b.box((0, -60, -0.05), (300, 300, 0.1)); add(b, "Floor", mat("C_Floor", (0.3, 0.25, 0.18), 0, 0.9))
    b = MB(); b.box((0, -80, 4), (160, 1, 8)); add(b, "Wall", mat("C_Wall", (0.5, 0.4, 0.27), 0, 0.9))
    b = MB()
    for sx in (-1, 1):
        b.box((sx * 0.11, -dist, 0.42), (0.15, 0.16, 0.84)); b.box((sx * 0.29, -dist, 1.12), (0.1, 0.12, 0.62))
    b.box((0, -dist, 1.14), (0.44, 0.24, 0.62), bevel=0.04); b.box((0, -dist, 1.5), (0.12, 0.12, 0.1))
    b.cyl((0, -dist, 1.67), 0.105, 0.25, axis='Z', seg=16)
    add(b, "Target", mat("C_Target", (0.12, 0.2, 0.07), 0, 0.8))
    sd = bpy.data.lights.new("Sun", 'SUN'); sd.energy = 4; so = bpy.data.objects.new("Sun", sd)
    so.rotation_euler = (math.radians(50), 0, math.radians(35)); scene.collection.objects.link(so)


def view(gun, dist, path):
    clear()
    bpy.ops.import_scene.fbx(filepath=SRC + "/" + gun + ".fbx")
    objs = list(bpy.context.selected_objects)
    root = next(o for o in objs if o.name.split(".")[0] == gun)
    ads = next(o for o in objs if o.name.startswith("Socket_ADS"))
    root.location = root.location + Vector((0, 0, EYE_Z)); bpy.context.view_layer.update()
    s = ads.matrix_world.translation.copy()
    root.location = root.location + Vector((-s.x, -RELIEF - s.y, EYE_Z - s.z)); bpy.context.view_layer.update()
    skin = {m.name: m for m in apply_skin("Gunmetal") + [glass_mat()]}
    for o in objs:
        if o.type == 'MESH':
            for sl in o.material_slots:
                sl.material = skin[sl.material.name.split(".")[0]]
    skin["Glass"].use_backface_culling = True           # HDRP Lit from an FBX is single sided
    # obstruction, exact triangles of the opaque slots
    from mathutils.bvhtree import BVHTree
    bvhs = []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.type != 'MESH':
            continue
        me = o.evaluated_get(dg).to_mesh()
        vs = [o.matrix_world @ v.co for v in me.vertices]
        ps = [tuple(p.vertices) for p in me.polygons if o.material_slots[p.material_index].material.name != "Glass"]
        bvhs.append(BVHTree.FromPolygons(vs, ps))
    eye = Vector((0, 0, EYE_Z))
    def blocked(th, a):
        d = Vector((math.sin(th) * math.cos(a), -math.cos(th), math.sin(th) * math.sin(a)))
        return any(t.ray_cast(eye + d * 0.05, d, 300)[0] is not None for t in bvhs)
    # rings from 0.7 deg out (inside that is the aiming dot); a ring is blocked when more than 15% of it is (hairlines do not count)
    clear_deg = 0.0
    for i in range(7, 300):
        th = math.radians(i * 0.1)
        if sum(blocked(th, k * math.pi / 60) for k in range(120)) > 18:
            break
        clear_deg = i * 0.1
    world(dist)
    b = MB(); b.box((0, -RELIEF + 0.003, EYE_Z), (DOT, 0.00001, DOT))
    add(b, "Dot", mat("C_Dot", (1, 0.12, 0.08), 0, 0.5, emit=(1, 0.05, 0.03), strength=14))
    cd = bpy.data.cameras.new("Cam"); cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(FOV[gun]); cd.clip_start = 0.05
    cd.clip_end = 500
    cam = bpy.data.objects.new("Cam", cd); scene.collection.objects.link(cam); cam.location = eye
    cam.rotation_euler = (math.radians(90), 0, math.radians(180)); scene.camera = cam
    _setup_render(scene, (960, 540)); scene.view_settings.view_transform = 'Standard'; scene.view_settings.exposure = -0.6
    try: scene.view_settings.look = 'None'
    except TypeError: pass
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.35, 0.45, 0.55, 1); bg.inputs[1].default_value = 0.9
    scene.render.filepath = path; bpy.ops.render.render(write_still=True)
    return {"ads": [round(s.x, 4), round(s.y, 4), round(s.z - EYE_Z, 4)], "clear_deg": round(clear_deg, 1)}


info = {}
for g in GUNS:
    ps = []
    for dist in (20, 50):
        p = OUT + "/_%s_%d.png" % (g, dist); info[g] = view(g, dist, p); ps.append(p)
    stitch(ps, OUT + "/%s_ads_%s_20m_50m.png" % (g, TAG), cols=2)
    for p in ps: os.remove(p)
result = info
