# md: shop / HUD icons for every catalogue item (backend/turso/seed.sql) -> Assets/_BattleLife/Art/Icons/<itemId>.png
#   weapon, weapon_skin: 512x256, transparent, orthographic left-side view (barrel pointing right), the item's skin applied
#   character_skin:      512x512, transparent, head-and-shoulders portrait (soldier in the shop pose, rifle at low ready)
#   teleport_effect:     512x512, the teleport ring in the effect's colour; banner: 512x512, a render-only banner mesh
# Extra (not catalogue items, for the locker / HUD): every weapon in each base skin -> <weaponId>__<skin>.png
# Writes Art/Icons/icons.json (itemId -> file, kind, size). Needs the weapon builds (wpn_*.py), wpn_skins_shop.py,
# chr_player_soldier.py and vfx_teleport_ring.py in this Blender session.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_weapons.py", encoding="utf-8").read())
import re

ICONS = PROJECT + "/Assets/_BattleLife/Art/Icons"
os.makedirs(ICONS, exist_ok=True)
scene = bpy.context.scene; vl = bpy.context.view_layer
WS = json.load(open(ART + "/Weapons/WeaponSkins.json", encoding="utf-8"))
SEED = open(PROJECT + "/backend/turso/seed.sql", encoding="utf-8").read()
ITEMS = [(m.group(1), m.group(2), m.group(3)) for m in
         re.finditer(r"\('([a-z0-9_]+)',\s*'([a-z_]+)',\s*'([^']+)'", SEED.split("INSERT OR IGNORE INTO fightpass_seasons")[0])]
coll = begin("BL_Icons")


# ------------------------------------------------------------------ skin application (any skin of WeaponSkins.json)
def set_skin(skin):
    sk = WS["skins"][skin]
    for slot, v in sk.items():
        m = bpy.data.materials[slot]
        nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        for n_ in [n_ for n_ in nt.nodes if n_.name.startswith("IconTex")]:
            nt.nodes.remove(n_)
        b.inputs["Base Color"].default_value = (*v["baseColor"], 1)
        b.inputs["Metallic"].default_value = v["metallic"]
        b.inputs["Roughness"].default_value = 1 - v["smoothness"]
        b.inputs["Emission Color"].default_value = (*v["emission"], 1)
        b.inputs["Emission Strength"].default_value = v["emissionIntensity"]
        if "baseMap" in v:
            uv = nt.nodes.new("ShaderNodeUVMap"); uv.name = "IconTexUV"
            mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "IconTexMap"
            mp.inputs["Scale"].default_value = (v["tiling"], v["tiling"], 1)
            nt.links.new(uv.outputs[0], mp.inputs[0])
            tb = nt.nodes.new("ShaderNodeTexImage"); tb.name = "IconTexBase"
            tb.image = bpy.data.images.load(ART + "/Weapons/" + v["baseMap"], check_existing=True)
            nt.links.new(mp.outputs[0], tb.inputs[0]); nt.links.new(tb.outputs[0], b.inputs["Base Color"])
            if "emissionMap" in v:
                te = nt.nodes.new("ShaderNodeTexImage"); te.name = "IconTexEmit"
                te.image = bpy.data.images.load(ART + "/Weapons/" + v["emissionMap"], check_existing=True)
                nt.links.new(mp.outputs[0], te.inputs[0]); nt.links.new(te.outputs[0], b.inputs["Emission Color"])


def clear_skin_nodes():
    for slot in SLOT_NAMES:
        nt = bpy.data.materials[slot].node_tree
        for n_ in [n_ for n_ in nt.nodes if n_.name.startswith("IconTex")]:
            nt.nodes.remove(n_)


# ------------------------------------------------------------------ studio
def transparent_setup(res):
    _setup_render(scene, res)
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = 'RGBA'
    scene.view_settings.exposure = -0.9
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.32, 0.34, 0.38, 1); bg.inputs[1].default_value = 0.7


def lights(center, R):
    out = []
    for nm, kind, e, loc, size, col in (("Key", 'AREA', 900, (-2.0, -1.2, 1.6), 2.5, (1.0, 0.97, 0.92)),
                                        ("Fill", 'AREA', 350, (-2.2, 1.6, -0.3), 3.0, (0.8, 0.88, 1.0)),
                                        ("Rim", 'AREA', 1200, (1.8, 0.3, 1.4), 1.6, (0.6, 0.8, 1.0)),
                                        ("Top", 'AREA', 400, (0.0, 0.0, 2.4), 3.0, (1, 1, 1))):
        ld = bpy.data.lights.new("Icon" + nm, kind); ld.energy = e * R * R; ld.size = size * R; ld.color = col
        lo = bpy.data.objects.new(ld.name, ld); coll.objects.link(lo)
        lo.location = center + Vector(loc) * R
        lo.rotation_euler = (center - lo.location).to_track_quat('-Z', 'Y').to_euler()
        out.append(lo)
    return out


def shoot(targets, helpers, cam, path):
    keep = set(targets) | set(helpers) | {cam}
    hidden = [o for o in scene.objects if o not in keep and not o.hide_render]
    for o in hidden:
        o.hide_render = True
    prev = scene.camera; scene.camera = cam; scene.render.filepath = path
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        scene.camera = prev
        for o in hidden:
            o.hide_render = False
    return path


def remove(objs):
    for o in objs:
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if isinstance(d, bpy.types.Camera): bpy.data.cameras.remove(d)
        elif isinstance(d, bpy.types.Light): bpy.data.lights.remove(d)
        elif isinstance(d, bpy.types.Mesh) and d.users == 0: bpy.data.meshes.remove(d)


def weapon_icon(mesh_name, skin, path):
    body = bpy.data.objects[mesh_name]; mag = bpy.data.objects[mesh_name + "_Mag"]
    set_skin(skin)
    vl.update()
    lo, hi = bbox_world([body, mag]); c = (lo + hi) / 2
    ly, lz = hi.y - lo.y, hi.z - lo.z
    cd = bpy.data.cameras.new("IconCam"); cd.type = 'ORTHO'
    cd.ortho_scale = max(ly / 0.9, lz * 2 / 0.86); cd.clip_start = 0.01; cd.clip_end = 20
    cam = bpy.data.objects.new("IconCam", cd); coll.objects.link(cam)
    cam.location = c + Vector((-3.0, 0, 0))                      # gun's left side -> barrel points right
    cam.rotation_euler = Vector((1, 0, 0)).to_track_quat('-Z', 'Y').to_euler()
    L = lights(c, max(ly, 0.3))
    transparent_setup((512, 256))
    try:
        shoot([body, mag], L, cam, path)
    finally:
        remove(L + [cam]); clear_skin_nodes()
    return path


# ------------------------------------------------------------------ character portraits (reuse the shop pose script)
def character_icons():
    src = open(D + "chr_player_soldier_shop.py", encoding="utf-8").read()
    rep = [('SHOP = ROOT + "Assets/_BattleLife/Resources/ShopIcons/"', 'SHOP = ROOT + "Assets/_BattleLife/Art/Icons/"'),
           ('st = Stage(NAME + "_Shop", coll, [lod0, crest, rifle, mag], floor_z=0.0)',
            'st = Stage(NAME + "_Shop", coll, [lod0, crest, rifle, mag], ground=False, floor_z=0.0)'),
           ('TARGET = Vector((0.0, -0.05, 0.98))', 'TARGET = Vector((0.0, -0.02, 1.42))'),
           ('yaw_deg=-34, pitch_deg=4, res=(512, 836),\n                             dist=2.95, target=TARGET)',
            'yaw_deg=-28, pitch_deg=3, res=(512, 512),\n                             dist=1.75, target=TARGET)'),
           ('"/" + NAME + "_shop_poses.png"', '"/icons_characters.png"'),
           ('exec(open(D + "_bl_common.py", encoding="utf-8").read())',
            'exec(open(D + "_bl_common.py", encoding="utf-8").read())\n'
            '_sr0 = _setup_render\n'
            'def _setup_render(scene, res):\n'
            '    _sr0(scene, res); scene.render.film_transparent = True; scene.render.image_settings.color_mode = "RGBA"\n')]
    for a, b in rep:
        assert a in src, a
        src = src.replace(a, b)
    g = {}
    exec(src, g)
    return g["result"]


# ------------------------------------------------------------------ teleport ring + banner
def ring_icon(path, color):
    ring = bpy.data.objects["SM_VFX_TeleportRing"]
    m = mat("M_Icon_Teleport", color, 0.0, 0.3, emit=color, strength=1.6)
    saved = list(ring.data.materials)
    for i in range(len(ring.data.materials)):
        ring.data.materials[i] = m
    lo, hi = bbox_world([ring]); c = (lo + hi) / 2; R = max((hi - lo).length / 2, 0.1)
    cd = bpy.data.cameras.new("IconCam"); cd.lens = 50; cd.clip_end = 100
    cam = bpy.data.objects.new("IconCam", cd); coll.objects.link(cam)
    d = R / math.sin(math.radians(17)) * 0.95
    cam.location = c + Vector((0, -math.cos(math.radians(42)), math.sin(math.radians(42)))) * d
    cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    L = lights(c, R)
    transparent_setup((512, 512)); scene.view_settings.view_transform = "Standard"; scene.view_settings.exposure = -0.4
    try:
        shoot([ring], L, cam, path)
    finally:
        remove(L + [cam])
        for i, mm in enumerate(saved):
            ring.data.materials[i] = mm
    return path


def banner_icon(path):
    """render-only banner: pole + crossbar + swallow-tail cloth with a raised survivor emblem (chevron over a shield)."""
    b = MB()
    b.cyl((0, 0, 0.0), 0.022, 2.2, axis='Z', mi=1, seg=16)  # pole behind the cloth
    b.cyl((0, 0, 1.12), 0.045, 0.05, axis='Z', mi=2, seg=16, bevel=0.01)
    b.cyl((0, 0, 1.0), 0.016, 0.9, axis='X', mi=1, seg=12)
    for sx in (-1, 1):
        b.cyl((sx * 0.46, 0, 1.0), 0.03, 0.04, axis='X', mi=2, seg=12)
    cl = bmesh.new()
    W, H, NX, NZ = 0.82, 1.3, 16, 24
    rows = []
    for j in range(NZ + 1):
        z = 0.98 - H * j / NZ
        row = []
        for i in range(NX + 1):
            x = -W / 2 + W * i / NX
            cut = 0.32 * (1 - abs(x) / (W / 2))                        # swallow tail
            if j == NZ:
                z = 0.98 - H + cut
            y = 0.035 * math.sin(x * 7 + z * 3) + 0.02 * math.sin(z * 9)
            row.append(cl.verts.new((x, y - 0.075, z)))
        rows.append(row)
    for j in range(NZ):
        for i in range(NX):
            f = cl.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
            f.material_index = 0
    bmesh.ops.solidify(cl, geom=cl.faces[:], thickness=0.01)
    tm = bpy.data.meshes.new("_bn"); cl.to_mesh(tm); cl.free(); b.bm.from_mesh(tm); bpy.data.meshes.remove(tm)
    # emblem: shield + two chevrons, slightly in front of the cloth
    sh = [(-0.2, 0.62), (0.2, 0.62), (0.2, 0.36), (0.0, 0.18), (-0.2, 0.36)]
    b.profile(sh, -0.125, -0.11, mi=3, bevel=0.006)
    for k in range(2):
        z0 = 0.52 - k * 0.12
        b.profile([(-0.13, z0), (0.0, z0 - 0.08), (0.13, z0), (0.13, z0 - 0.045), (0.0, z0 - 0.125), (-0.13, z0 - 0.045)],
                  -0.135, -0.12, mi=4, bevel=0.004)
    mats = [mat("M_Icon_BannerCloth", (0.03, 0.06, 0.16), 0.0, 0.8), mat("M_Icon_BannerPole", (0.08, 0.08, 0.09), 0.9, 0.35),
            mat("M_Icon_BannerTrim", (0.8, 0.55, 0.15), 1.0, 0.3), mat("M_Icon_BannerShield", (0.9, 0.38, 0.04), 0.2, 0.45),
            mat("M_Icon_BannerChevron", (0.9, 0.92, 0.95), 0.6, 0.3, emit=(0.2, 0.6, 1.0), strength=0.0)]
    ob = finish("Icon_Banner", b, mats, coll, smooth_angle=35)
    lo, hi = bbox_world([ob]); c = (lo + hi) / 2; c.z = 0.55
    cd = bpy.data.cameras.new("IconCam"); cd.lens = 50
    cam = bpy.data.objects.new("IconCam", cd); coll.objects.link(cam)
    cam.location = c + Vector((math.sin(math.radians(-18)), -math.cos(math.radians(-18)), 0.1)).normalized() * 4.2
    cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    L = lights(c, 1.2)
    transparent_setup((512, 512))
    try:
        shoot([ob], L, cam, path)
    finally:
        remove(L + [cam, ob])
    return path


# ------------------------------------------------------------------ run
WEAPON_OF = {k: v["mesh"] for k, v in WS["items"].items()}
ONLY = globals().get("ONLY")
manifest = {}
for iid, kind, name in ITEMS:
    if ONLY and iid not in ONLY:
        continue
    p = ICONS + "/" + iid + ".png"
    if kind in ("weapon", "weapon_skin"):
        it = WS["items"][iid]
        weapon_icon(it["mesh"], it["skin"], p)
        manifest[iid] = {"file": iid + ".png", "kind": kind, "name": name, "size": [512, 256], "mesh": it["mesh"], "skin": it["skin"]}
    elif kind == "teleport_effect":
        ring_icon(p, (0.05, 0.45, 1.0))
        manifest[iid] = {"file": iid + ".png", "kind": kind, "name": name, "size": [512, 512]}
    elif kind == "banner":
        banner_icon(p)
        manifest[iid] = {"file": iid + ".png", "kind": kind, "name": name, "size": [512, 512]}
if ONLY:
    raise RuntimeError("ONLY_DONE")
# extra: every weapon in each base skin (locker / loadout use)
extras = {}
for wid, it in WS["items"].items():
    if not wid.startswith("wpn_"):
        continue
    for skin in ("Gunmetal", "Spartan", "NeonCyan"):
        fn = "%s__%s.png" % (wid, skin.lower())
        weapon_icon(it["mesh"], skin, ICONS + "/" + fn)
        extras[wid + "__" + skin.lower()] = {"file": fn, "kind": "weapon_variant", "size": [512, 256], "mesh": it["mesh"], "skin": skin}
set_skin("Gunmetal"); clear_skin_nodes()
chars = character_icons()
for iid, kind, name in ITEMS:
    if kind == "character_skin":
        manifest[iid] = {"file": iid + ".png", "kind": kind, "name": name, "size": [512, 512]}
manifest.update(extras)
missing = [i for i, k, n in ITEMS if i not in manifest or not os.path.exists(ICONS + "/" + manifest[i]["file"])]
with open(ICONS + "/icons.json", "w", encoding="utf-8") as f_:
    json.dump({"note": "Shop/HUD icons by item id (backend/turso/seed.sql). weapon/weapon_skin: 512x256 side view, transparent; "
                       "character_skin, teleport_effect, banner: 512x512 transparent. *__<skin> entries are base-skin variants of "
                       "each weapon (not catalogue items). Built by tools/blender_scripts/icons_render.py.",
               "icons": manifest}, f_, indent=2)
# contact sheet for review
sheet_w = [ICONS + "/" + v["file"] for k, v in manifest.items() if v["size"] == [512, 256] and "__" not in k]
sheet = stitch(sheet_w, LOG_BLENDER + "/icons_weapons.png", cols=4)
sheet2 = stitch([ICONS + "/" + v["file"] for k, v in manifest.items() if v["kind"] in ("teleport_effect", "banner")],
                LOG_BLENDER + "/icons_misc.png", cols=2)
result = {"count": len(manifest), "catalogue_items": len(ITEMS), "missing": missing, "sheets": [rel(sheet), rel(sheet2)],
          "characters": chars.get("sheet")}
