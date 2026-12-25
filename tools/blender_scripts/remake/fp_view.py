# md remake: first-person views, posed the way ViewModel.cs does it: gun on Socket_Weapon with identity rotation, camera on Socket_Camera
# (moved by HipNudge) at 78 degrees vertical FOV, or 0.13 m behind Socket_ADS along the gun at the weapon's aim FOV. Near clip 0.01 (PlayerCameraRig.NearClip).
#   args: <out png> <arms folder> <anims fbx> <rows> <cols> [tile height] [samples] [cull 0/1] [skin]
#   rows = guns (AssaultRifle,Pistol,...), cols = clip:frame, or ads:clip:frame, or sprint:frame (walk clip + ViewModel's running bob)
#   AssaultRifle / Pistol = the remade ones in remake/final (AssaultRifleOld / PistolOld = the shipped ones), the other guns = Assets.
FPA = list(SCRIPT_ARGS); FRD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; SCRIPT_ARGS = [FPA[0].rsplit("/", 1)[0], FRD + "final", "none", FPA[5] if len(FPA) > 5 else "270", FPA[6] if len(FPA) > 6 else "8"]
_s = open(FRD + "sheet.py", encoding="utf-8").read(); exec(_s[:_s.index("FULL = (")])
CULL = len(FPA) > 7 and FPA[7] == "1"; SKIN = FPA[8] if len(FPA) > 8 else "Recruit"
AFOV = {"Sniper": 22, "SMG": 58, "Shotgun": 64, "ShotgunOld": 64, "Pistol": 62, "PistolOld": 62}; CSET = {"Pistol": "Pistol", "PistolOld": "Pistol", "SMG": "SMG", "Shotgun": "Shotgun", "ShotgunOld": "Shotgun"}; NUDGE = {"Pistol": (0, .055, -.03), "Rifle": (0, .03, .10), "Shotgun": (0, .03, .10) if os.environ.get("BL_SG_NUDGE", "1") == "1" else (0, 0, 0)}
if os.environ.get("BL_NUDGE"): NUDGE["Rifle"] = NUDGE["Shotgun"] = tuple(float(q) for q in os.environ["BL_NUDGE"].split(","))      # try another HipNudge on the long guns
cam.data.clip_start = .01                                           # PlayerCameraRig.NearClip
def simple(n, tag=""):
    k = "fpw_" + n; m = bpy.data.materials.get(k)
    if m: return m
    c, me, ro, em = WC[n]; m = bpy.data.materials.new(k); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Metallic"].default_value = me; b.inputs["Roughness"].default_value = ro
    if em: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = em
    if n == "Glass": b.inputs["Alpha"].default_value = .14
    return m
def gun_obs(g):
    if g == "AssaultRifle": return rifle(1)
    st = os.environ.get("BL_GUN_DIR", FRD + "final") + "/SM_Wpn_%s.fbx" % g                       # remade guns waiting in final/ (or in BL_GUN_DIR) come before the shipped ones
    if os.path.exists(st):
        ob = imp(st); d = os.path.dirname(st) + "/Textures/T_Wpn_%s" % g; k = os.environ.get("BL_GUN_SKIN", "Gunmetal"); m = bpy.data.materials.get("gun_" + g) or pbr("gun_" + g, d + "_%s_BaseColor.png" % k, d + "_MaskMap.png", d + "_Normal.png", d + "_%s_Emission.png" % k)
        for o in ob:
            if o.type == 'MESH':
                for s in o.material_slots: s.material = simple("Glass") if s.material.name.split(".")[0] == "Glass" else m
        return ob
    ob = imp(OLD + "Weapons/SM_Wpn_AssaultRifle.fbx" if g == "AssaultRifleOld" else ART + "Models/Weapons/SM_Wpn_%s.fbx" % g.replace("Old", ""))
    for o in ob:
        if o.type == 'MESH':
            for s in o.material_slots: s.material = simple(s.material.name.split(".")[0])
    return ob
def cull(m):
    """single-sided like HDRP Lit: back faces become transparent"""
    if m.get("culled") or not m.use_nodes: return
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket; g = nt.nodes.new("ShaderNodeNewGeometry"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); x = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(g.outputs["Backfacing"], x.inputs[0]); nt.links.new(src, x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], out.inputs[0]); m["culled"] = 1
class FP:
    def __init__(s, folder, anims, skin="Recruit"):
        a0 = set(bpy.data.actions); ob = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=anims); s.acts = {x.name.split("|")[-1]: x for x in bpy.data.actions if x not in a0}; s.k = bpy.context.scene.render.fps / 30
        for o in [o for o in bpy.data.objects if o not in ob]: bpy.data.objects.remove(o, do_unlink=True)
        s.ob = imp(folder + "/SK_FP_Arms.fbx"); s.rig = next(o for o in s.ob if o.type == 'ARMATURE'); s.me = next(o for o in s.ob if o.type == 'MESH'); s.sw = next(o for o in s.ob if o.name.split(".")[0] == "Socket_Weapon"); s.swl = next((o for o in s.ob if o.name.startswith("Socket_Weapon_L")), None); s.sc = next(o for o in s.ob if o.name.startswith("Socket_Camera")); s.guns = {}; s.rest = {}
        s.folder = folder; s.skin(skin)
    def skin(s, sid):
        d = (s.folder if os.path.isdir(s.folder + "/Textures") else FRD + "final") + "/Textures/T_FP_Arms"; ap = d + "_ApexWarden_MaskMap.png"; m = pbr("fpa_" + sid, d + "_%s_BaseColor.png" % sid, ap if sid == "ApexWarden" and os.path.exists(ap) else d + "_MaskMap.png", d + "_Normal.png", d + "_%s_Emission.png" % sid); s.me.data.materials.clear(); s.me.data.materials.append(m)
    def pose(s, clip, fr):
        play(s.rig, s.acts[clip], int(s.acts[clip].frame_range[0]) + int(round(fr * s.k))); bpy.context.view_layer.update()
    def gun(s, g, clip="", fr=0):
        """dual pistols like ViewModel.BuildLeftGun: a second copy on Socket_Weapon_L, its magazine on Prop_Mag_L (one-hand arms: right gun only)"""
        l = g + "|L"
        if g.startswith("Pistol") and s.swl: s.gun1(l, clip, fr, s.swl, "Prop_Mag_L")
        for o in s.guns.get(l, []): o.hide_render = not (g.startswith("Pistol") and s.swl)
        return s.gun1(g, clip, fr, s.sw, "Prop_Mag")
    def gun1(s, g, clip, fr, sw, prop):
        if g not in s.guns: s.guns[g] = gun_obs(g.split("|")[0]); b = root(s.guns[g], 0); s.rest[g] = [(o, o.matrix_world.copy(), b) for o in s.guns[g]]; s.g0 = b.matrix_world.copy(); s.rest[g] = [(o, b.matrix_world.inverted() @ o.matrix_world) for o in s.guns[g]], b.matrix_world.to_scale()
        for k, v in s.guns.items():
            for o in v: o.hide_render = k.split("|")[0] != g.split("|")[0]
        rel, sc_ = s.rest[g]; l, q, _ = sw.matrix_world.decompose(); M = Matrix.Translation(l) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((*sc_, 1)); st = CSET.get(g.split("|")[0], "Rifle"); rng = {"Pistol": (12, 41)}.get(st, (13, 46)); s.magon = "Reload" in clip and rng[0] <= fr < rng[1]
        for o, r in rel:
            if o.parent and o.name.split(".")[0].endswith("_Mag"): continue
            if o.parent is None or o.type == 'MESH': o.matrix_world = M @ r
        bpy.context.view_layer.update()
        mg = next((o for o in s.guns[g] if o.name.split(".")[0].endswith("_Mag")), None)
        if mg:
            r = dict((o.name, r) for o, r in rel)[mg.name]; mg.matrix_world = M @ r
            if s.magon:                                                                    # magazine rides Prop_Mag from the detach frame on
                s.pose(clip, rng[0]); l2, q2, _ = sw.matrix_world.decompose(); M2 = Matrix.Translation(l2) @ q2.to_matrix().to_4x4() @ Matrix.Diagonal((*sc_, 1)); pm = s.rig.matrix_world @ s.rig.pose.bones[prop].matrix; rel2 = pm.inverted() @ M2 @ r; s.pose(clip, fr); mg.matrix_world = s.rig.matrix_world @ s.rig.pose.bones[prop].matrix @ rel2
        bpy.context.view_layer.update(); return M
    def hip(s, g, bob=(0, 0)):
        n = NUDGE.get(CSET.get(g, "Rifle"), (0, 0, 0)); p = s.sc.matrix_world.translation + Vector((n[0] + bob[0], n[2], -n[1] - bob[1])); cam.matrix_world = Matrix.Translation(p) @ Vector((0, -1, 0)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.angle_y = math.radians(78)
    def ads(s, g):
        S_ = next(o for o in s.guns[g] if o.name.startswith("Socket_ADS")).matrix_world; b = root(s.guns[g], 0).matrix_world.to_3x3().normalized(); ln = (b @ LOCAL_FWD[g]).normalized(); up = (b @ LOCAL_UP[g]).normalized(); z = -ln; x = up.cross(z).normalized(); R_ = Matrix((x, z.cross(x), z)).transposed().to_4x4(); R_.translation = S_.translation - ln * .13; cam.matrix_world = R_; cam.data.angle_y = math.radians(AFOV.get(g, 52)); s.dot = S_.translation - ln * .003
    def col(s, g, c):
        p = c.split(":"); st = CSET.get(g, "Rifle"); k = p[0]; clip = "A_FP_%s_%s" % (st, {"sprint": "Walk"}.get(k, p[1] if k == "ads" else k)); fr = int(p[-1]); s.pose(clip, fr); s.gun(g, clip, fr)
        if k == "ads": s.ads(g)
        else: s.hip(g, (.006 * math.sin(fr), -.005 * abs(math.cos(fr))) if k == "sprint" else (0, 0))
def render(h, asp=16 / 9, bright=1.0):
    y = 0
    for (o, r), e_ in zip(L, (4.2, 2.2, 1.6)): o.data.energy = e_ * bright; o.rotation_euler = (math.radians(r[0]), 0, math.radians(180 + r[2] - 60))
    bg.inputs[1].default_value = .8 * bright
    if CULL:
        for m in bpy.data.materials: cull(m)
    sc.render.resolution_x, sc.render.resolution_y = int(round(h * asp)), h; sc.render.filepath = OUT + "/_f%d.png" % os.getpid(); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); a = np.empty(im.size[0] * im.size[1] * 4, F); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4).copy(); bpy.data.images.remove(im); os.remove(sc.render.filepath); return a
class _Loc(dict):
    """barrel / up directions of a gun in its imported root's own axes: from the shipped frames the root stands barrel -Y, up +Z in world"""
    def __init__(s, v): s.v = Vector(v)
    def __missing__(s, g): return s.v
LOCAL_FWD, LOCAL_UP = _Loc((0, 0, 1)), _Loc((0, 1, 0))
if __name__ == "__main__" and not globals().get("FP_LIB"):
    A_ = FP(FPA[1], FPA[2], SKIN); rows = []
    for g in FPA[3].split(","):
        row = []
        for c in FPA[4].split(","): A_.col(g, c); row.append(render(TH))
        rows.append(row)
    grid(rows, FPA[0].rsplit("/", 1)[1])
