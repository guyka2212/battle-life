# md: Colossus fight clips, part two: turns, notice, roar, hit, stagger, body drop, death, entrance (exec'd by colossus_clips.py)
# ---------------------------------------------------------------- turn 90 degrees on the spot. The object is turned by the game with yaw(t); the clip holds the counter-movement, so hands and feet stick
def rz(a): return rot((0, 0, 1), a)
def turn(sg):
    TT = 2.4; yaw = lambda t: sg * 90 * st(.10, 2.30, t); A_ = ("Hand_L", "Foot_R") if sg > 0 else ("Hand_R", "Foot_L"); sw = {h: ((.12, .56), (1.18, 1.62)) if h in A_ else ((.64, 1.08), (1.72, 2.18)) for h in ALLF}
    def f(t):
        b = 4 * math.sin(2 * math.pi * t / TT * 2); e = math.sin(math.pi * t / TT); q = P_(pelvis=(0, 0, -.12 * e - .04 * abs(b / 4)), pelvis_yaw=-sg * 5 * e, spine_yaw=sg * 3 * e, chest_yaw=sg * 9 * e, chest_roll=b, neck_yaw=sg * 13 * math.sin(math.pi * min(1, t / 1.9)), head_yaw=sg * 16 * math.sin(math.pi * min(1, t / 1.7)), head_roll=-sg * 7 * e, head_down=-3 * e, chest_down=4 * e, jaw=6 + 8 * e); y = yaw(t)
        for h in ALLF:
            w0 = 0.; lift = 0.; droop = 0.
            for (a, b_), k in zip(sw[h], (0, 1)):
                w0 += .5 * st(a, b_, t); s = (t - a) / (b_ - a)
                if 0 < s < 1: lift = (.62 if h[0] == "H" else .5) * arcz(s); droop = 26 * peel(s)
            wa = sg * 90 * w0; pos = RP[h] * (1.06, 1.06, 1) if 0 < w0 < 1 else RP[h] * 1.; r_ = 1 + (.30 if h[0] == "H" else .10) * math.sin(math.pi * w0) ** 2; pos = RP[h] * (r_, r_, 1); foot(q, h, rz(wa - y) @ pos + A3((0, 0, lift)), rz(wa - y) @ tilt(droop))
        return q
    FIGHT["Turn_L" if sg > 0 else "Turn_R"] = dict(T=TT, f=f, soft=True, yaw=yaw, plant=lambda t: [h for h in ALLF if not any(a <= t <= b_ for a, b_ in sw[h])], meta=dict(turn_degrees=-90 if sg > 0 else 90, unity_yaw="negative = to its left", yaw_curve="object yaw at time t = turn_degrees x s(x), x = clamp((t - 0.10) / 2.20, 0, 1), s(x) = x^3 (x (6x - 15) + 10); for smaller turns scale the angle and the stick stays close enough down to about 45 degrees", yaw_every_12_frames=[round(-yaw(k / 60), 1) for k in range(0, 145, 12)]))
turn(1); turn(-1)
# ---------------------------------------------------------------- worms of their own: reach, splay, jerk back, hang
E0 = [EXT[i][0] + EXT[i][1] * (.7 * math.sin(PH[i][6]) + .3 * math.sin(PH[i][7])) for i in range(5)]
def wline(i, t, ext=1., calm=1., out=0., buzz=0., fz=5.):
    f = wiggle(i, 0.); bx, by = BIAS[i]; n_ = math.hypot(bx, by)
    def ang(o): a = f(o) * calm; en = sstep(0, .30, o); a[:, 0] += en * out * bx / n_ + buzz * en * np.sin(2 * math.pi * fz * t - 5 * o + 1.7 * i) * np.minimum(o / .6, 1.3); a[:, 1] += en * out * by / n_ + buzz * en * np.cos(2 * math.pi * fz * .83 * t - 4.4 * o + 2.3 * i) * np.minimum(o / .6, 1.3); return a
    return polyline(i, E0[i] * ext, ang)
def limp(D, ext=1.25, side=1.):
    """five dead worms: they leave the hole straight, then hang down, lie on the ground, and stay off the skull and jaw"""
    H = D["Head"]; IH = np.linalg.inv(H); R = H[:3, :3]; Ls = [DEP[i] + E0[i] * ext for i in range(5)]; n = 90; p = np.array([ap(H, w) for w in WB]); d = np.array([R @ w for w in WD]); ds = np.array([l / (n - 1) for l in Ls]); out = [p.copy()]; dep = np.array(DEP); fh = R @ FH; lane = np.array([R @ XH * BIAS[i][0] * .8 for i in range(5)])
    for k in range(1, n):
        s = k * ds; o = s - dep - .05; free = o > 0; g = np.minimum(np.maximum(o, 0) / .25, 1.)[:, None]; d2 = d + g * (A3((0, 0, -1.)) + lane * side) * (ds * 7.)[:, None]; d2 /= np.linalg.norm(d2, axis=1)[:, None]; d = np.where(free[:, None], d2, d); p2 = p + d * ds[:, None]; r = np.array([wrad(i, min(1, s[i] / Ls[i])) for i in range(5)]) * 1.1
        q = (p2 @ IH[:3, :3].T + IH[:3, 3]).astype(np.float32); m = mask0(q).astype(float); need = np.where(free, np.maximum(0, r + .075 * np.minimum(np.maximum(o, 0) / .12, 1) - m), 0); p2 = p2 + fh * need[:, None]; low = np.where(p2[:, 2] < r + .015, r + .015 - p2[:, 2], 0) * free; p2[:, 2] += low; stp = p2 - p; ln = np.linalg.norm(stp, axis=1)[:, None]; stp = stp / np.maximum(ln, 1e-6); p = p + stp * ds[:, None]; d = np.where((need + low)[:, None] > 0, stp, d); out.append(p.copy())
    o_ = np.array(out); z = np.linspace(0, n - 1, M_); return [np.stack([np.interp(z, np.arange(n), (o_[:, i] @ IH[:3, :3].T + IH[:3, 3])[:, c]) for c in range(3)], 1) for i in range(5)]
mixl = lambda A, B, w: [a * (1 - w) + b * w for a, b in zip(A, B)]
# ---------------------------------------------------------------- notice: the head snaps round, all worms stretch at the player
def notice(t):
    a = P_(neck_down=-8, head_down=-14, head_yaw=10, head_roll=-9, jaw=5, chest_down=-3, pelvis=(0, .12, .02)); b = P_(pelvis=(0, -.22, -.12), chest_down=6, neck_down=4, head_down=-10, head_roll=8, jaw=20); q = track(t, [(0, P_()), (.24, a), (.62, b), (1.25, {**b, "head_roll": 11., "jaw": 14.}), (1.8, P_())]); s = st(.5, .7, t) * (1 - st(1.2, 1.5, t)); q["head_roll"] += 1.5 * s * math.sin(t * 40); return q
def notice_w(t, D): g = st(.30, .72, t) * (1 - st(1.25, 1.78, t)); k = st(.02, .22, t) * (1 - st(.22, .5, t)); return [wline(i, t, 1 + 1.15 * g - .35 * k, 1 - .72 * g, 0, .10 * g, 3.2) for i in range(5)]
FIGHT["Notice"] = dict(T=1.8, f=notice, worms=notice_w, plant=lambda t: ALLF, meta=dict(note="plays once when it first sees the player; worms stretch towards him from frame 24, longest at frame 44-75"))
# ---------------------------------------------------------------- roar at half health
def roar(t):
    dn = P_(pelvis=(0, .15, -.22), pelvis_down=3, chest_down=9, neck_down=12, head_down=10, jaw=4); up = P_(pelvis=(0, .32, .10), pelvis_down=-7, spine_down=-6, chest_down=-12, neck_down=-16, head_down=-10, jaw=46); q = track(t, [(0, P_()), (.55, dn), (.95, up), (2.0, {**up, "neck_down": -12., "jaw": 42.}), (2.8, P_())]); s = st(.9, 1.05, t) * (1 - st(1.85, 2.15, t)); q["head_yaw"] += 9 * s * math.sin(2 * math.pi * 1.7 * (t - .9)); q["head_roll"] += 3 * s * math.sin(t * 58); q["jaw"] += 3 * s * math.sin(t * 71); q["pelvis"] = tuple(A3(q["pelvis"]) + (0, 0, .012 * s * math.sin(t * 66))); q["reach"] = [tuple(A3(q["reach"][i]) + A3((26 * s, 22 * s * math.sin(t * 15 + i), 0))) for i in range(4)]; return q
def roar_w(t, D): k = st(.1, .55, t) * (1 - st(.80, .96, t)); g = st(.82, 1.02, t) * (1 - st(1.95, 2.7, t)); return [wline(i, t, 1 - .55 * k + .75 * g, 1 - .4 * g, .62 * g, .20 * g, 3.6) for i in range(5)]
FIGHT["Roar"] = dict(T=2.8, f=roar, worms=roar_w, plant=lambda t: ALLF, meta=dict(roar_frames=[56, 122], note="once at half health; sound starts at frame 56"))
# ---------------------------------------------------------------- hit (small) and stagger (boils broken)
def hit(t): a = P_(pelvis=(.03, .10, -.05), chest_yaw=-4, neck_down=-9, neck_yaw=-10, head_down=-10, head_yaw=-12, head_roll=13, jaw=22); return track(t, [(0, P_()), (.11, a), (.21, a), (.7, P_())])
def hit_w(t, D): g = eout(0, .08, t) * (1 - st(.22, .68, t)); return [wline(i, t, 1 - .78 * g, 1 - .35 * g, 0, .10 * g * (1 - g), 6) for i in range(5)]
FIGHT["Hit"] = dict(T=.7, f=hit, worms=hit_w, plant=lambda t: ALLF, meta=dict(note="worms jerk back into the holes in 0.08 s. Use at most every 3 s, and not during an attack", cross_fade_in=.05))
def stagger(t):
    a = P_(pelvis=(-.20, .22, -.10), pelvis_roll=-6, chest_roll=-10, chest_yaw=8, neck_down=-12, head_yaw=-16, head_roll=-14, jaw=34); b = P_(pelvis=(-.18, .06, -.40), pelvis_roll=-5, pelvis_down=5, spine_down=5, chest_down=12, chest_roll=-11, neck_down=24, head_down=-6, head_yaw=-8, head_roll=-15, jaw=26); c = {**b, "pelvis": (-.15, .06, -.35), "neck_down": 21., "jaw": 20.}
    q = track(t, [(0, P_()), (.20, a), (.74, b), (1.15, c), (1.60, b), (1.95, c), (2.8, P_())]); foot(q, "Hand_R", RP["Hand_R"] + side_step(t, .14, .56, 2.15, 2.62, (-.95, -.30, 0), .35)); q["neck_yaw"] = q.get("neck_yaw", 0) + 5 * st(.6, .9, t) * (1 - st(1.8, 2.2, t)) * math.sin(t * 5.2); return q
def stagger_w(t, D): g = st(.35, .85, t) * (1 - st(1.75, 2.55, t)); k = eout(0, .1, t) * (1 - st(.15, .5, t)); A = [wline(i, t, 1 - .6 * k, 1.) for i in range(5)]; return mixl(A, limp(D, 1.05), g) if g > 0 else A
FIGHT["Stagger"] = dict(T=2.8, f=stagger, worms=stagger_w, plant=lambda t: [h for h in ALLF if h != "Hand_R" or not (.13 < t < .57 or 2.14 < t < 2.63)], meta=dict(weak_spot_open_frames=[42, 120], note="after a boil cluster breaks; the head hangs low and the worms go slack"))
# ---------------------------------------------------------------- body drop: rears up, throws itself flat, lies open, gets up
DW = {"Hand_L": A3((2.55, -2.75, .98)), "Hand_R": A3((-2.50, -2.95, .98)), "Foot_L": A3((2.45, 2.85, .72)), "Foot_R": A3((-2.50, 2.75, .72))}
def drop(t):
    cr = P_(pelvis=(0, .10, -.28), pelvis_down=4, chest_down=8, neck_down=8, jaw=8); up = P_(pelvis=(0, .35, .45), pelvis_down=-17, spine_down=-9, chest_down=-13, neck_down=-2, head_down=4, jaw=34); hi = {**up, "pelvis": (0, .25, .62), "jaw": 44.}; fl = P_(pelvis=(0, 0, -2.04), pelvis_down=0, spine_down=-2, chest_down=-3, neck_down=-26, head_down=-26, jaw=18); re = {**fl, "pelvis": (0, 0, -1.94), "neck_down": -22., "head_down": -24., "jaw": 8.}; r2 = {**re, "pelvis": (0, 0, -2.0), "jaw": 14., "head_roll": 9.}
    q = track(t, [(0, P_()), (.42, cr), (1.08, up), (1.21, hi), (1.61, {**fl, "pelvis": (0, 0, -1.84)}, "in"), (1.76, fl, "out"), (2.05, re), (2.45, r2), (2.95, re), (3.72, P_(pelvis=(0, .05, -.28), chest_down=5, jaw=12)), (4.8, P_())])
    for i, h in enumerate(("Hand_L", "Hand_R", "Foot_L", "Foot_R")):
        s_ = 1 if h[-1] == "L" else -1; back = 3.42 + .24 * (0, 2, 3, 1)[i]
        if h[0] == "H": w = track(t, [(.42, RP[h]), (.80, RP[h] + (s_ * .5, -.9, 1.9)), (1.12, (s_ * 2.0, -2.9, 5.6)), (1.36, (s_ * 2.2, -3.0, 5.9)), (1.61, DW[h], "in")]); p = track(t, [(.42, 0.), (.7, 30.), (1.12, -40.), (1.36, -50.), (1.61, 0., "in")]); a = track(t, [(.42, 0.), (.7, -20.), (1.3, 28.), (1.61, 0., "in")])
        else: w = hop(t, 1.28, 1.60, RP[h], DW[h], .55); p = 25 * math.sin(math.pi * min(1, max(0, (t - 1.28) / .32))); a = 0
        if t > back: w = hop(t, back, back + .42, DW[h], RP[h], .30); s = min(1, (t - back) / .42); p = 24 * math.sin(math.pi * s ** .7) * (1 - s)
        foot(q, h, w, tilt(p)); claw(q, h, (a, a * .6, a * .4)) if h[0] == "H" else None
    return q
FIGHT["Body_Drop"] = dict(T=4.8, f=drop, plant=lambda t: [h for i, h in enumerate(ALLF) if t < (.42 if h[0] == "H" else 1.28) or (1.62 < t < 3.42 + .24 * (0, 2, 3, 1)[i]) or t > 3.84 + .24 * (0, 2, 3, 1)[i]], meta=dict(warning_seconds=1.6, hit_frame=97, shockwave_radius_m=5.0, shockwave="ring on the ground from the root, jump or roll over it, or be more than 5 m away", weak_spot_open_frames=[100, 190], note="1.5 s lying flat with every boil in reach"))
# ---------------------------------------------------------------- death
XW = {"Hand_L": A3((2.75, -2.6, .98)), "Hand_R": A3((-2.35, -3.7, .98)), "Foot_L": A3((2.45, 2.95, .72)), "Foot_R": A3((-2.35, 2.55, .72))}
DST = {"Hand_R": (1.02, 1.40), "Hand_L": (1.30, 1.72), "Foot_L": (1.42, 1.86), "Foot_R": (1.56, 1.98)}
def death(t):
    a = P_(pelvis=(0, .32, .08), pelvis_down=-7, spine_down=-6, chest_down=-10, neck_down=-18, head_down=-14, head_yaw=12, jaw=46); b = {**a, "head_yaw": -16., "head_roll": 14., "jaw": 38., "pelvis": (.08, .28, .02)}; c = P_(pelvis=(-.08, .05, -.46), pelvis_roll=-4, pelvis_down=5, chest_down=13, chest_roll=-9, neck_down=8, head_down=-8, head_roll=-12, jaw=30); e = P_(pelvis=(-.16, -.05, -2.02), pelvis_roll=-7, pelvis_down=1, spine_down=0, chest_down=2, chest_roll=-5, neck_down=-22, neck_yaw=-6, head_down=-28, head_yaw=-9, head_roll=-22, jaw=20); f_ = {**e, "neck_down": -5., "head_down": -30., "head_roll": -38., "head_yaw": -16., "jaw": 22., "pelvis": (-.16, -.05, -2.06)}
    q = track(t, [(0, P_()), (.35, a), (.95, b), (1.45, c), (2.05, e, "in"), (2.22, {**e, "pelvis": (-.16, -.05, -1.92), "neck_down": -25.}), (2.55, f_), (5.0, f_)]); tw = math.exp(-((t - 3.35) / .07) ** 2) - .6 * math.exp(-((t - 3.52) / .08) ** 2); q["head_roll"] += 3.5 * tw; q["jaw"] += 6 * tw; q["reach"] = [tuple(A3(REST["reach"][i]) + A3((24, 18 * math.sin(t * 13 + i * 2), 0)) * st(.1, .5, t) * (1 - st(1.6, 2.4, t)) + A3((-38, 20 * (-1) ** i, 0)) * st(1.7, 2.8, t)) for i in range(4)]
    for h, (u, v) in DST.items(): foot(q, h, hop(t, u, v, RP[h], XW[h], .22)); cu = 9 * abs(tw) if h == "Hand_L" else 0; claw(q, h, (0, cu, cu)) if h[0] == "H" else None
    return q
def death_w(t, D): k = eout(0, .1, t) * (1 - st(.15, .4, t)); g = st(.25, .5, t) * (1 - st(1.3, 2.0, t)); A = [wline(i, t, 1 - .6 * k + .7 * g, 1 - .3 * g, .5 * g, .28 * g, 4.4) for i in range(5)]; w = st(1.55, 2.45, t); return mixl(A, limp(D, 1.35), w) if w > 0 else A
FIGHT["Death"] = dict(T=5.0, f=death, worms=death_w, hold_end=True, plant=lambda t: [h for h, (u, v) in DST.items() if t < u or (v < t < 2.1) or t > 2.95], meta=dict(crash_frame=123, settled_frame=153, last_twitch_frames=[195, 216], worms="own keys: thrash, then hang limp; worm layer stays off", note="holds its last frame"))
# ---------------------------------------------------------------- entrance over the 8 m wall. Wall inner face WALL_Y behind the root, 1 m thick
WALL_Y = 8.0; LAND = 4.92; HD = .50
EP = dict(uR=2.79, uL=3.35, zR=6.6, zL=7.3, ax=2.81, ay=9.69, az=8.9, tx=2.28, ov=8.15, cr=7.7, px=.67, py=-.2, t_ov=3.3, hx=3.6)      # hind legs over the wall: start times, height on the outer face when each foot lifts, highest point of the arc, place on top, body heights, knee direction
def ent_set(**k):
    global HU, ARC, LOE; EP.update(k); HU = {"Foot_R": EP["uR"], "Foot_L": EP["uL"]}; LOE = {"Foot_R": EP["zR"], "Foot_L": EP["zL"]}; ARC = {h: bez([(s_ * 1.7, 9.75, LOE[h]), (s_ * (EP["ax"] - .25), 10.35, LOE[h] * .35 + EP["az"] * .65), (s_ * EP["ax"], EP["ay"], EP["az"]), (s_ * EP["tx"], 8.60, 8.72)], 201) for h, s_ in (("Foot_L", 1), ("Foot_R", -1))}
ent_set()
def ent(t):
    hid = P_(pelvis=(0, 9.5, .45), pelvis_down=-78, neck_down=-5, head_down=10, jaw=4); pk = P_(pelvis=(.1, 9.25, 3.9), pelvis_down=-62, spine_down=6, chest_down=10, neck_down=30, head_down=20, jaw=10); l1 = {**pk, "neck_yaw": 16., "head_yaw": 20., "head_roll": 12., "pelvis": (.15, 9.2, 4.1)}; l2 = {**pk, "neck_yaw": -16., "head_yaw": -22., "head_roll": -12., "pelvis": (-.1, 9.2, 4.15), "jaw": 22.}; ov = P_(pelvis=(0, 7.7, EP["ov"]), pelvis_down=-16, spine_down=4, chest_down=10, neck_down=18, head_down=4, jaw=14); cr = P_(pelvis=(0, 7.35, EP["cr"]), pelvis_down=8, spine_down=5, chest_down=9, neck_down=6, head_down=-12, jaw=30)
    ld = P_(pelvis=(0, -.10, -1.02), pelvis_down=6, spine_down=5, chest_down=9, neck_down=-8, head_down=-10, jaw=38); q = track(t, [(0, hid), (.62, {**hid, "pelvis": (0, 9.45, .7)}), (1.42, pk), (1.75, l1), (2.24, l2), (EP["t_ov"], ov), (3.80, cr), (4.04, {**cr, "pelvis": (0, 6.9, 8.05), "pelvis_down": -4., "chest_down": 2.}, "in")])
    if t > 4.04:
        x = min(1, (t - 4.04) / (LAND - 4.04)); q = track(t, [(4.04, {**cr, "pelvis_down": -4., "chest_down": 2.}), (4.45, P_(pelvis_down=9, spine_down=2, chest_down=0, neck_down=-10, head_down=-14, jaw=40)), (LAND, P_(pelvis_down=1, chest_down=2, neck_down=-12, head_down=-14, jaw=34)), (5.10, ld, "out"), (5.42, {**ld, "pelvis": (0, -.05, -.86), "jaw": 20.}), (6.0, P_(pelvis=(0, 0, -.22), chest_down=5, jaw=14)), (6.8, P_())])
        if t <= LAND: tau = t - 4.04; TT = LAND - 4.04; vz = 2.2; g_ = 2 * (8.05 + .45 + vz * TT) / TT ** 2; q["pelvis"] = (0, 6.9 * (1 - x), 8.05 + vz * tau - .5 * g_ * tau * tau)
        elif t < 5.10: z0 = -.45; q["pelvis"] = (0, -.10 * eout(LAND, 5.10, t), z0 + (-1.02 - z0) * eout(LAND, 5.10, t, 3))
    for h in ALLF:
        s_ = 1 if h[-1] == "L" else -1; hand_ = h[0] == "H"; top = A3((s_ * (EP["hx"] if hand_ else EP["tx"]), 8.95 if hand_ else 8.60, 8.98 if hand_ else 8.72)); ldp = A3((s_ * (2.25 if hand_ else 2.05), -2.75 if hand_ else 2.75, .98 if hand_ else .72)); a_, p_ = 0., 0.
        if hand_:
            u = .08 if s_ < 0 else .58; w = track(t, [(u, (s_ * (EP["hx"] + .2), 11.3, 6.2)), (u + .20, (s_ * (EP["hx"] + .1), 10.1, 10.6)), (u + .34, top, "in")]); p_ = track(t, [(u, -50.), (u + .2, -40.), (u + .34, 0., "in")]); a_ = track(t, [(u + .2, 25.), (u + .38, -20.)])
            if t > 4.0: w = track(t, [(4.02, top), (4.30, (s_ * 2.5, 3.2, 8.7)), (LAND - .02, ldp, "in")]); p_ = track(t, [(4.02, 0.), (4.3, -30.), (LAND - .02, 0., "in")]); a_ = track(t, [(4.02, -20.), (4.2, 26.), (LAND, 0., "in")])
            back = 5.72 if s_ < 0 else 6.12
        else:
            u = HU[h]; lo = track(t, [(0, (s_ * 1.3, 9.75, 1.6)), (.62, (s_ * 1.3, 9.75, 1.6)), (1.42, (s_ * 1.3, 9.75, 4.4)), (2.2, (s_ * 1.5, 9.75, 4.6)), (u, (s_ * 1.7, 9.75, LOE[h]))]); k_ = min(1, max(0, (t - u) / HD)); k_ = k_ * k_ * (3 - 2 * k_) if 0 < k_ < 1 else k_; w = lo if t < u else ARC[h][min(200, int(k_ * 200))] + (ARC[h][min(200, int(k_ * 200) + 1)] - ARC[h][min(200, int(k_ * 200))]) * (k_ * 200 % 1); p_ = -55 * (1 - st(u, u + HD, t)); a_ = -14 * st(u + HD * .7, u + HD * 1.1, t)        # one arc over the edge, knee up and out
            q.setdefault("pole", {})[h] = ((s_ * EP["px"], EP["py"], .75), st(1.7, 2.4, t) * (1 - st(4.10, 4.60, t)))
            if t > 4.08: w = track(t, [(4.08, top), (4.42, (s_ * 1.7, 6.2, 7.0)), (LAND + .04, ldp, "in")]); p_ = track(t, [(4.08, 0.), (4.4, 45.), (LAND + .04, 0., "in")]); a_ = 0
            back = 6.28 if s_ > 0 else 5.92
        if t > back: w = hop(t, back, back + .42, ldp, RP[h], .28); s = min(1, (t - back) / .42); p_ = 24 * math.sin(math.pi * s ** .7) * (1 - s)
        foot(q, h, w, tilt(p_)); claw(q, h, (a_ * .2, a_, a_ * 1.5) if a_ < 0 else (a_, a_ * 1.5, a_ * 1.5)) if hand_ else None
        if not hand_ and a_: q["digits"].update({(h, i + 1): (a_, a_ * 1.5, 0) for i in range(3)})
    return q
def ent_plant(t):
    out = []
    for h in ALLF:
        s_ = 1 if h[-1] == "L" else -1; back = {"Hand_R": 5.72, "Hand_L": 6.12, "Foot_L": 6.28, "Foot_R": 5.92}[h]
        if LAND + .05 < t < back or t > back + .43 or {"Hand_R": .43, "Hand_L": .93, "Foot_R": HU["Foot_R"] + HD, "Foot_L": HU["Foot_L"] + HD}[h] < t < 4.02: out.append(h)
    return out
FIGHT["Entrance"] = dict(T=6.8, f=ent, free_start=True, plant=ent_plant, meta=dict(wall="8 m high, 1 m thick, inner face 8.0 m behind the root (root = landing point), straight behind it", start_distance_behind_inner_face_m=3.1, end_distance_from_inner_face_m=8.0, hands_grip_frames=[25, 55], looks_over_the_wall_frames=[85, 143], leaves_wall_frame=243, land_frame=295, player_may_be_hit_by_landing_radius_m=4.0, further_in="to land further into the arena, start the object that much closer to the wall (root always 8 m from the inner face) and slide it forward by the extra distance, evenly, from frame 243 to frame 295. Up to about 10 m extra looks right", without_wall="if there is no wall behind it, start at frame 243 with a fade from black or from smoke"))
