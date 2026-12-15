# md: Battle Life modular sci-fi wall kit (Halo Infinite style: clean grey armour panels, blue light strips,
# orange accent markers). Grid = 2 m, storey height 3.5 m, wall thickness 0.4 m centred on the grid line.
# Pieces: SM_Kit_Wall_2m, SM_Kit_Wall_4m, SM_Kit_WallDoor_4m, SM_Kit_WallWindow_4m, SM_Kit_Pillar_Corner.
# Pivot: bottom-centre of each piece (on the grid line). Run: python -I tools/blender_bridge.py tools/blender_scripts/env_kit_walls.py
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/_bl_common.py", encoding="utf-8").read())

H, T = 3.5, 0.4
M_BODY = mat("M_Kit_Body", (0.42, 0.45, 0.49), 0.55, 0.42)
M_PANEL = mat("M_Kit_Panel", (0.30, 0.33, 0.38), 0.65, 0.33)
M_TRIM = mat("M_Kit_Trim", (0.075, 0.08, 0.095), 0.85, 0.32)
M_LIGHT = mat("M_Kit_Light", (0.02, 0.25, 1.0), 0.0, 0.2, emit=(0.03, 0.35, 1.0), strength=6.0)
M_ACCENT = mat("M_Kit_Accent", (0.9, 0.28, 0.02), 0.2, 0.4)
MATS = [M_BODY, M_PANEL, M_TRIM, M_LIGHT, M_ACCENT]
BODY, PANEL, TRIM, LIGHT, ACCENT = range(5)


def top_cap(mb, x0, x1):
    # chamfered cap profile (y,z) extruded along X
    t = T / 2 + 0.06
    pts = [(-t, H - 0.22), (t, H - 0.22), (t, H - 0.1), (t - 0.1, H), (-t + 0.1, H), (-t, H - 0.1)]
    mb.profile(pts, x0, x1, TRIM, bevel=0.008, plane='YZ')


def base_trim(mb, x0, x1):
    t = T / 2 + 0.07
    pts = [(-t, 0.0), (t, 0.0), (t, 0.2), (t - 0.06, 0.26), (-t + 0.06, 0.26), (-t, 0.2)]
    mb.profile(pts, x0, x1, TRIM, bevel=0.008, plane='YZ')


def panel_column(mb, x0, x1, z0, z1, accent=False, light=True):
    """Raised armour panel(s) on both faces of the wall between x0..x1, z0..z1."""
    w = x1 - x0
    if w < 0.5 or z1 - z0 < 0.6:
        return
    cx = (x0 + x1) / 2
    for side in (-1, 1):
        y = side * (T / 2 + 0.03)
        # main panel, a chamfered plate
        mb.box((cx, y, (z0 + z1) / 2), (w - 0.16, 0.06, z1 - z0 - 0.16), PANEL, bevel=0.03, seg=2)
        # horizontal seam cut-in (dark strip) at 70% height
        zs = z0 + (z1 - z0) * 0.72
        mb.box((cx, side * (T / 2 + 0.062), zs), (w - 0.3, 0.012, 0.05), TRIM)
        # small vent slots near the bottom
        if w > 1.0:
            for i in range(3):
                mb.box((cx - 0.18 + i * 0.18, side * (T / 2 + 0.062), z0 + 0.32), (0.1, 0.012, 0.16), TRIM, bevel=0.01)
        # bolts in the corners
        for bx in (x0 + 0.16, x1 - 0.16):
            for bz in (z0 + 0.16, z1 - 0.16):
                mb.cyl((bx, side * (T / 2 + 0.066), bz), 0.028, 0.02, axis='Y', mi=TRIM, seg=8)
        if accent and w > 1.0:
            mb.box((x1 - 0.32, side * (T / 2 + 0.062), zs + 0.22), (0.26, 0.012, 0.09), ACCENT, bevel=0.006)


def light_strip(mb, x, z0, z1):
    for side in (-1, 1):
        mb.box((x, side * (T / 2 + 0.004), (z0 + z1) / 2), (0.1, 0.03, z1 - z0), TRIM, bevel=0.01)
        mb.box((x, side * (T / 2 + 0.018), (z0 + z1) / 2), (0.045, 0.012, z1 - z0 - 0.06), LIGHT)


def slab(mb, x0, x1, z0, z1):
    z1 = min(z1, H - 0.12)  # stay under the chamfered top cap
    mb.box(((x0 + x1) / 2, 0, (z0 + z1) / 2), (x1 - x0, T, z1 - z0), BODY, bevel=0.015)


def build_wall(name, W, opening=None):
    """opening = (kind, width, z0, height) centred at x=0."""
    mb = MB()
    x0, x1 = -W / 2, W / 2
    zbot, ztop = 0.26, H - 0.22
    if opening is None:
        slab(mb, x0, x1, 0, H)
        base_trim(mb, x0, x1)
        top_cap(mb, x0, x1)
        if W >= 4:
            panel_column(mb, x0, -0.08, zbot, ztop, accent=False)
            panel_column(mb, 0.08, x1, zbot, ztop, accent=True)
            light_strip(mb, 0, zbot + 0.1, ztop - 0.1)
        else:
            panel_column(mb, x0, x1 - 0.18, zbot, ztop, accent=True)
            light_strip(mb, x1 - 0.12, zbot + 0.1, ztop - 0.1)
        return finish(name, mb, MATS, coll)
    kind, ow, oz, oh = opening
    ox0, ox1 = -ow / 2, ow / 2
    oz1 = oz + oh
    # slab around the opening
    slab(mb, x0, ox0, 0, H)
    slab(mb, ox1, x1, 0, H)
    slab(mb, ox0, ox1, oz1, H)
    if oz > 0:
        slab(mb, ox0, ox1, 0, oz)
    top_cap(mb, x0, x1)
    if kind == 'door':
        base_trim(mb, x0, ox0 - 0.12)
        base_trim(mb, ox1 + 0.12, x1)
    else:
        base_trim(mb, x0, x1)
    # side panels
    panel_column(mb, x0, ox0 - 0.2, zbot, ztop, accent=False)
    panel_column(mb, ox1 + 0.2, x1, zbot, ztop, accent=True)
    # frame: jambs, header, sill, protrudes 0.08 past the wall faces
    fw, fd = 0.16, T + 0.16
    mb.box((ox0 - fw / 2, 0, oz1 / 2 + (0.0 if kind == 'door' else oz / 2)),
           (fw, fd, oz1 + 0.12 if kind == 'door' else oh + 0.28), TRIM, bevel=0.02)
    mb.box((ox1 + fw / 2, 0, oz1 / 2 + (0.0 if kind == 'door' else oz / 2)),
           (fw, fd, oz1 + 0.12 if kind == 'door' else oh + 0.28), TRIM, bevel=0.02)
    # header with a chamfered brow
    hdr = [(-fd / 2 - 0.04, oz1), (fd / 2 + 0.04, oz1), (fd / 2 + 0.04, oz1 + 0.18), (fd / 2 - 0.04, oz1 + 0.26),
           (-fd / 2 + 0.04, oz1 + 0.26), (-fd / 2 - 0.04, oz1 + 0.18)]
    mb.profile(hdr, ox0 - fw - 0.06, ox1 + fw + 0.06, TRIM, bevel=0.01, plane='YZ')
    for side in (-1, 1):
        mb.box((0, side * (fd / 2 + 0.045), oz1 + 0.1), (ow * 0.7, 0.012, 0.05), LIGHT)
        # orange door / window marker plates on the jambs
        for jx in (ox0 - fw / 2, ox1 + fw / 2):
            mb.box((jx, side * (fd / 2 + 0.006), oz + (0.9 if kind == 'door' else oh * 0.5)), (0.1, 0.012, 0.3), ACCENT, bevel=0.008)
    if kind == 'door':
        # threshold plate
        mb.box((0, 0, 0.02), (ow, fd, 0.04), TRIM, bevel=0.01)
    else:
        sill = [(-fd / 2 - 0.08, oz - 0.12), (fd / 2 + 0.08, oz - 0.12), (fd / 2 + 0.08, oz - 0.02), (fd / 2, oz),
                (-fd / 2, oz), (-fd / 2 - 0.08, oz - 0.02)]
        mb.profile(sill, ox0 - fw - 0.06, ox1 + fw + 0.06, TRIM, bevel=0.01, plane='YZ')
        # two thin vertical mullions (cover still shootable through) - Halo-style split window
        for mx in (-ow / 6, ow / 6):
            mb.box((mx, 0, oz + oh / 2), (0.06, 0.1, oh), TRIM, bevel=0.01)
        # panels under the sill
        panel_column(mb, ox0, ox1, zbot, oz - 0.14, accent=False)
    return finish(name, mb, MATS, coll)


def build_pillar(name):
    mb = MB()
    s = 0.34
    c = 0.1
    oct_ = [(-s, -s + c), (-s + c, -s), (s - c, -s), (s, -s + c), (s, s - c), (s - c, s), (-s + c, s), (-s, s - c)]
    # body: octagon extruded in Z, built as profile in XZ? use custom: stack via bmesh
    bm = mb.bm
    def oct_prism(r, z0, z1, mi, ch=0.1):
        pts = [(-r, -r + ch), (-r + ch, -r), (r - ch, -r), (r, -r + ch), (r, r - ch), (r - ch, r), (-r + ch, r), (-r, r - ch)]
        lo = [bm.verts.new((x, y, z0)) for x, y in pts]
        hi = [bm.verts.new((x, y, z1)) for x, y in pts]
        fs = [bm.faces.new(lo[::-1]), bm.faces.new(hi)]
        for i in range(8):
            j = (i + 1) % 8
            fs.append(bm.faces.new((lo[i], lo[j], hi[j], hi[i])))
        bmesh.ops.recalc_face_normals(bm, faces=fs)
        for f in fs:
            f.material_index = mi
        edges = list({e for v in lo + hi for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=edges, offset=0.012, segments=1, affect='EDGES', clamp_overlap=True)
    oct_prism(0.30, 0, H, BODY)
    oct_prism(0.37, 0, 0.3, TRIM, ch=0.12)
    oct_prism(0.37, H - 0.25, H + 0.02, TRIM, ch=0.12)
    oct_prism(0.33, 1.5, 1.62, TRIM)
    # vertical light slots on the four flat faces
    for ang in range(4):
        R = Matrix.Rotation(math.radians(90 * ang), 3, 'Z')
        E = Matrix.Rotation(math.radians(90 * ang), 3, 'Z').to_euler()
        mb.box(R @ Vector((0, -0.302, 0.95)), (0.06, 0.02, 1.1), LIGHT, rot=E)
        mb.box(R @ Vector((0, -0.302, 2.5)), (0.06, 0.02, 1.4), LIGHT, rot=E)
    return finish(name, mb, MATS, coll)


coll = begin("BL_Kit_Walls")
pieces = {
    "SM_Kit_Wall_2m": build_wall("SM_Kit_Wall_2m", 2.0),
    "SM_Kit_Wall_4m": build_wall("SM_Kit_Wall_4m", 4.0),
    "SM_Kit_WallDoor_4m": build_wall("SM_Kit_WallDoor_4m", 4.0, ('door', 1.6, 0.0, 2.6)),
    "SM_Kit_WallWindow_4m": build_wall("SM_Kit_WallWindow_4m", 4.0, ('window', 2.0, 1.1, 1.2)),
    "SM_Kit_Pillar_Corner": build_pillar("SM_Kit_Pillar_Corner"),
}

out = {}
RENDER = os.environ.get("BL_RENDER", "1") == "1"
for n, o in pieces.items():
    if RENDER:
        st = Stage(n, coll, [o])
        st.shoot(LOG_BLENDER + "/" + n + ".png", yaw_deg=-32, pitch_deg=12)
        st.cleanup()
    fbx = export_fbx([o], ART + "/Environment/" + n + ".fbx")
    out[n] = {"tris": tris(o), "size": [round(v, 3) for v in o.dimensions], "fbx": rel(fbx)}

# kit line-up shot (temporarily offset copies, then removed)
lineup = []
xs = [-8.0, -4.6, 0.0, 4.6, 7.8]
for (n, o), x in zip(pieces.items(), xs):
    c = o.copy(); c.location.x = x; coll.objects.link(c); lineup.append(c)
st = Stage("KitLineup", coll, lineup)
st.shoot(LOG_BLENDER + "/env_kit_walls_lineup.png", yaw_deg=-20, pitch_deg=10)
st.cleanup()
for c in lineup:
    bpy.data.objects.remove(c, do_unlink=True)

result = out
