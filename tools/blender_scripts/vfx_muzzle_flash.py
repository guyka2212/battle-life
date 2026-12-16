# md: muzzle flash cards (procedural, numpy in Blender) + SM_VFX_MuzzleFlash crossed-quad mesh.
# Per class (Pistol, Rifle = SMG/AR, Shotgun, Heavy = sniper/LMG, Energy) 4 variations of
#   T_VFX_MuzzleFlash_<Class>_Front_0N.png  front star (seen down the barrel), centred
#   T_VFX_MuzzleFlash_<Class>_Side_0N.png   side cone, muzzle at the LEFT edge (u=0), flame towards +u
# 512x512 RGBA, black background, RGB = colour * intensity, A = intensity -> additive (or premultiplied) blending.
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/_bl_vfx.py", encoding="utf-8").read())

N = 512
OUT = VFX + "/MuzzleFlash"
FIRE = [(0.0, (0, 0, 0)), (0.12, (0.45, 0.06, 0.01)), (0.35, (0.95, 0.32, 0.04)),
        (0.62, (1.0, 0.68, 0.22)), (0.85, (1.0, 0.9, 0.62)), (1.0, (1.0, 0.98, 0.92))]
PLASMA = [(0.0, (0, 0, 0)), (0.12, (0.02, 0.12, 0.45)), (0.35, (0.08, 0.45, 0.95)),
          (0.62, CYAN), (0.85, (0.72, 0.93, 1.0)), (1.0, (0.95, 0.99, 1.0))]


def ramp(i, stops):
    i = np.clip(i, 0, 1)
    out = np.zeros(i.shape + (3,), np.float32)
    for (p0, c0), (p1, c1) in zip(stops[:-1], stops[1:]):
        t = np.clip((i - p0) / (p1 - p0), 0, 1)
        m = (i >= p0) & (i <= p1)
        for k in range(3):
            out[..., k] = np.where(m, c0[k] + (c1[k] - c0[k]) * t, out[..., k])
    return out


def pack(inten, stops):
    inten = np.clip(inten, 0, 1)
    rgb = ramp(inten, stops) * np.clip(inten * 1.6, 0, 1)[..., None]   # colour premultiplied by intensity
    return np.concatenate([rgb, inten[..., None]], -1)


def polar_noise(r, th, seed, rs=6.0, ts=10.0):
    """noise sampled in polar space so breakup streaks run radially."""
    nz = noise2(256, scale=4, seed=seed, octaves=4)
    ri = np.clip(r * rs / 8.0, 0, 0.999) * 255
    ti = ((th / math.tau) % 1.0) * 255
    return nz[ri.astype(int), ti.astype(int)]


def star(seed, spikes, len_rng, width, core, ring=0.0, ragged=0.3, stops=FIRE, sparks=0, hexa=False):
    rng = np.random.default_rng(seed)
    x, y = grid(N)
    r = np.sqrt(x * x + y * y); th = np.arctan2(y, x)
    i = np.zeros_like(r)
    rot = rng.uniform(0, math.tau)
    for k in range(spikes):
        a = rot + k * math.tau / spikes + rng.normal(0, 0.12)
        L = rng.uniform(*len_rng)
        w = width * rng.uniform(0.7, 1.3)
        d = np.angle(np.exp(1j * (th - a)))
        taper = w * (1.0 - 0.75 * np.clip(r / L, 0, 1)) + 0.004        # spikes get thinner outward
        petal = np.exp(-(d / taper) ** 2) * np.clip(1 - r / L, 0, 1) ** 1.3
        i = np.maximum(i, petal)
        # thin secondary spike between petals
        d2 = np.angle(np.exp(1j * (th - a - math.pi / spikes)))
        i = np.maximum(i, 0.55 * np.exp(-(d2 / (taper * 0.45)) ** 2) * np.clip(1 - r / (L * 0.55), 0, 1) ** 1.6)
    nz = polar_noise(r, th, seed + 7)
    i *= (1 - ragged) + ragged * 2 * nz
    i = np.maximum(i, np.exp(-(r / core) ** 2) * 1.05)                  # white-hot core
    i += 0.35 * np.exp(-(r / (core * 3.2)) ** 2)                        # soft bloom
    if ring > 0:
        i += ring * np.exp(-((r - core * 2.2) / (core * 0.35)) ** 2) * (0.6 + 0.4 * nz)
    if hexa:                                                             # energy: hexagonal shock lattice
        hx = np.cos(6 * th) * 0.5 + 0.5
        i += 0.45 * np.exp(-((r - 0.42) / 0.03) ** 2) * (0.5 + 0.5 * hx) + 0.25 * np.exp(-((r - 0.62) / 0.02) ** 2)
    for _ in range(sparks):
        a = rng.uniform(0, math.tau); rr = rng.uniform(0.25, 0.85); s = rng.uniform(0.006, 0.014)
        px, py = rr * math.cos(a), rr * math.sin(a)
        i += 0.9 * np.exp(-((x - px) ** 2 + (y - py) ** 2) / (s * s))
    i *= sstep(1.0, 0.9, r)                                              # never touch the card edge
    return pack(i, stops)


def cone(seed, length, width, bulb, tongues=3, brake=0.0, side_petals=0.0, ragged=0.35, stops=FIRE,
         sparks=0, diamonds=0):
    rng = np.random.default_rng(seed)
    x, y = grid(N)
    u = (x + 0.94) / 1.88          # 0 at muzzle (left), 1 at right edge
    v = y
    i = np.zeros_like(u)
    # main flame body: widening then closing envelope
    env_w = width * (0.25 + 1.1 * np.sqrt(np.clip(u / length, 0, 1))) * np.clip(1.15 - u / length, 0, 1)
    body = np.exp(-(v / np.maximum(env_w, 1e-3)) ** 2) * np.clip(1 - u / length, 0, 1) ** 0.8 * (u > -0.01)
    i = np.maximum(i, body * 0.85)
    # forward tongues
    for k in range(tongues):
        off = rng.normal(0, width * 0.35)
        L = length * rng.uniform(0.6, 1.0)
        w = width * rng.uniform(0.12, 0.28)
        cv = off * np.clip(u / L, 0, 1) + rng.normal(0, 0.02) * np.sin(u * 9 + k)
        tw = w * (1 - 0.8 * np.clip(u / L, 0, 1)) + 0.004
        i = np.maximum(i, np.exp(-((v - cv) / tw) ** 2) * np.clip(1 - u / L, 0, 1) * (u > 0))
    # muzzle bulb
    i = np.maximum(i, np.exp(-(((u - bulb * 0.6) / bulb) ** 2 + (v / (bulb * 1.1)) ** 2)) * 1.05)
    # muzzle brake side jets (sniper / LMG)
    if brake > 0:
        for sgn in (-1, 1):
            ang = math.radians(rng.uniform(58, 75))
            dx, dy = math.cos(ang), sgn * math.sin(ang)
            px, py = u * 1.88 - 0.06, v
            along = px * dx + py * dy
            across = -px * dy + py * dx
            jet = np.exp(-(across / (0.05 + 0.18 * np.clip(along, 0, 1))) ** 2) * np.clip(1 - along / brake, 0, 1) * (along > 0)
            i = np.maximum(i, jet * 0.9)
    # flash-hider petals (rifle) - short flares at an angle
    if side_petals > 0:
        for k in range(4):
            ang = math.radians(rng.uniform(25, 45)) * (1 if k % 2 else -1)
            px, py = u * 1.88 - 0.04, v
            along = px * math.cos(ang) + py * math.sin(ang)
            across = -px * math.sin(ang) + py * math.cos(ang)
            i = np.maximum(i, 0.8 * np.exp(-(across / (0.02 + 0.08 * np.clip(along, 0, 1))) ** 2)
                           * np.clip(1 - along / side_petals, 0, 1) * (along > 0))
    if diamonds:
        for k in range(diamonds):                                         # energy shock diamonds
            cu = 0.12 + k * length / (diamonds + 0.5)
            i += 0.6 * np.exp(-(((u - cu) / 0.018) ** 2 + (v / (width * 0.5)) ** 2)) * (1 - k / (diamonds + 1))
    nz = noise2(N, scale=3, seed=seed + 11, octaves=4)
    streak = noise2(N, scale=2, seed=seed + 23, octaves=3)                # coarse, then stretched along u
    streak = np.repeat(streak[:, ::8], 8, axis=1)[:, :N]
    streak = gblur(streak, 6)
    i *= (1 - ragged) + ragged * 2 * (0.5 * nz + 0.5 * streak)
    for _ in range(sparks):
        su = rng.uniform(0.1, length * 1.1); sv = rng.normal(0, width * 0.9); s = rng.uniform(0.005, 0.012)
        i += 0.9 * np.exp(-(((u - su) / (s * 2.5)) ** 2 + ((v - sv) / s) ** 2))
    i *= sstep(1.0, 0.92, np.abs(v)) * sstep(1.0, 0.92, np.abs(x))
    return pack(i, stops)


CLASSES = {
    "Pistol":  dict(front=lambda s: star(s, 4 + s % 2, (0.45, 0.65), 0.22, 0.12, ragged=0.35),
                    side=lambda s: cone(s, 0.62, 0.44, 0.12, tongues=3, ragged=0.35)),
    "Rifle":   dict(front=lambda s: star(s, 5 + s % 2, (0.6, 0.9), 0.17, 0.11, ring=0.25, ragged=0.3),
                    side=lambda s: cone(s, 0.82, 0.4, 0.11, tongues=5, side_petals=0.45, ragged=0.3)),
    "Shotgun": dict(front=lambda s: star(s, 8 + s % 3, (0.55, 0.9), 0.2, 0.16, ragged=0.55, sparks=18),
                    side=lambda s: cone(s, 0.78, 0.66, 0.16, tongues=8, ragged=0.55, sparks=22)),
    "Heavy":   dict(front=lambda s: star(s, 4, (0.75, 0.95), 0.14, 0.14, ring=0.45, ragged=0.3),
                    side=lambda s: cone(s, 0.9, 0.46, 0.13, tongues=5, brake=0.7, ragged=0.3)),
    "Energy":  dict(front=lambda s: star(s, 6, (0.5, 0.7), 0.12, 0.13, ring=0.45, ragged=0.15, stops=PLASMA, hexa=True),
                    side=lambda s: cone(s, 0.85, 0.34, 0.13, tongues=3, ragged=0.15, stops=PLASMA, diamonds=4)),
}

files = []
for cname, fn in CLASSES.items():
    for v in range(4):
        seed = 101 + v * 17 + len(cname) * 3
        for kind in ("Front", "Side"):
            a = fn["front" if kind == "Front" else "side"](seed if kind == "Front" else seed + 5)
            p = OUT + "/T_VFX_MuzzleFlash_%s_%s_%02d.png" % (cname, kind, v + 1)
            save_png(a, p)
            files.append(p)

# ------------------------------------------------------------------ crossed-quad mesh (faces Unity +Z = Blender -Y)
clear_scene()
coll = new_coll("BL_SM_VFX_MuzzleFlash")
FRONT, LEN, WID = 0.20, 0.30, 0.30          # metres at scale 1 (rifle size); muzzle point = pivot
bm = bmesh.new()
uvl = bm.loops.layers.uv.verify()


def quad(pts, uvs, mi):
    vs = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(vs)
    f.material_index = mi
    for l, uv in zip(f.loops, uvs):
        l[uvl].uv = uv


h = FRONT / 2
# front star: in the XZ plane, normal -Y (Unity +Z, towards the target / away from shooter)
quad([(-h, 0, -h), (h, 0, -h), (h, 0, h), (-h, 0, h)], [(0, 0), (1, 0), (1, 1), (0, 1)], 0)
# side cones: u=0 at the muzzle (y=0), u=1 at y=-LEN; two quads crossed at 90 degrees around the barrel axis
w = WID / 2
quad([(0, 0, -w), (0, -LEN, -w), (0, -LEN, w), (0, 0, w)], [(0, 0), (1, 0), (1, 1), (0, 1)], 1)    # vertical
quad([(-w, 0, 0), (-w, -LEN, 0), (w, -LEN, 0), (w, 0, 0)], [(0, 0), (1, 0), (1, 1), (0, 1)], 1)    # horizontal
mf = tex_mat("M_VFX_MuzzleFlash_Front", OUT + "/T_VFX_MuzzleFlash_Rifle_Front_01.png", emit=True, strength=4)
ms = tex_mat("M_VFX_MuzzleFlash_Side", OUT + "/T_VFX_MuzzleFlash_Rifle_Side_01.png", emit=True, strength=4)
obj = mesh_obj("SM_VFX_MuzzleFlash", bm, [mf, ms], coll, smooth=False)
fbx = export_fbx([obj], OUT + "/SM_VFX_MuzzleFlash.fbx")
# preview sheet for review: 5 rows (classes) x 8 (front 1-4, side 1-4) over dark grey, additive
tiles = []
for cname in CLASSES:
    row = []
    for kind in ("Front", "Side"):
        for v in range(4):
            a = load_png(OUT + "/T_VFX_MuzzleFlash_%s_%s_%02d.png" % (cname, kind, v + 1))
            row.append(resize(a, 192)[..., :3] + 0.06)
    tiles.append(np.concatenate(row, 1))
save_png(np.clip(np.concatenate(tiles, 0), 0, 1), LOGV + "/muzzle_flash_preview.png")
result = {"textures": len(files), "tris": tri_count(obj), "fbx": fbx, "fbx_bytes": os.path.getsize(fbx)}
