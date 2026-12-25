# md remake: dual-pistol icons, 512 x 256, transparent, barrels to the right like every weapon icon: the new SM_Wpn_Pistol twice (the second one behind, higher and tilted).
#   args: <out folder> [skin,skin] [samples]     wpn_pistol_m9.png (base look = Gunmetal), wpn_pistol_m9__<skin>.png for all nine skins of SM_Wpn_Pistol_Skins.json
O_ = SCRIPT_ARGS[0]; assert "Assets" not in O_; K_ = SCRIPT_ARGS[1].split(",") if len(SCRIPT_ARGS) > 1 and SCRIPT_ARGS[1] else None; S_ = SCRIPT_ARGS[2] if len(SCRIPT_ARGS) > 2 else "48"; FP_LIB = 1; SCRIPT_ARGS = [O_ + "/x.png", "", "", "Pistol", "x", "256", S_, "0"]
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/fp_view.py", encoding="utf-8").read())
import shutil
A_ = gun_obs("Pistol"); B_ = gun_obs("Pistol")
def put(ob, loc, tilt):
    r = root(ob, 0); r.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(tilt), 4, 'X') @ r.matrix_world
put(A_, (0, .085, -.010), 0); put(B_, (.055, -.085, .010), -10); bpy.context.view_layer.update(); USED = set(A_ + B_)
for o in bpy.data.objects:
    if o.type == 'MESH' and o not in USED: o.hide_render = True
sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; d = FRD + "final/Textures/T_Wpn_Pistol"; os.makedirs(O_, exist_ok=True); result = {}
pts = [o.matrix_world @ v.co for o in USED if o.type == 'MESH' for v in o.data.vertices]; ys = [p.y for p in pts]; zs = [p.z for p in pts]; c = Vector((0, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2)); size = max(max(ys) - min(ys), 2 * (max(zs) - min(zs))) * 1.04
cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.ortho_scale = size; cam.data.clip_start = .01; x = Vector((0, -1, 0)); f = Vector((-1, 0, 0)); M_ = Matrix((x, Vector((0, 0, 1)), f)).transposed().to_4x4(); M_.translation = c + f * 1.; cam.matrix_world = M_
for i, (v, e, s, col) in enumerate((((-1.2, -.5, 1.1), 22, .8, (1, .97, .92)), ((-1.1, .9, -.2), 10, 1., (.8, .88, 1)), ((.7, .1, .9), 26, .6, (.6, .8, 1)))):
    l = bpy.data.lights.new("ic%d" % i, 'AREA'); l.energy = e; l.size = s; l.color = col; q = bpy.data.objects.new(l.name, l); sc.collection.objects.link(q); q.location = c + Vector(v); q.rotation_euler = (c - q.location).to_track_quat('-Z', 'Y').to_euler()
for k in (K_ or list(WS)):
    m = pbr("ic_" + k, d + "_%s_BaseColor.png" % k, d + "_MaskMap.png", d + "_Normal.png", d + "_%s_Emission.png" % k, INT[k])
    for o in USED:
        if o.type == 'MESH':
            for s in o.material_slots:
                if not s.material.name.startswith("fpw_"): s.material = m
    p = O_ + "/wpn_pistol_m9__%s.png" % k.lower(); sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 512, 256, 100; sc.render.filepath = p; bpy.ops.render.render(write_still=True); result[k] = os.path.getsize(p)
    if k == "Gunmetal": shutil.copyfile(p, O_ + "/wpn_pistol_m9.png")
