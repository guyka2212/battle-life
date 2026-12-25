# md remake: energy rifle review sheets. BL_GUN_DIR = folder with the new SM_Wpn_EnergyRifle.fbx + Textures (default remake/final).
#   args: <out folder> <job,job,...> [tile height=360] [samples=16]      jobs: old (old top, new bottom), close, skins, parts (exploded, needs SM_Wpn_EnergyRifle_v2.blend in BL_GUN_DIR)
JOB_ = SCRIPT_ARGS[1].split(","); O_ = SCRIPT_ARGS[0]; H_ = SCRIPT_ARGS[2] if len(SCRIPT_ARGS) > 2 else "360"; FP_LIB = 1; SCRIPT_ARGS = [O_ + "/x.png", "", "", "EnergyRifle", "x", H_, SCRIPT_ARGS[3] if len(SCRIPT_ARGS) > 3 else "16", "0"]
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/fp_view.py", encoding="utf-8").read())
def on(*g):
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = not any(o in x for x in g)
C = (0, -.10, .0); V4 = [(90, 2, C, .56, 2.4), (-52, 14, C, .68, 2.2), (52, 14, C, .68, 2.2)]; TH_ = int(H_); N_ = gun_obs("EnergyRifle")
if "old" in JOB_: P_ = gun_obs("EnergyRifleOld"); on(P_); a = [shot(*v) for v in V4]; on(N_); grid([a, [shot(*v) for v in V4]], "energy_rifle_old_top_new_bottom.png")
VC = [(62, 16, (0, -.06, .0), .34, 1.5), (-62, 14, (0, -.06, .0), .34, 1.5), (42, 12, (0, -.42, .02), .30, 1.5), (118, 14, (0, .20, .03), .26, 1.5), (64, 4, (0, -.11, -.08), .20, 1.5), (152, 22, (0, .0, .08), .22, 1.5)]
if "close" in JOB_: on(N_); a = [shot(*v) for v in VC]; grid([a[:2], a[2:4], a[4:]], "energy_rifle_closeups.png")
if "skins" in JOB_:
    t = []; d = os.environ.get("BL_GUN_DIR", FRD + "final") + "/Textures/T_Wpn_EnergyRifle"; on(N_)
    for k in WS:
        m = pbr("sk_" + k, d + "_%s_BaseColor.png" % k, d + "_MaskMap.png", d + "_Normal.png", d + "_%s_Emission.png" % k, INT[k])
        for o in N_:
            if o.type == 'MESH':
                for s in o.material_slots:
                    if not s.material.name.startswith("fpw_"): s.material = m
        t.append(shot(56, 14, C, .46, 2.2))
    grid([t[0:3], t[3:6], t[6:9]], "energy_rifle_skins.png")
if "parts" in JOB_:
    on(); OF = {"Shell": (0, 0, .03), "Core": (0, 0, .13), "LowerReceiver": (0, .0, -.03), "Grip": (0, .05, -.08), "Trigger": (0, .01, -.09), "FrontGrip": (0, -.06, -.01), "CoilLine": (0, -.06, .08), "Emitter": (0, -.13, .01), "Stock": (0, .07, .03), "Capacitors": (0, .07, .10), "CheekPad": (0, .07, .14), "ButtPad": (0, .13, .03), "Sight": (0, -.0, .17), "SightGlass": (0, -.05, .17), "ChargeGauge": (0, .03, .12), "PlasmaCell": (0, -.02, -.10)}
    with bpy.data.libraries.load(os.environ["BL_GUN_DIR"] + "/SM_Wpn_EnergyRifle_v2.blend") as (s_, t_): t_.objects = [n for n in s_.objects if n.startswith("ER_")]
    for o in t_.objects: sc.collection.objects.link(o); o.hide_render = False; o.location = Vector(o.location) + Vector(OF[o.name[3:].split(".")[0]])
    bpy.context.view_layer.update(); grid([[shot(66, 8, (0, -.10, .0), .72, 2.2)]], "energy_rifle_parts.png")
