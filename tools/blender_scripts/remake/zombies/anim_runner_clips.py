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
def clip(name, n, fn, loop, meta):
    if ONLY and name[9:] not in ONLY: return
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
