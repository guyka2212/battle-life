# md remake: pistol review sheets. BL_GUN_DIR = folder with the new SM_Wpn_Pistol.fbx + Textures (default remake/final).
#   args: <out folder> <job,job,...> [tile height=360] [samples=16]      jobs: old (old top, new bottom), close, skins, parts, mag, pair (as held: the same mesh twice)
JOB_ = SCRIPT_ARGS[1].split(","); O_ = SCRIPT_ARGS[0]; H_ = SCRIPT_ARGS[2] if len(SCRIPT_ARGS) > 2 else "360"; FP_LIB = 1; SCRIPT_ARGS = [O_ + "/x.png", "", "", "Pistol", "x", H_, SCRIPT_ARGS[3] if len(SCRIPT_ARGS) > 3 else "16", "0"]
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/fp_view.py", encoding="utf-8").read())
def on(*g):
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = not any(o in x for x in g)
C = (0, -.06, -.028); V4 = [(90, 2, C, .21, 1.35), (52, 14, C, .22, 1.25), (142, 18, (0, -.04, -.025), .22, 1.1), (100, 60, (0, -.05, .02), .17, 1.35)]; TH_ = int(H_); N_ = gun_obs("Pistol")
if "old" in JOB_: P_ = gun_obs("PistolOld"); on(P_); a = [shot(*v) for v in V4]; on(N_); grid([a, [shot(*v) for v in V4]], "pistol_old_top_new_bottom.png")
VC = [(158, 20, (0, .012, .030), .095, 1.3), (115, 28, (0, -.03, .025), .11, 1.3), (35, 8, (0, -.13, .015), .10, 1.3), (80, 5, (0, .00, -.03), .11, 1.3)]
if "close" in JOB_: on(N_); a = [shot(*v) for v in VC]; grid([a[:2], a[2:]], "pistol_closeups.png")
if "mag" in JOB_:
    on(N_); mg = next(o for o in N_ if o.name.split(".")[0].endswith("_Mag")); l0 = mg.matrix_world.copy(); mg.matrix_world = Matrix.Translation((0, .012, -.10)) @ l0; bpy.context.view_layer.update(); a = [shot(70, 8, (0, .02, -.10), .30, .8), shot(35, -40, (0, .025, -.09), .16, 1.0), shot(75, 25, (0, .035, -.15), .15, 1.0)]; mg.matrix_world = l0; grid([a], "pistol_magazine_out.png")
if "skins" in JOB_:
    t = []; d = os.environ.get("BL_GUN_DIR", FRD + "final") + "/Textures/T_Wpn_Pistol"; on(N_)
    for k in WS:
        m = pbr("sk_" + k, d + "_%s_BaseColor.png" % k, d + "_MaskMap.png", d + "_Normal.png", d + "_%s_Emission.png" % k, INT[k])
        for o in N_:
            if o.type == 'MESH':
                for s in o.material_slots:
                    if not s.material.name.startswith("fpw_"): s.material = m
        t.append(shot(60, 14, C, .22, 1.2))
    grid([t[0:3], t[3:6], t[6:9]], "pistol_skins.png")
