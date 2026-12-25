# md: the whole Colossus boss fight set as one film, 30 fps, 1280x720 frames. args: <blend> <out folder for frames> <first> <last> [stride] ; last = -1 prints the shot list only
#   plays the same keys the export writes, with the worm loop layered on top and faded as the JSON says; root moves only where the game has to move it (walk speed, turn yaw)
import bpy, math, os, time, numpy as np
from mathutils import Matrix, Vector
R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; BL, OUT = SCRIPT_ARGS[:2]; F0, F1 = int(SCRIPT_ARGS[2]), int(SCRIPT_ARGS[3]); STP = int(SCRIPT_ARGS[4]) if len(SCRIPT_ARGS) > 4 else 1; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=BL); sc = bpy.context.scene; V_RIG = bpy.data.objects["SK_Zombie_Colossus_Rig"]; V_RIG.animation_data_clear()
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "colossus_parts.py", "colossus_rig.py", "colossus_motion.py", "colossus_clips.py", "colossus_stage.py"): exec(open(R_ + "zombies/" + f_, encoding="utf-8").read())
# (clip, label, seconds, camera(u) -> place, target, field of view, wall: 0 none / -1 arena / metres to a door wall, soldier (x, y, turn) or None, light yaw, clip speed)
mx = lambda a, b, x: tuple(p + (q - p) * x for p, q in zip(a, b))
V_SHOTS = [
    ("Entrance", "Entrance", 6.8, lambda u: ((5.5, -15, 1.75), mx(mx((.6, 8, 5.9), (.6, 8, 8.4), st(2.3, 3.1, u)), (.6, 0, 2.5), st(3.9, 5.0, u)), 56), -1, (2.2, -9.5, 180), -20, 1.),
    ("Notice", "Sees the player", 1.8, lambda u: ((-3.4, -8.2, 1.9), (0, -1.4, 3.0), 42), -1, None, -30, 1.),
    ("Walk", "Walk", 5.6, lambda u: ((-10.5, -6.0 - 3.75 * u, 1.9), (0, -3.6 - 3.75 * u, 2.3), 60), 0, (1.0, -8.5, 180), -60, 1.25),
    ("Turn_L", "Turn", 2.4, lambda u: ((7.5, -10.5, 2.6), (0, 0, 2.3), 48), 0, None, 20, 1.),
    ("Hand_Slam", "Hand slam", 2.4, lambda u: ((-9.8, -8.5, 2.0), (0, -3.4, 2.9), 62), 0, (.25, -7.6, 180), -50, 1.),
    ("Sweep", "Sweep", 2.2, lambda u: ((4.2, -13.0, 2.6), (0, -2.0, 2.2), 50), 0, None, 10, 1.),
    ("Hit", "Hit: worms jerk back", 1.2, lambda u: ((-2.6, -6.6, 2.8), (0, -1.7, 3.1), 40), 0, None, -30, 1.),
    ("Body_Drop", "Body drop", 4.8, lambda u: ((-10.5, -9.0, 2.2), (0, -2.6, 3.0), 62), 0, (-1.5, -7.2, 160), -50, 1.),
    ("Roar", "Roar at half health", 2.8, lambda u: ((3.0, -9.0, 1.6), (0, -1.4, 3.6), 50), 0, None, 20, 1.),
    ("Worm_Strike", "Worm strike", STRIKE_T, lambda u: ((-10.4, -5.6, 2.0), (0, -3.5, 2.3), 60), 0, (.05, -7.3, 180), -60, 1.),
    ("Reach_In", "Reaches in through a door", 3.0, lambda u: ((-2.3, -11.6, 1.75), (.1, -5.6, 1.5), 52), 4.9, None, -20, 1.),
    ("Stagger", "Stagger: weak spots open", 2.8, lambda u: ((8.2, -6.8, 2.2), (0, -.8, 2.3), 48), 0, None, 50, 1.),
    ("Death", "Death", 6.2, lambda u: (mx((-8.8, -8.8, 2.4), (-6.6, -7.4, 1.8), st(0, 6, u)), mx((0, -.6, 2.6), (0, -1.0, 1.4), st(1.2, 2.6, u)), 50), 0, None, -50, 1.)]
V_HITS = dict(Entrance=[295], Hand_Slam=[66], Body_Drop=[97], Death=[123]); V_START = np.cumsum([0] + [round(s[2] * 30) for s in V_SHOTS]); V_LAST = int(V_START[-1]) - 1; result = dict(frames=V_LAST + 1, seconds=round((V_LAST + 1) / 30, 1), shots={s[1]: int(a) for s, a in zip(V_SHOTS, V_START)})
if F1 >= 0:
    stage(24); sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93; V_WD = door_wall(4.9); V_WA = arena_wall()
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=R_ + "final/SK_Player_Soldier.fbx"); new = [o for o in bpy.data.objects if o not in before]; V_SOL = bpy.data.objects.new("sol", None); sc.collection.objects.link(V_SOL)
    for o in new:
        if o.parent is None: o.parent = V_SOL
    V_SM = [o for o in new if o.type == 'MESH']; low_ = [o for o in V_SM if "LOD1" in o.name or "LOD2" in o.name]
    for o in low_: o.hide_render = True
    tm = bpy.data.materials.new("txt"); tm.use_nodes = True; tn_ = tm.node_tree; tn_.nodes.clear(); e_ = tn_.nodes.new("ShaderNodeEmission"); e_.inputs[0].default_value = (.9, .9, .88, 1); tn_.links.new(e_.outputs[0], tn_.nodes.new("ShaderNodeOutputMaterial").inputs[0]); cu = bpy.data.curves.new("txt", 'FONT'); cu.materials.append(tm); V_TX = bpy.data.objects.new("txt", cu); sc.collection.objects.link(V_TX); V_TX.parent = cam
    V_NL = [loop_line(i, 0.) for i in range(5)]; loopk = lambda t: worm_keys([loop_line(i, t % TL) for i in range(5)]); soft = lambda x: 1 - x * x * (3 - 2 * x); V_CA = {}
    def keys(n, t):
        if n == "Worm_Strike": D = solve(strike(t)); ls = strike_lines(t, D); [ride(i, ls[i], D) for i in range(5)]; return trs(D)
        if n not in V_CA: V_CA.clear(); V_CA[n] = build(n)[2]
        return trs(V_CA[n][min(round(t * FPS), len(V_CA[n]) - 1)])
    def full(n, u, rate, g):
        """body clip + worm layer. g = film time, so the loop never restarts"""
        T = STRIKE_T if n == "Worm_Strike" else FIGHT[n]["T"]; own = n == "Worm_Strike" or "worms" in FIGHT[n]; t = u * rate
        if n in FIGHT and FIGHT[n].get("loop"): t %= T
        if t > T and n != "Death": K = trs(pose(idle(t - T), V_NL)); K.update(loopk(g)); return K
        K = keys(n, t)
        w = 1. if not own else max(soft(min(1, t / (.08 if n == "Hit" else .35))), 0 if n == "Death" else soft(min(1, max(0, (T - t) / .30))))
        if w > 0: K.update(fade({b: K[b] for b in WORMB}, loopk(g), w))
        return K
    t0 = time.time(); n_ = 0
    for f in range(F0, min(F1, V_LAST) + 1, STP):
        p_ = OUT + "/f%04d.jpg" % f
        if os.path.exists(p_): continue
        i = int(np.searchsorted(V_START, f, 'right')) - 1; n, lab, sec, cm, wl, sol, ly, rate = V_SHOTS[i]; u = (f - V_START[i]) / 30; g = f / 30
        apply(full(n, u, rate, g)); V_RIG.location = (0, -3.0 * rate * u if n == "Walk" else 0, 0); V_RIG.rotation_euler = (0, 0, math.radians(FIGHT[n]["yaw"](u) if n[:4] == "Turn" else 0))
        for o in V_WD: o.hide_render = wl <= 0
        for o in V_WA: o.hide_render = wl >= 0
        for o in V_SM:
            if o not in low_: o.hide_render = sol is None
        if sol: V_SOL.location = (sol[0], sol[1] - (3.75 * u if n == "Walk" else 0), 0); V_SOL.rotation_euler = (0, 0, math.radians(sol[2]))
        a, b, fov = cm(u); s_ = sum(.10 * math.exp(-5 * (u - h / 60)) for h in V_HITS.get(n, []) if u >= h / 60); a = (a[0], a[1], a[2] + s_ * math.sin(u * 62)); look(a, b, fov); light(ly)
        k = math.tan(cam.data.angle / 2); cu.body = lab; V_TX.location = (-.94 * k, -.50 * k, -1); V_TX.scale = (.075 * k,) * 3
        sc.render.filepath = p_; bpy.ops.render.render(write_still=True); n_ += 1
    result.update(rendered=n_, sec_per_frame=round((time.time() - t0) / max(n_, 1), 2))
