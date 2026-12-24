# md remake: SK_FP_Arms v2 (first-person arms of the new soldier). Staging only, nothing is written to Assets.
#   args: <cache> <out folder> [res=2048] [ss=2]     env BL_FP_STAGE=mesh (stop before the maps, flat colours) | anim (clips only, reuses the .blend)
# Same bone names and hierarchy, sockets, object and material names, clip names and lengths, texture names and skins as the shipped arms (chr_fp_arms.py).
# The two arm bones have a new bind pose (elbow open) and are re-solved in every clip (fp_arm_solve.py): mesh and clip FBX belong together.
import os, json, sys
if os.environ.get("BL_FP_STAGE") == "anim": bpy.ops.wm.open_mainfile(filepath=SCRIPT_ARGS[1] + "/SK_FP_Arms_v2.blend")
assert "Assets" not in os.environ.get("BL_ART_OUT", "Assets"), "set BL_ART_OUT to a staging folder"
TD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"; RD = TD + "remake/"; AST = TD + "../../Assets/_BattleLife/Art/"
CACHE, OUTD = SCRIPT_ARGS[:2]; RES = int(SCRIPT_ARGS[2]) if len(SCRIPT_ARGS) > 2 else 2048; SS = int(SCRIPT_ARGS[3]) if len(SCRIPT_ARGS) > 3 else 2; STAGE = os.environ.get("BL_FP_STAGE", "all")
_old = open(TD + "chr_player_soldier.py", encoding="utf-8").read(); exec(_old[:_old.index("def bone_dist_matrix")]); scol = coll
for _f in ("_sdf.py", "soldier_parts.py", "_bake.py", "fp_parts.py", "fp_arm_solve.py"): exec(open(RD + _f, encoding="utf-8").read())
NAME = "SK_FP_Arms"; TEXD = OUTD + "/Textures"; os.makedirs(TEXD, exist_ok=True); os.makedirs(CACHE, exist_ok=True); log = {}; result = {}
if STAGE == "anim":                                                                    # clips only: rig, mesh and sockets from the last full build
    vl = bpy.context.view_layer; sc = bpy.context.scene; rig = bpy.data.objects[NAME + "_Rig"]; body_ = bpy.data.objects[NAME]; socks = [o for o in rig.children if o.type == 'EMPTY']; RESTM = {b.name: b.matrix_local.copy() for b in rig.data.bones}
    for x in list(bpy.data.actions): bpy.data.actions.remove(x)
    exec(open(RD + "fp_clips.py", encoding="utf-8").read()); print("RESULT_JSON " + json.dumps(result, default=str), flush=True); os._exit(0)
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
vl = bpy.context.view_layer; sc = bpy.context.scene; sc.render.fps = 30; sc.render.fps_base = 1
# ---------------------------------------------------------------- the shipped rig, read only
def imp(p, anim=False): a = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p, use_anim=anim); return [o for o in bpy.data.objects if o not in a]
old = imp(AST + "Models/Characters/SK_FP_Arms.fbx"); vl.update(); orig = next(o for o in old if o.type == 'ARMATURE'); BO = {b.name: ((orig.matrix_world @ b.matrix_local).normalized(), b.length, b.parent.name if b.parent else None, b.use_deform) for b in orig.data.bones}; SOCK = {n: next(o for o in old if o.name.startswith(n)).matrix_world.copy() for n in ("Socket_Camera", "Socket_Weapon")}
for o in old: bpy.data.objects.remove(o, do_unlink=True)
REST = {n: v[0].copy() for n, v in BO.items()}
BO["Prop_Mag_L"] = BO["Prop_Mag"]; _m = Matrix.Diagonal((-1, 1, 1, 1)); REST["Prop_Mag_L"] = _m @ REST["Prop_Mag"] @ _m                                            # new: magazine bone and gun socket of the left pistol
exec(open(TD + "_bl_fp_grips.py", encoding="utf-8").read()); SOCK["Socket_Weapon_L"] = REST["LeftHand"] @ (_m @ GRIP_R @ _m).inverted() @ Matrix.Rotation(math.pi / 2, 4, 'X')
result["right socket as built from the grip frame, mm off"] = round(1000 * max((((REST["RightHand"] @ GRIP_R.inverted() @ Matrix.Rotation(math.pi / 2, 4, 'X')).normalized() @ Vector(p)) - SOCK["Socket_Weapon"].normalized() @ Vector(p)).length for p in ((0, 0, 0), (.2, 0, 0), (0, .2, 0), (0, 0, .2))), 3)
for sd in ("Left", "Right"): U_, F_, w_, e_ = solve_arm(sd, REST[sd + "Hand"]); REST[sd + "UpperArm"], REST[sd + "LowerArm"] = U_, F_; result["rest wrist / elbow bend " + sd] = [round(w_, 1), round(e_, 1)]
ad_ = bpy.data.armatures.new(NAME + "_Rig"); rig = bpy.data.objects.new(NAME + "_Rig", ad_); scol.objects.link(rig); vl.update(); activate(rig); bpy.ops.object.mode_set(mode='EDIT'); eb = ad_.edit_bones
for n, (M, L, p, df) in BO.items(): b = eb.new(n); b.head = (0, 0, 0); b.tail = (0, L, 0); b.matrix = REST[n]; b.length = {"UpperArm": A_L1, "LowerArm": A_L2}.get(n.replace("Left", "").replace("Right", ""), L); b.use_deform = not n.startswith("Prop_Mag")
for n, (M, L, p, df) in BO.items():
    if p: eb[n].parent = eb[p]; eb[n].use_connect = False
bpy.ops.object.mode_set(mode='OBJECT'); RESTM = {b.name: b.matrix_local.copy() for b in rig.data.bones}
def bone_empty(name, bone, M): e = bpy.data.objects.new(name, None); scol.objects.link(e); e.empty_display_type = 'ARROWS'; e.empty_display_size = .05; e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = bone; vl.update(); e.matrix_world = M; return e
socks = [bone_empty("Socket_Camera", "FP_Root", SOCK["Socket_Camera"]), bone_empty("Socket_Weapon", "RightHand", SOCK["Socket_Weapon"]), bone_empty("Socket_Weapon_L", "LeftHand", SOCK["Socket_Weapon_L"])]; vl.update()
# ---------------------------------------------------------------- pieces: canonical left arm
def base(P): return np.minimum(armc(P) if P[:, 1].min() < .02 else np.full(len(P), 9., F), flesh(P))
def hidden(n):
    if n in ("sleeve", "glove"):
        cov = [forec_f, inner_f] if n == "sleeve" else [bplate_f, knuck_f]
        def g(c, nn):
            k = np.zeros(len(c), bool)
            for f in cov: k |= (f(c + nn * .0022) < -.0004) & (f(c + nn * .0008) < .0002)
            if n == "sleeve": k &= (c[:, 1] > -.262) & (c[:, 1] < -.070); k |= c[:, 1] > -.045
            return k
        return g
    if n == "cuff": return lambda c, nn: farmc(c) < -.0018
    def f(c, nn): d = (armc if n in ("bstrap", "elbow", "estrap", "fore", "inner", "fstrap") else palm if n in ("gstrap", "bplate") else flesh)(c); d2 = (armc if n in ("bstrap", "elbow", "estrap", "fore", "inner", "fstrap") else palm if n in ("gstrap", "bplate") else flesh)(c + nn * .001); return (d < .0014) & (d2 < d - .0005)
    return f
src = {}; TS = .78
for n, (f, p, (lo, hi), h, tris, rule) in FPARTS.items():
    fn = CACHE + "/" + n + ".npz"
    if not os.path.exists(fn): FINE = False; v, q = mesh(f, lo, hi, h); FINE = True; np.savez(fn, v=v, q=q)
    d = np.load(fn); src[n] = low_part(n, d["v"], d["q"], tris * TS, False, scol, hidden(n), None)
NM = list(src); objs = [src[n] for n in NM]
unwrap(objs, {"sleeve": .42, "bstrap": .55, "elbow": .7, "estrap": .5, "fore": .95, "fstrap": .8, "cuff": .85, "inner": 1.1, "glove": 1.25, "gstrap": 1.1, "bplate": 1.5, "knuck": 1.4, "fplates": 1.25}, margin=.0015)
for o in objs: shade(o, False)
def micro(P, s):
    h = np.zeros(len(P), F); w = s == SUIT
    if w.any(): q = P[w]; h[w] = .00010 * noise(q, 460) + .00010 * noise(q, 150)
    w = s == WEB
    if w.any(): q = P[w]; h[w] = .00016 * np.sin((q[:, 0] + q[:, 1] + q[:, 2]) * 2100) * np.sin((q[:, 0] + q[:, 1] - q[:, 2]) * 2100)
    w = s == GLOVE                                                                      # leather: fine pebble over soft wrinkles
    if w.any(): q = P[w]; h[w] = .00011 * np.abs(noise(q, 700)) + .00016 * fbm(q, 170, 2, 3)
    w = s == RUBBER
    if w.any(): h[w] = .00008 * noise(P[w], 900)
    a = (s == ARM_A) | (s == ARM_B) | (s == TRIM)
    if a.any(): q = P[a]; n1 = noise(q * V(1, .25, 1) + .6 * noise(q, 12)[:, None] * .02, 210, 2); h[a] = .000030 * noise(q, 600) - .00012 * (1 - sstep(0, .05, np.abs(n1))) * sstep(.30, .55, noise(q, 22, 7))
    return h
# ---------------------------------------------------------------- canonical left arm -> bind pose, both sides
CAN = {"UpperArm": Matrix.Translation((0, SHY, 0)), "LowerArm": Matrix.Translation((0, ELY, 0)), "Hand": Matrix.Identity(4)}
for fn in FN:
    for j in range(3): R, p, l = CH[fn][0][j]; M = Matrix(R.tolist()).to_4x4(); M.translation = Vector(p.tolist()); CAN[fn + SG[j]] = M
MX = Matrix.Diagonal((-1, 1, 1, 1)); BN_ = list(CAN)
def comp(me):
    """connected component of every vertex"""
    n = len(me.vertices); e = arr(me, "edges", "vertices", 2, np.int32); l = np.arange(n)
    while True:
        m = np.minimum(l[e[:, 0]], l[e[:, 1]]); k = l.copy(); np.minimum.at(k, e[:, 0], m); np.minimum.at(k, e[:, 1], m); k = k[k]
        if (k == l).all(): return l
        l = k
def part_weights(n, co, me):
    rule = FPARTS[n][5]
    if rule != "fplates": return fweights(rule, co)
    ow = fowner(co); c = comp(me); W = {b: np.zeros(len(co), F) for b in BN_}
    for i in np.unique(c): k = c == i; b = np.bincount(ow[k], minlength=15).argmax(); W[FN[b // 3] + SG[b % 3]][k] = 1
    return W
def limit4(W):
    A = np.stack([W.get(b, np.zeros(len(next(iter(W.values()))), F)) for b in BN_], 1); A[A < .02] = 0; o = np.sort(A, 1)[:, -4][:, None]; A[A < o] = 0; return A / np.maximum(A.sum(1, keepdims=True), 1e-9)
def bind(o, sd):
    c = o.copy(); c.data = o.data.copy(); scol.objects.link(c)
    A = limit4(part_weights(o.name, arr(o.data, "vertices", "co", 3), o.data)); me = c.data
    if sd == "Right": mirror_in(c)
    co = arr(me, "vertices", "co", 3); n = np.array([x.vector for x in me.corner_normals], F).reshape(-1, 3); vi = arr(me, "loops", "vertex_index", 1, np.int32)
    T = np.array([np.array((MX @ CAN[b] @ MX if sd == "Right" else CAN[b]) @ REST[sd + b].inverted()) for b in BN_], np.float64); B = np.einsum('vb,bij->vij', A, T); I = np.linalg.inv(B); P = np.einsum('vij,vj->vi', I, np.c_[co, np.ones(len(co))])[:, :3]; nn = np.einsum('vji,vj->vi', B[vi][:, :3, :3], n); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    me.vertices.foreach_set("co", P.astype(F).ravel()); me.update(); me.normals_split_custom_set(nn.tolist()); c.vertex_groups.clear(); [c.vertex_groups.new(name=b) for b in rig.data.bones.keys()]
    for k, b in enumerate(BN_):
        g = c.vertex_groups[sd + b]
        for i in np.nonzero(A[:, k] > 0)[0]: g.add([int(i)], float(A[i, k]), 'REPLACE')
    return c
def mirror_in(o):
    me = o.data; n = np.array([c.vector for c in me.corner_normals], F).reshape(-1, 3, 3); bm = bmesh.new(); bm.from_mesh(me); idx = bm.loops.layers.int.new("li")
    for f in bm.faces:
        for l in f.loops: l[idx] = l.index
    for v in bm.verts: v.co.x = -v.co.x
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); li = np.empty(len(me.loops), np.int32); me.attributes["li"].data.foreach_get("value", li); nn = n.reshape(-1, 3)[li] * V(-1, 1, 1); me.attributes.remove(me.attributes["li"]); me.normals_split_custom_set(nn.tolist())
bnd = [bind(o, sd) for sd in ("Left", "Right") for o in objs]; body_ = join_copy(bnd, NAME, scol)
for o in bnd: bpy.data.objects.remove(o, do_unlink=True)
x = body_.modifiers.new("Armature", 'ARMATURE'); x.object = rig; body_.parent = rig
# ---------------------------------------------------------------- maps
_s = _old.index("SK = {"); _e = _old.index("trim_band ="); exec(_old[_s:_e])
SK["Recruit"]["col"].update({SUIT: (.030, .036, .043), ARM_A: (.15, .18, .080), ARM_B: (.24, .245, .245), FRAME: (.045, .049, .055), RUBBER: (.013, .013, .014), WEB: (.20, .155, .090), TRIM: (.75, .30, .045), GLOVE: (.062, .055, .046)})
exec(open(RD + "fp_maps.py", encoding="utf-8").read())
for o in objs: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "/SK_FP_Arms_v2.blend", compress=True)
exec(open(RD + "fp_clips.py", encoding="utf-8").read())
