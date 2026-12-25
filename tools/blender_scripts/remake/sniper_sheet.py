# md remake: sniper review sheets. BL_GUN_DIR = folder with the new SM_Wpn_Sniper.fbx + Textures (default remake/final).
#   args: <out folder> <job,job,...> [tile height=360] [samples=16]      jobs: old (old top, new bottom), close, skins, parts (exploded, needs SM_Wpn_Sniper_v2.blend in BL_GUN_DIR), bolt (closed, turned up, pulled back)
JOB_ = SCRIPT_ARGS[1].split(","); O_ = SCRIPT_ARGS[0]; H_ = SCRIPT_ARGS[2] if len(SCRIPT_ARGS) > 2 else "360"; FP_LIB = 1; SCRIPT_ARGS = [O_ + "/x.png", "", "", "Sniper", "x", H_, SCRIPT_ARGS[3] if len(SCRIPT_ARGS) > 3 else "16", "0"]
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/fp_view.py", encoding="utf-8").read())
def on(*g):
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = not any(o in x for x in g)
C = (0, -.27, .03); V4 = [(90, 2, C, .66, 2.8), (-52, 14, C, .82, 2.2), (52, 14, C, .82, 2.2)]; TH_ = int(H_); N_ = gun_obs("Sniper")
if "old" in JOB_: P_ = gun_obs("SniperOld"); on(P_); a = [shot(*v) for v in V4]; on(N_); grid([a, [shot(*v) for v in V4]], "sniper_old_top_new_bottom.png")
VC = [(62, 16, (0, -.03, .05), .32, 1.5), (-62, 14, (0, -.03, .05), .32, 1.5), (45, 8, (0, -.68, .01), .36, 1.5), (118, 14, (0, .20, .03), .28, 1.5), (52, -14, (0, -.38, .01), .32, 1.5), (152, 12, (0, -.03, .13), .22, 1.5)]
if "close" in JOB_: on(N_); a = [shot(*v) for v in VC]; grid([a[:2], a[2:4], a[4:]], "sniper_closeups.png")
def nd(ob, e): return next(o for o in ob if o.name.split(".")[0].endswith(e))
if "bolt" in JOB_:
    on(N_); p = nd(N_, "_Bolt"); l0 = p.matrix_world.copy(); a = []; T0 = l0.translation.copy(); v_ = (66, 20, (0, .06, .040), .24, 1.5)
    for deg, back in ((0, 0), (55, 0), (55, .060)): p.matrix_world = Matrix.Translation(T0 + Vector((0, back, 0))) @ Matrix.Rotation(math.radians(-deg), 4, 'Y') @ Matrix.Translation(-T0) @ l0; bpy.context.view_layer.update(); a.append(shot(*v_)); a2 = globals().setdefault("U_", []); a2.append(shot(60, -30, (0, .11, .035), .22, 1.5))
    p.matrix_world = l0; bpy.context.view_layer.update(); grid([a, U_], "sniper_bolt_closed_up_back.png")
if "skins" in JOB_:
    t = []; d = os.environ.get("BL_GUN_DIR", FRD + "final") + "/Textures/T_Wpn_Sniper"; on(N_)
    for k in WS:
        m = pbr("sk_" + k, d + "_%s_BaseColor.png" % k, d + "_MaskMap.png", d + "_Normal.png", d + "_%s_Emission.png" % k, INT[k])
        for o in N_:
            if o.type == 'MESH':
                for s in o.material_slots:
                    if not s.material.name.startswith("fpw_"): s.material = m
        t.append(shot(56, 14, C, .52, 2.2))
    grid([t[0:3], t[3:6], t[6:9]], "sniper_skins.png")
if "parts" in JOB_:
    on(); OF = {"Receiver": (0, 0, .10), "Bolt": (.10, .06, .12), "LowerReceiver": (0, 0, 0), "Grip": (0, .05, -.06), "Trigger": (0, -.005, -.075), "Barrel": (0, -.16, .14), "Forend": (0, -.10, .02), "Bipod": (0, -.10, -.07), "Stock": (0, .10, .07), "CheekPad": (0, .10, .11), "ButtPad": (0, .16, .07), "Rail": (0, 0, .14), "ScopeMount": (0, 0, .17), "Scope": (0, 0, .23), "ScopeTurrets": (0, 0, .30), "Magazine": (0, 0, -.07), "FrontLens": (0, -.06, .23), "Reticle": (0, .13, .23)}
    with bpy.data.libraries.load(os.environ["BL_GUN_DIR"] + "/SM_Wpn_Sniper_v2.blend") as (s_, t_): t_.objects = [n for n in s_.objects if n.startswith("SN_")]
    for o in t_.objects: sc.collection.objects.link(o); o.hide_render = False; o.location = Vector(o.location) + Vector(OF[o.name[3:].split(".")[0]])
    bpy.context.view_layer.update(); grid([[shot(66, 8, (0, -.36, .12), .84, 2.2)]], "sniper_parts.png")
