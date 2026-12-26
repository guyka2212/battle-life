# md: SK_Zombie_Brood, final pieces (exec'd after zsdf.py and monsters_lib.py). Same design as the approved draft brood.py: a butcher-big torso grown onto a six-legged
# body, glowing sac behind, one swollen club arm, one skinned arm with a bone blade, one long horn and one stump, tow chain, torn plaid shirt and denim.
# part() and strips() only register here; joints are shared with the rig. Helpers are the same as in colossus_parts.py.
PARTS = {}; STRIPS = {}; n0 = lambda P: np.zeros(len(P), F); tl = lambda c, P: np.tile(c, (len(P), 1)); A_ = lambda *x: np.array(x, float); T_ = lambda v: tuple(map(float, v))
def part(name, f, col, lo, hi, h, tris, micro=None, rough=.62, metal=None): PARTS[name] = dict(f=f, col=col, lo=np.asarray(lo, float), hi=np.asarray(hi, float), h=h, tris=tris, micro=micro, rough=rough, metal=metal)
def strips(name, items, col, micro=None, rough=.7, metal=None): STRIPS[name] = dict(items=items, col=col, micro=micro, rough=rough, metal=metal)
def warp(P, a=.03, s=7): return P + a * np.stack([noise(P, s, 41), noise(P, s, 42), noise(P, s, 43)], 1) + a * .35 * np.stack([noise(P, s * 3.3, 44), noise(P, s * 3.3, 45), noise(P, s * 3.3, 46)], 1)
def veins(P, s=7, sd=2, w=.05): return sstep(w, 0, np.abs(noise(warp(P, .05, 5), s, sd))) * sstep(-.12, .12, fbm(P, 3, 2, sd + 20))
def skin_m(P): return .0022 * fbm(P, 46, 3, 3) - .0018 * sstep(.10, 0, np.abs(noise(P * V(1, 1, 1.9), 22, 7))) - .0010 * sstep(.12, 0, np.abs(noise(P, 60, 9))) + .0026 * veins(P)
def crack(P, s=13): return sstep(.035, 0, np.abs(noise(warp(P), s, 3))) * sstep(-.02, .16, fbm(P, 4, 2, 33))
def bone_m(P): return .0011 * fbm(P, 60, 3, 5) - .0020 * crack(P) - .0013 * sstep(.35, .6, noise(P, 95, 6))
def cloth_m(P): return .0010 * fbm(P * V(1, 1, .25), 150, 2, 5) + .0010 * fbm(P * V(.25, .25, 1), 150, 2, 6) + .002 * fbm(P, 22, 2)
def skinc(P, k=.55, s=2): n = fbm(P, 4, 3, s); m = fbm(P, 21, 3, s + 3); c = mixc(tl(SK, P), SKD, k + 1.3 * n + .6 * m); c = mixc(c, RAWD, sstep(.10, .42, fbm(P, 5.5, 3, s + 7)) * .65); return mixc(c, lin("4a3338"), veins(P) * .32)
def bonec(P, k=.5, s=3): n = fbm(P, 8, 4, s); c = mixc(tl(BONE_, P), BONED, k + 1.4 * n); return mixc(c, DIRT, .65 * crack(P) + .22 * sstep(.35, .6, noise(P, 95, 6)))
def along(P, a, b): ax, f_, s_ = frame(V(*b) - V(*a), (0.13, -1, .21)); q = P - V(*a); return q @ s_, q @ f_, q @ ax
def strands(P, a, b, sd=0): x, y, t = along(P, a, b); L = np.stack([x, y, t * .10], 1); return noise(L, 60, 60 + sd) + .55 * noise(L, 130, 61 + sd)
def rawc(P, a, b, sd=0): f_ = strands(P, a, b, sd); q = mixc(tl(RAW * 1.05, P), RAWD * .75, .46 - .3 * fibres(P, a, b, 7, sd) - 1.15 * f_ + .5 * fbm(P, 5, 3, 3)); q = mixc(q, lin('b98f78'), sstep(.30, .52, f_) * sstep(-.15, .15, fbm(P, 4, 2, 8)) * .55); return mixc(q, RAWD * .30, sstep(-.28, -.52, f_) * .8)
HOT = V(1, .62, .4); EMB = lin("5a0d04")
def ember(h):
    """glow colour by heat 0..1: almost black red, blood red, orange, a small yellow core"""
    c = np.tile(lin("2c0502").astype(F), (len(h), 1)); c = mixc(c, lin("8e1503"), sstep(.10, .50, h)); c = mixc(c, lin("e8560a"), sstep(.34, .70, h)); return mixc(c, lin("ffa733"), sstep(.70, .97, h) * .85)
def boilc(P, c, L_, dr, k=.55):
    """red at the rim, hottest where the skin is thinnest, dark veins across"""
    q = boils(P, L_); dr = nrm(dr); h = n0(P)
    for x, y, z, r in L_: h = np.maximum(h, 1 - sstep(.25, 1.75, np.linalg.norm(P - V(x, y, z) - dr * r, axis=1) / r + .35 * noise(P, 26, 3)))
    c = mixc(c, RAW * .55, sstep(.085, .015, q)); on_ = sstep(.012, -.002, q); g = on_ * h ** 1.2 * (1 - .75 * veins(P, 15, 6, .08)) * (.75 + .8 * fbm(P, 30, 3, 3)); g = np.clip(g, 0, 1); return mixc(c, ember(g), on_ * sstep(.0, .25, g)), sstep(.05, .9, g) * k
# ---------------------------------------------------------------- joints
SHO = {"R": (-.60, .02, 1.95), "L": (.58, .02, 1.93)}; ELB = {"R": (-.96, -.10, 1.55), "L": (.90, .02, 1.56)}; WRI = {"R": (-.84, -.72, 1.12), "L": (.74, -.52, 1.60)}
LEGS = {}
for s, k in ((1, "L"), (-1, "R")): LEGS["Front_" + k] = [A_(s * .30, .02, 1.02), A_(s * .80, -.42, 1.50), A_(s * 1.12, -.86, .56), A_(s * 1.16, -1.06, 0)]; LEGS["Mid_" + k] = [A_(s * .36, .36, 1.02), A_(s * 1.02, .34, 1.62), A_(s * 1.34, .36, .60), A_(s * 1.44, .34, 0)]; LEGS["Rear_" + k] = [A_(s * .30, .66, 1.04), A_(s * .84, 1.16, 1.60), A_(s * 1.12, 1.62, .60), A_(s * 1.18, 1.86, 0)]
SP = bez([(0, .72, 1.28), (0, .46, 1.36), (0, .40, 1.62), (0, .38, 1.90), (0, .22, 2.16), (0, -.10, 2.30)], 13); HC = V(0, -.44, 2.20)
BT = [(-.50, .10, 2.02, .075), (-.40, .20, 2.10, .055), (-.56, -.02, 1.92, .05), (.20, .30, 1.86, .06), (.10, .34, 1.74, .045), (.27, .27, 1.76, .035)]; WC, WR_ = (.27, -.50, 1.52), (.155, .30, .205)
# ---------------------------------------------------------------- body: torso and hips in one piece
def torso0(P):
    d = ellipsoid((0, -.16, 1.40), (.50, .47, .40))(P); d = smin(d, ellipsoid((0, -.02, 1.78), (.54, .35, .33))(P), .16); d = smin(d, ellipsoid((0, .10, 1.98), (.42, .27, .22))(P), .15)
    for s in (1, -1): d = smin(d, ellipsoid((s * .24, -.29, 1.76), (.25, .14, .16))(P), .06); d = smin(d, ellipsoid((s * .56, .02, 1.93), (.20 if s > 0 else .26, .20 if s > 0 else .25, .19 if s > 0 else .25))(P), .12)
    d = smin(d, chain(P, [(0, .02, 2.02), (0, -.30, 2.15)], [.20, .135])[0], .12); d = smin(d, ellipsoid((0, .12, 1.12), (.40, .40, .22))(P), .12)
    for k, r in (("R", (.225, .20)), ("L", (.140, .115))): a, b = A_(*SHO[k]), A_(*ELB[k]); d = smin(d, chain(P, [T_(a), T_(a * .7 + b * .3)], list(r))[0], .10)
    return d
def hips0(P):
    d = ellipsoid((0, .32, 1.02), (.40, .56, .26))(P); d = smin(d, ellipsoid((0, .76, 1.08), (.27, .30, .23))(P), .12)
    for L in LEGS.values(): a, b = L[0], L[1]; d = smin(d, chain(P, [T_(a), T_(a * .74 + b * .26)], [.150, .118])[0], .07)
    return d
def body0(P): return smin(torso0(P), hips0(P), .12)
RIB = [[(.06, -.575 + .012 * i, 1.35 + i * .085), (.24, -.560 + .012 * i, 1.385 + i * .085), (.40, -.42 + .012 * i, 1.42 + i * .085), (.47, -.26, 1.43 + i * .085)] for i in range(4)]
def ribs(P): return np.minimum.reduce([chain(P, r, [.017, .024, .021, .016], .02)[0] for r in RIB])
def wound(P): return ellipsoid(WC, WR_)(P) + .03 * noise(P, 16) + .012 * noise(P, 45, 2)
def skinon(P):
    """1 = skin on, 0 = raw. The left arm is skinned from just below the shoulder; same function for body and arm, so the torn edge runs over both"""
    x, y, t = along(P, SHO["L"], ELB["L"]); L = np.stack([x, y, t * .25], 1); e = t - .13 - .30 * fbm(L, 9, 2, 70) - .08 * noise(L, 28, 72); return np.where((P[:, 0] > .42) & (t > -.05), sstep(.02, -.012, e), 1.)
def body(P):
    d = body0(P); z, x, y = P[:, 2], P[:, 0], P[:, 1]; fr_ = y < -.05
    d = d - .014 * fbm(P, 5.5, 3) + .020 * sstep(.030, 0, np.abs(z - 1.585 + .42 * x ** 2 + .02 * noise(P, 6, 4))) * fr_ + .016 * sstep(.030, 0, np.abs(x + .02 * noise(P, 5, 3))) * (z > 1.60) * (z < 2.0) * fr_           # breast fold and breastbone
    d = d + .012 * sstep(.022, 0, np.abs(z - 1.22 + .30 * x ** 2 + .03 * noise(P, 4, 6))) * fr_ + .008 * sstep(.016, 0, np.abs(z - 1.33 + .22 * x ** 2 + .03 * noise(P, 4, 7))) * fr_                                          # belly rolls
    d = d - .016 * sstep(.030, .0, np.abs(z - 1.945 - .16 * np.abs(x))) * sstep(.05, .10, np.abs(x)) * sstep(.48, .36, np.abs(x)) * sstep(-.02, -.10, y)
    bk_ = sstep(.02, .20, y) * sstep(1.45, 1.6, z); d = d - .016 * bk_ * fibres(P, (0, .1, 1.3), (0, .1, 2.2), 9); d = d - .005 * sstep(1.12, 1.0, z) * strands(P, (0, .2, 1.0), (0, .9, 1.05), 4)
    for i in range(6): q = -.02 + i * .16; d = smin(d, chain(P, [(-.28, q, 1.15), (0, q + .02, 1.262), (.28, q, 1.15)], [.024, .040, .024])[0], .035)
    w = wound(P); d = smax(d, -w, .012); d = smin(d, smax(ellipsoid((0, -.12, 1.45), (.40, .37, .40))(P) - .02 * noise(P, 14, 5), w - .03, .01), .01); d = smin(d, np.maximum(ribs(P), w - .055), .010); d = d - .010 * sstep(.05, .015, np.abs(w - .012)) * sstep(-.02, .01, w)
    nv = np.linalg.norm(P - V(-.02, -.635, 1.33), axis=1); d = d + .022 * sstep(.030, .004, nv); return smin(d, boils(P, BT), .03)
def bodyc(P, N):
    z, y = P[:, 2], P[:, 1]; c = skinc(P, .50); k_ = skinon(P); r_ = rawc(P, SHO["L"], ELB["L"]); c = mixc(r_, c, k_); c = mixc(c, RAWD * .35, 4 * k_ * (1 - k_) * .8); hp = sstep(1.18, 1.02, z - .10 * np.maximum(y, 0)) * sstep(-.35, -.05, y); hp = np.maximum(hp, sstep(.50, .62, y)); c = mixc(c, mixc(rawc(P, (0, .2, 1.0), (0, .9, 1.05), 4) * .75, skinc(P, .9, 5), sstep(-.05, .10, fbm(P, 5, 3, 12))), hp * .9)
    c = mixc(c, bonec(P, .55), sstep(1.215, 1.245, z + .01 * noise(P, 20)) * sstep(1.32, 1.30, z) * sstep(.42, .5, y) * sstep(.16, .08, np.abs(P[:, 0])))
    w = wound(P); c = mixc(c, RAW * .8, sstep(.045, .0, w + .02 * noise(P, 30))); c = mixc(c, RAWD * .5, sstep(.0, -.05, w)); rb = ribs(P); c = mixc(c, bonec(P, .30), sstep(.007, .002, rb) * (w < .05)); em = sstep(-.05, -.12, w) * sstep(.008, .02, rb) * sstep(-.1, .3, fbm(P, 12, 2, 8)); c = mixc(c, EMB, em * .7)
    c = mixc(c, RAWD * .8, sstep(.30, .55, fbm(P, 7, 3, 51)) * sstep(1.7, 1.5, z) * .8); c = mixc(c, DIRT, sstep(1.15, .85, z) * .45); c, g = boilc(P, c, BT, (-.35, .85, .35)); return c, np.maximum(g, em * .12)
part("Body", body, bodyc, (-.98, -.85, .60), (.95, 1.18, 2.42), .0095, 4900, lambda P: skin_m(P) * (.35 + .65 * skinon(P)) + .003 * skinon(P) + .003 * (1 - skinon(P)) * strands(P, SHO["L"], ELB["L"]))
# ---------------------------------------------------------------- arms
def digs(w, u, side, n, L, r, spread):
    w, u, side = A_(*w), nrm(u).astype(float), nrm(side).astype(float); dn = np.cross(u, side); dn = dn if dn[2] < 0 else -dn; o = []
    for i in range(n): s = (i - (n - 1) / 2) * spread; q = 1 - .10 * abs(i - (n - 1) / 2 + .3); a = w + u * L * .30 + side * s; b = a + u * L * .62 * q + side * s * .7; c = b + u * L * .42 * q + dn * L * .52 + side * s * .2; o.append((a, b, c, r))
    a = w + side * spread * (n / 2) * 1.1; b = a + side * L * .38 + u * L * .20; c = b + u * L * .55 + dn * L * .14; o.append((a, b, c, r * 1.05)); return o
DG = {"R": digs((-.82, -.80, 1.03), (.10, -.50, -.86), (1, 0, 0), 3, .40, .070, .130), "L": digs((.73, -.58, 1.59), (-.15, -1, -.10), (-1, 0, 0), 4, .27, .025, .054)}
BA = [(-1.15, -.24, 1.46, .07), (-1.12, -.40, 1.36, .05), (-1.12, -.10, 1.60, .05), (-1.12, -.32, 1.27, .035), (-1.155, -.34, 1.42, .028), (-1.06, -.52, 1.33, .03)]
PRM = {"R": dict(r1=[.215, .190, .185], r2=[.185, .225, .205, .165], eb=.13, cleft=.27), "L": dict(r1=[.135, .108, .078], r2=[.078, .092, .060, .066], eb=.08, cleft=.15)}
def digd(P, dg, k=.012): return np.stack([chain(P, [T_(a), T_(b), T_(c)], [r, r * .84, r * .13], k)[0] for a, b, c, r in dg], 1)
def arm(x, tris):
    a, b, c = map(np.array, (SHO[x], ELB[x], WRI[x])); dg = DG[x]; palm = np.mean([d_[0] for d_ in dg[:-1]], 0); q_ = PRM[x]; red = x == "L"; m1 = (a + b) / 2; m2 = b * .55 + c * .45; u = nrm(c - b).astype(float); sd = nrm(np.cross(u, (0, 0, 1))).astype(float); up = np.cross(sd, u); up = up if up[2] > 0 else -up
    SPU = [(b + (c - b) * t + up * o + sd * s, up * .7 + sd * s * 1.8 - u * .15, L, r) for t, o, s, L, r in ((.18, .13, .03, .20, .055), (.44, .17, -.04, .17, .050), (.68, .15, .05, .15, .046), (.92, .12, -.02, .12, .040))] if not red else []
    def raw(P):
        d1 = chain(P, [T_(a), T_(m1), T_(b)], q_["r1"], .07)[0]; d2 = chain(P, [T_(b), T_(m2), T_(c), T_(palm)], q_["r2"], .06)[0]
        if red:
            for o, r in ((-up * .045, .062), (up * .04 + sd * .02, .058)): d1 = smin(d1, chain(P, [T_(a * .75 + b * .25 + o), T_(m1 + o * 1.2), T_(b * .9 + a * .1 + o * .5)], [.03, r, .02], .03)[0], .02)
            for o, r in ((sd * .035, .050), (-sd * .035 + up * .012, .048), (-up * .03, .046)): d2 = smin(d2, chain(P, [T_(b + o * .8), T_(b * .7 + c * .3 + o * 1.25), T_(c + o * .5)], [.035, r, .016], .03)[0], .012)
        else:
            d1 = smin(d1, chain(P, [T_(a * .7 + b * .3 + up * .05), T_(a * .2 + b * .8 + up * .09)], [.13, .10])[0], .08); d2 = smin(d2, ellipsoid(T_(b * .4 + c * .6 - up * .03 - sd * .02), (.235, .27, .22))(P), .10)
        return d1, d2
    def spurs(P): return np.minimum.reduce([chain(P, [T_(p - nrm(v) * .05), T_(p + nrm(v) * L * .5), T_(p + nrm(v) * L - u * L * .25)], [r, r * .62, .004], .01)[0] for p, v, L, r in SPU]) if SPU else np.full(len(P), 1e3, F)
    def fld(P):
        d1, d2 = raw(P); r_ = np.linalg.norm(P - V(*b), axis=1); cl = q_["cleft"]; d = smax(smin(d1, d2, .05), (.022 + .02 * sstep(cl * 1.1, cl * 2.2, r_) - .5 * sstep(cl * 1.15, cl * .85, r_) - np.abs(d1 - d2)) * .5, .012); w = np.where(d1 < d2, fibres(P, T_(a), T_(b), 7), fibres(P, T_(b), T_(c), 7, 3))
        for i in range(len(dg)):
            A, B, C, r = dg[i]; e = chain(P, [T_(A), T_(B), T_(C)], [r, r * .84, r * .13], .012)[0]
            for J, k in ((A, 1.12), (B, .98)): e = smin(e, np.linalg.norm(P - V(*J), axis=1) - r * k, r * .35)
            d = smin(d, e, .030 if not red else .014)
        if red: d = d - .007 * w - .004 * fbm(P, 14, 2)
        else: d = d - .006 * w - .013 * fbm(P, 9, 3) - .005 * np.sin(along(P, T_(b), T_(c))[2] * 62 + 5 * noise(P, 5, 8)) * sstep(.05, .20, fbm(P, 4, 2, 5) + .12); d = smin(d, spurs(P), .018); d = smin(d, boils(P, BA), .03)
        return d
    def claw(P): return np.minimum.reduce([(chain(P, [T_(B * .72 + C * .28), T_(C)], [r * .66, r * .13])[0] if not red else chain(P, [T_(A * .15 + B * .85), T_(B), T_(C)], [r * .9, r * .84, r * .13])[0]) for A, B, C, r in dg]) + .010 * noise(P, 40, 5)
    def cl(P, N):
        d1, d2 = raw(P); k = claw(P)
        if red: q = np.where((d1 < d2)[:, None], rawc(P, T_(a), T_(b)), rawc(P, T_(b), T_(c), 3)); k_ = np.maximum(skinon(P) * (d1 < d2 + .02), sstep(.20, .25, fbm(P * V(1, .5, 1), 9, 3, 23)) * .9); q = mixc(q, skinc(P, .5), k_); q = mixc(q, RAWD * .35, 4 * k_ * (1 - k_) * .8); g = n0(P); bl = np.linalg.norm(P - V(*b), axis=1); q = mixc(q, BONE_ * .8, sstep(.085, .06, np.linalg.norm(P - V(*(b - u * .06)), axis=1) + .02 * noise(P, 25)))
        else: q = mixc(skinc(P, .50), RAWD, sstep(.10, .40, fbm(P, 6, 3, 9)) * sstep(.2, .7, np.linalg.norm(P - V(*b), axis=1)) * .7); sp = spurs(P); q = mixc(q, RAWD * .8, sstep(.05, .006, sp) * .8); q = mixc(q, bonec(P, .45), sstep(.010, .002, sp)); q, g = boilc(P, q, BA, (-.95, -.05, .25))
        q = mixc(q, RAWD * .7, sstep(.03, .008, k) * .7); q = mixc(q, bonec(P, .40), sstep(.010, .001, k)); tip = np.minimum.reduce([np.linalg.norm(P - V(*C), axis=1) for _, _, C, _ in dg]); return mixc(q, RAWD * .5, sstep(.12 if not red else .06, .0, tip + .02 * noise(P, 30)) * .6), g
    X = np.array([a, b, c] + [p for d_ in dg for p in d_[:3]]); part("Arm" + x, fld, cl, X.min(0) - .33, X.max(0) + .33, .0075, tris, (lambda P: .0008 * fbm(P, 60, 2) + .0036 * np.where(raw(P)[0] < raw(P)[1], strands(P, T_(a), T_(b)), strands(P, T_(b), T_(c), 3))) if red else skin_m, .55 if red else .60); PARTS["Arm" + x]["raw"] = raw
arm("R", 2520); arm("L", 2600)
# bone blade: a flat scythe growing out of the elbow, sharp along the lower edge
BLD = bez([(.90, .10, 1.55), (1.02, -.10, 1.86), (1.14, -.44, 2.10), (1.16, -.80, 2.12), (1.10, -1.12, 1.96)], 22); _bn = nrm(np.cross(BLD[21] - BLD[0], BLD[10] - BLD[0])).astype(float); BLN = _bn if _bn[0] > 0 else -_bn; BWD = np.interp(np.linspace(0, 1, 22), [0, .12, .4, .7, 1], [.050, .070, .108, .084, .004]); BTH = np.interp(np.linspace(0, 1, 22), [0, .3, .8, 1], [.046, .028, .014, .003])
def blade(P):
    q = P - V(*BLD[0]); o = q @ V(*BLN); best = np.full(len(P), 1e9, F); t_ = n0(P); R = P - o[:, None] * V(*BLN); D = None
    for i in range(21):
        a0 = BLD[i] - BLN * float((BLD[i] - BLD[0]) @ BLN); a1 = BLD[i + 1] - BLN * float((BLD[i + 1] - BLD[0]) @ BLN); r, t = seg(R, a0, a1); m = r < best; best = np.where(m, r, best); t_ = np.where(m, (i + t) / 21, t_)
    cc = np.interp(t_, np.linspace(0, 1, 22), [float((p - BLD[0]) @ BLN) for p in BLD]).astype(F); w = np.interp(t_, np.linspace(0, 1, 22), BWD).astype(F); h = np.interp(t_, np.linspace(0, 1, 22), BTH).astype(F); in_ = sstep(-.01, .01, (R - V(*A_(1.0, -.60, 1.55))) @ V(0, 0, 1)); w = w - .030 * np.abs(noise(P, 17, 4)) * sstep(.25, .5, t_) * sstep(1., .85, t_) * w / .08
    k = np.sqrt((best / w) ** 2 + (np.abs(o - cc) / h) ** 2); return (k - 1) * np.minimum(w, h) * .8 - .003 * np.sin(t_ * 60 + 2 * noise(P, 9)) * sstep(.45, .05, t_)
def bladec(P, N): t = np.linalg.norm(P - V(*BLD[0]), axis=1); c = bonec(P, .42); c = mixc(c, RAWD, sstep(.34, .12, t + .10 * noise(P, 18)) * .85); return mixc(c, RAW * .55, sstep(.78, 1.10, t + .16 * noise(P * V(1, .3, 1), 20)) * .75), n0(P)
part("Blade", blade, bladec, BLD.min(0) - .13, BLD.max(0) + .13, .006, 520, bone_m, .50)
# ---------------------------------------------------------------- head
EY = [(.066, -.578, 2.222), (-.066, -.578, 2.222)]; HL = lambda P: P - HC; MX = lambda q: np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1)
def skull0(P):
    q = HL(P); X = MX(q); d = ellipsoid(T_(HC + V(0, .06, .055)), (.148, .185, .150))(P); d = smin(d, ellipsoid(T_(HC + V(0, -.075, -.03)), (.112, .110, .125))(P), .045)
    d = smin(d, chain(X, [(.0, -.178, .048), (.060, -.186, .078), (.125, -.125, .092), (.150, -.05, .070)], [.024, .030, .028, .018])[0], .022)          # brow, low in the middle = angry
    d = smin(d, chain(X, [(.045, -.160, -.045), (.108, -.128, -.022), (.146, -.03, .002), (.138, .04, .0)], [.022, .027, .018, .014])[0], .020)            # cheek bone and its arch
    d = smin(d, chain(X, [(.0, -.186, .035), (.0, -.206, -.010)], [.016, .013])[0], .018); d = smin(d, chain(X, [(.0, -.165, -.10), (.055, -.145, -.10), (.085, -.09, -.09)], [.036, .034, .026])[0], .025)
    d = smax(d, -ellipsoid((.158, -.062, .038), (.026, .065, .050))(X), .018); d = smax(d, -ellipsoid((.130, -.055, -.095), (.050, .085, .050))(X), .018)       # temple and cheek hollows
    d = smax(d, -ellipsoid((.066, -.172, .020), (.041, .075, .033))(X), .010); d = smax(d, -ellipsoid((.012, -.215, -.046), (.015, .06, .032))(X), .006); return smax(d, -ellipsoid((0, -.12, -.175), (.080, .10, .045))(X), .010)
def flap(P): q = HL(P); return q[:, 0] + .03 + .055 * np.sin(q[:, 2] * 22 + 1) + .05 * noise(P, 9, 6) + .02 * noise(P, 28, 8) + .9 * np.maximum(q[:, 1] - .02, 0) - 1.2 * np.maximum(-.075 - q[:, 2], 0) + .15 * sstep(.10, .17, q[:, 2])     # >0: skin still on
TE = [(.0115 + i * .0205, 1.0 if i != 2 else 1.5) for i in range(5)]
def skull(P):
    q = HL(P); d0 = skull0(P); d = d0 - .006 * fbm(P, 16, 3) + .004 * sstep(.05, 0, np.abs(noise(warp(P, .02, 10), 9, 21))); cr = np.abs(q[:, 0] + .055 + .02 * np.sin(q[:, 2] * 60) + .015 * noise(P, 40)) + (q[:, 2] < .07) * 1.; d = np.maximum(d, -np.maximum(cr - .004, -(d0 + .02)))
    sk = smax(d0 - .0085 - .005 * fbm(P, 20, 2, 4) - .003 * np.sin(q[:, 2] * 150 + 6 * noise(P, 12, 3)) * (q[:, 2] > .07), -flap(P) * .35, .006); sk = smax(sk, -ellipsoid((.066, -.19, .020), (.034, .075, .024))(MX(q)), .004); d = smin(d, sk, .003)
    for s in (1, -1):
        for i, (x, L) in enumerate(TE):
            L = L * (1 if (i, s) not in ((1, -1), (3, 1)) else .35); y = -.190 + x * x * 7; d = smin(d, chain(P, [T_(HC + V(s * x, y + .012, -.105)), T_(HC + V(s * x, y - .003, -.135)), T_(HC + V(s * x * .97, y, -.135 - .030 * L))], [.0115, .0095, .0035], .003)[0], .003)
    return d
def skullc(P, N):
    q = HL(P); d0 = skull0(P); c = bonec(P, .50); X = MX(q); c = mixc(c, RAWD * 1.2, sstep(.05, .22, fbm(P, 8, 3, 14)) * .65); f_ = flap(P); on_ = sstep(.002, .005, d0) * (f_ > -.01); c = mixc(c, RAWD, sstep(-.045, -.004, f_) * .85); c = mixc(c, skinc(P, .55, 6), np.clip(on_ * sstep(-.004, .006, f_), 0, 1)); c = mixc(c, RAW * .62, sstep(.026, .008, np.abs(f_ + .004 + .010 * noise(P, 50, 2))) * (d0 > -.012) * .92); so = ellipsoid((.066, -.172, .020), (.041, .075, .033))(X); c = mixc(c, RAWD * .5, sstep(.018, .004, so) * .8); c = mixc(c, lin("0e0604"), sstep(.004, -.004, so)); c = mixc(c, lin("0e0604"), sstep(.003, -.003, ellipsoid((.012, -.215, -.046), (.015, .06, .032))(X)))
    tz = sstep(-.112, -.122, q[:, 2]) * (q[:, 1] < -.10); c = mixc(c, GUM_ * .6, sstep(-.085, -.108, q[:, 2]) * (q[:, 1] < -.10) * (1 - tz) * .7); c = mixc(c, mixc(tl(lin("b79c62"), P), DIRT, .3 + fbm(P, 25, 2)), tz); c = mixc(c, RAWD * .5, sstep(-.10, -.135, q[:, 2]) * (q[:, 1] > -.10) * .9); g = sstep(.075, .015, np.minimum.reduce([np.linalg.norm(P - V(*e), axis=1) for e in EY])) * (so < .01) * .04; return mixc(c, AMB * HOT, g * 3), g
part("Skull", skull, skullc, T_(HC - .28), T_(HC + .28), .0042, 2700, lambda P: bone_m(P) * .7, .52)
JP = [(.118, .01, -.085), (.114, -.02, -.200), (.080, -.115, -.248), (.032, -.178, -.255), (0, -.186, -.252)]
def jaw(P):
    q = HL(P); X = MX(q); d = chain(X, JP, [.020, .030, .029, .031, .032], .02)[0]; d = smin(d, chain(X, [(.0, -.20, -.265), (.02, -.196, -.282)], [.024, .012])[0], .02)
    for s in (1, -1):
        for i in range(5): x = .012 + i * .0195; L = (.8, 1.0, .55, 1.75, .9)[i] * (1 if (i, s) != (3, -1) else .45); y = -.186 + x * x * 7; d = smin(d, chain(P, [T_(HC + V(s * x, y + .004, -.235)), T_(HC + V(s * x, y - .003, -.215)), T_(HC + V(s * x * 1.02, y - .004, -.215 + .028 * L))], [.012, .0095, .003], .003)[0], .003)
    return d - .004 * fbm(P, 20, 3)
def jawc(P, N): q = HL(P); c = bonec(P, .50); c = mixc(c, RAWD, sstep(.0, .18, fbm(P, 10, 3, 4)) * .8); tz = sstep(-.222, -.214, q[:, 2]) * (q[:, 1] < -.09); c = mixc(c, GUM_ * .6, sstep(-.245, -.225, q[:, 2]) * (q[:, 1] < -.09) * (1 - tz) * .8); return mixc(c, mixc(tl(lin("b79c62"), P), DIRT, .3 + fbm(P, 25, 2)), tz), n0(P)
part("Jaw", jaw, jawc, T_(HC + V(-.2, -.3, -.36)), T_(HC + V(.2, .1, -.02)), .0042, 900, lambda P: bone_m(P) * .7, .50)
part("Eyes", lambda P: np.minimum.reduce([np.linalg.norm(P - V(*e), axis=1) - .0165 for e in EY]), lambda P, N: (lambda r: (mixc(tl(AMB, P), lin("a02505"), r), .95 - .55 * r))(sstep(.006, .017, np.minimum.reduce([np.hypot(P[:, 0] - e[0], P[:, 2] - e[2] + .002) for e in EY]))), T_(HC - .25), T_(HC + .25), .0035, 160, None, .25)
HN = bez([HC + V(.09, .02, .13), HC + V(.23, .06, .24), HC + V(.40, -.02, .30), HC + V(.51, -.18, .25), HC + V(.49, -.34, .13), HC + V(.40, -.42, .07)], 18); HS = [HC + V(-.09, .02, .13), HC + V(-.20, .05, .235), HC + V(-.275, .03, .290)]; SPK = ((.03, -.11, .185, .07), (-.04, -.09, .19, .05), (.0, .0, .205, .09), (.05, .07, .19, .06), (-.03, .11, .17, .08))
def horns(P):
    d, t = chain(P, [T_(p) for p in HN], list(np.linspace(1, 0, 18) ** .75 * .066 + .003), .015); sw = (t * 19 + .15 * noise(P, 12)) % 1; d = d - .010 * (sw ** 2 - .3) * sstep(.02, .10, t) * sstep(1, .55, t); e, u = chain(P, [T_(p) for p in HS], [.066, .058, .053], .02); e = e - .008 * ((u * 7) % 1) ** 2; ed = (P - V(*HS[2])) @ nrm(HS[2] - HS[1]) + .022 * noise(P, 45) + .02 * noise(P, 18, 3) + .012; e = smax(e, ed, .004); e = smax(e, -np.maximum(np.linalg.norm(P - V(*HS[2]) - ((P - V(*HS[2])) @ nrm(HS[2] - HS[1]))[:, None] * nrm(HS[2] - HS[1]), axis=1) - .026, -ed - .05), .006)
    for x, y, z, L in SPK: c = HC + V(x, y, z); e = np.minimum(e, chain(P, [T_(c - V(0, 0, .05)), T_(c + V(x * .5, .03, L))], [.024, .003])[0])
    return np.minimum(d, e) - .0015 * noise(P, 40)
def hornc(P, N): t = sstep(.06, .46, np.linalg.norm(P - V(*(HC + V(0, .02, .15))), axis=1)); c = mixc(mixc(tl(BONED * .55, P), BONE_, t + .5 * fbm(P * V(1, 1, 1), 16, 3)), DIRT, .55 * (1 - t) + .5 * crack(P)); br = sstep(.02, .0, np.abs((P - V(*HS[2])) @ nrm(HS[2] - HS[1])) - .01) * (np.linalg.norm(P - V(*HS[2]), axis=1) < .075); return mixc(c, mixc(tl(BONE_, P), RAWD, .35 + fbm(P, 40, 2)), br * .9), n0(P)
part("Horns", horns, hornc, T_(HC + V(-.42, -.55, .02)), T_(HC + V(.65, .25, .46)), .005, 1250, lambda P: .0012 * fbm(P * V(1, 1, 1), 70, 2) - .0015 * crack(P), .50)
# ---------------------------------------------------------------- brood sac
SAC = [(0, 1.20, 1.17), (.54, .72, .52)]; SB = [(.0, 1.72, 1.36, .14), (.24, 1.56, 1.46, .11), (-.22, 1.50, 1.52, .15), (.42, 1.30, 1.26, .13), (-.44, 1.24, 1.30, .12), (.34, 1.66, 1.10, .10), (-.32, 1.70, 1.12, .13), (.05, 1.38, 1.62, .09), (.12, 1.84, 1.04, .08), (-.50, 1.00, 1.08, .09), (.50, 1.02, 1.02, .07), (-.12, 1.14, 1.66, .07), (.26, 1.18, 1.58, .08)]
SBP = [(np.array(c[:3]), (lambda n: np.array(c[:3]) + n * c[3])(nrm((np.array(c[:3]) - A_(*SAC[0])) / A_(*SAC[1]) ** 2).astype(float)), c[3]) for c in SB]
def sacv(P): Q = warp(P, .10, 3) * V(1, .42, 1); br = sstep(-.22, .12, fbm(P, 3, 2, 14)); return sstep(.10, 0, np.abs(noise(Q, 5.2, 5))) * br, sstep(.09, 0, np.abs(noise(warp(P, .05, 6) * V(1, .6, 1), 12, 9))) * sstep(-.10, .20, fbm(P, 4.5, 2, 15))
def sac0(P): d = ellipsoid(*SAC)(P); d = smin(d, chain(P, [(0, 1.72, .98), (0, 1.98, .86)], [.17, .055])[0], .15); d = smin(d, chain(P, [(0, .62, 1.12), (0, .95, 1.17)], [.20, .32])[0], .16); return d
def bands(P): return np.minimum.reduce([chain(P, [T_(A_(*SAC[0]) + A_(math.sin(a) * .54 * k, y - 1.20, math.cos(a) * .52 * k)) for y, k in ((.62, .42), (.80, .84), (1.02, .985), (1.26, 1.0), (1.48 + .10 * math.sin(a * 3), .925))], [.050, .038, .028, .018, .005], .03)[0] for a in (-2.7, -1.95, -1.25, -.62, .1, .72, 1.4, 2.1, 2.85)])
def heat(P): h = n0(P); [np.maximum(h, 1 - sstep(.10, 1.9, np.linalg.norm(P - V(*p), axis=1) / r + .34 * noise(P, 14, i)), out=h) for i, (c, p, r) in enumerate(SBP)]; return h
def sac(P): v1, v2 = sacv(P); d = smin(sac0(P), boils(P, SB) - .010 * noise(P, 13, 2), .075); d = smin(d, bands(P), .035); return d - .009 * v1 - .0035 * v2 - .010 * fbm(P, 5, 2) + .006 * np.abs(np.sin(P[:, 1] * 26 + 5 * noise(P, 3, 4))) * sstep(1.3, .8, P[:, 1])
def sacc(P, N):
    v1, v2 = sacv(P); h = heat(P); n = fbm(P, 6, 3, 3); c = mixc(tl(lin("8d6a5a"), P), lin("4a2529"), .42 + 1.5 * n); c = mixc(c, SK * .85, sstep(.04, .28, fbm(P, 4, 3, 17)) * .65); c = mixc(c, lin("571a20"), sstep(.10, .32, fbm(P, 9, 3, 61)) * .6); c = mixc(c, lin("7f7448"), sstep(.16, .40, fbm(P, 7, 3, 71)) * .5); c = mixc(c, lin("5a2420"), sstep(.0, .35, h) * .75); b = bands(P); c = mixc(c, mixc(tl(RAW * .8, P), lin("a58872"), .4 + strands(P, (0, .6, 1.17), (0, 1.8, 1.17), 5)), sstep(.022, -.004, b) * .85); c = mixc(c, lin("3e1626"), np.maximum(v1 * .92, v2 * .75) * (1 - .2 * h))
    dk = n0(P)
    for i, (cc, p, r) in enumerate(SBP):                                                                                    # something dark curled up inside the larger blisters
        if r >= .10: a = i * 1.7; t1 = nrm(np.cross(p - cc, (math.sin(a), .3, math.cos(a)))).astype(float); t2 = nrm(np.cross(p - cc, t1)).astype(float); pts = [T_(p + t1 * math.cos(q) * r * .30 + t2 * math.sin(q) * r * .30 - (p - cc) * .06) for q in np.linspace(0, 4.0, 6)]; dk = np.maximum(dk, sstep(r * .10, -r * .06, chain(P, pts, list(np.array([.20, .17, .14, .11, .08, .04]) * r))[0]))
    e = np.clip((h ** 2.2 + .08 * h) * (1 - .80 * v1) * (1 - .60 * v2) * (1 - .62 * dk) * (.8 + .7 * fbm(P, 18, 2, 6)), 0, 1) * sstep(.0, .02, b); hot = ember(np.clip(e * 1.15, 0, 1)); c = mixc(c, hot, sstep(.02, .30, e)); return mixc(c, DIRT, sstep(.85, .62, P[:, 2]) * .5), sstep(.04, .85, e) * .55
part("Sac", sac, sacc, (-.78, .40, .48), (.78, 2.1, 1.88), .011, 2620, lambda P: .0020 * fbm(P, 34, 3, 3) - .0012 * sstep(.12, 0, np.abs(noise(P, 48, 9))) + .0016 * sacv(P)[1], .46)
# ---------------------------------------------------------------- six legs: raw thigh, a doubled shin of two people's bones, a chipped spike
def leg(i, n):
    a, b, c, e = LEGS[n]; out_ = A_(np.sign(a[0]), 0, 0); u = nrm(c - b).astype(float); sd = nrm(np.cross(u, (0, 0, 1))).astype(float) * .032; ft = nrm(b - a).astype(float); m = (a + b) / 2 + A_(0, 0, .03); fw = np.cross(sd / .032, u); wr_ = [b * (1 - t) + c * t for t in (.52, .60)]
    def raw(P): d1 = chain(P, [T_(a), T_(m), T_(b)], [.128, .098, .056], .06)[0]; d2 = np.minimum.reduce([chain(P, [T_(b + sd * s), T_(b * .5 + c * .5 + sd * s * 1.75), T_(c + sd * s * .6)], r, .02)[0] for s, r in ((1, [.046, .026, .036]), (-1, [.040, .021, .031]))]); d3 = chain(P, [T_(c), T_(c * .6 + e * .4 + out_ * .015), T_(e)], [.048, .034, .003], .02)[0]; return d1, d2, d3
    def fld(P):
        d1, d2, d3 = raw(P); d1 = smin(d1, chain(P, [T_(a * .7 + b * .3 - fw * .05), T_(m - fw * .055), T_(b - fw * .02)], [.05, .055, .018], .03)[0], .02) - .009 * fibres(P, T_(a), T_(b), 7, i); d = smin(d1, d2, .022); d = smin(d, d3, .018)
        for s in (1, -1): d = smin(d, ellipsoid(T_(b + sd * s * 1.15 + ft * .01), (.056, .056, .058))(P), .020); d = smin(d, ellipsoid(T_(c + sd * s * .75), (.040, .040, .046))(P), .014)                                                 # joint heads
        d = smin(d, ellipsoid(T_(b + ft * .045 + A_(0, 0, .035)), (.050, .050, .046))(P), .012)                                                                                                                                     # knee cap
        for t, L in ((.0, .20), (.30, .11), (.58, .08)): q = b + (c - b) * t; d = smin(d, chain(P, [T_(q), T_(q + (out_ * .55 + A_(0, 0, .8)) * L)], [.032, .003])[0], .022)
        for w in wr_: d = smin(d, chain(P, [T_(w + sd * 1.9 + fw * .012), T_(w + fw * .030), T_(w - sd * 1.9), T_(w - fw * .030), T_(w + sd * 1.9 + fw * .012)], [.012] * 5, .01)[0], .010)                                              # sinew that ties the two bones together
        return d - .004 * fbm(P, 15, 3, i)
    def cl(P, N):
        d1, d2, d3 = raw(P); t = (P - V(*a)) @ V(*ft) / np.linalg.norm(b - a); k = sstep(.66, .82, t + .16 * fbm(P, 9, 3, i)); k = np.where(np.minimum(d2, d3) < d1, 1., k); c_ = mixc(rawc(P, T_(a), T_(b), i), skinc(P, .75, 4 + i), sstep(.02, .10, fbm(P * V(1, 1, 1), 7, 3, 30 + i) + .5 * (.25 - t))); c_ = mixc(c_, bonec(P, .48, 3 + i), k)
        jn = np.minimum(np.linalg.norm(P - V(*b), axis=1), np.linalg.norm(P - V(*c), axis=1)); c_ = mixc(c_, RAWD * 1.1, sstep(.15, .05, jn + .05 * noise(P, 16)) * sstep(-.2, .15, fbm(P, 12, 2, 5)) * .85); w = np.minimum.reduce([np.linalg.norm(P - V(*x), axis=1) for x in wr_]); c_ = mixc(c_, RAW * .7, sstep(.09, .06, w + .02 * noise(P, 25)) * .75); c_ = mixc(c_, DIRT, sstep(.50, .0, P[:, 2] + .1 * noise(P, 9)) * .80); return c_, n0(P)
    X = np.array([a, b, c, e]); part("Leg_" + n, fld, cl, X.min(0) - .20, X.max(0) + .20, .0078, 720, lambda P: bone_m(P) + .0018 * strands(P, T_(a), T_(b), i) * (raw(P)[0] < np.minimum(*raw(P)[1:])), .58); PARTS["Leg_" + n]["raw"] = raw; PARTS["Leg_" + n]["hi"][2] += .05
for i, n in enumerate(LEGS): leg(i, n)
def spurs(P):
    d = None
    for i, p in enumerate(SP): t = SP[min(i + 1, 12)] - SP[max(i - 1, 0)]; o = nrm(np.cross(t, (1, 0, 0))).astype(float); o = o if o[1] + o[2] > 0 else -o; L = .09 + .075 * math.sin(math.pi * i / 12); e = chain(P, [T_(p - o * .06), T_(p + o * L * .5), T_(p + o * L - A_(0, 0, .03))], [.046, .027, .003], .01)[0]; e = smin(e, chain(P, [T_(p + A_(-.075, 0, 0) - o * .01), T_(p + A_(.075, 0, 0) - o * .01)], [.022, .022])[0], .02); d = e if d is None else np.minimum(d, e)
    return d - .003 * noise(P, 35)
part("Spurs", spurs, lambda P, N: (mixc(bonec(P, .45), RAWD, sstep(.05, .3, fbm(P, 9, 2, 4)) * .6 + .5 * sstep(.03, -.01, body0(P))), n0(P)), (-.2, -.35, 1.1), (.2, 1.0, 2.6), .0065, 520, bone_m, .55)
# ---------------------------------------------------------------- shirt: right half and the short right sleeve, with seams between the panels so the plaid stays straight on each
_ra, _rb = A_(*SHO["R"]), A_(*ELB["R"]); shb = lambda P: smin(torso0(P), chain(P, [T_(_ra), T_((_ra + _rb) / 2), T_(_rb)], [.232, .212, .205], .07)[0], .08); _n = nrm((1.0, .12, -.62))
def fold(P): x, y, t = along(P, T_(_ra), T_(_rb)); return .010 * noise(P * V(1.3, 1.3, .35), 11, 3) + .006 * np.sin(np.arctan2(y, x) * 9 + t * 14 + 3 * noise(P, 5, 2)) * (P[:, 0] < -.55) + .007 * np.sin((P[:, 0] * .8 + P[:, 2]) * 34 + 4 * noise(P, 4, 5)) * sstep(1.85, 1.5, P[:, 2])
def shirtcut(P):
    x, y, t = along(P, T_(_ra), T_(_rb)); r = P @ _n - float(_n.dot(V(-.10, 0, 1.80))) + .06 * noise(P, 8, 3) + .018 * noise(P, 34, 4); lowe = 1.41 - P[:, 2] + .20 * noise(P * V(1, 1, .3), 9, 8) + .06 * noise(P * V(1, 1, .35), 26, 9) + .02 * noise(P * V(1, 1, .4), 70, 10); sl = np.where(P[:, 0] < -.62, t - .30 + .09 * noise(np.stack([x, y, t * .2], 1), 11, 5) + .02 * noise(P, 40, 6), -1.)
    ho = .055 - np.minimum(np.linalg.norm(P - V(-.27, -.44, 1.62), axis=1), np.linalg.norm(P - V(-.36, .33, 1.72), axis=1)) + .04 * noise(P, 17, 7); return smax(smax(smax(r, lowe, .006), sl, .006), np.maximum(ho, .030 - boils(P, BT) + .012 * noise(P, 30, 2)), .004)
SHIRT = lambda P: smax(np.abs(shb(P) - .020 - fold(P)) - .0065, shirtcut(P), .004)
def weave(u, v):
    """plaid: wide dark bands both ways (darker where they cross), a thin pale and a thin black line"""
    a, b = (u / .150) % 1, (v / .150) % 1; W = lambda x, c, w: sstep(w + .018, w - .018, np.abs(x - c)); return W(a, .22, .17), W(b, .22, .17), np.maximum(W(a, .66, .022), W(b, .66, .022)), np.maximum(W(a, .82, .030), W(b, .82, .030))
def plaidc(P, u, v, n): A, B, W1, W2 = weave(u, v); c = tl(lin("8a2a20"), P); c = mixc(c, lin("1c1a1f"), .55 * A); c = mixc(c, lin("1c1a1f"), .55 * B); c = mixc(c, lin("c9b48c"), .62 * W1); c = mixc(c, lin("121114"), .65 * W2); c = c * (1 + .22 * noise(np.stack([u, v * .1, n0(P)], 1).astype(F), 260, 3) + .22 * noise(np.stack([u * .1, v, n0(P)], 1).astype(F), 260, 4))[:, None]; return mixc(c, lin("6d5a4c"), sstep(-.2, .35, n) * .35)
def shirtc(P, N):
    j = .010 * noise(P, 9, 4); x, y, t = along(P, T_(_ra), T_(_rb)); hd = sstep(-.02, .02, 0 * j); yoke = P[:, 2] > 2.03 + .10 * np.abs(P[:, 1]); slv = (P[:, 0] < -.60 - .16 * (P[:, 2] - 1.9)) & ~yoke; u = np.arctan2(P[:, 0], -P[:, 1] - .02) * .46; v = P[:, 2]; u = np.where(yoke, P[:, 0], np.where(slv, np.arctan2(y, x) * .215, u)); v = np.where(yoke, P[:, 1] * .8 - P[:, 2] * .5, np.where(slv, t, v)); n = fbm(P, 7, 3, 2); c = plaidc(P, u + j, v + j, n); ys = np.abs(P[:, 2] - 2.03 - .10 * np.abs(P[:, 1])); ss_ = np.abs(P[:, 0] + .60 + .16 * (P[:, 2] - 1.9)) + yoke * 1.; c = mixc(c, lin("140e0d"), np.maximum(sstep(.009, .003, ys), sstep(.009, .003, ss_)) * .7)
    ed = shirtcut(P); c = mixc(c, lin("9a7a62"), sstep(-.016, -.003, ed) * .5); c = mixc(c, RAWD * .55, sstep(.10, .30, fbm(P, 5, 3, 31)) * .8); return mixc(c, DIRT, sstep(1.75, 1.40, P[:, 2]) * .45 + .15), n0(P)
part("Shirt", SHIRT, shirtc, (-1.05, -.75, 1.25), (.32, .55, 2.36), .0065, 2150, cloth_m, .86)
# ---------------------------------------------------------------- belt, chain, hanging cloth
BZ = lambda y: 1.115 + .33 * (y + .60); BB = lambda P: smin(ellipsoid((0, -.16, 1.40), (.50, .47, .40))(P), smin(ellipsoid((0, -.02, 1.78), (.54, .35, .33))(P), ellipsoid((0, .12, 1.12), (.40, .40, .22))(P), .12), .16); BP = lambda P: P[:, 2] - BZ(P[:, 1]) - .03 * P[:, 0]
belt = lambda P: smax(np.abs(np.minimum(BB(P), body0(P)) - .020) - .012, np.abs(BP(P)) - .046, .006)
def bk(P): f = lambda s: box(P, (.02, -.60, 1.10), (1, 0, 0), (0, 1, .32), (0, -.32, 1), s, .008); r = np.maximum(f((.20, .040, .155)), -f((.135, .2, .090))); return np.minimum(r, chain(P, [(.02, -.625, 1.10), (.105, -.63, 1.095)], [.010, .009])[0])
def beltc(P, N): m = bk(P) < .004; n = fbm(P, 14, 3); c = mixc(tl(lin("4a2f1c"), P), DIRT, .35 + n); ed = np.abs(np.abs(BP(P)) - .036); c = mixc(c, lin("a08a62"), sstep(.004, .001, ed) * (np.sin(P[:, 0] * 420) > -.2) * .6); ang = (P[:, 0] % .06) - .03; c = mixc(c, lin("0c0806"), sstep(.009, .005, np.hypot(ang, BP(P))) * (P[:, 1] < -.2) * (P[:, 0] > .1)); return np.where(m[:, None], mixc(mixc(tl(lin("8d8478"), P), RUST, .45 + 1.5 * n), RUST * .6, sstep(.1, .4, fbm(P, 30, 2, 4))), c), n0(P)
part("Belt", lambda P: np.minimum(belt(P), bk(P)), beltc, (-.62, -.80, .98), (.62, .62, 1.62), .0065, 620, lambda P: .0010 * fbm(P, 60, 2), .55, lambda P: (bk(P) < .004) * np.clip(.75 - 1.6 * np.clip(fbm(P, 14, 3) + .15, 0, 1), 0, 1))
def on(x, z, off=.03): y = np.linspace(-.9, .9, 361); Q = np.stack([np.full(361, x), y, np.full(361, z)], 1).astype(F); d = body0(Q); i = int(np.argmax(d < max(off, float(d.min()) + .004))); return A_(x, y[i], z)
rng = np.random.default_rng(9)
def links2(pts, r, wire, k=9, sides=4):
    out = []; p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = int(s[-1] / (r * 2.15)); at = lambda x: np.array([np.interp(x, s, p[:, i]) for i in range(3)])
    for i in range(n): x = (i + .5) * s[-1] / n; c = at(x); t = at(min(x + r, s[-1])) - at(max(x - r, 0)); t /= np.linalg.norm(t); a = np.cross(t, (0.2, 1, .1)); a /= np.linalg.norm(a); b = np.cross(t, a); q = (a + b) if i % 2 else (a - b); q = q / np.linalg.norm(q); an = np.linspace(0, 2 * math.pi, k); out.append((c + np.outer(np.cos(an) * r * 1.35, t) + np.outer(np.sin(an) * r * .8, q), [wire] * k, sides, 1, np.cross(t, q), 0))
    return out
CHP = bez([on(x, z, .055) for x, z in ((-.48, 2.06), (-.38, 1.95), (-.24, 1.80), (-.08, 1.66), (.08, 1.52), (.20, 1.38), (.30, 1.26), (.36, 1.17))], 60); I = links2(CHP, .046, .0125); NCH = [len(I)]
for x0, x1, dz in ((-.42, -.06, .22), (.10, .42, .17)): p0, p1 = on(x0, 1.14, .05), on(x1, 1.14, .05); I += links2(bez([p0, (p0 + p1) / 2 + A_(0, -.06, -dz), p1], 30), .040, .0105, 8, 3)
NCH.append(len(I)); HK = on(.36, 1.13, .06); I += links2(bez([HK, HK + A_(.03, -.03, -.16), HK + A_(.03, -.03, -.30)], 12), .040, .0110, 8, 3); NCH.append(len(I)); an = np.linspace(-1.3, 3.0, 13); q = HK + A_(.03, -.03, -.41); I.append((np.stack([q[0] + .068 * np.cos(an), np.full(13, q[1]), q[2] - .068 * np.sin(an) - .01], 1), np.r_[np.full(9, .020), .018, .015, .010, .003], 6, 1, (0, 1, 0), 1))
strips("Chain", I, lambda P, N: (mixc(mixc(tl(lin("6d6860"), P), RUST, .55 + 1.6 * noise(P, 26)), DIRT, sstep(.1, .5, noise(P, 60, 3)) * .6), n0(P)), lambda P: .0008 * noise(P, 90), .50, lambda P: np.clip(.6 - 1.4 * np.clip(noise(P, 26) + .1, 0, 1), 0, 1)); I = []
# torn denim: one hanging sheet with folds, slits and holes, open around the front thighs
def skp(P):
    """depth under the belt line, angle round the body (0 = front, + = its left), the point straight up at the belt"""
    zb = BZ(P[:, 1]) + .03 * P[:, 0] - .012; return zb - P[:, 2], np.arctan2(P[:, 0], -P[:, 1] - .06), np.stack([P[:, 0], P[:, 1], zb], 1).astype(F)
SLIT = ((-1.52, .20, .10), (-1.05, .06, .13), (-.62, .22, .08), (-.24, .10, .10), (.17, .24, .09), (.52, .05, .14), (.98, .17, .11), (1.45, .10, .10)); SHOLE = ((-.82, .19, .045), (-.05, .15, .030), (.33, .21, .050), (.74, .12, .034), (-.42, .12, .026), (1.22, .13, .036))
def skirtcut(P):
    dz, th, _ = skp(P); n = .045 * noise(P * V(1, 1, .35), 8, 8) + .020 * noise(P * V(1, 1, .4), 30, 9) + .009 * noise(P * V(1, 1, .3), 85, 10); a = np.stack([th * .5, dz, n0(P)], 1).astype(F)
    c = dz - .47 - .20 * noise(np.stack([th * .5, n0(P), n0(P)], 1).astype(F), 5.5, 4) - 1.6 * n
    for t, z0, w in SLIT: c = np.maximum(c, np.where(dz > z0 - .02, (dz - z0) * w * .75 - np.abs((th - t) * .5 + .25 * n), -.05))
    for t, z, rr in SHOLE: c = np.maximum(c, rr - np.hypot((th - t) * .5, (dz - z) * .8) + .35 * n)
    c = np.maximum(c, (np.abs(th) - 2.0) * .5 + .4 * n)
    for k in "LR": c = np.maximum(c, .045 - PARTS["Leg_Front_" + k]["raw"](P)[0] + .5 * n)
    return c
def skirtf(P):
    dz, th, Q = skp(P); u = np.clip(dz, 0, .7); pl = np.sin(th * 13 + 1.6 * noise(np.stack([th * .5, dz * .25, n0(P)], 1).astype(F), 4, 3)); o = .016 + .15 * u + sstep(.0, .28, u) * (.026 * pl + .010 * np.sin(th * 31 + 2 * noise(P, 4, 6))) + .010 * noise(P, 9, 12) * sstep(.02, .12, u); return smax(smax((np.abs(BB(Q) - o) - .0068) * .85, -dz - .015, .004), skirtcut(P) * .8, .004)
def denimc(P, N):
    dz, th, _ = skp(P); u = (th * .52).astype(F); w = np.stack([u, dz, n0(P)], 1).astype(F); n = fbm(P, 6, 3); c = mixc(tl(lin("44536a"), P), lin("1a212d"), .45 + 1.3 * n); c = c * (1 + .30 * noise(w * V(1, .06, 1), 230, 3) + .20 * noise(w * V(.08, 1, 1), 190, 4))[:, None]
    c = mixc(c, lin("8d9aa8"), sstep(.05, .35, fbm(w * V(1, .5, 1), 9, 3, 8)) * .28); ed = skirtcut(P); c = mixc(c, lin("a9adaa"), sstep(-.022, -.004, ed + .010 * noise(w * V(1, .1, 1), 160, 5)) * .75)                         # worn pale, white threads along every tear
    for a in (-1.18, 1.10): q = np.abs(u - a * .52); c = mixc(c, lin("141a22"), sstep(.006, .002, q) * .8); c = mixc(c, lin("a5763a"), sstep(.0035, .0015, np.abs(q - .013)) * (np.sin(dz * 520) > -.3) * .8)                                         # side seams with orange stitches
    c = mixc(c, RAWD * .55, sstep(.10, .28, fbm(P, 5, 3, 31)) * .85); return mixc(c, DIRT, .10 + sstep(.12, .42, dz) * .50), n0(P)
part("Skirt", skirtf, denimc, (-.86, -.92, .28), (.86, .62, 1.46), .0066, 2150, cloth_m, .88); I = []
for i, (x, y) in enumerate(((.118, -.02), (-.118, -.02), (.112, -.07), (-.110, -.06), (.095, -.115), (-.10, -.10))): I.append((bez([T_(HC + V(x, y, -.05)), T_(HC + V(x * .97, y + .008, -.13)), T_(HC + V(x * .96, y - .012, -.215))], 6), [.016, .007, .005, .005, .007, .015], 4, .7, (1, 0, 0), i % 3))
strips("JawStrings", I, lambda P, N: (tl(RAWD * 1.7, P) * (1 + .9 * noise(P, 40))[:, None], n0(P)), None, .35); del I
