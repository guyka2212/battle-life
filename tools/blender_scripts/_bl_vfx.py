# md: shared helpers for the VFX art (milestone audio_vfx). Loaded by every vfx_*.py script with
#   exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/_bl_vfx.py", encoding="utf-8").read())
# Images here are numpy float arrays (H, W, C), row 0 = TOP (image order); save_png flips to Blender order.
# All textures are authored procedurally in Blender's Python (numpy) or rendered by Cycles: no external sources.
import bpy, bmesh, math, os, json, random
import numpy as np
from mathutils import Vector, Matrix

PROJECT = r"C:/Users/User/Documents/battle life/battle lifebattle life"
VFX = PROJECT + "/Assets/_BattleLife/Art/VFX"
LOGV = PROJECT + "/log/blender/vfx"
CYAN = (0x5f / 255, 0xd0 / 255, 0xff / 255)      # game cyan #5fd0ff (sRGB)


def ensure(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


def save_png(a, path):
    """a: (H, W, 1|3|4) float 0..1, top-down. Written byte-exact (no colour transform), RGBA PNG."""
    a = np.asarray(a, dtype=np.float32)
    if a.ndim == 2:
        a = a[..., None]
    h, w, c = a.shape
    if c == 1:
        a = np.concatenate([a, a, a, np.ones_like(a)], -1)
    elif c == 3:
        a = np.concatenate([a, np.ones((h, w, 1), np.float32)], -1)
    a = np.clip(a, 0, 1)
    img = bpy.data.images.new("vfx_tmp", w, h, alpha=True)
    img.pixels.foreach_set(np.ascontiguousarray(np.flipud(a)).ravel())
    img.filepath_raw = ensure(path)
    img.file_format = 'PNG'
    img.save()
    bpy.data.images.remove(img)
    return path


def load_png(path):
    im = bpy.data.images.load(path, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return np.flipud(a.reshape(h, w, 4)).copy()


def grid(n, m=None):
    """centred coords: x right, y up, range -1..1"""
    m = m or n
    ys = np.linspace(1, -1, n, dtype=np.float32)
    xs = np.linspace(-1, 1, m, dtype=np.float32)
    x, y = np.meshgrid(xs, ys)
    return x, y


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise2(n, scale=8, seed=0, octaves=4, m=None):
    """value-noise fbm (not tiling) in 0..1, smooth bicubic-ish upsampling."""
    m = m or n
    rng = np.random.default_rng(seed)
    out = np.zeros((n, m), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        s = int(scale * 2 ** o) + 1
        g = rng.random((s + 1, s + 1)).astype(np.float32)
        yi = np.linspace(0, s - 1, n); xi = np.linspace(0, s - 1, m)
        y0 = np.floor(yi).astype(int); x0 = np.floor(xi).astype(int)
        fy = yi - y0; fx = xi - x0
        fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
        top = a + (b - a) * fx[None]; bot = c + (d - c) * fx[None]
        out += amp * (top + (bot - top) * fy[:, None])
        tot += amp
        amp *= 0.5
    return out / tot


def gblur(a, px):
    """separable gaussian blur (edge clamped)."""
    if px <= 0:
        return a
    r = int(px * 3) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / px) ** 2).astype(np.float32)
    k /= k.sum()
    def conv(x, axis):
        pad = [(0, 0)] * x.ndim
        pad[axis] = (r, r)
        xp = np.pad(x, pad, mode='edge')
        out = np.zeros_like(x)
        for i, kv in enumerate(k):
            sl = [slice(None)] * x.ndim
            sl[axis] = slice(i, i + x.shape[axis])
            out += kv * xp[tuple(sl)]
        return out
    return conv(conv(a, 0), 1)


def normal_from_height(h, strength=4.0):
    """OpenGL (+Y up) tangent normal map from a height field (row 0 = top). Returns (H, W, 3) 0..1."""
    gy, gx = np.gradient(h)
    nx = -gx * strength
    ny = gy * strength          # row index grows downward, so +gy (height rising downward) => normal tilts up
    nz = np.ones_like(h)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l * 0.5 + 0.5, ny / l * 0.5 + 0.5, nz / l * 0.5 + 0.5], -1)


def lerp(a, b, t):
    return a + (b - a) * t


def col(rgb, shape):
    return np.broadcast_to(np.array(rgb, np.float32), shape + (3,)).copy()


def resize(a, n, m=None):
    """box/bilinear resize via Blender image scale (keeps it dependency free)."""
    m = m or n
    h, w = a.shape[:2]
    c = a.shape[2] if a.ndim == 3 else 1
    a4 = a if c == 4 else np.concatenate([a.reshape(h, w, c)] + [np.ones((h, w, 1), np.float32)] * (4 - c), -1)
    img = bpy.data.images.new("vfx_rs", w, h, alpha=True, float_buffer=True)
    img.pixels.foreach_set(np.ascontiguousarray(np.flipud(a4)).ravel())
    img.scale(m, n)
    out = np.empty(m * n * 4, np.float32)
    img.pixels.foreach_get(out)
    bpy.data.images.remove(img)
    return np.flipud(out.reshape(n, m, 4)).copy()


# ------------------------------------------------------------------ scene helpers
def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)


def new_coll(name):
    old = bpy.data.collections.get(name)
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)   # visible, not excluded: selectable for export
    return c


def cycles(scene, res, samples=32, transparent=False, gpu=True):
    scene.render.engine = 'CYCLES'
    if gpu:
        try:
            p = bpy.context.preferences.addons['cycles'].preferences
            p.compute_device_type = 'OPTIX'
            p.get_devices()
            for d in p.devices:
                d.use = d.type != 'CPU'
            scene.cycles.device = 'GPU'
        except Exception:
            scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.volume_step_rate = 1.0
    scene.cycles.volume_max_steps = 256
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = transparent
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0.0
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0, 0, 0, 1)
    bg.inputs[1].default_value = 0.0


def export_fbx(objs, path):
    """Y-up / -Z forward (Blender -Y -> Unity +Z), transforms baked. Objects must live in a visible collection."""
    ensure(path)
    vl = bpy.context.view_layer
    vl.update()
    for o in bpy.context.scene.objects:
        if o is not None:
            o.select_set(False)
    for o in objs:
        o.hide_set(False); o.hide_viewport = False; o.hide_select = False
        o.select_set(True)
    vl.objects.active = objs[0]
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={'MESH'},
        apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS',
        axis_forward='-Z', axis_up='Y', bake_space_transform=True,
        mesh_smooth_type='FACE', use_mesh_modifiers=True, add_leaf_bones=False,
        colors_type='NONE', use_tspace=True, bake_anim=False,
        path_mode='STRIP', embed_textures=False)
    for o in objs:
        o.select_set(False)
    return path


def tex_mat(name, img_path=None, emit=None, strength=1.0, metal=0.0, rough=0.5, alpha=False, color=(1, 1, 1)):
    """Preview material: image drives base colour (+ emission when emit). Unity rebuilds its own materials."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if img_path:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(img_path, check_existing=True)
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if emit:
            nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = strength
        if alpha:
            nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    elif emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def mesh_obj(name, bm, mats, coll, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    return o


def tri_count(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)
