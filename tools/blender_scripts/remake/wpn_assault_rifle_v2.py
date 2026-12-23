# md remake: SM_Wpn_AssaultRifle v2. Staging only (BL_ART_OUT / BL_LOG_OUT), nothing is written to Assets.
#   args: <cache> <out folder> [res=2048] [ss=2]
# Same origin, scale (0.82), sockets, hand grips, magazine object and M_Wpn_* slots as the shipped rifle. UV0 = baked atlas, UV1 = the old
# 8-per-metre box projection (tiling skin patterns).
import os, json
assert "Assets" not in os.environ.get("BL_ART_OUT", "Assets"), "draft: set BL_ART_OUT to a staging folder"
D = TD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"; RD = TD + "remake/"
exec(open(TD + "_bl_common.py", encoding="utf-8").read()); exec(open(TD + "_bl_weapons.py", encoding="utf-8").read())
NAME = "SM_Wpn_AssaultRifle"; scol = begin("BL_" + NAME); OSK = {k: dict(v) for k, v in SKINS.items()}; OBASE = list(BASE_SKINS); OWM = list(WMATS); OSN = list(SLOT_NAMES)
for _f in ("_sdf.py", "rifle_parts.py", "_bake.py", "glove_grip.py"): exec(open(RD + _f, encoding="utf-8").read())
CACHE, OUTD = SCRIPT_ARGS[:2]; RES = int(SCRIPT_ARGS[2]) if len(SCRIPT_ARGS) > 2 else 2048; SS = int(SCRIPT_ARGS[3]) if len(SCRIPT_ARGS) > 3 else 2; TEXD = OUTD + "/Textures"; os.makedirs(TEXD, exist_ok=True); log = {}
src = {}
for n, (f, p, (lo, hi), h, ob, tris, half) in PARTS.items():
    fn = CACHE + "/" + n + ".npz"
    if not os.path.exists(fn): FINE = False; v, q = mesh(f, lo, hi, h); FINE = True; np.savez(fn, v=v, q=q, s=p(v).astype(np.int8))
    d = np.load(fn); src[n] = low_part(n, d["v"], d["q"], tris, bool(half), scol)
NM = list(src); objs = [src[n] for n in NM]
unwrap(objs, {"barrel": .75, "rail": .8, "hand": .9, "trigger": .8, "count": 1.4, "sight": 1.15, "bolt": .9}, .0013)
for n, o in zip(NM, objs): shade(o, bool(PARTS[n][6]))
def micro(P, s):
    h = np.zeros(len(P), F); m = (s == BODY) | (s == METAL) | (s == ACCENT); h[m] = .00004 * noise(P[m], 900) - .00013 * (1 - sstep(0, .06, np.abs(noise(P[m] * V(1, .16, 1), 170, 2)))) * sstep(.25, .55, noise(P[m], 26, 7)); g = s == GRIP; h[g] = .00012 * noise(P[g], 900); return h
fld = bake_fields(objs, [(PARTS[n][0], PARTS[n][1]) for n in NM], micro, RES, SS, .8, log)
def mirror_in(o):
    me = o.data; n = np.array([c.vector for c in me.corner_normals], F); bm = bmesh.new(); bm.from_mesh(me); idx = bm.loops.layers.int.new("li")
    for f in bm.faces:
        for l in f.loops: l[idx] = l.index
    for v in bm.verts: v.co.x = -v.co.x
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); li = np.empty(len(me.loops), np.int32); me.attributes["li"].data.foreach_get("value", li); me.attributes.remove(me.attributes["li"]); me.normals_split_custom_set((n[li] * V(-1, 1, 1)).tolist())
PN = {"upper": "UpperReceiver", "lower": "LowerReceiver", "grip": "PistolGrip", "hand": "Handguard", "barrel": "BarrelMuzzle", "stock": "StockBody", "tube": "BufferTube", "cheek": "CheekRest", "pad": "ButtPad", "bolt": "BoltCarrier", "charge": "ChargingHandle", "trigger": "Trigger", "rail": "TopRail", "sight": "HoloSight", "count": "AmmoCounter", "mag": "Magazine"}
WM = OWM; pc = {}
for n in NM:
    o = src[n]; f, p = PARTS[n][:2]; me = o.data; c = arr(me, "vertices", "co", 3)[arr(me, "loops", "vertex_index", 1, np.int32)].reshape(-1, 3, 3).mean(1); N = np.array([q_.normal for q_ in me.polygons], F); t = np.zeros(len(c), F)
    for _ in range(6): t = np.clip(t - .85 * f(c + N * t[:, None]), -.004, .004)
    s = p(c + N * t[:, None]); tri = arr(me, "vertices", "co", 3)[arr(me, "loops", "vertex_index", 1, np.int32)].reshape(-1, 3, 3)
    if n == "count":                                                              # the status light is thinner than a triangle: any triangle it crosses goes to the glow slot
        for i_ in range(13):
            for j_ in range(13 - i_): q_ = (tri * V(i_ / 12, j_ / 12, 1 - (i_ + j_) / 12)[None, :, None]).sum(1); s[p(q_ + N * t[:, None]) == GLOW] = GLOW
    me.materials.clear(); [me.materials.append(x) for x in WM]; me.polygons.foreach_set("material_index", s.astype(np.int32)); a = o.copy(); a.data = me.copy(); scol.objects.link(a)
    if PARTS[n][6]:
        b = o.copy(); b.data = me.copy(); scol.objects.link(b); mirror_in(b); activate(a); b.select_set(True); bpy.ops.object.join(); nn = [tuple(x.vector) for x in a.data.corner_normals]; bm = bmesh.new(); bm.from_mesh(a.data); idx = bm.loops.layers.int.new("li")
        for f_ in bm.faces:
            for l in f_.loops: l[idx] = l.index
        bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.co.x == 0], dist=1e-5); bm.to_mesh(a.data); bm.free(); me = a.data; li = np.empty(len(me.loops), np.int32); me.attributes["li"].data.foreach_get("value", li); me.attributes.remove(me.attributes["li"]); me.normals_split_custom_set([nn[i] for i in li])
    a.name = a.data.name = "AR_" + PN[n]; pc[n] = a
for o in objs: o.hide_render = True
gm = bpy.data.meshes.new("AR_SightGlass"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(.0346, .0012, .0366), verts=bm.verts); bmesh.ops.translate(bm, vec=(0, SY - .016, .154), verts=bm.verts); bm.to_mesh(gm); bm.free(); [gm.materials.append(x) for x in WM]; gm.uv_layers.new(name="UVMap"); gm.polygons.foreach_set("material_index", [5] * len(gm.polygons)); glass = bpy.data.objects.new("AR_SightGlass", gm); scol.objects.link(glass); pc["glass"] = glass
# ---------------------------------------------------------------- maps
glass.hide_render = True; R = RES * SS; m = fld["mask"]; idx = np.nonzero(m); aoL = contact_ao([o for k, o in pc.items() if k != "glass"], [], min(1024, RES), .05); ca = np.clip(upsample(aoL, R // aoL.shape[0])[idx], 0, 1); glass.hide_render = False
S_ = fld["slot"][idx].astype(np.int32); Pm, cv, fao = fld["P"][idx], fld["cv"][idx], fld["ao"][idx]; n1, n2, n3 = fbm(Pm, 40, 3, 1), fbm(Pm, 170, 2, 5), fbm(Pm, 9, 2, 8); hard = np.isin(S_, (BODY, METAL, ACCENT)); edge = sstep(.12, .32, cv + .16 * n1 + .07 * n2) * hard; chips = sstep(.46, .58, n2 * .6 + n1 * .7 + .5 * np.clip(cv, 0, .4)) * np.isin(S_, (BODY, ACCENT)); AO = np.clip(fao * (.35 + .65 * ca), 0, 1)
dirt = np.clip(.7 * sstep(.75, .25, fao) + .5 * sstep(.8, .3, ca) + .25 * sstep(.1, .6, n3), 0, 1); tone = 1 + .08 * n3 + .06 * n1
def tex_of(vals): a = np.zeros((R, R, vals.shape[1]), F); a[idx] = vals; d, mm = down(a, m, SS); return dilate(d, mm)
nn = tex_of(fld["n"][idx]); l_ = np.linalg.norm(nn, axis=2, keepdims=True); nn = np.where(l_ > .5, nn / np.maximum(l_, 1e-6), V(0, 0, 1)); T_ = {"n": save_png(TEXD + "/T_Wpn_AssaultRifle_Normal.png", nn * .5 + .5)}
GM_LIFT = {'M_Wpn_Body': (.30, .31, .33), 'M_Wpn_Metal': (.125, .130, .142), 'M_Wpn_Grip': (.060, .058, .056)}   # proposal: brighter Gunmetal so parts read in low sun
SL = ["M_Wpn_Body", "M_Wpn_Metal", "M_Wpn_Grip", "M_Wpn_Accent", "M_Wpn_Glow"]
WD = TD + "../../Assets/_BattleLife/Art/Models/Weapons/"; WS = json.load(open(WD + "WeaponSkins.json"))["skins"]                # read only: the game's own skin table
for k_, c_ in GM_LIFT.items(): WS["Gunmetal"][k_]["baseColor"] = list(c_)
def s2l(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(F)
def pattern(rel, til):
    """skin pattern on the body texels, through the same 8-per-metre box projection as UVTile"""
    im = bpy.data.images.load(os.path.normpath(WD + rel)); W_, H_ = im.size; a = np.empty(W_ * H_ * 4, F); im.pixels.foreach_get(a); a = a.reshape(H_, W_, 4)[..., :3]; bpy.data.images.remove(im)
    N = fld["N"][idx]; ax = np.abs(N).argmax(1); u = np.where(ax == 0, Pm[:, 1] * np.sign(N[:, 0]), np.where(ax == 1, -Pm[:, 0] * np.sign(N[:, 1]), Pm[:, 0])); v = np.where(ax == 2, Pm[:, 1] * np.sign(N[:, 2]), Pm[:, 2])
    x, y = u * SC * 8 * til * W_ - .5, v * SC * 8 * til * H_ - .5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - x0)[:, None], (y - y0)[:, None]; g = lambda i, j: a[(y0 + j) % H_, (x0 + i) % W_]
    return s2l((g(0, 0) * (1 - fx) + g(1, 0) * fx) * (1 - fy) + (g(0, 1) * (1 - fx) + g(1, 1) * fx) * fy)
INFO = {}; bare = np.clip(edge * .9 + chips * .7, 0, 1)
for sk, sl_ in WS.items():
    sv = lambda k: np.array([sl_[q][k] for q in SL], F); c = sv("baseColor")[S_] * tone[:, None]; b_ = S_ == BODY; tl = sl_["M_Wpn_Body"].get("tiling", 1)
    if "baseMap" in sl_["M_Wpn_Body"]: c = np.where(b_[:, None], pattern(sl_["M_Wpn_Body"]["baseMap"], tl) * tone[:, None], c)
    w = np.clip(edge * .55 + chips * .5, 0, 1)[:, None] * hard[:, None]; c = c * (1 - w) + np.maximum(c * 1.6, .30) * w; g = (dirt * .35)[:, None]; c = (c * (1 - g) + np.array((.035, .030, .024), F) * g * (.4 + c.mean(1, keepdims=True) * 2)) * (.6 + .4 * AO)[:, None]
    T_["b_" + sk] = save_png(TEXD + "/T_Wpn_AssaultRifle_%s_BaseColor.png" % sk, l2s(tex_of(np.clip(c, 0, 1))), data=False)
    I_ = sv("emissionIntensity"); top = float(I_.max()); e_ = sv("emission")[S_] * (I_[S_] / top)[:, None]
    if "emissionMap" in sl_["M_Wpn_Body"]: e_ = np.where(b_[:, None], pattern(sl_["M_Wpn_Body"]["emissionMap"], tl) * float(I_[0]) / top, e_)
    T_["e_" + sk] = save_png(TEXD + "/T_Wpn_AssaultRifle_%s_Emission.png" % sk, l2s(tex_of(np.clip(e_, 0, 1))), data=False)
    if sk == "Gunmetal":                                                                                              # one shared mask map (WeaponSkinSet holds no per-skin mask)
        M_, G_ = sv("metallic")[S_], sv("smoothness")[S_]; M_ = M_ * (1 - bare) + .95 * bare; G_ = G_ * (1 - bare) + .68 * bare; G_ = np.clip(G_ + .08 * n1 + .05 * n2 - .28 * dirt, .04, .95); a = tex_of(np.stack([M_, AO, (S_ == GRIP).astype(F), G_], 1)); T_["m"] = save_png(TEXD + "/T_Wpn_AssaultRifle_MaskMap.png", a[..., :3], a[..., 3])
    INFO[sk] = {"baseColor": "T_Wpn_AssaultRifle_%s_BaseColor.png" % sk, "emission": "T_Wpn_AssaultRifle_%s_Emission.png" % sk, "emissionIntensity": top}
json.dump({"note": "One texture set per skin for ALL M_Wpn_Body/Metal/Grip/Accent/Glow slots of SM_Wpn_AssaultRifle: UV0, tiling 1, base colour white, metallic and smoothness from the mask map. The shop patterns are already baked in. Glass and M_Wpn_Display keep their own materials.", "normalMap": "T_Wpn_AssaultRifle_Normal.png", "maskMap": "T_Wpn_AssaultRifle_MaskMap.png", "skins": INFO}, open(OUTD + "/SM_Wpn_AssaultRifle_Skins.json", "w"), indent=1)
# neutral detail map to multiply over the skin system's flat slot colours
c = tone[:, None] * (.6 + .4 * AO)[:, None] * (1 - .35 * dirt)[:, None] * np.ones((1, 3), F) * .8; w = (np.clip(edge * .5 + chips * .4, 0, 1) * hard)[:, None]; save_png(TEXD + "/T_Wpn_AssaultRifle_WearTint.png", tex_of(np.clip(c * (1 - w) + w, 0, 1)))
draft = pbr("AR_Draft", T_["b_Gunmetal"], T_["m"], T_["n"], T_["e_Gunmetal"], 3.0)
# ---------------------------------------------------------------- live ammo display: one flat quad, own slot, UV 0-1 (u to the shooter's right, v up)
dm = bpy.data.materials.new("M_Wpn_Display"); dm.use_nodes = True; _n = next(n for n in dm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); _n.inputs["Base Color"].default_value = (.004, .005, .006, 1); _n.inputs["Roughness"].default_value = .25
_c = Vector((0, .108, .0945)); _N = Vector([float(x) for x in CN]); _U = Vector((0, -_N[2], _N[1])); _o = _c + _N * .0076; qm = bpy.data.meshes.new("AR_Display"); qm.from_pydata([_o + Vector((sx * .0183, 0, 0)) + _U * sy * .0228 for sx, sy in ((1, -1), (-1, -1), (-1, 1), (1, 1))], [], [(0, 1, 2, 3)])
qm.uv_layers.new(name="UVMap").data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); [qm.materials.append(x) for x in list(WM) + [dm]]; qm.polygons[0].material_index = len(WM); qm.update(); assert qm.polygons[0].normal.dot(_N) > .99; disp = bpy.data.objects.new("AR_Display", qm); scol.objects.link(disp); pc["display"] = disp
# ---------------------------------------------------------------- game meshes
def boxuv(me):
    uv = me.uv_layers.new(name="UVTile"); co = arr(me, "vertices", "co", 3); vi = arr(me, "loops", "vertex_index", 1, np.int32); N = np.repeat(np.array([q.normal for q in me.polygons], F), [len(q.vertices) for q in me.polygons], 0); c = co[vi]; ax = np.abs(N).argmax(1); u = np.where(ax == 0, c[:, 1] * np.sign(N[:, 0]), np.where(ax == 1, -c[:, 0] * np.sign(N[:, 1]), c[:, 0])); v = np.where(ax == 2, c[:, 1] * np.sign(N[:, 2]), c[:, 2]); T2 = np.stack([u, v], 1) * 8; di = [i for i, x in enumerate(me.materials) if x.name == "M_Wpn_Display"]
    if di: k = np.repeat(arr(me, "polygons", "material_index", 1, np.int32) == di[0], [len(q.vertices) for q in me.polygons]); U0 = np.empty(len(vi) * 2, F); me.uv_layers[0].data.foreach_get("uv", U0); T2[k] = U0.reshape(-1, 2)[k]
    uv.data.foreach_set("uv", T2.astype(F).ravel())
body = join_copy([o for k, o in pc.items() if k != "mag"], NAME, scol); mag = join_copy([pc["mag"]], NAME + "_Mag", scol); MP = Vector((0, -.195, -.012)) * SC
for o in (body, mag): o.data.transform(Matrix.Scale(SC, 4)); boxuv(o.data)
mag.data.transform(Matrix.Translation(-MP)); mag.location = MP; mag.parent = body; gobj = [body, mag]
for sn, loc in {"Socket_Muzzle": (0, -.755, .025), "Muzzle": (0, -.755, .025), "Socket_ADS": (0, SY, .154), "Socket_LeftHand": (0, -.43, -.02), "Socket_Eject": (.038, -.08, .045)}.items(): gobj.append(empty(sn, Vector(loc) * SC, scol, parent=body))
g = {}; exec(open(TD + "_bl_fp_grips.py", encoding="utf-8").read(), g)
for sn, M in (("Socket_Grip_R", g["GRIP_R"]), ("Socket_Grip_L", g["GRIP_L"].get(NAME))): e = empty(sn, (0, 0, 0), scol, parent=body); e.matrix_basis = M; gobj.append(e)
next(o for o in gobj if o.name.startswith("Socket_Grip_L")).matrix_basis = Matrix(grip_socket().tolist())   # third person left hand, position AND rotation, see glove_grip.py
bpy.context.view_layer.update(); export_fbx(gobj, OUTD + "/" + NAME + ".fbx")
for o in objs: bpy.data.objects.remove(o, do_unlink=True)
for k, o in pc.items():
    if k not in ("glass", "display"): o.data.materials.clear(); o.data.materials.append(draft)
    o.scale = (SC,) * 3
for o in (body, mag): o.hide_render = True; o.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "/" + NAME + "_v2.blend", compress=True)
result = {"body": len(body.data.polygons), "mag": len(mag.data.polygons), "cover": round(float(m.mean()), 3), "mats": [x.name for x in body.data.materials], "log": log}
