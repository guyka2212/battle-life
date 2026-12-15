# md: art_env group 4 - foliage + rocks (Once Human-style overgrown wasteland, original procedural designs).
#  Grass: SM_Fol_Grass_Short / _Tall / _Dry  - alpha-cut cards (<300 tris), one atlas (left half lush, right half dry).
#  Bushes: SM_Fol_Bush_Green / _Dry           - stems + crossed leaf-cluster cards.
#  Trees:  SM_Fol_Tree_Dead_Snag / _Dead_Wide (bare, broken), SM_Fol_Tree_Living (leaf-cluster canopy). LOD0/1/2.
#  Rocks:  SM_Env_Rock_Small / _Medium / _Large - faceted, noise-displaced; LOD0/1/2.
# Vertex colour (wind): R = bend weight (0 root -> 1 tip), G = per-card/cluster phase (0..1), B = leaf flutter mask (1 leaves,
# 0 wood / grass), A = 1. Pivot: base centre, z = 0 ground. Cards are alpha-clipped (BaseColor alpha), render two-sided.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_tex.py", encoding="utf-8").read())
exec(open(D + "_bl_env.py", encoding="utf-8").read())
import random as _rnd
import mathutils.noise as noise

coll = begin("BL_Env_Foliage")
OUT = ENV + "/Foliage"
OUTR = ENV + "/Rocks"
TX = 1024


# ====================================================================== textures
def raster_blades(img, hmap, x_lo, x_hi, count, seed, dry):
    rr = _rnd.Random(seed); n = img.shape[0]
    for k in range(count):
        h = int(n * rr.uniform(0.4, 0.98)); w = rr.uniform(7, 18) * (0.8 if dry else 1.0)
        x0 = rr.uniform(x_lo + 20, x_hi - 20); c = rr.uniform(-0.22, 0.22) * h
        ys = np.arange(h); t = ys / h
        cx = x0 + c * t ** 2; hw = w * (1 - t) ** 0.85 * 0.5 + 0.6
        bx0 = int(max(x_lo, np.floor((cx - hw).min()))); bx1 = int(min(x_hi, np.ceil((cx + hw).max()) + 1))
        if bx1 <= bx0:
            continue
        X = np.arange(bx0, bx1)[None, :]
        d = np.abs(X - cx[:, None]) / hw[:, None]
        m = d < 1.0
        if dry:
            base = np.array([0.36, 0.3, 0.16]) * rr.uniform(0.8, 1.1); tip = np.array([0.72, 0.62, 0.36]) * rr.uniform(0.85, 1.1)
        else:
            g = rr.uniform(0.75, 1.15)
            base = np.array([0.07, 0.16, 0.05]) * g; tip = np.array([0.36, 0.52, 0.16]) * g * rr.uniform(0.9, 1.15)
            if rr.random() < 0.15:
                tip = np.array([0.55, 0.52, 0.26])                                     # a few yellowed tips
        colr = base[None, None, :] * (1 - t[:, None, None]) + tip[None, None, :] * t[:, None, None]
        shade = (0.78 + 0.22 * (1 - d))[..., None]
        rib = (d < 0.12)[..., None]
        colr = colr * shade * np.where(rib, 0.85, 1.0)
        reg = img[:h, bx0:bx1]
        reg[..., :3] = np.where(m[..., None], colr, reg[..., :3]); reg[..., 3] = np.where(m, 1.0, reg[..., 3])
        hr = hmap[:h, bx0:bx1]; hr[:] = np.where(m, (1 - d) * 0.6 + 0.4 * (d < 0.12), hr)
        if dry and rr.random() < 0.35:                                                   # seed head
            sy = h - 1; sx = cx[-1]
            ya, yb = max(0, h - 70), min(n, h + 10); xa, xb = int(max(x_lo, sx - 9)), int(min(x_hi, sx + 10))
            if yb <= ya or xb <= xa:
                continue
            Y, Xg = np.mgrid[ya:yb, xa:xb]
            e = ((Xg - sx) / 7.0) ** 2 + ((Y - (h - 30)) / 34.0) ** 2 < 1
            r2 = img[Y.min():Y.max() + 1, Xg.min():Xg.max() + 1]
            r2[..., :3] = np.where(e[..., None], np.array([0.62, 0.5, 0.3]), r2[..., :3]); r2[..., 3] = np.where(e, 1, r2[..., 3])


def raster_leaves(img, hmap, cx, cy, rad, count, seed, pal, twig=True):
    rr = _rnd.Random(seed); n = img.shape[0]
    if twig:
        for k in range(7):
            a = math.radians(90 + rr.uniform(-55, 55)); L = rad * rr.uniform(0.6, 1.0)
            for s in np.linspace(0, 1, 120):
                x = int(cx + math.cos(a) * L * s); y = int(cy - rad * 0.9 + math.sin(a) * L * s + rad * 0.1)
                wpx = max(1, int(4 * (1 - s)))
                if 0 <= x < n and 0 <= y < n:
                    img[max(0, y - wpx):y + wpx, max(0, x - wpx):x + wpx, :3] = (0.16, 0.11, 0.07)
                    img[max(0, y - wpx):y + wpx, max(0, x - wpx):x + wpx, 3] = 1
    for k in range(count):
        a = rr.uniform(0, 6.283); r = rad * rr.random() ** 0.6
        px, py = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.85
        L = rr.uniform(0.16, 0.26) * rad; Wd = L * rr.uniform(0.32, 0.45); ang = a + rr.uniform(-0.8, 0.8)
        R = int(L) + 2
        Y, X = np.mgrid[int(max(0, py - R)):int(min(n, py + R)), int(max(0, px - R)):int(min(n, px + R))]
        if Y.size == 0:
            continue
        u = (X - px) * math.cos(ang) + (Y - py) * math.sin(ang); v = -(X - px) * math.sin(ang) + (Y - py) * math.cos(ang)
        tt = np.clip(u / L + 0.5, 0, 1)
        hw = Wd * 0.5 * np.sin(np.pi * tt) ** 0.75
        m = (np.abs(u) < L / 2) & (np.abs(v) < hw)
        dd = np.abs(v) / np.maximum(hw, 1e-3)
        c = np.array(pal[rr.randrange(len(pal))]) * rr.uniform(0.8, 1.15)
        colr = c[None, None, :] * (0.75 + 0.35 * (1 - dd))[..., None] * (0.9 + 0.2 * tt)[..., None]
        colr = np.where((dd < 0.1)[..., None], colr * 0.8, colr)
        reg = img[Y.min():Y.max() + 1, X.min():X.max() + 1]
        reg[..., :3] = np.where(m[..., None], colr, reg[..., :3]); reg[..., 3] = np.where(m, 1.0, reg[..., 3])
        hr = hmap[Y.min():Y.max() + 1, X.min():X.max() + 1]; hr[:] = np.where(m, 1 - dd * 0.7, hr)


def card_tex(tag, painter):
    img = np.zeros((TX, TX, 4)); img[..., :3] = (0.2, 0.25, 0.12)
    hmap = np.zeros((TX, TX))
    painter(img, hmap)
    # bleed colour into transparent texels (avoid dark fringes when mip-mapped)
    a = img[..., 3] > 0.5
    fill = img[..., :3].copy()
    for _ in range(6):
        b = blur(fill * a[..., None], 3); w = blur(a.astype(float), 3)[..., None]
        fill = np.where(a[..., None], img[..., :3], b / np.maximum(w, 1e-3))
    img[..., :3] = fill
    mask = np.stack([np.zeros((TX, TX)), 0.6 + 0.4 * hmap, np.ones((TX, TX)), 0.22 + 0.15 * hmap], -1)
    paths = [ENV_TEX + "/T_%s_%s.png" % (tag, k) for k in ("BaseColor", "MaskMap", "Normal")]
    save(paths[0], img); save(paths[1], mask, data=True); save(paths[2], normal_from_height(hmap, 2.0, wrap=False), data=True)
    ims = []
    for p, data in zip(paths, (False, True, True)):
        im = bpy.data.images.load(p, check_existing=True); im.reload()
        im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; im.alpha_mode = 'CHANNEL_PACKED'; ims.append(im)
    m = hdrp_mat("M_" + tag, *ims, alpha_clip=True)
    m.use_backface_culling = True
    return m


def paint_grass(img, hmap):
    raster_blades(img, hmap, 0, TX // 2, 62, 1, False)
    raster_blades(img, hmap, TX // 2, TX, 50, 2, True)


LEAF_GREEN = [(0.16, 0.3, 0.08), (0.22, 0.36, 0.1), (0.3, 0.4, 0.12), (0.13, 0.24, 0.07)]
LEAF_DRY = [(0.42, 0.3, 0.14), (0.5, 0.36, 0.16), (0.34, 0.25, 0.12), (0.55, 0.45, 0.2)]


def paint_leaves(img, hmap):
    h = TX // 2
    raster_leaves(img, hmap, h * 0.5, h * 0.55, h * 0.42, 220, 11, LEAF_GREEN)               # cell 0 (bottom-left) green
    raster_leaves(img, hmap, h * 1.5, h * 0.55, h * 0.42, 170, 12, LEAF_GREEN[1:] + [(0.36, 0.42, 0.14)])   # cell 1 green 2
    raster_leaves(img, hmap, h * 0.5, h * 1.55, h * 0.42, 120, 13, LEAF_DRY)                 # cell 2 dry
    raster_leaves(img, hmap, h * 1.5, h * 1.55, h * 0.42, 40, 14, LEAF_DRY)                  # cell 3 sparse dry twigs


def gen_bark(dead):
    def g():
        n = TX
        ridge = 1 - np.abs(fbm(n, 1.6, 201 + dead, lo=3, hi=60, aniso=(1, 6)))
        ridge = sstep(0.3, 0.95, ridge)
        v1 = fbm(n, 2.2, 203 + dead, lo=1, hi=12); v2 = fbm(n, 1.0, 204, lo=60)
        h = 0.7 * ridge + 0.15 * v1 + 0.08 * v2
        if dead:
            c = col((0.42, 0.39, 0.35), n) * (0.6 + 0.5 * ridge + 0.1 * v1)[..., None]
            c = mix(c, col((0.2, 0.17, 0.14), n), sstep(0.4, 0.05, ridge) * 0.6)
        else:
            c = col((0.28, 0.21, 0.15), n) * (0.55 + 0.55 * ridge + 0.1 * v1)[..., None]
            moss = sstep(0.25, 0.7, fbm(n, 2.4, 205, lo=1, hi=10) * 0.5 + 0.5) * sstep(0.5, 0.2, ridge)
            c = mix(c, col((0.18, 0.26, 0.08), n), moss * 0.7)
        return c, h, np.zeros((n, n)), 0.12 + 0.12 * ridge, 6.0
    return g


def gen_rock():
    n = TX
    v1 = fbm(n, 2.2, 301, lo=1, hi=14); v2 = fbm(n, 1.2, 302, lo=30); v3 = fbm(n, 1.8, 303, lo=4, hi=80)
    cr = cracks(n, 304, freq=2.5, width=0.012, density=0.55, detail=True)
    strata = 0.5 + 0.5 * np.sin((np.arange(n)[:, None] / n * 2 * np.pi * 7) + 3 * v1)
    h = 0.35 * v1 + 0.2 * v3 + 0.08 * v2 + 0.12 * strata - 0.7 * cr
    c = col((0.42, 0.4, 0.37), n) * (0.75 + 0.18 * v1 + 0.1 * v2 + 0.06 * strata)[..., None]
    c = mix(c, col((0.5, 0.45, 0.38), n), sstep(0.2, 0.7, v3) * 0.35)
    lichen = sstep(0.55, 0.8, fbm(n, 2.0, 305, lo=2, hi=40) * 0.5 + 0.5)
    c = mix(c, col((0.5, 0.5, 0.25), n), lichen * 0.45)
    moss = sstep(0.62, 0.85, fbm(n, 2.5, 306, lo=1, hi=12) * 0.5 + 0.5)
    c = mix(c, col((0.17, 0.24, 0.08), n), moss * 0.75)
    c = mix(c, col((0.1, 0.1, 0.09), n), cr)
    return c, h, np.zeros((n, n)), 0.22 + 0.1 * v2 + 0.15 * moss * 0, 4.0


M_GRASS = card_tex("Fol_GrassAtlas", paint_grass)
M_LEAF = card_tex("Fol_LeafAtlas", paint_leaves)
M_BARK = tex_set("Fol_Bark", gen_bark(0), force=True)
M_BARKD = tex_set("Fol_BarkDead", gen_bark(1), force=True)
M_ROCK = tex_set("Env_Rock", gen_rock, force=True)


# ====================================================================== mesh builder with UV + vertex colour
class FB:
    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.verify()
        self.cl = self.bm.loops.layers.color.new("Col")
        self.nrm = {}                                                   # vert -> custom normal (cards)

    def face(self, vs, uvs, cols, mi):
        f = self.bm.faces.new(vs); f.material_index = mi
        for lp, uv, c in zip(f.loops, uvs, cols):
            lp[self.uv].uv = uv; lp[self.cl] = c
        return f

    def card(self, base, up, right, w, h, u0, u1, v0, v1, mi, phase, segs=3, bend=None, flutter=0.0, wbase=0.0,
             normal_up=0.0):
        """two-sided card: front and back are separate faces (own verts/normals), so backface culling can stay on."""
        base, up, right = Vector(base), Vector(up).normalized(), Vector(right).normalized()
        nrm0 = right.cross(up).normalized()
        for side in (1, -1):
            nrm = nrm0 * side
            nv = (nrm * (1 - normal_up) + Vector((0, 0, 1)) * normal_up).normalized()
            rows = []
            for i in range(segs + 1):
                t = i / segs
                p = base + up * (h * t)
                if bend is not None:
                    p = p + Vector(bend) * (t * t)
                a = self.bm.verts.new(p - right * (w / 2)); b_ = self.bm.verts.new(p + right * (w / 2))
                self.nrm[a] = nv; self.nrm[b_] = nv
                rows.append((a, b_, t))
            for i in range(segs):
                a0, b0, t0 = rows[i]; a1, b1, t1 = rows[i + 1]
                va = v0 + (v1 - v0) * t0; vb = v0 + (v1 - v0) * t1
                w0 = min(1.0, wbase + (1 - wbase) * t0 ** 1.5); w1 = min(1.0, wbase + (1 - wbase) * t1 ** 1.5)
                c0 = (w0, phase, flutter, 1.0); c1 = (w1, phase, flutter, 1.0)
                if side == 1:
                    self.face([a0, b0, b1, a1], [(u0, va), (u1, va), (u1, vb), (u0, vb)], [c0, c0, c1, c1], mi)
                else:
                    self.face([a1, b1, b0, a0], [(u0, vb), (u1, vb), (u1, va), (u0, va)], [c1, c1, c0, c0], mi)

    def tube(self, pts, radii, seg, mi, phase, wfun, utile=1.0, vscale=1.0, cap=True):
        n = len(pts)
        rings = []
        ref = Vector((1, 0, 0))
        vacc = 0.0
        for i, (p, r) in enumerate(zip(pts, radii)):
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            if abs(t.dot(ref)) > 0.95:
                ref = Vector((0, 1, 0))
            a = t.cross(ref).normalized(); b = t.cross(a).normalized(); ref = a
            if i:
                vacc += (pts[i] - pts[i - 1]).length
            ring = [self.bm.verts.new(p + (a * math.cos(2 * math.pi * k / seg) + b * math.sin(2 * math.pi * k / seg)) * r)
                    for k in range(seg)]
            rings.append((ring, vacc * vscale, wfun(p)))
        for i in range(n - 1):
            r0, v0, w0 = rings[i]; r1, v1, w1 = rings[i + 1]
            for k in range(seg):
                k1 = (k + 1) % seg
                u0 = k / seg * utile; u1 = (k + 1) / seg * utile
                c0 = (w0, phase, 0.0, 1.0); c1 = (w1, phase, 0.0, 1.0)
                self.face([r0[k], r0[k1], r1[k1], r1[k]], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [c0, c0, c1, c1], mi)
        if cap:
            r, v, w = rings[-1]
            c = (w, phase, 0.0, 1.0)
            self.face(r[::-1] if False else r, [(0.5 + 0.5 * math.cos(2 * math.pi * k / seg), 0.5 + 0.5 * math.sin(2 * math.pi * k / seg))
                                               for k in range(seg)], [c] * seg, mi)

    def finish(self, name, mats):
        bm = self.bm
        ng = [f for f in bm.faces if len(f.verts) > 4]
        if ng:
            bmesh.ops.triangulate(bm, faces=ng)
        bm.normal_update()
        for f in bm.faces:
            f.smooth = True
        nmap = {v.index: n for v, n in ((v, self.nrm.get(v)) for v in bm.verts) if n is not None} if self.nrm else {}
        bm.verts.index_update()
        nmap = {v.index: self.nrm[v] for v in bm.verts if self.nrm.get(v) is not None}
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        for m in mats:
            me.materials.append(m)
        if nmap:
            vn = [tuple(nmap.get(i, v.normal)) for i, v in enumerate(me.vertices)]
            try:
                me.normals_split_custom_set_from_vertices(vn)
            except Exception:
                pass
        o = bpy.data.objects.new(name, me); coll.objects.link(o)
        return o


# ====================================================================== grass
def grass(variant, seed):
    rr = _rnd.Random(seed); fb = FB()
    cfg = {"Short": dict(cards=14, h=(0.28, 0.45), w=(0.3, 0.45), segs=3, half=0, r=0.2),
           "Tall": dict(cards=14, h=(0.65, 1.05), w=(0.35, 0.5), segs=4, half=0, r=0.25),
           "Dry": dict(cards=16, h=(0.4, 0.75), w=(0.35, 0.5), segs=3, half=1, r=0.3)}[variant]
    for k in range(cfg["cards"]):
        yaw = rr.uniform(0, math.pi); off = rr.uniform(0, cfg["r"]); oa = rr.uniform(0, 6.283)
        base = Vector((math.cos(oa) * off, math.sin(oa) * off, -0.02))
        right = Vector((math.cos(yaw), math.sin(yaw), 0))
        out = Vector((math.cos(oa), math.sin(oa), 0))
        lean = rr.uniform(0.05, 0.3)
        up = (Vector((0, 0, 1)) + out * lean).normalized()
        h = rr.uniform(*cfg["h"]); w = rr.uniform(*cfg["w"])
        half = cfg["half"] if variant != "Tall" else (1 if rr.random() < 0.2 else 0)
        uw = 0.5 * rr.uniform(0.35, 0.6); u0 = half * 0.5 + rr.uniform(0, 0.5 - uw)
        fb.card(base, up, right, w, h, u0, u0 + uw, 0.0, min(1.0, 0.55 + h), 0, rr.random(), segs=cfg["segs"],
                bend=out * h * rr.uniform(0.05, 0.2), normal_up=0.75)
    return fb.finish("SM_Fol_Grass_" + variant, [M_GRASS])


# ====================================================================== branches / trees
def branch_poly(p, d, L, r0, r1, rr, nseg, wob, grav):
    pts, rad = [p.copy()], [r0]
    cur = p.copy(); dd = d.normalized()
    for i in range(1, nseg + 1):
        dd = (dd + Vector((rr.uniform(-wob, wob), rr.uniform(-wob, wob), rr.uniform(-wob, wob) + grav))).normalized()
        cur = cur + dd * (L / nseg)
        pts.append(cur.copy()); rad.append(r0 + (r1 - r0) * (i / nseg))
    return pts, rad


def grow(rr, p, d, L, r, depth, maxd, out, P, lvl=0):
    nseg = max(2, int(P["seg_per_m"] * L))
    pts, rad = branch_poly(p, d, L, r, r * P["taper"], rr, nseg, P["wob"], P["grav"] * lvl)
    out.append((pts, rad, lvl))
    if depth >= maxd:
        return
    nch = rr.randint(*P["children"][lvl])
    for k in range(nch):
        t = rr.uniform(P["tmin"], 0.95)
        i = min(len(pts) - 2, int(t * (len(pts) - 1)))
        q = pts[i]; tang = (pts[i + 1] - pts[i]).normalized()
        perp = tang.cross(Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1)))).normalized()
        ang = math.radians(rr.uniform(*P["angle"]))
        nd = (tang * math.cos(ang) + perp * math.sin(ang)); nd.z += P["upbias"]; nd.normalize()
        grow(rr, q, nd, L * rr.uniform(*P["lscale"]), rad[i] * P["rscale"], depth + 1, maxd, out, P, lvl + 1)


TREES = {
    "SM_Fol_Tree_Dead_Snag": dict(seed=31, H=6.5, r=0.24, P=dict(seg_per_m=1.6, taper=0.35, wob=0.14, grav=-0.02,
                                  children=[(4, 6), (2, 3), (0, 2)], tmin=0.35, angle=(30, 65), upbias=0.25,
                                  lscale=(0.3, 0.5), rscale=0.55), depth=2, leaves=0, bark="dead", broken=True),
    "SM_Fol_Tree_Dead_Wide": dict(seed=37, H=4.2, r=0.3, P=dict(seg_per_m=1.8, taper=0.45, wob=0.2, grav=-0.04,
                                  children=[(5, 7), (2, 4), (1, 2)], tmin=0.3, angle=(45, 80), upbias=0.1,
                                  lscale=(0.55, 0.8), rscale=0.55), depth=3, leaves=0, bark="dead", broken=False),
    "SM_Fol_Tree_Living": dict(seed=41, H=5.5, r=0.26, P=dict(seg_per_m=1.6, taper=0.4, wob=0.1, grav=-0.01,
                               children=[(6, 8), (3, 4), (2, 3)], tmin=0.4, angle=(35, 60), upbias=0.35,
                               lscale=(0.4, 0.6), rscale=0.55), depth=3, leaves=1, bark="live", broken=False),
}


def tree(name, cfg, lod):
    rr = _rnd.Random(cfg["seed"]); fb = FB()
    out = []
    grow(rr, Vector((0, 0, -0.1)), Vector((0.05, 0.02, 1)), cfg["H"], cfg["r"], 0, cfg["depth"] - (1 if lod == 2 else 0), out,
         cfg["P"])
    H = cfg["H"] * 1.3
    segs = {0: (10, 7, 5, 4), 1: (7, 5, 4, 3), 2: (5, 4, 3, 3)}[lod]
    mi_b = 0
    for pts, rad, lvl in out:
        if lvl == 0:
            # root flare
            pts = [pts[0] + Vector((0, 0, -0.1))] + pts; rad = [rad[0] * 1.6] + rad
            if cfg["broken"]:
                pts[-1] = pts[-1] + Vector((rr.uniform(-0.2, 0.2), rr.uniform(-0.2, 0.2), -0.4)); rad[-1] = rad[0] * 0.5
        if lod == 2 and lvl >= 2:
            continue
        ph = rr.random()
        fb.tube(pts, [max(0.012, r_) for r_ in rad], segs[min(lvl, 3)], mi_b, ph,
                lambda p, l=lvl: min(1.0, (max(0.0, p.z) / H) ** 2 * (0.4 + 0.3 * l)), utile=float(max(1, round(rad[0] * 6.28 / 0.6))),
                vscale=0.6, cap=True)
    if cfg["leaves"]:
        ends = [(pts, rad, lvl) for pts, rad, lvl in out if lvl >= 2] or out
        keep = {0: 1.0, 1: 0.55, 2: 0.3}[lod]; size = {0: 1.0, 1: 1.25, 2: 1.6}[lod]
        for pts, rad, lvl in ends:
            for p in pts[1:]:
                if rr.random() > keep:
                    continue
                ph = rr.random(); s = rr.uniform(1.0, 1.5) * size
                cell = rr.choice((0, 0, 1))
                u0, v0 = (cell % 2) * 0.5, (cell // 2) * 0.5
                for k in range(2):
                    yaw = rr.uniform(0, math.pi) + k * math.pi / 2
                    right = Vector((math.cos(yaw), math.sin(yaw), 0))
                    up = Vector((rr.uniform(-0.3, 0.3), rr.uniform(-0.3, 0.3), 1)).normalized()
                    fb.card(p - up * s * 0.45, up, right, s, s, u0, u0 + 0.5, v0, v0 + 0.5, 1, ph, segs=1,
                            flutter=1.0, wbase=min(1.0, p.z / H), normal_up=0.5)
    mats = [M_BARK if cfg["bark"] == "live" else M_BARKD, M_LEAF]
    return fb.finish(name + "_tmp%d" % lod, mats)


def bush(name, green, lod):
    rr = _rnd.Random(51 if green else 53); fb = FB()
    stems = 7 if green else 9
    for k in range(stems):
        a = rr.uniform(0, 6.283); d = Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, 1)).normalized()
        pts, rad = branch_poly(Vector((0, 0, -0.05)), d, rr.uniform(0.7, 1.2) * (1.0 if green else 1.15), 0.03, 0.008, rr,
                               3 if lod else 4, 0.2, -0.02)
        fb.tube(pts, rad, 5 if lod == 0 else 4, 0, rr.random(), lambda p: min(1.0, max(0.0, p.z) / 1.2), utile=1.0, cap=False)
    n = (30 if green else 22) if lod == 0 else (18 if green else 12)
    s0 = 1.0 if lod == 0 else 1.25
    for k in range(n):
        a = rr.uniform(0, 6.283); e = rr.uniform(-0.2, 1.0)
        R = 0.65 * (1.0 if green else 0.8)
        c = Vector((math.cos(a) * R * math.cos(e * 0.9), math.sin(a) * R * math.cos(e * 0.9), 0.55 + R * 0.7 * math.sin(e)))
        s = rr.uniform(0.55, 0.85) * s0
        cell = rr.choice((0, 1)) if green else rr.choice((2, 2, 3))
        u0, v0 = (cell % 2) * 0.5, (cell // 2) * 0.5
        yaw = a + math.pi / 2 + rr.uniform(-0.6, 0.6)
        right = Vector((math.cos(yaw), math.sin(yaw), 0))
        up = (Vector((0, 0, 1)) + Vector((math.cos(a), math.sin(a), 0)) * rr.uniform(0.1, 0.5)).normalized()
        fb.card(c - up * s * 0.5, up, right, s, s, u0, u0 + 0.5, v0, v0 + 0.5, 1, rr.random(), segs=1, flutter=1.0,
                wbase=min(1.0, c.z / 1.3), normal_up=0.45)
    return fb.finish(name + "_tmp%d" % lod, [M_BARK if green else M_BARKD, M_LEAF])


# ====================================================================== rocks
def rock(name, size, seed, sub):
    rr = _rnd.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    planes = []
    for k in range(9):
        n_ = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-0.3, 1))).normalized()
        planes.append((n_, rr.uniform(0.62, 0.85)))
    sc = Vector(size)
    for v in bm.verts:
        p = v.co.copy()
        p *= 1 + 0.18 * noise.fractal(p * 1.3 + Vector((seed, 0, 0)), 0.6, 2.0, 4)
        for n_, d in planes:
            k_ = p.dot(n_) - d
            if k_ > 0:
                p -= n_ * k_ * 0.92
        p += Vector((noise.noise(p * 6 + Vector((0, seed, 0))), noise.noise(p * 6 + Vector((seed, 1, 0))),
                     noise.noise(p * 6 + Vector((2, 0, seed))))) * 0.025
        p = Vector((p.x * sc.x, p.y * sc.y, p.z * sc.z))
        if p.z < -0.15 * sc.z:
            p.z = -0.15 * sc.z + (p.z + 0.15 * sc.z) * 0.15
        v.co = p
    o = finish(name + "_tmp0", bm, [M_ROCK], coll, smooth_angle=38, weighted=False, uv_scale=0.5)
    return o


def lod_copy(o, ratio, i):
    c = o.copy(); c.data = o.data.copy(); c.name = o.name.replace("_tmp0", "_tmp%d" % i); coll.objects.link(c)
    m = c.modifiers.new("Dec", 'DECIMATE'); m.ratio = ratio
    return c


report, lod0s = {}, {}
# grass (single LOD)
for v, s in (("Short", 61), ("Tall", 62), ("Dry", 63)):
    o = grass(v, s)
    export_static([o], OUT + "/" + o.name + ".fbx")
    report[o.name] = {"tris": [tris(o)], "fbx": rel(OUT + "/" + o.name + ".fbx")}
    lod0s[o.name] = o
for name, green in (("SM_Fol_Bush_Green", True), ("SM_Fol_Bush_Dry", False)):
    lods = [bush(name, green, l) for l in range(2)]
    fbx = export_lods(name, lods, OUT)
    report[name] = {"tris": [tris(o) for o in lods], "fbx": rel(fbx)}
    lod0s[name] = lods[0]; lods[1].hide_render = True
for name, cfg in TREES.items():
    lods = [tree(name, cfg, l) for l in range(3)]
    fbx = export_lods(name, lods, OUT)
    r0 = cfg["r"]
    colliders_save(name, [((0, 0, 1.5), (r0 * 1.6, r0 * 1.6, 3.0))])
    report[name] = {"tris": [tris(o) for o in lods], "fbx": rel(fbx)}
    lod0s[name] = lods[0]
    for o in lods[1:]:
        o.hide_render = True
for name, size, seed, sub in (("SM_Env_Rock_Small", (0.45, 0.35, 0.3), 71, 4), ("SM_Env_Rock_Medium", (1.1, 0.85, 0.75), 72, 5),
                              ("SM_Env_Rock_Large", (2.6, 1.9, 1.7), 73, 5)):
    o = rock(name, size, seed, sub)
    lods = [o, lod_copy(o, 0.35, 1), lod_copy(o, 0.12, 2)]
    fbx = export_lods(name, lods, OUTR)
    bb = [Vector(c) for c in o.bound_box]
    mn = Vector((min(c.x for c in bb), min(c.y for c in bb), 0)); mx = Vector((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
    colliders_save(name, [(tuple((mn + mx) / 2), tuple((mx - mn) * 0.85))])
    report[name] = {"tris": [tris(x) for x in lods], "fbx": rel(fbx), "dims": [round(x, 2) for x in o.dimensions]}
    lod0s[name] = o
    for x in lods[1:]:
        x.hide_render = True

sheet = lineup(lod0s, LOG_BLENDER + "/env_foliage.png", cols=4, res=(480, 440), yaw=-35, pitch=12, zoom=0.85, coll=coll)
result = {"pieces": report, "lineup": rel(sheet)}
