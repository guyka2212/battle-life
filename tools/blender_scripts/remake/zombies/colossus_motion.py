from mathutils import Quaternion
# md: Colossus motion (exec'd after the parts and rig files; needs `rig`). A pose = displacement matrices D[bone] in armature space; basis() turns them into bone keys.
# Body clips: function of seconds -> pose settings. Worms: each is a smooth curve from inside the skull to its tip; ten evenly spaced bones ride on it, so the worm can stretch and pull in.
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE"); FPS = 60; NB = [b.name for b in rig.data.bones]; PAR = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}; RM = {b.name: np.array(b.matrix_local, float) for b in rig.data.bones}; HEADP = {n: RM[n][:3, 3].copy() for n in NB}; RL = {n: np.linalg.inv(RM[PAR[n]]) @ RM[n] if PAR[n] else RM[n] for n in NB}
A3 = lambda x: np.asarray(x, float)
def rot(ax, deg): return np.array(Matrix.Rotation(math.radians(deg), 3, Vector([float(v) for v in ax])))
def eul(p, y, r): return rot((0, 0, 1), y) @ rot((1, 0, 0), p) @ rot((0, 1, 0), r)                                  # pitch (+ = nose up for something facing -Y ... see head()), yaw, roll
def about(c, R, t=(0, 0, 0)): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = A3(c) - R @ A3(c) + A3(t); return M
def ap(M, p): return M[:3, :3] @ A3(p) + M[:3, 3]
def fr(y, n): y = A3(y) / np.linalg.norm(y); x = np.cross(y, n); x /= np.linalg.norm(x); return np.stack([x, y, np.cross(x, y)], 1)
def st(a, b, x): t = min(1., max(0., (x - a) / (b - a))); return t * t * t * (t * (6 * t - 15) + 10)
def key(t, ks):
    """eased keys [(second, value)]"""
    for (a, u), (b, v) in zip(ks[:-1], ks[1:]):
        if t <= b: return A3(u) + (A3(v) - A3(u)) * st(a, b, t) if np.ndim(u) else u + (v - u) * st(a, b, t)
    return A3(ks[-1][1]) if np.ndim(ks[-1][1]) else ks[-1][1]
FEET = {"Hand_L": WR[1], "Hand_R": WR[-1], "Foot_L": AN[1], "Foot_R": AN[-1]}; LEG = {"Hand_L": ("Front", 1, "Chest"), "Hand_R": ("Front", -1, "Chest"), "Foot_L": ("Hind", 1, "Pelvis"), "Foot_R": ("Hind", -1, "Pelvis")}
def solve(p):
    """settings -> D. down = degrees nose-down. feet = {hand: (offset, rotation)}; planted when missing"""
    g = p.get; D = {"Root": np.eye(4)}; D["Pelvis"] = about(HEADP["Pelvis"], eul(g("pelvis_down", 0), g("pelvis_yaw", 0), g("pelvis_roll", 0)), g("pelvis", (0, 0, 0)))
    for n, k in (("Spine", "spine"), ("Chest", "chest"), ("Neck", "neck"), ("Head", "head")): D[n] = D[PAR[n]] @ about(HEADP[n], eul(g(k + "_down", 0), g(k + "_yaw", 0), g(k + "_roll", 0)), g(k, (0, 0, 0)))
    D["Jaw"] = D["Head"] @ about(HEADP["Jaw"], rot(XH, g("jaw", 0)))
    for s in "LR": D["RagHead_" + s] = D["Head"] @ about(HEADP["RagHead_" + s], eul(*g("rag_head", (0, 0, 0)))); D["RagBelly_" + s] = D["Spine"] @ about(HEADP["RagBelly_" + s], eul(*g("rag_belly", (0, 0, 0))))
    for i in range(4): D["Reach_%d" % (i + 1)] = D[PAR["Reach_%d" % (i + 1)]] @ about(HEADP["Reach_%d" % (i + 1)], eul(*g("reach", [(0, 0, 0)] * 4)[i]))
    for h, (kind, s, base) in LEG.items():
        a, b, c = [A3(x[s]) for x in ((SH, EL, WR) if kind == "Front" else (HP, KN, AN))]; off, Rh = g("feet", {}).get(h, ((0, 0, 0), np.eye(3))); J, W = ap(D[base], a), c + A3(off); l1, l2 = np.linalg.norm(b - a), np.linalg.norm(c - b); v = W - J; d = np.linalg.norm(v)
        if d > (l1 + l2) * .999: OVER.append((h, round(d - l1 - l2, 3))); d = (l1 + l2) * .999
        if d < abs(l1 - l2) * 1.03: FOLD.append((h, round(d - abs(l1 - l2), 3))); d = max(d, abs(l1 - l2) * 1.001)
        v = v / np.linalg.norm(v); po = b - (a + (c - a) * (b - a).dot(c - a) / (c - a).dot(c - a)); po = D[base][:3, :3] @ po * .15 + po * .85; pv, pw = g("pole", {}).get(h, ((0, 0, 1), 0.)); po = po * (1 - pw) + A3(pv) * pw; po = po - v * po.dot(v); po /= np.linalg.norm(po); x = (l1 * l1 - l2 * l2 + d * d) / (2 * d); K = J + v * x + po * math.sqrt(max(l1 * l1 - x * x, 1e-6)); W2 = J + v * d; n0_ = np.cross(b - a, c - b); n1 = np.cross(K - J, W2 - K); x_ = LEG[h][0]; sfx = "_" + h[-1]
        for nm, p0, p1, q0, q1 in ((x_ + "Upper" + sfx, a, b, J, K), (x_ + "Lower" + sfx, b, c, K, W2)): R = fr(q1 - q0, n1) @ fr(p1 - p0, n0_).T; D[nm] = about(p0, R, q0 - p0)
        jn = ("Shoulder_" if kind == "Front" else "Hip_") + h[-1]
        if jn in RM: q_ = Matrix((D[base][:3, :3].T @ D[x_ + "Upper" + sfx][:3, :3]).tolist()).to_quaternion(); D[jn] = D[base] @ about(a, np.array(Quaternion().slerp(q_, .5).to_matrix()))          # carries half the turn of the limb
        D[h] = about(c, Rh, W2 - c)
        for i, ch in enumerate(DIG[h]):
            u = A3(ch[1]) - A3(ch[0]); ax = np.cross(u, (0, 0, 1)); ax /= np.linalg.norm(ax); cu = g("digits", {}).get((h, i + 1), (0, 0, 0)); par = h; k = 1
            while "%s_Digit%d_%d" % (h, i + 1, k) in RM: n = "%s_Digit%d_%d" % (h, i + 1, k); D[n] = D[par] @ about(HEADP[n], rot(ax, cu[k - 1])); par = n; k += 1
    return D
OVER = []; FOLD = []
# ---------------------------------------------------------------- worms
WA = [nrm(np.cross(d, (0, 0, 1))) * -1. for d in WD]; WU = [np.cross(d, a) * 1. for d, a in zip(WD, WA)]; WU = [u if u[2] > 0 else -u for u in WU]; DEP = [float((A3(HW(hx, face_y(hx, ht), ht)) - WB[i]) @ WD[i]) for i, (hx, ht, r) in enumerate(HOLES)]; TL = 10.0; M_ = 72
def polyline(i, e, ang):
    """worm i in head rest space: e = metres outside the hole, ang(s) = bend (sideways, up) in radians s metres out"""
    L = max(DEP[i] + e, .24); s = np.linspace(0, L, M_); o = np.maximum(s - DEP[i] - .05, 0); a = ang(o) if e > 0 else np.zeros((M_, 2)); m = np.linalg.norm(a, axis=1); k = np.minimum(m, 1.95) / np.maximum(m, 1e-9); a = a * k[:, None]; m = np.minimum(m, 1.95); sn = np.where(m > 1e-6, np.sin(m) / np.maximum(m, 1e-6), 1.)
    d = np.cos(m)[:, None] * WD[i] + (a[:, :1] * WA[i] + a[:, 1:] * WU[i]) * sn[:, None]; ds = L / (M_ - 1); return WB[i] + np.r_[np.zeros((1, 3)), np.cumsum((d[1:] + d[:-1]) / 2 * ds, 0)]
WORMB = [n for n in NB if n.startswith('Worm')]; BODYB = [n for n in NB if not n.startswith('Worm')]
RATE = [(2, 3, 5), (3, 4, 7), (2, 5, 7), (3, 5, 8), (4, 6, 9)]                                                         # whole turns per loop, different for every worm: never in step, yet the loop closes
EXT = [(.72, .17), (.50, .13), (.58, .15), (.56, .14), (.46, .12)]; BIAS = [(-.55, .30), (.45, .55), (.75, -.05), (.25, -.55), (-.60, -.45)]
XR = (0, 0, 0, 1, 0)      # worm 4 swings sideways at its own rate, so it is not in step with worm 2 (same pose at loop time 0)
PH = np.random.default_rng(3).uniform(0, 6.283, (5, 8))
def wiggle(i, t, amp=1.):
    n1, n2, n3 = RATE[i]; w = 2 * math.pi / TL * t; f = PH[i]
    def ang(o):
        en = sstep(0, .30, o); g = np.minimum(o / .8, 1.4); x = BIAS[i][0] * .8 * en + amp * en * (.42 * np.sin((n1 + XR[i]) * w - 3.0 * o + f[0]) + (.55 * np.sin((n2 + XR[i]) * w - 5.2 * o + f[1]) + .28 * np.sin(n3 * w - 8. * o + f[2])) * g)
        y = BIAS[i][1] * .8 * en - .30 * g * g + amp * en * (.34 * np.sin(n1 * w - 2.6 * o + f[3]) + (.60 * np.sin(n2 * w - 5.0 * o + f[4]) + .28 * np.sin(n3 * w - 7.4 * o + f[5])) * g); return np.stack([x, y], 1)
    return ang
def loop_line(i, t): n1, n2, n3 = RATE[i]; w = 2 * math.pi / TL * t; return polyline(i, EXT[i][0] + EXT[i][1] * (.7 * math.sin(n1 * w + PH[i][6]) + .3 * math.sin(n3 * w + PH[i][7])), wiggle(i, t))
def inside_line(i, e): return polyline(i, e, lambda o: np.zeros((len(o), 2)))
def ride(i, line, D):
    """put worm i's bones on the curve (curve in head rest space)"""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; at = lambda x: np.array([np.interp(x, s, line[:, k]) for k in range(3)]); L = s[-1]; p = [at(L * k / NW) for k in range(NW + 1)]; T = [at(min(L * k / NW + .04 * L, L)) - at(max(L * k / NW - .04 * L, 0)) for k in range(NW)]; x = WA[i]
    for k in range(NW): y = T[k] / np.linalg.norm(T[k]); x = x - y * x.dot(y); x /= np.linalg.norm(x); R = np.stack([x, y, np.cross(x, y)], 1) @ np.stack([WA[i], WD[i], np.cross(WA[i], WD[i])], 1).T; n = "Worm%d_%02d" % (i + 1, k + 1); D[n] = D["Head"] @ about(HEADP[n], R, p[k] - HEADP[n])
def pose(p, lines): D = solve(p); [ride(i, lines[i], D) for i in range(5)]; return D
def basis(D):
    G = {n: D[n] @ RM[n] for n in NB}; return {n: np.linalg.inv(RL[n]) @ ((np.linalg.inv(G[PAR[n]]) @ G[n]) if PAR[n] else G[n]) for n in NB}
def worm_clear(lines, jaw=0.):
    """smallest gap (m) of the worm skins to the skull and jaw outside the holes, and to each other"""
    RJ = about(HEADP["Jaw"], rot(XH, jaw)); IJ = np.linalg.inv(RJ); out = []; pts = []
    for i, l in enumerate(lines): s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]; r = wrad(i, s / s[-1]) * 1.08; k = s > DEP[i] + .06; pts.append((l[k], r[k]))
    sk = min([float((mask(q.astype(F)) - r).min()) for q, r in pts if len(q)] + [9.]); jw = min([float((jaw_((q @ IJ[:3, :3].T + IJ[:3, 3]).astype(F)) - r).min()) for q, r in pts if len(q)] + [9.]); pr = 9.
    for a in range(5):
        for b in range(a):
            if len(pts[a][0]) and len(pts[b][0]): pr = min(pr, float((np.linalg.norm(pts[a][0][:, None] - pts[b][0][None], axis=2) - pts[a][1][:, None] - pts[b][1][None]).min()))
    return sk, jw, pr
jaw_ = jaw
def rim_gap(line, i):
    """gap to the wall of the hole while passing through it"""
    hx, ht, r = HOLES[i]; x, y, t = HL(line.astype(F)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; k = (s > .24) & (s < DEP[i] + .04); return float((r * .97 - np.hypot(x - hx, t - ht) - wrad(i, s / s[-1]) * 1.08)[k].min()) if k.any() else 9.
# ---------------------------------------------------------------- body clips
S2 = lambda t, T, n=1, ph=0.: math.sin(2 * math.pi * (n * t / T + ph))
IDLE_T = 6.0
def idle(t):
    T = IDLE_T; tap = lambda c: 26 * max(0, math.sin(math.pi * min(1, max(0, (t - c) / .34)))); q = dict(pelvis=(.07 * S2(t, T), .03 * S2(t, T, 1, .2), .045 * S2(t, T, 2)), pelvis_roll=1.6 * S2(t, T, 1, .05), spine_down=1.0 * S2(t, T, 2, .1), chest_down=1.6 * S2(t, T, 2, .2), chest_yaw=2.0 * S2(t, T, 1, .1), neck_yaw=5 * S2(t, T, 1, .3), neck_down=2 * S2(t, T, 2, .45), head_yaw=7 * S2(t, T, 1, .36) + 2.5 * S2(t, T, 3, .1), head_roll=4 * S2(t, T, 1, .6), head_down=2.5 * S2(t, T, 2, .55), jaw=5 + 4 * S2(t, T, 2, .3) + 1.5 * S2(t, T, 5))
    q["rag_head"] = (3.5 * S2(t, T, 2, .7), 0, -5 * S2(t, T, 1, .52)); q["rag_belly"] = (3 * S2(t, T, 2, .3), 0, -4 * S2(t, T, 1, .2)); q["reach"] = [(9 * S2(t, T, 2 + i % 2, .21 * i), 14 * S2(t, T, 1 + i, .37 * i), 8 * S2(t, T, 3 - i % 2, .13 * i)) for i in range(4)]
    q["digits"] = {("Hand_R", 2): (tap(1.1) + tap(1.62), 0, 0), ("Hand_R", 1): (tap(1.24), 0, 0), ("Hand_L", 3): (tap(4.0) + tap(4.4), 0, 0)}; return q
STRIKE_T = 3.2; STEP = (.45, -.10); HIT = (1.40, 1.75); TGT = [(-.10, -6.75, 1.45), (.42, -6.35, 1.50), (.55, -6.55, 1.15), (.12, -6.45, .80), (-.52, -6.30, 1.00)]
def mixp(a, b, w):
    out = {}
    for k in set(a) | set(b):
        u, v = a.get(k), b.get(k); z = v if u is None else u
        if isinstance(z, dict): out[k] = {j: tuple(A3((u or {}).get(j, (0, 0, 0))) * (1 - w) + A3((v or {}).get(j, (0, 0, 0))) * w) for j in set(u or {}) | set(v or {})}
        elif isinstance(z, list): out[k] = [tuple(A3(x) * (1 - w) + A3(y) * w) for x, y in zip(u or [(0, 0, 0)] * len(z), v or [(0, 0, 0)] * len(z))]
        elif np.ndim(z): out[k] = tuple(A3(u if u is not None else (0, 0, 0)) * (1 - w) + A3(v if v is not None else (0, 0, 0)) * w)
        else: out[k] = (u or 0) * (1 - w) + (v or 0) * w
    return out
def strike(t):
    rear = dict(pelvis=(0, .30, -.05), pelvis_down=-4, spine_down=-3, chest_down=-7, neck_down=-14, head_down=-12, jaw=16, rag_head=(8, 0, 0), rag_belly=(5, 0, 0)); low_ = dict(pelvis=(0, .10, -.26), pelvis_down=5, spine_down=6, chest_down=14, neck_down=20, head_down=-34, jaw=24, rag_head=(-8, 0, 0)); lunge = dict(pelvis=(0, -.10, -.33), pelvis_down=5, spine_down=6, chest_down=16, neck_down=22, head_down=-40, jaw=34, rag_head=(-26, 0, 0), rag_belly=(-14, 0, 0))
    rest = idle(0.); ks = [(0, rest), (.55, rear), (1.22, low_), (1.40, lunge), (1.80, lunge), (2.35, low_), (3.2, rest)]
    for (a, u), (b, v) in zip(ks[:-1], ks[1:]):
        if t <= b: q = mixp(u, v, st(a, b, t)); break
    else: q = dict(rest)
    step = lambda a, b, c, d_: (st(a, b, t) * (1 - st(c, d_, t)), .22 * (math.sin(math.pi * min(1, max(0, (t - a) / (b - a)))) + math.sin(math.pi * min(1, max(0, (t - c) / (d_ - c))))))      # each hand is lifted and set down wider during the warning, and brought back at the end
    f_ = {}
    for h_, sx, tm in (("Hand_R", -1, (.10, .45, 2.35, 2.75)), ("Hand_L", 1, (.42, .80, 2.70, 3.10))): w_, up_h = step(*tm); f_[h_] = ((sx * STEP[0] * w_, STEP[1] * w_, up_h), np.eye(3))
    q["feet"] = f_
    sh = st(.55, .9, t) * (1 - st(1.25, 1.32, t)); q["head_yaw"] = q.get("head_yaw", 0) * (1 - st(0, .4, t) + st(2.6, 3.2, t)) + 1.6 * sh * math.sin(t * 75); q["head_roll"] = q.get("head_roll", 0) + 1.3 * sh * math.sin(t * 61); q.setdefault("reach", [(0, 0, 0)] * 4); q["reach"] = [tuple(A3(q["reach"][i]) + A3((22, 10 * (-1) ** i, 0)) * st(.5, 1.2, t) * (1 - st(2., 3., t)) * (.6 + .4 * math.sin(t * 17 + i))) for i in range(4)]; return q
def strike_lines(t, D):
    out = []; IH = np.linalg.inv(D["Head"])
    for i in range(5):
        d_ = .018 * i; W0 = loop_line(i, 0.); pull = st(.12 + d_, .75 + d_, t); s = np.linspace(0, 1, M_)[:, None]
        if t < 1.30: e0 = EXT[i][0] + EXT[i][1] * (.7 * math.sin(PH[i][6]) + .3 * math.sin(PH[i][7])); e = e0 * (1 - pull) - .16 * pull; a = 1 - pull; f = wiggle(i, 0.); l = polyline(i, e, lambda o: f(o) * (1 - .5 * pull)); out.append(l); continue
        sh = st(1.30 + d_ * .6, 1.41 + d_ * .6, t); back = st(1.78 + d_, 2.25 + d_, t); g = sh * (1 - back)
        if t > 2.30 + d_:
            em = st(2.34 + d_, 3.12 + d_ * .5, t); e0 = EXT[i][0] + EXT[i][1] * (.7 * math.sin(PH[i][6]) + .3 * math.sin(PH[i][7])); f = wiggle(i, 0.); out.append(polyline(i, -.16 * (1 - em) + e0 * em, lambda o: f(o) * (.5 + .5 * em))); continue
        x0 = WB[i] + WD[i] * (DEP[i] + .05); tg = ap(IH, TGT[i]); full = np.linalg.norm(tg - x0); p1 = x0 + WD[i] * full * .20; p2 = tg - (tg - p1) * .33; u = np.linspace(0, 1, 60)[:, None]; bz = (1 - u) ** 3 * x0 + 3 * u * (1 - u) ** 2 * p1 + 3 * u * u * (1 - u) * p2 + u ** 3 * tg; tn = np.gradient(bz, axis=0); tn /= np.linalg.norm(tn, axis=1)[:, None]; sd = np.cross(tn, WU[i]); sd /= np.linalg.norm(sd, axis=1)[:, None]; en = np.sin(np.pi * np.minimum(u * 1.0, .75) / 1.5) ** 2; wv = (t - 1.3) * 17 + i * 1.9
        bz = bz + (sd * np.sin(u * 7.5 - wv) + np.cross(tn, sd) * np.cos(u * 6.1 - wv * .9)) * en * (.085 + .10 * back); c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(bz, axis=0), axis=1))]; keep = c[-1] * g; e = -.16 * (1 - g) + keep * 1.
        if keep < .06: out.append(inside_line(i, -.16 + .22 * min(1, keep / .06))); continue
        q = np.linspace(0, keep, M_); fr_ = np.stack([np.interp(q, c, bz[:, k]) for k in range(3)], 1); l = np.r_[[WB[i], WB[i] + WD[i] * DEP[i] * .5], fr_]; sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]; z = np.linspace(0, sl[-1], M_ * 2); out.append(np.stack([np.interp(z, sl, l[:, k]) for k in range(3)], 1))
    return out
# ---------------------------------------------------------------- keys as the game sees them: local position + rotation of every bone, and the same cross-fade Unity does between two clips
def trs(D, names=None): B = basis(D); return {n: (B[n][:3, 3].copy(), np.array(Matrix(B[n][:3, :3].tolist()).to_quaternion())) for n in (names or NB)}
def fade(A, B, w):
    out = {}
    for n in A: q0, q1 = A[n][1], B[n][1]; q1 = q1 if q0.dot(q1) >= 0 else -q1; q = q0 * (1 - w) + q1 * w; out[n] = (A[n][0] * (1 - w) + B[n][0] * w, q / np.linalg.norm(q))
    return out
def worm_keys(lines): D = solve({}); [ride(i, lines[i], D) for i in range(5)]; return trs(D, WORMB)
def lines_of(K):
    """centre lines (head rest space) of a set of worm keys, through the real bone chain and skin weights"""
    out = []
    for i in range(5):
        G = RM["Head"]; pts = []
        for k in range(NW): n = "Worm%d_%02d" % (i + 1, k + 1); q = K[n][1]; X = np.eye(4); X[:3, :3] = np.array(Quaternion(q.tolist()).to_matrix()); X[:3, 3] = K[n][0]; G = G @ RL[n] @ X; pts.append(G[:3, 3])
        pts.append((G @ np.array([0, WL[i] / NW, 0, 1.]))[:3]); p = np.array(pts); u = np.arange(NW + 1); z = np.linspace(0, NW, M_); out.append(np.stack([np.interp(z, u, p[:, c]) for c in range(3)], 1))
    return out
def apply(K):
    for n, (l, q) in K.items(): b = rig.pose.bones[n]; b.rotation_mode = 'QUATERNION'; b.location = l.tolist(); b.rotation_quaternion = q.tolist()
