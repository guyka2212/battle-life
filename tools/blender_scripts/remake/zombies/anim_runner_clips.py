# md remake: the Runner's poses (exec'd by anim_runner.py). Front -Y, his left +X, up +Z. pitch + = forward, roll + = towards his left, yaw + = turned to his left.
ONLY = set(SCRIPT_ARGS[3].split(",")) if len(SCRIPT_ARGS) > 3 and SCRIPT_ARGS[3] else None
S = Solver(rig, Matrix(), Matrix()); S.err = {}; HIP = S.h["Hips"]; SD = (("Left", "L", 1), ("Right", "R", -1)); R3 = lambda M: M.to_3x3()
ARM = {}
for sd, k, sg in SD:
    a, b, c = S.h[sd + "UpperArm"], S.h[sd + "LowerArm"], S.h[sd + "Hand"]; g = (c - b).normalized(); n0 = (b - a).cross(c - b).normalized(); p = Vector((-sg, .25, 0)); p = (p - g * p.dot(g)).normalized(); ARM[sd] = dict(n0=n0, g=g, p=p, ax=g.cross(p))
# ---- the body mesh, skinned here in numpy: floor contact is measured on the real vertices, not guessed from joints
_m = LODS["0"]; V0 = np.array([(_m.matrix_world @ v.co)[:] for v in _m.data.vertices]); BN = [b.name for b in S.B]; gi = {g.index: BN.index(g.name) for g in _m.vertex_groups if g.name in BN}; WI = np.zeros((len(V0), 4), int); WW = np.zeros((len(V0), 4))
for i, v in enumerate(_m.data.vertices):
    for j, g in enumerate(sorted(v.groups, key=lambda g: -g.weight)[:4]): WI[i, j] = gi[g.group]; WW[i, j] = g.weight
WW /= WW.sum(1, keepdims=True); DOM = WI[:, 0]; V0h = np.c_[V0, np.ones(len(V0))]
def skin(M): T = np.array([np.array(M[b] @ S.ri[b]) for b in BN]); return (np.einsum('nkij,nj->nki', T[WI], V0h)[..., :3] * WW[..., None]).sum(1)
def low(P, *keys): k = [i for i, b in enumerate(BN) if any(q in b for q in keys)]; return float(P[np.isin(DOM, k), 2].min())
def zarm(M, sd, W, pole, palm, flex, side):
    A = ARM[sd]; up, lo, ha = sd + "UpperArm", sd + "LowerArm", sd + "Hand"; H = M[up].translation.copy(); W2, g = S.limb(M, up, lo, ha, H, Vector(W), Vector(pole), A["n0"], -1, "arm" + sd[0]); Q = R3(M[lo]) @ R3(S.rest[lo]).transposed(); p = Q @ A["p"]; h = Vector(palm); h = h - g * h.dot(g); tw = math.degrees(math.atan2(g.dot(p.cross(h)), p.dot(h))); tw = min(95, max(-95, tw))
    M[lo] = mat(Matrix.Rotation(rad(tw * .5), 3, g) @ R3(M[lo]), M[lo].translation); M[ha] = mat(Matrix.Rotation(rad(tw), 3, g) @ Q @ Matrix.Rotation(rad(flex), 3, A["ax"]) @ Matrix.Rotation(rad(side), 3, A["p"]) @ R3(S.rest[ha]), W2); E = M[lo].translation; S.stat.setdefault("elbow" + sd[0], []).append(math.degrees((H - E).angle(W2 - E))); S.stat.setdefault("twist" + sd[0], []).append(tw)
def pose(P):
    """P: hip (x, y, z offset), hrot (pitch, roll, yaw), spine (pitch, roll, yaw), head (world pitch, roll, yaw; or headL = relative to the torso), clavL/R, handL/R (point in the torso's rest space, or world with wL/wR = 1), poleL/R, palmL/R, wristL/R (flex, side), feet {side: (A, R, toe)}, kneeL/R"""
    M = {}; p, r, y = P["hrot"]; Rh = Rz(y) @ Ry(r) @ Rx(p); M["Hips"] = mat(Rh @ R3(S.rest["Hips"]), HIP + Vector(P["hip"])); X = lambda nm: R3(M[nm]) @ R3(S.rest[nm]).transposed(); p, r, y = P["spine"]
    M["Spine"] = mat(X("Hips") @ Rz(y) @ Ry(r) @ Rx(p) @ R3(S.rest["Spine"]), S.carry("Hips", M, "Spine").translation); M["Chest"] = S.carry("Spine", M, "Chest"); C = X("Chest"); Cw = M["Chest"] @ S.ri["Chest"]; p, r, y = P["head"]; Hw = Rz(y) @ Rx(p) @ Ry(r); w = P.get("headL", 0.)
    if w: Hw = Hw.to_quaternion().slerp((C @ Hw).to_quaternion(), w).to_matrix()
    M["Neck"] = mat(C.to_quaternion().slerp(Hw.to_quaternion(), .5).to_matrix() @ R3(S.rest["Neck"]), S.carry("Chest", M, "Neck").translation); M["Head"] = mat(Hw @ R3(S.rest["Head"]), S.carry("Neck", M, "Head").translation)
    for sd, k, sg in SD:
        f, u = P.get("clav" + k, (0, 0)); M[sd + "Shoulder"] = mat(C @ Rz(-sg * f) @ Ry(-sg * u) @ R3(S.rest[sd + "Shoulder"]), S.carry("Chest", M, sd + "Shoulder").translation); M[sd + "UpperArm"] = S.carry(sd + "Shoulder", M, sd + "UpperArm"); h = Vector(P["hand" + k]); w = P.get("w" + k, 0.); W = (Cw @ Vector(P.get("handc" + k, h))).lerp(h, w); pl, pm = Vector(P["pole" + k]), Vector(P["palm" + k]); wp = P.get("wp" + k, 0.)
        zarm(M, sd, W, (C @ pl).lerp(pl, wp), (C @ pm).lerp(pm, wp), *P["wrist" + k])
        A, R, toe = P["feet"][sd]; Hj = (M["Hips"] @ S.ri["Hips"]) @ S.h[sd + "UpperLeg"]; W2, g = S.limb(M, sd + "UpperLeg", sd + "LowerLeg", sd + "Foot", Hj, A, P["knee" + k], Vector((1, 0, 0)), -1, "leg" + k); M[sd + "Foot"] = mat(R @ R3(S.rest[sd + "Foot"]), W2); c = S.h[sd + "Toes"] - S.h[sd + "Foot"]; M[sd + "Toes"] = mat(R @ Rx(-toe) @ R3(S.rest[sd + "Toes"]), W2 + R @ c); K = M[sd + "LowerLeg"].translation; S.stat.setdefault("knee" + k, []).append(math.degrees((Hj - K).angle(W2 - K)))
    return M
FV = {sd: (np.array([sd + "Foot" == BN[d] or sd + "Toes" == BN[d] for d in DOM])) for sd, _, _ in SD}
def solelow(sd, A, R, toe):
    """lowest point of the foot's real mesh when the ankle is at A"""
    k = FV[sd]; c = S.h[sd + "Toes"] - S.h[sd + "Foot"]; Tf = mat(R, A) @ Matrix.Translation(-S.h[sd + "Foot"]); Tt = mat(R @ Rx(-toe), A + R @ c) @ Matrix.Translation(-S.h[sd + "Toes"]); tz = np.array([[x for x in T[2]] for T in (Tf, Tt)]); w = np.where(np.array(BN)[WI[k]] == sd + "Toes", WW[k], 0).sum(1); return float(((1 - w) * (V0h[k] @ tz[0]) + w * (V0h[k] @ tz[1])).min())
def sit(sd, F, on=1.): A, R, toe = F; return A - Vector((0, 0, on * solelow(sd, A, R, toe))), R, toe
CL = {}
HC = Hands(ST + "/SK_Zombie_Runner_v2.blend", ["ZP_Shorts", "ZP_Singlet"], dict(L=["ZP_Hand_L", "ZP_Nails_L"], R=["ZP_Hand_R", "ZP_Nails_R"])); GAP = (.006, .004); HOFF = {}          # wanted distance of a hand to shorts and shirt, metres
TS = lambda M: {b: np.array(M[b] @ S.ri[b]) for b in BN}
def clear_hands(name, fn, n, loop):
    """moves the hand sideways out of the clothes: per frame the smallest shift that clears, then a smooth curve over those, so the swing keeps its shape"""
    N = n if loop else n + 1; off = {}; Q = [fn(i) for i in range(N)]
    for k, sg in (("L", 1), ("R", -1)):
        need = np.zeros(N)
        for i, q in enumerate(Q):
            T = TS(pose(q)); cl = HC.cloth(T); o = 0.
            while True:
                g = HC.gap(T, k, cl)
                if (g[0] >= GAP[0] and g[1] >= GAP[1]) or o > .22: break
                o += min(.010, max(.003, .7 * max(GAP[0] - g[0], GAP[1] - g[1]))); h = q["hand" + k]; T = TS(pose({**q, "hand" + k: (h[0] + sg * o, h[1], h[2])}))
            need[i] = o
        w = max(3, round(.10 * FPS)); ix = np.arange(N); pick = lambda j: need[j % N] if loop else need[np.clip(j, 0, N - 1)]; mx = np.max([pick(ix + d) for d in range(-w, w + 1)], 0)
        if loop: mx = np.maximum(mx, .45 * mx.max())
        kr = np.hanning(2 * w + 3)[1:-1]; kr /= kr.sum(); g_ = (lambda j: mx[j % N]) if loop else (lambda j: mx[np.clip(j, 0, N - 1)]); off[k] = sum(kr[d + w] * g_(ix + d) for d in range(-w, w + 1))
        if not loop: e = np.minimum(ix, N - 1 - ix); off[k] = np.where(need[0] + need[-1] < 1e-6, off[k] * np.clip(e / 4, 0, 1), off[k])
    HOFF[name] = off; result[name + " hand moved out, mm"] = {k: [round(v.min() * 1000), round(v.max() * 1000)] for k, v in off.items()}
    def out(i): q = dict(Q[i % N if loop else i]); [q.__setitem__("hand" + k, (q["hand" + k][0] + sg * float(off[k][i % N if loop else i]), *q["hand" + k][1:])) for k, sg in (("L", 1), ("R", -1))]; return q
    return out
def clip(name, n, fn, loop, meta):
    if ONLY and name[9:] not in ONLY and not (name[9:] == "Idle" and ONLY & {"Attack", "Hit", "Death"}): return
    if name not in ("A_Zombie_Death", "A_Zombie_Walk"): fn = clear_hands(name, fn, n, loop)
    S.err = {}; S.stat = {}; fr = [pose(fn(i % n if loop else i)) for i in range(n + 1)]; CL[name] = dict(n=n, M=fr, basis=[S.basis(M) for M in fr], meta=dict(loop=loop, **meta)); lo = [low(P, "Foot", "Toes") for P in map(skin, fr)]; al = [float(skin(M)[:, 2].min()) for M in fr[::2]]
    result[name] = dict(reach_mm={k: round(v * 1000, 1) for k, v in S.err.items()}, ranges={k: [round(min(v)), round(max(v))] for k, v in S.stat.items()}, lowest_mm=[round(min(al) * 1000), round(max(al) * 1000)], feet_mm=[round(min(lo) * 1000), round(max(lo) * 1000)])
def lag(x, T, f, z=.45):
    """dead weight: periodic signal through a spring (f Hz, damping z), exact loop because it is done per harmonic"""
    x = np.asarray(x, float); w = np.fft.rfftfreq(len(x), T / len(x)); return np.fft.irfft(np.fft.rfft(x) * (f * f / (f * f - w * w + 2j * z * f * w)), len(x))
# ====================================================================== RUN: 0.5 s stride at 5.2 m/s, two flight phases, leaning far forward. Left arm claws ahead, the broken right arm flails.
# The take keeps the name A_Zombie_Walk: it is the movement clip the game looks for on every zombie.
T, V, NR = .5, 5.2, 30; tt = np.arange(NR) / NR
GS = {"Right": dict(u0=0., u1=.29, x=-.060, yf=-.36, strike=3, off=62, a1=.10, a2=.34, yaw=-5), "Left": dict(u0=.50, u1=.78, x=.066, yf=-.34, strike=3, off=58, a1=.10, a2=.34, yaw=8)}
RN = Walker(S, T, V, GS, dict(keys=[(.26, .16, .40, -100, .012), (.56, .66, .43, -62, .010), (.82, 1.07, .20, -8, 0)], damp=(.55, .8)))
def run_curves():
    c = lambda ph, k=1: np.cos(TAU * (k * tt - ph)); d = {}; b = lambda t0, w: np.array([bump(t, t0, w) for t in tt])
    d["x"] = -.016 * c(.14); d["y"] = .012 * c(.30, 2); d["z"] = -.088 - .036 * c(.285, 2) - .010 * b(.64, .10); d["hp"] = 15 + 3.5 * c(.30, 2); d["hr"] = 5 * c(.14) - 3 * b(.64, .09); d["hy"] = 11 * c(.98)
    d["sp"] = 7 + 4.5 * lag(c(.30, 2), T, 9); d["sr"] = -9 * lag(c(.14), T, 6) - 3; d["sy"] = -29 * lag(c(.98), T, 9)
    d["hdp"] = -4 + 6 * lag(c(.32, 2), T, 6, .3) + 2.5 * c(.2, 3); d["hdr"] = 9 * lag(c(.2), T, 4, .35) + 4 * c(.65, 2) + 3; d["hdy"] = 7 * lag(c(.7), T, 5) - 4 * c(.1, 3)
    d["ly"] = -.13 * lag(c(.02), T, 7) - .045 * c(.55, 2); d["lz"] = .10 * lag(c(.86), T, 6) + .035 * c(.4, 2); d["lx"] = .05 * c(.25); d["lw"] = 8 + 40 * lag(c(.28), T, 5, .35); d["ls"] = 12 * c(.6)
    d["rk"] = lag(c(.52), T, 7, .4); d["rx"] = c(.30); d["rw"] = 6 + 46 * lag(c(.86), T, 4.5, .3); d["rs"] = 14 * lag(c(.4), T, 5); return d
RC = run_curves()
def planted(sd, t):
    """planted: the sole exactly on the floor. In the air: the corrections of toe-off and landing fade out, never below the floor"""
    q = GS[sd]; dur = q["u1"] - q["u0"]; k = ((t - q["u0"]) % 1) / dur
    if k <= 1: return sit(sd, RN.stance(sd, k))
    b = (k - 1) * dur / (1 - dur); A, R, toe, _ = RN(sd, t); f = lambda k: solelow(sd, *RN.stance(sd, k)); A = A - Vector((0, 0, f(1) * (1 - smooth(b / .4)) + f(0) * smooth((b - .6) / .4))); return A - Vector((0, 0, min(0, solelow(sd, A, R, toe) - .012 * math.sin(math.pi * b)))), R, toe
def run(i):
    q = {k: float(v[i]) for k, v in RC.items()}; t = i / NR; k = q["rk"]                      # rk: +1 = right hand in front, -1 = behind
    return dict(hip=(q["x"], q["y"], q["z"]), hrot=(q["hp"], q["hr"], q["hy"]), spine=(q["sp"], q["sr"], q["sy"]), head=(q["hdp"], q["hdr"], q["hdy"]), clavL=(14 - 5 * q["ly"] / .13, 8), clavR=(6 * k, 5 - 3 * k),
        handL=(.205 + q["lx"], -.655 + q["ly"], 1.475 + q["lz"]), poleL=(.75, .25, -.70), palmL=(-.35, -.25, -1), wristL=(q["lw"], q["ls"]), handR=(-.315 - .045 * q["rx"], -.115 - .30 * k, 1.175 + .125 * k + .05 * k * k), poleR=(-.62, .85, -.25), palmR=(.75, -.10, -.65), wristR=(q["rw"], q["rs"]),
        feet={sd: planted(sd, t) for sd in ("Left", "Right")}, kneeL=Rz(7) @ Vector((0, -1, .12)), kneeR=Rz(-6) @ Vector((0, -1, .12)))
clip("A_Zombie_Walk", NR, run, True, dict(speed=V, contacts=dict(left=[GS["Left"]["u0"], GS["Left"]["u1"]], right=[0., GS["Right"]["u1"]])))
# ====================================================================== standing base: a sprinter's crouch, one foot ahead on the ball of the back foot, left claw up, the broken right arm hangs
def footp(sd, x, y, pitch, yaw, lift=0.): F = sit(sd, S.foot(sd, x, y, pitch, yaw, pivot="ball" if pitch < 0 else "heel" if pitch > 0 else "flat", toe=max(0, -pitch))); return F[0] + Vector((0, 0, lift)), F[1], F[2]
BASE = dict(hip=(-.012, .020, -.085), hrot=(15, 2, -9), spine=(12, -5, 6), head=(-3, -5, 5), clavL=(6, 5), clavR=(2, -2), handL=(.290, -.470, 1.270), poleL=(.55, .45, -.80), palmL=(-.45, -.20, -1), wristL=(24, 0), handR=(-.345, -.190, .865), poleR=(-.75, .75, -.05), palmR=(.90, .15, -.25), wristR=(14, 6), fL=(.150, -.185, 0, 9, 0), fR=(-.150, .125, -20, -15, 0))
def build(q): q = dict(q); q["feet"] = {"Left": footp("Left", *q.pop("fL")), "Right": footp("Right", *q.pop("fR"))}; q["kneeL"], q["kneeR"] = q.get("kneeL", Rz(9) @ Vector((0, -1, .10))), q.get("kneeR", Rz(-13) @ Vector((0, -1, .10))); return q
add = lambda a, b: tuple(x + y for x, y in zip(a, b))
def offs(keys, cls=Spline): return {k: cls(v) for k, v in keys.items()}
def plus(O, t, B=BASE): q = dict(B); [q.__setitem__(k, add(q[k], np.atleast_1d(f(t)))) for k, f in O.items()]; return q
# ====================================================================== IDLE: 2.4 s. He cannot stand still: panting (three short breaths), weight from foot to foot, the head snaps round twice as if he heard something, the left claws open and close
NI = 144; ti = np.arange(NI) / NI; TI = 2.4
def idle_curves():
    c = lambda ph, k=1: np.cos(TAU * (k * ti - ph)); br = c(0, 3); sw = c(.15) + .35 * c(.5, 2); j1 = np.array([bump(t, .32, .040) for t in ti]); j2 = np.array([bump(t, .74, .046) for t in ti]); tw = np.array([bump(t, .315, .018) - .6 * bump(t, .355, .020) + .8 * bump(t, .735, .018) - .5 * bump(t, .775, .022) for t in ti]); d = {}
    d["hip"] = (.022 * sw, .010 * c(.35), -.008 - .008 * c(.1, 3) - .010 * j2); d["hrot"] = (1.5 * c(.4), -2.0 * sw, 3 * c(.2)); d["spine"] = (-2.6 * lag(br, TI, 2.4) + 2 * c(.6), 4 * lag(sw, TI, 1.5) + 2 * tw, 4 * c(.45) + 3 * lag(tw, TI, 4)); d["head"] = (2.0 * lag(br, TI, 1.6) - 4 * j1 + 3 * j2, 5 * lag(sw, TI, 1.) + 12 * j1 - 10 * j2, 24 * lag(j1, TI, 5) - 26 * lag(j2, TI, 5) + 3 * tw)
    up = 5 * lag(br, TI, 2.2); d["clavL"] = (-.3 * up, up); d["clavR"] = (-.3 * up, .8 * up); d["handL"] = (.010 * c(.2), .022 * lag(c(.3), TI, 1.4) - .008 * c(0, 3), .016 * lag(br, TI, 1.8) + .012 * tw); d["handR"] = (-.010 * lag(sw, TI, 1.), .034 * lag(c(.35), TI, .9) + .012 * lag(tw, TI, 3), .010 * lag(br, TI, 1.8)); d["wristL"] = (12 * lag(c(.5, 2) + .5 * c(.1, 3), TI, 2.4), 5 * c(.15)); d["wristR"] = (8 * lag(c(.4) + .5 * tw, TI, 1.6), 5 * c(.6)); return d
IC = idle_curves()
clip("A_Zombie_Idle", NI, lambda i: build({**BASE, **{k: add(BASE[k], [float(x[i]) for x in v]) for k, v in IC.items()}}), True, {})
IDLE0 = {**BASE, **{k: add(BASE[k], [float(x[0]) for x in v]) for k, v in IC.items()}}
if "A_Zombie_Idle" in HOFF: IDLE0.update({"hand" + k: (IDLE0["hand" + k][0] + sg * float(HOFF["A_Zombie_Idle"][k][0]), *IDLE0["hand" + k][1:]) for k, sg in (("L", 1), ("R", -1))})
# ====================================================================== ATTACK: 1.0 s. He drops into a crouch, both claws go up and out (0.24 s of warning), then he throws himself forward onto the left foot and rakes both hands down through the target at 0.40 s, the broken right one a little late; he tears back and is up again
HITT = .40
AT = offs(dict(hip=[(0, (0, 0, 0)), (.20, (-.010, .100, -.085)), (.25, (-.008, .095, -.090)), (.40, (.015, -.430, -.095)), (.52, (.018, -.480, -.140)), (.74, (.008, -.210, -.060)), (1.0, (0, 0, 0))],
    hrot=[(0, (0, 0, 0)), (.20, (-5, -3, 12)), (.25, (-5, -3, 12)), (.40, (2, 0, 4)), (.52, (8, 0, 2)), (.74, (4, 0, 1)), (1.0, (0, 0, 0))], spine=[(0, (0, 0, 0)), (.21, (-20, 7, 8)), (.26, (-20, 7, 8)), (.41, (-4, 0, -6)), (.54, (7, 3, -8)), (.76, (4, 1, -3)), (1.0, (0, 0, 0))],
    head=[(0, (0, 0, 0)), (.20, (-6, 6, -20)), (.40, (-4, 3, -4)), (.52, (9, -9, -8)), (.62, (-3, 7, 6)), (.78, (-2, -2, -2)), (1.0, (0, 0, 0))], clavL=[(0, (0, 0)), (.22, (-14, 20)), (.40, (14, 8)), (.56, (10, -6)), (1.0, (0, 0))], clavR=[(0, (0, 0)), (.23, (-12, 24)), (.42, (16, 12)), (.58, (12, -4)), (1.0, (0, 0))],
    handL=[(0, (0, 0, 0)), (.12, (.150, .140, .180)), (.22, (.230, .420, .390)), (.27, (.225, .420, .395)), (.34, (.080, .060, .370)), (.40, (-.100, -.120, .435)), (.48, (-.070, -.150, .300)), (.60, (.020, -.080, -.040)), (.80, (.030, -.010, -.030)), (1.0, (0, 0, 0))],
    handR=[(0, (0, 0, 0)), (.12, (-.140, -.090, .330)), (.23, (-.210, .230, .660)), (.28, (-.205, .230, .665)), (.36, (-.090, -.160, .700)), (.41, (.170, -.425, .895)), (.50, (.120, -.430, .660)), (.63, (-.020, -.300, .260)), (.82, (-.040, -.110, .080)), (1.0, (0, 0, 0))],
    poleL=[(0, (0, 0, 0)), (.24, (.15, .10, -.15)), (.40, (.10, -.30, 1.05)), (.60, (0, 0, .4)), (1.0, (0, 0, 0))], poleR=[(0, (0, 0, 0)), (.24, (-.15, -.30, -.30)), (.44, (0, -.70, .75)), (.66, (0, -.2, .3)), (1.0, (0, 0, 0))], palmL=[(0, (0, 0, 0)), (.23, (.30, -.70, .30)), (.40, (.05, .20, .10)), (.55, (-.4, .5, .3)), (1.0, (0, 0, 0))], palmR=[(0, (0, 0, 0)), (.24, (-.90, -1.1, 0)), (.42, (-.60, .05, -.75)), (.58, (-.2, .3, -.5)), (1.0, (0, 0, 0))],
    wristL=[(0, (0, 0)), (.22, (14, 0)), (.30, (-4, 0)), (.42, (14, 0)), (.55, (26, 0)), (1.0, (0, 0))], wristR=[(0, (0, 0)), (.23, (26, 0)), (.32, (4, 0)), (.45, (22, 0)), (.58, (24, 0)), (1.0, (0, 0))],
    fL=[(0, (0, 0, 0, 0, 0)), (.19, (0, 0, 0, 0, 0)), (.29, (.004, -.300, 0, -3, .110)), (.39, (.006, -.500, 0, -4, 0)), (.60, (.006, -.500, 0, -4, 0)), (.73, (.004, -.250, 0, -2, .075)), (.87, (0, 0, 0, 0, 0)), (1.0, (0, 0, 0, 0, 0))], fR=[(0, (0, 0, 0, 0, 0)), (.24, (0, 0, 8, 0, 0)), (.40, (0, 0, -26, 0, 0)), (.56, (0, 0, -30, 0, 0)), (.80, (0, 0, 0, 0, 0)), (1.0, (0, 0, 0, 0, 0))]), Mono)
clip("A_Zombie_Attack", 60, lambda i: build(plus(AT, i / FPS, IDLE0)), False, dict(hit_second=HITT))
if "A_Zombie_Attack" in CL: M = CL["A_Zombie_Attack"]["M"]; P = [skin(m) for m in M]; result["claws: reach in front of the origin m, height m, per frame"] = {i: [(round(-float(P[i][k, 1].min()), 2), round(float(P[i][k, 2].mean()), 2)) for k in [np.array([BN[d] == h for d in DOM])]][0] for h in ("LeftHand",) for i in range(20, 34, 2)}; L_, R_ = [np.array([BN[d] in (h + "Hand", h + "LowerArm") for d in DOM]) for h in ("Left", "Right")]; result["claws: closest distance to each other, mm, per frame"] = {i: int(1000 * min(np.linalg.norm(P[i][L_][:, None] - P[i][R_][None], axis=2).min(1))) for i in range(20, 50, 2)}; result["right claw"] = {i: (round(-float(P[i][k, 1].min()), 2), round(float(P[i][k, 2].mean()), 2)) for k in [np.array([BN[d] == "RightHand" for d in DOM])] for i in range(20, 34, 2)}
# ====================================================================== HIT: 0.4 s. He is light: the whole torso whips round, the broken arm flies out, one knee gives
AH = offs(dict(hip=[(0, (0, 0, 0)), (.07, (.012, .055, -.030)), (.20, (.004, .030, -.045)), (.4, (0, 0, 0))], hrot=[(0, (0, 0, 0)), (.07, (-9, 3, -11)), (.22, (3, -1, 3)), (.4, (0, 0, 0))], spine=[(0, (0, 0, 0)), (.07, (-19, 8, -20)), (.22, (6, -4, 6)), (.4, (0, 0, 0))], head=[(0, (0, 0, 0)), (.045, (9, -6, 5)), (.12, (-22, 15, -14)), (.25, (8, -7, 6)), (.4, (0, 0, 0))],
    handL=[(0, (0, 0, 0)), (.10, (.130, .060, .150)), (.24, (-.015, .020, -.030)), (.4, (0, 0, 0))], handR=[(0, (0, 0, 0)), (.11, (-.140, -.060, .180)), (.26, (.010, .040, 0)), (.4, (0, 0, 0))], wristL=[(0, (0, 0)), (.07, (18, 0)), (.16, (-30, 0)), (.4, (0, 0))], wristR=[(0, (0, 0)), (.08, (20, 0)), (.18, (-30, 0)), (.4, (0, 0))], clavL=[(0, (0, 0)), (.08, (-10, 10)), (.4, (0, 0))], clavR=[(0, (0, 0)), (.08, (9, 9)), (.4, (0, 0))]), Mono)
clip("A_Zombie_Hit", 24, lambda i: build(plus(AH, i / FPS, IDLE0)), False, {})
# ====================================================================== DEATH: 1.5 s. His own speed kills him: the legs fold under him, he dives onto chest and face (0.50 s), skids, the lower legs whip up behind him and drop
ND = 90; b0 = IDLE0; D = {k: Mono(v) for k, v in dict(
    hip=[(0, b0["hip"]), (.08, (0, -.030, -.150)), (.22, (.010, -.190, -.330)), (.36, (.020, -.440, -.600)), (.48, (.030, -.680, -.820)), (.60, (.030, -.860, -.800)), (.76, (.040, -.960, -.840)), (.95, (.040, -.985, -.845)), (1.5, (.040, -.985, -.845))],
    hrot=[(0, b0["hrot"]), (.10, (19, 4, -12)), (.24, (38, 6, -12)), (.36, (62, 7, -11)), (.48, (86, 6, -10)), (.60, (91, 4, -10)), (.78, (87, 4, -10)), (1.5, (87, 4, -10))], spine=[(0, b0["spine"]), (.08, (4, -2, -4)), (.24, (17, -7, 4)), (.40, (4, -3, 4)), (.54, (-11, 0, 3)), (.72, (-6, 0, 2)), (1.5, (-6, 0, 2))],
    head=[(0, b0["head"]), (.05, (12, -8, 8)), (.14, (-16, 8, -4)), (.28, (6, 2, 6)), (.42, (-20, 0, 20)), (.54, (-48, 0, 32)), (.64, (-45, 0, 35)), (.76, (-50, 0, 38)), (1.5, (-50, 0, 38))], headL=[(0, 0), (.12, 0), (.36, 1), (1.5, 1)],
    clavL=[(0, b0["clavL"]), (.10, (-8, 14)), (.34, (12, 10)), (.54, (8, 14)), (1.5, (8, 14))], clavR=[(0, b0["clavR"]), (.10, (-8, 12)), (.40, (0, 0)), (1.5, (0, 0))],
    handcL=[(0, b0["handL"]), (.14, (.46, -.44, 1.36)), (.36, (.40, -.56, 1.50)), (1.5, (.40, -.56, 1.50))], handcR=[(0, b0["handR"]), (.14, (-.56, -.26, 1.06)), (.38, (-.56, -.18, 1.02)), (1.5, (-.50, -.10, .95))],
    handL=[(0, (.40, -1.40, .50)), (.26, (.40, -1.40, .40)), (.46, (.44, -1.62, .050)), (.62, (.46, -1.80, .050)), (.80, (.46, -1.88, .050)), (.95, (.46, -1.90, .050)), (1.5, (.46, -1.90, .050))], handR=[(0, (-.55, -.70, .50)), (.30, (-.55, -.80, .40)), (.52, (-.56, -.96, .060)), (.70, (-.56, -1.12, .050)), (.95, (-.56, -1.18, .050)), (1.5, (-.56, -1.18, .050))], wL=[(0, 0), (.20, 0), (.44, 1), (1.5, 1)], wR=[(0, 0), (.26, 0), (.52, 1), (1.5, 1)], wpL=[(0, 0), (.20, 0), (.44, 1), (1.5, 1)], wpR=[(0, 0), (.26, 0), (.52, 1), (1.5, 1)],
    poleL=[(0, b0["poleL"]), (.24, (.9, .3, .1)), (.48, (1, .15, .35)), (1.5, (1, .15, .30))], poleR=[(0, b0["poleR"]), (.26, (-.9, .4, .1)), (.52, (-1, -.2, .35)), (1.5, (-1, -.2, .30))], palmL=[(0, b0["palmL"]), (.24, (-.3, -.3, -1)), (.46, (0, 0, -1)), (1.5, (0, 0, -1))], palmR=[(0, b0["palmR"]), (.28, (.5, 0, -.8)), (.52, (0, 0, -1)), (1.5, (0, 0, -1))],
    wristL=[(0, b0["wristL"]), (.16, (-20, 0)), (.40, (-40, 0)), (.54, (-6, 0)), (1.5, (-4, 0))], wristR=[(0, b0["wristR"]), (.14, (-20, 0)), (.40, (14, 0)), (.60, (4, 0)), (1.5, (4, 0))],
    fL=[(0, (.150, -.185, 0, 0, 9, 0)), (.10, (.150, -.185, 0, -10, 9, 0)), (.26, (.150, -.170, 0, -52, 9, 0)), (.40, (.150, -.150, .060, -94, 10, 0)), (.54, (.155, -.170, .230, -128, 12, 6)), (.62, (.160, -.200, .240, -132, 14, 10)), (.80, (.180, -.260, 0, -118, 18, 18)), (1.5, (.180, -.260, 0, -118, 18, 18))],
    fR=[(0, (-.150, .125, 0, -20, -15, 0)), (.12, (-.150, .110, 0, -36, -14, 0)), (.28, (-.150, .060, .040, -72, -12, 0)), (.42, (-.155, -.040, .170, -112, -12, -4)), (.54, (-.170, -.150, .200, -128, -14, -10)), (.72, (-.230, -.300, 0, -118, -22, -24)), (1.5, (-.230, -.300, 0, -118, -22, -24))],
    kneeL=[(0, (.16, -.98, .10)), (.24, (.18, -.95, -.30)), (.40, (.22, -.8, -.6)), (.53, (.56, -.42, -.62)), (.66, (.85, -.12, -.36)), (1.5, (.9, -.12, -.12))], kneeR=[(0, (-.22, -.97, .10)), (.24, (-.22, -.95, -.30)), (.40, (-.24, -.8, -.6)), (.53, (-.57, -.40, -.55)), (.65, (-.85, -.12, -.12)), (1.5, (-.9, -.12, -.12))]).items()}
def lyefoot(sd, x, y, z, pitch, yaw, roll): R = Rz(yaw) @ Ry(roll) @ Rx(-pitch); toe = min(55, max(0, -pitch)) * (1 - smooth((-pitch - 82) / 30)); A = Vector((x, y, .1)); A1, R1, t1 = sit(sd, (A, R, toe)); A0, R0, t0 = sit(sd, tuple(S.foot(sd, x, y, pitch, yaw, pivot="ball" if pitch < 0 else "flat", toe=toe))); k = smooth((-pitch - 14) / 54); A, R, toe = sit(sd, (A0.lerp(A1, k), (R0.to_quaternion().slerp(R1.to_quaternion(), k)).to_matrix() if len(R0) == 3 else R1, toe)); return A + Vector((0, 0, z)), R, toe
def body_low(P, q, *keys): k = [i for i, b in enumerate(BN) if any(x in b for x in keys)]; return float(np.quantile(P[np.isin(DOM, k), 2], q))
def death(i):
    t = i / FPS; q = {k: f(t) for k, f in D.items()}; q = {k: v if np.isscalar(v) else tuple(map(float, v)) for k, v in q.items()}; q["feet"] = {"Left": lyefoot("Left", *q.pop("fL")), "Right": lyefoot("Right", *q.pop("fR"))}; dl = dict(h=0., L=0., R=0.); hx = q["hip"]; hL, hR = q["handL"], q["handR"]; hp = q["head"]; dh = 0.; s1 = smooth((t - .42) / .12)
    for _ in range(6):                                                       # lie on the floor, not in it: hips, arms and head are set by the skinned mesh
        q["hip"] = (hx[0], hx[1], hx[2] + dl["h"]); q["handL"] = (hL[0], hL[1], hL[2] + dl["L"]); q["handR"] = (hR[0], hR[1], hR[2] + dl["R"]); q["head"] = (hp[0] + dh, hp[1], hp[2]); P = skin(pose(q)); lo = body_low(P, .004, "Hips", "Spine", "Chest", "UpperLeg"); sh = body_low(P, .004, "LowerLeg"); lo = lo + (min(lo, sh) - lo) * smooth((.56 - t) / .14); dl["h"] -= min(0, lo) if s1 <= 0 else min(0, lo) + max(0, lo) * s1
        for k, n in (("L", "Left"), ("R", "Right")): lo = body_low(P, .01, n + "Hand", n + "LowerArm"); dl[k] -= min(0, lo) + max(0, lo) * smooth((t - .44) / .10)
        lo = body_low(P, .001, "Head"); dh += (min(0, lo) + max(0, lo) * smooth((t - .46) / .1)) * 150
    return q
clip("A_Zombie_Death", ND, death, False, dict(settled_second=1.0))
if "A_Zombie_Death" in CL: P = skin(CL["A_Zombie_Death"]["M"][-1]); k = np.where(P[:, 2] < -.01)[0]; result["death rest height mm"] = {k_: round(low(P, k_) * 1000) for k_ in ("Head", "Chest", "Hips", "LeftHand", "LeftLowerArm", "RightHand", "RightLowerArm", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "RightUpperLeg", "RightLowerLeg", "RightFoot")}; result["death: vertices more than 10 mm under the floor"] = {b: int(sum(BN[DOM[i]] == b for i in k)) for b in {BN[DOM[i]] for i in k}}
for n_, C in CL.items(): g_ = [[HC.gap(TS(M), k, c) for k in "LR"] for M in C["M"] for c in [HC.cloth(TS(M))]]; result[n_ + " deepest hand, mm @frame"] = {w: [round(-min(g[a][b] for g in g_) * 1000, 1), min(range(len(g_)), key=lambda i: g_[i][a][b])] for w, a, b in (("L shorts", 0, 0), ("R shorts", 1, 0), ("L shirt", 0, 1), ("R shirt", 1, 1))}
