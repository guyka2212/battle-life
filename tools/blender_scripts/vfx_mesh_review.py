# md: verifies every VFX FBX (size > 5 KB, re-imports with mesh data, tri count, bounds in Unity axes)
# and renders a beauty shot + 2x2 turntable of each from the RE-IMPORTED mesh to log/blender/vfx/.
# Writes log/blender/vfx/fbx_check.json. Cycles, transparent film (RGBA kept for the contact sheet).
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/_bl_vfx.py", encoding="utf-8").read())

FBXS = [
    ("MuzzleFlash/SM_VFX_MuzzleFlash.fbx", "muzzle"),
    ("Casings/SM_VFX_Casing_9mm.fbx", "casing"),
    ("Casings/SM_VFX_Casing_556.fbx", "casing"),
    ("Casings/SM_VFX_Casing_12Gauge.fbx", "casing"),
    ("Casings/SM_VFX_Casing_Sniper.fbx", "casing"),
    ("Teleport/SM_VFX_TeleportRing.fbx", "ring"),
    ("Loot/SM_VFX_LootBeam.fbx", "beam"),
]
scene = bpy.context.scene


def card_mat(name, img, strength, white=False):
    """emissive card: mix(transparent, emission) by texture alpha (how the game shader will treat it)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img, check_existing=True)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(t.outputs["Color"], em.inputs["Color"])
    nt.links.new(t.outputs["Alpha"], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def casing_mat():
    m = bpy.data.materials.new("Casing_preview"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(VFX + "/Casings/T_VFX_Casing_BaseColor.png")
    mk = nt.nodes.new("ShaderNodeTexImage"); mk.image = bpy.data.images.load(VFX + "/Casings/T_VFX_Casing_Mask.png")
    mk.image.colorspace_settings.name = 'Non-Color'
    sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(mk.outputs["Color"], sp.inputs[0])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(mk.outputs["Alpha"], inv.inputs[1])
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(sp.outputs[0], b.inputs["Metallic"])
    nt.links.new(inv.outputs[0], b.inputs["Roughness"])
    return m


def fresh():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)


report = {}
for rel_, kind in FBXS:
    path = VFX + "/" + rel_
    name = os.path.splitext(os.path.basename(path))[0]
    fresh()
    size = os.path.getsize(path)
    bpy.ops.import_scene.fbx(filepath=path)
    objs = [o for o in scene.objects if o.type == 'MESH']
    tris = sum(tri_count(o) for o in objs)
    bpy.context.view_layer.update()
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    # Blender re-import converts back to Z-up: Unity X = Blender X, Unity Y = Blender Z, Unity Z = Blender -Y
    unity_min = [round(lo.x, 4), round(lo.z, 4), round(-hi.y, 4)]
    unity_max = [round(hi.x, 4), round(hi.z, 4), round(-lo.y, 4)]
    ok = size > 5 * 1024 and len(objs) > 0 and tris > 0
    report[name] = dict(bytes=size, objects=len(objs), tris=tris, unity_bounds_min=unity_min, unity_bounds_max=unity_max, ok=ok)
    if not ok:
        continue
    # --- materials for the review render
    for o in objs:
        o.data.materials.clear()
        if kind == "casing":
            o.data.materials.append(casing_mat())
        elif kind == "ring":
            o.data.materials.append(card_mat("ring", VFX + "/Teleport/T_VFX_TeleportRing_Emissive.png", 1.6))
        elif kind == "beam":
            o.data.materials.append(card_mat("beam", VFX + "/Loot/T_VFX_LootBeam.png", 4))
        else:
            o.data.materials.append(card_mat("mf_front", VFX + "/MuzzleFlash/T_VFX_MuzzleFlash_Rifle_Front_01.png", 5))
            o.data.materials.append(card_mat("mf_side", VFX + "/MuzzleFlash/T_VFX_MuzzleFlash_Rifle_Side_01.png", 5))
            for p in o.data.polygons:
                p.material_index = 0 if abs(p.normal.y) > 0.9 else 1
    # --- stage
    cycles(scene, (960, 720), samples=48, transparent=True)
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.55, 0.62, 1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    c = (lo + hi) / 2; R = max((hi - lo).length / 2, 0.005)
    for nm, en, off, sz in (("Key", 900, Vector((-2.2, -2.6, 2.4)), 2.0), ("Rim", 1300, Vector((1.0, 3.0, 2.2)), 1.5), ("Fill", 300, Vector((2.8, -1.2, 1.0)), 2.5)):
        ld = bpy.data.lights.new(nm, 'AREA'); ld.energy = en * R * R; ld.size = sz * R
        lo_ = bpy.data.objects.new(nm, ld); scene.collection.objects.link(lo_)
        lo_.location = c + off * R; lo_.rotation_euler = (c - lo_.location).to_track_quat('-Z', 'Y').to_euler()
    cd = bpy.data.cameras.new("Cam"); cd.lens = 70; cd.clip_start = R * 0.01; cd.clip_end = R * 200
    cam = bpy.data.objects.new("Cam", cd); scene.collection.objects.link(cam); scene.camera = cam

    def shoot(p, yaw, pitch, res):
        scene.render.resolution_x, scene.render.resolution_y = res
        d = R / math.sin(math.atan(18 / 70)) * 1.15
        yw, pt = math.radians(yaw), math.radians(pitch)
        cam.location = c + Vector((math.sin(yw) * math.cos(pt), -math.cos(yw) * math.cos(pt), math.sin(pt))) * d
        cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        return p

    beauty = LOGV + "/%s_beauty_rgba.png" % name
    pitch = {"ring": 40, "beam": 8, "muzzle": 15}.get(kind, 20)
    yaw = {"muzzle": -60}.get(kind, -35)
    shoot(beauty, yaw, pitch, (960, 720))
    tts = [shoot(LOGV + "/_tt%d.png" % k, yaw + k * 90, pitch, (480, 360)) for k in range(4)]
    # flatten onto the dark review background (files mt/logger read) + 2x2 turntable sheet
    def flat(a, bgv=0.07):
        return a[..., :3] * a[..., 3:4] + bgv * (1 - a[..., 3:4])
    b = load_png(beauty)
    save_png(flat(b), PROJECT + "/log/blender/%s.png" % name)
    t = [flat(load_png(p)) for p in tts]
    save_png(np.concatenate([np.concatenate(t[:2], 1), np.concatenate(t[2:], 1)], 0), PROJECT + "/log/blender/%s_turntable.png" % name)
    for p in tts:
        os.remove(p)
    for o in list(scene.objects):
        if o.type in ('LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o, do_unlink=True)

with open(LOGV + "/fbx_check.json", "w") as fh:
    json.dump(report, fh, indent=1)
result = report
