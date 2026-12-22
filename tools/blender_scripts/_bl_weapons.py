# md: shared weapon framework (loaded after _bl_common.py by every wpn_*.py script).
# Axis: barrel points along Blender -Y (= Unity +Z after export), up = +Z, origin = top of the pistol grip (hand point).
# Material slots are shared by every weapon so a skin is just a set of values for the 5 slots:
#   0 M_Wpn_Body, 1 M_Wpn_Metal, 2 M_Wpn_Grip, 3 M_Wpn_Accent, 4 M_Wpn_Glow
# The FBX carries the Gunmetal values; all skins are written to Weapons/WeaponSkins.json and rendered.
BODY, METAL, GRIP, ACCENT, GLOW, GLASS = range(6)
# slot 5 "Glass": thin sight pane, kept out of the skins so the game can make it transparent
SLOT_NAMES = ["M_Wpn_Body", "M_Wpn_Metal", "M_Wpn_Grip", "M_Wpn_Accent", "M_Wpn_Glow"]

# slot: (base colour rgb, metallic, roughness, emission rgb or None, emission strength)
SKINS = {
    "Gunmetal": {
        "M_Wpn_Body": ((0.17, 0.18, 0.2), 0.7, 0.36, None, 0),
        "M_Wpn_Metal": ((0.06, 0.062, 0.068), 0.9, 0.3, None, 0),
        "M_Wpn_Grip": ((0.03, 0.03, 0.032), 0.0, 0.75, None, 0),
        "M_Wpn_Accent": ((0.5, 0.52, 0.55), 0.9, 0.25, None, 0),
        "M_Wpn_Glow": ((1.0, 0.42, 0.06), 0.0, 0.3, (1.0, 0.4, 0.05), 6.0),
    },
    "Spartan": {   # Halo-style olive drab with orange accents and blue-white optics
        "M_Wpn_Body": ((0.11, 0.17, 0.07), 0.25, 0.45, None, 0),
        "M_Wpn_Metal": ((0.05, 0.05, 0.055), 0.85, 0.32, None, 0),
        "M_Wpn_Grip": ((0.035, 0.035, 0.03), 0.0, 0.75, None, 0),
        "M_Wpn_Accent": ((0.95, 0.32, 0.02), 0.1, 0.4, None, 0),
        "M_Wpn_Glow": ((0.25, 0.65, 1.0), 0.0, 0.3, (0.2, 0.6, 1.0), 6.0),
    },
    "NeonCyan": {  # gloss black shell, emissive cyan trims
        "M_Wpn_Body": ((0.015, 0.018, 0.024), 0.5, 0.22, None, 0),
        "M_Wpn_Metal": ((0.07, 0.08, 0.09), 0.9, 0.25, None, 0),
        "M_Wpn_Grip": ((0.018, 0.02, 0.026), 0.0, 0.6, None, 0),
        "M_Wpn_Accent": ((0.0, 0.8, 1.0), 0.0, 0.3, (0.0, 0.85, 1.0), 8.0),
        "M_Wpn_Glow": ((0.0, 1.0, 0.85), 0.0, 0.3, (0.0, 1.0, 0.85), 10.0),
    },
}


BASE_SKINS = list(SKINS)          # review sheet skins (shop skins are added in wpn_skins_shop.py)


def apply_skin(skin):
    mats = []
    for n in SLOT_NAMES:
        c, m, r, e, s = SKINS[skin][n]
        mats.append(mat(n, c, m, r, emit=e, strength=s))
    return mats


def glass_mat():
    m = mat("Glass", (0.55, 0.8, 0.85), 0.0, 0.04)
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Alpha"].default_value = 0.14
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        pass
    m.diffuse_color = (0.55, 0.8, 0.85, 0.14)
    return m


WMATS = apply_skin("Gunmetal") + [glass_mat()]


def open_sight(b, yc, depth, base_z, zb, w, h, t, glass_back=0.25):
    """open reflex/holo sight: mount column, two side walls, top bar - a window open front and back (see-through along
    Blender -Y = Unity +Z), a thin Glass pane and a tiny emissive dot. zb/w/h = window bottom/width/height (inner).
    Returns the window centre (Socket_ADS)."""
    zc = zb + h / 2
    ow = w + 2 * t
    b.box((0, yc, (base_z + zb) / 2), (ow, depth, zb - base_z), METAL, bevel=min(0.0015, (zb - base_z) * 0.3))
    for sx in (-1, 1):
        b.box((sx * (w / 2 + t / 2), yc, zc + t / 4), (t, depth, h + t / 2), BODY, bevel=t * 0.25)
    b.box((0, yc - depth * 0.08, zb + h + t / 2), (ow, depth * 1.16, t), BODY, bevel=t * 0.25)      # hood, slight overhang
    gy = yc - depth / 2 + depth * glass_back
    b.box((0, gy, zc), (w + 0.0006, 0.0012, h + 0.0006), GLASS)
    b.box((0, gy - 0.0008, zc), (0.0014, 0.0004, 0.0014), GLOW)
    return (0, yc, zc)


def lathe_y(b, zc, pts, seg=32):
    """hollow turned part around the Y axis at height zc. pts = closed (y, radius, material of the wall to the next point),
    walked outside front-to-back or back-to-front, then back along the inside."""
    angs = [2 * math.pi * i / seg for i in range(seg)]
    rings = [[b.bm.verts.new((math.cos(a) * r, y, zc + math.sin(a) * r)) for a in angs] for y, r, _ in pts]
    faces = []
    for k, (_, _, mi) in enumerate(pts):
        A, B = rings[k], rings[(k + 1) % len(pts)]
        for i in range(seg):
            j = (i + 1) % seg
            f = b.bm.faces.new((A[i], A[j], B[j], B[i])); f.material_index = mi; faces.append(f)
    bmesh.ops.recalc_face_normals(b.bm, faces=faces)
    return faces


def front_lens(b, y, zc, r, dome=0.003, seg=32):
    """domed Glass lens with faces toward the muzzle only: others see a lens, the shooter looks through its back faces
    (culled by the single-sided imported material), so no haze or reflection lies on the target."""
    rows = [(r, 0.0), (r * 0.6, dome * 0.64)]
    rings = [[b.bm.verts.new((math.cos(2 * math.pi * i / seg) * q, y - d, zc + math.sin(2 * math.pi * i / seg) * q))
              for i in range(seg)] for q, d in rows]
    c = b.bm.verts.new((0, y - dome, zc))
    faces = []
    for i in range(seg):
        j = (i + 1) % seg
        faces.append(b.bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i])))
        faces.append(b.bm.faces.new((rings[1][i], rings[1][j], c)))
    for f in faces:
        f.material_index = GLASS
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
    return faces


def write_skins_json():
    out = {}
    for skin, slots in SKINS.items():
        out[skin] = {n: {"baseColor": list(v[0]), "metallic": v[1], "smoothness": round(1 - v[2], 3),
                         "emission": (list(v[3]) if v[3] else [0, 0, 0]), "emissionIntensity": v[4]}
                     for n, v in slots.items()}
    p = ART + "/Weapons/WeaponSkins.json"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump({"note": "Material slot values per weapon skin (linear colour, HDRP Lit). Slots are shared by all SM_Wpn_* meshes.",
                   "skins": out}, f, indent=2)
    return p


def side(mb, pts, w, mi, bevel=0.003, seg=1, x=0.0):
    """Side-profile part: pts are (y, z), extruded symmetric along X (width w)."""
    return mb.profile(pts, x - w / 2, x + w / 2, mi, bevel=bevel, seg=seg, plane='YZ')


def empty(name, loc, coll, parent=None, size=0.03):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'ARROWS'
    e.empty_display_size = size
    e.location = loc
    coll.objects.link(e)
    if parent is not None:
        e.parent = parent
    return e


def make_weapon(name, body_mb, mag_mb, mag_pivot, sockets, coll, scale=1.0):
    """body + separate magazine object (origin at the magazine top, parented to the body) + socket empties.
    scale lets a design drawn in round numbers be brought to its real-world length."""
    if scale != 1.0:
        for mb_ in (body_mb, mag_mb):
            bmesh.ops.scale(mb_.bm, vec=(scale, scale, scale), verts=mb_.bm.verts)
        mag_pivot = Vector(mag_pivot) * scale
        sockets = {k: Vector(v) * scale for k, v in sockets.items()}
    body = finish(name, body_mb, WMATS, coll, smooth_angle=40, uv_scale=8.0)
    mag = finish(name + "_Mag", mag_mb, WMATS, coll, smooth_angle=40, uv_scale=8.0)
    mag.data.transform(Matrix.Translation(-Vector(mag_pivot)))
    mag.location = mag_pivot
    mag.parent = body
    objs = [body, mag]
    for sn, loc in sockets.items():
        objs.append(empty(sn, loc, coll, parent=body))
    # hand pins for the first-person arms / IK (wrist pivot + hand orientation, see _bl_fp_grips.py)
    g = {}
    exec(open(D + "_bl_fp_grips.py", encoding="utf-8").read(), g)
    for sn, M in (("Socket_Grip_R", g["GRIP_R"]), ("Socket_Grip_L", g["GRIP_L"].get(name))):
        if M is not None:
            e = empty(sn, (0, 0, 0), coll, parent=body)
            e.matrix_basis = M
            objs.append(e)
    return body, mag, objs


def render_and_export(name, body, mag, objs, coll, yaw=62, pitch=10, zoom=0.6):
    out = {}
    meshes = [body, mag]
    st = Stage(name, coll, meshes)
    st.shoot(LOG_BLENDER + "/" + name + ".png", yaw_deg=yaw, pitch_deg=pitch, zoom=zoom)
    tiles = []
    for i, skin in enumerate(BASE_SKINS):
        apply_skin(skin)
        p = LOG_BLENDER + "/" + name + "_skin%d.png" % i
        st.shoot(p, yaw_deg=yaw, pitch_deg=pitch, res=(640, 360), zoom=zoom)
        tiles.append(p)
    apply_skin("Gunmetal")
    # reload check: magazine pulled out 7 cm along its own down axis
    z0 = mag.location.copy()
    mag.location = z0 + Vector((0, 0, -0.07))
    p = LOG_BLENDER + "/" + name + "_magout.png"
    st.targets = meshes
    st.shoot(p, yaw_deg=yaw + 25, pitch_deg=pitch, res=(640, 360), zoom=zoom * 1.1)
    tiles.append(p)
    mag.location = z0
    stitch(tiles, LOG_BLENDER + "/" + name + "_skins.png", cols=2)
    for p in tiles:
        os.remove(p)
    st.cleanup()
    for o in objs:                       # exact names in the FBX (other weapons hold the same socket names)
        if "." in o.name:
            base = o.name.split(".")[0]
            other = bpy.data.objects.get(base)
            if other is not None and other is not o:
                other.name = base + "_prev"
            o.name = base
    fbx = export_fbx(objs, ART + "/Weapons/" + name + ".fbx")
    lo, hi = bbox_world(meshes)
    out = {"fbx": rel(fbx), "tris_body": tris(body), "tris_mag": tris(mag),
           "length_m": round(hi.y - lo.y, 3), "height_m": round(hi.z - lo.z, 3),
           "render": rel(LOG_BLENDER + "/" + name + ".png"), "skins_sheet": rel(LOG_BLENDER + "/" + name + "_skins.png")}
    return out
