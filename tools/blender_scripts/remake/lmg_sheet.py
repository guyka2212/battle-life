# md remake: LMG review sheets. BL_GUN_DIR = folder with the new SM_Wpn_LMG.fbx + Textures (default remake/final).
#   args: <out folder> <job,job,...> [tile height=360] [samples=16]      jobs: old (old top, new bottom), close, skins, parts (exploded, needs SM_Wpn_LMG_v2.blend in BL_GUN_DIR), cover (feed cover shut, 40 and 75 degrees open; box in, 35 and 75 mm down)
JOB_ = SCRIPT_ARGS[1].split(","); O_ = SCRIPT_ARGS[0]; H_ = SCRIPT_ARGS[2] if len(SCRIPT_ARGS) > 2 else "360"; FP_LIB = 1; SCRIPT_ARGS = [O_ + "/x.png", "", "", "LMG", "x", H_, SCRIPT_ARGS[3] if len(SCRIPT_ARGS) > 3 else "16", "0"]
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/fp_view.py", encoding="utf-8").read())
def on(*g):
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = not any(o in x for x in g)
C = (0, -.20, .0); V4 = [(90, 2, C, .66, 2.4), (-52, 14, C, .82, 2.2), (52, 14, C, .82, 2.2)]; TH_ = int(H_); N_ = gun_obs("LMG")
if "old" in JOB_: P_ = gun_obs("LMGOld"); on(P_); a = [shot(*v) for v in V4]; on(N_); grid([a, [shot(*v) for v in V4]], "lmg_old_top_new_bottom.png")
VC = [(62, 16, (0, -.10, .02), .36, 1.5), (-62, 14, (0, -.10, .02), .36, 1.5), (45, 8, (0, -.58, .01), .32, 1.5), (118, 14, (0, .20, .03), .28, 1.5), (70, 24, (0, -.17, .0), .22, 1.5), (152, 16, (0, -.05, .09), .24, 1.5)]
if "close" in JOB_: on(N_); a = [shot(*v) for v in VC]; grid([a[:2], a[2:4], a[4:]], "lmg_closeups.png")
def nd(ob, e): return next(o for o in ob if o.name.split(".")[0].endswith(e))
if "cover" in JOB_:
    on(N_); p, q = nd(N_, "_Cover"), nd(N_, "_Mag"); l0, m0 = p.matrix_world.copy(), q.matrix_world.copy(); T0 = l0.translation.copy(); a, b = [], []; v_ = (58, 26, (0, -.16, .05), .30, 1.5)
    for deg in (0, 40, 75): p.matrix_world = Matrix.Translation(T0) @ Matrix.Rotation(math.radians(deg), 4, 'X') @ Matrix.Translation(-T0) @ l0; bpy.context.view_layer.update(); a.append(shot(*v_))
    p.matrix_world = l0
    for dz in (0, -.035, -.075): q.matrix_world = Matrix.Translation((0, 0, dz)) @ m0; bpy.context.view_layer.update(); b.append(shot(62, 10, (0, -.16, -.06), .36, 1.5))
    q.matrix_world = m0; bpy.context.view_layer.update(); grid([a, b], "lmg_cover_and_box.png")
if "skins" in JOB_:
    t = []; d = os.environ.get("BL_GUN_DIR", FRD + "final") + "/Textures/T_Wpn_LMG"; on(N_)
    for k in WS:
        m = pbr("sk_" + k, d + "_%s_BaseColor.png" % k, d + "_MaskMap.png", d + "_Normal.png", d + "_%s_Emission.png" % k, INT[k])
        for o in N_:
            if o.type == 'MESH':
                for s in o.material_slots:
                    if not s.material.name.startswith("fpw_"): s.material = m
        t.append(shot(56, 14, C, .52, 2.2))
    grid([t[0:3], t[3:6], t[6:9]], "lmg_skins.png")
if "parts" in JOB_:
    on(); OF = {"Receiver": (0, 0, .02), "SidePanels": (.0, .02, .09), "ChargingHandle": (-.05, 0, .02), "LowerReceiver": (0, .01, -.04), "Grip": (0, .06, -.09), "Trigger": (0, .01, -.10), "Barrel": (0, -.22, .10), "CoolingJacket": (0, -.12, .02), "FrontGrip": (0, -.06, .0), "CarryHandle": (0, -.06, .09), "Bipod": (0, -.12, -.08), "Stock": (0, .08, .02), "CheekPad": (0, .10, .07), "ButtPad": (0, .16, .02), "Rail": (0, .02, .10), "Sight": (0, .02, .16), "SightGlass": (0, -.02, .16), "AmmoCounter": (0, .06, .10), "FeedCover": (0, -.03, .13), "BeltBox": (0, 0, -.12), "BoxRounds": (0, -.17, -.12), "Belt": (.06, .0, -.03)}
    with bpy.data.libraries.load(os.environ["BL_GUN_DIR"] + "/SM_Wpn_LMG_v2.blend") as (s_, t_): t_.objects = [n for n in s_.objects if n.startswith("LG_")]
    for o in t_.objects: sc.collection.objects.link(o); o.hide_render = False; o.location = Vector(o.location) + Vector(OF[o.name[3:].split(".")[0]])
    bpy.context.view_layer.update(); grid([[shot(66, 8, (0, -.30, .0), .80, 2.2)]], "lmg_parts.png")
