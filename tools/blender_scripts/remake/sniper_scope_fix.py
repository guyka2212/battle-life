# md remake: wider view through the sniper's scope (qa 2026-12-29, number 11), done in the finished files: LOD0, LOD1, LOD2. args: <folder with SM_Wpn_Sniper*.fbx> <out folder>
#   Why: at 22 degrees the picture was a circle of only tan = .105 (54 % of the screen height) and the cross reached .147, so its posts ran over the tube wall.
#   Now: front of the scope 36 mm shorter and a wider bore (outside radius, rings, turrets unchanged), Socket_ADS 30 mm further forward (the eye sits 30 mm behind the eyepiece): tan .149 = 77 % of the height. The cross moves with the socket and ends at .143, inside the picture.
#   The bore uses one dark, matt spot of the atlas instead of the stretched, sunlit texture. Names, hierarchy, all other sockets, UV layers, slots and textures stay as they are.
import bpy, math, os, json, numpy as np
from mathutils import Matrix, Vector
SRC, OUTD = SCRIPT_ARGS[:2]; assert "Assets" not in OUTD; os.makedirs(OUTD, exist_ok=True); RD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"; exec(open(RD + "_bl_common.py", encoding="utf-8").read()); result = {}
AY, SZ, MOVE = -.0060, .1416, -.030; EYE = AY + MOVE + .13; Y0, KY = -.0520, .088 / .124; POST = .0186; RX = Matrix.Rotation(math.radians(90), 4, 'X')
def ny(y): return y if y > Y0 else Y0 + (y - Y0) * KY
IN0 = [(-.1760, .03152), (-.1712, .0332), (-.1440, .0324), (-.0440, .01904), (.0400, .01904), (.0560, .0132), (.0632, .0132), (.0640, .0140)]      # the old bore
IN1 = [(-.1400, .0351), (-.1366, .0356), (-.1173, .0345), (-.0548, .0222), (-.0270, .0198), (.0560, .0132), (.0632, .0132), (.0640, .0140)]        # the new one, point for point; inside the turrets (.0200) and the rings (.0221)
i_ = lambda y, k: float(np.interp(y, [p[0] for p in IN0], [p[k] for p in (IN0 if k == 1 else IN1)]))
def bore(y): t = float(np.interp(y, [p[0] for p in IN0], range(len(IN0)))); k = min(int(t), len(IN0) - 2); f = t - k; return [IN1[k][j] * (1 - f) + IN1[k + 1][j] * f for j in (0, 1)]
def load(p): im = bpy.data.images.load(p); im.colorspace_settings.name = 'Non-Color'; a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4)[..., :3].max(-1); bpy.data.images.remove(im); return a
T = os.environ.get("BL_TEX", RD + "remake/final") + "/Textures/"; tex = np.max([load(T + f) for f in sorted(os.listdir(T)) if f.startswith("T_Wpn_Sniper_") and f.endswith("BaseColor.png")] + [load(T + f) for f in sorted(os.listdir(T)) if f.startswith("T_Wpn_Sniper_") and f.endswith("Emission.png")], axis=0); SPOT = None
for n in ("SM_Wpn_Sniper", "SM_Wpn_Sniper_LOD1", "SM_Wpn_Sniper_LOD2"):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=SRC + "/" + n + ".fbx"); bpy.context.view_layer.update(); obs = list(bpy.data.objects); w0 = {o.name: o.matrix_world.copy() for o in obs}; r = result[n] = {}; body = bpy.data.objects["SM_Wpn_Sniper"]
    for o in sorted(obs, key=lambda q: q.parent is not None):                                    # back to the axes export_fbx expects: rotation into the mesh
        if o.type == 'MESH':
            nn = [RX.to_3x3() @ c.vector for c in o.data.corner_normals]; o.data.transform(RX); o.data.normals_split_custom_set([v[:] for v in nn])
    for o in sorted(obs, key=lambda q: q.parent is not None): o.matrix_world = w0[o.name] @ RX.inverted(); bpy.context.view_layer.update()
    me = body.data; co = np.array([v.co[:] for v in me.vertices]); rad = np.hypot(co[:, 0], co[:, 2] - SZ); y = co[:, 1]; nn = [c.vector.copy() for c in me.corner_normals]; inn = np.interp(y, [p[0] for p in IN0], [p[1] for p in IN0]); mats = [m.name.split(".")[0] for m in me.materials]
    glass = {i for p in me.polygons if mats[p.material_index] == "Glass" for i in p.vertices}; tube = (rad < (.0415 if n.endswith("LOD2") else .0386)) & (y > -.1766) & (y < .0646) & (co[:, 2] > .100)
    cross = tube & (np.abs(y - AY) < .0004) & (rad < .0196) & (np.minimum(np.abs(co[:, 0]), np.abs(co[:, 2] - SZ)) < .0006); boreV = tube & ~cross & (np.abs(rad - inn) < .0007); g = np.array([i in glass for i in range(len(co))]); tube |= g; boreV &= ~g; outer = tube & ~cross & ~boreV & ~g & (y < Y0); new = co.copy()
    for i in np.nonzero(cross)[0]:
        x, z = co[i, 0], co[i, 2] - SZ; new[i] = (math.copysign(min(abs(x), POST), x), y[i] + MOVE, SZ + math.copysign(min(abs(z), POST), z))
    for i in np.nonzero(boreV)[0]: a, q = bore(y[i]); k = q / rad[i]; new[i] = (co[i, 0] * k, a, SZ + (co[i, 2] - SZ) * k)
    for i in np.nonzero(outer)[0]: new[i, 1] = ny(y[i])
    for i in np.nonzero(g)[0]: k = .0353 / .0328; new[i] = (co[i, 0] * k, ny(y[i]) , SZ + (co[i, 2] - SZ) * k)
    if SPOT is None:                                                                                 # darkest matt spot of the grip slot, over all skins
        best = (9,); H = tex.shape[0]
        for p in me.polygons:
            if mats[p.material_index] == "M_Wpn_Grip" and p.area > 6e-6:
                q = [me.uv_layers["UVMap"].data[l].uv for l in p.loop_indices]; c = (q[0] + q[1] + q[2]) / 3; a, b = int(c.y * H), int(c.x * H); s = tex[a - 5:a + 6, b - 5:b + 6]
                if s.size and s.max() < best[0]: best = (float(s.max()), c.copy())
        SPOT = best; result["bore spot, brightest value of any skin (0..1)"] = round(best[0], 3)
    me.vertices.foreach_set("co", new.ravel()); me.update(); nb = 0; H = tex.shape[0]
    for p in me.polygons:
        vs = list(p.vertices)
        if all(boreV[i] for i in vs):
            nb += 1
            for k, l in enumerate(p.loop_indices): me.uv_layers["UVMap"].data[l].uv = SPOT[1] + Vector(((0, 3, 0)[k % 3], (0, 0, 3)[k % 3])) / H
            for l in p.loop_indices: v = Vector(new[me.loops[l].vertex_index]); d = Vector((-v.x, 0, SZ - v.z)).normalized(); f = p.normal; nn[l] = (d * (f.x ** 2 + f.z ** 2) ** .5 + Vector((0, f.y, 0))).normalized()
        else:
            for l in p.loop_indices:
                if outer[me.loops[l].vertex_index]: v = nn[l]; nn[l] = Vector((v.x, v.y / KY, v.z)).normalized()
    me.normals_split_custom_set([v[:] for v in nn]); s = bpy.data.objects["Socket_ADS"]; m = s.matrix_world.copy(); m.translation.y += MOVE; s.matrix_world = m; bpy.context.view_layer.update()
    r["moved"] = {"cross": int(cross.sum()), "bore": int(boreV.sum()), "outside": int(outer.sum()), "lens": int(g.sum())}; r["bore faces"] = nb
    ob = [body] + [o for o in obs if o is not body]; export_fbx(ob, OUTD + "/" + n + ".fbx")
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=OUTD + "/" + n + ".fbx"); bpy.context.view_layer.update(); q = {o.name: o for o in bpy.data.objects}; assert set(q) == set(w0)
    r["sockets and parts moved (mm)"] = {k: round(max(abs(a - b) for u, v in zip(q[k].matrix_world, w0[k]) for a, b in zip(u, v)) * 1000, 2) for k in q if max(abs(a - b) for u, v in zip(q[k].matrix_world, w0[k]) for a, b in zip(u, v)) > 1e-5}; r["triangles"] = len(q["SM_Wpn_Sniper"].data.polygons); r["slots"] = [m.name for m in q["SM_Wpn_Sniper"].data.materials] == ['M_Wpn_Body', 'M_Wpn_Metal', 'M_Wpn_Grip', 'M_Wpn_Accent', 'M_Wpn_Glow', 'Glass']
    # what the aiming eye sees: rays from the eye, tangent at which the first face stands in the way
    if n == "SM_Wpn_Sniper":
        b = q["SM_Wpn_Sniper"]; Mi = b.matrix_world.inverted(); e = Mi @ Vector((0, EYE, SZ)); free = []
        for a in np.linspace(0, 2 * math.pi, 72, endpoint=False) + .02:
            for t in np.arange(.02, .36, .0005):
                d = Vector((t * math.cos(a), -1, t * math.sin(a))); o_ = e.copy(); hit = False; dd = (Mi.to_3x3() @ d).normalized()
                for _ in range(6):
                    ok, loc, nrm, _i = b.ray_cast(o_, dd)
                    if not ok: break
                    if nrm.dot(dd) < 0: hit = True; break
                    o_ = loc + dd * 1e-5
                if hit and t > .148 - .02 or hit and min(abs(math.cos(a)), abs(math.sin(a))) > .05: free.append(t); break
        r["free circle: tan (least, most), part of the screen height, of a 16:9 width"] = [round(min(free), 4), round(max(free), 4), round(min(free) / math.tan(math.radians(11)), 3), round(min(free) / math.tan(math.radians(11)) * 9 / 16, 3)]; r["cross ends at tan"] = round(POST / .13, 4)
