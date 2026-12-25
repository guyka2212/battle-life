# md: DRAFT of the heavy enemy, SK_Zombie_Brood. args: <out .blend>. Own design: a butcher-big infected torso grown onto a six-legged body of fused leg bones with a
# glowing brood sac behind; one swollen club arm, one skinned arm with a bone blade, one long horn and one snapped stump, tow chain and torn work clothes.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"
for f_ in ("zsdf.py", "monsters_lib.py"): exec(open(D + f_, encoding="utf-8").read())
start("SK_Zombie_Brood"); rng = np.random.default_rng(9); BN = []; n0 = lambda P: np.zeros(len(P)); tl = lambda c, P: np.tile(c, (len(P), 1))
# ---- torso: hanging belly, heavy chest, hunched
BT = [(-.50, .10, 2.02, .075), (-.40, .20, 2.10, .055), (-.56, -.02, 1.92, .05), (-.44, .06, 2.14, .04), (.20, .30, 1.86, .06), (.10, .34, 1.74, .045)]
WC, WR_ = (.27, -.50, 1.52), (.15, .30, .20)                                                                       # torn-open side
def torso0(P):
    d = ellipsoid((0, -.16, 1.40), (.50, .47, .40))(P); d = smin(d, ellipsoid((0, -.02, 1.78), (.54, .35, .33))(P), .16); d = smin(d, ellipsoid((0, .10, 1.98), (.42, .27, .22))(P), .15)
    for s in (1, -1): d = smin(d, ellipsoid((s * .24, -.30, 1.76), (.25, .13, .16))(P), .06); d = smin(d, ellipsoid((s * .56, .02, 1.93), (.20 if s > 0 else .26, .20 if s > 0 else .25, .19 if s > 0 else .25))(P), .12)
    d = smin(d, chain(P, [(0, .02, 2.02), (0, -.26, 2.16)], [.20, .15])[0], .12); d = smin(d, ellipsoid((0, .12, 1.12), (.40, .40, .22))(P), .12); return d
def torso(P):
    d = torso0(P); d = d - .016 * fbm(P, 5, 3) - .010 * sstep(.05, 0, np.abs(noise(P, 5, 21))) + .016 * sstep(.03, 0, np.abs(P[:, 2] - 1.60 + .5 * P[:, 0] ** 2)) * (P[:, 1] < -.1) + .012 * sstep(.025, 0, np.abs(P[:, 0])) * (P[:, 2] > 1.62) * (P[:, 1] < 0) - .012 * fibres(P, (0, 0, 1.2), (0, 0, 2.2), 11) * sstep(1.55, 1.75, P[:, 2])
    w = ellipsoid(WC, WR_)(P) + .025 * noise(P, 18); d = smax(d, -w, .015); d = smin(d, smax(ellipsoid((0, -.12, 1.45), (.40, .37, .40))(P), w - .03, .01), .01)
    for i in range(4): z = 1.38 + i * .085; d = smin(d, chain(P, [(.08, -.565 + .012 * i, z - .03), (.24, -.55 + .012 * i, z), (.42, -.40 + .012 * i, z + .035)], [.020, .024, .020])[0], .008)
    return smin(d, boils(P, BT), .03)
def torsoc(P, N):
    n = fbm(P, 4, 3, 2); c = mixc(tl(SK, P), SKD, .50 + 1.3 * n); c = mixc(c, RAWD, sstep(.12, .4, fbm(P, 5, 2, 9)) * .7); w = ellipsoid(WC, WR_)(P); c = mixc(c, RAW, sstep(.05, .0, w)); c = mixc(c, RAWD, sstep(-.01, -.06, w)); rb = np.full(len(P), 1e9, F)
    for i in range(4): z = 1.38 + i * .085; rb = np.minimum(rb, chain(P, [(.08, -.565 + .012 * i, z - .03), (.24, -.55 + .012 * i, z), (.42, -.40 + .012 * i, z + .035)], [.020, .024, .020])[0])
    c = mixc(c, BONE_, sstep(.008, .002, rb) * (w < .03)); q = boils(P, BT); c = mixc(c, RAW * .6, sstep(.07, .02, q)); g = sstep(.008, -.003, q); return mixc(c, AMB * V(1, .62, .4), g), g * .42
part("BRO_Torso", torso, torsoc, (-.9, -.8, .85), (.85, .55, 2.45), .010, 30000)
# ---- right arm: swollen club. left arm: skinned, with a blade of bone
def arm(name, pts, rad, dg, red, blade, tris):
    pts = [np.array(p) for p in pts]; T = [tuple(p) for p in pts]; W = pts[-1]
    def f(P):
        d = chain(P, T, rad, .09)[0] - (.012 if red else .009) * fibres(P, T[1], T[2], 7) - .012 * fbm(P, 8, 2)
        for a, b, c, r in dg: d = smin(d, chain(P, [a, b, c], [r, r * .85, r * .15], .012)[0], .03)
        if blade is not None: d = smin(d, blade(P), .02)
        return smin(d, boils(P, BA), .03) if not red else d
    def cl(P, N):
        n = fbm(P, 6, 3, 3); w = fibres(P, T[1], T[2], 7); s_ = mixc(tl(SK, P), SKD, .5 + 1.3 * n); s_ = mixc(s_, RAWD, sstep(.12, .35, fbm(P, 6, 2, 9)) * .7)
        c = mixc(s_, mixc(tl(RAW, P), RAWD, .45 - .55 * w), sstep(-.05, .12, chain(P, T[:2], rad[:2])[0] + .12 * n)) if red else s_
        k = np.full(len(P), 1e9, F)
        for a, b, e, r in dg: k = np.minimum(k, chain(P, [tuple(np.array(a) * .4 + np.array(b) * .6), b, e], [r, r * .85, r * .15])[0])
        c = mixc(c, mixc(tl(BONE_, P), BONED, .3 + n), sstep(.012, .002, k)); g = n0(P)
        if blade is not None: c = mixc(c, mixc(tl(BONE_, P), BONED, .35 + 1.3 * n), sstep(.012, .002, blade(P))); c = mixc(c, RAWD, sstep(.02, .0, blade(P)) * sstep(.62, .9, np.linalg.norm(P - V(*T[1]), axis=1)) * .55)
        else: q = boils(P, BA); g = sstep(.008, -.003, q); c = mixc(mixc(c, RAW * .6, sstep(.06, .02, q)), AMB * V(1, .62, .4), g)
        return c, g * .42
    A = np.array([T[0], T[-1]] + [x for d_ in dg for x in d_[:3]] + ([(1.18, -1.05, 1.5), (.8, .1, 2.2)] if blade is not None else [])); part(name, f, cl, np.minimum(A.min(0), np.min(T, 0)) - .32, np.maximum(A.max(0), np.max(T, 0)) + .32, .009, tris)
def digs(w, u, side, n, L, r, spread):
    w, u, side = np.array(w), nrm(u), nrm(side); dn = np.cross(u, side); dn = dn if dn[2] < 0 else -dn; o = []
    for i in range(n): s = (i - (n - 1) / 2) * spread; a = w + u * L * .30 + side * s; b = a + u * L * .55 + side * s * .7; c = b + u * L * .30 + dn * L * .45 + side * s * .2; o.append((tuple(map(float, a)), tuple(map(float, b)), tuple(map(float, c)), r))
    a = w + side * spread * (n / 2) * 1.1; b = a + side * L * .35 + u * L * .15; c = b + u * L * .40 + dn * L * .1; o.append((tuple(map(float, a)), tuple(map(float, b)), tuple(map(float, c)), r)); return o
RA = [(-.60, .02, 1.95), (-.96, -.10, 1.55), (-.84, -.72, 1.12)]; LA = [(.58, .02, 1.93), (.90, .02, 1.56), (.74, -.52, 1.60)]; BA = [(-1.15, -.24, 1.46, .07), (-1.12, -.40, 1.36, .05), (-1.12, -.10, 1.60, .05), (-1.12, -.32, 1.27, .035)]
RD = digs((-.82, -.80, 1.03), (.10, -.50, -.86), (1, 0, 0), 3, .40, .070, .125); LD = digs((.73, -.58, 1.59), (-.15, -1, -.10), (-1, 0, 0), 4, .26, .026, .052)
arm("BRO_ArmClub_R", RA, [.22, .19, .235], RD, False, None, 14000)
BLD = [(.93, .06, 1.58), (1.10, -.22, 1.96), (1.16, -.60, 2.16), (1.06, -1.02, 2.00)]
def blade(P): d, t = chain(P, BLD, [.050, .055, .045, .004], .04); return d + .016 * np.abs(np.sin(t * 34)) * sstep(.3, .5, t)
arm("BRO_ArmBlade_L", LA, [.145, .105, .070], LD, True, blade, 14000)
for n, T, dg in (("R", RA, RD), ("L", LA, LD)):
    BN += [("UpperArm_" + n, T[0], T[1], "Chest"), ("LowerArm_" + n, T[1], T[2], "UpperArm_" + n), ("Hand_" + n, T[2], tuple(np.mean([d_[0] for d_ in dg], 0)), "LowerArm_" + n)]
    for i, d_ in enumerate(dg): BN += [("Finger%d_1_%s" % (i + 1, n), d_[0], d_[1], "Hand_" + n), ("Finger%d_2_%s" % (i + 1, n), d_[1], d_[2], "Finger%d_1_%s" % (i + 1, n))]
BN.append(("Blade_L", BLD[0], BLD[-1], "LowerArm_L"))
# ---- head: a skull still wearing half its face
HC = V(0, -.44, 2.20); EY = [(.072, -.605, 2.225), (-.072, -.605, 2.225)]
def head0(P):
    q = P - HC; d = ellipsoid(tuple(HC + V(0, .05, .06)), (.155, .19, .155))(P); d = smin(d, ellipsoid(tuple(HC + V(0, -.08, -.03)), (.125, .115, .13))(P), .05); ax = V(1, 1, 1); m = V(-1, 1, 1); M = lambda c: ellipsoid(c, 1)
    X_ = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1)
    d = smin(d, chain(X_, [(.0, -.165, .075), (.075, -.165, .085), (.145, -.09, .055)], [.030, .034, .026])[0], .03); d = smin(d, chain(X_, [(.05, -.165, -.045), (.115, -.115, -.030), (.150, -.01, .0)], [.022, .030, .020])[0], .025)
    d = smax(d, -ellipsoid((.072, -.175, .026), (.046, .060, .038))(X_), .012); d = smax(d, -ellipsoid((.0, -.20, -.045), (.024, .05, .038))(X_), .008); d = smax(d, -ellipsoid((.135, -.05, -.12), (.05, .10, .055))(X_), .02)
    d = smax(d, -ellipsoid((0, -.16, -.165), (.085, .10, .045))(X_), .01)
    for i in range(5): x = .011 + i * .021; d = smin(d, chain(X_, [(x, -.178 + x * x * 5, -.110), (x, -.186 + x * x * 5, -.155 - (i == 3) * .035)], [.0115, .006])[0], .004)
    return d
JP = [(.115, .01, -.10), (.112, -.03, -.215), (.05, -.165, -.250), (0, -.180, -.255)]
def jaw(P):
    q = P - HC; X_ = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1); d = chain(X_, JP, [.022, .032, .034, .036], .03)[0]
    for i in range(5): x = .012 + i * .020; d = smin(d, chain(X_, [(x, -.176 + x * x * 5, -.232), (x, -.186 + x * x * 5, -.185 + (i == 3) * .04)], [.012, .005])[0], .004)
    return d - .004 * fbm(P, 16, 2)
def head(P): return head0(P) - .005 * fbm(P, 14, 3) - .005 * sstep(.05, 0, np.abs(noise(P, 9, 21)))
def headc(P, N):
    q = P - HC; n = fbm(P, 9, 3, 3); c = mixc(tl(BONE_, P), BONED, .55 + 1.4 * n); fl = sstep(-.03, .06, q[:, 0] + .08 * noise(P, 9, 6) + .10 * (q[:, 2] > .13)); c = mixc(c, mixc(tl(SK, P), SKD, .5 + 1.2 * n), fl * sstep(-.16, -.08, q[:, 2])); c = mixc(c, RAWD, sstep(.045, .0, np.abs(q[:, 0] + .08 * noise(P, 9, 6) + .02)) * .8 + sstep(-.09, -.12, q[:, 2]) * (q[:, 1] > -.165) * .7)
    X_ = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1); so = ellipsoid((.072, -.175, .026), (.050, .064, .042))(X_); c = mixc(c, lin("100805"), sstep(.004, -.004, so)); return c, n0(P)
part("BRO_Skull", head, headc, tuple(HC - .30), tuple(HC + .30), .0048, 14000)
part("BRO_Jaw", jaw, lambda P, N: (mixc(mixc(tl(BONE_, P), BONED, .5 + fbm(P, 9, 2)), RAWD, sstep(.05, .2, fbm(P, 10, 2, 4)) * .7), n0(P)), tuple(HC + V(-.2, -.3, -.36)), tuple(HC + V(.2, .1, -.02)), .0048, 5000)
eye = lambda P: np.minimum.reduce([np.linalg.norm(P - V(*e) - V(0, .035, 0), axis=1) - .019 for e in EY]); part("BRO_Eyes", eye, lambda P, N: (tl(AMB, P), np.full(len(P), .75)), tuple(HC - .25), tuple(HC + .25), .005, 700)
HN = bez([HC + V(.10, .02, .17), HC + V(.24, .06, .26), HC + V(.40, -.02, .30), HC + V(.50, -.18, .24), HC + V(.47, -.32, .12), HC + V(.38, -.38, .07)], 14); HS = [HC + V(-.10, .02, .17), HC + V(-.21, .05, .25), HC + V(-.27, .03, .285)]
def horns(P):
    d, t = chain(P, [tuple(p) for p in HN], list(np.linspace(1, 0, 14) ** .75 * .066 + .003), .02); d = d - .006 * np.sin(t * 95) * sstep(1, .4, t); e, _ = chain(P, [tuple(p) for p in HS], [.066, .056, .050], .02); e = smax(e, (P - V(*HS[2])) @ nrm(HS[2] - HS[1]) + .018 * noise(P, 50) + .01, .004)
    for i, (x, y, z, L) in enumerate(((.03, -.11, .195, .07), (-.04, -.09, .20, .05), (.0, .0, .225, .09), (.05, .07, .21, .06), (-.03, .11, .19, .08))): c = HC + V(x, y, z); e = np.minimum(e, chain(P, [tuple(c - V(0, 0, .04)), tuple(c + V(x * .5, .03, L))], [.024, .004])[0])
    return np.minimum(d, e) - .003 * noise(P, 40)
part("BRO_Horns", horns, lambda P, N: (lambda t: (mixc(mixc(tl(BONED, P), BONE_, t + .4 * fbm(P, 12, 2)), DIRT, .55 * (1 - t)), n0(P)))(sstep(.12, .45, np.linalg.norm(P - V(*(HC + V(0, .02, .17))), axis=1))), tuple(HC + V(-.42, -.5, .02)), tuple(HC + V(.65, .25, .46)), .0055, 7000)
# ---- lower body: hip shell, then the brood sac
SAC = [(0, 1.18, 1.16), (.54, .72, .52)]
SB = [(.0, 1.72, 1.36, .13), (.24, 1.56, 1.46, .12), (-.22, 1.52, 1.50, .14), (.42, 1.30, 1.26, .12), (-.44, 1.24, 1.30, .13), (.34, 1.66, 1.10, .11), (-.32, 1.70, 1.12, .12), (.05, 1.40, 1.62, .10), (.12, 1.84, 1.06, .09), (-.50, 1.00, 1.08, .09), (.50, 1.02, 1.02, .08), (-.12, 1.20, 1.66, .07), (.26, 1.22, 1.58, .07)]
def low(P):
    d = ellipsoid((0, .30, 1.02), (.42, .56, .27))(P); d = smin(d, ellipsoid((0, .74, 1.06), (.26, .30, .22))(P), .12)
    for i in range(6): y = -.02 + i * .16; d = smin(d, chain(P, [(-.30, y, 1.16), (0, y + .02, 1.27), (.30, y, 1.16)], [.030, .045, .030])[0], .04)
    return d - .014 * fbm(P, 7, 3) - .008 * sstep(.05, 0, np.abs(noise(P, 7, 21)))
part("BRO_Hips", low, lambda P, N: (mixc(mixc(mixc(tl(SKD, P), DIRT, .3 + n_), BONED, sstep(1.18, 1.26, P[:, 2]) * .8), RAWD, sstep(.05, .3, fbm(P, 5, 2, 8)) * .7), n0(P)) if (n_ := fbm(P, 6, 3)) is not None else None, (-.6, -.4, .65), (.6, 1.15, 1.45), .010, 9000)
def sac(P):
    d = ellipsoid(*SAC)(P); d = smin(d, chain(P, [(0, 1.7, .98), (0, 1.98, .84)], [.16, .05])[0], .15); d = smin(d, boils(P, SB), .07); return d - .020 * sstep(.05, 0, np.abs(noise(P, 4.2, 5))) - .008 * fbm(P, 9, 2)
def sacc(P, N):
    n = fbm(P, 5, 3, 3); v = sstep(.07, .0, np.abs(noise(P, 4.2, 5))); c = mixc(mixc(tl(SK, P), RAWD, .55 + n), SKD, .4 + n); q = boils(P, SB); g = sstep(.02, -.03, q) * (1 - .85 * v); em = np.minimum.reduce([np.linalg.norm((P - V(x, y - .02, z - .03)) * V(1, 1, .7), axis=1) - r * .42 for x, y, z, r in SB]); c = mixc(c, AMB * V(1, .55, .32), g); c = mixc(c, RAWD, v * .8); return c, np.maximum(g * .16, g * sstep(.03, -.03, em) * .5)
part("BRO_BroodSac", sac, sacc, (-.75, .35, .5), (.75, 2.1, 1.85), .012, 20000)
# ---- six legs: each a thigh, a doubled shin of two people's bones, and a spike. every leg is one object and one chain of three bones
LEG = []
for s, k in ((1, "L"), (-1, "R")): LEG += [("Front_" + k, (s * .30, .02, 1.02), (s * .80, -.42, 1.50), (s * 1.12, -.86, .56), (s * 1.16, -1.06, 0)), ("Mid_" + k, (s * .38, .34, 1.02), (s * 1.02, .34, 1.62), (s * 1.34, .36, .60), (s * 1.44, .34, 0)), ("Rear_" + k, (s * .30, .66, 1.04), (s * .84, 1.16, 1.60), (s * 1.12, 1.62, .60), (s * 1.18, 1.86, 0))]
for i, (n, a, b, c, e) in enumerate(LEG):
    a, b, c, e = map(np.array, (a, b, c, e)); out_ = np.array((np.sign(a[0]), 0, 0)); u = nrm(c - b); sd = nrm(np.cross(u, (0, 0, 1))) * .030; kn = b + (0, 0, .03)
    def f(P):
        d1 = chain(P, [tuple(a), tuple(a * .5 + b * .5 + (0, 0, .03)), tuple(b)], [.125, .100, .062], .06)[0] - .010 * fibres(P, a, b, 6, i); d = d1
        for sg in (1, -1): d = smin(d, chain(P, [tuple(b + sd * sg), tuple(b * .5 + c * .5 + sd * sg * 1.7), tuple(c + sd * sg * .5)], [.044, .030, .036])[0], .02)
        d = smin(d, ellipsoid(tuple(kn), (.080, .080, .075))(P), .03); d = smin(d, ellipsoid(tuple(c), (.056, .056, .060))(P), .02); d = smin(d, chain(P, [tuple(c), tuple(c * .55 + e * .45), tuple(e)], [.050, .036, .003], .02)[0], .02)
        for t, L in ((.0, .20), (.30, .12), (.58, .09)): q = b + (c - b) * t; d = smin(d, chain(P, [tuple(q), tuple(q + (out_ * .55 + np.array((0, 0, .8))) * L)], [.034, .003])[0], .025)
        return d - .005 * fbm(P, 12, 2)
    def cl(P, N): n = fbm(P, 8, 3, i); t = sstep(.05, .20, np.linalg.norm(P - V(*a), axis=1) - .55 * np.linalg.norm(b - a)); c_ = mixc(mixc(tl(SKD, P), RAWD, .5 - .5 * fibres(P, a, b, 6, i)), mixc(tl(BONE_, P), BONED, .5 + 1.3 * n), t); c_ = mixc(c_, RAWD, sstep(.12, .3, fbm(P, 7, 2, 5)) * .7); return mixc(c_, DIRT, sstep(.45, .0, P[:, 2]) * .75), n0(P)
    A = np.array([a, b, c, e]); part("BRO_Leg_" + n, f, cl, A.min(0) - .22, A.max(0) + .22, .0085, 5000); BN += [("Leg_%s_1" % n, a, b, "Hips"), ("Leg_%s_2" % n, b, c, "Leg_%s_1" % n), ("Leg_%s_3" % n, c, e, "Leg_%s_2" % n)]
# ---- spine knobs, belt, tow chain with hook, clothes
SP = bez([(0, .72, 1.28), (0, .46, 1.36), (0, .40, 1.62), (0, .38, 1.90), (0, .22, 2.16), (0, -.10, 2.30)], 13)
def spk(P):
    d = None
    for i, p in enumerate(SP): t = SP[min(i + 1, 12)] - SP[max(i - 1, 0)]; o = nrm(np.cross(t, (1, 0, 0))); o = o if o[1] + o[2] > 0 else -o; e = chain(P, [tuple(p - o * .05), tuple(p + o * (.09 + .07 * math.sin(math.pi * i / 12)))], [.050, .012])[0]; d = e if d is None else np.minimum(d, e)
    return d - .004 * noise(P, 35)
part("BRO_SpineSpurs", spk, lambda P, N: (mixc(mixc(tl(BONE_, P), BONED, .5 + 1.2 * fbm(P, 9, 2)), RAWD, sstep(.08, .3, fbm(P, 8, 2, 4)) * .6), n0(P)), (-.2, -.35, 1.1), (.2, 1.0, 2.6), .007, 5000)
belt = lambda P: smax(np.abs(torso0(P) - .022) - .014, np.abs(P[:, 2] - 1.13 - .10 * P[:, 1] - .03 * P[:, 0]) - .048, .008); bk = lambda P: np.maximum(box(P, (.02, -.60, 1.075), (1, 0, 0), (0, 1, 0), (0, 0, 1), (.19, .05, .15), .01), -box(P, (.02, -.60, 1.075), (1, 0, 0), (0, 1, 0), (0, 0, 1), (.12, .2, .085), .01))
part("BRO_Belt", lambda P: np.minimum(belt(P), bk(P)), lambda P, N: (mixc(mixc(tl(lin("4a2f1c"), P), DIRT, .3 + fbm(P, 10, 2)), RUST * 1.2, bk(P) < .004), n0(P)), (-.6, -.75, .95), (.6, .65, 1.3), .008, 5000)
def on(x, z, off=.03, back=False):                                                                               # point on the torso surface
    y = np.linspace(-.9, .9, 361) if not back else np.linspace(.9, -.9, 361); d = torso0(np.stack([np.full(361, x), y, np.full(361, z)], 1).astype(F)); i = int(np.argmax(d < max(off, float(d.min()) + .004))); return np.array((x, y[i], z))
CH = [on(x, z, .045) for x, z in ((-.46, 2.04), (-.36, 1.94), (-.22, 1.80), (-.06, 1.66), (.10, 1.52), (.22, 1.38), (.32, 1.24), (.36, 1.14))]; I = links(bez(CH, 60), .042, .012)
for x0, x1, dz in ((-.40, -.06, .20), (.08, .40, .16), (-.46, -.22, .30)): p0, p1 = on(x0, 1.12, .04), on(x1, 1.10, .04); m_ = (p0 + p1) / 2 + (0, -.05, -dz); I += links(bez([p0, m_, p1], 30), .036, .010)
HK = on(.36, 1.12, .05); I += links(bez([HK, HK + (.03, -.03, -.16), HK + (.03, -.03, -.30)], 12), .036, .010); an = np.linspace(-1.3, 3.0, 14); q = HK + (.03, -.03, -.40); I.append((np.stack([q[0] + .062 * np.cos(an), np.full(14, q[1]), q[2] - .062 * np.sin(an) - .01], 1), np.r_[np.full(10, .019), .017, .014, .009, .003], 8, 1, (0, 1, 0)))
tubes("BRO_Chain", I, lambda P, N: (mixc(tl(lin("55504a"), P), RUST, .55 + 1.4 * noise(P, 20)), n0(P))); I = []
for i in range(46):
    a = 2 * math.pi * i / 46; r = np.array((math.sin(a) * .47, -math.cos(a) * .52 + (.10 if math.cos(a) < 0 else -.02), 1.10)); I.append(rag(rng, r, (math.sin(a) * .07, -math.cos(a) * .06, 0), rng.uniform(.25, .62) * (1.15 if i % 5 == 0 else .9), rng.uniform(.045, .085), .07, 9, (math.cos(a), math.sin(a), 0), .07))
tubes("BRO_Skirt", I, lambda P, N: (mixc(tl(DENIM, P), DIRT, .30 + 1.2 * fbm(P, 7, 2) + sstep(.9, .5, P[:, 2]) * .4), n0(P))); I = []
for i in range(15): t = i / 14; a = -.5 + 3.4 * t; c = np.array((-.60 - .235 * math.cos(a) * .9, .02 + .27 * math.sin(a - .9), 2.00 + .10 * math.sin(a))); I.append(rag(rng, c, (-.07, 0, 0), rng.uniform(.18, .42), rng.uniform(.04, .075), .08, 8, (0, 1, 0), .08))
def plaid(P, N): u, v = np.abs(((P[:, 1] * 10) % 1) - .5), np.abs(((P[:, 2] * 10) % 1) - .5); return mixc(tl(CLOTH, P), DIRT, .2 + .6 * (u < .16) + .6 * (v < .16)), n0(P)
tubes("BRO_SleeveRags", I, plaid)
shirt = lambda P: smax(smax(np.abs(torso0(P) - .016 - .008 * fbm(P, 8, 2)) - .009, V(0, 0, 0)[0] + (P @ nrm((1.0, .12, -.62)) - nrm((1.0, .12, -.62)).dot(V(-.13, 0, 1.80))) + .05 * noise(P, 9, 3), .006), 1.42 - P[:, 2] + .10 * noise(P, 11, 8), .006)
part("BRO_ShirtRemains", shirt, plaid, (-.95, -.75, 1.25), (.3, .5, 2.35), .008, 9000)
pre = [("Root", (0, .3, 0), (0, -.1, 0), None), ("Hips", (0, .60, 1.05), (0, .10, 1.08), "Root"), ("Sac_1", (0, .70, 1.08), (0, 1.25, 1.16), "Hips"), ("Sac_2", (0, 1.25, 1.16), (0, 1.95, .88), "Sac_1"), ("Spine", (0, .10, 1.08), (0, .06, 1.50), "Hips"), ("Chest", (0, .06, 1.50), (0, .04, 2.0), "Spine"), ("Belly", (0, .06, 1.50), (0, -.45, 1.36), "Spine"), ("Neck", (0, .04, 2.0), tuple(HC + V(0, .10, -.04)), "Chest"), ("Head", tuple(HC + V(0, .10, -.04)), tuple(HC + V(0, -.05, .22)), "Neck"), ("Jaw", tuple(HC + V(0, .01, -.10)), tuple(HC + V(0, -.18, -.25)), "Head"), ("Hook_1", tuple(HK), tuple(HK + (.03, -.03, -.16)), "Hips"), ("Hook_2", tuple(HK + (.03, -.03, -.16)), tuple(HK + (.03, -.03, -.46)), "Hook_1")]
rig("RIG_Brood", pre + BN); result = finish(SCRIPT_ARGS[0], "BRO")
