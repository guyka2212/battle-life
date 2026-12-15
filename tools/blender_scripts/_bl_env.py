# md: shared helpers for the art_env pieces (load after _bl_common.py and _bl_tex.py).
# - textured HDRP material sets (generated once into Environment/Textures, reused when the files exist)
# - LOD export: SM_X_LOD0/1/2 in one FBX (Unity builds the LODGroup from the _LODn suffix)
# - box colliders written to Environment/EnvColliders.json in Unity model space (Blender (x,y,z) -> Unity (-x, z, -y))
import json

ENV = ART + "/Environment"
ENV_TEX = ENV + "/Textures"
COLL_JSON = ENV + "/EnvColliders.json"


def tex_set(tag, gen, force=False):
    """gen() -> (color, height, metal, smooth, normal_strength); files T_<tag>_BaseColor/MaskMap/Normal.png"""
    import bpy, os
    paths = [ENV_TEX + "/T_%s_%s.png" % (tag, k) for k in ("BaseColor", "MaskMap", "Normal")]
    if force or not all(os.path.exists(p) for p in paths):
        c, h, metal, smooth, ns = gen()
        n = h.shape[0]
        ao = cavity_ao(h, px=max(3, n // 256), k=4.0)
        c = c * (0.75 + 0.25 * ao[..., None])
        mask = np.stack([metal, ao, np.ones_like(h), np.clip(smooth, 0, 1)], -1)
        save(paths[0], np.clip(c, 0, 1)); save(paths[1], mask, data=True); save(paths[2], normal_from_height(h, ns), data=True)
    imgs = []
    for p, data in zip(paths, (False, True, True)):
        im = bpy.data.images.load(p, check_existing=True)
        im.reload()
        im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
        im.alpha_mode = 'CHANNEL_PACKED'
        imgs.append(im)
    return hdrp_mat("M_" + tag, *imgs)


def strip_unused_materials(obj):
    me = obj.data
    used = sorted({p.material_index for p in me.polygons})
    mats = [me.materials[i] for i in used]
    remap = {o: n for n, o in enumerate(used)}
    idx = [remap[p.material_index] for p in me.polygons]
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    for p, i in zip(me.polygons, idx):
        p.material_index = i


def colliders_save(name, boxes):
    """boxes: [(center(x,y,z), size(x,y,z))] in Blender space -> Unity model space."""
    import os
    data = {}
    if os.path.exists(COLL_JSON):
        with open(COLL_JSON, encoding="utf-8") as f:
            data = json.load(f)
    data.setdefault("note", "Box colliders per environment model, in the model's local space after default Unity FBX import "
                            "(metres). Add one BoxCollider per entry with this center/size.")
    data.setdefault("models", {})
    data["models"][name] = [{"center": [round(-c[0], 3), round(c[2], 3), round(-c[1], 3)],
                             "size": [round(s[0], 3), round(s[2], 3), round(s[1], 3)]} for c, s in boxes]
    with open(COLL_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)


def export_lods(name, lods, outdir):
    """lods: [obj0, obj1, obj2] -> renamed NAME_LOD0.. and exported in one FBX."""
    for i, o in enumerate(lods):
        o.name = name + "_LOD%d" % i; o.data.name = o.name
        strip_unused_materials(o)
    return export_static(lods, outdir + "/" + name + ".fbx")


def lineup(objs_by_name, out, cols=4, res=(480, 400), yaw=-35, pitch=18, zoom=0.85, coll=None):
    import os
    tiles = []
    for n, o in objs_by_name.items():
        st = Stage(n, coll or o.users_collection[0], [o])
        tiles.append(st.shoot(LOG_BLENDER + "/_l_%s.png" % n, yaw_deg=yaw, pitch_deg=pitch, res=res, zoom=zoom))
        st.cleanup()
    while len(tiles) % cols:
        tiles.append(tiles[-1])
    sheet = stitch(tiles, out, cols=cols)
    for p in set(tiles):
        os.remove(p)
    return sheet


def chunk(mb, c, size, mi, seed, sub=1):
    """irregular rubble chunk (jittered icosphere)."""
    import random as _r
    rr = _r.Random(seed)
    res = bmesh.ops.create_icosphere(mb.bm, subdivisions=sub, radius=1.0)
    rot = Matrix.Rotation(rr.uniform(0, 6.28), 3, 'Z') @ Matrix.Rotation(rr.uniform(-0.5, 0.5), 3, 'X')
    for v in res["verts"]:
        p = v.co * rr.uniform(0.75, 1.15)
        p = Vector((p.x * size[0], p.y * size[1], max(p.z, -0.6) * size[2]))
        v.co = Vector(c) + rot @ p
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mi
    return res["verts"]
