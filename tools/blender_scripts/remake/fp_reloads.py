# md remake: A_FP_LMG_Reload (4.2 s), A_FP_EnergyRifle_Reload (2.4 s) and, with SMG_ON, A_FP_SMG_Reload (1.8 s), made for the guns' real reload times at natural speed (exec'd by fp_hands_v2.py when it gets a fourth argument).
# The gun's pose comes from A_FP_Rifle_Reload over a new time map plus small kicks; the left hand and Prop_Mag are new. Prop_Mag moves the magazine only between detach and attach: straight down until it is clear, away, back, straight up.
exec(open(RD + "fp_reload_holds.py", encoding="utf-8").read())
def mlerp(a, b, t): q = a.to_quaternion().slerp(b.to_quaternion(), t).to_matrix().to_4x4(); q.translation = a.translation.lerp(b.translation, t); return q
def pch(T, V):
    """monotone cubic through keys: no overshoot, rests on repeated values"""
    T = np.array(T, float); V = np.array(V, float); V = V.reshape(len(T), -1); h = np.diff(T)[:, None]; d = np.diff(V, axis=0) / h; m = np.zeros_like(V); w1 = 2 * h[1:] + h[:-1]; w2 = h[1:] + 2 * h[:-1]; ok = d[:-1] * d[1:] > 0
    with np.errstate(all='ignore'): m[1:-1] = np.where(ok, (w1 + w2) / (w1 / np.where(ok, d[:-1], 1) + w2 / np.where(ok, d[1:], 1)), 0)
    def f(t):
        t = min(max(t, T[0]), T[-1]); i = min(max(int(np.searchsorted(T, t, 'right')) - 1, 0), len(T) - 2); H = T[i + 1] - T[i]; s = (t - T[i]) / H; return (2*s**3 - 3*s*s + 1) * V[i] + (s**3 - 2*s*s + s) * H * m[i] + (3*s*s - 2*s**3) * V[i + 1] + (s**3 - s*s) * H * m[i + 1]
    return f
def ql(Q):
    o = [np.array(q, float) for q in Q]
    for i in range(1, len(o)): o[i] = -o[i] if o[i] @ o[i - 1] < 0 else o[i]
    return o
def qm(q): return Quaternion(q / np.linalg.norm(q)).to_matrix()
def hand_path(K):
    """K = [(t, 4x4 hand, curls)]: smooth path through the poses"""
    T = [k[0] for k in K]; P = pch(T, [k[1][:3, 3] for k in K]); Qh = pch(T, ql([quat(k[1]) for k in K])); Fq = {s: pch(T, ql([Matrix(basis(s, k[2]).tolist()).to_quaternion() for k in K])) for s in SEGS}
    def f(t): H = np.eye(4); H[:3, :3] = np.array(qm(Qh(t))); H[:3, 3] = P(t); return H, {s: Quaternion(Fq[s](t) / np.linalg.norm(Fq[s](t))) for s in SEGS}
    return f
def tr4(v): M = np.eye(4); M[:3, 3] = v; return M
def about(p, ax, deg): return tr4(p) @ rot4(ax, deg) @ tr4(-np.array(p))
def ease(C, k): return {n: ((v * k if np.isscalar(v) else np.array(Quaternion().slerp(Matrix(v.tolist()).to_quaternion(), k).to_matrix())) if n in SEGS else v) for n, v in C.items()}
def off(H, mm): T = H.copy(); T[:3, 3] += H[:3, 2] * mm / 1000; return T
SRC_A = bpy.data.actions["A_FP_Rifle_Reload"]; rig.animation_data_create(); rig.animation_data.action = SRC_A; rig.animation_data.action_slot = SRC_A.slots[0]; SF = []
for f in range(121): sc.frame_set(f); SF.append({b.name: (rig.matrix_world @ b.matrix).normalized() for b in rig.pose.bones})
assert all(p.rotation_mode == 'QUATERNION' for p in rig.pose.bones), {p.name: p.rotation_mode for p in rig.pose.bones}
def spose(x): i = min(int(x), 119); return {n: mlerp(SF[i][n], SF[i + 1][n], x - i) for n in SF[0]}
import pickle
_hc = os.environ.get("BL_HOLD_CACHE"); FAST = bool(os.environ.get("BL_FAST"))      # both only for quick tests
if _hc and os.path.exists(_hc): _q = pickle.load(open(_hc, "rb")); HOLDS = {k: (v[0], v[1], field("energy_parts.py" if k == "cell" else "lmg_parts.py", [k]), v[2]) for k, v in _q.items()}
else:
    HOLDS = solve_holds()
    if _hc: pickle.dump({k: (v[0], v[1], v[3]) for k, v in HOLDS.items()}, open(_hc, "wb"))
H0, C0 = SETS["Rifle"][1], HOLD["Rifle"]; RIGHT = [b.name for b in rig.data.bones if b.name.startswith("Right")]; ORDER = [b.name for b in rig.data.bones]; RELOADS = {}
HINGE = np.array((0, -.2220, .0560)); OPENC = {n: (v * .30 if "Proximal" in n else v * .40) for n, v in OLDC.items()}; WIDE = {"LeftThumbProximal": rot3((1, 0, 0), .55) @ rot3((0, 0, 1), -.35), "LeftThumbIntermediate": rot3((1, 0, 0), .10), "LeftThumbDistal": rot3((1, 0, 0), .05)}; _sw = swing(both(HOLDS["cell"][2], field("energy_parts.py", ENE_BODY)), HOLDS["cell"][0], HOLDS["cell"][1]); result["thumb off the cell"] = [round(_sw[0] * 1000, 1), round(_sw[2] * 1000, 1), _sw[3]]; WIDE_C = {"LeftThumbProximal": _sw[1], "LeftThumbIntermediate": HOLDS["cell"][1]["LeftThumbIntermediate"], "LeftThumbDistal": HOLDS["cell"][1]["LeftThumbDistal"]}; OPENC.update(WIDE)      # thumb swung clear
def cov(deg): return about(HINGE, (1, 0, 0), deg)
def key_action(nm, n, frame_fn):
    a = SRC_A.copy(); a.name = nm; a.use_fake_user = True; a.layers[0].strips[0].channelbags[0].fcurves.clear(); rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; pv = {}
    for f in range(n + 1):
        P = frame_fn(f)
        for b in ORDER:
            p = rig.pose.bones[b]; M = (P[PAR[b]] @ RESTM[PAR[b]].inverted() @ RESTM[b]).inverted() @ P[b] if b in PAR else RESTM[b].inverted() @ P[b]; l, q, _ = M.decompose()
            if b in pv and q.dot(pv[b]) < 0: q.negate()
            pv[b] = q; p.rotation_quaternion = q; p.keyframe_insert("rotation_quaternion", frame=f, group=b)
            if b not in PAR or b.endswith("UpperArm") or b.startswith("Prop"): p.location = l; p.keyframe_insert("location", frame=f, group=b)
    return a
def build(nm, secs, smap, kick, hold_t, Dkeys, tilt, holdk, parts, script, coverk=None, show=None, free_=None, magp=None, low=None):
    """smap: time -> frame of the rifle's reload; kick: (time, pitch deg, down m) small shoves; hold_t = (grip, detach, attach, let go); Dkeys: (time, x, y, z, turn deg) of the magazine in gun space; show: (time, x, y, z, pitch, yaw, roll) extra carry of the whole gun in view space, so the work stays in the picture; free_: (keys to the magazine, keys back), own free moves; magp: parts of the magazine; low: (time, metres) both arms, gun and magazine lowered together after the arms are solved"""
    n = int(round(secs * 60)); SM = pch([a for a, _ in smap], [b for _, b in smap]); tg, td, ta, tl = hold_t; DK = pch([k[0] for k in Dkeys], [k[1:] for k in Dkeys]); SH = pch([k[0] for k in show], [k[1:] for k in show]) if show else (lambda t: np.zeros(6)); Hm, Cm, _, _ = HOLDS[holdk]; ax = tilt
    LO = pch([k[0] for k in low], [k[1] for k in low]) if low else None
    def D(t): x, y, z, r = DK(t); c = Hm[:3, 3]; return tr4((x, y, z)) @ about(c, ax, r)
    th = pch([a for a, _ in coverk[0]], [b for _, b in coverk[0]]) if coverk else (lambda t: np.zeros(1))
    segs = []      # (from, to, function): holds and the free moves between them
    dwn = lambda z, x=8: tr4((x / 1000, 0, -z / 1000)) @ H0
    side_ = lambda H, C: (tr4((.075, .010, .030)) @ off(H, 16), {**ease(C, .45), **WIDE})      # off the open cover to the side: the carry handle is in front of it
    lift = lambda H, C: (tr4((0, -.020, 0)) @ off(H, 18), {**ease(C, .5), **{n: C[n] for n in SEGS if "Thumb" in n}})      # up and forward off the cover, the fingers open, the thumb does not swing yet: 2 mm clear in every frame
    pre = lambda H, C, q=38: (off(H, q), {**ease(C, .35), **WIDE})
    if coverk:
        (o0, o1), (c0, c1) = coverk[1]; Hc, Cc, _, _ = HOLDS["cover"]; K = lambda t: cov(float(th(t)[0])) @ Hc
        W1 = frame((-.55, -.75, .10), (.35, .10, .9), (.175, -.190, .085)); W2 = frame((-.35, -.9, .05), (.75, -.15, .5), (.190, -.200, -.020)); W3 = frame((-.2, -.95, .0), (.6, .0, -.6), (.150, -.260, -.030)); ho = OPENC
        segs = [(0, o0, hand_path([(0, H0, C0), (.07, dwn(9), OPENC), (.14, dwn(42), OPENC), (.22, dwn(75, 60), OPENC), (.37, W1, ho), (o0 - .05, *lift(K(o0), Cc)), (o0, K(o0), Cc)])), (o0, o1, lambda t: (K(t), None, Cc)),
                (o1, tg, hand_path([(o1, K(o1), Cc), (o1 + .035, *pre(K(o1), Cc, 9)), (o1 + .11, *side_(K(o1), Cc)), ((o1 + tg) / 2, W2, ho), (tg - .10, *pre(Hm, Cm, 55)), (tg, Hm, Cm)])), (tg, tl, lambda t: (D(t) @ Hm, None, Cm)),
                (tl, c0, hand_path([(tl, Hm, Cm), (tl + .09, *pre(Hm, Cm, 55)), ((tl + c0) / 2, W2, ho), (c0 - .11, *side_(K(c0), Cc)), (c0 - .04, *pre(K(c0), Cc, 7)), (c0, K(c0), Cc)])), (c0, c1, lambda t: (K(t), None, Cc)),
                (c1, secs, hand_path([(c1, K(c1), Cc), (c1 + .05, *lift(K(c1), Cc)), (c1 + .18, W1, ho), (secs - .15, dwn(75, 60), OPENC), (secs - .10, dwn(42), OPENC), (secs - .055, dwn(9), OPENC), (secs, H0, C0)]))]      # up off the cover first, then back
    elif free_: segs = [(0, tg, hand_path(free_[0])), (tg, tl, lambda t: (D(t) @ Hm, None, Cm)), (tl, secs, hand_path(free_[1]))]
    else:
        W4 = frame((-.45, -.85, .1), (.75, -.2, -.45), (.130, -.190, -.105))
        segs = [(0, tg, hand_path([(0, H0, C0), (.06, dwn(9), OPENC), (.12, dwn(42), OPENC), (.20, dwn(75, 60), OPENC), (tg - .09, off(Hm, 50), {**ease(Cm, .35), **WIDE_C}), (tg - .034, off(Hm, 1.5), {**ease(Cm, .88), **WIDE_C}), (tg, Hm, Cm)])), (tg, tl, lambda t: (D(t) @ Hm, None, Cm)),
                (tl, secs, hand_path([(tl, Hm, Cm), (tl + .034, off(Hm, 1.5), {**ease(Cm, .88), **WIDE_C}), (tl + .10, off(Hm, 50), {**ease(Cm, .35), **WIDE_C}), (secs - .20, dwn(75, 60), OPENC), (secs - .13, dwn(42), OPENC), (secs - .065, dwn(9), OPENC), (secs, H0, C0)]))]
    def left(t):
        for a, b, fn in segs:
            if t <= b + 1e-9:
                o = fn(t); return (o[0], {s: Matrix(basis(s, o[2]).tolist()).to_quaternion() for s in SEGS}) if len(o) == 3 else o
        return o
    F_ = field(script, parts); FC = field(script, ["cover"]) if coverk else None; FM = field(script, magp or (["box", "belt", "rows"] if coverk else ["cell"])); L = []; free = np.zeros(n + 1); UP = np.zeros((n + 1, 3)); near = [(0, H0[:3, 2]), (secs, H0[:3, 2]), (tg, Hm[:3, 2]), (tl, Hm[:3, 2])] + ([(q, K(q)[:3, 2]) for k in coverk[1] for q in k] if coverk else []); WHO = {}; DV = []
    for f in range(n + 1):
        t = f / 60; H, bas = left(t); CC = {s_: np.array(bas[s_].to_matrix()) for s_ in SEGS}; V_ = skin(H, CC); Dm = D(t) if td <= t <= ta else np.eye(4)
        def dist(V, t=t, Dm=Dm):
            d = F_(V); A = lambda M, Q: (np.c_[Q, np.ones(len(Q))] @ np.linalg.inv(M).T)[:, :3]
            if FC: d = np.minimum(d, FC(A(cov(float(th(t)[0])), V)))
            return np.minimum(d, FM(A(Dm, V)))
        DV.append(dist); d = 0. if FAST else float(dist(V_).min()); held = any(len(fn(min(max(t, a), b))) == 3 for a, b, fn in segs if a - 1e-9 <= t <= b + 1e-9)
        tq, nq = min(near, key=lambda a: abs(a[0] - t)); u = 1 - sm(.12, .30, abs(t - tq)); v = np.array((1, 0, 0)) * (1 - u) + nq * u; UP[f] = v / np.linalg.norm(v)
        if not held and d < -.003:                                                                       # a free move that brushes the gun goes round it on the player's side
            WHO[f] = (round(d * 1000), SB[int(np.argmin([float(dist(V_[DOM == i]).min()) for i in range(len(SB))]))][4:])
            while free[f] < .024 and float(dist(V_ + UP[f] * free[f]).min()) < -.0008: free[f] += .003
        L.append((H, bas, d, held))
    DIST = lambda f, x, o: DV[f](skin(x[0], {s_: np.array(x[1][s_].to_matrix()) for s_ in SEGS}) + o).min()
    pu = np.max([np.roll(free, q) for q in range(-3, 4)], 0) if free.max() > 0 else free; ker = np.hanning(9)[1:-1]; pu = np.convolve(np.pad(pu, 3), ker / ker.sum(), "valid"); pu *= np.array([min(sm(0, .06, min(abs(f / 60 - q) for q, _ in near)), 1) for f in range(n + 1)]); G0 = np.array(SF[0]["RightHand"] @ GRIP_R.inverted()); PM = np.linalg.inv(G0) @ np.array(SF[0]["Prop_Mag"])
    def fr(f):
        t = f / 60; S = spose(float(SM(t)[0])); pit = dn = 0
        for t0, p_, d_ in kick: q = (t - t0) / .055; e = q * math.exp(1 - q) if q > 0 else 0; pit += p_ * e; dn += d_ * e
        w_ = SH(t); G = np.array(S["RightHand"] @ GRIP_R.inverted()); c_ = G[:3, 3].copy(); G = tr4(w_[:3]) @ about(c_, (1, 0, 0), w_[3]) @ about(c_, (0, 0, 1), w_[4]) @ about(c_, (0, 1, 0), w_[5]) @ G @ tr4((0, 0, -dn)) @ about((0, .05, 0), (1, 0, 0), pit); P = dict(S); RH0 = S["RightHand"]; P["RightHand"] = Matrix(G.tolist()) @ GRIP_R; H, bas, _, held = L[f]; H = H.copy(); H[:3, 3] += 0 if held else UP[f] * pu[f]
        for b in RIGHT:
            if b not in ("RightUpperArm", "RightLowerArm", "RightHand"): P[b] = P["RightHand"] @ RH0.inverted() @ S[b]
        P["RightUpperArm"], P["RightLowerArm"], _, _ = solve_arm("Right", P["RightHand"]); P["LeftHand"] = Matrix((G @ H).tolist()); P["LeftUpperArm"], P["LeftLowerArm"], _, _ = solve_arm("Left", P["LeftHand"])
        for s_ in SEGS: P[s_] = P[PAR[s_]] @ Matrix(LOC[s_].tolist()) @ bas[s_].to_matrix().to_4x4()
        P["Prop_Mag"] = Matrix((G @ (D(t) if td <= t <= ta else np.eye(4)) @ PM).tolist())
        if low:
            T_ = Matrix.Translation((0, 0, -float(LO(t)[0]))); P = {b: T_ @ M if b.startswith(("Left", "Right", "Prop")) else M for b, M in P.items()}
        return P
    key_action(nm, n, fr); r = {"seconds": secs, "frames": n, "detach_frame": round(td * 60), "attach_frame": round(ta * 60), "detach_seconds": td, "attach_seconds": ta}
    if coverk: r["cover_deg"] = [round(float(th(f / 60)[0]), 2) for f in range(n + 1)]
    RELOADS[nm] = r; result[nm] = {"hand to gun, held, deepest mm": round(min(x[2] for x in L if x[3]) * 1000, 1), "free, before the push": {f: WHO[f] for f in sorted(WHO)}, "free, after": {f: v for f, v in ((f, round(float(DIST(f, x, UP[f] * pu[f])) * 1000)) for f, x in enumerate(L) if f in WHO) if v < -2}, "held worst": sorted((round(x[2] * 1000, 1), f, SB[int(np.argmin([float((F_(skin(x[0], {s_: np.array(x[1][s_].to_matrix()) for s_ in SEGS})))[DOM == i].min()) for i in range(len(SB))]))]) for f, x in enumerate(L) if x[3])[:60:6], "free moves pushed mm": [(f, round(float(v) * 1000)) for f, v in enumerate(pu) if v > .001][::4], "gaps": gaps(HOLDS[holdk][2], Hm, Cm)}
POSE_L = eval(os.environ.get("BL_POSE_L", "(.07, -.09, .06, -14, 16, -4)")); POSE_E = eval(os.environ.get("BL_POSE_E", "(.05, -.05, .05, -22, 8, -8)"))
if os.environ.get("BL_ONLY") != "SMG":      # BL_ONLY, BL_SMG_CACHE: quick tests
    LS = [(0, 0, 0, 0, 0, 0, 0), (.10, 0, 0, 0, 0, 0, 0), (.62, *POSE_L), (3.72, *POSE_L), (4.2, 0, 0, 0, 0, 0, 0)]; ES = [(0, 0, 0, 0, 0, 0, 0), (.40, *POSE_E), (1.80, *POSE_E), (2.4, 0, 0, 0, 0, 0, 0)]
    build("A_FP_LMG_Reload", 4.2, [(0, 0), (.42, 21), (.6, 24), (2.81, 91), (2.87, 93), (3.05, 100), (3.62, 103), (4.2, 120)], [(.64, .8, .001), (1.54, -.5, .003), (2.85, 1.6, -.004), (3.66, -1.8, .006)], (1.49, 1.55, 2.8666667, 2.93),
          [(1.55, 0, 0, 0, 0), (1.83, 0, 0, -.118, 0), (2.13, .44, .02, -.270, 34), (2.27, .44, .02, -.270, 34), (2.60, 0, 0, -.118, 0), (2.8666667, 0, 0, 0, 0)], (0, 1, 0), "box", LMG_BODY, "lmg_parts.py",
          ([(0, 0), (.66, 0), (1.0, 75), (3.51, 75), (3.67, 0), (4.2, 0)], ((.60, 1.05), (3.46, 3.74))), LS, low=[(0, 0), (.08, 0), (.42, .062), (2.80, .062), (3.0, .070), (3.75, .062), (4.0833333, 0), (4.2, 0)])      # low: mt, the right forearm filled 11.6 % of the picture
    build("A_FP_EnergyRifle_Reload", 2.4, [(0, 0), (.30, 20), (.42, 24), (1.60, 91), (1.64, 93), (1.80, 101), (2.4, 120)], [(.46, -.5, .002), (1.63, 1.4, -.004)], (.40, .4666667, 1.6333333, 1.72),
          [(.4666667, 0, 0, 0, 0), (.68, 0, 0, -.100, 0), (.94, .43, .02, -.255, 34), (1.10, .43, .02, -.255, 34), (1.42, 0, 0, -.100, 0), (1.6333333, 0, 0, 0, 0)], (0, 1, 0), "cell", ENE_BODY, "energy_parts.py", None, ES)
if globals().get("SMG_ON"):      # the SMG's own reload: gun pose from its old clip over a new time map, the magazine slides out of the pistol grip along its own slant
    SRC_A = bpy.data.actions["A_FP_SMG_Reload"]; SRC_A.name = "_old_SMG_Reload"; rig.animation_data.action = SRC_A; rig.animation_data.action_slot = SRC_A.slots[0]; SF = []
    for f in range(121): sc.frame_set(f); SF.append({b.name: (rig.matrix_world @ b.matrix).normalized() for b in rig.pose.bones})
    H0, C0 = SETS["SMG"][1], HOLD["SMG"]; _mc = os.environ.get("BL_SMG_CACHE")
    if _mc and os.path.exists(_mc): _q = pickle.load(open(_mc, "rb")); HOLDS["smgmag"] = (_q[0], _q[1], field("smg_parts.py", ["mag"]), _q[2])
    else:
        HOLDS["smgmag"] = smg_mag()
        if _mc: q_ = HOLDS["smgmag"]; pickle.dump((q_[0], q_[1], q_[3]), open(_mc, "wb"))
    Hm, Cm = HOLDS["smgmag"][:2]; ALL_ = field("smg_parts.py", SMG_ALL); OPENS = {n: (v * .30 if "Proximal" in n else v * .40) for n, v in OLDC.items()}
    TH = lambda C, sw: {"LeftThumbProximal": sw[1], "LeftThumbIntermediate": C["LeftThumbIntermediate"], "LeftThumbDistal": C["LeftThumbDistal"]}; s0, s1 = swing(ALL_, H0, C0), swing(both(ALL_, HOLDS["smgmag"][2]), Hm, Cm); W0_, W1_ = TH(C0, s0), TH(Cm, s1); result["SMG thumb off front grip, magazine"] = [round(q[k] * 1000, 1) for q in (s0, s1) for k in (0, 2)]; result["SMG magazine hold"] = {"curls": [round(Cm[n]) for n in SEGS[:12]], "wrist": Hm[:3, 3].round(4).tolist(), "lay": HOLDS["smgmag"][3]}
    POSE_S = eval(os.environ.get("BL_POSE_S", "(.09, -.10, .03, -16, 10, -50)")); tg, td, ta, tl, e_ = .30, .35, 1.2166667, 1.29, 1.8; DY = .15 * .118
    f0_ = [(0, H0, C0), (.05, off(H0, 7), {**ease(C0, .70), **W0_}), (.12, off(H0, 48), {**OPENS, **W0_}), (tg - .085, off(Hm, 48), {**ease(Cm, .35), **W1_}), (tg - .03, off(Hm, 3), {**ease(Cm, .75), **W1_}), (tg, Hm, Cm)]
    f1_ = [(tl, Hm, Cm), (tl + .03, off(Hm, 3), {**ease(Cm, .75), **W1_}), (tl + .10, off(Hm, 48), {**ease(Cm, .35), **W1_}), (e_ - .15, off(H0, 48), {**OPENS, **W0_}), (e_ - .06, off(H0, 7), {**ease(C0, .70), **W0_}), (e_, H0, C0)]
    build("A_FP_SMG_Reload", e_, [(0, 0), (.24, 20), (.34, 24), (1.16, 91), (1.2166667, 93), (1.36, 101), (e_, 120)], [(.35, -.5, .002), (1.2166667, 1.4, -.004)], (tg, td, ta, tl),
          [(td, 0, 0, 0, 0), (.54, 0, DY, -.118, 0), (.74, .36, .05, -.260, 30), (.84, .36, .05, -.260, 30), (1.05, 0, DY, -.118, 0), (ta, 0, 0, 0, 0)], (0, 1, 0), "smgmag", SMG_ALL, "smg_parts.py", None, [(0, 0, 0, 0, 0, 0, 0), (.32, *POSE_S), (1.30, *POSE_S), (e_, 0, 0, 0, 0, 0, 0)], (f0_, f1_), ["mag"], low=[(0, 0), (.10, 0), (.30, .012), (1.05, .012), (1.24, .034), (1.38, .030), (1.66, 0), (e_, 0)])
    bpy.data.actions.remove(SRC_A)
