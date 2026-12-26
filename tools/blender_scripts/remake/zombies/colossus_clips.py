# md: the boss fight clips of the Colossus (exec'd after colossus_motion.py). FIGHT[name] = dict(T seconds, f(t) -> pose settings, plant(t) -> which hands/feet must not move, speed, yaw(t), worms, meta)
FIGHT = {}; D_CLIPS = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"
def ein(a, b, t, n=2.6): return min(1., max(0., (t - a) / (b - a))) ** n                                              # falls / hits: slow start, full speed at the end
def eout(a, b, t, n=2.6): return 1 - (1 - min(1., max(0., (t - a) / (b - a)))) ** n
EASE = {"s": st, "in": ein, "out": eout, "lin": lambda a, b, t: min(1., max(0., (t - a) / (b - a)))}
def track(t, ks):
    """[(second, value, how to get there)]; value = number, vector or pose dict"""
    if t <= ks[0][0]: return ks[0][1]
    for u, v in zip(ks[:-1], ks[1:]):
        if t <= v[0]:
            w = EASE[v[2] if len(v) > 2 else "s"](u[0], v[0], t)
            return mixp(u[1], v[1], w) if isinstance(v[1], dict) else A3(u[1]) * (1 - w) + A3(v[1]) * w if np.ndim(v[1]) else u[1] * (1 - w) + v[1] * w
    return ks[-1][1]
REST = idle(0.); RP = {h: A3(FEET[h]) for h in FEET}
def P_(**k): q = dict(REST); q.update(k); q.pop("digits", None); return q
def tilt(p, y=0, r=0): return rot((0, 0, 1), y) @ rot((1, 0, 0), p) @ rot((0, 1, 0), r)                              # hand: p > 0 = fingers down, y > 0 = towards its left, r = roll
def foot(q, h, pos, R=None): q.setdefault("feet", {})[h] = (tuple(A3(pos) - RP[h]), np.eye(3) if R is None else R)
def claw(q, h, a): q["digits"] = {**q.get("digits", {}), **{(h, i + 1): tuple(a) for i in range(4)}}                     # + lifts, - curls (3 joints)
def hop(t, a, b, p0, p1, lift): w = st(a, b, t); s = min(1, max(0, (t - a) / (b - a))); return A3(p0) * (1 - w) + A3(p1) * w + (0, 0, lift * math.sin(math.pi * s) ** 1.3)
def side_step(t, a, b, c, d, off, lift=.28): return hop(t, a, b, (0, 0, 0), off, lift) if t < (b + c) / 2 else hop(t, c, d, off, (0, 0, 0), lift)
def shake(t, t0, amp, tau=.20, f=4.): return 0 if t < t0 else amp * math.exp(-(t - t0) / tau) * math.sin(2 * math.pi * f * (t - t0))
ALLF = ("Hand_L", "Hand_R", "Foot_L", "Foot_R")
def only(*x): return lambda t: [h for h in ALLF if h not in x]
# ---------------------------------------------------------------- walk: two different strides per loop (it scans left, then snaps its jaw), four separate heavy beats
WT, WV, WDUTY = 1.8, 3.0, .60; TD = {"Foot_L": 0., "Hand_L": .22, "Foot_R": .50, "Hand_R": .72}; WC = {"Hand_L": (2.05, -2.62, .98), "Hand_R": (-1.98, -2.62, .98), "Foot_L": (1.62, 2.55, .72), "Foot_R": (-1.66, 2.55, .72)}
def thump(x): return (x / .08) ** 2 * math.exp(2 - 2 * x / .08)
def walk(t):
    u = t / WT; q = P_(); c = lambda n, ph=0., per=1: math.cos(2 * math.pi * (n * u / per - ph)); hit_ = {h: thump((u - TD[h]) % 1) for h in ALLF}; fr_, hd = hit_["Hand_L"] + hit_["Hand_R"], hit_["Foot_L"] + hit_["Foot_R"]
    for h in ALLF:
        ph = (u - TD[h]) % 1; A = WV * WT * WDUTY / 2; hand_ = h[0] == "H"
        if ph < WDUTY: y, z, R = -A + WV * WT * ph, 0, np.eye(3); claw(q, h, (0, 0, 0)) if hand_ else None
        else:
            s = (ph - WDUTY) / (1 - WDUTY); m = WV * WT * (1 - WDUTY); y = A * (2 * s ** 3 - 3 * s * s + 1) + m * (s ** 3 - 2 * s * s + s) - A * (3 * s * s - 2 * s ** 3) + m * (s ** 3 - s * s); z = (.85 if hand_ else .60) * arcz(s); b = math.sin(math.pi * s) ** 2; R = tilt((38 if hand_ else 24) * peel(s))
            if hand_: claw(q, h, (-26 * math.sin(math.pi * min(1, s * 1.35)) ** 2 + 24 * b * s, 14 * b * s, 10 * b * s))
        out_ = 0 if ph < WDUTY else (.62 if hand_ else .42) * math.sin(math.pi * (ph - WDUTY) / (1 - WDUTY)) ** 2 * (1 if h[-1] == 'L' else -1); foot(q, h, A3(WC[h]) + (out_, y, z), R)
    q.update(pelvis=(.15 * c(1, -.02), -.05 * c(2, .1), -.10 - .07 * hd - .02 * fr_ + .05 * c(2, .42)), pelvis_yaw=-5 * c(1), pelvis_roll=3.5 * c(1, .22), pelvis_down=1.5 * hd - .5, spine_yaw=2 * c(1, .3), spine_down=1, chest=(.05 * c(1, .2), 0, -.06 * fr_), chest_yaw=-7 * c(1, .22) , chest_roll=5 * c(1, .47), chest_down=2 + 3.5 * fr_, neck_yaw=5 * c(1, .27) + 5 * c(1, .2, 2), neck_down=4 - 4 * fr_ + 3 * c(2, .1), head_yaw=4 * c(1, .33) + 9 * c(1, .28, 2), head_down=-3 + 5 * thump((u - .80) % 1) + 5 * thump((u - .30) % 1), head_roll=6 * c(1, .1, 2) - 3 * c(1, .5))
    q["jaw"] = 7 + 4 * fr_ + 14 * max(0, math.sin(2 * math.pi * (u / 2 - .30))) ** 6; q["reach"] = [(8 * c(1, .2 * i) + 5 * fr_, 12 * c(1, .3 * i, 2), 7 * c(2, .15 * i)) for i in range(4)]; return q
FIGHT["Walk"] = dict(T=2 * WT, loop=True, soft=True, f=walk, speed=WV, plant=lambda t: [h for h in ALLF if .005 < (t / WT - TD[h]) % 1 < WDUTY - .005], meta=dict(speed_mps=WV, contacts={h: [round((TD[h] / 2 + k / 2) % 1, 3) for k in (0, 1)] for h in ALLF}, contacts_note="phase 0..1 of the 3.6 s clip where each hand or foot lands (two strides per loop); it stays down for 0.30 of the clip", suggested_speed_mps=[3.6, 4.0], suggested_rate=[1.2, 1.33], speed_note="player: walk 5.0, sprint 8.5. At 3.6-4.0 a walking player just gets away, but crouching, aiming or stopping lets it catch up. Set rate = real speed / 3.0"))
# ---------------------------------------------------------------- slam: right hand up (opens the boil side), down in front
SLAM = A3((-.25, -4.55, .98))
def slam(t):
    up = P_(pelvis=(.18, .30, .02), pelvis_down=-5, spine_down=-4, chest_down=-10, chest_yaw=-9, chest_roll=-9, neck_down=6, head_down=9, head_roll=-10, jaw=12); hi = P_(pelvis=(.20, .36, .06), pelvis_down=-6, spine_down=-5, chest_down=-12, chest_yaw=-11, chest_roll=-11, neck_down=8, head_down=11, head_roll=-13, jaw=22)
    dn = P_(pelvis=(-.05, -.32, -.16), pelvis_down=5, spine_down=4, chest_down=11, chest_yaw=9, chest_roll=5, neck_down=-6, head_down=-8, jaw=30); st_ = P_(pelvis=(-.04, -.26, -.12), pelvis_down=4, spine_down=3, chest_down=8, chest_yaw=7, chest_roll=4, neck_down=-2, head_down=4, head_yaw=-8, jaw=10)
    q = track(t, [(0, P_()), (.58, up), (.93, hi), (1.17, dn), (1.42, st_), (1.66, st_), (2.4, P_())]); s_ = shake(t, 1.12, 1.) * st(1.12, 1.2, t); q["pelvis"] = tuple(A3(q["pelvis"]) + (0, 0, .05 * s_)); q["neck_down"] += 3 * s_; q["jaw"] += 5 * abs(s_)
    w = track(t, [(0, RP["Hand_R"]), (.20, (-1.95, -2.5, 1.7)), (.60, (-2.0, -3.3, 6.0)), (.93, (-1.7, -3.0, 6.9)), (1.10, SLAM, "in"), (1.66, SLAM), (1.90, (-1.3, -3.4, 1.6)), (2.30, RP["Hand_R"])]); p = track(t, [(0, 0.), (.2, 35.), (.62, -55.), (.93, -75.), (1.10, 0., "in"), (1.66, 0.), (1.9, 28.), (2.3, 0.)]); w = w + (0, 0, .03 * math.sin(t * 60) * st(.6, .8, t) * (1 - st(.9, .95, t))); foot(q, "Hand_R", w, tilt(p)); a = track(t, [(0, 0.), (.3, -25.), (.85, 26.), (1.10, 6., "in"), (1.3, 0.), (1.66, 0.), (1.9, -20.), (2.3, 0.)]); claw(q, "Hand_R", (a, a * .7, a * .5)); q["pole"] = {"Hand_R": ((-1., .1, .45), st(.1, .5, t) * (1 - st(.95, 1.12, t)))}; foot(q, "Hand_L", RP["Hand_L"] + side_step(t, .12, .46, 1.75, 2.15, (.45, -.35, 0))); return q
FIGHT["Hand_Slam"] = dict(T=2.4, f=slam, plant=lambda t: [h for h in ALLF if (1.12 < t < 1.62 if h == "Hand_R" else h != "Hand_L" or not (.12 < t < .46 or 1.75 < t < 2.15))], meta=dict(warning_seconds=1.1, hit_frame=66, hit_centre_x_forward=[-.07, 5.17], hit_radius_m=3.0, damage="full inside 1.5 m, less out to 3 m", hand_stuck_frames=[66, 99], weak_spot_open_frames=[20, 99], note="the raised right arm opens the boils on its right side"))
# ---------------------------------------------------------------- sweep: left arm swings low across the front
def swp(th, R, z): a = math.radians(th); return A3((.55 + R * math.sin(a), -.60 - R * math.cos(a), z))
def sweep(t):
    wind = P_(pelvis=(-.18, .12, -.12), pelvis_yaw=5, pelvis_down=1, spine_yaw=5, chest_yaw=13, chest_roll=5, chest_down=5, neck_yaw=-10, head_yaw=-14, head_roll=8, head_down=2, jaw=8); thr = P_(pelvis=(.05, -.18, -.30), pelvis_yaw=-6, pelvis_down=3, spine_yaw=-6, chest_yaw=-15, chest_roll=-4, chest_down=10, neck_yaw=10, neck_down=2, head_yaw=8, head_down=-6, jaw=30)
    q = track(t, [(0, P_()), (.52, wind), (.86, {**wind, "chest_yaw": 16., "jaw": 14.}), (1.24, thr), (1.45, thr), (2.2, P_())]); th = track(t, [(.52, 68.), (.86, 78.), (1.26, -36.), (1.42, -40., "out")])
    if t < .52: w = track(t, [(0, RP["Hand_L"]), (.16, RP["Hand_L"] + (.75, -.2, .55)), (.52, swp(68, 3.6, 1.95))]); y = 68 * st(.05, .52, t)
    elif t < 1.42: w = swp(th, track(t, [(.52, 3.6), (.86, 3.7), (1.05, 4.5)]), track(t, [(.52, 1.95), (.86, 2.05), (1.0, 1.10), (1.26, 1.10), (1.42, 1.35)])); y = th
    else: w = track(t, [(1.42, swp(-40, 4.5, 1.35)), (1.80, (.6, -3.3, 1.9)), (2.12, RP["Hand_L"])]); y = -40 * (1 - st(1.42, 2.08, t))
    k = st(.86, 1., t) * (1 - st(1.3, 1.45, t)); foot(q, "Hand_L", w, tilt(6 * k, y)); a = track(t, [(0, 0.), (.3, -22.), (.8, 16.), (1.0, 14.), (1.35, 6.), (1.7, -18.), (2.12, 0.)]); claw(q, "Hand_L", (a, a * .6, a * .4)); return q
FIGHT["Sweep"] = dict(T=2.2, f=sweep, plant=only("Hand_L"), meta=dict(warning_seconds=.9, hit_frames=[55, 76], sweep="its left to its right", reach_forward_m=6.6, reach_side_m=dict(left=5.7, right=3.3), height_band_m=[.2, 1.3], height_band_from_frame=58, note="open ground only. For players inside a building use Reach_In"))
# ---------------------------------------------------------------- reach in: right arm goes through a door or window and rakes the room
RW = 4.6                                                                                                              # distance root -> outside of the wall it was made for
def reach_in(t):
    low = P_(pelvis=(.10, .10, -.50), pelvis_down=5, spine_down=5, chest_down=13, chest_yaw=-8, chest_roll=-4, neck_down=12, neck_yaw=4, head_down=-22, head_yaw=6, head_roll=14, jaw=10); inn = P_(pelvis=(.05, -.10, -.62), pelvis_down=5, spine_down=5, chest_down=13, chest_yaw=10, chest_roll=-6, neck_down=14, neck_yaw=12, head_down=-20, head_yaw=14, head_roll=18, jaw=20)
    q = track(t, [(0, P_()), (.62, low), (1.0, low), (1.24, inn), (2.0, inn), (2.4, low), (3.0, P_())]); s_ = st(1.24, 1.30, t) * (1 - st(1.9, 1.98, t)); q["head_yaw"] += 5 * s_ * math.sin((t - 1.24) * 9.5)
    side = track(t, [(1.24, 0.), (1.42, -1.), (1.66, 1.), (1.88, -.6), (1.98, 0.)]); w = track(t, [(0, RP["Hand_R"]), (.25, (-1.55, -2.6, 1.5)), (.62, (-.40, -3.05, 1.62)), (1.0, (0, -2.85, 1.64)), (1.24, (0, -6.45, 1.60), "in"), (1.98, (0, -6.35, 1.61)), (2.30, (0, -2.95, 1.70)), (2.60, (-1.2, -2.5, 1.5)), (2.9, RP["Hand_R"])]) + (.30 * side + .24 * abs(side), 0, 0)
    e = track(t, [(0, 0.), (.55, 1.), (1.20, 1.), (1.36, 0.), (1.92, 0.), (2.0, 1.), (2.36, 1.), (2.7, 0.)]); foot(q, "Hand_R", w, tilt(-14 * e, 34 * side)); claw(q, "Hand_R", (-4 * e + 8 * (1 - e) * s_, 40 * e, 34 * e)); q["digits"][("Hand_R", 4)] = (-75 * e, -80 * e, -60 * e); q["digits"][("Hand_R", 1)] = q["digits"][("Hand_R", 3)] = (-4 * e + 8 * (1 - e) * s_, 13 * e, 1 * e); q["pole"] = {"Hand_R": ((-.66, 0, .75), st(.15, .6, t) * (1 - st(2.4, 2.85, t)))}; foot(q, "Hand_L", RP["Hand_L"] + side_step(t, .10, .46, 2.45, 2.85, (.65, -.45, 0))); return q
FIGHT["Reach_In"] = dict(T=3.0, f=reach_in, plant=lambda t: [h for h in ALLF if h != "Hand_R" and (h != "Hand_L" or not (.10 < t < .46 or 2.45 < t < 2.85))], meta=dict(warning_seconds=1.0, hit_frames=[74, 119], reach_from_root_m=8.2, wall_front_face_distance_from_root_m=dict(door_1_5x2_4=[4.65, 5.35], window_1_6x1_2_sill_1_0=[4.45, 5.35], best=4.9), note="stand the giant square to the opening at that distance (wall 0.4 m thick); it rakes twice inside the room, to 1.7 m to its left and 1.1 m to its right", rake_side_m=dict(left=1.7, right=1.1)))
exec(open(D_CLIPS + "colossus_clips2.py", encoding="utf-8").read())
# ---------------------------------------------------------------- hanging skin and hair: a damped pendulum, so it always hangs down and lags behind (loops are run three times)
RAGS = ["RagHead_L", "RagHead_R", "RagBelly_L", "RagBelly_R"]; RD = {n: A3(rig.data.bones[n].tail_local) - HEADP[n] for n in RAGS}
def add_rags(DS, loop, yaw=None, speed=0.):
    X = {}; V = {}; N = len(DS)
    for rep in range(3 if loop else 1):
        for k, D in enumerate(DS):
            if loop and rep and k == 0: continue
            for n in RAGS:
                A = D[PAR[n]]; p = ap(A, HEADP[n]); L = np.linalg.norm(RD[n]); goal = p + A3((0, 0, -L)) * .8 + A[:3, :3] @ RD[n] * .2
                if n not in X: X[n] = goal.copy(); V[n] = np.zeros(3)
                for _ in range(4): dt = 1 / 240; V[n] += ((goal - X[n]) * 75 - V[n] * 6.5) * dt; X[n] += V[n] * dt
                r0 = A[:3, :3] @ RD[n] / L; r1 = X[n] - p; r1 = r1 / np.linalg.norm(r1); fz = min(1., max(.05, (p[2] - .04) / 1.2)) if "Belly" in n else 1.
                if -r1[2] > fz: h_ = r1[:2] + A3((.5 if n[-1] == "L" else -.5, 0)); h_ /= np.linalg.norm(h_); r1 = np.r_[h_ * math.sqrt(1 - fz * fz), -fz]                     # near the ground the cloth folds outwards instead of hanging through the floor
                ax = np.cross(r0, r1); s = np.linalg.norm(ax); an = min(48. if fz > .99 else 85., math.degrees(math.atan2(s, r0.dot(r1)))); R = rot(ax / s, an) if s > 1e-6 else np.eye(3); M = np.eye(4); M[:3, :3] = R @ A[:3, :3]; M[:3, 3] = p - M[:3, :3] @ HEADP[n]; D[n] = M
    return DS
# ---------------------------------------------------------------- build one clip: list of D per frame. One-shots start and end on Idle frame 0 (rags are faded into it)
D0 = solve(REST)
def above_floor(p, planted):
    """a lifted hand or foot is raised as far as its lowest finger needs, so fingers peel off the ground instead of going through it"""
    for _ in range(3):
        D = solve(p)
        for h in ALLF:
            if h in planted: continue
            o, R = p.get("feet", {}).get(h, ((0, 0, 0), np.eye(3))); o = A3(o); kind, s_, base = LEG[h]; a, b, c = [A3(x[s_]) for x in ((SH, EL, WR) if kind == "Front" else (HP, KN, AN))]
            z = min([float((R @ (ap(np.linalg.inv(D[h]) @ D[h + "_Digit%d_%d" % (i + 1, min(k, (3 if h[0] == "H" else 2)))], c_[k]) - c) + c + o)[2]) - (.02 if k == 3 else .06) for i, c_ in enumerate(DIG[h]) for k in (1, 2, 3)] + [float((R @ (PALM[h] - c) + c + o)[2]) - .14])
            if z < -.03: o[2] += -.03 - z
            J = ap(D[base], a); v = c + o - J; m = abs(np.linalg.norm(b - a) - np.linalg.norm(c - b)) * 1.07; hz = np.linalg.norm(v[:2])
            if np.linalg.norm(v) < m: need = math.sqrt(max(m * m - v[2] ** 2, 0)); u = v[:2] / max(hz, 1e-6) + A3((s_ * .8, -.25)); u /= np.linalg.norm(u); B_ = v[:2] @ u; o[:2] += u * (-B_ + math.sqrt(max(B_ * B_ - hz * hz + need * need, 0)))
            p.setdefault("feet", {})[h] = (tuple(o), R)
    return p
def ease_over(need, pin, loop):
    """the smallest smooth curve that stays above `need` and is 0 where the hand is planted: no corrections that switch on in one frame"""
    x = np.where(pin, 0, need); n = len(x); wrap = (lambda a: np.pad(a, 1, mode="wrap")) if loop else (lambda a: np.pad(a, 1, mode="edge")); d = np.where(pin, 0., 99.)
    for i in range(170): y = np.convolve(wrap(x), [.25, .5, .25], "valid"); x = np.maximum(y, need) if i < 150 else y; x = np.where(pin, 0, x) if i < 150 else x
    for _ in range(12): w = wrap(d); d = np.minimum(d, np.minimum(w[:-2], w[2:]) + 1)
    g = np.clip(d / 6., 0, 1); return x * g * g * (3 - 2 * g)                                                           # starts and ends without a kick
def arcz(s): return .36 * 6.75 * s * s * (1 - s) + .64 * 16 * (s * (1 - s)) ** 2                                        # step height 0..1: soft lift, still a firm landing
def peel(s): return math.sin(math.pi * s) ** 2 * (1 - s) * 1.6                                                 # fingertips point down after the lift
def soften(ps, ts, C):
    """for Walk and the turns: lifts a hand for its fingers and pushes it outward while the arm would get shorter than `least`, both as smooth curves over the whole step"""
    loop = bool(C.get("loop")); n = len(ps) - 1 if loop else len(ps); ps = ps[:n]
    for h in ALLF:
        kind, s_, base = LEG[h]; a, b, c = [A3(x[s_]) for x in ((SH, EL, WR) if kind == "Front" else (HP, KN, AN))]; pin = np.array([h in C["plant"](t) for t in ts[:n]]); least = (2.52 if kind == "Front" else 2.20) if "least" not in C else C["least"][kind]
        up = np.zeros(n)
        for k, p in enumerate(ps):
            if pin[k]: continue
            D = solve(p); o, R = p["feet"].get(h, ((0, 0, 0), np.eye(3))); o = A3(o); z = min([float((R @ (ap(np.linalg.inv(D[h]) @ D[h + "_Digit%d_%d" % (i + 1, min(m, (3 if h[0] == "H" else 2)))], c_[m]) - c) + c + o)[2]) - (.02 if m == 3 else .06) for i, c_ in enumerate(DIG[h]) for m in (1, 2, 3)] + [float((R @ (PALM[h] - c) + c + o)[2]) - .14]); up[k] = max(0, -.0 - z)
        up = ease_over(up, pin, loop); out = np.zeros(n); U = np.zeros((n, 2))
        for k, p in enumerate(ps):
            o, R = p["feet"].get(h, ((0, 0, 0), np.eye(3))); o = A3(o) + (0, 0, up[k]); J = ap(solve(p)[base], a); v = c + o - J; u = v[:2] / max(np.linalg.norm(v[:2]), 1e-6) + A3((s_ * .8, -.25)); u /= np.linalg.norm(u); U[k] = u; B_ = v[:2] @ u; hz = np.linalg.norm(v[:2]); nd = max(least ** 2 - v[2] ** 2, 0); out[k] = max(0, -B_ + math.sqrt(max(B_ * B_ - hz * hz + nd, 0))) if hz * hz < nd else 0; p["feet"][h] = (tuple(o), R)
        out = ease_over(out, pin, loop)
        for k, p in enumerate(ps): o, R = p["feet"][h]; o = A3(o); o[:2] += U[k] * out[k]; p["feet"][h] = (tuple(o), R)
        SOFT[h] = (round(float(up.max()), 2), round(float(out.max()), 2))
    return ps + [ps[0]] if loop else ps
SOFT = {}
def build(name):
    C = FIGHT[name]; n = round(C["T"] * FPS); ts = [k / FPS for k in range(n + 1)]; ps = soften([C["f"](min(t, C["T"])) for t in ts], ts, C) if C.get("soft") else [above_floor(C["f"](min(t, C["T"])), C["plant"](t)) for t in ts]; DS = [solve(p) for p in ps]; add_rags(DS, C.get("loop"))
    if C.get("loop"): DS[-1] = {k: v.copy() for k, v in DS[0].items()} if C.get("yaw") is None else DS[-1]
    else:
        for k, t in enumerate(ts):
            w = max(0 if C.get("free_start") else 1 - t / .3, 0 if C.get("hold_end") else (t - C["T"] + .3) / .3, 0)
            if w > 0:
                for r in RAGS: A = np.linalg.inv(DS[k][PAR[r]]) @ DS[k][r]; B = np.linalg.inv(D0[PAR[r]]) @ D0[r]; qa, qb = Matrix(A[:3, :3].tolist()).to_quaternion(), Matrix(B[:3, :3].tolist()).to_quaternion(); DS[k][r] = DS[k][PAR[r]] @ about(HEADP[r], np.array(qa.slerp(qb, st(0, 1, w)).to_matrix()))
    nl = [loop_line(i, 0.) for i in range(5)]
    for k, D in enumerate(DS):
        ls = C["worms"](ts[k], D) if "worms" in C else nl
        for i in range(5): ride(i, ls[i], D)
        D["_lines"] = ls
    return ts, ps, DS
