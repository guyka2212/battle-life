# md remake: SM_Wpn_Sniper v2. Staging only (BL_ART_OUT / BL_LOG_OUT), nothing is written to Assets. After this script run sniper_bolt_fix.py on the saved .blend (the staged FBX = this bake + that cut).
#   args: <cache> <out folder> [res=2048] [ss=2]
# Same origin, muzzle, ADS, eject and grip sockets, magazine pivot and M_Wpn_* slots as the shipped sniper. New: the bolt is its own object, SM_Wpn_Sniper_Bolt. Scope: shipped inner wall, front lens and reticle.
# UV0 = baked atlas (mirrored halves share texels), UV1 = the old 8-per-metre box projection (tiling skin patterns).
import os, json
assert "Assets" not in os.environ.get("BL_ART_OUT", "Assets"), "draft: set BL_ART_OUT to a staging folder"
D = TD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"; RD = TD + "remake/"
exec(open(TD + "_bl_common.py", encoding="utf-8").read()); exec(open(TD + "_bl_weapons.py", encoding="utf-8").read())
NAME = "SM_Wpn_Sniper"; scol = begin("BL_" + NAME); OSK = {k: dict(v) for k, v in SKINS.items()}; OBASE = list(BASE_SKINS); OWM = list(WMATS); OSN = list(SLOT_NAMES)
for _f in ("_sdf.py", "sniper_parts.py", "_bake.py"): exec(open(RD + _f, encoding="utf-8").read())
CACHE, OUTD = SCRIPT_ARGS[:2]; RES = int(SCRIPT_ARGS[2]) if len(SCRIPT_ARGS) > 2 else 2048; SS = int(SCRIPT_ARGS[3]) if len(SCRIPT_ARGS) > 3 else 2; TEXD = OUTD + "/Textures"; os.makedirs(TEXD, exist_ok=True); log = {}
src = {}
for n, (f, p, (lo, hi), h, ob, tris, half) in PARTS.items():
    fn = CACHE + "/" + n + ".npz"
    if not os.path.exists(fn): FINE = False; v, q = mesh(f, lo, hi, h); FINE = True; np.savez(fn, v=v, q=q, s=p(v).astype(np.int8))
    d = np.load(fn); src[n] = low_part(n, *(lathe_low() if n == "scope" else (d["v"], d["q"])), 9999 if n == "scope" else tris, bool(half), scol)
NM = list(src); objs = [src[n] for n in NM]
unwrap(objs, {"action": 1.15, "lower": .95, "grip": .9, "trigger": .7, "fore": .95, "barrel": .75, "bipod": .55, "stock": .85, "cheek": .8, "pad": .75, "rail": .75, "scope": .95, "turret": 1.0, "mount": .75, "bolt": 1.0, "mag": .95}, .0016)
for n, o in zip(NM, objs): shade(o, bool(PARTS[n][6]))
def micro(P, s):
    h = np.zeros(len(P), F); m = (s == BODY) | (s == METAL) | (s == ACCENT); h[m] = .000006 * noise(P[m], 1300) - .00004 * (1 - sstep(0, .06, np.abs(noise(P[m] * V(1, .16, 1), 300, 2)))) * sstep(.25, .55, noise(P[m], 45, 7)); g = s == GRIP; h[g] = .00007 * noise(P[g], 1300); return h
fld = bake_fields(objs, [(PARTS[n][0], PARTS[n][1]) for n in NM], micro, RES, SS, .5, log)
def mirror_in(o):
    me = o.data; n = np.array([c.vector for c in me.corner_normals], F); bm = bmesh.new(); bm.from_mesh(me); idx = bm.loops.layers.int.new("li")
    for f in bm.faces:
        for l in f.loops: l[idx] = l.index
    for v in bm.verts: v.co.x = -v.co.x
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); li = np.empty(len(me.loops), np.int32); me.attributes["li"].data.foreach_get("value", li); me.attributes.remove(me.attributes["li"]); me.normals_split_custom_set((n[li] * V(-1, 1, 1)).tolist())
PN = {"action": "Receiver", "lower": "LowerReceiver", "grip": "Grip", "trigger": "Trigger", "fore": "Forend", "barrel": "Barrel", "bipod": "Bipod", "stock": "Stock", "cheek": "CheekPad", "pad": "ButtPad", "rail": "Rail", "scope": "Scope", "turret": "ScopeTurrets", "mount": "ScopeMount", "bolt": "Bolt", "mag": "Magazine"}
WM = OWM; pc = {}
for n in NM:
    o = src[n]; f, p = PARTS[n][:2]; me = o.data; c = arr(me, "vertices", "co", 3)[arr(me, "loops", "vertex_index", 1, np.int32)].reshape(-1, 3, 3).mean(1); N = np.array([q_.normal for q_ in me.polygons], F); t = np.zeros(len(c), F)
    for _ in range(6): t = np.clip(t - .85 * f(c + N * t[:, None]), -.0025, .0025)
    s = p(c + N * t[:, None]); tri = arr(me, "vertices", "co", 3)[arr(me, "loops", "vertex_index", 1, np.int32)].reshape(-1, 3, 3)
    me.materials.clear(); [me.materials.append(x) for x in WM]; me.polygons.foreach_set("material_index", s.astype(np.int32)); a = o.copy(); a.data = me.copy(); scol.objects.link(a)
    if PARTS[n][6]:
        b = o.copy(); b.data = me.copy(); scol.objects.link(b); mirror_in(b); activate(a); b.select_set(True); bpy.ops.object.join(); nn = [tuple(x.vector) for x in a.data.corner_normals]; bm = bmesh.new(); bm.from_mesh(a.data); idx = bm.loops.layers.int.new("li")
        for f_ in bm.faces:
            for l in f_.loops: l[idx] = l.index
        bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.co.x == 0], dist=1e-5); bm.to_mesh(a.data); bm.free(); me = a.data; li = np.empty(len(me.loops), np.int32); me.attributes["li"].data.foreach_get("value", li); me.attributes.remove(me.attributes["li"]); me.normals_split_custom_set([nn[i] for i in li])
    a.name = a.data.name = "SN_" + PN[n]; pc[n] = a
for o in objs: o.hide_render = True
gm = bpy.data.meshes.new("SN_FrontLens"); bm = bmesh.new(); LR = [[bm.verts.new((math.cos(math.pi * i / 24) * q, -.1648 - d_, SZ + math.sin(math.pi * i / 24) * q)) for i in range(48)] for q, d_ in ((.0328, 0), (.01968, .001536))]; lc = bm.verts.new((0, -.1672, SZ))      # the shipped domed lens: faces toward the muzzle only, so the shooter sees none of it
for i in range(48): j = (i + 1) % 48; bm.faces.new((LR[0][i], LR[0][j], LR[1][j], LR[1][i])); bm.faces.new((LR[1][i], LR[1][j], lc))
bm.normal_update(); bmesh.ops.reverse_faces(bm, faces=[f_ for f_ in bm.faces if f_.normal.y > 0]); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(gm); bm.free(); [gm.materials.append(x) for x in WM]; gm.uv_layers.new(name="UVMap"); gm.polygons.foreach_set("material_index", [5] * len(gm.polygons)); glass = bpy.data.objects.new("SN_FrontLens", gm); scol.objects.link(glass); pc["glass"] = glass
# ---------------------------------------------------------------- maps
glass.hide_render = True; R = RES * SS; m = fld["mask"]; idx = np.nonzero(m); aoL = contact_ao([o for k, o in pc.items() if k != "glass"], [], min(1024, RES), .03); ca = np.clip(upsample(aoL, R // aoL.shape[0])[idx], 0, 1); glass.hide_render = False
S_ = fld["slot"][idx].astype(np.int32); Pm, cv, fao = fld["P"][idx], fld["cv"][idx], fld["ao"][idx]; n1, n2, n3 = fbm(Pm, 62, 3, 1), fbm(Pm, 260, 2, 5), fbm(Pm, 16, 2, 8); hard = np.isin(S_, (BODY, METAL, ACCENT)); edge = sstep(.12, .32, cv + .16 * n1 + .07 * n2) * hard; chips = sstep(.46, .58, n2 * .6 + n1 * .7 + .5 * np.clip(cv, 0, .4)) * np.isin(S_, (BODY, ACCENT)); AO = np.clip(fao * (.35 + .65 * ca), 0, 1)
dirt = np.clip(.7 * sstep(.75, .25, fao) + .5 * sstep(.8, .3, ca) + .25 * sstep(.1, .6, n3), 0, 1); tone = 1 + .08 * n3 + .06 * n1
def tex_of(vals): a = np.zeros((R, R, vals.shape[1]), F); a[idx] = vals; d, mm = down(a, m, SS); return dilate(d, mm)
nn = tex_of(fld["n"][idx]); l_ = np.linalg.norm(nn, axis=2, keepdims=True); nn = np.where(l_ > .5, nn / np.maximum(l_, 1e-6), V(0, 0, 1)); T_ = {"n": save_png(TEXD + "/T_Wpn_Sniper_Normal.png", nn * .5 + .5)}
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
CTG = (S_ == ACCENT) & ctg(Pm); TIP = CTG & (Pm[:, 1] < -.1175)      # cartridges look the same in every skin: brass cases, copper tips
INFO = {}; bare = np.clip(edge * .9 + chips * .7, 0, 1)
for sk, sl_ in WS.items():
    sv = lambda k: np.array([sl_[q][k] for q in SL], F); c = sv("baseColor")[S_] * tone[:, None]; b_ = S_ == BODY; tl = sl_["M_Wpn_Body"].get("tiling", 1)
    if "baseMap" in sl_["M_Wpn_Body"]: c = np.where(b_[:, None], pattern(sl_["M_Wpn_Body"]["baseMap"], tl) * tone[:, None], c)
    c = np.where(TIP[:, None], np.array((.42, .16, .07), F) * tone[:, None], np.where(CTG[:, None], np.array((.62, .40, .13), F) * tone[:, None], c))
    w = np.clip(edge * .55 + chips * .5, 0, 1)[:, None] * hard[:, None]; c = c * (1 - w) + np.maximum(c * 1.6, .30) * w; g = (dirt * .35)[:, None]; c = (c * (1 - g) + np.array((.035, .030, .024), F) * g * (.4 + c.mean(1, keepdims=True) * 2)) * (.6 + .4 * AO)[:, None]
    T_["b_" + sk] = save_png(TEXD + "/T_Wpn_Sniper_%s_BaseColor.png" % sk, l2s(tex_of(np.clip(c, 0, 1))), data=False)
    I_ = sv("emissionIntensity"); top = float(I_.max()); e_ = sv("emission")[S_] * (I_[S_] / top * ~CTG)[:, None]
    if "emissionMap" in sl_["M_Wpn_Body"]: e_ = np.where(b_[:, None], pattern(sl_["M_Wpn_Body"]["emissionMap"], tl) * float(I_[0]) / top, e_)
    T_["e_" + sk] = save_png(TEXD + "/T_Wpn_Sniper_%s_Emission.png" % sk, l2s(tex_of(np.clip(e_, 0, 1))), data=False)
    if sk == "Gunmetal":                                                                                              # one shared mask map (WeaponSkinSet holds no per-skin mask)
        M_, G_ = sv("metallic")[S_], sv("smoothness")[S_]; M_ = M_ * (1 - bare) + .95 * bare; G_ = G_ * (1 - bare) + .68 * bare; G_ = np.clip(G_ + .08 * n1 + .05 * n2 - .28 * dirt, .04, .95); a = tex_of(np.stack([M_, AO, (S_ == GRIP).astype(F), G_], 1)); T_["m"] = save_png(TEXD + "/T_Wpn_Sniper_MaskMap.png", a[..., :3], a[..., 3])
    INFO[sk] = {"baseColor": "T_Wpn_Sniper_%s_BaseColor.png" % sk, "emission": "T_Wpn_Sniper_%s_Emission.png" % sk, "emissionIntensity": top}
json.dump({"note": "One texture set per skin for ALL M_Wpn_Body/Metal/Grip/Accent/Glow slots of SM_Wpn_Sniper: UV0, tiling 1, base colour white, metallic and smoothness from the mask map. The shop patterns are already baked in. Glass keeps its own material.", "normalMap": "T_Wpn_Sniper_Normal.png", "maskMap": "T_Wpn_Sniper_MaskMap.png", "skins": INFO}, open(OUTD + "/SM_Wpn_Sniper_Skins.json", "w"), indent=1)
# neutral detail map to multiply over the skin system's flat slot colours
c = tone[:, None] * (.6 + .4 * AO)[:, None] * (1 - .35 * dirt)[:, None] * np.ones((1, 3), F) * .8; w = (np.clip(edge * .5 + chips * .4, 0, 1) * hard)[:, None]; save_png(TEXD + "/T_Wpn_Sniper_WearTint.png", tex_of(np.clip(c * (1 - w) + w, 0, 1)))
draft = pbr("SN_Draft", T_["b_Gunmetal"], T_["m"], T_["n"], T_["e_Gunmetal"], 3.0)
# ---------------------------------------------------------------- game meshes
def texel(sl, y0, y1):
    """a UV well inside one slot's texels, between two y values: the reticle bars take their look from there"""
    a = np.zeros((R, R), bool); a[idx] = (S_ == sl) & (Pm[:, 1] > y0) & (Pm[:, 1] < y1)
    while True:
        b_ = a.copy(); b_[1:] &= a[:-1]; b_[:-1] &= a[1:]; b_[:, 1:] &= a[:, :-1]; b_[:, :-1] &= a[:, 1:]
        if not b_.any(): break
        a = b_
    v_, u_ = np.argwhere(a)[0]; return (u_ + .5) / R, (v_ + .5) / R
RT = bpy.data.meshes.new("SN_Reticle"); bm = bmesh.new(); ul = bm.loops.layers.uv.new("UVMap"); UG, UD = texel(GLOW, -.03, .01), texel(GRIP, -.04, .04)      # shipped reticle: dark posts, thin lit hairlines, open centre
for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    for r0, r1, w_, sl in ((.0068, .01912, .00056, GRIP), (.0024, .0068, .000096, GLOW)):
        g0 = len(bm.faces); m_, l_ = (r0 + r1) / 2, r1 - r0; bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((dx * m_, AY, SZ + dz * m_)) @ Matrix.Diagonal((l_ if dx else w_, .00024, l_ if dz else w_, 1))); bm.faces.ensure_lookup_table()
        for f_ in bm.faces[g0:]:
            f_.material_index = sl
            for l in f_.loops: l[ul].uv = UG if sl == GLOW else UD
bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(RT); bm.free(); [RT.materials.append(x) for x in WM]; pc["reticle"] = bpy.data.objects.new("SN_Reticle", RT); scol.objects.link(pc["reticle"])
def boxuv(me):
    uv = me.uv_layers.new(name="UVTile"); co = arr(me, "vertices", "co", 3); vi = arr(me, "loops", "vertex_index", 1, np.int32); N = np.repeat(np.array([q.normal for q in me.polygons], F), [len(q.vertices) for q in me.polygons], 0); c = co[vi]; ax = np.abs(N).argmax(1); u = np.where(ax == 0, c[:, 1] * np.sign(N[:, 0]), np.where(ax == 1, -c[:, 0] * np.sign(N[:, 1]), c[:, 0])); v = np.where(ax == 2, c[:, 1] * np.sign(N[:, 2]), c[:, 2]); T2 = np.stack([u, v], 1) * 8
    uv.data.foreach_set("uv", T2.astype(F).ravel())
body = join_copy([o for k, o in pc.items() if k not in ("mag", "bolt")], NAME, scol); mag = join_copy([pc["mag"]], NAME + "_Mag", scol); bolt = join_copy([pc["bolt"]], NAME + "_Bolt", scol); MP, PP = Vector((0, -.1040, -.0224)), Vector(BOLT_PIVOT)
for o in (body, mag, bolt): o.data.transform(Matrix.Scale(SC, 4)); boxuv(o.data)
mag.data.transform(Matrix.Translation(-MP)); mag.location = MP; mag.parent = body; bolt.data.transform(Matrix.Translation(-PP)); bolt.location = PP; bolt.parent = body; gobj = [body, mag, bolt]
for sn, loc in {"Socket_Muzzle": (0, -.880, .024), "Socket_ADS": (0, AY, SZ), "Socket_Eject": (.0312, -.032, .040), "Socket_LeftHand": (0, -.336, -.016)}.items(): gobj.append(empty(sn, Vector(loc), scol, parent=body))
g = {}; exec(open(TD + "_bl_fp_grips.py", encoding="utf-8").read(), g)
for sn, M in (("Socket_Grip_R", g["GRIP_R"]), ("Socket_Grip_L", g["GRIP_L"].get(NAME))): e = empty(sn, (0, 0, 0), scol, parent=body); e.matrix_basis = M; gobj.append(e)
exec(open(RD + "glove_grip.py", encoding="utf-8").read())                                  # third person left hand, position AND rotation: the rifle's hold, 13 mm further forward
GRIP_WRIST = HAND_WRIST; gobj[-1].matrix_basis = Matrix(grip_socket().tolist())
bpy.context.view_layer.update(); export_fbx(gobj, OUTD + "/" + NAME + ".fbx")
for o in objs: bpy.data.objects.remove(o, do_unlink=True)
for k, o in pc.items():
    if k != "glass": o.data.materials.clear(); o.data.materials.append(draft)
    o.scale = (SC,) * 3
for o in (body, mag, bolt): o.hide_render = True; o.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "/" + NAME + "_v2.blend", compress=True)
result = {"body": len(body.data.polygons), "mag": len(mag.data.polygons), "bolt": len(bolt.data.polygons), "cover": round(float(m.mean()), 3), "cartridge texels": [int(CTG.sum()), int(TIP.sum())], "mats": [x.name for x in body.data.materials], "log": log}
