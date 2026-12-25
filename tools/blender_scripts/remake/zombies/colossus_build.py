# md: SK_Zombie_Colossus, final model, textures, rig (staging only, never Assets).
#   args: <work folder> <out folder> <stage: low | bake | rig> [texture size]
#   low = fields -> game mesh + UVs (work/low.blend), bake = 4 maps from the same fields, rig = skeleton, weights, SK_Zombie_Colossus.blend + .fbx (LOD0)
import bpy, bmesh, math, os, time, json
from mathutils import Vector, Matrix
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "colossus_parts.py", "colossus_rig.py"): exec(open(D + f_, encoding="utf-8").read())
WORK, OUTD, STAGE = SCRIPT_ARGS[:3]; assert "Assets" not in OUTD; RES = int(SCRIPT_ARGS[3]) if len(SCRIPT_ARGS) > 3 else 4096; NAME = "SK_Zombie_Colossus"; TEXD = OUTD + "/Textures"; os.makedirs(TEXD, exist_ok=True); os.makedirs(WORK, exist_ok=True); result = {}; T0 = time.time(); LOW = WORK + "/low.blend"
DENS = {"Mask": 1.7, "Jaw": 1.4, "Hand_L": 1.25, "Hand_R": 1.25, "Hair": .5, "HindLeg_L": .85, "HindLeg_R": .85, "Foot_L": .8, "Foot_R": .8, "Reach_1": 1.1, "Reach_2": 1.1, "Reach_3": 1.1, "Reach_4": 1.1, "Worm_1": 1.5, "Worm_2": 1.5, "Worm_3": 1.5, "Worm_4": 1.5, "Worm_5": 1.5, "JawStrings": .6, "Body": .95, "FrontArm_L": 1.15, "FrontArm_R": 1.15, "ArmWire": .7}
CELLS = {}; FIRST = {}
def strip_obj(name, items, coll):
    """swept tubes with a plain grid UV each (seam along one side); same cell = same place in the texture"""
    vs, tr, uv = [], [], []; cell = {}
    for pts, rad, sides, flat, fd, cid in items:
        p = np.asarray(pts, float); rad = np.asarray(rad, float); b = len(vs); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; s = np.asarray(fd, float); m = len(p); ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; cu, cv_ = cell.setdefault(cid, (2 * math.pi * rad.max() * (1 + flat) / 2, ln[-1])); off = cid * 3.
        for i in range(m):
            s = s - T[i] * s.dot(T[i]); s /= np.linalg.norm(s); w = np.cross(T[i], s)
            for j in range(sides): a = 2 * math.pi * j / sides; vs.append(p[i] + s * math.cos(a) * rad[i] + w * math.sin(a) * rad[i] * flat)
        U = lambda i, j: (off + cu * j / sides, cv_ * ln[i] / ln[-1])
        for i in range(m - 1):
            for j in range(sides): q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; k = [b + x * sides + y % sides for x, y in q]; tr += [(k[0], k[1], k[2]), (k[0], k[2], k[3])]; uv += [U(*q[0]), U(*q[1]), U(*q[2]), U(*q[0]), U(*q[2]), U(*q[3])]
        K_ = lambda j, o=0: (off + o * .1 + .5 + cu * .12 * math.cos(2 * math.pi * j / sides), 50 + cu * .12 * math.sin(2 * math.pi * j / sides))          # end caps get their own small patch (a point would leave them without a tangent = black)
        for j in range(1, sides - 1): tr += [(b, b + j + 1, b + j)]; uv += [K_(0), K_(j + 1), K_(j)]; e = b + (m - 1) * sides; tr += [(e, e + j, e + j + 1)]; uv += [K_(0, 9), K_(j, 9), K_(j + 1, 9)]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in vs], [], tr); l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.array(uv, F).ravel()); me.polygons.foreach_set("use_smooth", np.ones(len(tr), bool)); me.update(); o = bpy.data.objects.new(name, me); coll.objects.link(o); CELLS[name] = [(it[5], 3 * (2 * it[2] * (len(it[0]) - 1) + 2 * (it[2] - 2))) for it in items]; return o
def worm_items(i):
    u = np.linspace(0, 1, WRING); p = WB[i] + np.outer(u * WL[i], WD[i]); r = wrad(i, u) * (1 + .11 * np.cos(np.arange(WRING) * math.pi)); r[-1] *= .9; w = nrm(np.cross(WD[i], (0, 0, 1))); s = np.cross(w, WD[i]); it = [(p, r, 9, 1, w, 0)]; e = p[-1]; R = float(wrad(i, 1.))
    for j in range(3): a = 2.094 * j + .5; o = w * math.cos(a) + s * math.sin(a); it.append((bez([e + o * R * .55 - WD[i] * R * .3, e + o * R * 1.35 + WD[i] * R * 1.3, e + o * R * 1.10 + WD[i] * R * 2.7], 6), R * np.array([.62, .66, .55, .38, .2, .03]), 5, .5, np.cross(WD[i], o), 1))
    return it
def wormc(i):
    def f(P, N):
        q = P - V(*WB[i]); t = q @ WD[i]; u = t / WL[i]; r = np.linalg.norm(q - np.outer(t, WD[i]).astype(F), axis=1); R = float(wrad(i, 1.)); th = np.arctan2(q[:, 2], q[:, 0]); c = mixc(tl(WORM, P), RAWD, .12 + .75 * np.clip(u, 0, 1) ** 2 + .5 * noise(np.stack([th * 2, u * 26, u * 0], 1).astype(F), 1.)); c = mixc(c, DIRT, .45 * sstep(.35, .0, u) + .35 * sstep(.2, .9, np.cos(u * (WRING - 1) * math.pi) * -1)); c = mixc(c, RAWD, .55 * sstep(.10, 0, np.abs(noise(np.stack([th * 1.4, u * 14, u * 0], 1).astype(F), 1., 4))))
        tip = np.linalg.norm(q - (WD[i] * (WL[i] + R * .35)).astype(F), axis=1); g = sstep(R * 1.7, R * .5, tip) * (u > .985); return mixc(c, AMB * V(1, .62, .4), g), g * .9
    return f
def wormm(P): return .0025 * fbm(P, 45, 3, 2)
ALLN = list(PARTS) + list(STRIPS) + ["Worm_%d" % (i + 1) for i in range(5)]
if STAGE == "low":
    coll = bpy.data.collections.new("pieces"); bpy.context.scene.collection.children.link(coll); objs = []
    for n, p in PARTS.items():
        v, q = mesh(p["f"], p["lo"], p["hi"], p["h"]); cull = (lambda c, nn: body0(c.astype(F)) < -.06) if n in ("Spine", "Sign") or n.startswith("Reach") else (lambda c, nn: body0(c.astype(F)) < -.10) if n[:5] in ("Front", "HindL") else None; objs.append(low_part(n, v, q, p["tris"], False, coll, cull)); print("PART", n, len(q) * 2, "->", len(objs[-1].data.polygons), flush=True)
    seg_ = [strip_obj(n, s["items"], coll) for n, s in STRIPS.items()] + [strip_obj("Worm_%d" % (i + 1), worm_items(i), coll) for i in range(5)]
    def dens(o): # texel density
        me = o.data; uv = np.empty(len(me.loops) * 2, F); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 3, 2); co = arr(me, "vertices", "co", 3)[arr(me, "loops", "vertex_index", 1, np.int32)].reshape(-1, 3, 3); A3 = np.linalg.norm(np.cross(co[:, 1] - co[:, 0], co[:, 2] - co[:, 0]), axis=1).sum(); e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; A2 = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum(); uv *= math.sqrt(A3 / A2) * DENS.get(o.name, 1); me.uv_layers[0].data.foreach_set("uv", uv.ravel())
    for o in objs: o.data.uv_layers.new(name="UVMap"); activate(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(72), island_margin=0, area_weight=.3, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); dens(o); shade(o, False)
    for o in seg_: dens(o)
    objs += seg_; copy_ = []                                                                                        # pack one strip per texture cell (one worm for all five), then copy
    for o in seg_:
        first = {}; at_ = 0; src = "Worm_1" if o.name[:4] == "Worm" else o.name
        for c_id, n_l in CELLS[o.name]:
            fresh = (o.name == src) and c_id not in first
            if fresh: first[c_id] = at_; FIRST.setdefault(src, {})[c_id] = at_
            else: copy_.append((o, at_, src, FIRST[src][c_id], n_l))
            for t in range(at_ // 3, (at_ + n_l) // 3): o.data.polygons[t].hide = not fresh
            at_ += n_l
        assert at_ == len(o.data.loops)
    for o in bpy.context.view_layer.objects: o.select_set(o.name[:5] != "Worm_" or o.name == "Worm_1")
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=.0009, shape_method='CONCAVE', scale=True); bpy.ops.object.mode_set(mode='OBJECT'); UVS = {}
    for o in seg_: a = np.empty(len(o.data.loops) * 2, F); o.data.uv_layers[0].data.foreach_get("uv", a); UVS[o.name] = a.reshape(-1, 2); o.data.polygons.foreach_set("hide", np.zeros(len(o.data.polygons), bool)); o.data.vertices.foreach_set("hide", np.zeros(len(o.data.vertices), bool)); o.data.edges.foreach_set("hide", np.zeros(len(o.data.edges), bool))
    for o, a, src, b, n_l in copy_: UVS[o.name][a:a + n_l] = UVS[src][b:b + n_l]
    for o in seg_: o.data.uv_layers[0].data.foreach_set("uv", UVS[o.name].ravel()); o.data.update()
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=LOW, compress=True); result = dict(tris={o.name: len(o.data.polygons) for o in objs}); result["total"] = sum(result["tris"].values())
else: bpy.ops.wm.open_mainfile(filepath=LOW); OB = {n: bpy.data.objects[n] for n in ALLN}
def bake_all(R):
    ch = dict(n=np.zeros((R, R, 3), F), c=np.zeros((R, R, 3), F), g=np.zeros((R, R, 1), F), r=np.zeros((R, R, 1), F), ao=np.ones((R, R, 1), F)); mask_ = np.zeros((R, R), bool); E = .0022
    for n, o in OB.items():
        t0 = time.time(); p = PARTS.get(n) or STRIPS.get(n) or dict(col=wormc(int(n[-1]) - 1), micro=wormm, rough=.34); f, col, mic, rg = p.get("f"), p["col"], p["micro"], p["rough"]; me = o.data; me.calc_tangents(); vi = arr(me, "loops", "vertex_index", 1, np.int32); co = arr(me, "vertices", "co", 3)[vi].reshape(-1, 3, 3); nl = np.array([c.vector for c in me.corner_normals], F).reshape(-1, 3, 3); tg = arr(me, "loops", "tangent", 3).reshape(-1, 3, 3); sg = arr(me, "loops", "bitangent_sign", 1).reshape(-1, 3); uv = np.empty(len(me.loops) * 2, F); me.uv_layers[0].data.foreach_get("uv", uv); me.free_tangents()
        tid, bc = raster(uv.reshape(-1, 3, 2), R); yx = np.argwhere(tid >= 0); T = tid[yx[:, 0], yx[:, 1]]; b = np.clip(bc[yx[:, 0], yx[:, 1]], 0, 1); b /= b.sum(1, keepdims=True)
        for I in np.array_split(np.arange(len(yx)), len(yx) // 300000 + 1):
            t, w = T[I], b[I][:, :, None]; P = (co[t] * w).sum(1).astype(F); N = (nl[t] * w).sum(1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); TA = (tg[t] * w).sum(1); BT = np.cross(N, TA) * sg[t][:, :1]; G = np.zeros_like(P); m = mic or (lambda P: 0.)
            if f:
                s = np.zeros(len(P), F)
                for _ in range(5): s = np.clip(s - .85 * f(P + N * s[:, None]), -.035, .035)
                P = P + N * s[:, None]
                for d in E4: G += d * (f(P + d * E) - m(P + d * E))[:, None]
                nn = G / np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9); bad = (nn * N).sum(1) < .05; nn[bad] = N[bad]; ao = np.minimum(np.clip(f(P + nn * .02) / .02, 0, 1), np.minimum(.2 + np.clip(f(P + nn * .06) / .06, 0, 1), .35 + np.clip(f(P + nn * .16) / .16, 0, 1)))
            else:
                if mic:
                    for d in E4: G -= d[None] * (m(P + d * E) / (4 * E))[:, None]
                nn = N - (G * -1 - N * (G * -1 * N).sum(1, keepdims=True)); nn /= np.linalg.norm(nn, axis=1, keepdims=True); ao = np.ones(len(P), F)
            c, g = col(P, nn); c = c * (1 - .5 * (1 - ao) * (1 - np.clip(g, 0, 1)))[:, None]; red = np.clip(c[:, 0] / np.maximum(c.sum(1), 1e-4) - .45, 0, .4) / .4; rr = np.clip(rg - .10 * red + .14 * fbm(P, 20, 2, 8) + .08 * (1 - ao), .18, .95); M = np.stack([TA, BT, N], 1).astype(float); det = np.linalg.det(M); M[np.abs(det) < 1e-3] = np.eye(3); tn = np.linalg.solve(M.transpose(0, 2, 1), nn[:, :, None].astype(float))[:, :, 0]; tn[:, 2] = np.maximum(tn[:, 2], .05); tn /= np.linalg.norm(tn, axis=1, keepdims=True)
            y, x = yx[I, 0], yx[I, 1]; mask_[y, x] = True; ch["n"][y, x] = tn; ch["c"][y, x] = np.clip(c, 0, 1); ch["g"][y, x, 0] = np.clip(g, 0, 1); ch["r"][y, x, 0] = rr; ch["ao"][y, x, 0] = ao
        print("BAKED", n, len(yx), round(time.time() - t0, 1), "s", flush=True)
    return ch, mask_
if STAGE == "bake":
    ch, mk = bake_all(RES); result["used texture %"] = round(100 * float(mk.mean()), 1); A = min(2048, RES); ca = contact_ao(list(OB.values()), None, A, .5, 12); k = RES // A; ca = np.clip(upsample(ca, k), 0, 1)[..., None]; dl = lambda a: dilate(a, mk, 6); px = "/T_Zombie_Colossus_"
    n_ = dl(ch["n"]); n_[~mk & (np.abs(n_).sum(-1) == 0)] = (0, 0, 1); save_png(TEXD + px + "Normal.png", n_ * .5 + .5); c_ = dl(ch["c"]); save_png(TEXD + px + "BaseColor.png", l2s(c_), data=False); save_png(TEXD + px + "Emission.png", l2s(np.clip(c_ * dl(ch["g"]), 0, 1)), data=False)
    ao = dl(ch["ao"] * (.25 + .75 * ca)); z = np.zeros((RES, RES, 3), F); z[..., 1] = ao[..., 0]; save_png(TEXD + px + "MaskMap.png", z, 1 - dl(ch["r"])[..., 0])                # R metallic, G occlusion, A smoothness
if STAGE == "rig":
    coll = bpy.data.collections["pieces"]; im = lambda n, d: (lambda i: (setattr(i.colorspace_settings, "name", "Non-Color" if d else "sRGB"), setattr(i, "alpha_mode", "CHANNEL_PACKED"), i)[2])(bpy.data.images.load(TEXD + "/T_Zombie_Colossus_%s.png" % n)); M_ = pbr("M_SK_Zombie_Colossus", im("BaseColor", 0), im("MaskMap", 1), im("Normal", 1), im("Emission", 0), 5.)
    rig = make_rig(coll); worst = {}
    for n, o in OB.items():
        P = arr(o.data, "vertices", "co", 3); W = weights(n, P); K = list(W); X = np.stack([W[k] for k in K], 1); X = four(X)
        for j, k in enumerate(K):
            idx = np.nonzero(X[:, j])[0]
            if len(idx):
                g = o.vertex_groups.new(name=k)
                for i in idx: g.add([int(i)], float(X[i, j]), 'REPLACE')
        o.data.materials.clear(); o.data.materials.append(M_); o["piece"] = n
    j = join_copy(list(OB.values()), NAME + "_LOD0", coll); n0_ = len(j.data.polygons); j.data.validate(); result["double faces removed"] = n0_ - len(j.data.polygons); j.parent = rig; m = j.modifiers.new("Armature", 'ARMATURE'); m.object = rig
    for o in OB.values(): o.name = "ZC_" + o.name; o.hide_render = True; o.hide_set(True)
    cg = [len(v.groups) for v in j.data.vertices]; result.update(tris=len(j.data.polygons), verts=len(j.data.vertices), bones=len(rig.data.bones), worm_bones=sum(b.name.startswith("Worm") for b in rig.data.bones), influences=[min(cg), max(cg)], groups_without_bone=[g.name for g in j.vertex_groups if g.name not in rig.data.bones])
    c = arr(j.data, "vertices", "co", 3); result["size"] = [np.round(c.min(0), 3).tolist(), np.round(c.max(0), 3).tolist()]
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=OUTD + "/" + NAME + ".blend", compress=True, relative_remap=True); bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); j.select_set(True); bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.fbx(filepath=OUTD + "/" + NAME + ".fbx", use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL', use_armature_deform_only=True, use_tspace=True, path_mode='STRIP', bake_anim=False)
result["seconds"] = round(time.time() - T0)
