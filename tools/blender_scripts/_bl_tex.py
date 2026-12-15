# md: procedural texture helpers (numpy). Everything periodic (FFT noise, wrapped stamps) so tiling textures are seamless.
# Images are float arrays (H, W, C) with row 0 = bottom (Blender pixel order) = UV v 0.
# HDRP MaskMap: R metallic, G AO, B detail mask, A smoothness. Normal maps are OpenGL style (+Y up), as Unity expects.
import numpy as np


def _freq(n):
    f = np.fft.fftfreq(n) * n
    fx, fy = np.meshgrid(f, f)
    return fx, fy


def fbm(n, beta=2.0, seed=0, lo=1.0, hi=None, aniso=(1.0, 1.0)):
    """seamless 1/f^beta noise in [-1, 1]; lo/hi = frequency band in cycles per tile; aniso stretches features."""
    rng = np.random.default_rng(seed)
    w = rng.standard_normal((n, n))
    fx, fy = _freq(n)
    r = np.sqrt((fx * aniso[0]) ** 2 + (fy * aniso[1]) ** 2)
    filt = np.where(r >= lo, 1.0 / np.maximum(r, 1e-6) ** (beta / 2), 0.0)
    if hi is not None:
        filt *= np.exp(-(r / hi) ** 2)
    out = np.real(np.fft.ifft2(np.fft.fft2(w) * filt))
    out -= out.mean()
    return out / (np.abs(out).max() + 1e-9)


def blur(a, px):
    n = a.shape[0]
    fx, fy = _freq(n)
    g = np.exp(-2 * (np.pi * px / n) ** 2 * (fx ** 2 + fy ** 2))
    if a.ndim == 2:
        return np.real(np.fft.ifft2(np.fft.fft2(a) * g))
    return np.stack([np.real(np.fft.ifft2(np.fft.fft2(a[..., c]) * g)) for c in range(a.shape[2])], -1)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cracks(n, seed, freq=6.0, width=0.035, density=0.35, detail=True):
    """network of thin cracks (0..1), from ridged band-passed noise, masked to make them sparse."""
    r = 1 - np.abs(fbm(n, 2.2, seed, lo=freq * 0.6, hi=freq * 2.5))
    line = sstep(1 - width, 1 - width * 0.25, r)
    det = 1 - np.abs(fbm(n, 1.6, seed + 1, lo=freq * 2, hi=freq * 8))
    if detail:
        line = np.maximum(line, 0.6 * sstep(1 - width * 0.6, 1 - width * 0.15, det) * sstep(0.2, 0.6, line + blur(line, 6) * 4))
    mask = sstep(density - 0.15, density + 0.15, fbm(n, 2.5, seed + 2, lo=1, hi=8) * 0.5 + 0.5)
    return np.clip(line * mask, 0, 1)


def stamps(n, count, rmin, rmax, seed, squash=(0.6, 1.0)):
    """wrapped elliptical domes: returns height (0..1) and an id map (stone index + 1, 0 = none)."""
    rng = np.random.default_rng(seed)
    h = np.zeros((n, n)); ids = np.zeros((n, n), dtype=np.int32)
    for i in range(count):
        cx, cy = rng.uniform(0, n, 2)
        r = rng.uniform(rmin, rmax); a = rng.uniform(0, np.pi)
        sq = rng.uniform(*squash)
        R = int(r) + 2
        xs = (np.arange(int(cx) - R, int(cx) + R + 1)) % n
        ys = (np.arange(int(cy) - R, int(cy) + R + 1)) % n
        dx = (np.arange(int(cx) - R, int(cx) + R + 1) - cx)[None, :]
        dy = (np.arange(int(cy) - R, int(cy) + R + 1) - cy)[:, None]
        u = dx * np.cos(a) + dy * np.sin(a); v = (-dx * np.sin(a) + dy * np.cos(a)) / sq
        d = np.sqrt(u * u + v * v) / r
        dome = np.sqrt(np.clip(1 - d * d, 0, 1)) * r / rmax
        sub = h[np.ix_(ys, xs)]
        upd = dome > sub
        sub = np.where(upd, dome, sub); h[np.ix_(ys, xs)] = sub
        sid = ids[np.ix_(ys, xs)]; ids[np.ix_(ys, xs)] = np.where(upd & (dome > 0), i + 1, sid)
    return h, ids


def normal_from_height(h, strength, wrap=True):
    """h in metres-ish units scaled by strength (texels); returns (n, n, 3) in 0..1."""
    if wrap:
        dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
        dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    else:
        dy, dx = np.gradient(h)
    nx, ny, nz = -dx * strength, -dy * strength, np.ones_like(h)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l, ny / l, nz / l], -1) * 0.5 + 0.5


def cavity_ao(h, px=6, k=6.0):
    return np.clip(1 - np.maximum(blur(h, px) - h, 0) * k, 0.25, 1)


def mix(a, b, t):
    t = t[..., None] if np.ndim(t) == 2 else t
    return a * (1 - t) + b * t


def col(c, n):
    return np.ones((n, n, 3)) * np.array(c)[None, None, :]


def save(path, arr, data=False):
    """arr (H, W, 3|4) floats 0..1. sRGB images are written as-is (values authored in sRGB)."""
    import bpy, os
    os.makedirs(os.path.dirname(path), exist_ok=True)
    hgt, wid = arr.shape[:2]
    if arr.shape[2] == 3:
        arr = np.concatenate([arr, np.ones((hgt, wid, 1))], -1)
    name = os.path.basename(path)
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    im = bpy.data.images.new(name, wid, hgt, alpha=True, float_buffer=False)
    im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    im.alpha_mode = 'CHANNEL_PACKED'
    im.pixels.foreach_set(np.clip(arr, 0, 1).astype(np.float32).ravel())
    im.filepath_raw = path; im.file_format = 'PNG'
    im.save()
    return im


def hdrp_mat(name, base_img, mask_img, normal_img, normal_strength=1.0, emis_img=None, emis_strength=0.0, alpha_clip=False):
    """preview + FBX material: BaseColor (+alpha), Normal; MaskMap R->metal, A->smoothness for the Blender preview."""
    import bpy
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])
    tb = nt.nodes.new("ShaderNodeTexImage"); tb.image = base_img
    nt.links.new(tb.outputs["Color"], b.inputs["Base Color"])
    if alpha_clip:
        nt.links.new(tb.outputs["Alpha"], b.inputs["Alpha"])
        try:
            m.surface_render_method = 'DITHERED'
        except Exception:
            pass
    tm = nt.nodes.new("ShaderNodeTexImage"); tm.image = mask_img
    sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(tm.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], b.inputs["Metallic"])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(tm.outputs["Alpha"], inv.inputs[1]); nt.links.new(inv.outputs[0], b.inputs["Roughness"])
    tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = normal_img
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = normal_strength
    nt.links.new(tn.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    if emis_img is not None:
        te = nt.nodes.new("ShaderNodeTexImage"); te.image = emis_img
        nt.links.new(te.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emis_strength
    return m


def export_static(objs, path):
    """static-mesh FBX like export_fbx, but textures referenced relatively (they already live in the project)."""
    import bpy, os
    os.makedirs(os.path.dirname(path), exist_ok=True)
    vl = bpy.context.view_layer
    for o in vl.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    vl.objects.active = objs[0]
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={'MESH', 'EMPTY'},
        apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS',
        axis_forward='-Z', axis_up='Y', bake_space_transform=True,
        mesh_smooth_type='OFF', use_mesh_modifiers=True, add_leaf_bones=False,
        colors_type='LINEAR', use_tspace=True, bake_anim=False, path_mode='RELATIVE', embed_textures=False)
    for o in objs:
        o.select_set(False)
    return path
