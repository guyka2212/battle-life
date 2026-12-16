# md: SM_VFX_TeleportRing v2 (audio_vfx milestone) - lies flat on the ground, pivot at the centre, Unity Y up.
#   - thin bright outer ring (r 0.86-0.89 m) + very thin inner ring (r 0.55 m)
#   - inner rune band: flat annulus r 0.60-0.78 m carrying a procedural glyph strip
#   - 8 Forerunner-style arc segments outside (r 0.93-0.97 m)
# One material M_VFX_TeleportRing, one emissive texture T_VFX_TeleportRing_Emissive.png (2048x512, game cyan #5fd0ff):
#   V 0.0-0.5 = glow band (bright centre line across V, constant along U)  -> rings and arcs
#   V 0.5-1.0 = rune strip (U runs 0..2 around the circumference, texture wraps) -> rune band; scroll U to spin
# RGB = emissive colour, A = intensity: use additive, or alpha-blend with emissive intensity ~10-20 in HDRP.
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/_bl_vfx.py", encoding="utf-8").read())

OUT = VFX + "/Teleport"
W, H = 2048, 512
cy = np.array(CYAN, np.float32)


def emissive(i):
    i = np.clip(i, 0, 1)
    rgb = cy[None, None] * np.clip(i * 1.3, 0, 1)[..., None]
    rgb = lerp(rgb, np.ones(3, np.float32)[None, None], sstep(0.7, 1.0, i)[..., None] * 0.85)   # white-hot peaks
    return np.concatenate([rgb, i[..., None]], -1)


# ---------------------------------------------------------------- texture
img = np.zeros((H, W, 4), np.float32)
hh = H // 2
# glow band (bottom half of the image = V 0..0.5): gaussian core + soft halo across V, faint ticks along U
gv = np.linspace(1, 0, hh)[:, None]                      # row 0 of this half = V 0.5, last row = V 0
gu = np.linspace(0, 1, W)[None, :]
c = np.abs(gv - 0.5) * 2                                 # 0 centre .. 1 edge of the band
gi = np.exp(-(c / 0.18) ** 2) + 0.35 * np.exp(-(c / 0.55) ** 2)
ticks = (np.abs(((gu * 96) % 1.0) - 0.5) < 0.04) * np.exp(-(c / 0.35) ** 2) * 0.35
img[hh:] = emissive(np.clip(gi * 0.85 + ticks, 0, 1) * np.ones((hh, W)))

# rune strip (top half = V 0.5..1): 48 glyphs, each 3-6 strokes on a 4x5 lattice, plus border lines
rng = np.random.default_rng(1337)
strip = np.zeros((hh, W), np.float32)
ys, xs = np.mgrid[0:hh, 0:W].astype(np.float32)


def stroke(x0, y0, x1, y1, w):
    lo_x, hi_x = max(int(min(x0, x1) - w - 2), 0), int(max(x0, x1) + w + 3)
    lo_y, hi_y = max(int(min(y0, y1) - w - 2), 0), int(max(y0, y1) + w + 3)
    X = xs[lo_y:hi_y, lo_x:hi_x]; Y = ys[lo_y:hi_y, lo_x:hi_x]
    dx, dy = x1 - x0, y1 - y0
    t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1)
    d = np.sqrt((X - x0 - t * dx) ** 2 + (Y - y0 - t * dy) ** 2)
    strip[lo_y:hi_y, lo_x:hi_x] = np.maximum(strip[lo_y:hi_y, lo_x:hi_x], np.clip(w + 0.5 - d, 0, 1))


NG = 24                                                  # strip repeats twice around the band -> 48 glyphs
cell = W / NG
for g in range(NG):
    x0 = g * cell + cell * 0.22; gw = cell * 0.56
    y0 = hh * 0.26; gh = hh * 0.48
    pts = [(x0 + gw * i / 3, y0 + gh * j / 4) for i in range(4) for j in range(5)]
    if g % 8 == 7:                                       # separator glyph: diamond
        cx_, cy_ = g * cell + cell / 2, hh / 2
        for a, b in (((0, -1), (1, 0)), ((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1))):
            stroke(cx_ + a[0] * gw * 0.35, cy_ + a[1] * gh * 0.35, cx_ + b[0] * gw * 0.35, cy_ + b[1] * gh * 0.35, 3.2)
        continue
    stroke(pts[0][0], pts[0][1], pts[4][0], pts[4][1], 3.2) if rng.random() < 0.5 else None
    for s in range(int(rng.integers(2, 5))):
        a = int(rng.integers(0, 20)); b = int(rng.integers(0, 20))
        pa, pb = pts[a], pts[b]
        if abs(pa[0] - pb[0]) > gw * 0.7 and abs(pa[1] - pb[1]) > gh * 0.5:
            continue                                     # avoid long diagonals: keeps glyphs angular
        stroke(pa[0], pa[1], pb[0], pb[1], 3.2)
for yy in (hh * 0.12, hh * 0.88):                        # border lines
    stroke(2, yy, W - 3, yy, 2.5)
strip = np.maximum(strip * 0.78, gblur(strip, 5) * 0.5)  # cyan strokes + inner glow (white only where strokes cross)
img[:hh] = emissive(strip)
tex = save_png(img, OUT + "/T_VFX_TeleportRing_Emissive.png")

# ---------------------------------------------------------------- mesh
clear_scene()
coll = new_coll("BL_SM_VFX_TeleportRing")
bm = bmesh.new()
uvl = bm.loops.layers.uv.verify()


def band(r_in, r_out, z, h, a0=0.0, a1=math.tau, seg=96, closed=True, vrange=(0.02, 0.48), urep=1.0):
    """flat band: top face carries the texture (V across radius), thin outer/inner walls use the band edge."""
    n = seg if closed else seg + 1
    rows = []
    for i in range(n):
        a = a0 + (a1 - a0) * i / seg
        ca, sa = math.cos(a), math.sin(a)
        rows.append([bm.verts.new((r * ca, r * sa, zz)) for r, zz in ((r_in, z), (r_out, z), (r_out, z + h), (r_in, z + h))])
    v0, v1 = vrange
    vcoord = [v0, v1, v1, v0]
    for i in range(seg):
        j = (i + 1) % n if closed else i + 1
        u0 = (a0 + (a1 - a0) * i / seg) / math.tau * urep
        u1 = (a0 + (a1 - a0) * (i + 1) / seg) / math.tau * urep
        for k in range(4):
            kk = (k + 1) % 4
            if h <= 0 and k != 3:
                continue
            f = bm.faces.new((rows[i][k], rows[j][k], rows[j][kk], rows[i][kk]))
            vk, vkk = vcoord[k], vcoord[kk]
            if k == 2:      # top face: inner -> outer across V
                vk, vkk = v1, v0
            for l, uv in zip(f.loops, ((u0, vk), (u1, vk), (u1, vkk), (u0, vkk))):
                l[uvl].uv = uv
    if not closed and h > 0:
        for ring in (rows[0], rows[-1]):
            f = bm.faces.new(ring)
            for l in f.loops:
                l[uvl].uv = (a0 / math.tau, (v0 + v1) / 2)


band(0.86, 0.89, 0.0, 0.012, seg=128)                               # thin bright outer ring
band(0.548, 0.556, 0.0, 0.006, seg=96)                              # very thin inner ring
for i in range(8):                                                  # Forerunner arc segments
    a = i * math.tau / 8 + math.radians(4)
    band(0.93, 0.965, 0.0, 0.008, a, a + math.tau / 8 - math.radians(8), seg=10, closed=False)
# rune band: flat annulus (top only) slightly above the ground, V 0.5..1 = rune strip
rows = []
SEGR = 128
for i in range(SEGR):
    a = i * math.tau / SEGR
    rows.append((bm.verts.new((0.60 * math.cos(a), 0.60 * math.sin(a), 0.003)), bm.verts.new((0.78 * math.cos(a), 0.78 * math.sin(a), 0.003))))
for i in range(SEGR):
    j = (i + 1) % SEGR
    f = bm.faces.new((rows[i][0], rows[i][1], rows[j][1], rows[j][0]))
    u0, u1 = 2 * i / SEGR, 2 * (i + 1) / SEGR                       # strip tiles twice: glyphs keep their aspect
    for l, uv in zip(f.loops, ((u0, 0.5), (u0, 1.0), (u1, 1.0), (u1, 0.5))):
        l[uvl].uv = uv
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
for f in bm.faces:
    if abs(f.normal.z) > 0.9 and f.normal.z < 0 and f.calc_center_median().z > 0.001:
        f.normal_flip()
mt = tex_mat("M_VFX_TeleportRing", tex, emit=True, strength=6.0, color=(0, 0, 0), alpha=True)
obj = mesh_obj("SM_VFX_TeleportRing", bm, [mt], coll, smooth=False)
fbx = export_fbx([obj], OUT + "/SM_VFX_TeleportRing.fbx")
result = {"tris": tri_count(obj), "size": [round(d, 3) for d in obj.dimensions], "fbx": fbx, "bytes": os.path.getsize(fbx)}
