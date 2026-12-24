# md remake: the Walker's poses (exec'd by anim_walker.py). Front -Y, his left +X, up +Z. pitch + = forward, roll + = towards his left, yaw + = turned to his left.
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
CL = {}; HC = Hands(ST + "/SK_Zombie_Walker_v2.blend"); GAP = (.007, .001); HOFF = {}          # wanted distance of a hand to trousers and shirt, metres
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
        if os.environ.get("FEET"): print("NEED", name, k, (need * 1000).astype(int).tolist())
        w = max(3, round(.10 * FPS)); ix = np.arange(N); pick = lambda j: need[j % N] if loop else need[np.clip(j, 0, N - 1)]; mx = np.max([pick(ix + d) for d in range(-w, w + 1)], 0)
        if loop: mx = np.maximum(mx, .45 * mx.max())
        kr = np.hanning(2 * w + 3)[1:-1]; kr /= kr.sum(); g_ = (lambda j: mx[j % N]) if loop else (lambda j: mx[np.clip(j, 0, N - 1)]); off[k] = sum(kr[d + w] * g_(ix + d) for d in range(-w, w + 1))
        if not loop: e = np.minimum(ix, N - 1 - ix); off[k] = np.where(need[0] + need[-1] < 1e-6, off[k] * np.clip(e / 4, 0, 1), off[k])
    HOFF[name] = off; result[name + " hand moved out, mm"] = {k: [round(v.min() * 1000), round(v.max() * 1000)] for k, v in off.items()}
    def out(i): q = dict(Q[i % N if loop else i]); [q.__setitem__("hand" + k, (q["hand" + k][0] + sg * float(off[k][i % N if loop else i]), *q["hand" + k][1:])) for k, sg in (("L", 1), ("R", -1))]; return q
    return out
def clip(name, n, fn, loop, meta):
    if ONLY and name[9:] not in ONLY and not (name[9:] == "Idle" and ONLY & {"Attack", "Hit"}): return
    if name != "A_Zombie_Death": fn = clear_hands(name, fn, n, loop)
    S.err = {}; S.stat = {}; fr = [pose(fn(i % n if loop else i)) for i in range(n + 1)]; CL[name] = dict(n=n, M=fr, basis=[S.basis(M) for M in fr], meta=dict(loop=loop, **meta)); lo = [min(low(P, "Foot", "Toes"), 9) for P in map(skin, fr)]; al = [float(skin(M)[:, 2].min()) for M in fr[::2]]
    gp_ = [[HC.gap(TS(M), k, c) for k in "LR"] for M in fr for c in [HC.cloth(TS(M))]]; result[name + " deepest hand, mm"] = {w: [round(-min(g[a][b] for g in gp_) * 1000, 1), min(range(len(gp_)), key=lambda i: gp_[i][a][b])] for w, a, b in (("L trousers", 0, 0), ("R trousers", 1, 0), ("L shirt", 0, 1), ("R shirt", 1, 1))}
    result[name] = dict(reach_mm={k: round(v * 1000, 1) for k, v in S.err.items()}, ranges={k: [round(min(v)), round(max(v))] for k, v in S.stat.items()}, lowest_mm=[round(min(al) * 1000), round(max(al) * 1000)], feet_mm=[round(min(lo) * 1000), round(max(lo) * 1000)])
def lag(x, T, f, z=.45):
    """dead weight: periodic signal through a spring (f Hz, damping z), exact loop because it is done per harmonic"""
    x = np.asarray(x, float); w = np.fft.rfftfreq(len(x), T / len(x)); return np.fft.irfft(np.fft.rfft(x) * (f * f / (f * f - w * w + 2j * z * f * w)), len(x))
# ====================================================================== WALK
T, V, NW = .9, 2.0, 54; tt = np.arange(NW) / NW
GS = {"Right": dict(u0=0., u1=.54, x=-.095, yf=-.40, strike=16, off=52, a1=.16, a2=.50, yaw=-4), "Left": dict(u0=.50, u1=.93, x=.125, yf=-.27, strike=0, off=36, a1=.02, a2=.52, yaw=24)}
WK = Walker(S, T, V, GS, dict(keys=[(.34, .30, .20, -46, 0), (.68, .80, .15, -4, 0)], damp=(1, 1)))
def drag(t):
    """the bad leg: the front of the boot never leaves the floor, it is pulled along turned out, then slaps flat"""
    q = GS["Left"]; dur = (q["u1"] - q["u0"]) % 1; k = ((t - q["u0"]) % 1) / dur
    if k <= 1: return WK.stance("Left", k)
    L = 1 - dur; b = (k - 1) * dur / L; y0 = q["yf"] + V * T * dur; h = V * T * L; h1, h2 = 2 * b ** 3 - 3 * b * b + 1, b ** 3 - 2 * b * b + b; y = h1 * y0 + (1 - h1) * q["yf"] + (h2 + b ** 3 - b * b) * h * .75 + .10 * math.sin(math.pi * b) ** 2 * (1 - b); p = -q["off"] * (1 - .16 * math.sin(math.pi * b)) * (1 - smooth((b - .80) / .20)); yaw = q["yaw"] + 9 * math.sin(math.pi * b) ** 2; return S.foot("Left", q["x"] + .035 * math.sin(math.pi * b), y, p, yaw, pivot="ball", toe=-p)
def walk_curves():
    c = lambda ph, k=1: np.cos(TAU * (k * tt - ph)); b = lambda t0, w: np.array([bump(t, t0, w) for t in tt]); d = {}
    load = b(.62, .10); good = b(.24, .16)                                                              # weight falls on the bad leg / hauls itself over the good one
    d["x"] = -.080 * good + .040 * load; d["y"] = .022 * c(.10) + .012 * c(.3, 2); d["z"] = -.055 - .048 * load + .012 * good - .052 * b(.985, .085); d["hp"] = 7 + 5 * load + 1.5 * c(.05, 2); d["hr"] = 10 * good - 7 * load; d["hy"] = -9 * c(.0)
    d["sp"] = -1 + 5 * lag(load, T, 3.2) - 3 * good; d["sr"] = -26 * lag(good, T, 4) + 17 * lag(load, T, 4); d["sy"] = 14 * lag(c(.02), T, 4)
    sway = d["hr"] + d["sr"]; d["hdr"] = 1.1 * lag(sway - sway.mean(), T, 1.9, .35) - 9; d["hdp"] = -5 + 11 * (lag(load, T, 2.4, .35) - load.mean()) * 1.3; d["hdy"] = 5 * lag(c(.02), T, 1.6, .4) + 4
    d["ly"] = lag(-.050 * c(.55) - .05 * load, T, 2.6); d["lz"] = lag(-.045 * load + .03 * good, T, 2.4, .3) * 1.6; d["lx"] = lag(-.03 * c(.2), T, 2.2); d["lw"] = 30 + 26 * lag(c(.30), T, 1.9, .3); d["ls"] = 16 * lag(c(.75), T, 1.8, .3)
    d["ry"] = lag(.17 * c(.02), T, 1.5, .4); d["rx"] = lag(-.05 * good + .04 * load, T, 1.6, .3) * 1.5; d["rw"] = 14 + 24 * lag(c(.12), T, 1.7, .3); d["rs"] = 12 * lag(c(.5), T, 1.8, .3); d["load"], d["good"] = load, good; return d
if not ONLY or "Walk" in ONLY: WC = walk_curves()
def right_foot(t):
    """planted: sole exactly on the floor. In the air: the small corrections of toe-off and heel strike fade out, never below the floor"""
    q = GS["Right"]; k = t / q["u1"]
    if k <= 1: return sit("Right", WK.stance("Right", k))
    b = (t - q["u1"]) / (1 - q["u1"]); A, R, toe, _ = WK("Right", t); f = lambda k: solelow("Right", *WK.stance("Right", k)); A = A - Vector((0, 0, f(1) * (1 - smooth(b / .5)) + f(0) * smooth((b - .5) / .5))); return A - Vector((0, 0, min(0, solelow("Right", A, R, toe)))), R, toe
def walk(i):
    q = {k: float(v[i]) for k, v in WC.items()}; t = i / NW; R = right_foot(t)
    return dict(hip=(q["x"], q["y"], q["z"]), hrot=(q["hp"], q["hr"], q["hy"]), spine=(q["sp"], q["sr"], q["sy"]), head=(q["hdp"], q["hdr"], q["hdy"]), clavL=(8, 4 + 5 * q["good"]), clavR=(2, -4 + 8 * q["load"]),
        handL=(.27 + q["lx"], -.61 + q["ly"], 1.20 + q["lz"]), poleL=(.55, .25, -.85), palmL=(-.25, .15, -1), wristL=(q["lw"], q["ls"]), handR=(-.27 + q["rx"], -.27 + q["ry"], .765 + .25 * abs(q["ry"])), poleR=(-.45, 1, -.1), palmR=(.85, .5, 0), wristR=(q["rw"], q["rs"]),
        feet={"Left": sit("Left", drag(t)), "Right": R}, kneeL=Rz(20) @ Vector((0, -1, 0)), kneeR=Rz(-6) @ Vector((0, -1, 0)))
clip("A_Zombie_Walk", NW, walk, True, dict(speed=V, contacts=dict(left=[GS["Left"]["u0"], GS["Left"]["u1"]], right=[0., GS["Right"]["u1"]]), left_foot="drags on its toe between contacts, never leaves the floor"))

# ====================================================================== standing base for the one-shots: weight on the good leg, bad foot trailing
def footp(sd, x, y, pitch, yaw, lift=0.): F = sit(sd, S.foot(sd, x, y, pitch, yaw, pivot="ball" if pitch < 0 else "heel" if pitch > 0 else "flat", toe=max(0, -pitch))); return F[0] + Vector((0, 0, lift)), F[1], F[2]
BASE = dict(hip=(-.045, .015, -.045), hrot=(6, 5, -5), spine=(0, -11, 5), head=(-4, -10, 3), clavL=(6, 2), clavR=(2, -3), handL=(.26, -.41, .87), poleL=(.40, .9, -.35), palmL=(-.8, .5, -.45), wristL=(30, 4), handR=(-.27, -.24, .77), poleR=(-.45, 1, -.1), palmR=(.85, .5, 0), wristR=(18, 0), fL=(.15, .17, -20, 30, 0), fR=(-.115, -.07, 0, -8, 0))
def build(q): q = dict(q); q["feet"] = {"Left": footp("Left", *q.pop("fL")), "Right": footp("Right", *q.pop("fR"))}; q["kneeL"], q["kneeR"] = q.get("kneeL", Rz(22) @ Vector((0, -1, 0))), q.get("kneeR", Rz(-8) @ Vector((0, -1, 0))); return q
add = lambda a, b: tuple(x + y for x, y in zip(a, b))
def offs(keys, cls=Spline): return {k: cls(v) for k, v in keys.items()}
def plus(O, t, B=BASE): q = dict(B); [q.__setitem__(k, add(q[k], np.atleast_1d(f(t)))) for k, f in O.items()]; return q
# ====================================================================== IDLE (draft): 4 s, sways on the good leg, head lolls and twitches, hands hang and curl
NI = 240; ti = np.arange(NI) / NI; TI = 4.
def idle_curves():
    c = lambda ph, k=1: np.cos(TAU * (k * ti - ph)); sw = c(.1) + .35 * c(.35, 2); tw = np.array([bump(t, .62, .016) - .6 * bump(t, .665, .02) for t in ti]); br = c(0, 2); d = {}
    d["hip"] = (.030 * sw, .010 * c(.3), -.006 * c(.1, 2) - .004); d["hrot"] = (1.2 * c(.4), -2.6 * sw, 3 * c(.25)); d["spine"] = (1.6 * br + 1.5 * c(.55), 6.5 * lag(sw, TI, 1.0), 3.5 * c(.4)); d["head"] = (4 * lag(c(.6), TI, .8) + 5 * tw, 8 * lag(sw, TI, .55, .35) + 15 * tw, 7 * lag(c(.75), TI, .8) - 12 * tw)
    d["clavL"] = (0 * br, 2.2 * br); d["clavR"] = (0 * br, 2.2 * br + 5 * tw); d["handL"] = (.020 * lag(sw, TI, .8), .022 * c(.2), .030 * lag(c(.45), TI, .9)); d["handR"] = (.022 * lag(sw, TI, .7, .3), .035 * lag(c(.3), TI, .7, .3), 0 * br); d["wristL"] = (14 * lag(c(.7) + .5 * c(.1, 3), TI, 1.4), 7 * c(.15)); d["wristR"] = (9 * lag(c(.5) + .4 * c(.3, 2), TI, 1.1), 5 * c(.6)); return d
IC = idle_curves()
clip("A_Zombie_Idle", NI, lambda i: build({**BASE, **{k: add(BASE[k], [float(x[i]) for x in v]) for k, v in IC.items()}}), True, dict(draft=True))
IDLE_D = {**BASE, **{k: add(BASE[k], [float(x[0]) for x in v]) for k, v in IC.items()}}
IDLE0 = dict(IDLE_D)                                                                         # Death was approved from the earlier pose and keeps it (IDLE_D); Attack and Hit use Idle's real first frame
if "A_Zombie_Idle" in HOFF: IDLE0.update({"hand" + k: (IDLE_D["hand" + k][0] + sg * float(HOFF["A_Zombie_Idle"][k][0]), *IDLE_D["hand" + k][1:]) for k, sg in (("L", 1), ("R", -1))})
# ====================================================================== ATTACK (draft): 1.1 s, rears back, steps in, both hands claw down, drags himself back. The hands pass chest height at 0.35 s
O = offs(dict(hip=[(0, (0, 0, 0)), (.22, (.01, .06, -.01)), (.42, (.02, -.17, -.075)), (.60, (.02, -.13, -.07)), (1.1, (0, 0, 0))], hrot=[(0, (0, 0, 0)), (.22, (-9, -2, 12)), (.42, (8, 2, -10)), (.60, (7, 1, -6)), (1.1, (0, 0, 0))], spine=[(0, (0, 0, 0)), (.24, (-15, 6, 10)), (.43, (12, 6, -12)), (.62, (10, 3, -4)), (1.1, (0, 0, 0))],
    head=[(0, (0, 0, 0)), (.26, (-14, 12, 6)), (.45, (3, 4, -6)), (.56, (-8, -6, 4)), (.68, (4, 6, -4)), (1.1, (0, 0, 0))], clavL=[(0, (0, 0)), (.24, (-8, 14)), (.42, (14, 2)), (1.1, (0, 0))], palmL=[(0, (0, 0, 0)), (.24, (.4, -.9, -.4)), (.44, (.5, -.4, -.6)), (.7, (.4, -.2, -.5)), (1.1, (0, 0, 0))], poleL=[(0, (0, 0, 0)), (.24, (.3, -.5, -.4)), (.44, (.2, -.4, -.5)), (1.1, (0, 0, 0))], clavR=[(0, (0, 0)), (.24, (-10, 16)), (.42, (18, 4)), (1.1, (0, 0))],
    handL=[(0, (0, 0, 0)), (.24, (.07, -.09, .65)), (.42, (-.12, -.33, .46)), (.60, (-.07, -.10, .16)), (1.1, (0, 0, 0))], handR=[(0, (0, 0, 0)), (.24, (-.06, -.18, .74)), (.44, (.17, -.52, .52)), (.64, (.10, -.24, .22)), (1.1, (0, 0, 0))], wristL=[(0, (0, 0)), (.24, (-62, 0)), (.44, (12, 0)), (.60, (30, 0)), (1.1, (0, 0))], wristR=[(0, (0, 0)), (.24, (-44, 0)), (.46, (30, 0)), (.64, (40, 0)), (1.1, (0, 0))],
    palmR=[(0, (0, 0, 0)), (.24, (-.6, -1.2, -.3)), (.44, (-.7, -.2, -1.1)), (.7, (-.5, -.2, -.9)), (1.1, (0, 0, 0))], poleR=[(0, (0, 0, 0)), (.24, (-.4, -.6, -.3)), (.44, (-.2, -.4, -.9)), (1.1, (0, 0, 0))], fR=[(0, (0, 0, 0, 0, 0)), (.18, (0, .0, 0, 0, 0)), (.30, (0, -.15, 0, 0, .07)), (.40, (0, -.27, 0, 0, 0)), (.70, (0, -.27, 0, 0, 0)), (.86, (0, -.13, 0, 0, .05)), (1.0, (0, 0, 0, 0, 0)), (1.1, (0, 0, 0, 0, 0))]), Mono)
clip("A_Zombie_Attack", 66, lambda i: build(plus(O, i / FPS, IDLE0)), False, dict(draft=True, hit_second=.35))
# ====================================================================== HIT (draft): 0.5 s flinch from the front, starts and ends on the idle's first frame
Oh = offs(dict(hip=[(0, (0, 0, 0)), (.07, (.01, .045, -.02)), (.24, (0, .02, -.035)), (.5, (0, 0, 0))], hrot=[(0, (0, 0, 0)), (.07, (-6, 2, -8)), (.26, (3, -1, 2)), (.5, (0, 0, 0))], spine=[(0, (0, 0, 0)), (.07, (-17, 9, -17)), (.26, (6, -3, 4)), (.5, (0, 0, 0))], head=[(0, (0, 0, 0)), (.05, (7, -6, 4)), (.13, (-24, 17, -13)), (.30, (8, -6, 4)), (.5, (0, 0, 0))],
    handL=[(0, (0, 0, 0)), (.10, (.12, -.05, .16)), (.28, (-.02, .03, -.05)), (.5, (0, 0, 0))], handR=[(0, (0, 0, 0)), (.10, (-.10, -.14, .10)), (.28, (.02, .05, 0)), (.5, (0, 0, 0))], wristL=[(0, (0, 0)), (.07, (28, 0)), (.18, (-40, 0)), (.33, (10, 0)), (.5, (0, 0))], wristR=[(0, (0, 0)), (.08, (24, 0)), (.19, (-30, 0)), (.34, (8, 0)), (.5, (0, 0))], clavL=[(0, (0, 0)), (.08, (-10, 9)), (.5, (0, 0))], clavR=[(0, (0, 0)), (.08, (8, 6)), (.5, (0, 0))]), Mono)
clip("A_Zombie_Hit", 30, lambda i: build(plus(Oh, i / FPS, IDLE0)), False, dict(draft=True))
# ====================================================================== DEATH: 1.6 s, whips back, the bad leg folds, sits down hard, back and head follow, arms and legs flop and lie on the floor by 1.3 s
ND = 96; b0 = IDLE_D; D = {k: Mono(v) for k, v in dict(
    hip=[(0, b0["hip"]), (.10, (-.01, .06, -.06)), (.32, (.05, .24, -.21)), (.54, (.075, .44, -.56)), (.67, (.06, .49, -.80)), (.78, (.05, .495, -.785)), (.88, (.05, .50, -.81)), (1.6, (.05, .50, -.81))], hrot=[(0, b0["hrot"]), (.10, (-5, 3, -8)), (.32, (-23, 17, 12)), (.56, (-54, 15, 20)), (.70, (-68, 6, 17)), (.94, (-88, -7, 9)), (1.6, (-88, -7, 9))],
    spine=[(0, b0["spine"]), (.09, (-17, 0, -10)), (.32, (-9, 9, 6)), (.56, (8, 8, 8)), (.72, (10, 3, 5)), (.95, (-24, 0, 3)), (1.6, (-24, 0, 3))], head=[(0, b0["head"]), (.05, (6, -8, 3)), (.15, (-34, 8, -8)), (.36, (-4, 10, 4)), (.58, (20, 6, 6)), (.80, (24, -4, 8)), (1.02, (-26, -8, 26)), (1.09, (-17, -7, 28)), (1.18, (-26, -8, 32)), (1.6, (-26, -8, 32))], headL=[(0, 0), (.12, 0), (.50, 1), (1.6, 1)],
    clavL=[(0, b0["clavL"]), (.10, (-8, 14)), (.6, (0, 8)), (1.0, (-6, 6)), (1.6, (-6, 6))], clavR=[(0, b0["clavR"]), (.10, (-8, 10)), (.6, (0, 6)), (1.0, (-4, 0)), (1.6, (-4, 0))],
    handcL=[(0, b0["handL"]), (.17, (.46, -.50, 1.28)), (.34, (.62, -.30, 1.42)), (.52, (.58, -.34, 1.60)), (.72, (.46, -.44, 1.62)), (1.6, (.46, -.44, 1.62))], handcR=[(0, b0["handR"]), (.15, (-.44, -.42, .92)), (.36, (-.60, -.26, 1.12)), (.55, (-.60, -.20, 1.04)), (.72, (-.52, -.34, 1.02)), (1.6, (-.52, -.34, 1.02))],
    handL=[(0, (.70, 1.24, .30)), (.92, (.70, 1.24, .22)), (1.06, (.72, 1.25, .035)), (1.13, (.72, 1.25, .065)), (1.21, (.72, 1.25, .035)), (1.6, (.72, 1.25, .035))], handR=[(0, (-.55, .66, .40)), (.84, (-.55, .66, .26)), (.99, (-.56, .64, .035)), (1.06, (-.56, .64, .06)), (1.14, (-.56, .64, .035)), (1.6, (-.56, .64, .035))], wL=[(0, 0), (.62, 0), (1.0, 1), (1.6, 1)], wR=[(0, 0), (.58, 0), (.94, 1), (1.6, 1)], wpL=[(0, 0), (.62, 0), (.98, 1), (1.6, 1)], wpR=[(0, 0), (.58, 0), (.92, 1), (1.6, 1)],
    poleL=[(0, b0["poleL"]), (.5, (.6, .4, -.7)), (.98, (.5, -.8, -.15)), (1.6, (.5, -.8, -.15))], poleR=[(0, b0["poleR"]), (.5, (-.7, .6, -.3)), (.92, (-1, .3, -.35)), (1.6, (-1, .3, -.35))], palmL=[(0, b0["palmL"]), (.5, (-.2, -.4, -1)), (.98, (0, -.15, 1)), (1.6, (0, -.15, 1))], palmR=[(0, b0["palmR"]), (.5, (.5, -.3, -.8)), (.92, (.1, 0, -1)), (1.6, (.1, 0, -1))],
    wristL=[(0, b0["wristL"]), (.18, (-18, 0)), (.40, (30, 0)), (.90, (-20, 0)), (1.08, (22, 0)), (1.2, (12, 0)), (1.6, (12, 0))], wristR=[(0, b0["wristR"]), (.12, (-20, 0)), (.40, (30, 0)), (.86, (-24, 0)), (1.02, (6, 0)), (1.6, (6, 0))],
    fL=[(0, (.15, .17, 0, -20, 30, 0)), (.30, (.15, .17, 0, -26, 30, 0)), (.60, (.17, .02, 0, 6, 30, 0)), (.78, (.18, -.18, 0, 42, 24, 10)), (.98, (.20, -.355, .05, 64, 14, 40)), (1.12, (.20, -.365, 0, 66, 10, 52)), (1.6, (.20, -.365, 0, 66, 10, 52))], fR=[(0, (-.115, -.07, 0, 0, -8, 0)), (.56, (-.12, -.07, 0, 0, -10, 0)), (.80, (-.17, -.09, 0, 14, -20, -14)), (1.04, (-.25, -.10, .015, 44, -26, -50)), (1.22, (-.27, -.11, 0, 46, -26, -58)), (1.6, (-.27, -.11, 0, 46, -26, -58))],
    kneeL=[(0, (.37, -.93, 0)), (.40, (.75, -.8, .1)), (.62, (.7, -.7, .5)), (.98, (.85, -.1, .55)), (1.6, (.85, -.1, .55))], kneeR=[(0, (-.14, -.99, 0)), (.55, (-.25, -.9, .4)), (.80, (-.5, -.3, .8)), (1.12, (-1, -.1, .22)), (1.22, (-1, -.1, .26)), (1.6, (-1, -.1, .24))]).items()}
def lyefoot(sd, x, y, z, pitch, yaw, roll):
    a, b = S.h[sd + "Foot"], S.h[sd + "Toes"]; R = Rz(yaw) @ Ry(roll) @ Rx(-pitch); toe = max(0, -pitch)
    if pitch < 0: A, R, toe = S.foot(sd, x, y, pitch, yaw, pivot="ball", toe=toe)
    else: A = Vector((x, y, .1))
    A, R, toe = sit(sd, (A, R, toe)); return A + Vector((0, 0, z)), R, toe
def body_low(P, q, *keys): k = [i for i, b in enumerate(BN) if any(x in b for x in keys)]; return float(np.quantile(P[np.isin(DOM, k), 2], q))
def death(i):
    t = i / FPS; q = {k: f(t) for k, f in D.items()}; q = {k: v if np.isscalar(v) else tuple(map(float, v)) for k, v in q.items()}; q["feet"] = {"Left": lyefoot("Left", *q.pop("fL")), "Right": lyefoot("Right", *q.pop("fR"))}; dl = dict(h=0., L=0., R=0.); hx = q["hip"]; hL, hR = q["handL"], q["handR"]; hp = q["head"]; dh = 0.; s1 = smooth((t - .92) / .22)
    for _ in range(5):                                                       # lie on the floor, not in it: hips, arms and head are set by the skinned mesh
        q["hip"] = (hx[0], hx[1], hx[2] + dl["h"]); q["handL"] = (hL[0], hL[1], hL[2] + dl["L"]); q["handR"] = (hR[0], hR[1], hR[2] + dl["R"]); q["head"] = (hp[0] + dh, hp[1], hp[2]); P = skin(pose(q)); lo = body_low(P, .02, "Hips", "Spine", "Chest", "UpperLeg"); dl["h"] -= min(0, lo) if s1 <= 0 else min(0, lo) + max(0, lo) * s1
        for k, n in (("L", "Left"), ("R", "Right")): lo = body_low(P, .01, n + "Hand", n + "LowerArm"); dl[k] -= min(0, lo) + max(0, lo) * smooth((t - 1.0) / .12) * (0 if 1.06 < t < 1.06 else 1)
        lo = body_low(P, .02, "Head"); dh += (min(0, lo) + max(0, lo) * smooth((t - 1.0) / .1)) * -180
    return q
clip("A_Zombie_Death", ND, death, False, dict(settled_second=1.25))
if "A_Zombie_Death" in CL: P = skin(CL["A_Zombie_Death"]["M"][-1]); result["death rest height mm"] = {k: round(low(P, k) * 1000) for k in ("Head", "Chest", "Hips", "LeftHand", "LeftLowerArm", "RightHand", "RightLowerArm", "LeftLowerLeg", "LeftFoot", "RightUpperLeg", "RightLowerLeg", "RightFoot")}
if "A_Zombie_Death" in CL: k = np.where(P[:, 2] < -.01)[0]; result["death: vertices more than 10 mm under the floor"] = dict(count=len(k), of=len(P), by_bone={b: int(sum(BN[DOM[i]] == b for i in k)) for b in {BN[DOM[i]] for i in k}}, size_mm=[round(float(x) * 1000) for x in np.ptp(V0[k], axis=0)[:3]] if len(k) and "V0" in globals() else 0, rest=[[round(float(c), 2) for c in V0h[i][:3]] for i in k[:: max(1, len(k) // 12)]])
if os.environ.get("FEET"): C_ = CL["A_Zombie_Walk"]; print("FEET", [(i, round(low(P, "LeftFoot", "LeftToes") * 1000), round(low(P, "RightFoot", "RightToes") * 1000)) for i, P in enumerate(map(skin, C_["M"]))])
