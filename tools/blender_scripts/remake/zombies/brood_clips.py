# md: the clips of the Brood (exec'd after brood_motion.py). CLIPS[name] = dict(T seconds, f(t) -> pose, plant(t) -> feet that must not move, dist(t) = metres the game has moved him forward, yaw(t), loop, meta)
CLIPS = {}
def ein(a, b, t, n=2.0): return min(1., max(0., (t - a) / (b - a))) ** n                                              # falls and hits: slow start, full speed at the end
def eout(a, b, t, n=2.6): return 1 - (1 - min(1., max(0., (t - a) / (b - a)))) ** n
EASE = {"s": st, "in": ein, "out": eout, "lin": lambda a, b, t: min(1., max(0., (t - a) / (b - a)))}
ARMK = ("armR", "armL"); Z0 = (0., 0., 0.); ALLL = tuple(LEGS); CH = [n for n in ALLL if n in ("Front_L", "Mid_R", "Rear_L")]; CH2 = [n for n in ALLL if n not in CH]
DEF = dict(move=Z0, hips=Z0, spine=(3., 0., 0.), chest=(2., 0., 0.), neck=(-3., 0., 0.), head=Z0, jaw=(8., 0., 0.), belly=Z0, sac1=Z0, sac2=Z0, hook1=Z0, hook2=Z0, skirtF=Z0, skirtL=Z0, skirtR=Z0, handR=Z0, handL=Z0, blade=Z0, fingR=[(6., 8.)] * 4, fingL=[(4. + 5 * (i % 2), 9.) for i in range(5)], armR=AR0["R"], armL=AR0["L"])
def P_(**k): q = {a: np.array(b, float) for a, b in DEF.items()}; q.update({a: np.array(b, float) for a, b in k.items()}); return q
def track(t, ks):
    """[(second, value, how to get there)]; value = number, vector or whole pose"""
    if t <= ks[0][0]: v = ks[0][1]; return dict(v) if isinstance(v, dict) else v
    for u, v in zip(ks[:-1], ks[1:]):
        if t <= v[0]:
            w = EASE[v[2] if len(v) > 2 else "s"](u[0], v[0], t); a, b = u[1], v[1]
            return {k: a[k] * (1 - w) + b[k] * w for k in a} if isinstance(a, dict) else A3(a) * (1 - w) + A3(b) * w if np.ndim(a) else a * (1 - w) + b * w
    v = ks[-1][1]; return dict(v) if isinstance(v, dict) else v
def arms(q, t, ks):
    """the arms on their own clock (looser and later than the body)"""
    A = track(t, [(k[0], {"armR": A3(k[1]["armR"]), "armL": A3(k[1]["armL"]), "handR": A3(k[1].get("handR", Z0)), "handL": A3(k[1].get("handL", Z0))}) + tuple(k[2:]) for k in ks]); q.update(A); return q
def add(q, k, v): q[k] = q[k] + A3(v)
def leg(q, n, off, tilt=0.): q.setdefault("legs", {})[n] = (tuple(float(x) for x in off), float(tilt))
def hop(t, a, b, p0, p1, lift):
    """one step: soft lift, soft landing, no sudden change of speed; the spike tips forward while it is in the air"""
    s = min(1., max(0., (t - a) / (b - a))); w = st(a, b, t); return A3(p0) * (1 - w) + A3(p1) * w + (0, 0, lift * 16 * (s * (1 - s)) ** 2), -14 * math.sin(math.pi * s) ** 2 * (1 - s)
def shake(t, t0, amp, tau=.18, f=4.): return 0. if t < t0 else amp * math.exp(-(t - t0) / tau) * math.sin(2 * math.pi * f * (t - t0))
def fists(a, b): return [(a, b)] * 4
def mir(v): return (-v[0], v[1], v[2])
# ---------------------------------------------------------------- idle: heavy breathing, the arms hang and sway, one front leg taps, the sac swells a little later than the chest
IDLE_T = 3.0; TAP = (1.35, 1.75)
def idle(t):
    w = 2 * math.pi * t / IDLE_T; s = lambda k, f=0.: math.sin(k * w + f); q = P_(); add(q, "move", (.018 * s(1), 0, -.012 + .014 * s(1, -.4))); add(q, "hips", (.6 * s(1, .3), 0, .9 * s(1))); add(q, "spine", (1.0 * s(1, -.2), .8 * s(1, .5), 0)); add(q, "chest", (-1.5 * s(1, -.5), 1.2 * s(1, .3), -.8 * s(1))); add(q, "neck", (1.2 * s(1, -.8), 2.0 * s(1, 1.0), 0)); add(q, "head", (1.5 * s(1, -1.2) + 1.2 * s(2, .4), 3.0 * s(1, .8), 2.5 * s(1, 2.0))); add(q, "jaw", (4 * s(1, -.9) + 2 * s(2), 0, 0)); add(q, "belly", (2.2 * s(1, -1.0), 0, 0)); add(q, "sac1", (1.6 * s(1, -1.3), .8 * s(1, -.8), 0)); add(q, "sac2", (2.2 * s(1, -2.0), 1.0 * s(1, -1.5), 0))
    q["armR"] = q["armR"] + A3([(.015 * s(1), .03 * s(1, -.6), .02 * s(1, -.4)), (0, .03 * s(1, -1.0), .05 * s(1, -.8))]); q["armL"] = q["armL"] + A3([(0, .025 * s(1, 2.4), .02 * s(1, 2.6)), (.04 * s(1, 1.0), 0, .07 * s(1, 2.0))]); add(q, "handR", (3 * s(1, -1.4), 0, 0)); add(q, "handL", (4 * s(1, 1.2), 0, 5 * s(1, .5))); q["fingR"] = q["fingR"] + A3([(3 * s(1, -1.2 - .4 * i), 4 * s(1, -1.5 - .4 * i)) for i in range(4)]); q["fingL"] = q["fingL"] + A3([(6 * s(2, -.9 * i), 8 * s(2, -.5 - .9 * i)) for i in range(5)])
    add(q, "hook1", (2.5 * s(1, -.8), 0, 3 * s(1, -.6))); add(q, "hook2", (2 * s(1, -1.4), 0, 2.5 * s(1, -1.2))); add(q, "skirtF", (1.5 * s(1, -.8), 0, 1.2 * s(1, -.5))); add(q, "skirtL", (0, 0, 1.2 * s(1, -.6))); add(q, "skirtR", (0, 0, 1.2 * s(1, -.6))); a, b = TAP
    if a < t < b: leg(q, "Front_L", *hop(t, a, b, Z0, Z0, .13))
    return q
R0 = idle(0.)
def flat_hand(q, x):
    """turns the hand at the wrist until the fingers lie on the ground"""
    best = (9e9, None); D = solve(q); M = D["LowerArm_" + x]; pts = np.array([p for a, b, c, r in DG[x] for p in (b, c)]); rad = np.array([r_ for a, b, c, r in DG[x] for r_ in (r * .84, r * .2)])
    for p in range(-100, 81, 10):
        for r in range(-60, 61, 12):
            H = M @ about(WRI[x], eul(p, 0, r)); z = pts @ H[2, :3] + H[2, 3] - rad; s = float(np.abs(z - .02).sum() + 12 * np.maximum(.01 - z, 0).sum() + .002 * (abs(p) + abs(r)))
            if s < best[0]: best = (s, (p, 0, r))
    q["hand" + x] = A3(best[1]); return q
def pose(**k): q = {a: b.copy() for a, b in R0.items() if a != "legs"}; q.update({a: np.array(b, float) for a, b in k.items()}); return q
CLIPS["Idle"] = dict(T=IDLE_T, loop=True, f=idle, plant=lambda t: [n for n in ALLL if n != "Front_L" or not TAP[0] < t < TAP[1]], meta=dict(note="feet stay planted; the left front leg taps once (1.35 to 1.75 s)"))
CLIPS["Walk"] = dict(T=WALK_T, loop=True, own=True, f=walk, dist=lambda t: WALK_V * t, plant=lambda t: [n for n in ALLL if .004 < (t / WALK_T + PHL[n]) % 1 < DUTY - .004], meta=dict(speed_mps=WALK_V, suggested_speed_mps=[1.7, 2.6], suggested_rate=[1.0, 1.5], speed_note="set rate = real speed / 1.7", contacts={n: [round((-PHL[n]) % 1, 3), round((DUTY - PHL[n]) % 1, 3)] for n in ALLL}, contacts_note="phase 0..1 of the clip where each foot lands and lifts"))
# ---------------------------------------------------------------- an arm that has to reach a place: elbow from the two bone lengths, on the side of `pole`
def reach(q, x, W, pole):
    """directions for q['arm'+x] that put the wrist at W (armature space) with the body as set in q"""
    D = solve({k: v for k, v in q.items() if k not in ARMK}); C = np.linalg.inv(D["Chest"]); S = A3(SHO[x]); T = ap(C, W) - S; po = C[:3, :3] @ A3(pole); l1, l2 = AL[x]; d = min(np.linalg.norm(T), (l1 + l2) * .985); v = T / np.linalg.norm(T); po = po - v * po.dot(v); po /= np.linalg.norm(po); a = (l1 * l1 - l2 * l2 + d * d) / (2 * d); E = v * a + po * math.sqrt(max(l1 * l1 - a * a, 1e-6)); q["arm" + x] = np.stack([E / l1, (v * d - E) / l2]); return q
# ---------------------------------------------------------------- club smash: rears up, the huge right arm straight up over the head, comes down in front
def smash_():
    up = pose(move=(.06, .10, .10), hips=(-7, -3, 3), spine=(-4, -5, 0), chest=(-9, -12, 6), neck=(4, 8, 0), head=(4, 8, -6), jaw=(16, 0, 0), handR=(-12, 0, 0), fingR=fists(28, 38), handL=(0, 0, 14), fingL=[(-8, 4)] * 5, armR=[(-.80, -.10, .52), (.10, .10, 1.)], armL=[(.62, -.10, -.75), (.25, -.90, .15)])
    hi = {**up, "move": A3((.07, .14, .13)), "chest": A3((-13, -14, 7)), "jaw": A3((26, 0, 0)), "armR": A3([(-.72, -.02, .64), (.16, .30, .95)])}
    dn = pose(move=(-.05, -.34, -.20), hips=(9, 4, -2), spine=(14, 7, 0), chest=(19, 12, -4), neck=(-14, -8, 0), head=(-16, -8, 4), jaw=(30, 0, 0), handR=(12, 0, 0), fingR=fists(24, 34), handL=(0, 0, -8), armL=[(.70, .35, -.55), (.35, -.80, .10)]); reach(dn, "R", SMASH, (-1, .2, .5)); hold = {**dn, "move": A3((-.05, -.29, -.17)), "jaw": A3((12, 0, 0)), "head": A3((-10, -8, 4))}; reach(hold, "R", SMASH, (-1, .2, .5)); return up, hi, dn, hold
SMASH = A3((-.30, -1.95, .52)); UP, HI, DN, HOLD = smash_(); T_SM = 62 / 60
def smash(t):
    q = arms(track(t, [(0, R0), (.52, UP), (.76, HI), (T_SM + .03, DN), (1.20, HOLD), (1.34, HOLD), (2.05, R0)]), t, [(0, R0), (.60, UP), (.80, HI), (T_SM, DN, "in"), (1.20, HOLD), (1.34, HOLD), (2.05, R0)]); trem = st(.5, .65, t) * (1 - st(.72, .80, t)); q["armR"] = q["armR"] + trem * .012 * math.sin(t * 62); s = shake(t, T_SM, 1.); add(q, "move", (0, 0, .035 * s)); add(q, "head", (3 * s, 0, 0)); add(q, "jaw", (5 * abs(s), 0, 0)); leg(q, "Front_R", *(hop(t, .16, .50, Z0, (-.10, .10, 0), .16) if t < 1.3 else hop(t, 1.52, 1.90, (-.10, .10, 0), Z0, .14))); return q
CLIPS["Club_Smash"] = dict(T=2.05, f=smash, plant=lambda t: [n for n in ALLL if n != "Front_R" or not (.16 < t < .50 or 1.52 < t < 1.90)], meta=dict(kind="slam", warning_seconds=1.0, warning="stands tall, the club arm goes straight up over his head", hit_frame=62, hit_radius_m=1.6, damage="full inside 0.8 m, less out to 1.6 m", club_on_the_ground_frames=[62, 80], weak_spot_open_frames=[26, 84]))
# ---------------------------------------------------------------- blade stab: sinks low, twists the left side back, blade level at his side and pointing at the player; then one long thrust
def aim_blade(q, tip, bend=.16):
    """finds the arm directions that put the tip of the blade at `tip` with the arm nearly straight"""
    D = solve(q); C = D["Chest"]; cur = A3((-.05, -1., -.05)); up = C[:3, :3].T @ A3((0, 0, 1.))
    def put(d): d = d / np.linalg.norm(d); q["armL"] = np.stack([d - up * bend, d + up * bend * .6]); return ap(solve(q)["Blade_L"], BLD[-1])
    T = A3(tip); S = ap(C, SHO["L"])
    for _ in range(12): e = put(cur); w = (T - S) / np.linalg.norm(T - S) - (e - S) / np.linalg.norm(e - S); cur = cur / np.linalg.norm(cur) + C[:3, :3].T @ w * .8
    put(cur); return q
def point_blade(q, u, tip):
    """upper arm along u (chest space), then the forearm is turned until the blade points at `tip`"""
    C = solve(q)["Chest"]; u = A3(u) / np.linalg.norm(u); best = (9e9, None); T = A3(tip)
    def cost(f, pit):
        D = {"Chest": C}; arm_dirs(D, "L", u, f); B = D["LowerArm_L"] @ about(BLD[0], eul(pit, 0, 0)); E = ap(B, BLD[0]); e = ap(B, BLD[-1]) - E; v = T - E; return 1 - float(e @ v / np.linalg.norm(e) / np.linalg.norm(v)) + .0002 * abs(pit) + .4 * max(0., -.80 - float(u @ f))
    for r_, n_ in ((180, 13), (30, 7), (8, 7), (2, 7)):
        a0, b0, p0 = best[1] or (0, 0, 0)
        for a in np.linspace(a0 - r_, a0 + r_, n_):
            for b in np.linspace(max(-88, b0 - r_ / 2), min(88, b0 + r_ / 2), n_):
                for pit in ((0,) if r_ > 100 else np.linspace(max(-25, p0 - r_ / 2), min(25, p0 + r_ / 2), 5)):
                    x, y = math.radians(a), math.radians(b); f = A3((math.sin(x) * math.cos(y), -math.cos(x) * math.cos(y), math.sin(y)))
                    if abs(float(u @ f)) > .985: continue
                    k = cost(f, pit)
                    if k < best[0]: best = (k, (a, b, pit)); F_b = f
    q["armL"] = np.stack([u, F_b]); q["blade"] = A3((best[1][2], 0, 0)); return q
def stab_():
    wide = pose(move=(.04, .16, -.24), hips=(3, 2, -2), spine=(6, 6, 0), chest=(9, 14, -5), neck=(-6, -10, 0), head=(-6, -10, 9), jaw=(14, 0, 0), armR=[(-.62, -.55, -.50), (.45, -.80, -.10)], fingL=[(30, 40)] * 5, handR=(-8, 0, 0)); point_blade(wide, (.95, .15, .22), (3.4, -.35, 1.75))
    wd = {**wide, "move": A3((-.12, .30, -.22)), "chest": A3((13, 24, -4)), "spine": A3((8, 9, 0)), "neck": A3((-13, -16, 0)), "head": A3((-6, -18, 8)), "jaw": A3((24, 0, 0))}; point_blade(wd, (.56, .82, .14), (.35, -2.6, 1.40))
    th = pose(move=(.07, -.98, -.12), hips=(7, -6, 0), spine=(14, -11, 0), chest=(16, -30, 4), neck=(-14, 18, 0), head=(-14, 20, -5), jaw=(32, 0, 0), armR=[(-.92, -.30, -.25), (-.25, -.55, -.80)], fingL=[(34, 44)] * 5, blade=BLADE_FIX); aim_blade(th, TIP); return wide, wd, th
TIP = A3((.0, -3.8, 1.12)); BLADE_FIX = (12, 0, 0); WIDE, WD, THR = stab_(); T_ST = 62 / 60
STS = {n: ((.74 if n in CH else .80), (1.44 if n in CH else 1.84), (0, -.52, 0)) for n in ALLL}
STM, UMX = .3, .2; T_B0, T_B1 = 1.27, 1.95
def stab_keys():
    """the thrust itself: in between, the blade already points at the target while the arm unfolds behind it, so the tip goes through a door or window in a straight line instead of swinging down through the frame. It comes back out the same way"""
    un = lambda v: A3(v) / np.linalg.norm(v); u0, u1 = un(WD["armL"][0]), un(THR["armL"][0]); um = un((UMX, -.10, -.36))
    def key(q, p):
        point_blade(q, un((1 - p) ** 2 * u0 + 2 * p * (1 - p) * um * 1.2 + p * p * u1), (.12, -4.2, 1.10)); g = p * p; a = WD["armL"] * (1 - g) + THR["armL"] * g; m = STM * math.sin(math.pi * min(1., p / .9)); return q["armL"] * m + a * (1 - m), q["blade"] * m + (WD["blade"] * (1 - g) + THR["blade"] * g) * (1 - m)
    K = [(.85, WD["armL"], WD["blade"])]
    for p in (.15, .30, .42, .54, .66, .78, .90): t = .85 + (T_ST - .85) * p ** .5; K.append((t, *key(track(t, [(.80, WD), (T_ST + .05, THR)]), p)))
    return K + [(T_ST, THR["armL"], THR["blade"])]
STK = stab_keys()
def thrust(t):
    ks = lambda d, e: [(0, R0), (.42 + d, WIDE), (.60 + d, WIDE), (.80 + d * .5, WD), (T_ST + (0 if d else .05), THR, e)]; q = arms(track(t, ks(0, "s")), t, ks(.05, "in"))
    if t > .85: q["armL"] = track(t, [(a, b, "lin") for a, b, c in STK]); q["blade"] = track(t, [(a, c, "lin") for a, b, c in STK])
    return q
def stab(t):
    q = thrust(t if t < T_B0 else T_ST + .05 - (T_ST + .05 - .80) * st(T_B0, T_B1, t)); r = st(T_ST, 1.10, t) * (1 - st(1.20, T_B0, t)); k = math.sin(2 * math.pi * (t - T_ST) / .30) * r; w = st(1.52, 2.4, t); q = {a: q[a] * (1 - w) + A3(R0[a]) * w for a in q if a != "legs"}; add(q, "chest", (0, 4 * k, 0)); add(q, "blade", (0, 5 * k, 0)); add(q, "move", (0, .006 * math.sin(t * 60) * st(.5, .6, t) * (1 - st(.76, .82, t)), 0))
    for n in ALLL: a, b, off = STS[n]; leg(q, n, *(hop(t, a, a + .30, Z0, off, .12) if t < 1.25 else hop(t, b, b + .34, off, Z0, .12)))
    return q
CLIPS["Blade_Stab"] = dict(T=2.4, f=stab, plant=lambda t: [n for n in ALLL if not (STS[n][0] < t < STS[n][0] + .30 or STS[n][1] < t < STS[n][1] + .34)], meta=dict(kind="reach_in", warning_seconds=.95, warning="sinks low and holds the blade straight out to his left, level (frames 25 to 38), then draws it back with the tip at the player", hit_frames=[62, 78], hits_per_player=1, damage_window="frames 62 to 78: the blade stays out and stirs a little. Both frames together are ONE hit per player", weak_spot_open_frames=[24, 100]))
# ---------------------------------------------------------------- charge. The game moves him: dist(t). The legs run on the distance, so they never slip, also while he speeds up and brakes
CV, CT, CD = 6.5, .45, .33; CSTEP = CV * CT * CD; PHC = PHL; CYS = dict(F=-.02, M=-.12, R=-.27); CXS = dict(F=.04, M=.28, R=-.12)
def cleg(ph, n, hover=1.):
    u = (ph + PHC[n]) % 1; CY = CYS[n[0]]; CX = CXS[n[0]] * (1 if n[-1] == "L" else -1)
    if u < CD: return A3((CX, CY - CSTEP / 2 + CSTEP * u / CD, 0)), 10 * (.5 - u / CD)
    q = (u - CD) / (1 - CD); m = CSTEP / CD * (1 - CD); h = q * q * (3 - 2 * q); return A3((CX, CY + CSTEP / 2 * (1 - 2 * h) + m * (q * (1 - q) ** 2 - q * q * (1 - q)), hover * (.38 if n[0] == "F" else .30) * 16 * (q * (1 - q)) ** 2)), -5 + 10 * h - 18 * math.sin(math.pi * q) * (1 - q)
RUN = pose(move=(0, -.12, -.16), hips=(6, 0, 0), spine=(10, 0, 0), chest=(12, 0, 0), neck=(2, 0, 0), head=(8, 0, 0), jaw=(24, 0, 0), armR=[(-1., .05, -.12), (-.50, -.40, -.75)], armL=[(.92, .10, -.10), (.10, -1., .02)], fingR=fists(16, 20), fingL=[(20, 26)] * 5)
def bounce(q, ph, a):
    s = lambda k, f=0.: a * math.sin(2 * math.pi * k * ph + f); add(q, "move", (.03 * s(1, .5), .02 * s(2), .045 * s(2, .5))); add(q, "hips", (3.0 * s(2, .1), 2.5 * s(1), 3 * s(1, .5))); add(q, "spine", (1.5 * s(2, -.4), -3 * s(1, -.1), -2 * s(1, .3))); add(q, "chest", (2.2 * s(2, -.8), -4 * s(1, -.3), -2.5 * s(1, .1))); add(q, "neck", (-1.8 * s(2, -1.1), 3 * s(1, -.2), 0)); add(q, "head", (-2.4 * s(2, -1.4), 3 * s(1, -.3), 3 * s(1, -.5))); add(q, "jaw", (5 * s(2, -1.6), 0, 0)); q["armR"] = q["armR"] + A3([(0, .10 * s(1, .2), .04 * s(2, -.8)), (0, .22 * s(1, -.5), .05 * s(2))]); q["armL"] = q["armL"] + A3([(0, .06 * s(1, .2), .06 * s(2, -.8)), (.05 * s(1), 0, .07 * s(2, -1.2))]); return q
def cloop(t):
    q = bounce(dict(RUN), t / CT, 1.); [leg(q, n, *cleg(t / CT, n)) for n in ALLL]; return q
CLIPS["Charge_Loop"] = dict(T=CT, loop=True, f=cloop, dist=lambda t: CV * t, plant=lambda t: [n for n in ALLL if .006 < (t / CT + PHC[n]) % 1 < CD - .006], meta=dict(kind="charge", speed_mps=CV, speed_note="set rate = real speed / 6.5, at most 7.5 m/s. Player: walk 5.0, sprint 8.5, so walking straight away does not save him, a side step or a roll does", steering="turn at most about 60 degrees per second while charging, so a side step works", longest_seconds=2.5, hit_from_frame=0))
C0 = cloop(0.); CS, CA = .96, .50; T_CS = CS + CA; Y_CS = CV * CA / 2; DCS = lambda t: CV * CA * (lambda x: x ** 3 - x ** 4 / 2)(min(1., max(0., (t - CS) / CA)))
REAR = pose(move=(0, .20, .16), hips=(-17, 0, 0), spine=(-6, 0, 0), chest=(-10, 0, 0), neck=(4, 0, 0), head=(8, 0, 0), jaw=(40, 0, 0), armR=[(-1., -.05, .30), (-.55, -.35, .75)], armL=[(1., 0, .25), (.55, -.80, .35)], fingR=fists(-6, 4), fingL=[(-10, 0)] * 5); CROUCH = {**RUN, "move": A3((0, .10, -.24)), "chest": A3((14, 0, 0)), "jaw": A3((14, 0, 0))}
def cstart(t):
    if t > CS + .02: ph = (DCS(t) - Y_CS) / (CV * CT)
    else: ph = -Y_CS / (CV * CT)
    q = track(t, [(0, R0), (.40, REAR), (.62, {**REAR, "move": A3((0, .22, .19)), "jaw": A3((46, 0, 0)), "hips": A3((-19, 0, 0))}), (.86, CROUCH), (.98, CROUCH), (1.30, dict(RUN))]); g = st(.30, .40, t) * (1 - st(.56, .66, t)); add(q, "head", (0, 6 * g * math.sin(t * 32), 3 * g * math.sin(t * 41))); bounce(q, ph, st(CS, T_CS, t)); hv = st(CS - .06, CS + .14, t)
    for n in ALLL:
        o, ti = cleg(ph, n, hv); s_ = 1 if n[-1] == "L" else -1
        if n[0] == "F":                                           # both front legs up and wide, clawing the air
            c = .10 * math.sin(2 * math.pi * 3.2 * (t - .30) + (0 if s_ > 0 else 2.2)) * g; w = track(t, [(.08, A3(Z0)), (.36, A3((s_ * .20, -.62, .95))), (.60, A3((s_ * .20, -.66, 1.02))), (.86, A3((o[0], o[1], 0)))]) if t < .86 else None; ti_ = track(t, [(.08, 0.), (.36, -34.), (.60, -34.), (.86, 0.)])
            if t < .86: leg(q, n, A3(w) + (0, c * .6, c), ti_ + c * 60)
            else: leg(q, n, o, ti * hv)
        else:
            a = .66 if n[:3] == "Mid" else .70; leg(q, n, *(hop(t, a, a + .24, Z0, (o[0], o[1], 0), .10) if t < CS - .02 else (o, ti * hv)))
    return q
def cstart_plant(t):
    ph = (DCS(t) - Y_CS) / (CV * CT); o = []
    for n in ALLL:
        u0 = (-Y_CS / (CV * CT) + PHC[n]) % 1; u = u0 + DCS(t) / (CV * CT); a, b = (.08, .87) if n[0] == "F" else (.66, .95)
        if t < a or (t > b and u0 < CD and u < CD - .01) or (t > CS and u > 1.01 and u % 1 < CD - .01): o.append(n)
    return o
CLIPS["Charge_Start"] = dict(T=T_CS, f=cstart, free_end=True, dist=DCS, plant=cstart_plant, meta=dict(kind="charge", warning_seconds=CS, warning="rears up with both front legs clawing the air, arms wide, roars; then drops low with the horns forward", moves_from_frame=round(CS * 60), distance_m=round(Y_CS, 3), speed_curve="object speed = 6.5 x (3x^2 - 2x^3), x = clamp((t - 0.96) / 0.50, 0, 1); keep him still before that, he may still turn to the player until frame 48", next="Charge_Loop from its frame 0, no cross-fade needed", cross_fade_out=0))
CB, DB = .80, None; DCB = lambda t: CV * CB * (lambda x: x - x ** 3 + x ** 4 / 2)(min(1., max(0., t / CB))); PB = CV * CB / 2 / (CV * CT); T_CB = 1.5
def cstop(t):
    ph = DCB(t) / (CV * CT); q = bounce(track(t, [(0, dict(RUN)), (.22, {**RUN, "move": A3((0, .16, -.22)), "hips": A3((-6, 0, 0)), "chest": A3((-2, 0, 0)), "head": A3((-6, 0, 0)), "armR": A3([(-.95, -.35, .05), (-.25, -.85, -.40)])}), (.62, {**RUN, "move": A3((0, .20, -.20)), "hips": A3((-5, 0, 0)), "chest": A3((0, 0, 0)), "head": A3((-4, 6, 0)), "armR": A3([(-.95, -.30, -.05), (-.25, -.85, -.42)])}), (.92, pose(move=(0, -.06, -.06), hips=(2, 0, 0), chest=(8, 0, 0), jaw=(16, 0, 0), armR=[(-.80, -.40, -.45), (.0, -.85, -.50)])), (T_CB, R0)]), ph, 1 - st(.1, .75, t))
    for i, n in enumerate(ALLL):
        o, ti = cleg(ph, n, 1.); a = STOPB[n]
        if t > a: o0, t0 = cleg(DCB(a) / (CV * CT), n); o0 = o0 + (0, DCB(t) - DCB(a), 0) if o0[2] < 1e-6 and 0 else o0; s = st(a, a + .30, t); h, k = hop(t, a, a + .30, o0 * (1, 1, 0), Z0, .15); o = h + (0, 0, o0[2] * (1 - s)); ti = k + t0 * (1 - s)
        leg(q, n, o, ti)
    return q
STOPB = {n: (.80 if (PB + PHC[n]) % 1 > CD else 1.10) + .03 * (i % 3) for i, n in enumerate(ALLL)}
CLIPS["Charge_Stop"] = dict(T=T_CB, f=cstop, free_start=True, dist=DCB, plant=lambda t: [n for n in ALLL if (t < .8 and .01 < (DCB(t) / (CV * CT) + PHC[n]) % 1 < CD - .01) or (.8 <= t <= STOPB[n] and STOPB[n] > 1.) or t > STOPB[n] + .30], meta=dict(kind="charge", stop_distance_m=round(DCB(9), 2), speed_curve="object speed = 6.5 x (1 - 3x^2 + 2x^3), x = clamp(t / 0.80, 0, 1)", start="best at the end of a Charge_Loop round (every 0.45 s); from any other moment use a 0.12 s cross-fade", weak_spot_open_frames=[20, 80]))
# ---------------------------------------------------------------- charge into a wall: he stops dead, is thrown back and hangs there dazed. The best moment to shoot the sac
T_CW = 2.3; WALLB = {n: (1.30 if n in CH else 1.62) + .02 * i for i, n in enumerate(ALLL)}
def cwall(t):
    hit = {**RUN, "move": A3((0, -.26, -.10)), "hips": A3((-3, 0, 0)), "spine": A3((2, 0, 0)), "chest": A3((-6, 0, 4)), "neck": A3((-10, 0, 0)), "head": A3((-20, 6, 10)), "jaw": A3((36, 0, 0)), "armR": A3([(-.92, .10, .10), (-.62, -.12, .70)]), "armL": A3([(.90, -.10, -.15), (.55, -.45, .55)])}
    back = pose(move=(.05, .34, -.16), hips=(-5, 3, 5), spine=(6, 0, 0), chest=(8, 4, 8), neck=(10, 0, 6), head=(6, 8, 16), jaw=(28, 0, 0), armR=[(-.62, -.25, -.74), (-.20, -.35, -.90)], armL=[(.78, -.10, -.55), (.35, -.75, -.25)]); daze = {**back, "move": A3((-.04, .24, -.30)), "hips": A3((2, 0, -4)), "chest": A3((16, 0, -5)), "neck": A3((14, 0, -5)), "head": A3((8, -8, -14)), "jaw": A3((22, 0, 0))}
    B0 = {k: v for k, v in C0.items() if k != "legs"}; reach(back, "R", (-.98, -.85, 1.18), (-1, .3, .3)); reach(daze, "R", (-.92, -.86, .98), (-1, .3, .3)); d2 = {**daze, "head": A3((10, 8, 12)), "move": A3((.03, .22, -.28))}; q = arms(track(t, [(0, B0), (.09, hit, "out"), (.42, back), (.95, daze), (1.45, d2), (T_CW, R0)]), t, [(0, B0), (.17, hit, "out"), (.62, back), (1.05, daze), (1.50, d2), (T_CW, R0)]); add(q, "head", (0, 5 * shake(t, .4, 1., .5, 1.8), 0)); add(q, "move", (0, 0, .03 * shake(t, .05, 1.)))
    for n in ALLL:
        o0, t0 = cleg(0., n); a = WALLB[n]; tmp = o0 * (1, 1, 0); mid = tmp if o0[2] < 1e-6 else A3((0, 0, 0)); s = st(0, .22, t); o, ti = (tmp * (1 - s) + mid * s + (0, 0, o0[2] * (1 - s)), t0 * (1 - s)) if t < a else hop(t, a, a + .34, mid, Z0, .15); ti = ti + (t0 * (1 - st(0, .22, t)) if t >= a else 0); leg(q, n, o, ti)
    return q
CLIPS["Charge_Wall"] = dict(T=T_CW, f=cwall, free_start=True, plant=lambda t: [n for n in ALLL if (cleg(0., n)[0][2] < 1e-6 and t < WALLB[n]) or .23 < t < WALLB[n] or t > WALLB[n] + .34], meta=dict(kind="charge", impact_frame=5, start="stop the object at once and cross-fade 0.05 s from any moment of Charge_Loop", weak_spot_open_frames=[24, 102], note="dazed until frame 87. Also use it when he runs into a pillar or a car"))
# ---------------------------------------------------------------- turn 90 degrees on the spot. The object is turned by the game with yaw(t), the clip holds the counter-movement
RF = {n: A3(LEGS[n][3]) + A3(BLEG[n]) for n in LEGS}; TT = 1.7; YA, YB = .08, 1.60
def turn(sg):
    yaw = lambda t: sg * 90 * st(YA, YB, t); G1 = CH if sg > 0 else CH2; SW1, SW2 = ((.08, .34), (.60, .86), (1.12, 1.38)), ((.34, .60), (.86, 1.12), (1.38, 1.64)); sw = {n: SW1 if n in G1 else SW2 for n in ALLL}; rz = lambda a: rot((0, 0, 1), a)
    aim = {n: [90 * st(YA, YB, (sw[n][i][1] + (sw[n][i + 1][0] if i < 2 else 99)) / 2) for i in range(3)] for n in ALLL}                    # each foot lands where the body will be in the middle of its next stand, so no leg is ever far ahead or behind
    def f(t):
        e = math.sin(math.pi * t / TT) ** 2; b = math.sin(2 * math.pi * t / TT * 2) * e; q = {k: v.copy() for k, v in R0.items() if k != "legs"}; h = math.sin(math.pi * min(1, t / 1.4)) ** 2; add(q, "move", (.03 * b, 0, -.05 * e)); add(q, "hips", (0, 0, 2.5 * b)); add(q, "spine", (1 * e, sg * 5 * h, 0)); add(q, "chest", (2 * e, sg * 9 * h, -sg * 3 * h)); add(q, "neck", (0, sg * 9 * h, 0)); add(q, "head", (0, sg * 12 * h, -sg * 6 * h)); add(q, "jaw", (8 * e, 0, 0)); q["armR"] = q["armR"] + A3([(0, .10 * sg * h, 0), (0, .15 * sg * h, .05 * b)]); q["armL"] = q["armL"] + A3([(0, -.10 * sg * h, 0), (0, 0, .10 * b)]); y = yaw(t)
        for n in ALLL:
            w0 = 0.; lift = 0.; ti = 0.
            for (a, b_), h0, h1 in zip(sw[n], [0.] + aim[n], aim[n]):
                w0 += (h1 - h0) / 90 * st(a, b_, t); s = (t - a) / (b_ - a)
                if 0 < s < 1: lift = .20 * 16 * (s * (1 - s)) ** 2; ti = -8 * math.sin(math.pi * s) ** 2
            leg(q, n, rz(sg * 90 * w0 - y) @ (RF[n] * (1 + (.16 if n[0] == "R" else .05) * 4 * w0 * (1 - w0))) - RF[n] + A3((0, 0, lift)), ti)
        return q
    CLIPS["Turn_L" if sg > 0 else "Turn_R"] = dict(T=TT, f=f, yaw=yaw, plant=lambda t: [n for n in ALLL if not any(a <= t <= b_ for a, b_ in sw[n])], meta=dict(turn_degrees=-90 if sg > 0 else 90, unity_yaw="negative = to its left", yaw_curve="object yaw at time t = turn_degrees x s(x), x = clamp((t - 0.08) / 1.52, 0, 1), s(x) = x^3 (x (6x - 15) + 10); for smaller turns scale the angle, good down to about 35 degrees", yaw_start_s=YA, yaw_duration_s=round(YB - YA, 2), yaw_every_6_frames=[round(-yaw(k / 60), 1) for k in range(0, 103, 6)]))
turn(1); turn(-1)
# ---------------------------------------------------------------- notice, hit, stagger, sac burst, death
def notice(t):
    a = pose(move=(0, .06, .04), chest=(-3, -8, 0), neck=(-8, -10, 0), head=(-10, -14, -12), jaw=(4, 0, 0)); b = pose(move=(0, -.14, -.12), spine=(7, 0, 0), chest=(9, 0, 0), neck=(-4, 0, 0), head=(-14, 0, 8), jaw=(38, 0, 0), armR=[(-.85, -.30, -.35), (-.10, -.75, -.60)], armL=[(.85, -.15, .05), (.25, -.85, .45)], fingL=[(-10, 0)] * 5, fingR=fists(-4, 4)); q = track(t, [(0, R0), (.20, a), (.50, b), (.86, {**b, "head": A3((-12, 0, -6)), "jaw": A3((32, 0, 0))}), (1.3, R0)]); s = st(.44, .54, t) * (1 - st(.80, .92, t)); add(q, "head", (0, 2.5 * s * math.sin(t * 38), 2 * s * math.sin(t * 47))); leg(q, "Front_R", *hop(t, .30, .56, Z0, Z0, .30)); return q
CLIPS["Notice"] = dict(T=1.3, f=notice, plant=lambda t: [n for n in ALLL if n != "Front_R" or not .30 < t < .56], meta=dict(sound_from_frame=28, note="plays once when he first sees the player; stamps with one front leg at frame 33"))
def hitc(t): a = pose(move=(.02, .08, -.04), spine=(0, -4, 0), chest=(-6, -9, 4), neck=(-6, -6, 0), head=(-8, -10, 12), jaw=(26, 0, 0), armR=A3(AR0["R"]) + A3([(-.10, -.12, .05), (0, -.15, .15)]), armL=A3(AR0["L"]) + A3([(.10, .10, .05), (.10, 0, .25)])); return track(t, [(0, R0), (.10, a), (.17, a), (.55, R0)])
CLIPS["Hit"] = dict(T=.55, f=hitc, plant=lambda t: ALLL, meta=dict(note="use at most every 2 s, and not during an attack", cross_fade_in=.05))
def stagger(t):
    a = pose(move=(-.14, .14, -.06), hips=(0, 0, 6), spine=(-3, 4, 4), chest=(-6, 8, 7), neck=(-6, 0, 0), head=(-10, -14, 14), jaw=(34, 0, 0), armR=[(-.90, -.20, .05), (-.40, -.60, -.40)], armL=[(.80, -.35, .10), (.40, -.60, .60)]); b = pose(move=(-.18, .02, -.28), hips=(5, 0, 7), spine=(10, 0, 4), chest=(17, -5, 6), neck=(16, 0, 0), head=(6, -6, 12), jaw=(22, 0, 0), armL=[(.72, -.20, -.60), (.25, -.90, -.15)]); reach(b, "R", (-1.0, -1.20, .60), (-1, .3, .4)); c = {**b, "move": A3((-.13, .03, -.23)), "neck": A3((13, 0, 0)), "jaw": A3((16, 0, 0)), "head": A3((7, 5, 6))}; reach(c, "R", (-1.0, -1.20, .62), (-1, .3, .4))
    q = arms(track(t, [(0, R0), (.16, a), (.56, b), (.92, c), (1.22, b), (2.0, R0)]), t, [(0, R0), (.26, a), (.62, b), (.94, c), (1.24, b), (2.0, R0)]); off = (-.34, 0, 0)
    for n, u, v in (("Front_R", .06, 1.42), ("Mid_R", .14, 1.56)): leg(q, n, *(hop(t, u, u + .30, Z0, off, .16) if t < 1. else hop(t, v, v + .32, off, Z0, .14)))
    return q
CLIPS["Stagger"] = dict(T=2.0, f=stagger, plant=lambda t: [n for n in ALLL if not (n == "Front_R" and (.06 < t < .36 or 1.42 < t < 1.74) or n == "Mid_R" and (.14 < t < .44 or 1.56 < t < 1.88))], meta=dict(weak_spot_open_frames=[20, 84], note="after heavy damage or a grenade; the head hangs low"))
def burst(t):
    k1 = pose(move=(0, -.16, .06), hips=(9, 0, 0), spine=(-8, 0, 0), chest=(-14, 0, 0), neck=(-10, 0, 0), head=(-16, 0, 8), jaw=(48, 0, 0), sac1=(16, 0, 0), sac2=(14, 0, 0), armR=[(-1., .25, .10), (-.75, -.20, .55)], armL=[(1., .35, .05), (.65, -.50, .60)], fingR=fists(-8, 0), fingL=[(-12, -4)] * 5); k2 = pose(move=(.04, .10, -.18), hips=(-7, 1, 0), spine=(3, 14, 0), chest=(4, 22, -4), neck=(-2, 16, 0), head=(-4, 22, -8), jaw=(34, 0, 0), sac1=(-9, 6, 0), sac2=(-12, 8, 0), armR=[(-.60, -.62, -.40), (.40, -.80, -.35)], armL=[(.95, .05, .0), (.45, -.70, .50)]); k3 = pose(move=(0, .02, -.26), hips=(-3, 0, 0), spine=(10, 0, 0), chest=(15, 0, 0), neck=(10, 0, 0), head=(4, 0, -8), jaw=(18, 0, 0), sac1=(-8, 0, 0), sac2=(-10, 0, 0))
    q = arms(track(t, [(0, R0), (.12, k1), (.30, {**k1, "jaw": A3((42, 0, 0)), "move": A3((0, -.18, .02))}), (.72, k2), (1.02, k2), (1.40, k3), (2.1, R0)]), t, [(0, R0), (.30, k1), (.40, k1), (.80, k2), (1.06, k2), (1.46, k3), (2.1, R0)]); s = shake(t, .10, 1., .30, 6.); add(q, "sac1", (4 * s, 0, 3 * s)); add(q, "sac2", (0, 5 * s, 0)); add(q, "head", (0, 3 * s, 0)); return q
CLIPS["Sac_Burst"] = dict(T=2.1, f=burst, plant=lambda t: ALLL, meta=dict(burst_frame=5, burst_effect="slime and light from Sac_2 at its hottest boils, no crawlers", weak_spot_open_frames=[5, 90], note="when the sac has taken its share of damage; he screams, twists round to look at it and sags"))
DL = dict(Front_L=(-.10, .40, .34), Front_R=(-.14, .06, 0), Mid_L=(-.46, .16, .58), Mid_R=(.30, -.10, .12), Rear_L=(-.44, -.62, .52), Rear_R=(.46, -.50, .66)); DT = dict(Front_R=.10, Front_L=.22, Mid_R=.30, Mid_L=.34, Rear_R=.38, Rear_L=.44)
def death(t):
    a = pose(move=(0, .14, .08), hips=(-6, 0, 0), spine=(-8, 0, 0), chest=(-12, 0, 0), neck=(-12, 0, 0), head=(-14, 8, 10), jaw=(46, 0, 0), armR=[(-.95, -.10, .15), (-.60, -.50, .50)], armL=[(.95, .0, .10), (.40, -.70, .60)]); b = pose(move=(-.08, -.05, -.26), hips=(5, 0, 5), spine=(10, 0, 3), chest=(12, -4, 5), neck=(4, 0, 0), head=(-4, -8, 12), jaw=(30, 0, 0), handR=(-20, 0, 0), armR=[(-.80, -.60, -.05), (-.05, -.95, -.20)], armL=[(.75, -.40, -.50), (.30, -.80, -.45)])
    c = pose(move=(-.10, -.12, DZ), hips=(5, 0, 11), spine=(22, 0, 2), chest=(26, -6, 4), neck=(12, -6, 0), head=(-6, -12, 18), jaw=(26, 0, 0), sac1=(2, 0, 0), sac2=(2, 0, 0), fingR=fists(4, 10), fingL=[(10, 16)] * 5, skirtF=(-60, 0, 0), skirtL=(0, 0, -66), skirtR=(0, 0, 62), hook1=(-64, 0, 0), hook2=(-25, 0, 0)); reach(c, "R", (-.86, -1.42, .30), (-1, 0, .5)); reach(c, "L", (.92, -1.25, .32), (1, 0, .5)); flat_hand(c, "R"); flat_hand(c, "L"); d = {**c, "head": A3((2, -14, 24)), "jaw": A3((18, 0, 0)), "move": A3((-.10, -.12, DZ + .01))}; r = {**c, "move": A3((-.10, -.12, DZ + .06)), "chest": A3((23, -6, 4)), "neck": A3((8, -6, 0))}; reach(r, "R", (-.86, -1.42, .37), (-1, 0, .5)); reach(r, "L", (.92, -1.25, .34), (1, 0, .5))
    q = arms(track(t, [(0, R0), (.18, a), (.36, {**a, "head": A3((-12, -8, -6))}), (.66, b), (.98, c, "in"), (1.10, r, "out"), (1.32, c), (1.9, d), (2.6, d)]), t, [(0, R0), (.34, a), (.72, b), (.98, c, "in"), (1.12, r, "out"), (1.32, c), (2.6, c)]); tw = math.exp(-((t - 1.85) / .06) ** 2) - .6 * math.exp(-((t - 2.0) / .07) ** 2); add(q, "jaw", (5 * tw, 0, 0))
    for n in ALLL: u = DT[n]; cu = st(1.15 + .1 * u, 1.95 + .2 * u, t); o = A3(DL[n]) * (1, 1, 0) * (.35 * st(u, u + .5, t) + .65 * cu) + A3((0, 0, DL[n][2])) * cu; leg(q, n, o + (0, 0, .10 * math.sin(math.pi * min(1, max(0, (t - u) / .5))) ** 2 + .05 * tw * (n[-1] == "L")), -26 * cu * (DL[n][2] > 0))
    return q
DZ = -.62
CLIPS["Death"] = dict(T=2.6, f=death, hold_end=True, plant=lambda t: [n for n in ALLL if t < DT[n]], meta=dict(crash_frame=59, settled_frame=118, last_twitch_frames=[108, 123], note="holds its last frame; the legs curl in like a dead spider's"))
# ---------------------------------------------------------------- things that hang and wobble: a damped spring on each, driven by how the body moves
LIM_ALL = ("skirtF", "skirtL", "skirtR", "hook1", "hook2", "sac1", "sac2", "belly"); SPR = dict(Skirt_F=("skirtF", "Hips", 13, .30, 1.5, 1), Skirt_L=("skirtL", "Hips", 13, .30, 1.5, 1), Skirt_R=("skirtR", "Hips", 13, .30, 1.5, 1), Hook_1=("hook1", "Hips", 9, .22, 2.2, 1), Sac_1=("sac1", "Hips", 15, .32, .55, 0), Sac_2=("sac2", "Hips", 11, .28, .7, 0), Belly=("belly", "Spine", 17, .35, .6, 2)); LIM = dict(skirtF=((-26, 11), (-9, 9)), skirtL=((-12, 12), (-20, 3)), skirtR=((-12, 12), (-3, 20)), hook1=((-34, 30), (-26, 26)), sac1=((-9, 9), (-9, 9)), sac2=((-10, 10), (-10, 10)), belly=((-6, 6), (-5, 5)))
def soft(x, lo, hi): return hi * math.tanh(x / hi) if x > 0 else -abs(lo) * math.tanh(x / lo)
SPR0 = {}
def springs(ps, C):
    if (C.get("free_start") or C.get("free_end")) and not SPR0: n_ = round(CT * FPS); L = CLIPS["Charge_Loop"]; b = L["f"](0.); a = springs([L["f"](k / FPS) for k in range(n_ + 1)], L)[0]; [SPR0.__setitem__(k, a[k] - b[k]) for k in LIM_ALL]
    if C.get("own") or C is CLIPS.get("Idle"): return ps
    loop = bool(C.get("loop")); n = len(ps); ds = C.get("dist", lambda t: 0.); m = n - 1 if loop else n; idx = list(range(m)) * 4 if loop else list(range(n)); DS = [solve(p) for p in ps]; out = [dict(p) for p in ps]
    for b, (key, par, w, z, k, mode) in SPR.items():
        X = np.array([ap(D[par], HEADP[b]) - (0, ds(i / FPS), 0) for i, D in enumerate(DS)]); L_ = X[-1] - X[0] if loop else 0.
        g = np.array([.25, .5, .25]); acc = np.zeros((m, 3)); 
        for i in range(m):
            if loop: a_, c_ = X[(i - 1) % m] - (L_ if i == 0 else 0), X[(i + 1) % m] + (L_ if i == m - 1 else 0)
            else: a_, c_ = X[max(i - 1, 0)], X[min(i + 1, n - 1)]
            acc[i] = (a_ - 2 * X[i] + c_) * FPS ** 2
        s = np.zeros(2); v = np.zeros(2); rec = np.zeros((m, 2)); _ = 0
        for i in idx:
            R = DS[i][par][:3, :3]; a = R.T @ acc[i]; pit = math.degrees(math.asin(max(-1, min(1, -R[2, 1])))); rol = math.degrees(math.asin(max(-1, min(1, -R[2, 0]))))
            if mode == 1: tg = A3((-.6 * (-pit) * 1 - k * a[1] * 1., k * a[0] - .6 * rol))
            elif mode == 0: tg = A3((-k * a[2], k * a[0]))
            else: tg = A3((k * a[2], -k * a[0]))
            for _ in range(4): dt = 1 / FPS / 4; v += (w * w * (tg - s) - 2 * z * w * v) * dt; s += v * dt
            rec[i] = s
        for i in range(n):
            t = i / FPS; fd = 1. if loop else st(0, .10, t) * (1. if C.get("hold_end") else 1 - st(C["T"] - .45, C["T"], t)); (a0, a1), (b0, b1) = LIM[key]; p, r = rec[i % m] * fd; p, r = soft(p, a0, a1), soft(r, b0, b1); add(out[i], key, (p, 0, r) if mode == 1 else (p, r, 0))
            if key == "hook1": j = max(0, i - 4) if not loop else (i - 4) % m; add(out[i], "hook2", (soft(rec[j][0] * fd * .7, -26, 22), 0, soft(rec[j][1] * fd * .7, -20, 20)))
    for i in range(n):
        t = i / FPS; w = (1 - st(0, .30, t)) if C.get("free_start") else st(C["T"] - .40, C["T"], t) if C.get("free_end") else 0.
        if w: [add(out[i], k, SPR0[k] * w) for k in LIM_ALL]
    return out
def build(name): C = CLIPS[name]; n = round(C["T"] * FPS); ts = [k / FPS for k in range(n + 1)]; ps = springs([C["f"](t) for t in ts], C); return ts, ps, [solve(p) for p in ps]
