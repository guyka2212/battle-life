# md remake: first-person preview frames, driven like ViewModel.cs (idle / walk mix, fire layer, reload layer with 0.12 s fades, HipNudge, kick, aiming in 0.14 s).
#   args: <out folder for frames> <arms folder> <anims fbx> <gun> [tile height=540] [samples=8] [skin] [every nth frame=1]
FP_LIB = True; _a = list(SCRIPT_ARGS); SCRIPT_ARGS = [_a[0] + "/x.png", _a[1], _a[2], _a[3], "", _a[4] if len(_a) > 4 else "540", _a[5] if len(_a) > 5 else "8", "1", _a[6] if len(_a) > 6 else "Recruit"]; NTH = int(_a[7]) if len(_a) > 7 else 1
import os; os.makedirs(_a[0], exist_ok=True); exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/fp_view.py", encoding="utf-8").read())
G_ = _a[3]; SET = CSET.get(G_, "Rifle"); A_ = FP(FPA[1], FPA[2], SKIN); PB = A_.rig.pose.bones; DUALP = SET == "Pistol" and A_.swl is not None; FPS_ = 30; sst = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1, max(0, x)))
def basis(c, t):
    a = A_.acts["A_FP_%s_%s" % (SET, c)]; f0, f1 = a.frame_range; f = min(f1, f0 + t * 30 * A_.k); A_.rig.animation_data_create(); A_.rig.animation_data.action = a; A_.rig.animation_data.action_slot = a.slots[0]; sc.frame_set(int(f), subframe=f - int(f)); return {b.name: b.matrix_basis.decompose()[:2] for b in PB}
def mix(a, b, w): return a if w <= 0 else b if w >= 1 else {n: (a[n][0].lerp(b[n][0], w), a[n][1].slerp(b[n][1], w)) for n in a}
def put(p):
    A_.rig.animation_data.action = None
    for b in PB: l, q = p[b.name]; b.rotation_mode = 'QUATERNION'; b.location, b.rotation_quaternion, b.scale = l, q, (1, 1, 1)
    bpy.context.view_layer.update()
RL = 54 if SET == "Pistol" else 60; DET, ATT = (12, 41) if SET == "Pistol" else (13, 46); LEN = {k: (A_.acts["A_FP_%s_%s" % (SET, k)].frame_range[1] - A_.acts["A_FP_%s_%s" % (SET, k)].frame_range[0]) / 30 / A_.k for k in ("Idle", "Walk", "Fire", "Reload")}
A_.gun(G_, "", 0); GS = [(G_, A_.sw, "Prop_Mag")] + ([(G_ + "|L", A_.swl, "Prop_Mag_L")] if DUALP else []); MAGR = {}
def gunm(g, sw): l, q, _ = sw.matrix_world.decompose(); return Matrix.Translation(l) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((*A_.rest[g][1], 1))
def isroot(o): return o.parent is None or o.type == 'MESH'
def place(riding):
    for g, sw, prop in GS:
        M = gunm(g, sw); rel = A_.rest[g][0]
        for o, r in rel:
            if o.name.split(".")[0].endswith("_Mag") and riding: o.matrix_world = A_.rig.matrix_world @ PB[prop].matrix @ MAGR[g]
            elif isroot(o) or o.name.startswith("Socket_ADS"): o.matrix_world = M @ r
    bpy.context.view_layer.update()
put(basis("Reload", DET / 30))
for g, sw, prop in GS: r = next(r for o, r in A_.rest[g][0] if o.name.split(".")[0].endswith("_Mag")); MAGR[g] = (A_.rig.matrix_world @ PB[prop].matrix).inverted() @ gunm(g, sw) @ r
# script of the clip: seconds -> events
SHOTS = {"Pistol": [1.0 + i * 60 / 380 for i in range(6)] + [5.55 + i * .24 for i in range(4)], "Rifle": [1.0 + i * .1 for i in range(6)] + [6.1 + i * .1 for i in range(5)]}["Pistol" if SET == "Pistol" else "Rifle"]
RT0 = 2.3; RT1 = RT0 + (1.3 if SET == "Pistol" else LEN["Reload"]); WALK = (RT1 + .15, RT1 + 1.15) if SET == "Pistol" else (RT1 + .15, RT1 + .95); ADST = (RT1 + 1.35, RT1 + 2.9) if SET == "Pistol" else (RT1 + 1.1, RT1 + 2.6); END = ADST[1] + .5
if SET != "Pistol": SHOTS = SHOTS[:6] + [ADST[0] + .4 + i * .1 for i in range(5)]
else: SHOTS = SHOTS[:6] + [ADST[0] + .4 + i * .2 for i in range(4)]
EQ = "A_FP_%s_Equip" % SET in A_.acts and SET == "Pistol"
walk = rel_ = ads = 0.; wt = 0.; n = 0
for i in range(int(END * FPS_)):
    t = i / FPS_; dt = 1 / FPS_; on = WALK[0] < t < WALK[1]; walk = min(1, walk + dt * 5) if on else max(0, walk - dt * 5); wt += dt * 1.25; rl = RT0 <= t < RT1; rel_ = min(1, rel_ + dt / .12) if rl else max(0, rel_ - dt / .12); aim = ADST[0] < t < ADST[1]; ads = min(1, ads + dt / .14) if aim else max(0, ads - dt / .14)
    if i % NTH: continue
    p = mix(basis("Idle", t % LEN["Idle"]), basis("Walk", wt % LEN["Walk"]), walk); past = [s for s in SHOTS if s <= t]; ks = 0
    if past:
        s = t - past[-1]; hand = (len(past) - 1) % 2; c = ("Fire_L" if hand else "Fire_R") if DUALP else "Fire"; w = 1 if s < LEN["Fire"] else max(0, 1 - (s - LEN["Fire"]) / .08); ks = max(0, 1 - 9 * s)
        if w: p = mix(p, basis(c, s), w)
    if rel_ > 0: pr = min(1, max(0, (t - RT0) / (RT1 - RT0))); p = mix(p, basis("Reload", pr * LEN["Reload"]), rel_)
    if EQ and t < .5: p = mix(basis("Equip", t), p, sst((t - .4) / .1))
    put(p); fr = (t - RT0) / (RT1 - RT0) * RL if rl else -1; place(DET <= fr < ATT); A_.hip(G_, (.006 * math.sin(t * 9) * walk, .005 * abs(math.cos(t * 9)) * walk)); H = cam.matrix_world.copy(); k = sst(ads)
    if k > 0: A_.ads(G_); D = cam.matrix_world.copy(); l = H.translation.lerp(D.translation, k); q = H.to_quaternion().slerp(D.to_quaternion(), k); cam.matrix_world = Matrix.Translation(l) @ q.to_matrix().to_4x4()
    cam.data.angle_y = math.radians(78 + (AFOV.get(G_, 52) - 78) * k); ka = .35 + .65 * k; cam.matrix_world = cam.matrix_world @ Matrix.Rotation(math.radians(-4 * ks * ka), 4, 'X').inverted() @ Matrix.Translation((0, 0, -.04 * ks * ka)) if ks else cam.matrix_world
    im = render(TH); g = bpy.data.images.new("o", im.shape[1], im.shape[0]); g.pixels.foreach_set(im.ravel()); g.filepath_raw = _a[0] + "/f%04d.png" % n; g.file_format = 'PNG'; g.save(); bpy.data.images.remove(g); n += 1
result = {"frames": n, "seconds": round(END, 2), "reload": [RT0, round(RT1, 2)], "aim": [round(x, 2) for x in ADST]}
