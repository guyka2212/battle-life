# md remake: the Runner's Attack as the game plays it: upper body (Spine and up) over Idle or the run, and the clip alone. args: <staging> [out png of the player's eye at 0.35, 0.40, 0.45 s]
#   claw tips (forward, height), part of hands and forearms in the picture (eye 1.65 m, 1.1 m away, 8 degrees down, 78 degrees), depth of hands and forearms in legs and hips
A8 = list(SCRIPT_ARGS); SCRIPT_ARGS = [A8[0], A8[0], "0", "Attack,Walk"]; Z8 = "C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"
exec(open(Z8 + "anim_runner.py", encoding="utf-8").read()); from mathutils.bvhtree import BVHTree
keep = {k: v for k, v in result.items() if "Attack" in k}; result = {}; PA = {b.name: b.parent.name if b.parent else None for b in S.B}; UPB = {b for b in BN if b in ("Spine", "Chest", "Neck", "Head") or any(q in b for q in ("Shoulder", "Arm", "Hand"))}
def layer(lo, up):
    o = {}
    for b in BN: s = up if b in UPB else lo; o[b] = s[b].copy() if PA[b] is None else o[PA[b]] @ s[PA[b]].inverted() @ s[b]
    return o
_m.data.calc_loop_triangles(); TR = np.array([t.vertices[:] for t in _m.data.loop_triangles]); tb = np.array(BN)[DOM[TR[:, 0]]]; LEG = np.isin(tb, ["LeftUpperLeg", "RightUpperLeg", "LeftLowerLeg", "RightLowerLeg", "Hips", "Spine"]); dn = np.array(BN)[DOM]
def depth(X):
    b = BVHTree.FromPolygons(X.tolist(), TR[LEG].tolist()); T = TR[LEG]; N = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); m = 0
    for i in np.nonzero(np.isin(dn, ["LeftHand", "RightHand", "LeftLowerArm", "RightLowerArm"]))[0]:
        q = b.find_nearest(Vector(X[i]), .12)
        if q[2] is not None and q[3] > m:
            u = [Vector(d) for d in ((1, .1, .05), (-1, .1, .05), (.1, 1, .05), (.1, -1, .05))]; h = [b.ray_cast(Vector(X[i]), d)[2] for d in u]
            if all(k is not None and N[k] @ np.array(d) > 0 for k, d in zip(h, u)): m = q[3]
    return round(m * 100, 1)
at, idl, rn = [CL["A_Zombie_" + k]["M"] for k in ("Attack", "Idle", "Walk")]; MODE = {"clip": lambda f: at[f], "over idle": lambda f: layer(idl[f], at[f])}; [MODE.__setitem__("over run +%d" % p, lambda f, p=p: layer(rn[(f + p) % 30], at[f])) for p in (0, 8, 15, 22)]
def seen(X, d=1.1):
    k = np.isin(dn, ["LeftHand", "RightHand", "LeftLowerArm", "RightLowerArm"]); p = X[k] - np.array([0, -d, 1.65]); a = math.radians(8); z = p[:, 1] * math.cos(a) - p[:, 2] * math.sin(a); y = p[:, 1] * math.sin(a) + p[:, 2] * math.cos(a); t = math.tan(math.radians(39)); return int(100 * np.mean((z > .05) & (np.abs(y) < z * t) & (np.abs(p[:, 0]) < z * t * 16 / 9)))
for nm, g in MODE.items():
    r = {}
    for f in (21, 23, 24, 25, 27): X = skin(g(f)); r[f] = [[round(float(-X[k][i, 1]), 2), round(float(X[k][i, 2]), 2)] for k in (dn == "LeftHand", dn == "RightHand") for i in [X[k][:, 1].argmin()]] + [seen(X)]
    print("CHK", nm, "tips L, R (forward, height), % of hands and forearms in the picture", r); D9 = {f: depth(skin(g(f))) for f in range(18, 60, 2)}; print("CHK", nm, "deepest in the legs, cm", max(D9.values()), {k: v for k, v in D9.items() if v})
print("CHK", {k: v for k, v in keep.items() if k in ("A_Zombie_Attack", "A_Zombie_Attack hand moved out, mm")})
if len(A8) > 1:
    M8 = [(m, f) for m in ("over idle", "over run +0", "clip") for f in (21, 24, 27)]; P8 = [skin(MODE[m](f)) for m, f in M8]; sc = bpy.context.scene
    for o in list(bpy.data.objects):
        if o != _m: o.hide_render = True
    _m.parent = None; _m.matrix_world = Matrix(); _m.modifiers.clear(); m = bpy.data.materials.new("z"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); m.use_backface_culling = True
    for f_, s_, e_ in (("BaseColor", "Base Color", 0), ("Emission", "Emission Color", 3)): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(ST + "/Textures/T_Zombie_Runner_%s.png" % f_); nt.links.new(t.outputs[0], b.inputs[s_]); b.inputs["Emission Strength"].default_value = e_ or 0
    _m.data.materials.clear(); _m.data.materials.append(m); _m.hide_render = False; bpy.ops.mesh.primitive_plane_add(size=40); g = bpy.data.materials.new("g"); g.use_nodes = True; c = g.node_tree.nodes.new("ShaderNodeTexChecker"); c.inputs["Scale"].default_value = 40; c.inputs[1].default_value = (.2, .2, .2, 1); c.inputs[2].default_value = (.3, .3, .3, 1); g.node_tree.links.new(c.outputs[0], next(n for n in g.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs[0]); bpy.context.object.data.materials.append(g)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.35, .4, .48, 1); l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); l.data.energy = 4; l.rotation_euler = (.8, .2, -.6); sc.collection.objects.link(l); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = math.radians(78); cam.data.clip_start = .05
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 8; sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = 480, 270; T9 = []
    for (nm, f), X in zip(M8, P8):
        d = 1.7 if nm == "clip" else 1.1; _m.data.vertices.foreach_set("co", X.astype(np.float32).ravel()); _m.data.update(); cam.location = (0, -d, 1.65); cam.rotation_euler = (math.radians(82), 0, 0); sc.render.filepath = A8[1] + "_t.png"; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); a = np.empty(480 * 270 * 4, np.float32); im.pixels.foreach_get(a); T9.append(a.reshape(270, 480, 4)); bpy.data.images.remove(im)
    G = np.concatenate([np.concatenate(T9[i:i + 3], 1) for i in (6, 3, 0)], 0); im = bpy.data.images.new("g", 1440, 810); im.pixels.foreach_set(G.ravel()); im.filepath_raw = A8[1]; im.file_format = 'PNG'; im.save(); os.remove(A8[1] + "_t.png")
