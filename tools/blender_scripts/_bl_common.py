# md: shared helpers for Battle Life build scripts. Not run on its own.
# Every asset script loads it with:
#   exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/_bl_common.py", encoding="utf-8").read())
# Conventions: 1 unit = 1 m, Blender Z-up modelled, exported Y-up / -Z forward (Blender -Y ends up as Unity +Z),
# pivot at the base (environment) or at the grip (weapons), transforms always identity (geometry built in place).
import bpy, bmesh, math, os, json, random
from mathutils import Vector, Matrix

PROJECT = r"C:/Users/User/Documents/battle life/battle lifebattle life"
# BL_LOG_OUT / BL_ART_OUT: build into a staging folder first, copy into Assets when checked (Unity may be in use)
LOG_BLENDER = os.environ.get("BL_LOG_OUT") or PROJECT + "/log/blender"
ART = os.environ.get("BL_ART_OUT") or PROJECT + "/Assets/_BattleLife/Art/Models"


# ---------------------------------------------------------------- collections
def begin(coll_name):
    """Fresh collection for one asset; removes a previous build of the same asset."""
    old = bpy.data.collections.get(coll_name)
    if old:
        for o in list(old.objects):
            data = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if data is not None and data.users == 0:
                if isinstance(data, bpy.types.Mesh):
                    bpy.data.meshes.remove(data)
                elif isinstance(data, bpy.types.Camera):
                    bpy.data.cameras.remove(data)
                elif isinstance(data, bpy.types.Light):
                    bpy.data.lights.remove(data)
                elif isinstance(data, bpy.types.Armature):
                    bpy.data.armatures.remove(data)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new(coll_name)
    bpy.context.scene.collection.children.link(coll)
    return coll


# ---------------------------------------------------------------- materials
def mat(name, color, metal=0.0, rough=0.5, emit=None, strength=0.0, coat=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    if b is None:
        nt.nodes.clear()
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(b.outputs[0], out.inputs[0])
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Coat Weight"].default_value = coat
    except KeyError:
        pass
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    else:
        b.inputs["Emission Strength"].default_value = 0.0
    m.diffuse_color = (*color, 1)
    m.metallic = metal
    m.roughness = rough
    return m


def mat_vcol(name, color, metal=0.0, rough=0.6, attr="Col", mix_color=None):
    """Material that multiplies base colour by a vertex colour attribute (used for grass/rock tint previews)."""
    m = mat(name, color, metal, rough)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    for n in list(nt.nodes):
        if n.bl_idname in ("ShaderNodeVertexColor", "ShaderNodeMix", "ShaderNodeSeparateColor"):
            nt.nodes.remove(n)
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = attr
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vc.outputs["Color"], sep.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (*color, 1)
    mix.inputs["B"].default_value = (*(mix_color or color), 1)
    nt.links.new(sep.outputs[0], mix.inputs["Factor"])   # R channel only
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m


# ---------------------------------------------------------------- mesh building
class MB:
    """Small bmesh builder: boxes, cylinders, extruded side profiles."""

    def __init__(self):
        self.bm = bmesh.new()

    def _tag(self, verts, mi, bevel=0.0, seg=1):
        faces = {f for v in verts for f in v.link_faces}
        for f in faces:
            f.material_index = mi
        if bevel > 0:
            edges = list({e for v in verts for e in v.link_edges})
            bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=seg, profile=0.5,
                            affect='EDGES', clamp_overlap=True)
        return verts

    def box(self, c, s, mi=0, bevel=0.0, seg=1, rot=None):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        verts = r["verts"]
        R = rot.to_matrix() if rot is not None else None
        for v in verts:
            p = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
            if R is not None:
                p = R @ p
            v.co = p + Vector(c)
        return self._tag(verts, mi, bevel, seg)

    def cyl(self, c, r, depth, axis='Z', mi=0, seg=16, r2=None, bevel=0.0, bseg=1, rot=None):
        m = Matrix.Identity(4)
        if axis == 'X':
            m = Matrix.Rotation(math.radians(90), 4, 'Y')
        elif axis == 'Y':
            m = Matrix.Rotation(math.radians(90), 4, 'X')
        if rot is not None:
            m = rot.to_matrix().to_4x4() @ m
        m = Matrix.Translation(Vector(c)) @ m
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=seg,
                                    radius1=r, radius2=(r if r2 is None else r2), depth=depth, matrix=m)
        return self._tag(res["verts"], mi, bevel, bseg)

    def profile(self, pts, y0, y1, mi=0, bevel=0.0, seg=1, plane='XZ'):
        """Extrude a closed 2D outline. plane 'XZ': pts are (x,z), extruded y0..y1 along Y.
        plane 'YZ': pts are (y,z), extruded x0..x1 along X (y0,y1 used as x range)."""
        def P(a, b, d):
            return Vector((a, d, b)) if plane == 'XZ' else Vector((d, a, b))
        front = [self.bm.verts.new(P(a, b, y0)) for a, b in pts]
        back = [self.bm.verts.new(P(a, b, y1)) for a, b in pts]
        n = len(pts)
        faces = [self.bm.faces.new(front[::-1]), self.bm.faces.new(back)]
        for i in range(n):
            j = (i + 1) % n
            faces.append(self.bm.faces.new((front[i], front[j], back[j], back[i])))
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        return self._tag(front + back, mi, bevel, seg)

    def cone_blades(self, base, tip, width, mi=0, bend=None, segs=4):
        """Grass blade: a tapered strip of quads from base to tip (two-sided via material)."""
        base, tip = Vector(base), Vector(tip)
        d = tip - base
        side = d.cross(Vector((0, 0, 1)))
        if side.length < 1e-6:
            side = Vector((1, 0, 0))
        side = Vector((-d.y, d.x, 0)).normalized() if Vector((d.x, d.y, 0)).length > 1e-4 else side.normalized()
        rows = []
        for i in range(segs + 1):
            t = i / segs
            p = base + d * t
            if bend is not None:
                p = p + Vector(bend) * (t * t)
            w = width * (1 - t) * 0.5 + 0.002
            if i == segs:
                rows.append([self.bm.verts.new(p)])
            else:
                rows.append([self.bm.verts.new(p - side * w), self.bm.verts.new(p + side * w)])
        faces = []
        for i in range(segs):
            a, b = rows[i], rows[i + 1]
            if len(b) == 1:
                faces.append(self.bm.faces.new((a[0], a[1], b[0])))
            else:
                faces.append(self.bm.faces.new((a[0], a[1], b[1], b[0])))
        for f in faces:
            f.material_index = mi
        return [v for r in rows for v in r]


def box_uv(bm, scale=1.0):
    """World-scale box projection UVs (1 UV unit = 1 m / scale) so tiling detail maps work in Unity."""
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            co = l.vert.co
            if ax == 0:
                u, v = co.y * (1 if n.x > 0 else -1), co.z
            elif ax == 1:
                u, v = co.x * (-1 if n.y > 0 else 1), co.z
            else:
                u, v = co.x, co.y * (1 if n.z > 0 else -1)
            l[uv].uv = (u * scale, v * scale)


def finish(name, mb, mats, coll, smooth_angle=50.0, weighted=True, uv_scale=1.0, merge=0.0, keep_uv=False):
    """bmesh -> object. Hard-surface shading: smooth + sharp edges above smooth_angle + Weighted Normal."""
    bm = mb.bm if isinstance(mb, MB) else mb
    if merge > 0:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=merge)
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons, quad_method='BEAUTY', ngon_method='EAR_CLIP')
    bm.normal_update()
    if not keep_uv:
        box_uv(bm, uv_scale)
    lim = math.radians(smooth_angle)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0.0) < lim
        else:
            e.smooth = False
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    obj = bpy.data.objects.new(name, me)
    coll.objects.link(obj)
    if weighted:
        mod = obj.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
        mod.mode = 'FACE_AREA'
        mod.keep_sharp = True
        mod.weight = 50
    return obj


def tris(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    n = sum(len(p.vertices) - 2 for p in me.polygons)
    ev.to_mesh_clear()
    return n


def bbox_world(objs):
    lo = Vector((1e9, 1e9, 1e9)); hi = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector((min(lo[i], w[i]) for i in range(3)))
            hi = Vector((max(hi[i], w[i]) for i in range(3)))
    return lo, hi


# ---------------------------------------------------------------- preview rendering
def _setup_render(scene, res):
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = 48
    try:
        scene.eevee.use_raytracing = True
        scene.eevee.use_shadows = True
    except AttributeError:
        pass
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = -1.3
    try:
        scene.view_settings.look = 'AgX - Punchy'
    except TypeError:
        pass
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    w = scene.world
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get("Background")
    if bg:
        for l in list(bg.inputs[0].links):
            nt.links.remove(l)
        bg.inputs[0].default_value = (0.045, 0.06, 0.085, 1)
        bg.inputs[1].default_value = 0.5


class Stage:
    """Temporary lights/camera/ground in the asset collection; hides all other objects while rendering."""

    def __init__(self, name, coll, targets, ground=True, ground_mat=None, floor_z=None):
        self.name, self.coll, self.targets = name, coll, targets
        bpy.context.view_layer.update()
        self.lo, self.hi = bbox_world(targets)
        self.center = (self.lo + self.hi) / 2
        self.radius = max((self.hi - self.lo).length / 2, 0.05)
        self.helpers = []
        self.rig = []
        R = self.radius
        fz = self.lo.z if floor_z is None else floor_z
        def light(kind, energy, loc, size=1.0, color=(1, 1, 1)):
            ld = bpy.data.lights.new(name + "_L" + str(len(self.helpers)), kind)
            ld.energy = energy
            ld.color = color
            if kind == 'AREA':
                ld.size = size
            lo = bpy.data.objects.new(ld.name, ld)
            lo.location = loc
            self.rig.append((lo, Vector(loc) - self.center))
            d = self.center - Vector(loc)
            lo.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
            coll.objects.link(lo)
            self.helpers.append(lo)
        s = R * R
        c = self.center
        light('AREA', 320 * s, c + Vector((-2.2, -2.6, 2.4)) * R, size=2.2 * R, color=(1.0, 0.96, 0.9))   # key
        light('AREA', 120 * s, c + Vector((2.8, -1.2, 1.0)) * R, size=2.5 * R, color=(0.75, 0.85, 1.0))   # fill
        light('AREA', 450 * s, c + Vector((0.8, 3.0, 2.2)) * R, size=1.5 * R, color=(0.55, 0.75, 1.0))   # rim
        sd = bpy.data.lights.new(name + "_Sun", 'SUN'); sd.energy = 1.2; sd.angle = math.radians(3)
        so = bpy.data.objects.new(sd.name, sd); so.rotation_euler = (math.radians(48), 0, math.radians(-35))
        coll.objects.link(so); self.helpers.append(so)
        if ground:
            gm = bpy.data.meshes.new(name + "_Ground")
            gbm = bmesh.new()
            bmesh.ops.create_grid(gbm, x_segments=1, y_segments=1, size=R * 12)
            for v in gbm.verts:
                v.co.x += c.x; v.co.y += c.y; v.co.z = fz - 0.0005
            gbm.to_mesh(gm); gbm.free()
            gm.materials.append(ground_mat or mat("M_Preview_Ground", (0.11, 0.12, 0.135), 0.0, 0.75))
            go = bpy.data.objects.new(gm.name, gm)
            coll.objects.link(go); self.helpers.append(go)
        cd = bpy.data.cameras.new(name + "_Cam")
        cd.lens = 50
        cd.clip_start = max(0.01, R * 0.02); cd.clip_end = R * 100
        self.cam = bpy.data.objects.new(cd.name, cd)
        coll.objects.link(self.cam); self.helpers.append(self.cam)

    def shoot(self, path, yaw_deg=-35, pitch_deg=18, dist=None, res=(1280, 720), target=None, lens=50, zoom=1.0):
        scene = bpy.context.scene
        _setup_render(scene, res)
        self.cam.data.lens = lens
        R = self.radius
        aspect = res[0] / res[1]
        vfov = 2 * math.atan((18 / aspect) / lens) if aspect >= 1 else 2 * math.atan(18 / lens)
        d = dist or (R / math.sin(vfov / 2)) * 1.02 * zoom
        t = Vector(target) if target is not None else self.center
        yaw, pitch = math.radians(yaw_deg), math.radians(pitch_deg)
        off = Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch))) * d
        # lights follow the camera around (rig was authored for yaw -35)
        rz = Matrix.Rotation(yaw - math.radians(-35), 3, 'Z')
        for lo, base in self.rig:
            lo.location = self.center + rz @ base
            lo.rotation_euler = (self.center - lo.location).to_track_quat('-Z', 'Y').to_euler()
        self.cam.location = t + off
        self.cam.rotation_euler = (t - self.cam.location).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.view_layer.update()
        keep = set(self.targets) | set(self.helpers)
        hidden = []
        for o in scene.objects:
            if o not in keep and not o.hide_render:
                o.hide_render = True
                hidden.append(o)
        prev = scene.camera
        scene.camera = self.cam
        os.makedirs(os.path.dirname(path), exist_ok=True)
        scene.render.filepath = path
        try:
            bpy.ops.render.render(write_still=True)
        finally:
            scene.camera = prev
            for o in hidden:
                o.hide_render = False
        return path

    def turntable(self, path, views=(-35, 55, 145, 235), pitch=15, res=(640, 360), **kw):
        bpy.context.view_layer.update()
        """Four angles stitched into one 2x2 sheet."""
        tmp = []
        for i, y in enumerate(views):
            p = path[:-4] + "_tt%d.png" % i
            self.shoot(p, yaw_deg=y, pitch_deg=pitch, res=res, **kw)
            tmp.append(p)
        stitch(tmp, path, cols=2)
        for p in tmp:
            try:
                os.remove(p)
            except OSError:
                pass
        return path

    def cleanup(self):
        for o in self.helpers:
            data = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if data is not None and data.users == 0:
                if isinstance(data, bpy.types.Mesh): bpy.data.meshes.remove(data)
                elif isinstance(data, bpy.types.Camera): bpy.data.cameras.remove(data)
                elif isinstance(data, bpy.types.Light): bpy.data.lights.remove(data)
        self.helpers = []


def stitch(paths, out, cols=2):
    import numpy as np
    imgs = []
    for p in paths:
        im = bpy.data.images.load(p, check_existing=False)
        w, h = im.size
        a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
        imgs.append(a)
        bpy.data.images.remove(im)
    h, w = imgs[0].shape[:2]
    rows = (len(imgs) + cols - 1) // cols
    sheet = np.zeros((rows * h, cols * w, 4), dtype=np.float32); sheet[..., 3] = 1
    for i, a in enumerate(imgs):
        r, c = divmod(i, cols)
        r = rows - 1 - r  # Blender pixel rows start at the bottom
        sheet[r * h:(r + 1) * h, c * w:(c + 1) * w] = a
    img = bpy.data.images.new("bl_sheet", cols * w, rows * h, alpha=True)
    img.pixels[:] = sheet.ravel()
    img.filepath_raw = out
    img.file_format = 'PNG'
    img.save()
    bpy.data.images.remove(img)
    return out


# ---------------------------------------------------------------- export
def export_fbx(objs, path, vcol=False, armature=False, anim=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    vl = bpy.context.view_layer
    for o in vl.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    vl.objects.active = objs[0]
    types = {'MESH', 'EMPTY'} | ({'ARMATURE'} if armature else set())
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types=types,
        apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS',
        axis_forward='-Z', axis_up='Y', bake_space_transform=not armature,
        mesh_smooth_type='OFF', use_mesh_modifiers=True, add_leaf_bones=False,
        colors_type=('LINEAR' if vcol else 'NONE'), use_tspace=True,
        bake_anim=anim, primary_bone_axis='Y', secondary_bone_axis='X',
        armature_nodetype='NULL', path_mode='COPY', embed_textures=False)
    for o in objs:
        o.select_set(False)
    return path


def rel(p):
    return p.replace(PROJECT + "/", "")
