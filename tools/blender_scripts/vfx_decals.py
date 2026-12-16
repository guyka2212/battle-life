# md: HDRP decals (procedural, numpy in Blender). 512x512, three maps per decal:
#   T_VFX_Decal_<Name>_BaseColor.png  sRGB colour + A = decal opacity
#   T_VFX_Decal_<Name>_Normal.png     tangent normal, OpenGL (+Y), import as Normal Map
#   T_VFX_Decal_<Name>_Mask.png       HDRP decal mask: R metallic, G AO, B mask opacity, A smoothness (linear)
# Bullet holes: Concrete, Metal, Wood, Dirt (x2). Blood splats x4. Scorch marks x2.
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/_bl_vfx.py", encoding="utf-8").read())

N = 512
OUT = VFX + "/Decals"


def use_scale(k):
    """k < 1 zooms in: features authored in -1..1 space appear 1/k larger on the card."""
    global x, y, R, TH, SC
    SC = k
    gx, gy = grid(N)
    x, y = gx * k, gy * k
    R = np.sqrt(x * x + y * y)
    TH = np.arctan2(y, x)


use_scale(1.0)


def ang_wobble(seed, amp=0.25, harm=14):
    rng = np.random.default_rng(seed)
    w = np.zeros_like(TH)
    for k in range(1, harm + 1):
        w += rng.normal(0, 1) / k ** 0.9 * np.sin(k * TH + rng.uniform(0, math.tau))
    return 1 + amp * w / (np.abs(w).max() + 1e-6)


def segs_mask(segs, width):
    """anti-aliased union of line segments [(x0,y0,x1,y1,w_scale)] in -1..1 space."""
    m = np.zeros_like(R)
    px = 2.0 * SC / N                                     # card spans -SC..SC
    for x0, y0, x1, y1, ws in segs:
        lo_x, hi_x = min(x0, x1) - 0.05, max(x0, x1) + 0.05
        lo_y, hi_y = min(y0, y1) - 0.05, max(y0, y1) + 0.05
        c0 = max(int((lo_x + SC) / px), 0); c1 = min(int((hi_x + SC) / px) + 1, N)
        r0 = max(int((SC - hi_y) / px), 0); r1 = min(int((SC - lo_y) / px) + 1, N)
        if c1 <= c0 or r1 <= r0:
            continue
        X = x[r0:r1, c0:c1]; Y = y[r0:r1, c0:c1]
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy + 1e-9
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / L2, 0, 1)
        d = np.sqrt((X - x0 - t * dx) ** 2 + (Y - y0 - t * dy) ** 2)
        wv = width * ws * (1 - 0.7 * t)                      # taper towards the end
        m[r0:r1, c0:c1] = np.maximum(m[r0:r1, c0:c1], np.clip(1 - (d - wv) / px, 0, 1) * (d < wv + px))
    return m


def cracks(seed, n, r0, r1, width=0.006, branch=0.35):
    rng = np.random.default_rng(seed)
    segs = []
    for k in range(n):
        a = rng.uniform(0, math.tau); r = r0 * rng.uniform(0.8, 1.1)
        L = rng.uniform(r0 + 0.1, r1)
        px_, py_ = r * math.cos(a), r * math.sin(a)
        w = 1.0
        while r < L:
            a += rng.normal(0, 0.28)
            step = rng.uniform(0.02, 0.05)
            nx_, ny_ = px_ + step * math.cos(a), py_ + step * math.sin(a)
            segs.append((px_, py_, nx_, ny_, w))
            if rng.random() < branch * 0.15:
                ba = a + rng.choice([-1, 1]) * rng.uniform(0.4, 0.9)
                bl = rng.uniform(0.04, 0.12)
                segs.append((nx_, ny_, nx_ + bl * math.cos(ba), ny_ + bl * math.sin(ba), w * 0.6))
            px_, py_ = nx_, ny_
            r = math.hypot(px_, py_)
            w *= 0.93
    return segs_mask(segs, width)


def speckle(seed, count, rmin, rmax, smin, smax, dirn=None):
    rng = np.random.default_rng(seed)
    m = np.zeros_like(R)
    for _ in range(count):
        a = rng.uniform(0, math.tau) if dirn is None else dirn + rng.normal(0, 0.6)
        rr = rng.uniform(rmin, rmax)
        cx, cy = rr * math.cos(a), rr * math.sin(a)
        s = rng.uniform(smin, smax)
        m = np.maximum(m, sstep(s, s * 0.6, np.sqrt((x - cx) ** 2 + (y - cy) ** 2)))
    return m


def write(name, base_rgb, alpha, height, metal, ao, smooth, nstrength=6.0):
    alpha = np.clip(alpha, 0, 1) * sstep(1.0, 0.9, np.maximum(np.abs(x), np.abs(y)))   # clean borders
    save_png(np.concatenate([np.clip(base_rgb, 0, 1), alpha[..., None]], -1), OUT + "/T_VFX_Decal_%s_BaseColor.png" % name)
    nrm = normal_from_height(gblur(height, 0.8), nstrength)
    save_png(nrm, OUT + "/T_VFX_Decal_%s_Normal.png" % name)
    mask = np.stack([np.clip(metal, 0, 1), np.clip(ao, 0, 1), alpha, np.clip(smooth, 0, 1)], -1)
    save_png(mask, OUT + "/T_VFX_Decal_%s_Mask.png" % name)
    return name


made = []

# ------------------------------------------------------------------ bullet holes (decal ~0.12 m)
use_scale(0.6)
for v in range(2):
    s = 10 + v
    # CONCRETE: dark hole, chipped fresh-concrete crater, radial hairline cracks, dust ring
    edge = 0.24 * ang_wobble(s, 0.35)
    hole = sstep(0.075 * ang_wobble(s + 1, 0.25), 0.055, R)
    crater = sstep(edge, edge * 0.85, R)
    cr = cracks(s + 2, 7 + v * 2, 0.2, 0.52, 0.004)
    dust = sstep(0.62, 0.25, R) * (0.4 + 0.6 * noise2(N, 6, s + 3))
    grit = noise2(N, 40, s + 4, 3)
    base = col((0.62, 0.6, 0.56), (N, N)) * (0.85 + 0.3 * grit[..., None])
    base = lerp(base, col((0.33, 0.32, 0.3), (N, N)), (cr * 0.9)[..., None])
    base = lerp(base, col((0.04, 0.04, 0.04), (N, N)), hole[..., None])
    base = lerp(base, base * 0.75, (sstep(0.0, 1.0, (1 - R / np.maximum(edge, 1e-3))) * crater * 0.6)[..., None])
    height = -crater * (1 - R / np.maximum(edge, 1e-3)) * 0.6 * (0.7 + 0.6 * grit) - hole * 0.6 - cr * 0.25
    alpha = np.maximum.reduce([crater, cr * 0.85, hole, dust * 0.35])
    made.append(write("BulletHole_Concrete_%02d" % (v + 1), base, alpha, height * 8,
                      0 * R, 1 - 0.8 * hole - 0.3 * crater, 0.12 + 0 * R))

    # METAL: punched hole, raised bright petal lip, chipped paint ring, heat tint
    lip_r = 0.11 * ang_wobble(s + 5, 0.15, 8)
    hole = sstep(0.07 * ang_wobble(s + 6, 0.2, 10), 0.055, R)
    lip = np.exp(-((R - lip_r) / 0.035) ** 2) * (1 - hole)
    petals = (0.6 + 0.4 * np.cos(TH * (5 + v) + s)) * lip
    chip_r = 0.26 * ang_wobble(s + 7, 0.45)
    chip = sstep(chip_r, chip_r * 0.92, R) * (1 - hole)
    heat = np.exp(-((R - 0.2) / 0.08) ** 2) * (1 - chip * 0.5)
    sc = noise2(N, 30, s + 8, 3)
    base = col((0.6, 0.6, 0.62), (N, N)) * (0.85 + 0.25 * sc[..., None])          # bare steel
    base = lerp(base, col((0.35, 0.25, 0.18), (N, N)), (heat * 0.5 * (1 - chip))[..., None])
    burn = np.exp(-((R - chip_r) / 0.018) ** 2) * 0.9                       # burnt paint edge
    base = lerp(base, col((0.06, 0.055, 0.05), (N, N)), burn[..., None])
    base = lerp(base, col((0.85, 0.85, 0.86), (N, N)), (petals * 0.6)[..., None])
    base = lerp(base, col((0.03, 0.03, 0.035), (N, N)), hole[..., None])
    height = petals * 1.0 - hole * 1.2 + chip * 0.15 + 0.1 * sc * chip - burn * 0.1
    alpha = np.maximum.reduce([chip, hole, petals, heat * 0.4, burn])
    metal = np.clip(chip + petals, 0, 1) * (1 - hole) * (1 - burn)
    made.append(write("BulletHole_Metal_%02d" % (v + 1), base, alpha, height * 6,
                      metal, 1 - 0.85 * hole, 0.55 * chip + 0.35 * petals + 0.1))

    # WOOD: splintered hole torn along the vertical grain, raw light wood fibres
    rng = np.random.default_rng(s + 9)
    hole = sstep(0.07, 0.05, np.sqrt((x / 0.85) ** 2 + (y / 1.15) ** 2) * ang_wobble(s + 10, 0.3))
    segs = []
    for k in range(34):
        a = math.pi / 2 * rng.choice([-1, 1]) + rng.normal(0, 0.45)
        r0 = rng.uniform(0.04, 0.09); L = rng.uniform(0.05, 0.26) * (1.4 if abs(math.cos(a)) < 0.3 else 0.8)
        segs.append((r0 * math.cos(a), r0 * math.sin(a), (r0 + L) * math.cos(a), (r0 + L) * math.sin(a), rng.uniform(0.35, 1.3)))
    spl = segs_mask(segs, 0.014) * (0.75 + 0.25 * noise2(N, 20, s + 17, 2))
    fibre = noise2(N, 3, s + 11, 4, m=None)
    grain = 0.5 + 0.5 * np.sin(x * 90 + 6 * fibre)
    torn = sstep(0.24, 0.13, np.sqrt((x / 0.65) ** 2 + (y / 1.3) ** 2) * ang_wobble(s + 12, 0.45)) * (1 - hole)
    base = col((0.66, 0.54, 0.4), (N, N)) * (0.8 + 0.25 * grain[..., None])
    base = lerp(base, col((0.36, 0.26, 0.17), (N, N)), (torn * 0.55)[..., None])
    base = lerp(base, col((0.05, 0.035, 0.025), (N, N)), hole[..., None])
    height = spl * (0.5 + 0.5 * grain) * 0.8 - hole * 1.0 - torn * 0.3
    alpha = np.maximum.reduce([spl, hole, torn])
    made.append(write("BulletHole_Wood_%02d" % (v + 1), base, alpha, height * 6,
                      0 * R, 1 - 0.8 * hole - 0.2 * torn, 0.18 + 0 * R))

    # DIRT: soft crater with darker moist soil and thrown clods
    edge = 0.3 * ang_wobble(s + 13, 0.3)
    crater = sstep(edge, edge * 0.6, R)
    pit = sstep(0.12 * ang_wobble(s + 14, 0.3), 0.04, R)
    clods = speckle(s + 15, 34, 0.24, 0.5, 0.01, 0.03)
    soil = noise2(N, 24, s + 16, 4)
    base = col((0.33, 0.25, 0.17), (N, N)) * (0.75 + 0.5 * soil[..., None])
    base = lerp(base, col((0.12, 0.085, 0.06), (N, N)), (pit * 0.9)[..., None])
    height = -crater * 0.6 - pit * 0.6 + clods * 0.6 + 0.2 * soil * crater + crater * np.exp(-((R - edge) / 0.04) ** 2) * 0.4
    alpha = np.maximum.reduce([crater * (0.75 + 0.25 * soil), clods, pit])
    made.append(write("BulletHole_Dirt_%02d" % (v + 1), base, alpha, height * 5,
                      0 * R, 1 - 0.5 * pit, 0.08 + 0.2 * pit))

# ------------------------------------------------------------------ blood splats (decal ~0.6-1.2 m)
use_scale(1.0)
for v in range(4):
    s = 40 + v * 7
    rng = np.random.default_rng(s)
    dirn = rng.uniform(0, math.tau)
    stretch = 1.0 + 0.5 * (v % 2)
    ca, sa = math.cos(dirn), math.sin(dirn)
    u = x * ca + y * sa; w = -x * sa + y * ca
    Rb = np.sqrt((u / stretch) ** 2 + w ** 2)
    pool_r = (0.22 + 0.05 * v) * ang_wobble(s + 1, 0.45, 18)
    body = sstep(pool_r, pool_r * 0.93, Rb)
    lobes = speckle(s + 2, 14, 0.15, 0.4, 0.04, 0.09, dirn) * 0.95
    drops = speckle(s + 3, 70 + 20 * v, 0.25, 0.85, 0.006, 0.022, dirn if v % 2 else None)
    # directional streaks (impact spatter tails)
    segs = []
    for k in range(10 + 3 * v):
        a = dirn + rng.normal(0, 0.45); r0 = rng.uniform(0.2, 0.4); L = rng.uniform(0.1, 0.35)
        segs.append((r0 * math.cos(a), r0 * math.sin(a), (r0 + L) * math.cos(a), (r0 + L) * math.sin(a), rng.uniform(0.5, 1.2)))
    tails = segs_mask(segs, 0.012)
    cover = np.clip(np.maximum.reduce([body, lobes, drops, tails]), 0, 1)
    thick = gblur(cover, 3) * cover
    nz = noise2(N, 10, s + 4, 4)
    dry = sstep(0.3, 0.9, nz) * (1 - thick)                                   # thinner areas dried darker
    base = lerp(col((0.34, 0.025, 0.02), (N, N)), col((0.16, 0.012, 0.01), (N, N)), (thick * 0.8)[..., None])
    base = lerp(base, col((0.12, 0.03, 0.02), (N, N)), (dry * 0.5)[..., None])
    alpha = cover * (0.8 + 0.2 * thick) * (0.85 + 0.15 * nz)
    height = thick * 0.6 + gblur(cover, 1.5) * 0.25
    made.append(write("Blood_%02d" % (v + 1), base, alpha, height * 3,
                      0 * R, 1 - 0.1 * thick, 0.35 + 0.5 * thick, nstrength=3))

# ------------------------------------------------------------------ scorch marks (decal ~1.5-2.5 m)
for v in range(2):
    s = 80 + v * 5
    rr = 0.75 * ang_wobble(s, 0.3, 20)
    soot = sstep(rr, rr * 0.25, R)
    pn = noise2(1024, 24, s + 1, 4)                                             # sampled in polar space -> radial streaks
    ti = (((TH / math.tau) % 1.0) * 1023).astype(int); ri = np.clip(R * 60, 0, 1023).astype(int)
    streak = pn[ri, ti]
    streak = (streak - streak.min()) / (streak.max() - streak.min() + 1e-6)
    nz = noise2(N, 8, s + 2, 5)
    dens = np.clip(soot * (0.7 + 0.4 * nz) * (0.75 + 0.3 * streak), 0, 1)
    core = sstep(0.3, 0.0, R)
    embers = speckle(s + 3, 30, 0.05, 0.5, 0.004, 0.012) * (1 - core * 0.5)
    base = lerp(col((0.12, 0.1, 0.085), (N, N)), col((0.02, 0.018, 0.016), (N, N)), np.clip(dens * 1.2, 0, 1)[..., None])
    base = lerp(base, col((0.3, 0.27, 0.24), (N, N)), (embers * 0.6)[..., None])              # pale ash flecks
    alpha = np.clip(dens * 1.1, 0, 0.97)
    height = -core * 0.3 + nz * dens * 0.3
    made.append(write("Scorch_%02d" % (v + 1), base, alpha, height * 3,
                      0 * R, 1 - 0.35 * dens, 0.05 + 0 * R, nstrength=2))

# review sheet: every decal over concrete-grey and dark plate, + its normal map
tiles = []
for name in made:
    b = load_png(OUT + "/T_VFX_Decal_%s_BaseColor.png" % name)
    nm = load_png(OUT + "/T_VFX_Decal_%s_Normal.png" % name)
    b = resize(b, 192); nm = resize(nm, 192)
    lt = 0.72 * (1 - b[..., 3:4]) + b[..., :3] * b[..., 3:4]
    dk = 0.18 * (1 - b[..., 3:4]) + b[..., :3] * b[..., 3:4]
    tiles.append(np.concatenate([lt, dk, nm[..., :3]], 0))
rows = [np.concatenate(tiles[i:i + 7], 1) for i in range(0, len(tiles), 7)]
save_png(np.concatenate(rows, 0), LOGV + "/decals_preview.png")
result = {"decals": made, "count": len(made)}
