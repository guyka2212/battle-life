# md: the Brood's attacks and reactions as one short film, 30 fps, 1280x720 frames. args: <blend> <out folder for frames> <first> <last> [stride] ; last = -1 prints the shot list only
#   plays the same poses the export writes; the root moves only where the game has to move it (walk, charge, turn), with the speed curves from the JSON
import bpy, math, os, time, numpy as np
from mathutils import Matrix, Vector
R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; BL, OUT = SCRIPT_ARGS[:2]; F0, F1 = int(SCRIPT_ARGS[2]), int(SCRIPT_ARGS[3]); STP = int(SCRIPT_ARGS[4]) if len(SCRIPT_ARGS) > 4 else 1; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=BL); sc = bpy.context.scene; V_RIG = bpy.data.objects["SK_Zombie_Brood_Rig"]; V_RIG.animation_data_clear()
for o in bpy.data.objects:
    if o.type == 'MESH' and "_LOD" in o.name: o.hide_render = not o.name.endswith("LOD0")
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "brood_parts.py", "brood_rig.py", "brood_motion.py", "brood_clips.py", "colossus_stage.py"): exec(open(R_ + "zombies/" + f_, encoding="utf-8").read())
V_L = 4; V_RUN = V_L * CT * CV; V_WY = V_RUN + 1.45                                       # rounds of the charge loop, metres they cover, where the crash wall stands
# (label, [clips one after the other], extra seconds of Idle or last frame, camera(u, y of the root) -> place, target, field of view, wall, soldier (x, y, turn) or None, light yaw)
V_SHOTS = [
    ("Sees the player", ["Notice"], .1, lambda u, y: ((-3.0, -7.4, 1.6), (.5, -.2, 1.35), 40), None, (2.1, -.6, -30), -30),
    ("Walk", ["Walk"] * 3, 0, lambda u, y: ((-6.6, y - 3.8, 1.6), (0, y + .1, 1.2), 46), None, (1.8, -3.4, -50), -60),
    ("Club smash: arm goes up as a warning, then slams", ["Club_Smash"], .3, lambda u, y: ((-6.4, -6.0, 1.9), (0, -1.1, 1.5 - .25 * st(.95, 1.15, u)), 54), None, (-.37, -3.0, 180), -45),
    ("Blade stab: holds the blade out as a warning", ["Blade_Stab"], .1, lambda u, y: ((-1.6, -8.2, 1.6), (.2, 0, 1.35), 40), None, (-2.2, .2, 0), -15),
    ("Blade stab through a door", ["Blade_Stab"], .1, lambda u, y: ((6.6, -5.0, 1.8), (0, -1.5, 1.35), 48), "door", (.1, -3.35, 180), 50),
    ("Blade stab through a window", ["Blade_Stab"], .1, lambda u, y: ((5.6, -6.6, 2.0), (0, -1.6, 1.4), 46), "window", (.1, -3.35, 180), 40),
    ("Charge: rears up as a warning, then runs", ["Charge_Start"] + ["Charge_Loop"] * V_L + ["Charge_Stop"], .2, lambda u, y: ((-7.6, y - 4.0, 1.7), (0, y - .2, 1.5), 50), None, (1.9, -6.5, -50), -60),
    ("Charge into a wall: dazed, sac open", ["Charge_Loop"] * V_L + ["Charge_Wall"], .1, lambda u, y: ((-7.2, -V_RUN + 1.2 + 1.2 * st(0, 3.5, u), 2.0), (0, max(min(y, -V_RUN + 5), -V_RUN) + .1, 1.45), 52), "crash", (2.3, -V_RUN + 1.6, -60), -75),
    ("Hit, then stagger", ["Hit", "Stagger"], 0, lambda u, y: ((5.0, -5.8, 1.7), (0, 0, 1.3), 44), None, None, 40),
    ("Sac burst: the sac is the weak spot", ["Sac_Burst"], .1, lambda u, y: ((-5.2, 5.6, 2.4), (0, .5, 1.35), 44), None, None, -140),
    ("Death", ["Death"], .9, lambda u, y: ((-5.6, -5.4, 2.3), (.1, .1, 1.5 - .6 * st(.5, 1.2, u)), 46), None, (2.2, .2, -40), -50)]
V_HITS = {2: [62], 7: [round(V_L * CT * 60) + 3], 10: [59]}; V_T = [sum(CLIPS[c]["T"] for c in s[1]) + s[2] for s in V_SHOTS]; V_START = np.cumsum([0] + [round(x * 30) for x in V_T]); V_LAST = int(V_START[-1]) - 1; result = dict(frames=V_LAST + 1, seconds=round((V_LAST + 1) / 30, 1), shots={s[0]: int(a) for s, a in zip(V_SHOTS, V_START)})
if F1 >= 0:
    stage(16); sc.view_settings.exposure += .55; sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93; d = 1.9
    C_ = mat("wallw", (.34, .33, .30), .9); w_ = lambda n, x0, x1, z0, z1: box(n, (x0, -d - .4, z0), (x1, -d, z1), C_)          # narrow pieces of wall, so the camera sees both sides
    V_W = dict(door=[w_("u1", -1.15, -.75, 0, 2.9), w_("u2", .75, 1.15, 0, 2.9), w_("u3", -.75, .75, 2.4, 2.9)], window=[w_("v1", -1.2, -.8, 0, 2.7), w_("v2", .8, 1.2, 0, 2.7), w_("v3", -.8, .8, 2.2, 2.7), w_("v4", -.8, .8, 0, 1.0)], crash=[box("v5", (-1.6, -V_WY - .4, 0), (5, -V_WY, 3.2), C_)])
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=R_ + "final/SK_Player_Soldier.fbx"); new = [o for o in bpy.data.objects if o not in before]; V_SOL = bpy.data.objects.new("sol", None); sc.collection.objects.link(V_SOL)
    for o in new:
        if o.parent is None: o.parent = V_SOL
    V_SM = [o for o in new if o.type == 'MESH']; low_ = [o for o in V_SM if "LOD1" in o.name or "LOD2" in o.name]
    for o in low_: o.hide_render = True
    tm = bpy.data.materials.new("txt"); tm.use_nodes = True; tn_ = tm.node_tree; tn_.nodes.clear(); e_ = tn_.nodes.new("ShaderNodeEmission"); e_.inputs[0].default_value = (.9, .9, .88, 1); tn_.links.new(e_.outputs[0], tn_.nodes.new("ShaderNodeOutputMaterial").inputs[0]); cu = bpy.data.curves.new("txt", 'FONT'); cu.materials.append(tm); bm_ = bpy.data.materials.new("strip"); bm_.use_nodes = True; bt_ = bm_.node_tree; bt_.nodes.clear(); be_ = bt_.nodes.new("ShaderNodeEmission"); be_.inputs[0].default_value = (.012, .013, .016, 1); bt_.links.new(be_.outputs[0], bt_.nodes.new("ShaderNodeOutputMaterial").inputs[0]); bl_ = bpy.data.meshes.new("strip"); bl_.from_pydata([(-1.1, -.60, 0), (1.1, -.60, 0), (1.1, -.482, 0), (-1.1, -.482, 0)], [], [(0, 1, 2, 3)]); bl_.materials.append(bm_); V_ST = bpy.data.objects.new("strip", bl_); sc.collection.objects.link(V_ST); V_ST.parent = cam; V_TX = bpy.data.objects.new("txt", cu); sc.collection.objects.link(V_TX); V_TX.parent = cam; V_CA = {}
    def at(n, t):
        if n not in V_CA: V_CA[n] = build(n)[2]
        return V_CA[n][min(round(t * FPS), len(V_CA[n]) - 1)]
    def play(cl, u):
        """pose and how far the root has moved, u seconds into the shot"""
        y = 0.
        for i, n in enumerate(cl):
            C = CLIPS[n]; ds = C.get("dist", lambda t: 0.)
            if u < C["T"] or (i == len(cl) - 1 and C.get("hold_end")): t = min(u, C["T"]); return at(n, t), y - ds(t)
            y -= ds(C["T"]); u -= C["T"]
        return at("Idle", u), y
    t0 = time.time(); n_ = 0
    for f in range(F0, min(F1, V_LAST) + 1, STP):
        p_ = OUT + "/f%04d.jpg" % f
        if os.path.exists(p_): continue
        i = int(np.searchsorted(V_START, f, 'right')) - 1; lab, cl, ex, cm, wl, sol, ly = V_SHOTS[i]; u = (f - V_START[i]) / 30; D, y = play(cl, u); apply(trs(D)); V_RIG.location = (0, y, 0)
        for k, W_ in V_W.items():
            for o in W_: o.hide_render = k != wl
        for o in V_SM:
            if o not in low_: o.hide_render = sol is None
        if sol: V_SOL.location = (sol[0], sol[1], 0); V_SOL.rotation_euler = (0, 0, math.radians(sol[2]))
        a, b, fov = cm(u, y); s_ = sum(.08 * math.exp(-5 * (u - h / 60)) for h in V_HITS.get(i, []) if u >= h / 60); a = (a[0], a[1], a[2] + s_ * math.sin(u * 62)); look(a, b, fov); light(ly)
        k = math.tan(cam.data.angle / 2); cu.body = lab; V_ST.location = (0, 0, -1.001); V_ST.scale = (k,) * 3; V_TX.location = (-.94 * k, -.54 * k, -1); V_TX.scale = (.075 * k,) * 3; sc.render.filepath = p_; bpy.ops.render.render(write_still=True); n_ += 1
    result.update(rendered=n_, sec_per_frame=round((time.time() - t0) / max(n_, 1), 2))
