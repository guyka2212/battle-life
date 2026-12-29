# md remake: Shop icons of the remade guns, 512 x 256, transparent, barrel to the right like every weapon icon, 16 px free above and below. Pistol = the dual pair (the second one behind, higher and tilted).
#   args: <out folder> <AssaultRifle|Pistol|Shotgun|Sniper|LMG|EnergyRifle|SMG> [skin,skin] [samples]     <shop id>.png (base look = the item's skin in WeaponSkins.json: NeonCyan for the energy rifle, Gunmetal for the others) and <shop id>__<skin>.png for all nine skins. BL_GUN_DIR = folder of the gun (default remake/final)
O_ = SCRIPT_ARGS[0]; assert "Assets" not in O_; G_ = SCRIPT_ARGS[1]; ID = {"AssaultRifle": "wpn_ar_vanguard", "Pistol": "wpn_pistol_m9", "Shotgun": "wpn_shotgun_breach", "Sniper": "wpn_sniper_longbow", "LMG": "wpn_lmg_bulwark", "EnergyRifle": "wpn_energy_arc", "SMG": "wpn_smg_wasp"}[G_]; K_ = SCRIPT_ARGS[2].split(",") if len(SCRIPT_ARGS) > 2 and SCRIPT_ARGS[2] else None; S_ = SCRIPT_ARGS[3] if len(SCRIPT_ARGS) > 3 else "48"; FP_LIB = 1; SCRIPT_ARGS = [O_ + "/x.png", "", "", G_, "x", "256", S_, "0"]
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/fp_view.py", encoding="utf-8").read())
import shutil
A_ = gun_obs(G_); B_ = gun_obs(G_) if G_ == "Pistol" else []; GLOWS = .5      # emission strength; with the Standard tone map (AgX bleaches bright cyan and pink)
def put(ob, loc, tilt):
    r = root(ob, 0); r.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(tilt), 4, 'X') @ r.matrix_world
if B_: put(A_, (0, .085, -.010), 0); put(B_, (.055, -.085, .010), -10)
bpy.context.view_layer.update(); USED = set(A_ + B_)
for o in bpy.data.objects:
    if o.type == 'MESH' and o not in USED: o.hide_render = True
sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; d = os.environ.get("BL_GUN_DIR", FRD + "final") + "/Textures/T_Wpn_" + G_; os.makedirs(O_, exist_ok=True); result = {}
pts = [o.matrix_world @ v.co for o in USED if o.type == 'MESH' for v in o.data.vertices]; ys = [p.y for p in pts]; zs = [p.z for p in pts]; c = Vector((0, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2)); size = max((max(ys) - min(ys)) * 1.04, (max(zs) - min(zs)) * 512 / 224)
cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.ortho_scale = size; cam.data.clip_start = .01; x = Vector((0, -1, 0)); f = Vector((-1, 0, 0)); M_ = Matrix((x, Vector((0, 0, 1)), f)).transposed().to_4x4(); M_.translation = c + f * 1.; cam.matrix_world = M_
for i, (v, e, s, col) in enumerate((((-1.2, -.5, 1.1), 22, .8, (1, .97, .92)), ((-1.1, .9, -.2), 10, 1., (.8, .88, 1)), ((.7, .1, .9), 26, .6, (.6, .8, 1)))):
    l = bpy.data.lights.new("ic%d" % i, 'AREA'); l.energy = e; l.size = s; l.color = col; q = bpy.data.objects.new(l.name, l); sc.collection.objects.link(q); q.location = c + Vector(v); q.rotation_euler = (c - q.location).to_track_quat('-Z', 'Y').to_euler()
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -.8
for k in (K_ or list(WS)):
    m = pbr("ic_" + k, d + "_%s_BaseColor.png" % k, d + "_MaskMap.png", d + "_Normal.png", d + "_%s_Emission.png" % k, GLOWS)
    for o in USED:
        if o.type == 'MESH':
            for s in o.material_slots:
                if not s.material.name.startswith("fpw_"): s.material = m
    p = O_ + "/%s__%s.png" % (ID, k.lower()); sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 512, 256, 100; sc.render.filepath = p; bpy.ops.render.render(write_still=True); result[k] = os.path.getsize(p)
    if k == {"EnergyRifle": "NeonCyan"}.get(G_, "Gunmetal"): shutil.copyfile(p, O_ + "/%s.png" % ID)
