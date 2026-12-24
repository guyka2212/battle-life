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
        f, u = P.get("clav" + k, (0, 0)); M[sd + "Shoulder"] = mat(C @ Rz(-sg * f) @ Ry(-sg * u) @ R3(S.rest[sd + "Shoulder"]), S.carry("Chest", M, sd + "Shoulder").translation); M[sd + "UpperArm"] = S.carry(sd + "Shoulder", M, sd + "UpperArm"); h = Vector(P["hand" + k]); w = P.get("w" + k, 0.); W = (Cw @ Vector(P.get("handc" + k, h))).lerp(h, w) if w else Cw @ h; pl, pm = Vector(P["pole" + k]), Vector(P["palm" + k]); wp = P.get("wp" + k, 0.)
        zarm(M, sd, W, (C @ pl).lerp(pl, wp), (C @ pm).lerp(pm, wp), *P["wrist" + k])
        A, R, toe = P["feet"][sd]; Hj = (M["Hips"] @ S.ri["Hips"]) @ S.h[sd + "UpperLeg"]; W2, g = S.limb(M, sd + "UpperLeg", sd + "LowerLeg", sd + "Foot", Hj, A, P["knee" + k], Vector((1, 0, 0)), -1, "leg" + k); M[sd + "Foot"] = mat(R @ R3(S.rest[sd + "Foot"]), W2); c = S.h[sd + "Toes"] - S.h[sd + "Foot"]; M[sd + "Toes"] = mat(R @ Rx(-toe) @ R3(S.rest[sd + "Toes"]), W2 + R @ c); K = M[sd + "LowerLeg"].translation; S.stat.setdefault("knee" + k, []).append(math.degrees((Hj - K).angle(W2 - K)))
    return M
CL = {}
def clip(name, n, fn, loop, meta):
    if ONLY and name[9:] not in ONLY: return
    S.err = {}; S.stat = {}; fr = [pose(fn(i % n if loop else i)) for i in range(n + 1)]; CL[name] = dict(n=n, M=fr, basis=[S.basis(M) for M in fr], meta=dict(loop=loop, **meta)); lo = [min(low(P, "Foot", "Toes"), 9) for P in map(skin, fr)]; al = [float(skin(M)[:, 2].min()) for M in fr[::2]]
    result[name] = dict(reach_mm={k: round(v * 1000, 1) for k, v in S.err.items()}, ranges={k: [round(min(v)), round(max(v))] for k, v in S.stat.items()}, lowest_mm=[round(min(al) * 1000), round(max(al) * 1000)], feet_mm=[round(min(lo) * 1000), round(max(lo) * 1000)])
def lag(x, T, f, z=.45):
    """dead weight: periodic signal through a spring (f Hz, damping z), exact loop because it is done per harmonic"""
    x = np.asarray(x, float); w = np.fft.rfftfreq(len(x), T / len(x)); return np.fft.irfft(np.fft.rfft(x) * (f * f / (f * f - w * w + 2j * z * f * w)), len(x))
# ====================================================================== WALK
T, V, NW = .9, 2.0, 54; tt = np.arange(NW) / NW
GS = {"Right": dict(u0=0., u1=.54, x=-.095, yf=-.40, strike=16, off=52, a1=.16, a2=.50, yaw=-4), "Left": dict(u0=.50, u1=.93, x=.125, yf=-.27, strike=0, off=36, a1=.02, a2=.52, yaw=24)}
WK = Walker(S, T, V, GS, dict(keys=[(.34, .30, .20, -46, 0), (.68, .80, .15, -4, 0)], damp=(.8, .8)))
def drag(t):
    """the bad leg: the front of the boot never leaves the floor, it is pulled along turned out, then slaps flat"""
    q = GS["Left"]; dur = (q["u1"] - q["u0"]) % 1; k = ((t - q["u0"]) % 1) / dur
    if k <= 1: return WK.stance("Left", k)
    L = 1 - dur; b = (k - 1) * dur / L; y0 = q["yf"] + V * T * dur; h = V * T * L; h1, h2 = 2 * b ** 3 - 3 * b * b + 1, b ** 3 - 2 * b * b + b; y = h1 * y0 + (1 - h1) * q["yf"] + (h2 + b ** 3 - b * b) * h * .75 + .10 * math.sin(math.pi * b) ** 2 * (1 - b); p = -q["off"] * (1 - .16 * math.sin(math.pi * b)) * (1 - smooth((b - .80) / .20)); yaw = q["yaw"] + 9 * math.sin(math.pi * b) ** 2; return S.foot("Left", q["x"] + .035 * math.sin(math.pi * b), y, p, yaw, pivot="ball", toe=-p)
def walk_curves():
    c = lambda ph, k=1: np.cos(TAU * (k * tt - ph)); b = lambda t0, w: np.array([bump(t, t0, w) for t in tt]); d = {}
    load = b(.62, .10); good = b(.24, .16)                                                              # weight falls on the bad leg / hauls itself over the good one
    d["x"] = -.080 * good + .040 * load; d["y"] = .022 * c(.10) + .012 * c(.3, 2); d["z"] = -.055 - .048 * load + .012 * good - .012 * b(.04, .07); d["hp"] = 7 + 5 * load + 1.5 * c(.05, 2); d["hr"] = 10 * good - 7 * load; d["hy"] = -9 * c(.0)
    d["sp"] = -1 + 5 * lag(load, T, 3.2) - 3 * good; d["sr"] = -26 * lag(good, T, 4) + 17 * lag(load, T, 4); d["sy"] = 14 * lag(c(.02), T, 4)
    sway = d["hr"] + d["sr"]; d["hdr"] = 1.1 * lag(sway - sway.mean(), T, 1.9, .35) - 9; d["hdp"] = -5 + 11 * (lag(load, T, 2.4, .35) - load.mean()) * 1.3; d["hdy"] = 5 * lag(c(.02), T, 1.6, .4) + 4
    d["ly"] = lag(-.050 * c(.55) - .05 * load, T, 2.6); d["lz"] = lag(-.045 * load + .03 * good, T, 2.4, .3) * 1.6; d["lx"] = lag(-.03 * c(.2), T, 2.2); d["lw"] = 30 + 26 * lag(c(.30), T, 1.9, .3); d["ls"] = 16 * lag(c(.75), T, 1.8, .3)
    d["ry"] = lag(.17 * c(.02), T, 1.5, .4); d["rx"] = lag(-.05 * good + .04 * load, T, 1.6, .3) * 1.5; d["rw"] = 14 + 24 * lag(c(.12), T, 1.7, .3); d["rs"] = 12 * lag(c(.5), T, 1.8, .3); d["load"], d["good"] = load, good; return d
if not ONLY or "Walk" in ONLY: WC = walk_curves()
def walk(i):
    q = {k: float(v[i]) for k, v in WC.items()}; t = i / NW; R = WK("Right", t); fy = 24
    return dict(hip=(q["x"], q["y"], q["z"]), hrot=(q["hp"], q["hr"], q["hy"]), spine=(q["sp"], q["sr"], q["sy"]), head=(q["hdp"], q["hdr"], q["hdy"]), clavL=(8, 4 + 5 * q["good"]), clavR=(2, -4 + 8 * q["load"]),
        handL=(.27 + q["lx"], -.61 + q["ly"], 1.20 + q["lz"]), poleL=(.55, .25, -.85), palmL=(-.25, .15, -1), wristL=(q["lw"], q["ls"]), handR=(-.27 + q["rx"], -.27 + q["ry"], .765 + .25 * abs(q["ry"])), poleR=(-.45, 1, -.1), palmR=(.85, .5, 0), wristR=(q["rw"], q["rs"]),
        feet={"Left": drag(t), "Right": R[:3]}, kneeL=Rz(20) @ Vector((0, -1, 0)), kneeR=Rz(-6) @ Vector((0, -1, 0)))
clip("A_Zombie_Walk", NW, walk, True, dict(speed=V, contacts=dict(left=[GS["Left"]["u0"], GS["Left"]["u1"]], right=[0., GS["Right"]["u1"]]), left_foot="drags on its toe between contacts, never leaves the floor"))
if os.environ.get("FEET"): C_ = CL["A_Zombie_Walk"]; print("FEET", [(i, round(low(P, "LeftFoot", "LeftToes") * 1000), round(low(P, "RightFoot", "RightToes") * 1000)) for i, P in enumerate(map(skin, C_["M"]))]); print("SAT", [(i, k) for i, M in enumerate(C_["M"]) for k in ("Left", "Right") if ((M["Hips"] @ S.ri["Hips"] @ S.h[k + "UpperLeg"]) - (walk(i % NW)["feet"][k][0])).length > .8495])
