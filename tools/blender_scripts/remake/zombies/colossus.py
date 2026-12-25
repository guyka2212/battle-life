# md: DRAFT of the giant boss, SK_Zombie_Colossus. args: <out .blend>. Own design: many infected people grown into one body on four stilt limbs,
# a long leaning bone mask with one big hole and four smaller ones trailing off in a hook, a loose jaw, worms with split mouths, glowing boils as weak points.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"
for f_ in ("zsdf.py", "monsters_lib.py"): exec(open(D + f_, encoding="utf-8").read())
start("SK_Zombie_Colossus"); rng = np.random.default_rng(5); BN = []
# ---- joints
SH = {s: (s * .62, -.55, 3.05) for s in (1, -1)}; EL = {1: (1.72, -.28, 4.72), -1: (-1.62, -.42, 4.86)}; WR = {1: (1.38, -1.62, .98), -1: (-1.30, -2.0, .98)}
HP = {s: (s * .42, 1.42, 2.85) for s in (1, -1)}; KN = {1: (1.30, 2.02, 4.62), -1: (-1.38, 1.75, 4.74)}; AN = {1: (1.42, 2.62, .72), -1: (-1.52, 2.18, .72)}
SPN = bez([(0, 1.75, 2.95), (.03, 1.2, 3.45), (.12, .55, 4.12), (.15, -.05, 4.36), (.08, -.75, 4.14), (.02, -1.25, 3.94)], 17)
BO = [(-.74, .22, 3.60, .13), (-.62, .46, 3.72, .09), (-.82, .02, 3.44, .08), (-.68, .56, 3.50, .10), (-.56, .24, 3.92, .07), (-.80, .28, 3.36, .06), (-.62, .70, 3.62, .05), (-.86, .16, 3.30, .045), (-.60, .04, 3.86, .05), (.52, .95, 3.02, .10), (.47, 1.13, 2.90, .07), (.44, .82, 2.78, .06), (.10, .55, 2.40, .11), (-.10, .72, 2.44, .08), (.02, .34, 2.42, .06)]
# ---- body: hump of fused bodies, starved belly with ribs, spine breaking through
def body0(P):
    d = ellipsoid((.02, -.22, 3.32), (.90, 1.02, .86))(P); d = smin(d, ellipsoid((.16, .10, 3.72), (.60, .80, .68))(P), .3); d = smin(d, ellipsoid((0, .75, 3.0), (.50, .80, .52))(P), .3); d = smin(d, ellipsoid((0, 1.45, 2.92), (.46, .42, .36))(P), .25)
    d = smin(d, chain(P, [(0, -.85, 3.55), (0, -1.3, 3.55)], [.42, .30])[0], .3)
    for s in (1, -1): d = smin(d, chain(P, [SH[s], tuple(np.array(SH[s]) * .75 + np.array(EL[s]) * .25)], [.30, .20])[0], .18); d = smin(d, chain(P, [HP[s], tuple(np.array(HP[s]) * .75 + np.array(KN[s]) * .25)], [.26, .17])[0], .16)
    return d
def boil_bed(P): return sstep(.09, .0, np.abs(boils(P, BO) - .02))
def body(P):
    d = body0(P); side = sstep(.18, .45, np.abs(P[:, 0])) * sstep(-.5, -.1, P[:, 1]) * sstep(1.3, .9, P[:, 1]) * sstep(3.75, 3.35, P[:, 2]); rb = np.cos((P[:, 1] + (P[:, 2] - 3) * .35) * 2 * math.pi / .23)
    d = d - .038 * side * rb - .035 * fbm(P, 3.2, 3) - .012 * np.abs(noise(P, 17, 4)) - .022 * np.abs(np.sin(P[:, 2] * 15 + P[:, 1] * 9 + 4 * noise(P, 2.5, 8))) * (1 - side) - .016 * sstep(.06, .0, np.abs(noise(P, 4, 21))) - .05 * boil_bed(P)
    return smin(d, boils(P, [(x, y, z, r * 1.0) for x, y, z, r in BO]), .05)
def bodyc(P, N):
    n = fbm(P, 2.6, 3, 2); c = mixc(np.tile(SK, (len(P), 1)), SKD, .75 + 1.5 * n); c = mixc(c, RAWD, sstep(.10, .45, fbm(P, 3.5, 2, 9)) * .75); c = mixc(c, DIRT, sstep(3.0, 2.3, P[:, 2]) * .5)
    c = mixc(c, MOSS_, sstep(.45, .85, N[:, 2]) * sstep(-.02, .18, fbm(P, 3, 3, 5))); q = boils(P, BO); c = mixc(c, RAW * .6, sstep(.13, .03, q)); g = sstep(.012, -.004, q) * sstep(.72, .30, np.clip(fbm(P, 22, 2, 3) + .45, 0, 1)); return mixc(c, AMB * V(1, .62, .4), sstep(.02, 0, q)), g * .42
part("COL_Body", body, bodyc, (-1.35, -1.75, 2.0), (1.35, 2.0, 4.7), .015, 46000)
def spine(P):
    d = None
    for i, p in enumerate(SPN):
        L = .15 + .11 * math.sin(math.pi * i / 16); q = p + (0, .06, 0); e = chain(P, [tuple(q - (0, 0, .1)), tuple(q + (0, .05, L))], [.085, .028])[0]; e = np.minimum(e, chain(P, [tuple(q + (-.13, .02, -.02)), tuple(q + (.13, .02, -.02))], [.035, .035])[0]); d = e if d is None else np.minimum(d, e)
    return d - .006 * noise(P, 30)
def bonec(P, N): c = mixc(np.tile(BONE_, (len(P), 1)), BONED, .45 + 1.2 * fbm(P, 9, 3, 3)); return mixc(c, RAWD, sstep(.15, .4, fbm(P, 6, 2, 7)) * .5), np.zeros(len(P))
part("COL_Spine", spine, bonec, (-.4, -1.6, 2.6), (.6, 2.1, 5.0), .012, 6000)
# ---- limbs: front pair skinned raw red, rear pair pale skin over bone, all knobby
def limb(name, a, b, c, r, red, h):
    a, b, c = map(np.array, (a, b, c)); m1 = a * .5 + b * .5; f1 = b * .72 + c * .28; f2 = b * .35 + c * .65
    pts1 = [tuple(a), tuple(m1), tuple(b)]; pts2 = [tuple(b), tuple(f1), tuple(f2), tuple(c)]; k = r
    def fld(P):
        d1, t1 = chain(P, pts1, [k * 1.12, k * 1.0, k * .62], .1); d2, t2 = chain(P, pts2, [k * .60, k * .82, k * .58, k * .46], .1); d = smin(d1, d2, .05); d = smin(d, ellipsoid(tuple(b + (0, .02, .02)), (k * .74, k * .80, k * .85))(P), .07)
        d = smin(d, chain(P, [tuple(b), tuple(b + (b - c) * .035 + (0, .05, .05))], [k * .4, k * .16])[0], .05)
        w = fibres(P, a, b, 7) * (d1 < d2) + fibres(P, b, c, 7, 3) * (d1 >= d2); return d - (.017 if red else .009) * w - .012 * fbm(P, 7, 2)
    def colr(P, N):
        d1, _ = chain(P, pts1, [k] * 3); d2, t2 = chain(P, pts2, [k] * 4); w = np.where(d1 < d2, fibres(P, a, b, 7), fibres(P, b, c, 7, 3)); n = fbm(P, 4, 3, 3)
        if red: q = mixc(mixc(np.tile(RAW, (len(P), 1)), RAWD, .45 - .55 * w), SKD * 1.3, sstep(.10, .40, n + .75 * sstep(1.7, .1, np.linalg.norm(P - a, axis=1)) - .12) * .9); q = mixc(q, BONE_, sstep(.86, .99, w) * sstep(-.05, .2, n) * .5)
        else: q = mixc(mixc(np.tile(SK, (len(P), 1)), SKD, .6 + n * 1.2), RAWD, sstep(.2, .4, fbm(P, 3, 2, 12)) * .7); q = mixc(q, DIRT, sstep(1.6, .4, P[:, 2]) * .6)
        q = mixc(q, BONE_, sstep(k * 1.02, k * .72, np.linalg.norm(P - (b + (0, .06, .08)), axis=1)) * .8); return q, np.zeros(len(P))
    A = np.minimum(np.minimum(a, b), c) - .3; B_ = np.maximum(np.maximum(a, b), c) + .3; return part(name, fld, colr, A, B_, h, 9000)
for s, n in ((1, "L"), (-1, "R")):
    limb("COL_FrontArm_" + n, SH[s], EL[s], WR[s], .205, True, .012); limb("COL_HindLeg_" + n, HP[s], KN[s], AN[s], .165, False, .012)
    BN += [("FrontUpper_" + n, SH[s], EL[s], "Chest"), ("FrontLower_" + n, EL[s], WR[s], "FrontUpper_" + n), ("HindUpper_" + n, HP[s], KN[s], "Pelvis"), ("HindLower_" + n, KN[s], AN[s], "HindUpper_" + n)]
# ---- hands: three very long pale fingers and a thumb, standing on their tips
def hand(n, wr, palm, digs, r, red, h, tris):
    wr, palm = np.array(wr), np.array(palm); ch = []
    for i, (ang, L, hz) in enumerate(digs):
        a = math.radians(ang); u = np.array((math.sin(a), -math.cos(a), 0)); k0 = palm + u * .13; k1 = palm + u * (.13 + L * .32) + (0, 0, hz); k2 = palm + u * (.13 + L * .70); k2[2] = palm[2] * .55 + hz * .25; k3 = palm + u * (.13 + L * .86); k3[2] = .012; ch.append([k0, k1, k2, k3])
    def f(P):
        d = chain(P, [tuple(wr), tuple(palm)], [r * 1.05, r * 1.25])[0]
        for c in ch:
            e = chain(P, [tuple(x) for x in c], [r * .62, r * .46, r * .36, .008], .012)[0]
            for j in (1, 2): e = smin(e, np.linalg.norm(P - V(*c[j]), axis=1) - r * (.60 if j == 1 else .48), .02)
            d = smin(d, e, .05)
        return d - .005 * fbm(P, 16, 2) - .004 * fibres(P, wr, palm, 9)
    def cl(P, N):
        t = sstep(r * 1.3, r * 2.6, np.linalg.norm(P - V(*palm), axis=1)) * (P[:, 2] < wr[2] - .02 + 9 * (np.linalg.norm(P - V(*palm), axis=1) > .22)); w = fibres(P, wr, palm, 9); base = mixc(np.tile(RAW, (len(P), 1)), RAWD, .5 - .5 * w) if red else mixc(np.tile(SK, (len(P), 1)), DIRT, .55 + fbm(P, 6, 2))
        q = mixc(base, mixc(np.tile(BONE_, (len(P), 1)), BONED, .25 + fbm(P, 8, 2, 4)) if red else mixc(np.tile(SKD, (len(P), 1)), BONED, .5 + fbm(P, 8, 2, 4)), t); return mixc(q, DIRT, sstep(.16, .02, P[:, 2]) * .75), np.zeros(len(P))
    A = np.array(ch).reshape(-1, 3); part("COL_" + n, f, cl, np.minimum(A.min(0), wr) - .15, np.maximum(A.max(0), wr) + .15, h, tris); lr = n[-1]; pb = ("FrontLower_" if red else "HindLower_") + lr; BN.append((n, wr, palm, pb))
    for i, c in enumerate(ch):
        p_ = n
        for j in range(3): b_ = "%s_Digit%d_%d" % (n, i + 1, j + 1); BN.append((b_, c[j], c[j + 1], p_)); p_ = b_
for s, n in ((1, "L"), (-1, "R")):
    w = np.array(WR[s]); hand("Hand_" + n, WR[s], w + (-s * .03, -.13, -.36), [(-34 - s * 4, 1.05, .36), (-4 - s * 6, 1.22, .42), (28 - s * 4, 1.08, .37), (s * -112, .80, .24)], .105, True, .0085, 11000)
    w = np.array(AN[s]); hand("Foot_" + n, AN[s], w + (s * .02, .02, -.38), [(s * 28, .72, .10), (s * -38, .62, .10), (s * 160, .55, .08)], .085, False, .0095, 5000)
# ---- head: long bone mask, leaning to his right
H0, AXH = V(0, -1.40, 3.98), nrm((-.10, -.24, -1)); FH = nrm(V(0, -1, 0) - AXH * V(0, -1, 0).dot(AXH)); XH = np.cross(FH, AXH) * -1.0
if XH[0] < 0: XH = -XH
def HL(P): q = P - H0; return q @ XH, q @ FH, q @ AXH
def HW(x, y, t): return np.array(H0 + XH * x + FH * y + AXH * t, float)
_T = [0, .25, .55, .95, 1.25, 1.45]; _A = [.25, .40, .425, .345, .275, .22]; _B = [.20, .34, .36, .27, .19, .12]
HOLES = [(-.115, .52, .150), (.205, .37, .072), (.235, .66, .088), (.115, .885, .070), (-.085, .975, .050)]     # x, down, radius: one well, four in a hook
def face_y(x, t): return float(np.interp(t, _T, _B)) * max(0, 1 - (abs(x) / float(np.interp(t, _T, _A))) ** 2.5) ** .4
def mask0(P):
    x, y, t = HL(P); a, b = curve(_T, _A, t), curve(_T, _B, t); k = (np.abs(x / a) ** 2.5 + np.abs(y / b) ** 2.5) ** .4; r = np.sqrt(x * x + y * y); d = np.where(k > 1e-3, r * (1 - 1 / np.maximum(k, 1e-3)), -np.minimum(a, b)); return smax(d, np.maximum(-t, t - 1.45), .16)
def mask(P):
    x, y, t = HL(P); d = mask0(P); d = d + .02 * sstep(.045, .0, np.abs(x + .03 + .04 * np.sin(t * 6))) * sstep(.5, 1.0, t)                         # the seam where two skulls met
    cr = np.minimum(np.abs(x - .06 - .22 * (t - .1) - .03 * np.sin(t * 31)) + (t > .42) * 1., np.abs(x + .30 - .10 * t - .025 * np.sin(t * 40)) + ((t < .55) | (t > 1.1)) * 1.); d = np.maximum(d, -(np.maximum(cr - .006, -(d + .03)))) - .014 * fbm(P, 8, 3) + .010 * sstep(.25, .5, noise(P, 26, 2)) - .012 * sstep(.05, 0, np.abs(noise(P, 5, 31)))
    for hx, ht, r in HOLES: q = np.hypot(x - hx, t - ht); fr = np.abs(d); d = smin(d, np.sqrt((q - r * 1.12) ** 2 + np.maximum(np.abs(mask0(P)) - .0, 0) ** 2) * 1.0 - r * .23 + (y < 0) * 9, .035)
    for hx, ht, r in HOLES: q = np.hypot(x - hx, t - ht); d = smax(d, -np.maximum(q - r * (.98 + .08 * noise(P, 20, 3)), .02 - y), .012)
    for i in range(9): tx = -.20 + i * .05; d = smin(d, chain(P, [tuple(HW(tx, .085 - tx * tx, 1.38)), tuple(HW(tx * .95, .10 - tx * tx, 1.50 + .05 * ((i * 7) % 4)))], [.026, .009])[0], .008)
    return d
def maskc(P, N):
    x, y, t = HL(P); n = fbm(P, 5, 3, 3); c = mixc(np.tile(BONE_, (len(P), 1)), BONED, .62 + 1.6 * n)
    for hx, ht, r in HOLES: c = mixc(c, DIRT, sstep(r * .9, r * .2, np.abs(x - hx + .02 * np.sin(t * 22))) * sstep(ht, ht + r, t) * sstep(ht + 6 * r, ht + r, t) * .8)       # what runs out of the holes
    c = mixc(c, RAWD * 1.4, sstep(.02, .10, fbm(P, 3.2, 3, 14) + .10 * (x < -.12)) * sstep(.75, 1.05, t) * .8); c = mixc(c, SKD, sstep(.25, -.05, t) + sstep(.10, -.05, y)); c = mixc(c, RAWD, sstep(1.18, 1.42, t) * .75 * (t < 1.46)); g = np.zeros(len(P))
    for hx, ht, r in HOLES: q = np.hypot(x - hx, t - ht); c = mixc(c, RAWD, sstep(r * 1.75, r * 1.15, q) * (y > .05) * .65); ins = (q < r * 1.02) & (mask0(P) < -.015); c = mixc(c, lin("120806"), ins * 1.); e = ins * sstep(r * .42, r * .16, q) * (y < .12); g = np.maximum(g, e * .5); c = mixc(c, AMB, e)
    return c, g
part("COL_HeadMask", mask, maskc, HW(0, 0, .7) - .95, HW(0, 0, .7) + .95, .0085, 24000)
JC = [HW(-.30, -.02, 1.02), HW(-.27, .00, 1.55), HW(-.15, .14, 1.98), HW(.05, .20, 2.06), HW(.20, .12, 1.86), HW(.27, .00, 1.42), HW(.29, -.02, 1.02)]
def jaw(P):
    d = chain(P, [tuple(p) for p in JC], [.035, .055, .062, .066, .062, .055, .035], .05)[0]
    for i in range(9): u = .8 + i * .55; p = bez(JC, 61)[int(u * 10)]; d = smin(d, chain(P, [tuple(p), tuple(p - AXH * (.15 + .05 * ((i * 5) % 3)) + FH * .02)], [.026, .007])[0], .012)
    return d - .006 * fbm(P, 11, 2)
part("COL_Jaw", jaw, lambda P, N: (lambda c: (mixc(c, RAWD, sstep(.06, .16, np.abs(fbm(P, 7, 2, 2))) * .6), np.zeros(len(P))))(mixc(np.tile(BONE_, (len(P), 1)), BONED, .5 + fbm(P, 9, 2))), np.min(JC, 0) - .25, np.max(JC, 0) + .25, .008, 6000)
# ---- hanging things: hair, torn skin hood, jaw strings, clothes of the people inside
I = []
for i in range(190): a = rng.uniform(-1, 1); a = math.copysign(abs(a) ** .55, a); t = rng.uniform(-.02, .22); x = a * .42; I.append(rag(rng, HW(x, -.12 - .16 * (1 - a * a) + rng.uniform(-.05, .05), t), (a * .14, -.02 + .05 * abs(a), .02), rng.uniform(.7, 1.75) * (.55 + .45 * abs(a)), rng.uniform(.007, .017), .07, 9, flat=.5))
tubes("COL_Hair", I, (HAIR_, 0)); I = []
for i in range(48):
    a = -1 + 2 * i / 47; an = a * 2.0; x, y = .46 * math.sin(an), .10 - .10 * math.cos(an); I.append(rag(rng, HW(x * 1.02, -.10 + (.30 if abs(a) < .2 else 0) * 0 - .06 * math.cos(an), .02 + .24 * abs(a)), (x * .12, .0, 0), rng.uniform(.55, 1.35) * (.45 + .6 * abs(a)), rng.uniform(.045, .11), .06, 10, (1, .4 * a, 0)))
for i in range(64): y = rng.uniform(-1.1, 1.4); s = rng.choice((-1, 1)); I.append(rag(rng, (s * rng.uniform(.45, .72), y, 2.95 + rng.uniform(-.1, .15) - .1 * abs(y)), (s * .05, 0, -.05), rng.uniform(.4, 1.15), rng.uniform(.045, .11), .09, 9, (0, 1, 0)))
for i in range(22): x = rng.uniform(-.30, .30); I.append(rag(rng, HW(x, .12 + .12 * (1 - (x / .3) ** 2), -.03 + .10 * abs(x)), HW(x * 1.12, .345 - 1.0 * x * x, .15) - HW(x, .24, 0), rng.uniform(.04, .16) + 1.1 * abs(x), rng.uniform(.04, .07), .05, 9, (1, 0, 0), .16))      # what is left of the scalp
tubes("COL_TornSkin", I, lambda P, N: (mixc(mixc(np.tile(SKD, (len(P), 1)), SK, .3 + 1.2 * fbm(P, 5, 2)), RAWD, sstep(.05, .35, fbm(P, 4, 2, 6))), np.zeros(len(P)))); I = []
for i in range(14): x = rng.uniform(-.24, .24); I.append((bez([HW(x, .04, 1.32), HW(x * 1.05, .02, 1.6), HW(x * .8, .11, 1.9)], 7), [.020, .010, .006, .005, .006, .010, .018], 5, 1, (1, 0, 0)))
tubes("COL_JawStrings", I, (RAWD * 1.5, 0)); I = []
for i in range(16): y = rng.uniform(-.55, 1.25); s = 1 if i % 3 else -1; I.append(rag(rng, (s * (.80 - .22 * max(0, y - .3)), y, 3.12 + rng.uniform(-.1, .2)), (s * .10, 0, 0), rng.uniform(.6, 1.2), rng.uniform(.09, .17), .06, 10, (0, 1, 0), .06))
def plaid(P, N): u, v = np.abs(((P[:, 1] * 7) % 1) - .5), np.abs(((P[:, 2] * 7) % 1) - .5); c = mixc(np.tile(CLOTH, (len(P), 1)), DIRT, .25 + .55 * (u < .16) + .55 * (v < .16)); return np.where((P[:, 1] > .55)[:, None], mixc(np.tile(DENIM, (len(P), 1)), DIRT, .25 + fbm(P, 6, 2)), c), np.zeros(len(P))
tubes("COL_ClothScraps", I, plaid)
# ---- people in the hump: four small reaching arms and a face that never got out
ARMS = [((.60, .05, 3.86), (.35, .05, .30), 1), ((-.30, .85, 3.68), (-.25, .30, .30), 2), ((.50, .66, 3.55), (.42, .25, .05), 3), ((-.62, -.45, 3.82), (-.35, -.15, .22), 4)]
def folk(P):
    d = None
    for a, u, sd in ARMS:
        a, u = np.array(a), np.array(u); e = a + u * .75; w = e + np.array((u[0] * .15, -.10, .30 if sd != 3 else -.32)); f = chain(P, [tuple(a - u * .35), tuple(a), tuple(e), tuple(w)], [.075, .062, .044, .030], .03)[0]; up = (w - e) / np.linalg.norm(w - e); sx = np.cross(up, (0, 1, 0)); sx /= np.linalg.norm(sx); f = smin(f, chain(P, [tuple(w), tuple(w + up * .09)], [.034, .042])[0], .03)
        for i in range(5): o = (i - 2) * .021; b0 = w + up * (.10 if i else .04) + sx * o; b1 = b0 + up * .055 + sx * o * .9; b2 = b1 + up * .035 + np.array((0, -.045, 0)) + sx * o * .3; f = smin(f, chain(P, [tuple(b0), tuple(b1), tuple(b2)], [.012, .010, .007], .004)[0], .010)
        d = f if d is None else np.minimum(d, f)
    return d - .003 * fbm(P, 18, 2)
part("COL_ReachingArms", folk, lambda P, N: (mixc(mixc(np.tile(SK, (len(P), 1)), SKD, .4 + 1.3 * fbm(P, 7, 3)), RAWD, sstep(.12, .3, fbm(P, 5, 2, 5)) * .8), np.zeros(len(P))), (-1.1, -.9, 2.9), (1.25, 1.4, 4.6), .008, 9000)
# ---- a street sign it walked through
a_, b_ = np.array((-.35, .62, 3.25)), np.array((.62, .98, 4.78)); tubes("COL_SignPole", [(bez([a_, a_ * .5 + b_ * .5 + (.03, 0, -.04), b_], 8), [.030] * 8, 8, 1, (1, 0, 0))], (RUST, 0)); up = nrm(b_ - a_); sx = nrm(np.cross(up, (.3, 1, .2))); fw = np.cross(up, sx); c_ = b_ - up * .16; sv = [c_ + sx * x * .20 + up * z * .20 + fw * y for y in (-.008, .008) for x, z in ((-1, -1), (1, -1), (1.0, .72), (.55, 1), (-1, 1))]
obj("COL_Sign", sv, [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5)], (lin("c98a1c"), 0), False)
# ---- worms: one chain per hole. "Out" for the attack view, "In" = tips waiting inside the holes
def worm(tag, i, pts, r, out):
    n = 34 if out else 10; p = bez(pts, n); u = np.linspace(0, 1, n); rad = r * (1 - .45 * u) * (1 + .10 * np.cos(np.arange(n) * math.pi)); t = p[-1] - p[-2]; t /= np.linalg.norm(t); s = np.cross(t, (.1, .2, 1)); s /= np.linalg.norm(s); w = np.cross(t, s); it = [(p, rad, 10, 1, s)]; e = p[-1]; R = rad[-1]
    for j in range(3): a = 2.094 * j + i; o = s * math.cos(a) + w * math.sin(a); it.append((bez([e + o * R * .55 - t * R * .3, e + o * R * 1.35 + t * R * 1.3, e + o * R * 1.10 + t * R * 2.7], 6), R * np.array([.62, .66, .55, .38, .2, .03]), 6, .5, np.cross(t, o)))
    ctr = V(*e)
    def cl(P, N): q = np.linalg.norm(P - ctr, axis=1); k = np.zeros(len(P)); dd = np.min(np.linalg.norm(P[:, None] - p[None].astype(F), axis=2), 1); ix = np.argmin(np.linalg.norm(P[:, None] - p[None].astype(F), axis=2), 1) / n; c = mixc(mixc(np.tile(WORM, (len(P), 1)), RAWD, .15 + .85 * ix ** 2), DIRT, .35 * (1 - ix) + .3 * noise(P, 25)); g = sstep(R * 1.5, R * .4, q); return mixc(c, AMB, g), g * (.6 if out else .25)
    o_ = tubes("COL_Worm%s_%d" % (tag, i + 1), it, cl); o_.hide_render = out; o_.hide_viewport = out; return p
ENDS = [[(-.10, .55, .45), (-.40, 1.05, .75), (-.20, 1.55, .35), (-.45, 2.05, .75)], [(.30, .50, .20), (.62, .85, -.05), (.95, 1.05, .30), (1.15, 1.50, .15)], [(.42, .45, .78), (.80, .80, 1.05), (.75, 1.30, .85), (1.05, 1.75, 1.10)], [(.18, .50, 1.05), (.10, .90, 1.45), (.40, 1.30, 1.50), (.35, 1.75, 1.95)], [(-.20, .45, 1.10), (-.50, .75, 1.40), (-.55, 1.15, 1.25), (-.90, 1.45, 1.55)]]
for i, (hx, ht, r) in enumerate(HOLES):
    root = [HW(hx, -.12, ht), HW(hx, .10, ht), HW(hx * 1.02, .36, ht)]; p = worm("Out", i, root + [HW(*e) for e in ENDS[i]], r * .62, True); worm("In", i, [HW(hx - .3 * r, -.10, ht), HW(hx + .15 * r, 0, ht), HW(hx + .1 * r, face_y(hx, ht) - .13, ht + .1 * r)], r * .58, False); q = p[np.linspace(0, len(p) - 1, 8).astype(int)]
    for j in range(7): BN.append(("Worm%d_%d" % (i + 1, j + 1), q[j], q[j + 1], "Worm%d_%d" % (i + 1, j) if j else "Head"))
S_ = SPN[::-1]; pre = [("Root", (0, 0, 0), (0, -.4, 0), None), ("Pelvis", (0, 1.6, 2.95), (0, 1.0, 3.1), "Root"), ("Spine", (0, 1.0, 3.1), (0, .3, 3.35), "Pelvis"), ("Chest", (0, .3, 3.35), (0, -.75, 3.55), "Spine"), ("Neck", (0, -.75, 3.55), tuple(HW(0, -.1, .1)), "Chest"), ("Head", tuple(HW(0, -.1, .1)), tuple(HW(0, 0, 1.0)), "Neck"), ("Jaw", tuple(HW(0, -.02, 1.02)), tuple(HW(0, .15, 2.0)), "Head")]
rig("RIG_Colossus", pre + BN); result = finish(SCRIPT_ARGS[0], "COL"); result["back top"] = round(float(max((v.co.z for v in bpy.data.objects["COL_Body"].data.vertices))), 2)
