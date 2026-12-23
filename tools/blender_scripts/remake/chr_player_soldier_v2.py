# md remake: SK_Player_Soldier v2. Staging only: set BL_ART_OUT / BL_LOG_OUT, nothing is written to Assets.
#   args: <cache> <out folder> [res=2048] [ss=2]
# Same skeleton, bind pose, sockets, object names, one material, same skins and team mask as the shipped soldier (rig, palette and
# socket code is run from chr_player_soldier.py / chr_soldier_anims_v2.py, read only). 45 separate pieces, see soldier_parts.py.
import os, json, sys
assert "Assets" not in os.environ.get("BL_ART_OUT", "Assets"), "draft: set BL_ART_OUT to a staging folder"
TD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"; RD = TD + "remake/"
_old = open(TD + "chr_player_soldier.py", encoding="utf-8").read(); exec(_old[:_old.index("def bone_dist_matrix")])
OB, OBN, scol = B, BN, coll
for _f in ("_sdf.py", "soldier_parts.py", "_bake.py", "glove_grip.py"): exec(open(RD + _f, encoding="utf-8").read())
assert _rl is not None, "relief.npz missing: run relief.py <cache> <folder with SK_Player_Soldier_v2.blend, e.g. draft> first, then clear lam, paul, thigh, abs from the cache"
CACHE, OUTD = SCRIPT_ARGS[:2]; RES = int(SCRIPT_ARGS[2]) if len(SCRIPT_ARGS) > 2 else 2048; SS = int(SCRIPT_ARGS[3]) if len(SCRIPT_ARGS) > 3 else 2
TEXD = OUTD + "/Textures"; os.makedirs(TEXD, exist_ok=True); log = {}; result = {}
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
ASYM = {"gloveL", "gloveR", "crest", "holster", "tpouch"}
def bodyd(P): return body(P)
def cull(name):
    if name == "suit": return lambda c, n: (boot_f(mir(c)) < -.004) | (c[:, 2] < .222) | (glove_near(c) < -.004) | (hbase(c) < -.012) | under(c)
    if name == "visor": return lambda c, n: ((c - HC) * n).sum(1) < 0
    if name in ("crest", "sole", "gloveL", "gloveR", "pack", "knee", "elbow"): return None      # closed shells: their inner side shows when the joint bends
    def f(c, n):
        g = np.stack([bodyd(c + V(*d) * .001) - bodyd(c - V(*d) * .001) for d in np.eye(3)], 1); d = bodyd(c); return (d < -.003) | ((d < .013) & ((g * n).sum(1) < -.0012))
    return f
def under(c):
    """cloth that is always hidden behind the rigid chest and back plates (it would poke through when the spine bends)"""
    u, v = tuv(c); ub, vb = tuv(c, True); b = cbase(c) < .004; return b & (((poly(CH, u, v) < -.014) & (c[:, 1] < -.02)) | ((poly(BK, ub, vb) < -.024) & (c[:, 1] > .0)))
def glove_near(c):
    q = mir(c); f = np.full(len(c), 1., F); k = np.linalg.norm(q - WRI, axis=1) < .14
    if k.any(): f[k] = GL[0](q[k])
    return f
src = {}
for n, (f, p, (lo, hi), h, bone, tris, mirr, flip) in PARTS.items():
    fn = CACHE + "/" + n + ".npz"
    if not os.path.exists(fn): FINE = False; v, q = mesh(f, lo, hi, h); FINE = True; np.savez(fn, v=v, q=q, s=p(v).astype(np.int8))
    d = np.load(fn); half = not mirr and n not in ASYM; src[n] = low_part(n, d["v"], d["q"], tris * (.76 if n == "suit" else .67), half, scol, cull(n), None)
NM = list(src); objs = [src[n] for n in NM]; HALF = {n: (not PARTS[n][6] and n not in ASYM) for n in NM}
unwrap(objs, {"suit": .62, "helmet": 1.35, "jaw": 1.35, "ear": 1.3, "visor": .8, "sole": .6, "boot": .85, "gloveL": 1.15, "gloveR": 1.15, "tstrap": .75, "crest": .8, "calf": .9, "holster": .85, "tpouch": .85})
for n, o in zip(NM, objs): shade(o, HALF[n])
def micro(P, s):
    """surface texture as height: ripstop weave, webbing, rubber and glove grain, cast-metal peel, scratches"""
    h = np.zeros(len(P), F); fab = s == SUIT; x, y, z = P[:, 0], P[:, 1], P[:, 2]
    if fab.any(): q = P[fab]; h[fab] = .00012 * noise(q, 420) + .00010 * noise(q, 150)
    w = s == WEB
    if w.any(): q = P[w]; h[w] = .00020 * np.sin((q[:, 0] + q[:, 1] + q[:, 2]) * 1500) * np.sin((q[:, 0] + q[:, 1] - q[:, 2]) * 1500)
    r_ = (s == RUBBER) | (s == GLOVE)
    if r_.any(): h[r_] = .00022 * noise(P[r_], 620)
    a = (s == ARM_A) | (s == ARM_B) | (s == TRIM)
    if a.any(): q = P[a]; n1 = noise(q * V(1, 1, .22) + .6 * noise(q, 9)[:, None] * .02, 150, 2); h[a] = .000035 * noise(q, 420) - .00016 * (1 - sstep(0, .055, np.abs(n1))) * sstep(.30, .55, noise(q, 16, 7))
    return h
fld = bake_fields(objs, [(PARTS[n][0], PARTS[n][1]) for n in NM], micro, RES, SS, 1.0, log)
# ---------------------------------------------------------------- final pieces: mirror, name, rigid / soft weights
def pieces():
    out = {}
    for n in NM:
        o = src[n]; me = o.data
        if HALF[n]:
            c = o.copy(); c.data = me.copy(); scol.objects.link(c); m = mirrored(c); j = join2(c, m, n); out[n] = j
        else:
            if PARTS[n][7]: c = o.copy(); c.data = me.copy(); scol.objects.link(c); mirror_in(c); c.name = n; out[n] = c
            else:
                c = o.copy(); c.data = me.copy(); scol.objects.link(c); out[n + ("_L" if PARTS[n][6] else "")] = c
                if PARTS[n][6]: out[n + "_R"] = mirrored(c)
    return out
def mirror_in(o):
    me = o.data; n = np.array([c.vector for c in me.corner_normals], F).reshape(-1, 3, 3); bm = bmesh.new(); bm.from_mesh(me); idx = bm.loops.layers.int.new("li")
    for f in bm.faces:
        for l in f.loops: l[idx] = l.index
    for v in bm.verts: v.co.x = -v.co.x
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); li = np.empty(len(me.loops), np.int32); me.attributes["li"].data.foreach_get("value", li); nn = n.reshape(-1, 3)[li] * V(-1, 1, 1); me.attributes.remove(me.attributes["li"]); me.normals_split_custom_set(nn.tolist())
def mirrored(o): c = o.copy(); c.data = o.data.copy(); scol.objects.link(c); mirror_in(c); return c
def join2(a, b, n):
    activate(a); b.select_set(True); bpy.ops.object.join(); me = a.data; nn = [tuple(c.vector) for c in me.corner_normals]; bm = bmesh.new(); bm.from_mesh(me); idx = bm.loops.layers.int.new("li")
    for f in bm.faces:
        for l in f.loops: l[idx] = l.index
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.co.x == 0], dist=1e-5); bm.to_mesh(me); bm.free(); li = np.empty(len(me.loops), np.int32); me.attributes["li"].data.foreach_get("value", li); me.attributes.remove(me.attributes["li"]); me.normals_split_custom_set([nn[i] for i in li]); return a
pc = pieces()
for o in objs: o.hide_render = True
def weights(P):
    """smooth weights for cloth and rubber: a chain per limb, blended across each joint"""
    n = len(P); w = {b: np.zeros(n, F) for b in OBN}; Q = mir(P); x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]; L = P[:, 0] >= 0
    s = (Q - SHO) @ AAX; wa = sstep(-.055, .060, s) * sstep(1.20, 1.30, z + .9 * np.maximum(x - .19, 0)); wa = np.where(x > .30, 1, wa * sstep(.120, .190, x)); _q = Q - SHO; _r = np.linalg.norm(_q - (_q @ AAX)[:, None] * AAX, axis=1); wa = np.where(x > .30, 1, wa * sstep(.135, .085, _r));   # flank cloth below the armpit stays with the chest (it swung through the collar in RifleFire)
    t = (Q - ELB) @ nrm(WRI - SHO); wl = sstep(-.050, .050, t); wh = sstep(-.022, .022, (Q - WRI) @ nrm(WRI - ELB))
    wleg = sstep(1.015, .875, z + .25 * np.maximum(.09 - x, 0)); side = sstep(-.030, .030, P[:, 0]); wk = sstep(KNEE[2] + .055, KNEE[2] - .055, z); wf = sstep(ANK[2] + .060, ANK[2] - .012, z - .15 * np.maximum(-y, 0)); wt = sstep(-.088, -.128, y) * (z < .12)
    tr = (1 - wa) * (1 - wleg); c1 = sstep(1.085, 1.185, z); c2 = sstep(1.18, 1.250, z); c3 = sstep(1.535, 1.600, z); c4 = sstep(1.625, 1.685, z); wsh = sstep(.06, .16, x) * sstep(1.36, 1.46, z) * .65 * (1 - c3)
    w["Hips"] = tr * (1 - c1); w["Spine"] = tr * c1 * (1 - c2); w["Chest"] = tr * c2 * (1 - c3) * (1 - wsh); w["Neck"] = tr * c3 * (1 - c4); w["Head"] = tr * c4
    for nm, m, sd in (("Left", L, side), ("Right", ~L, 1 - side)):
        a = wa * m; w[nm + "Shoulder"] = tr * c2 * wsh * m; w[nm + "UpperArm"] = a * (1 - wl); w[nm + "LowerArm"] = a * wl * (1 - wh); w[nm + "Hand"] = a * wl * wh
        g = (1 - wa) * wleg * sd; w[nm + "UpperLeg"] = g * (1 - wk); w[nm + "LowerLeg"] = g * wk * (1 - wf); w[nm + "Foot"] = g * wk * wf * (1 - wt); w[nm + "Toes"] = g * wk * wf * wt
    return w
RIG_OF = {"Pauldron": "LeftUpperArm", "HipSide": "LeftUpperLeg", "HipGuard": "LeftUpperLeg"}
_a = _old.index("arm_data = bpy.data.armatures.new"); _b = _old.index("def weight(obj)"); vl = bpy.context.view_layer; B, coll = OB, scol; exec(_old[_a:_b])
if os.path.exists(RD + "soldier_rig_rules.py"): exec(open(RD + "soldier_rig_rules.py").read())
PNAME = {"suit": "Undersuit", "chest": "ChestPlate", "back": "BackPlate", "pack": "PowerPack", "abs": "AbdomenPlates", "lumbar": "LumbarPlates", "collar": "NeckSeal", "yoke": "ShoulderYoke", "sstrap": "SideStraps", "belt": "Belt", "buckle": "BeltBuckle", "pouch1": "PouchFront", "pouch2": "PouchSide", "pouch3": "PouchRear", "groin": "GroinPlate", "sacral": "SacralPlate", "helmet": "HelmetShell", "jaw": "JawGuard", "ear": "EarModule", "visor": "Visor", "crest": "Crest", "paul": "ShoulderPad", "lam": "UpperArmPlate", "bstrap": "ArmStrap", "elbow": "ElbowPad", "estrap": "ElbowStrap", "fore": "ForearmGuard", "cuff": "WristSeal", "fstrap": "ForearmStraps", "gloveL": "Glove_L", "gloveR": "Glove_R", "thigh": "ThighPlate", "tstrap": "ThighStraps", "tass": "HipGuard", "knee": "KneePad", "kstrap": "KneeStraps", "shin": "ShinGuard", "calf": "CalfPlate", "boot": "Boot", "sole": "BootSole", "bguard": "BootGuards", "bstrap2": "BootStraps", "holster": "Holster_R", "tpouch": "ThighPouch_L"}
for k, o in pc.items():
    base = k[:-2] if k[-2:] in ("_L", "_R") and k[:-2] in PARTS else k; sfx = k[len(base):]; bone = PARTS[base][4]; bone = RIG_OF.get(bone, bone); right = sfx == "_R" or PARTS[base][7]; co = arr(o.data, "vertices", "co", 3); o.name = o.data.name = "SP_" + PNAME[base] + sfx
    o.vertex_groups.clear(); W_ = weights(co)
    if bone == "Toe": m = np.abs(co[:, 1]) * 0 + (co[:, 1] < -.105); W_ = {b: np.zeros(len(co), F) for b in OBN}; W_["RightToes" if right else "LeftToes"] = m.astype(F); W_["RightFoot" if right else "LeftFoot"] = 1 - m
    elif bone: W_ = {(bone.replace("Left", "Right") if right else bone): np.ones(len(co), F)}
    tot = sum(W_.values())
    for b in OBN: o.vertex_groups.new(name=b)
    for b, w in W_.items():
        g = o.vertex_groups[b]; w = w / np.maximum(tot, 1e-6)
        for i in np.nonzero(w > .015)[0]: g.add([int(i)], float(w[i]), 'REPLACE')
# ---------------------------------------------------------------- maps
vis = [o for k, o in pc.items() if k != "crest"]
aoL = contact_ao(list(pc.values()), vis, min(1024, RES)); R = RES * SS; m = fld["mask"]; sl = fld["slot"].astype(np.int32); P = fld["P"]
for o in objs: o.hide_render = True
cao = upsample(aoL, R // aoL.shape[0]); idx = np.nonzero(m); Pm = P[idx]; S_ = sl[idx]; cv = fld["cv"][idx]; fao = fld["ao"][idx]; ca = np.clip(cao[idx], 0, 1); n1, n2, n3 = fbm(Pm, 22, 3, 1), fbm(Pm, 90, 2, 5), fbm(Pm, 5, 2, 8)
hard = np.isin(S_, (ARM_A, ARM_B, FRAME, TRIM)); edge = sstep(.10, .30, cv + .16 * n1 + .07 * n2) * hard; chips = sstep(.60, .74, n2 * .6 + n1 * .7 + .5 * np.clip(cv, 0, .4)) * np.isin(S_, (ARM_A, ARM_B, TRIM)); AO = np.clip(fao * (.30 + .70 * ca), 0, 1)
dirt = np.clip(.75 * sstep(.75, .25, fao) + .55 * sstep(.8, .35, ca) + .55 * sstep(.45, .02, Pm[:, 2] + .10 * n3) * (.6 + .4 * n1) + .22 * sstep(.1, .6, n3), 0, 1); tone = 1 + .10 * n3 + .06 * n1
_s = _old.index("SK = {"); _e = _old.index("trim_band ="); exec(_old[_s:_e])
SK["Recruit"]["col"].update({SUIT: (.030, .036, .043), ARM_A: (.15, .18, .080), ARM_B: (.24, .245, .245), FRAME: (.045, .049, .055), RUBBER: (.013, .013, .014), WEB: (.20, .155, .090), TRIM: (.75, .30, .045), GLOVE: (.062, .055, .046)})
ROUGH = {SUIT: .18, WEB: .22, RUBBER: .38, GLOVE: .30}
def tex_of(vals, fill=0.0): a = np.full((R, R, vals.shape[1]), fill, F); a[idx] = vals; d, mm = down(a, m, SS); return dilate(d, mm)
nn = tex_of(fld["n"][idx]); nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-6); nn[np.linalg.norm(nn, axis=2) < .5] = (0, 0, 1); T_ = {"n": save_png(TEXD + "/T_Player_Soldier_Normal.png", nn * .5 + .5)}
for kind in ("default", "apex"):
    mt = np.array([MET[kind][i] for i in range(10)], F); M_, G_ = mt[S_, 0].copy(), mt[S_, 1].copy()
    for k_, v_ in ROUGH.items(): G_[S_ == k_] = v_
    bare = np.clip(edge * .85 + chips * .8, 0, 1) * np.isin(S_, (ARM_A, ARM_B, FRAME, TRIM)) * (.55 if kind == "default" else .4); M_ = M_ * (1 - bare) + .95 * bare; G_ = G_ * (1 - bare) + .62 * bare; G_ = np.clip(G_ + .07 * n1 + .04 * n2 - .28 * dirt, .04, .97)
    a = tex_of(np.stack([M_, AO, np.isin(S_, (SUIT, WEB, GLOVE, RUBBER)).astype(F), G_], 1)); T_["m_" + kind] = save_png(TEXD + ("/T_Player_Soldier_MaskMap.png" if kind == "default" else "/T_Player_Soldier_ApexWarden_MaskMap.png"), a[..., :3], a[..., 3])
stripe = np.zeros(len(S_), F)
for sid, sk in SK.items():
    pal = np.array([sk["col"][i] for i in range(10)], F); c = pal[S_] * tone[:, None]
    if sk.get("camo"): cc, thr = sk["camo"]; k_ = (noise(Pm * V(7, 7, 4) + 2, 1, 3) + .35 * noise(Pm, 20) > thr) & np.isin(S_, (ARM_A,)); c[k_] = np.array(cc, F)
    wv = .35 + .75 * sk["wear"]; w = np.clip(edge * .7 * wv + chips * wv, 0, 1)[:, None]; hi_ = np.where(hard[:, None], np.array((.40, .40, .40), F), c); c = c * (1 - w) + hi_ * w
    lt = np.isin(S_, (SUIT, WEB, GLOVE))[:, None] * np.clip(cv * .9, -.35, .5)[:, None]; c = c * (1 + lt); g = (dirt * (.25 + .7 * sk["grime"]))[:, None]; gc = np.array((.060, .046, .030), F); c = c * (1 - .75 * g) + gc * .75 * g * (c.mean(1, keepdims=True) * 2 + .25); c *= (.62 + .38 * AO)[:, None]
    e_ = np.zeros_like(c); e_[S_ == LIGHT] = sk["light"][0]; e_[S_ == VISOR] = np.array(sk["visor"][0], F) * sk["visor"][1] * .45
    if sk.get("trim_emit"): e_[S_ == TRIM] = np.array(sk["col"][TRIM], F) * sk["trim_emit"]
    T_["b_" + sid] = save_png(TEXD + "/T_Player_Soldier_%s_BaseColor.png" % sid, l2s(tex_of(np.clip(c, 0, 1))), data=False); T_["e_" + sid] = save_png(TEXD + "/T_Player_Soldier_%s_Emission.png" % sid, l2s(tex_of(e_)), data=False)
tm = np.zeros((len(S_), 3), F); tm[:, 0] = (S_ == ARM_A) * (1 - .8 * np.clip(edge + chips, 0, 1)); tm[:, 1] = S_ == LIGHT; save_png(TEXD + "/T_Player_Soldier_TeamMask.png", tex_of(tm))
fm = {sid: pbr("M_SK_Player_Soldier" + ("" if sid == "Recruit" else "_" + sid), T_["b_" + sid], T_["m_apex" if sk.get("mask") == "apex" else "m_default"], T_["n"], T_["e_" + sid], 4.0) for sid, sk in SK.items()}
for o in list(pc.values()) + objs: o.data.materials.clear(); o.data.materials.append(fm["Recruit"])
# ---------------------------------------------------------------- left glove wraps a handguard (after the bake: UVs and maps stay the same)
_g = pc["gloveL"].data; _v, _n = grip_warp(arr(_g, "vertices", "co", 3), GRIP_CURL, GRIP_THB, [tuple(c.vector) for c in _g.corner_normals], arr(_g, "loops", "vertex_index", 1, np.int32)); _g.vertices.foreach_set("co", _v.astype(F).ravel()); _g.update(); _g.normals_split_custom_set(_n.tolist())
# ---------------------------------------------------------------- game meshes
def arm_mod(o): o.modifiers.clear(); x = o.modifiers.new("Armature", 'ARMATURE'); x.object = rig; o.parent = rig
lod0 = join_copy(vis, NAME + "_LOD0", scol); crest = join_copy([pc["crest"]], NAME + "_Crest", scol); T0 = len(lod0.data.polygons); KEEP = {"ArmStrap": 2.2, "ChestPlate": 2.6, "BackPlate": 1.5, "Visor": 1.5, "HelmetShell": 1.3, "Glove": .7, "BootSole": .5, "Undersuit": .9}; lods = [lod0, lod_parts(vis, NAME + "_LOD1", 18000, scol, KEEP), lod_parts(vis, NAME + "_LOD2", 6000, scol, KEEP)]
for o in lods + [crest] + list(pc.values()): arm_mod(o)
hb = {}
_a = _old.index("def socket(name, bone"); _b = _old.index("bp, bX, bY, bZ = BACK_SOCKET"); exec(_old[_a:_b])
socks.append(socket("Socket_Back", "Chest", Vector((0, .3093, 1.3783)), Matrix(((-1, 0, 0), (0, .9985, .0555), (0, -.0555, .9985))))); vl.update()
_Y = Vector((0.45, -0.5, -0.4)).normalized(); _Z = Vector((1, 0, 0)); _Z = (_Z - _Y * _Z.dot(_Y)).normalized(); _M = Matrix((_Y.cross(_Z).normalized(), _Y, _Z)).transposed().to_4x4(); _M.translation = Vector((-.03, 0, -.045)); sr = bpy.data.objects["Socket_Weapon_R"]
for w_ in ("Rifle", "Pistol", "Smg"): e_ = bpy.data.objects.new("Socket_Weapon_R_" + w_, None); scol.objects.link(e_); e_.parent = sr; e_.matrix_basis = _M.inverted() @ Matrix.Rotation(math.radians(90), 4, 'X'); socks.append(e_)
for o in vl.objects: o.select_set(False)
for o in [rig, crest] + lods + socks: o.hide_render = False; o.select_set(True)
vl.objects.active = rig; _a = _old.index("bpy.ops.export_scene.fbx("); _b = _old.index("rel_t = lambda"); path = OUTD + "/" + NAME + ".fbx"; exec(_old[_a:_b])
for o in objs: bpy.data.objects.remove(o, do_unlink=True)
for o in lods + [crest]: o.hide_render = True; o.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "/" + NAME + "_v2.blend", compress=True)
z_ = arr(lod0.data, "vertices", "co", 3)
result = {"lods": [len(o.data.polygons) for o in lods], "crest": len(crest.data.polygons), "pieces": len(pc), "size": (z_.max(0) - z_.min(0)).round(3).tolist(), "zmin": float(z_[:, 2].min()), "cover": round(float(m.mean()), 3), "log": log}
