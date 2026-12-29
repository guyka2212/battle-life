# md remake: the Tank's poses (exec'd by anim_tank.py). Front -Y, his left +X, up +Z. pitch + = forward, roll + = towards his left, yaw + = turned to his left.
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
HC = Hands(ST + "/SK_Zombie_Tank_v2.blend", ["ZP_TurnoutTrousers", "ZP_TurnoutCoat"], dict(L=["ZP_Glove_L", "ZP_Nails_L"], R=["ZP_Hand_R", "ZP_KnuckleBones_R", "ZP_Nails_R"])); GAP = (.006, .004); HOFF = {}          # wanted distance of a hand to trousers and coat, metres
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
    if name != "A_Zombie_Death": fn = clear_hands(name, fn, n, loop)
    S.err = {}; S.stat = {}; fr = [pose(fn(i % n if loop else i)) for i in range(n + 1)]; CL[name] = dict(n=n, M=fr, basis=[S.basis(M) for M in fr], meta=dict(loop=loop, **meta)); lo = [low(P, "Foot", "Toes") for P in map(skin, fr)]; al = [float(skin(M)[:, 2].min()) for M in fr[::2]]
    result[name] = dict(reach_mm={k: round(v * 1000, 1) for k, v in S.err.items()}, ranges={k: [round(min(v)), round(max(v))] for k, v in S.stat.items()}, lowest_mm=[round(min(al) * 1000), round(max(al) * 1000)], feet_mm=[round(min(lo) * 1000), round(max(lo) * 1000)])
def lag(x, T, f, z=.45):
    """dead weight: periodic signal through a spring (f Hz, damping z), exact loop because it is done per harmonic"""
    x = np.asarray(x, float); w = np.fft.rfftfreq(len(x), T / len(x)); return np.fft.irfft(np.fft.rfft(x) * (f * f / (f * f - w * w + 2j * z * f * w)), len(x))
# ====================================================================== WALK: 1.1 s stride at 1.6 m/s. The weight drops onto every step, the arms hang and swing like pendulums, the bent torso rolls over the standing leg.
T, V, NR = 1.1, 1.6, 66; tt = np.arange(NR) / NR
GS = {"Right": dict(u0=0., u1=.590, x=-.205, yf=-.500, strike=17, off=42, a1=.13, a2=.60, yaw=-9), "Left": dict(u0=.505, u1=1.085, x=.205, yf=-.485, strike=14, off=40, a1=.13, a2=.60, yaw=10)}
WK = Walker(S, T, V, GS, dict(keys=[(.30, .22, .345, -40, .020), (.62, .70, .285, -4, .020), (.86, 1.03, .245, 14, 0)], damp=(.7, .8)))
def walk_curves():
    c = lambda ph, k=1: np.cos(TAU * (k * tt - ph)); d = {}; b = lambda t0, w: np.array([bump(t, t0, w) for t in tt]); fall = b(.055, .055) + 1.12 * b(.56, .055)                    # the thud: hips sink just after each foot lands
    d["x"] = -.062 * c(.27); d["y"] = .014 * c(.10, 2); d["z"] = -.072 - .020 * c(.09, 2) - .020 * lag(fall, T, 5, .5); d["hp"] = 7 + 1.8 * c(.06, 2); d["hr"] = 5.0 * c(.10); d["hy"] = 9 * c(.02)
    d["sp"] = 8 + 3.6 * lag(fall, T, 3.2, .42) + 1.0 * c(.2, 2); d["sr"] = -8.5 * lag(c(.27), T, 3.5) - 1.5; d["sy"] = -17 * lag(c(.03), T, 4.5)
    d["hdp"] = 3 + 5.0 * lag(fall, T, 2.6, .35); d["hdr"] = 4.5 * lag(c(.30), T, 2.4) - 4; d["hdy"] = 5 * lag(c(.45), T, 2.4)
    d["lk"] = lag(c(.02), T, 2.6, .4); d["rk"] = lag(c(.52), T, 2.4, .4); d["dr"] = lag(fall, T, 3., .35); d["lw"] = 6 + 13 * lag(c(.22), T, 2.6, .35); d["rw"] = 8 + 16 * lag(c(.72), T, 2.4, .3); return d
RC = walk_curves()
def planted(sd, t):
    q = GS[sd]; dur = q["u1"] - q["u0"]; k = ((t - q["u0"]) % 1) / dur
    if k <= 1: return sit(sd, WK.stance(sd, k))
    b = (k - 1) * dur / (1 - dur); A, R, toe, _ = WK(sd, t); f = lambda k: solelow(sd, *WK.stance(sd, k)); A = A - Vector((0, 0, f(1) * (1 - smooth(b / .4)) + f(0) * smooth((b - .6) / .4))); return A - Vector((0, 0, min(0, solelow(sd, A, R, toe) - .022 * math.sin(math.pi * b)))), R, toe
def walk(i):
    q = {k: float(v[i]) for k, v in RC.items()}; t = i / NR; l, r = q["lk"], q["rk"]          # +1 = that hand in front
    return dict(hip=(q["x"], q["y"], q["z"]), hrot=(q["hp"], q["hr"], q["hy"]), spine=(q["sp"], q["sr"], q["sy"]), head=(q["hdp"], q["hdr"], q["hdy"]), clavL=(5 * l, 3 - 6 * q["dr"]), clavR=(5 * r, 1 - 7 * q["dr"]),
        handL=(.560 - .02 * l, -.265 - .225 * l, 1.045 + .055 * l * l + .030 * l - .02 * q["dr"]), poleL=(.75, .62, .10), palmL=(-1, .30, -.1), wristL=(q["lw"], -3), handR=(-.585 + .02 * r, -.235 - .255 * r, 1.040 + .060 * r * r + .035 * r - .025 * q["dr"]), poleR=(-.75, .62, .10), palmR=(1, .30, -.1), wristR=(q["rw"], 4),
        feet={sd: planted(sd, t) for sd in ("Left", "Right")}, kneeL=Rz(12) @ Vector((0, -1, .10)), kneeR=Rz(-11) @ Vector((0, -1, .10)))
clip("A_Zombie_Walk", NR, walk, True, dict(speed=V, contacts=dict(left=[GS["Left"]["u0"], round(GS["Left"]["u1"] % 1, 3)], right=[0., GS["Right"]["u1"]])))
# ====================================================================== standing base: wide, hunched, arms hanging away from the body
def footp(sd, x, y, pitch, yaw, lift=0.): F = sit(sd, S.foot(sd, x, y, pitch, yaw, pivot="ball" if pitch < 0 else "heel" if pitch > 0 else "flat", toe=max(0, -pitch))); return F[0] + Vector((0, 0, lift)), F[1], F[2]
BASE = dict(hip=(-.020, .020, -.075), hrot=(8, 1.5, -5), spine=(8, -4, 4), head=(2, -4, 4), clavL=(2, -1), clavR=(1, -3), handL=(.570, -.300, 1.030), poleL=(.75, .62, .10), palmL=(-1, .30, -.1), wristL=(8, -3), handR=(-.600, -.270, 1.020), poleR=(-.75, .62, .10), palmR=(1, .30, -.1), wristR=(10, 4), fL=(.250, .085, 0, 16, 0), fR=(-.240, -.090, 0, -12, 0))
def build(q): q = dict(q); q["feet"] = {"Left": footp("Left", *q.pop("fL")), "Right": footp("Right", *q.pop("fR"))}; q["kneeL"], q["kneeR"] = q.get("kneeL", Rz(15) @ Vector((0, -1, .10))), q.get("kneeR", Rz(-12) @ Vector((0, -1, .10))); return q
add = lambda a, b: tuple(x + y for x, y in zip(a, b))
def offs(keys, cls=Spline): return {k: cls(v) for k, v in keys.items()}
def plus(O, t, B=BASE): q = dict(B); [q.__setitem__(k, add(q[k], np.atleast_1d(f(t)))) for k, f in O.items()]; return q
# ====================================================================== IDLE: 4 s. Two deep breaths that lift the whole shoulder girdle, the weight rolls from leg to leg, one snort with a shake of the head
NI = 240; ti = np.arange(NI) / NI; TI = 4.
def idle_curves():
    c = lambda ph, k=1: np.cos(TAU * (k * ti - ph)); sw = c(.12) + .25 * c(.40, 2); br = c(.0, 2) + .18 * c(.10, 4); sn = np.array([bump(t, .70, .020) - .55 * bump(t, .752, .024) for t in ti]); d = {}
    d["hip"] = (.034 * sw, .008 * c(.3), -.006 * c(.12, 2) - .008 - .010 * sn); d["hrot"] = (1.0 * c(.4), -2.2 * sw, 2.5 * c(.25)); d["spine"] = (-3.4 * lag(br, TI, 1.3) + 1.4 * c(.55) + 3 * sn, 4.6 * lag(sw, TI, .9), 3.0 * c(.42)); d["head"] = (3.0 * lag(br, TI, .9) + 9 * sn, 4 * lag(sw, TI, .6, .4) + 7 * sn, 9 * lag(c(.72), TI, .8) - 8 * lag(sn, TI, 2.2, .35))
    up = 5.5 * lag(br, TI, 1.2); d["clavL"] = (-.35 * up, up); d["clavR"] = (-.35 * up, 1.1 * up); d["handL"] = (.012 * lag(br, TI, .8), .020 * lag(c(.25), TI, .7) - .012 * c(.0, 2), .016 * lag(br, TI, .9)); d["handR"] = (-.014 * lag(br, TI, .8), .026 * lag(c(.35), TI, .7) - .010 * c(.0, 2), .018 * lag(br, TI, .9)); d["wristL"] = (7 * lag(c(.6) + .5 * c(.1, 3), TI, 1.2), 3 * c(.15)); d["wristR"] = (9 * lag(c(.5) + .4 * c(.3, 2), TI, 1.0), 3 * c(.6)); return d
IC = idle_curves()
clip("A_Zombie_Idle", NI, lambda i: build({**BASE, **{k: add(BASE[k], [float(x[i]) for x in v]) for k, v in IC.items()}}), True, {})
IDLE0 = {**BASE, **{k: add(BASE[k], [float(x[0]) for x in v]) for k, v in IC.items()}}
if "A_Zombie_Idle" in HOFF: IDLE0.update({"hand" + k: (IDLE0["hand" + k][0] + sg * float(HOFF["A_Zombie_Idle"][k][0]), *IDLE0["hand" + k][1:]) for k, sg in (("L", 1), ("R", -1))})
# ====================================================================== ATTACK: 1.8 s. The right fist goes up and back behind the helmet while the left hand reaches out (0.60 s of warning), a stamp forward, the hammer blow lands at 0.75 s, he hangs over it, then hauls himself back
HITT = .75
AT = offs(dict(hip=[(0, (0, 0, 0)), (.30, (-.030, .070, -.035)), (.53, (-.045, .105, -.030)), (.75, (.030, -.500, -.170)), (.90, (.040, -.530, -.215)), (1.10, (.035, -.500, -.190)), (1.45, (.0, -.190, -.060)), (1.8, (0, 0, 0))],
    hrot=[(0, (0, 0, 0)), (.30, (-6, -3, -18)), (.53, (-9, -4, -28)), (.75, (13, 2, 20)), (.92, (17, 3, 25)), (1.10, (15, 2, 21)), (1.45, (5, 0, 8)), (1.8, (0, 0, 0))], spine=[(0, (0, 0, 0)), (.30, (-13, 5, -18)), (.53, (-21, 8, -26)), (.75, (15, -5, 20)), (.92, (24, -6, 26)), (1.12, (20, -5, 21)), (1.45, (6, -1, 7)), (1.8, (0, 0, 0))],
    head=[(0, (0, 0, 0)), (.30, (-4, 3, 4)), (.53, (-8, 5, 4)), (.75, (-6, -2, 4)), (.90, (8, -3, 6)), (1.12, (-2, 0, 2)), (1.8, (0, 0, 0))], clavR=[(0, (0, 0)), (.30, (-8, 16)), (.53, (-14, 24)), (.74, (16, 10)), (.92, (18, -2)), (1.45, (4, 0)), (1.8, (0, 0))], clavL=[(0, (0, 0)), (.40, (12, 6)), (.75, (-6, 2)), (1.8, (0, 0))],
    handR=[(0, (0, 0, 0)), (.17, (-.170, -.120, .240)), (.34, (-.120, .040, .820)), (.51, (.130, .180, 1.320)), (.565, (.140, .190, 1.330)), (.665, (.250, -.360, 1.390)), (.75, (.370, -.740, 1.020)), (.84, (.340, -.780, .540)), (1.02, (.260, -.720, .300)), (1.42, (.010, -.270, .060)), (1.8, (0, 0, 0))], poleR=[(0, (0, 0, 0)), (.18, (.20, -.25, -.65)), (.36, (.30, -.60, -1.00)), (.565, (-.05, -1.15, -.20)), (.75, (-.55, -.30, .20)), (1.0, (-.4, -.2, .2)), (1.8, (0, 0, 0))],
    palmR=[(0, (0, 0, 0)), (.40, (-.5, -1.2, -.1)), (.565, (-.7, -1.1, -.5)), (.75, (-.3, -.1, -.9)), (1.0, (0, .1, -.7)), (1.8, (0, 0, 0))], wristR=[(0, (0, 0)), (.40, (-20, 0)), (.565, (-28, 0)), (.75, (14, 0)), (.92, (10, 0)), (1.8, (0, 0))],
    handL=[(0, (0, 0, 0)), (.34, (.000, -.380, .330)), (.58, (-.060, -.520, .560)), (.76, (.120, -.020, .100)), (.95, (.140, .120, .030)), (1.35, (.050, .030, .010)), (1.8, (0, 0, 0))], palmL=[(0, (0, 0, 0)), (.40, (.7, -.2, -.8)), (.76, (.1, 0, -.2)), (1.8, (0, 0, 0))], wristL=[(0, (0, 0)), (.40, (-34, 0)), (.76, (8, 0)), (1.8, (0, 0))],
    fL=[(0, (0, 0, 0, 0, 0)), (.46, (0, 0, 0, 0, 0)), (.60, (.010, -.420, 0, -3, .125)), (.74, (.010, -.780, 0, -6, 0)), (1.18, (.010, -.780, 0, -6, 0)), (1.35, (.010, -.400, 0, -3, .075)), (1.52, (0, 0, 0, 0, 0)), (1.8, (0, 0, 0, 0, 0))], fR=[(0, (0, 0, 0, 0, 0)), (.60, (0, 0, 0, 0, 0)), (.78, (0, 0, -26, 0, 0)), (1.12, (0, 0, -28, 0, 0)), (1.40, (0, 0, 0, 0, 0)), (1.8, (0, 0, 0, 0, 0))]), Mono)
def attack(i): t = i / FPS; q = plus(AT, t, IDLE0); s_ = math.exp(-((t - .53) / .07) ** 2) * math.sin(t * 95); q["handR"] = add(q["handR"], (.006 * s_, .004 * s_, .008 * s_)); return build(q)          # the fist trembles at the top
clip("A_Zombie_Attack", 108, attack, False, dict(hit_second=HITT))
if "A_Zombie_Attack" in CL: M = CL["A_Zombie_Attack"]["M"]; P = [skin(m) for m in M]; k = np.array([BN[d] == "RightHand" for d in DOM]); result["fist: reach in front of the origin m, lowest height m, per frame"] = {i: (round(-float(P[i][k, 1].min()), 2), round(float(P[i][k, 2].min()), 2)) for i in range(36, 60, 2)}
# ====================================================================== HIT: 0.5 s. He is too heavy to be thrown: shoulder and head jerk back, half a step of give in the knees
AH = offs(dict(hip=[(0, (0, 0, 0)), (.08, (.008, .030, -.018)), (.26, (0, .012, -.026)), (.5, (0, 0, 0))], hrot=[(0, (0, 0, 0)), (.08, (-4, 1, -6)), (.28, (2, 0, 2)), (.5, (0, 0, 0))], spine=[(0, (0, 0, 0)), (.08, (-12, 6, -14)), (.28, (5, -2, 4)), (.5, (0, 0, 0))], head=[(0, (0, 0, 0)), (.05, (5, -4, 3)), (.14, (-17, 10, -9)), (.32, (6, -4, 3)), (.5, (0, 0, 0))],
    handL=[(0, (0, 0, 0)), (.11, (.070, -.030, .090)), (.30, (-.005, .015, -.020)), (.5, (0, 0, 0))], handR=[(0, (0, 0, 0)), (.11, (-.060, -.090, .060)), (.30, (.005, .030, 0)), (.5, (0, 0, 0))], wristL=[(0, (0, 0)), (.08, (16, 0)), (.20, (-22, 0)), (.5, (0, 0))], wristR=[(0, (0, 0)), (.09, (14, 0)), (.21, (-18, 0)), (.5, (0, 0))], clavL=[(0, (0, 0)), (.09, (-8, 7)), (.5, (0, 0))], clavR=[(0, (0, 0)), (.09, (7, 6)), (.5, (0, 0))]), Mono)
clip("A_Zombie_Hit", 30, lambda i: build(plus(AH, i / FPS, IDLE0)), False, {})
# ====================================================================== DEATH: 2.2 s. Jerks back, both knees give, he crashes onto them (0.66 s), hangs there for a moment, then falls on his face like a tree (1.30 s); the cylinder on his back stays in sight
ND = 132; b0 = IDLE0; D = {k: Mono(v) for k, v in dict(
    hip=[(0, b0["hip"]), (.12, (-.01, .07, -.09)), (.34, (0, .05, -.25)), (.52, (0, -.08, -.46)), (.66, (.01, -.17, -.605)), (.76, (.01, -.18, -.580)), (.88, (.01, -.19, -.600)), (1.04, (.02, -.32, -.640)), (1.18, (.03, -.54, -.790)), (1.30, (.04, -.70, -.965)), (1.40, (.04, -.715, -.945)), (1.50, (.04, -.72, -.960)), (2.2, (.04, -.72, -.960))],
    hrot=[(0, b0["hrot"]), (.12, (-2, 3, -9)), (.34, (-4, 5, -6)), (.66, (4, 5, -5)), (.80, (0, 4, -5)), (1.04, (26, 5, -6)), (1.18, (58, 5, -7)), (1.30, (86, 4, -8)), (2.2, (87, 4, -8))], spine=[(0, b0["spine"]), (.10, (-13, 4, -10)), (.34, (-4, -2, -4)), (.66, (20, -6, 3)), (.84, (14, -6, 5)), (1.04, (12, -4, 5)), (1.24, (0, -2, 3)), (1.40, (-8, 0, 2)), (2.2, (-7, 0, 2))],
    head=[(0, b0["head"]), (.05, (6, -4, 3)), (.17, (-24, 8, -6)), (.42, (0, 6, 2)), (.68, (34, -4, 6)), (.86, (24, 6, 8)), (1.04, (16, 6, 10)), (1.22, (-24, 4, 22)), (1.36, (-46, 0, 34)), (1.46, (-41, 0, 36)), (1.56, (-45, 0, 38)), (2.2, (-45, 0, 38))], headL=[(0, 0), (.30, 0), (.75, 1), (2.2, 1)],
    clavL=[(0, b0["clavL"]), (.14, (-8, 10)), (.66, (4, -8)), (1.05, (8, 6)), (1.36, (6, 12)), (2.2, (6, 12))], clavR=[(0, b0["clavR"]), (.12, (-6, 9)), (.66, (4, -9)), (1.36, (2, -2)), (2.2, (2, -2))],
    handcL=[(0, b0["handL"]), (.18, (.70, -.40, 1.18)), (.44, (.78, -.30, 1.20)), (.68, (.76, -.16, 1.08)), (.92, (.74, -.42, 1.14)), (2.2, (.62, -.60, 1.40))], handcR=[(0, b0["handR"]), (.16, (-.72, -.44, 1.12)), (.44, (-.82, -.40, 1.20)), (.70, (-.80, -.40, 1.10)), (.92, (-.78, -.42, 1.12)), (2.2, (-.64, -.36, 1.06))],
    handL=[(0, (.66, -1.50, .55)), (1.02, (.66, -1.50, .40)), (1.24, (.72, -1.74, .060)), (1.34, (.74, -1.78, .060)), (2.2, (.74, -1.79, .060))], handR=[(0, (-.74, -.90, .50)), (1.02, (-.74, -.90, .40)), (1.28, (-.80, -.88, .060)), (2.2, (-.80, -.86, .060))], wL=[(0, 0), (.90, 0), (1.22, 1), (2.2, 1)], wR=[(0, 0), (.94, 0), (1.26, 1), (2.2, 1)], wpL=[(0, 0), (.90, 0), (1.22, 1), (2.2, 1)], wpR=[(0, 0), (.94, 0), (1.26, 1), (2.2, 1)],
    poleL=[(0, b0["poleL"]), (.9, (.9, .3, .2)), (1.24, (1, .15, .35)), (2.2, (1, .15, .30))], poleR=[(0, b0["poleR"]), (.9, (-.9, .4, .1)), (1.28, (-1, -.2, .35)), (2.2, (-1, -.2, .30))], palmL=[(0, b0["palmL"]), (.9, (-.3, -.3, -1)), (1.24, (0, 0, -1)), (2.2, (0, 0, -1))], palmR=[(0, b0["palmR"]), (.9, (.5, 0, -.8)), (1.28, (0, 0, -1)), (2.2, (0, 0, -1))],
    wristL=[(0, b0["wristL"]), (.18, (-14, 0)), (.60, (18, 0)), (1.10, (-30, 0)), (1.30, (-6, 0)), (2.2, (-4, 0))], wristR=[(0, b0["wristR"]), (.16, (-16, 0)), (.60, (18, 0)), (1.14, (-14, 0)), (1.32, (4, 0)), (2.2, (4, 0))],
    fL=[(0, (.250, .085, 0, 0, 16, 0)), (.30, (.250, .085, 0, -12, 16, 0)), (.64, (.250, .110, 0, -72, 12, 0)), (1.00, (.250, .120, 0, -82, 12, 0)), (1.30, (.270, .200, 0, -112, 14, 14)), (1.44, (.330, .245, 0, -118, 22, 24)), (2.2, (.330, .245, 0, -118, 22, 24))], fR=[(0, (-.240, -.090, 0, 0, -12, 0)), (.16, (-.240, -.060, .05, -10, -12, 0)), (.30, (-.240, .100, 0, -16, -12, 0)), (.64, (-.240, .150, 0, -72, -10, 0)), (1.00, (-.240, .160, 0, -82, -10, 0)), (1.30, (-.290, .170, 0, -112, -14, -18)), (1.44, (-.370, .200, 0, -120, -24, -30)), (2.2, (-.370, .200, 0, -120, -24, -30))],
    kneeL=[(0, (.26, -.96, .10)), (.60, (.24, -.95, -.30)), (1.05, (.22, -.8, -.6)), (1.34, (.9, -.12, -.30)), (2.2, (.9, -.12, -.30))], kneeR=[(0, (-.21, -.97, .10)), (.60, (-.22, -.95, -.30)), (1.05, (-.22, -.8, -.6)), (1.34, (-.9, -.12, -.25)), (2.2, (-.9, -.12, -.25))]).items()}
def lyefoot(sd, x, y, z, pitch, yaw, roll): R = Rz(yaw) @ Ry(roll) @ Rx(-pitch); toe = min(55, max(0, -pitch)) * (1 - smooth((-pitch - 82) / 30)); A = Vector((x, y, .1)); A1, R1, t1 = sit(sd, (A, R, toe)); A0, R0, t0 = sit(sd, tuple(S.foot(sd, x, y, pitch, yaw, pivot="ball" if pitch < 0 else "flat", toe=toe))); k = smooth((-pitch - 14) / 54); A, R, toe = sit(sd, (A0.lerp(A1, k), (R0.to_quaternion().slerp(R1.to_quaternion(), k)).to_matrix() if len(R0) == 3 else R1, toe)); return A + Vector((0, 0, z)), R, toe
def body_low(P, q, *keys): k = [i for i, b in enumerate(BN) if any(x in b for x in keys)]; return float(np.quantile(P[np.isin(DOM, k), 2], q))
def death(i):
    t = i / FPS; q = {k: f(t) for k, f in D.items()}; q = {k: v if np.isscalar(v) else tuple(map(float, v)) for k, v in q.items()}; q["feet"] = {"Left": lyefoot("Left", *q.pop("fL")), "Right": lyefoot("Right", *q.pop("fR"))}; dl = dict(h=0., L=0., R=0.); hx = q["hip"]; hL, hR = q["handL"], q["handR"]; hp = q["head"]; dh = 0.; s1 = smooth((t - 1.20) / .14)
    for _ in range(6):                                                       # lie on the floor, not in it: hips, arms and head are set by the skinned mesh
        q["hip"] = (hx[0], hx[1], hx[2] + dl["h"]); q["handL"] = (hL[0], hL[1], hL[2] + dl["L"]); q["handR"] = (hR[0], hR[1], hR[2] + dl["R"]); q["head"] = (hp[0] + dh, hp[1], hp[2]); P = skin(pose(q)); lo = body_low(P, .004, "Hips", "Spine", "Chest", "UpperLeg"); sh = body_low(P, .004, "LowerLeg"); lo = lo + (min(lo, sh) - lo) * smooth((1.36 - t) / .16); dl["h"] -= min(0, lo) if s1 <= 0 else min(0, lo) + max(0, lo) * s1
        for k, n in (("L", "Left"), ("R", "Right")): lo = body_low(P, .01, n + "Hand", n + "LowerArm"); dl[k] -= min(0, lo) + max(0, lo) * smooth((t - 1.20) / .12)
        lo = body_low(P, .01, "Head"); dh += (min(0, lo) + max(0, lo) * smooth((t - 1.24) / .1)) * 150
    return q
clip("A_Zombie_Death", ND, death, False, dict(settled_second=1.55))
if "A_Zombie_Death" in CL: P = skin(CL["A_Zombie_Death"]["M"][-1]); k = np.where(P[:, 2] < -.01)[0]; result["death rest height mm"] = {k_: round(low(P, k_) * 1000) for k_ in ("Head", "Chest", "Hips", "LeftHand", "LeftLowerArm", "RightHand", "RightLowerArm", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "RightUpperLeg", "RightLowerLeg", "RightFoot")}; result["death: vertices more than 10 mm under the floor"] = {b: int(sum(BN[DOM[i]] == b for i in k)) for b in {BN[DOM[i]] for i in k}}
for n_, C in CL.items(): g_ = [[HC.gap(TS(M), k, c) for k in "LR"] for M in C["M"] for c in [HC.cloth(TS(M))]]; result[n_ + " deepest hand, mm @frame"] = {w: [round(-min(g[a][b] for g in g_) * 1000, 1), min(range(len(g_)), key=lambda i: g_[i][a][b])] for w, a, b in (("L trousers", 0, 0), ("R trousers", 1, 0), ("L coat", 0, 1), ("R coat", 1, 1))}
