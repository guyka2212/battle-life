# md: 8x8 flipbook atlases (2048x2048 RGBA, 256 px frames) rendered with Cycles from procedural volumes
# (4D noise density fields animated per frame) and simulated ballistic particle geometry.
# Usage (headless):  ... _headless.py -- vfx_flipbooks.py <Effect>    Effect in Sparks, DustPuff, SmokeWisp, BloodSpray, Explosion
# Frame order: row-major from the TOP-LEFT (Unity Texture Sheet Animation / VFX Graph flipbook default), 64 frames.
# Additive effects: RGB = colour over black, A = intensity.  Alpha effects: straight RGB + A = opacity.
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/_bl_vfx.py", encoding="utf-8").read())

EFFECT = SCRIPT_ARGS[0] if SCRIPT_ARGS else "DustPuff"
FR = 256
GRID = 2 if "quick" in SCRIPT_ARGS else 8   # quick = 2x2 test atlas
NF = GRID * GRID
TMP = PROJECT + "/log/blender/vfx/_frames"
os.makedirs(TMP, exist_ok=True)
scene = bpy.context.scene
clear_scene()
coll = new_coll("BL_VFX_" + EFFECT)


# ------------------------------------------------------------------ node builder for density fields
class NB:
    def __init__(self, nt):
        self.nt = nt
        self.vals = {}
        self.x = -1200

    def _sock(self, v, node, idx):
        if isinstance(v, (int, float)):
            node.inputs[idx].default_value = v
        else:
            self.nt.links.new(v, node.inputs[idx])

    def val(self, name, d=0.0):
        n = self.nt.nodes.new("ShaderNodeValue"); n.outputs[0].default_value = d; n.label = name
        self.vals[name] = n
        return n.outputs[0]

    def m(self, op, a, b=None, clamp=False):
        n = self.nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        self._sock(a, n, 0)
        if b is not None:
            self._sock(b, n, 1)
        return n.outputs[0]

    def sep(self, v):
        n = self.nt.nodes.new("ShaderNodeSeparateXYZ"); self.nt.links.new(v, n.inputs[0])
        return n.outputs[0], n.outputs[1], n.outputs[2]

    def comb(self, x, y, z):
        n = self.nt.nodes.new("ShaderNodeCombineXYZ")
        for i, s in enumerate((x, y, z)):
            self._sock(s, n, i)
        return n.outputs[0]

    def noise(self, vec, scale, w, detail=6.0, rough=0.55, dist=0.4):
        n = self.nt.nodes.new("ShaderNodeTexNoise"); n.noise_dimensions = '4D'
        self.nt.links.new(vec, n.inputs["Vector"])
        self._sock(w, n, n.inputs.find("W"))
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        n.inputs["Distortion"].default_value = dist
        return n.outputs["Fac"]

    def coord(self):
        n = self.nt.nodes.new("ShaderNodeTexCoord")
        return n.outputs["Object"]

    def ramp(self, f, stops):
        n = self.nt.nodes.new("ShaderNodeValToRGB")
        self._sock(f, n, 0)
        el = n.color_ramp.elements
        while len(el) > 1:
            el.remove(el[-1])
        el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1)
        for p, c in stops[1:]:
            e = el.new(p); e.color = (*c, 1)
        return n.outputs["Color"]


def vol_material(name, build):
    """build(nb) -> dict(density=sock, color=(rgb) or sock, emission=sock|None, emission_color=sock|None)"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    nt.links.new(pv.outputs[0], out.inputs["Volume"])
    nb = NB(nt)
    d = build(nb)
    nt.links.new(d["density"], pv.inputs["Density"])
    c = d.get("color", (0.5, 0.5, 0.5))
    if isinstance(c, tuple):
        pv.inputs["Color"].default_value = (*c, 1)
    else:
        nt.links.new(c, pv.inputs["Color"])
    pv.inputs["Anisotropy"].default_value = d.get("aniso", 0.25)
    if d.get("absorb"):
        pv.inputs["Absorption Color"].default_value = (*d["absorb"], 1)
    if d.get("emission") is not None:
        nt.links.new(d["emission"], pv.inputs["Emission Strength"])
        nt.links.new(d["emission_color"], pv.inputs["Emission Color"])
    return m, nb


def domain(size, center, mat_):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + Vector(center)
    return mesh_obj("Domain", bm, [mat_], coll, smooth=False)    # identity transform: Object coords == world


def blob_density(nb, nscale, sx=1.0, sy=1.0, sz=1.0, rough=0.55, dist=0.5, edge=1.25, cut=0.62):
    """spherical blob of radius R at (0,0,cz) eroded by evolving 4D noise. Animated values: R, cz, T, dens, rise."""
    p = nb.coord()
    R = nb.val("R", 0.3); cz = nb.val("cz", 0.0); T = nb.val("T", 0.0); dens = nb.val("dens", 1.0); rise = nb.val("rise", 0.0)
    x, y, z = nb.sep(p)
    zc = nb.m('SUBTRACT', z, cz)
    q = nb.comb(nb.m('MULTIPLY', x, 1.0 / sx), nb.m('MULTIPLY', y, 1.0 / sy), nb.m('MULTIPLY', zc, 1.0 / sz))
    r = nb.m('DIVIDE', _vlen(nb, q), R)
    f = nb.m('SUBTRACT', 1.0, r, clamp=True)                          # 1 at centre, 0 at radius
    pn = nb.comb(x, y, nb.m('SUBTRACT', z, rise))                    # noise drifts upward with the plume
    n = nb.noise(pn, nscale, T, detail=7.0, rough=rough, dist=dist)
    n = nb.m('SUBTRACT', nb.m('MULTIPLY', n, 1.9), 0.45)            # contrast: defined billows
    d = nb.m('SUBTRACT', nb.m('ADD', n, nb.m('MULTIPLY', f, edge)), cut + 0.0)
    d = nb.m('MAXIMUM', d, 0.0)
    d = nb.m('MULTIPLY', d, nb.m('MULTIPLY', f, 4.0, clamp=True))   # nothing outside the blob radius
    return nb.m('MULTIPLY', nb.m('MULTIPLY', d, d), dens), f, n


def _vlen(nb, v):
    n = nb.nt.nodes.new("ShaderNodeVectorMath"); n.operation = 'LENGTH'
    nb.nt.links.new(v, n.inputs[0])
    return n.outputs["Value"]


# ------------------------------------------------------------------ geometry particles (sparks / droplets / debris)
def emit_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"; at.attribute_type = 'GEOMETRY'
    nt.links.new(at.outputs["Color"], em.inputs["Color"])
    nt.links.new(at.outputs["Alpha"], em.inputs["Strength"])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def streaks_obj(name, segs, radius, mat_):
    """segs: list of (p0, p1, rgb, strength) -> one mesh of 4-sided tubes with a 'Col' attribute."""
    bm = bmesh.new()
    cols = []
    for p0, p1, rgb, s in segs:
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        if d.length < 1e-5:
            d = Vector((0, 0, 1e-4))
        up = Vector((0, 1, 0)) if abs(d.normalized().y) < 0.9 else Vector((1, 0, 0))
        a = d.cross(up).normalized() * radius; b = d.cross(a).normalized() * radius
        ring0 = [bm.verts.new(p0 + a * math.cos(k * math.pi / 2) + b * math.sin(k * math.pi / 2)) for k in range(4)]
        ring1 = [bm.verts.new(p1 + (a * math.cos(k * math.pi / 2) + b * math.sin(k * math.pi / 2)) * 0.6) for k in range(4)]
        for k in range(4):
            bm.faces.new((ring0[k], ring0[(k + 1) % 4], ring1[(k + 1) % 4], ring1[k]))
            cols.append((*rgb, s))
        bm.faces.new(ring0[::-1]); cols.append((*rgb, s))
        bm.faces.new(ring1); cols.append((*rgb, s))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    attr = me.color_attributes.new("Col", 'FLOAT_COLOR', 'FACE')
    for i, c in enumerate(cols):
        attr.data[i].color = c
    me.materials.append(mat_)
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    return o


def remove(o):
    if o is None:
        return
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    if me and me.users == 0:
        bpy.data.meshes.remove(me)


# ------------------------------------------------------------------ camera / light / render
def setup(ortho, cz, samples, sun=4.0, ambient=0.35, sun_rot=(50, 0, -35)):
    cycles(scene, (FR, FR), samples=samples, transparent=True)
    scene.render.image_settings.file_format = 'OPEN_EXR'
    scene.render.image_settings.color_depth = '32'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.6, 0.65, 0.75, 1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = ambient
    cd = bpy.data.cameras.new("Cam"); cd.type = 'ORTHO'; cd.ortho_scale = ortho
    cam = bpy.data.objects.new("Cam", cd); coll.objects.link(cam)
    cam.location = (0, -10, cz); cam.rotation_euler = (math.radians(90), 0, 0)
    scene.camera = cam
    if sun > 0:
        ld = bpy.data.lights.new("Sun", 'SUN'); ld.energy = sun; ld.angle = math.radians(8)
        lo = bpy.data.objects.new("Sun", ld); coll.objects.link(lo)
        lo.rotation_euler = tuple(math.radians(a) for a in sun_rot)


def render_frame(i):
    p = TMP + "/%s_%03d.exr" % (EFFECT, i)
    scene.render.filepath = p
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    os.remove(p)
    return np.flipud(a.reshape(h, w, 4)).copy()     # premultiplied linear, top-down


def lin2srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def finish_additive(fr, gain=1.0):
    rgb = fr[..., :3] * gain
    rgb = 1 - np.exp(-rgb * 1.4)                    # soft clip so hot cores stay white, not banded
    rgb = lin2srgb(rgb)
    a = np.clip(rgb.max(-1), 0, 1)
    return np.concatenate([rgb, a[..., None]], -1)


def finish_alpha(fr, emissive_alpha=0.0):
    P = fr[..., :3]; a = np.clip(fr[..., 3], 0, 1)
    if emissive_alpha > 0:
        a = np.clip(np.maximum(a, (1 - np.exp(-P.max(-1))) * emissive_alpha), 0, 1)
    straight = P / np.maximum(a, 1e-4)[..., None]
    straight = lin2srgb(1 - np.exp(-straight * 1.2) if emissive_alpha > 0 else straight)
    straight = np.where(a[..., None] > 1e-4, straight, 0.0)
    return np.concatenate([straight, a[..., None]], -1)


def edge_fade(fr, px=6):
    """guarantee clean frame borders (no bleeding into neighbours)."""
    n = fr.shape[0]
    r = np.minimum(np.arange(n), np.arange(n)[::-1]).astype(np.float32)
    w = np.clip(r / px, 0, 1)
    m = np.minimum(w[:, None], w[None, :])
    fr = fr.copy()
    fr[..., 3] *= m
    fr[..., :3] *= m[..., None]
    return fr


def atlas(frames):
    a = np.zeros((GRID * FR, GRID * FR, 4), np.float32)
    for i, f in enumerate(frames):
        r, c = divmod(i, GRID)
        a[r * FR:(r + 1) * FR, c * FR:(c + 1) * FR] = f
    return a


ease_out = lambda t: 1 - (1 - t) ** 3
rng = np.random.default_rng({"Sparks": 1, "DustPuff": 2, "SmokeWisp": 3, "BloodSpray": 4, "Explosion": 5}[EFFECT])
FPS = 60.0
frames = []
info = {}

# ================================================================== SPARKS (metal impact) - additive
if EFFECT == "Sparks":
    setup(ortho=1.4, cz=0.45, samples=16, sun=0, ambient=0.0)
    em = emit_mat("M_Spark")
    G = Vector((0, 0, -9.8))
    sparks = []
    for k in range(70):
        ang = rng.normal(0, 0.75)                               # fan around the surface normal (+Z), mostly upward
        sp = rng.uniform(1.4, 4.0)
        yaw = rng.uniform(-0.5, 0.5)
        v = Vector((math.sin(ang) * math.cos(yaw), math.sin(yaw) * 0.4, math.cos(ang))) * sp
        life = rng.uniform(0.18, 0.75)
        t0 = rng.uniform(0, 0.05)
        sparks.append((v, life, t0, rng.uniform(0.7, 1.3)))
    SIM = 0.8                                                      # seconds of simulation spread over the 64 frames
    for i in range(NF):
        t = i / (NF - 1) * SIM
        segs = []
        for v, life, t0, hot in sparks:
            tl = t - t0
            if tl < 0 or tl > life:
                continue
            age = tl / life
            pos = lambda tt: v * tt + 0.5 * G * tt * tt
            p1 = pos(tl); p0 = pos(max(tl - 0.035, 0.0))           # 35 ms motion streak
            if p1.z < -0.02:
                continue
            heat = (1 - age) ** 1.5 * hot
            rgb = (1.0, 0.45 + 0.5 * heat, 0.08 + 0.75 * heat ** 2)
            segs.append((p0, p1, rgb, 1.2 + 5 * heat))
        if i < 5:                                                  # impact flash
            for k in range(8):
                a = k * math.tau / 8 + i
                L = 0.16 * (1 - i / 5)
                segs.append(((0, 0, 0.0), (math.cos(a) * L, 0, abs(math.sin(a)) * L + 0.01), (1, 0.8, 0.5), 14 * (1 - i / 5)))
        o = streaks_obj("Sparks", segs, 0.0022, em) if segs else None
        fr = render_frame(i) if o else np.zeros((FR, FR, 4), np.float32)
        remove(o)
        frames.append(edge_fade(finish_additive(fr)))
    info = dict(blend="additive", loop=False, fps=80, scale_m=1.4, pivot="bottom-centre (impact point at 50%, 18% from bottom)")

# ================================================================== DUST PUFF (concrete / dirt) - alpha
elif EFFECT == "DustPuff":
    setup(ortho=2.0, cz=0.85, samples=64, sun=5.0, ambient=0.22)
    mat_, nb = vol_material("M_Dust", lambda nb: dict(
        density=blob_density(nb, 2.4, sz=1.05, rough=0.6, dist=0.6)[0], color=(0.62, 0.56, 0.48), aniso=0.2))
    domain((2.2, 2.2, 2.2), (0, 0, 0.9), mat_)
    for i in range(NF):
        t = i / (NF - 1)
        nb.vals["R"].outputs[0].default_value = 0.18 + 0.78 * ease_out(min(t * 1.4, 1))
        nb.vals["cz"].outputs[0].default_value = 0.15 + 0.55 * ease_out(t)
        nb.vals["rise"].outputs[0].default_value = 0.35 * t
        nb.vals["T"].outputs[0].default_value = 0.9 * t
        nb.vals["dens"].outputs[0].default_value = 55 * (1 - sstep(0.25, 1.0, t) * 0.97) * (0.6 + 0.4 * min(i / 3, 1))
        frames.append(edge_fade(finish_alpha(render_frame(i))))
    info = dict(blend="alpha", loop=False, fps=30, scale_m=2.0, pivot="bottom-centre (impact at 50%, 10% from bottom)")

# ================================================================== SMOKE WISP - alpha, seamless loop
elif EFFECT == "SmokeWisp":
    setup(ortho=2.4, cz=1.15, samples=64, sun=4.0, ambient=0.3)

    def build(nb):
        p = nb.coord(); T = nb.val("T", 0.0); rise = nb.val("rise", 0.0); dens = nb.val("dens", 1.0)
        x, y, z = nb.sep(p)
        zn = nb.m('MULTIPLY', z, 1 / 2.3)                                         # 0 bottom .. 1 top
        # curling centre line + width growing with height
        sway = nb.m('MULTIPLY', nb.m('SINE', nb.m('ADD', nb.m('MULTIPLY', z, 2.6), nb.m('MULTIPLY', T, 6.2832))), nb.m('MULTIPLY', zn, 0.22))
        wdt = nb.m('ADD', 0.06, nb.m('MULTIPLY', zn, 0.4))
        dx = nb.m('DIVIDE', nb.m('SUBTRACT', x, sway), wdt); dy = nb.m('DIVIDE', y, wdt)
        rr = nb.m('ADD', nb.m('MULTIPLY', dx, dx), nb.m('MULTIPLY', dy, dy))
        core = nb.m('EXPONENT', nb.m('MULTIPLY', rr, -1.0))
        vert = nb.m('MULTIPLY', nb.m('MINIMUM', nb.m('MULTIPLY', zn, 8.0), 1.0), nb.m('SUBTRACT', 1.0, zn, clamp=True))
        pn = nb.comb(x, y, nb.m('SUBTRACT', z, rise))
        n = nb.noise(pn, 2.2, T, detail=6.0, rough=0.55, dist=0.7)
        d = nb.m('MAXIMUM', nb.m('SUBTRACT', nb.m('ADD', nb.m('MULTIPLY', core, 0.9), n), 0.95), 0.0)
        d = nb.m('MULTIPLY', nb.m('MULTIPLY', d, vert), dens)
        return dict(density=d, color=(0.5, 0.52, 0.55), aniso=0.3)
    mat_, nb = vol_material("M_Smoke", build)
    domain((1.6, 1.6, 2.3), (0, 0, 1.15), mat_)
    EXTRA = 16                                                    # cross-fade tail into head for a seamless loop
    raw = []
    for i in range(NF + EXTRA):
        t = i / NF
        nb.vals["T"].outputs[0].default_value = 0.6 * t
        nb.vals["rise"].outputs[0].default_value = 1.2 * t
        nb.vals["dens"].outputs[0].default_value = 20.0
        raw.append(render_frame(i))
    for i in range(NF):
        fr = raw[i]
        if i < EXTRA:
            w = i / EXTRA
            fr = raw[i] * w + raw[i + NF] * (1 - w)
        frames.append(edge_fade(finish_alpha(fr)))
    info = dict(blend="alpha", loop=True, fps=24, scale_m=2.4, pivot="bottom-centre (source at 50%, 4% from bottom)")

# ================================================================== BLOOD SPRAY - alpha
elif EFFECT == "BloodSpray":
    setup(ortho=1.6, cz=0.55, samples=64, sun=4.5, ambient=0.4, sun_rot=(40, 0, -25))
    mat_, nb = vol_material("M_BloodMist", lambda nb: dict(
        density=blob_density(nb, 3.2, sx=1.2, sz=0.9, rough=0.6, dist=0.8, edge=1.1, cut=0.72)[0],
        color=(0.16, 0.008, 0.006), absorb=(0.02, 0.5, 0.5), aniso=0.4))
    domain((1.6, 1.6, 1.6), (0, 0, 0.55), mat_)
    drop = bpy.data.materials.new("M_BloodDrop"); drop.use_nodes = True
    bsdf = drop.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.11, 0.004, 0.004, 1)
    bsdf.inputs["Roughness"].default_value = 0.18
    bsdf.inputs["Subsurface Weight"].default_value = 0.2
    bsdf.inputs["Subsurface Radius"].default_value = (0.4, 0.02, 0.02)
    G = Vector((0, 0, -9.8))
    drops = []
    for k in range(90):
        d = Vector((rng.normal(0, 0.8), rng.normal(0, 0.25), rng.normal(0.7, 0.6))).normalized()
        drops.append((d * rng.uniform(0.8, 3.4), rng.uniform(0.007, 0.026), rng.uniform(0.0, 0.04)))
    for i in range(NF):
        t = i / (NF - 1); ts = t * 0.8                       # 0.8 s of simulation over 64 frames
        nb.vals["R"].outputs[0].default_value = 0.06 + 0.36 * ease_out(min(t * 2.0, 1))
        nb.vals["cz"].outputs[0].default_value = 0.35 + 0.12 * t
        nb.vals["rise"].outputs[0].default_value = -0.1 * t
        nb.vals["T"].outputs[0].default_value = 0.7 * t
        nb.vals["dens"].outputs[0].default_value = 30 * (1 - sstep(0.1, 0.6, t))
        bm = bmesh.new()
        for v, rad, t0 in drops:
            tl = ts - t0
            if tl < 0:
                continue
            p = Vector((0, 0, 0.35)) + v * tl + 0.5 * G * tl * tl
            vel = v + G * tl
            if p.z < -0.3:
                continue
            s = rad * (1 - 0.6 * sstep(0.5, 1.0, t))
            r = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=s)
            stretch = 1 + min(vel.length * 0.5, 2.5)
            q = vel.normalized().to_track_quat('Z', 'Y')
            M = Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, stretch, 1))
            bmesh.ops.transform(bm, matrix=M, verts=r["verts"])
        o = mesh_obj("Drops", bm, [drop], coll)
        frames.append(edge_fade(finish_alpha(render_frame(i))))
        remove(o)
    info = dict(blend="alpha", loop=False, fps=80, scale_m=1.6, pivot="centre-low (hit point at 50%, 30% from bottom)")

# ================================================================== SMALL EXPLOSION + DEBRIS - alpha (premultiplied-friendly), emissive core
elif EFFECT == "Explosion":
    setup(ortho=3.0, cz=1.4, samples=64, sun=3.0, ambient=0.3)

    def build(nb):
        dsock, f, n = blob_density(nb, 1.9, sz=0.95, rough=0.6, dist=0.8, edge=1.3, cut=0.6)
        heat = nb.val("heat", 1.0)
        core = nb.m('ADD', nb.m('MULTIPLY', f, 1.3), nb.m('MULTIPLY', nb.m('SUBTRACT', n, 0.5), 0.8))
        fire = nb.m('MAXIMUM', nb.m('SUBTRACT', core, nb.m('MULTIPLY', nb.m('SUBTRACT', 1.0, heat), 1.2)), 0.0)
        fire = nb.m('MULTIPLY', fire, nb.m('MULTIPLY', heat, 0.6))
        fire = nb.m('MULTIPLY', fire, nb.m('MULTIPLY', f, 3.0, clamp=True))     # no fire outside the blob
        col = nb.ramp(nb.m('MULTIPLY', fire, 2.2, clamp=True),
                      [(0.0, (0.35, 0.03, 0.0)), (0.25, (1.0, 0.22, 0.02)), (0.55, (1.0, 0.55, 0.12)), (0.85, (1.0, 0.85, 0.45)), (1.0, (1.0, 0.97, 0.85))])
        return dict(density=dsock, color=(0.13, 0.12, 0.11), aniso=0.1,
                    emission=nb.m('MULTIPLY', nb.m('POWER', fire, 1.3), 700.0), emission_color=col)
    mat_, nb = vol_material("M_Explosion", build)
    domain((3.0, 3.0, 3.0), (0, 0, 1.4), mat_)
    stone = bpy.data.materials.new("M_Debris"); stone.use_nodes = True
    sb = stone.node_tree.nodes["Principled BSDF"]
    sb.inputs["Base Color"].default_value = (0.05, 0.045, 0.04, 1); sb.inputs["Roughness"].default_value = 0.9
    sb.inputs["Emission Color"].default_value = (1.0, 0.35, 0.05, 1)
    G = Vector((0, 0, -9.8))
    chunks = []
    for k in range(22):
        d = Vector((rng.normal(0, 0.9), rng.normal(0, 0.3), abs(rng.normal(0.9, 0.5)))).normalized()
        chunks.append((d * rng.uniform(4, 9), rng.uniform(0.02, 0.06), Vector(rng.normal(0, 8, 3)), int(rng.integers(0, 999))))
    for i in range(NF):
        t = i / (NF - 1); ts = i / FPS * 1.4
        nb.vals["R"].outputs[0].default_value = 0.25 + 0.85 * ease_out(min(t * 3.0, 1)) + 0.15 * t
        nb.vals["cz"].outputs[0].default_value = 0.5 + 0.85 * ease_out(t)
        nb.vals["rise"].outputs[0].default_value = 0.9 * t
        nb.vals["T"].outputs[0].default_value = 0.9 * t
        nb.vals["heat"].outputs[0].default_value = max(0.0, 1 - t / 0.5) ** 1.2
        nb.vals["dens"].outputs[0].default_value = 26 * (0.3 + 0.7 * sstep(0.05, 0.4, t)) * (1 - sstep(0.45, 1.0, t) * 0.98)
        sb.inputs["Emission Strength"].default_value = 12 * max(0, 1 - t / 0.5)
        bm = bmesh.new()
        for v, s, spin, sd in chunks:
            p = Vector((0, 0, 0.3)) + v * ts + 0.5 * G * ts * ts
            if p.z < -0.5:
                continue
            r = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=s)
            rr = random.Random(sd)
            for vv in r["verts"]:
                vv.co *= rr.uniform(0.6, 1.25)
            M = Matrix.Translation(p) @ (Matrix.Rotation(spin.x * ts, 4, 'X') @ Matrix.Rotation(spin.y * ts, 4, 'Y'))
            bmesh.ops.transform(bm, matrix=M, verts=r["verts"])
        o = mesh_obj("Debris", bm, [stone], coll, smooth=False)
        frames.append(edge_fade(finish_alpha(render_frame(i), emissive_alpha=1.0)))
        remove(o)
    info = dict(blend="alpha (premultiplied ok) + emissive", loop=False, fps=30, scale_m=3.0, pivot="bottom-centre (blast origin at 50%, 10% from bottom)")

out = (VFX + "/Flipbooks/T_VFX_%s_Flipbook8x8.png" % EFFECT) if GRID == 8 else (LOGV + "/_quick_%s.png" % EFFECT)
save_png(atlas(frames), out)
# review previews: atlas over dark and light grey
A = load_png(out)
prev = []
for bgv in (0.08, 0.75):
    bgc = np.full(A.shape[:2] + (3,), bgv, np.float32)
    if info["blend"].startswith("additive"):
        c = np.clip(bgc + A[..., :3], 0, 1)
    else:
        c = bgc * (1 - A[..., 3:4]) + A[..., :3] * A[..., 3:4]
    prev.append(resize(c, 1024)[..., :3])
save_png(np.concatenate(prev, 1), LOGV + "/flipbook_%s_preview.png" % EFFECT)
with open(LOGV + "/flipbook_%s.json" % EFFECT, "w") as fh:
    json.dump(info, fh)
result = {"effect": EFFECT, "out": out, "frames": len(frames), **info}
