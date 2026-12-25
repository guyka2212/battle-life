# md remake: shotgun review sheets. BL_GUN_DIR = folder with the new SM_Wpn_Shotgun.fbx + Textures (default remake/final).
#   args: <out folder> <job,job,...> [tile height=360] [samples=16]      jobs: old (old top, new bottom), close, skins, parts (exploded, needs SM_Wpn_Shotgun_v2.blend in BL_GUN_DIR), pump (forward and back)
JOB_ = SCRIPT_ARGS[1].split(","); O_ = SCRIPT_ARGS[0]; H_ = SCRIPT_ARGS[2] if len(SCRIPT_ARGS) > 2 else "360"; FP_LIB = 1; SCRIPT_ARGS = [O_ + "/x.png", "", "", "Shotgun", "x", H_, SCRIPT_ARGS[3] if len(SCRIPT_ARGS) > 3 else "16", "0"]
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/fp_view.py", encoding="utf-8").read())
def on(*g):
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = not any(o in x for x in g)
C = (0, -.133, -.02); V4 = [(90, 2, C, .46, 2.2), (-52, 14, C, .56, 1.75), (52, 14, C, .56, 1.75)]; TH_ = int(H_); N_ = gun_obs("Shotgun")
if "old" in JOB_: P_ = gun_obs("ShotgunOld"); on(P_); a = [shot(*v) for v in V4]; on(N_); grid([a, [shot(*v) for v in V4]], "shotgun_old_top_new_bottom.png")
VC = [(62, 16, (0, -.05, .01), .27, 1.5), (-62, 14, (0, -.05, .01), .27, 1.5), (42, 8, (0, -.44, .03), .24, 1.5), (118, 14, (0, .20, .03), .26, 1.5)]
if "close" in JOB_: on(N_); a = [shot(*v) for v in VC]; grid([a[:2], a[2:]], "shotgun_closeups.png")
def nd(ob, e): return next(o for o in ob if o.name.split(".")[0].endswith(e))
if "pump" in JOB_:
    on(N_); p = nd(N_, "_Pump"); l0 = p.matrix_world.copy(); a = [shot(62, 12, (0, -.33, .02), .28, 1.9)]; p.matrix_world = Matrix.Translation((0, .045, 0)) @ l0; bpy.context.view_layer.update(); a.append(shot(62, 12, (0, -.33, .02), .28, 1.9)); p.matrix_world = l0; bpy.context.view_layer.update(); grid([a], "shotgun_pump_forward_and_back.png")
if "skins" in JOB_:
    t = []; d = os.environ.get("BL_GUN_DIR", FRD + "final") + "/Textures/T_Wpn_Shotgun"; on(N_)
    for k in WS:
        m = pbr("sk_" + k, d + "_%s_BaseColor.png" % k, d + "_MaskMap.png", d + "_Normal.png", d + "_%s_Emission.png" % k, INT[k])
        for o in N_:
            if o.type == 'MESH':
                for s in o.material_slots:
                    if not s.material.name.startswith("fpw_"): s.material = m
        t.append(shot(60, 14, C, .56, 1.9))
    grid([t[0:3], t[3:6], t[6:9]], "shotgun_skins.png")
if "parts" in JOB_:
    on(); OF = {"Receiver": (0, 0, .10), "Bolt": (.10, 0, .10), "LowerReceiver": (0, 0, 0), "Grip": (0, .05, -.06), "Trigger": (0, -.005, -.075), "Barrel": (0, -.10, .16), "HeatShield": (0, -.10, .25), "MagazineTube": (0, -.10, .06), "Pump": (0, -.10, -.03), "Stock": (0, .12, .06), "CheekPad": (0, .12, .11), "ButtPad": (0, .18, .06), "Rail": (0, 0, .15), "ReflexSight": (0, 0, .20), "ShellHolder": (0, .27, -.13), "Shells": (0, .43, -.13), "Magazine": (0, 0, -.07), "SightGlass": (0, 0, .20)}
    with bpy.data.libraries.load(os.environ["BL_GUN_DIR"] + "/SM_Wpn_Shotgun_v2.blend") as (s_, t_): t_.objects = [n for n in s_.objects if n.startswith("SG_")]
    for o in t_.objects: sc.collection.objects.link(o); o.hide_render = False; o.location = Vector(o.location) + Vector(OF[o.name[3:].split(".")[0]])
    bpy.context.view_layer.update(); grid([[shot(64, 8, (0, -.13, .055), .66, 2.05)]], "shotgun_parts.png")
