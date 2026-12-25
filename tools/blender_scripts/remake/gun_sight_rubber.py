# md remake: paints the rear face of a sight riser as matte rubber, in the baked textures only. The meshes, UVs, sockets and names are read, never written.
#   args: <gun folder> <out folder> <guns,...>      writes only the maps that change: MaskMap (shared by all skins) and one BaseColor per skin
# The rubber is the gun's own: smoothness and look are taken from its grip texels, the colour from each skin's grip slot.
import bpy, math, os, json, numpy as np
SRC, OUTD, GUNS = SCRIPT_ARGS[0], SCRIPT_ARGS[1], SCRIPT_ARGS[2].split(","); assert "Assets" not in OUTD; RD = "C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; os.makedirs(OUTD + "/Textures", exist_ok=True); result = {}
exec(open(RD + "_sdf.py", encoding="utf-8").read()); exec(open(RD + "_bake.py", encoding="utf-8").read())
WS = json.load(open(RD + "../../../Assets/_BattleLife/Art/Models/Weapons/WeaponSkins.json"))["skins"]
# zone on the gun, relative to Socket_ADS: half width, rear-front range (+ = towards the eye), height range, smallest rear-facing part of the normal
ZONE = {"LMG": (.0160, (-.020, .048), (-.0680, -.0155), .30), "Shotgun": (.0160, (-.034, .042), (-.0330, -.0140), .30), "AssaultRifle": (.0170, (-.050, .060), (-.0560, -.0170), .30), "Pistol": (.0125, (-.026, .024), (-.0180, -.0085), .30)}
def s2l(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(F)
def load(p): im = bpy.data.images.load(p, check_existing=False); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; a = np.empty(im.size[0] * im.size[1] * 4, F); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4); bpy.data.images.remove(im); return a
for g in GUNS:
    a0 = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=SRC + "/SM_Wpn_%s.fbx" % g); ob = [o for o in bpy.data.objects if o not in a0]; bpy.context.view_layer.update(); ads = np.array(next(o for o in ob if o.name.startswith("Socket_ADS")).matrix_world.translation, F); T, UV, N = [], [], []
    for o in ob:
        if o.type != 'MESH': continue
        me = o.data; me.calc_loop_triangles(); M = np.array(o.matrix_world, F); M3 = np.linalg.inv(M[:3, :3]).T; lt = arr(me, "loop_triangles", "loops", 3, np.int32); mi = arr(me, "loop_triangles", "material_index", 1, np.int32); ok = np.array([not s.material.name.startswith("Glass") for s in o.material_slots])[mi]; vi = arr(me, "loops", "vertex_index", 1, np.int32); co = arr(me, "vertices", "co", 3) @ M[:3, :3].T + M[:3, 3]; uv = np.empty(len(me.loops) * 2, F); me.uv_layers[0].data.foreach_get("uv", uv); n = np.array([c.vector for c in me.corner_normals], F) @ M3.T
        T.append(co[vi][lt[ok]]); UV.append(uv.reshape(-1, 2)[lt[ok]]); N.append(n[lt[ok]])
    T, UV, N = (np.concatenate(x) for x in (T, UV, N)); mk = load(SRC + "/Textures/T_Wpn_%s_MaskMap.png" % g); R = mk.shape[0]; w, (y0, y1), (z0, z1), nmin = ZONE[g]
    q = T - ads; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); near = (np.abs(q[:, :, 0]).min(1) < w) & (q[:, :, 1].max(1) > y0) & (q[:, :, 1].min(1) < y1) & (q[:, :, 2].max(1) > z0) & (q[:, :, 2].min(1) < z1) & (fn[:, 1] > 0)
    tid, bc = raster(UV[near], R); yx = np.nonzero(tid >= 0); t = tid[yx]; b = bc[yx][:, :, None]; P = (q[near][t] * b).sum(1); n = (N[near][t] * b).sum(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); k = (np.abs(P[:, 0]) < w) & (P[:, 1] > y0) & (P[:, 1] < y1) & (P[:, 2] > z0) & (P[:, 2] < z1) & (n[:, 1] > nmin); sel = np.zeros((R, R), bool); sel[yx[0][k], yx[1][k]] = True
    # grow by two texels into the free border, never over another piece's texels
    ta, _ = raster(UV, R); free = ta < 0
    for _ in range(3): sel |= free & (np.roll(sel, 1, 0) | np.roll(sel, -1, 0) | np.roll(sel, 1, 1) | np.roll(sel, -1, 1))
    grip = (mk[..., 2] > .9) & (ta >= 0); gs = float(np.median(mk[..., 3][grip])); m2 = mk.copy(); rs = np.random.RandomState(3).normal(0, 1, (R, R)).astype(F); m2[..., 0][sel] = 0; m2[..., 2][sel] = 1; m2[..., 3][sel] = np.clip(gs + .012 * rs[sel], .05, .35)
    save_png(OUTD + "/Textures/T_Wpn_%s_MaskMap.png" % g, m2[..., :3], m2[..., 3]); ao = mk[..., 1][sel][:, None]; info = {}
    for sk, sl in WS.items():
        p = "/Textures/T_Wpn_%s_%s_BaseColor.png" % (g, sk); c = load(SRC + p); gc = s2l(np.median(c[grip][:, :3], axis=0)); c2 = c.copy(); c2[sel, :3] = l2s(gc * (.72 + .34 * ao) * (1 + .05 * rs[sel][:, None])); save_png(OUTD + p, c2[..., :3], data=False); info[sk] = [round(float(x), 3) for x in gc]
    result[g] = dict(texels=int(sel.sum()), metal_before=round(float(mk[..., 0][sel].mean()), 2), smooth_before=round(float(mk[..., 3][sel].mean()), 2), smooth_after=round(gs, 2), glow_texels=0, rubber=info["Gunmetal"]); [bpy.data.objects.remove(o, do_unlink=True) for o in ob]
