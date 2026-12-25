# md: SK_Zombie_Colossus, final pieces (exec'd after zsdf.py and monsters_lib.py). Same design as the approved draft colossus.py.
# part() and strips() only register here: PARTS[name] = field, colour, micro relief, bounds, grid, triangles. Joints are shared with the rig.
PARTS = {}; STRIPS = {}; BONES = []; n0 = lambda P: np.zeros(len(P), F); tl = lambda c, P: np.tile(c, (len(P), 1))
def part(name, f, col, lo, hi, h, tris, micro=None, rough=.62): PARTS[name] = dict(f=f, col=col, lo=np.asarray(lo, float), hi=np.asarray(hi, float), h=h, tris=tris, micro=micro, rough=rough)
def strips(name, items, col, micro=None, rough=.7): STRIPS[name] = dict(items=items, col=col, micro=micro, rough=rough)    # item = (points, radii, sides, flatness, flat dir, uv cell)
def warp(P, a=.035, s=6): return P + a * np.stack([noise(P, s, 41), noise(P, s, 42), noise(P, s, 43)], 1) + a * .35 * np.stack([noise(P, s * 3.3, 44), noise(P, s * 3.3, 45), noise(P, s * 3.3, 46)], 1)
def skin_m(P): return .0030 * fbm(P, 34, 3, 3) - .0022 * sstep(.10, 0, np.abs(noise(P * V(1, 1, 1.9), 15, 7))) - .0012 * sstep(.12, 0, np.abs(noise(P, 42, 9)))
def crack(P): return sstep(.035, 0, np.abs(noise(warp(P), 9, 3))) * sstep(-.02, .16, fbm(P, 2.6, 2, 33))
def bone_m(P): return .0016 * fbm(P, 48, 3, 5) - .0028 * crack(P) - .0020 * sstep(.35, .6, noise(P, 70, 6))
def cloth_m(P): return .0010 * np.sin(P[:, 1] * 900) * np.sin(P[:, 2] * 900) + .004 * fbm(P, 12, 2)
def skinc(P, k=.62, s=2): n = fbm(P, 3.1, 3, s); m = fbm(P, 15, 3, s + 3); c = mixc(tl(SK, P), SKD, k + 1.3 * n + .5 * m); c = mixc(c, RAWD, sstep(.12, .45, fbm(P, 4.2, 3, s + 7)) * .7); return mixc(c, DIRT, sstep(.05, 0, np.abs(noise(warp(P, .06, 4), 5, s + 2))) * .30)      # veins
def bonec(P, k=.5, s=3): n = fbm(P, 6, 4, s); c = mixc(tl(BONE_, P), BONED, k + 1.4 * n); return mixc(c, DIRT, .60 * crack(P) + .22 * sstep(.35, .6, noise(P, 70, 6)))
# ---------------------------------------------------------------- joints
SH = {s: (s * .62, -.55, 3.05) for s in (1, -1)}; EL = {1: (1.72, -.28, 4.72), -1: (-1.62, -.42, 4.86)}; WR = {1: (1.38, -1.62, .98), -1: (-1.30, -2.0, .98)}
HP = {s: (s * .42, 1.42, 2.85) for s in (1, -1)}; KN = {1: (1.30, 2.02, 4.62), -1: (-1.38, 1.75, 4.74)}; AN = {1: (1.42, 2.62, .72), -1: (-1.52, 2.18, .72)}; LR = {1: "L", -1: "R"}
SPN = bez([(0, 1.75, 2.95), (.03, 1.2, 3.45), (.12, .55, 4.12), (.15, -.05, 4.36), (.08, -.75, 4.14), (.02, -1.25, 3.94)], 17)
BO = [(-.74, .22, 3.60, .13), (-.62, .46, 3.72, .09), (-.82, .02, 3.44, .08), (-.68, .56, 3.50, .10), (-.56, .24, 3.92, .07), (-.80, .28, 3.36, .06), (-.62, .70, 3.62, .05), (-.86, .16, 3.30, .045), (-.60, .04, 3.86, .05), (.52, .95, 3.02, .10), (.47, 1.13, 2.90, .07), (.44, .82, 2.78, .06), (.10, .55, 2.40, .11), (-.10, .72, 2.44, .08), (.02, .34, 2.42, .06)]
# ---------------------------------------------------------------- body
def body0(P):
    d = ellipsoid((.02, -.22, 3.32), (.90, 1.02, .86))(P); d = smin(d, ellipsoid((.16, .10, 3.72), (.60, .80, .68))(P), .3); d = smin(d, ellipsoid((0, .75, 3.0), (.50, .80, .52))(P), .3); d = smin(d, ellipsoid((0, 1.45, 2.92), (.46, .42, .36))(P), .25); d = smin(d, chain(P, [(0, -.85, 3.55), (0, -1.3, 3.55)], [.42, .30])[0], .3)
    for s in (1, -1): d = smin(d, chain(P, [SH[s], tuple(np.array(SH[s]) * .75 + np.array(EL[s]) * .25)], [.30, .20])[0], .18); d = smin(d, chain(P, [HP[s], tuple(np.array(HP[s]) * .75 + np.array(KN[s]) * .25)], [.26, .17])[0], .16)
    return d
def body(P):
    d = body0(P); side = sstep(.18, .45, np.abs(P[:, 0])) * sstep(-.5, -.1, P[:, 1]) * sstep(1.3, .9, P[:, 1]) * sstep(3.75, 3.35, P[:, 2]); rb = np.cos((P[:, 1] + (P[:, 2] - 3) * .35) * 2 * math.pi / .23)
    d = d - .042 * side * rb - .035 * fbm(P, 3.2, 3) - .012 * np.abs(noise(P, 17, 4)) - .024 * np.abs(np.sin(P[:, 2] * 15 + P[:, 1] * 9 + 4 * noise(P, 2.5, 8))) * (1 - side) - .016 * sstep(.06, .0, np.abs(noise(P, 4, 21))) - .05 * sstep(.09, .0, np.abs(boils(P, BO) - .02))
    return smin(d, boils(P, BO), .05)
def along(P, a, b):                                          # local frame of a limb: across, across, along (m)
    ax, f_, s_ = frame(V(*b) - V(*a), (0.13, -1, .21)); q = P - V(*a); return q @ s_, q @ f_, q @ ax
def strands(P, a, b, sd=0): x, y, t = along(P, a, b); L = np.stack([x, y, t * .10], 1); return noise(L, 42, 60 + sd) + .55 * noise(L, 95, 61 + sd)        # fine muscle strands, the same sharpness on every side of the limb
def armskin(P):
    """1 = grey skin still on, 0 = raw arm. One function for the body and both front arms, so the torn edge runs across the joint of the two meshes"""
    o = np.ones(len(P), F)
    for s in (1, -1):
        x, y, t = along(P, SH[s], EL[s]); L = np.stack([x, y, t * .22], 1); e = t - .62 - .95 * fbm(L, 5.5, 2, 70 + s) - .30 * noise(L, 17, 72) - .10 * noise(P, 26, 73); o = np.minimum(o, np.where((np.hypot(x, y) < .62) & (P[:, 0] * s > .2), sstep(.035, -.02, e), 1.))
    return o
def islands(P): return sstep(.13, .17, fbm(P * V(1, 1, .45), 4.5, 3, 23) + .05 * noise(P, 30, 24))                  # patches of grey-green skin left on the forearm and the palm
def forearmc(P, N, b, c):
    """raw forearm: the hand uses the same function, so nothing changes at the wrist"""
    w, n = fibres(P, b, c, 7, 3), fbm(P, 4, 4, 3); k_ = islands(P); q = mixc(rawc(P, b, c, 3), skinc(P, .7), k_); q = mixc(q, RAWD * .35, 4 * k_ * (1 - k_) * .8); q = mixc(q, BONE_ * .8, sstep(.90, .99, w) * sstep(.05, .25, n) * .4 * (1 - k_)); q = mixc(q, DIRT, sstep(1.9, .9, P[:, 2]) * .35)
    return mixc(q, MOSS_ * (1 + .8 * fbm(P, 30, 2, 5))[:, None], sstep(.05, .5, N[:, 2]) * sstep(.02, .14, fbm(P, 5, 3, 15) + .10 * noise(P, 28, 2) - .06) * .8)
def rawc(P, a, b, sd=0):
    w = fibres(P, a, b, 7, sd); f_ = strands(P, a, b, sd); q = mixc(tl(RAW * 1.05, P), RAWD * .75, .46 - .34 * w - 1.15 * f_ + .5 * fbm(P, 4, 3, 3)); q = mixc(q, lin('b98f78'), sstep(.30, .52, f_) * sstep(-.15, .15, fbm(P, 3, 2, 8)) * .55); return mixc(q, RAWD * .30, sstep(-.28, -.52, f_) * .8)
def bodyc(P, N):
    c = skinc(P, .72); k_ = armskin(P); m_ = k_ < .999
    for s in (1, -1):
        i = m_ & (P[:, 0] * s > 0)
        if i.any(): c[i] = mixc(rawc(P[i], SH[s], EL[s]), c[i], k_[i])
    c = mixc(c, RAWD * .35, 4 * k_ * (1 - k_) * .8); c = mixc(c, DIRT, sstep(3.0, 2.3, P[:, 2]) * .5); c = mixc(c, MOSS_ * (1 + .8 * fbm(P, 30, 2, 5))[:, None], sstep(.40, .80, N[:, 2]) * sstep(-.02, .14, fbm(P, 3, 4, 5) + .10 * noise(P, 26, 2)))
    q = boils(P, BO); c = mixc(c, RAW * .6, sstep(.13, .03, q)); g = sstep(.012, -.004, q) * sstep(.78, .25, np.clip(fbm(P, 22, 3, 3) + .45, 0, 1)); return mixc(c, AMB * V(1, .62, .4), sstep(.02, 0, q)), g * .8
part("Body", body, bodyc, (-1.35, -1.75, 2.0), (1.35, 2.0, 4.7), .015, 7000, lambda P: skin_m(P) + .004 * armskin(P))
def spine(P):
    d = None
    for i, p in enumerate(SPN):
        L = .15 + .11 * math.sin(math.pi * i / 16); q = p + (0, .06, 0); e = chain(P, [tuple(q - (0, 0, .1)), tuple(q + (0, .05, L))], [.085, .028])[0]; e = np.minimum(e, chain(P, [tuple(q + (-.13, .02, -.02)), tuple(q + (.13, .02, -.02))], [.035, .035])[0]); d = e if d is None else np.minimum(d, e)
    return d - .006 * noise(P, 30)
part("Spine", spine, lambda P, N: (mixc(bonec(P, .4), RAWD, sstep(.15, .4, fbm(P, 6, 2, 7)) * .5), n0(P)), (-.4, -1.6, 2.6), (.6, 2.1, 5.0), .012, 1500, bone_m)
# ---------------------------------------------------------------- limbs: real joints now - a hooked elbow, two forearm bones, tendons to the wrist; knee cap and a sharp shin on the legs
def limb(name, a, b, c, k, red, tris):
    a, b, c = map(np.array, (a, b, c)); u = nrm(c - b); sd = nrm(np.cross(u, (0, 1, .0))); bk = nrm(np.cross(sd, u)); bk = bk if bk[1] > 0 else -bk; at = lambda t, s=0., o=0.: tuple(map(float, b + (c - b) * t + sd * s * k + bk * o * k)); m1 = a * .55 + b * .45; up = nrm(b - a)
    if red: bones2 = [([at(0, .30), at(.3, .42), at(.7, .34), at(1, .20)], [k * .42, k * .40, k * .33, k * .34]), ([at(0, -.32, .1), at(.3, -.44, .15), at(.7, -.34, .1), at(1, -.2)], [k * .46, k * .42, k * .32, k * .33])]; belly = [([at(.05, .1, -.35), at(.22, .1, -.45), at(.45, 0, -.2)], [k * .30, k * .52, k * .20]), ([at(.06, -.2, .45), at(.24, -.1, .42), at(.5, 0, .15)], [k * .26, k * .42, k * .18])]
    else: bones2 = [([at(0, 0, -.1), at(.5, 0, -.24), at(1, 0, 0)], [k * .56, k * .36, k * .42])]; belly = [([at(.04, .1, .3), at(.20, .15, .52), at(.44, 0, .25)], [k * .34, k * .60, k * .20]), ([at(.4, 0, .25), at(.95, 0, .42)], [k * .16, k * .14])]
    j = b + up * k * .1
    def raw(P):
        d1 = chain(P, [tuple(a), tuple(m1), tuple(b)], [k * 1.12, k * 1.02, k * .60], .1)[0]; d1 = smin(d1, chain(P, [tuple(a * .8 + b * .2 - bk * k * .4), tuple(m1 - bk * k * .5), tuple(a * .15 + b * .85 - bk * k * .2)], [k * .4, k * .62, k * .22], .08)[0], .08); d2 = np.full(len(P), 1e9, F)
        for p, r in bones2: d2 = smin(d2, chain(P, p, r, .06)[0], .035)
        for p, r in belly: d2 = smin(d2, chain(P, p, r, .08)[0], .05)
        return d1, d2
    def fld(P):
        d1, d2 = raw(P); r_ = np.linalg.norm(P - V(*b), axis=1); d = smax(smin(d1, d2, .06), (.065 + .04 * sstep(.35, 1.0, r_) - .6 * sstep(.33, .23, r_) - np.abs(d1 - d2)) * .5, .015);        # upper and lower half are two separate surfaces from 0.35 m below the elbow on, so opening the arm pulls no web of skin
        w = np.where(d1 < d2, fibres(P, a, b, 7), fibres(P, b, c, 7, 3))
        for s in (.55, -.55): d = smin(d, ellipsoid(tuple(j + sd * s * k), (k * .46, k * .50, k * .46))(P), .05)                      # the two knuckles of the joint
        d = smin(d, chain(P, [tuple(j), tuple(j + (up * (1.45 if red else 1.05) + bk * (.75 if red else -.1)) * k)], [k * .50, k * .13])[0], .07)          # elbow hook / knee cap
        return d - (.012 if red else .007) * w - .010 * fbm(P, 7, 3)
    def mic(P): d1, d2 = raw(P); w = np.where(d1 < d2, fibres(P, a, b, 31, 5), fibres(P, b, c, 31, 6)); return (.0022 * np.abs(w) + .0055 * np.where(d1 < d2, strands(P, a, b), strands(P, b, c, 3)) + .0045 * np.maximum(np.where(d1 < d2, armskin(P), 0.), islands(P)) ) if red else skin_m(P) + .001 * w
    def colr(P, N):
        d1, d2 = raw(P); w = np.where(d1 < d2, fibres(P, a, b, 7), fibres(P, b, c, 7, 3)); w2 = np.where(d1 < d2, fibres(P, a, b, 31, 5), fibres(P, b, c, 31, 6)); n = fbm(P, 4, 4, 3)
        if red:
            q = np.where((d1 < d2)[:, None], rawc(P, a, b), rawc(P, b, c, 3)); k_ = np.maximum(np.where(d1 < d2, armskin(P), 0.), islands(P)); q = mixc(q, skinc(P, .7), k_); q = mixc(q, RAWD * .35, 4 * k_ * (1 - k_) * .8); q = mixc(q, BONE_ * .8, sstep(.90, .99, w) * sstep(.05, .25, n) * .4 * (1 - k_)); q = mixc(q, DIRT, sstep(1.9, .9, P[:, 2]) * .35)
            q = mixc(q, MOSS_ * (1 + .8 * fbm(P, 30, 2, 5))[:, None], sstep(.05, .5, N[:, 2]) * sstep(.02, .14, fbm(P, 5, 3, 15) + .10 * noise(P, 28, 2) - .06) * .8)
        else: q = skinc(P, .72, 4); q = mixc(q, DIRT, sstep(1.8, .4, P[:, 2]) * .6)
        jb = np.minimum(np.linalg.norm(P - (j + (up * 1.0 + bk * (.5 if red else -.1)) * k), axis=1), np.linalg.norm(P - (j + up * k * .4), axis=1)); return mixc(q, bonec(P, .35), sstep(k * .80, k * .50, jb + .04 * noise(P, 14))), n0(P)
    X = np.array([a, b, c]); part(name, fld, colr, X.min(0) - .34, X.max(0) + .34, .012, tris, mic, .66); PARTS[name]["raw"] = raw
for s in (1, -1): limb("FrontArm_" + LR[s], SH[s], EL[s], WR[s], .205, True, 2250); limb("HindLeg_" + LR[s], HP[s], KN[s], AN[s], .165, False, 1750)
# ---------------------------------------------------------------- hands and feet
DIG = {}; PALM = {}
def hand(n, wr, palm, digs_, r, red, h, tris, el=None):
    wr, palm = np.array(wr), np.array(palm); ch = []; PALM[n] = palm
    for ang, L, hz in digs_:
        a = math.radians(ang); u = np.array((math.sin(a), -math.cos(a), 0)); k0 = palm + u * .13; k1 = palm + u * (.13 + L * .32) + (0, 0, hz); k2 = palm + u * (.13 + L * .70); k2[2] = palm[2] * .55 + hz * .25; k3 = palm + u * (.13 + L * .86); k3[2] = .006; ch.append([k0, k1, k2, k3])
    DIG[n] = ch
    def f(P):
        d = chain(P, [tuple(wr), tuple(palm)], [r * (1.05 if red else .88), r * 1.25])[0]
        for c in ch:
            e = chain(P, [tuple(x) for x in c], [r * .58, r * .42, r * .33, .006], .012)[0]
            for j in (1, 2): e = smin(e, np.linalg.norm(P - V(*c[j]), axis=1) - r * (.60 if j == 1 else .48), .03)
            d = smin(d, e, .05)
        return d - .004 * fbm(P, 16, 3) - .004 * fibres(P, wr, palm, 9)
    def tt(P): return sstep(r * 1.5, r * 3.0, chain(P, [tuple(wr), tuple(palm)], [0., 0.])[0] + .02 * noise(P, 16, 3))        # flesh runs over the palm, the fingers come out of it as bare bone
    def cl(P, N):
        w = fibres(P, wr, palm, 9); w2 = fibres(P, wr, palm, 31, 6); base = forearmc(P, N, el, wr) if red else mixc(skinc(P, .75, 4), DIRT, .45); q = mixc(base, bonec(P, .30) if red else mixc(bonec(P, .9), SKD, .55), tt(P)); return mixc(q, DIRT, sstep(.16, .0, P[:, 2]) * .75), n0(P)
    A = np.array(ch).reshape(-1, 3); part(n, f, cl, np.minimum(A.min(0), wr) - .15, np.maximum(A.max(0), wr) + .15, h, tris, (lambda P: bone_m(P) * tt(P) + (1 - tt(P)) * (.0022 * np.abs(fibres(P, el, wr, 31, 6)) + .0055 * strands(P, el, wr, 3) + .0045 * islands(P))) if red else skin_m)
for s in (1, -1):
    w = np.array(WR[s]); hand("Hand_" + LR[s], WR[s], w + (-s * .03, -.13, -.36), [(-34 - s * 4, 1.05, .36), (-4 - s * 6, 1.22, .42), (28 - s * 4, 1.08, .37), (s * -112, .80, .24)], .105, True, .0085, 2350, np.array(EL[s]))
    w = np.array(AN[s]); hand("Foot_" + LR[s], AN[s], w + (s * .02, .02, -.38), [(s * 28, .72, .10), (s * -38, .62, .10), (s * 160, .55, .08)], .085, False, .0095, 1100)
# ---------------------------------------------------------------- head
H0, AXH = V(0, -1.40, 3.98), nrm((-.10, -.24, -1)); FH = nrm(V(0, -1, 0) - AXH * V(0, -1, 0).dot(AXH)); XH = np.cross(FH, AXH) * -1.0
if XH[0] < 0: XH = -XH
def HL(P): q = P - H0; return q @ XH, q @ FH, q @ AXH
def HW(x, y, t): return np.array(H0 + XH * x + FH * y + AXH * t, float)
_T = [0, .25, .55, .95, 1.25, 1.45]; _A = [.25, .40, .425, .345, .275, .22]; _B = [.20, .34, .36, .27, .19, .12]
HOLES = [(-.115, .52, .150), (.205, .37, .072), (.235, .66, .088), (.115, .885, .070), (-.085, .975, .055)]
def face_y(x, t): return float(np.interp(t, _T, _B)) * max(0, 1 - (abs(x) / float(np.interp(t, _T, _A))) ** 2.5) ** .4
def mask0(P):
    x, y, t = HL(P); a, b = curve(_T, _A, t), curve(_T, _B, t); k = (np.abs(x / a) ** 2.5 + np.abs(y / b) ** 2.5) ** .4; r = np.sqrt(x * x + y * y); d = np.where(k > 1e-3, r * (1 - 1 / np.maximum(k, 1e-3)), -np.minimum(a, b)); return smax(d, np.maximum(-t, t - 1.45), .16)
def scalp(P):                                                 # >0 inside the skin that is left on the skull; it runs over the crown and down both sides, torn along the edge
    x, y, t = HL(P); e = .17 + .05 * np.sin(x * 23 + 1) + .035 * np.sin(x * 51) + .06 * noise(P, 7, 12) - .9 * np.minimum(x + .30, 0) * 0 + 1.3 * sstep(.17, .02, y - .02 * np.sin(t * 19)) + .28 * sstep(.24, .36, np.abs(x + .02)); return e - t
def mask(P):
    x, y, t = HL(P); m0 = mask0(P); d = m0 + .02 * sstep(.045, .0, np.abs(x + .03 + .04 * np.sin(t * 6))) * sstep(.5, 1.0, t)
    cr = np.minimum(np.abs(x - .06 - .22 * (t - .1) - .03 * np.sin(t * 31)) + (t > .42) * 1., np.abs(x + .30 - .10 * t - .025 * np.sin(t * 40)) + ((t < .55) | (t > 1.1)) * 1.); d = np.maximum(d, -(np.maximum(cr - .006, -(d + .03)))) - .014 * fbm(P, 8, 3) + .010 * sstep(.25, .5, noise(P, 26, 2)) - .012 * sstep(.05, 0, np.abs(noise(warp(P, .05, 5), 4, 31)))
    d = smin(d, chain(P, [tuple(HW(-.33, .20, .36)), tuple(HW(-.13, .37, .29)), tuple(HW(.05, .37, .33))], [.03, .045, .02], .05)[0], .06)      # brow ridge over the big hole
    sk = smax(m0 - .020 - .014 * fbm(P, 9, 3, 4) - .010 * np.abs(np.sin(x * 31 + 5 * noise(P, 5, 3))), -scalp(P) * .45, .02); d = smin(d, sk, .008)
    for hx, ht, r in HOLES: q = np.hypot(x - hx, t - ht); d = smin(d, np.sqrt((q - r * 1.12) ** 2 + np.maximum(np.abs(m0), 0) ** 2) - r * .23 + (y < 0) * 9, .035)
    for hx, ht, r in HOLES: q = np.hypot(x - hx, t - ht); d = smax(d, -np.maximum(q - r * (.98 + .08 * noise(P, 20, 3)), .02 - y), .012)
    for i in range(9): tx = -.20 + i * .05; d = smin(d, chain(P, [tuple(HW(tx, .085 - tx * tx, 1.38)), tuple(HW(tx * .95, .10 - tx * tx, 1.50 + .05 * ((i * 7) % 4)))], [.026, .009])[0], .008)
    return d
def maskc(P, N):
    x, y, t = HL(P); m0 = mask0(P); c = bonec(P, .58)
    for hx, ht, r in HOLES: c = mixc(c, DIRT, sstep(r * .9, r * .2, np.abs(x - hx + .02 * np.sin(t * 22) + .02 * noise(P, 30))) * sstep(ht, ht + r, t) * sstep(ht + 6 * r, ht + r, t) * .8)
    c = mixc(c, RAWD * 1.4, sstep(.02, .10, fbm(P, 3.2, 4, 14) + .10 * (x < -.12)) * sstep(.75, 1.05, t) * .8); c = mixc(c, RAWD, sstep(1.18, 1.42, t) * .75 * (t < 1.46)); s = scalp(P) + .02 * noise(P, 40, 2); out_ = m0 > .004; c = mixc(c, RAWD, sstep(-.07, -.01, s) * .8 * (y > -.05)); c = mixc(c, skinc(P, .60, 6), sstep(-.005, .03, s) * out_); g = n0(P)
    for hx, ht, r in HOLES:
        q = np.hypot(x - hx, t - ht); c = mixc(c, RAWD, sstep(r * 1.75, r * 1.15, q) * (y > .05) * .65); ins = (q < r * 1.04) & (m0 < -.015); c = mixc(c, lin("120806"), ins * 1.); e = ins * sstep(r * .95, r * .35, q) * sstep(.10, .03, y) * .35; g = np.maximum(g, e); c = mixc(c, AMB * V(1, .6, .35), e)
    return c, g
part("Mask", mask, maskc, HW(0, 0, .7) - .95, HW(0, 0, .7) + .95, .0085, 4800, bone_m, .55)
JC = [HW(-.30, -.02, 1.02), HW(-.27, .00, 1.55), HW(-.15, .14, 1.98), HW(.05, .20, 2.06), HW(.20, .12, 1.86), HW(.27, .00, 1.42), HW(.29, -.02, 1.02)]
def jaw(P):
    d = chain(P, [tuple(p) for p in JC], [.035, .055, .062, .066, .062, .055, .035], .05)[0]
    for i in range(9): p = bez(JC, 61)[int((.8 + i * .55) * 10)]; d = smin(d, chain(P, [tuple(p), tuple(p - AXH * (.15 + .05 * ((i * 5) % 3)) + FH * .02)], [.026, .007])[0], .012)
    return d - .006 * fbm(P, 11, 2)
part("Jaw", jaw, lambda P, N: (mixc(bonec(P, .5), RAWD, sstep(.06, .16, np.abs(fbm(P, 7, 2, 2))) * .6), n0(P)), np.min(JC, 0) - .25, np.max(JC, 0) + .25, .008, 1400, bone_m, .55)
# ---------------------------------------------------------------- people in the hump, one piece and one bone each
ARMS = [((.60, .05, 3.86), (.35, .05, .30), 1), ((-.30, .85, 3.68), (-.25, .30, .30), 2), ((.50, .66, 3.55), (.42, .25, .05), 3), ((-.62, -.45, 3.82), (-.35, -.15, .22), 4)]; ARMP = []
for i_, (a, u, sd_) in enumerate(ARMS):
    a, u = np.array(a), np.array(u); e = a + u * .75; w = e + np.array((u[0] * .15, -.10, .30 if sd_ != 3 else -.32)); ARMP.append((a, e, w))
    def folk(P, a=a, u=u, e=e, w=w):
        f = chain(P, [tuple(a - u * .35), tuple(a), tuple(a * .5 + e * .5), tuple(e), tuple(e * .7 + w * .3), tuple(w)], [.080, .066, .062, .042, .048, .027], .03)[0]; up = (w - e) / np.linalg.norm(w - e); sx = np.cross(up, (0, 1, 0)); sx /= np.linalg.norm(sx); f = smin(f, chain(P, [tuple(w), tuple(w + up * .09)], [.032, .040])[0], .03)
        for i in range(5): o = (i - 2) * .021; b0 = w + up * (.10 if i else .04) + sx * o; b1 = b0 + up * .055 + sx * o * .9; b2 = b1 + up * .035 + np.array((0, -.045, 0)) + sx * o * .3; f = smin(f, chain(P, [tuple(b0), tuple(b1), tuple(b2)], [.012, .010, .007], .004)[0], .010)
        return f - .003 * fbm(P, 18, 2)
    X = np.array([a - u * .4, a, e, w, w + (0, -.1, .25 if sd_ != 3 else -.25)]); part("Reach_%d" % (i_ + 1), folk, lambda P, N: (skinc(P, .5, 5), n0(P)), X.min(0) - .16, X.max(0) + .16, .0075, 620, skin_m)
# ---------------------------------------------------------------- hanging strips (tubes with their own simple UVs; the same uv cell = shared texture space)
rng = np.random.default_rng(5); I = []
def sink(a, f=None, deep=.055):
    """moves the top of a strip into the skin, so its open-looking end is never in the air"""
    a = np.array(a, float); f = f or body
    for _ in range(25):
        d = float(f(V(*a)[None])[0])
        if d < -deep: break
        g = np.array([float(f(V(*(a + e))[None])[0] - f(V(*(a - e))[None])[0]) for e in np.eye(3) * .02]); a = a - g / max(np.linalg.norm(g), 1e-6) * min(max(d + deep, .01), .15)
    return tuple(a)
def rag2(a, d, L, w, wob, n, fd, flat, cell, sides=4): p, r, _, f_, f2 = rag(rng, a, d, L, w, wob, n, fd, flat); r = np.array(r); r[0] *= .30; r[1] *= .85; return p, r, sides, f_, f2, cell
for i in range(78): a = rng.uniform(-1, 1); a = math.copysign(abs(a) ** .55, a); t = rng.uniform(-.02, .22); x = a * .42; I.append(rag2(HW(x * .80, -.12 - .16 * (1 - a * a) + rng.uniform(-.05, .05), t), (a * .22, -.02 + .05 * abs(a), .02), rng.uniform(.7, 1.75) * (.55 + .45 * abs(a)), rng.uniform(.010, .022), .07, 7, (1, 0, 0), .5, 0, 3))
strips("Hair", I, lambda P, N: (mixc(tl(HAIR_, P), DIRT, .4 + noise(P, 9)), n0(P))); I = []
for i in range(30): a = -1 + 2 * i / 29; an = a * 2.0; x, y = .45 * math.sin(an), .10 - .10 * math.cos(an); I.append(rag2(HW(x * 1.02, -.10 - .06 * math.cos(an), .06 + .24 * abs(a)), (x * .12, .0, 0), rng.uniform(.55, 1.35) * (.45 + .6 * abs(a)), rng.uniform(.055, .12), .06, 8, (1, .4 * a, 0), .14, i % 6))
RAGC = lambda P, N: (mixc(mixc(skinc(P, .7, 6), RAWD, sstep(.0, .3, fbm(P, 4, 3, 6))), DIRT, .3), n0(P)); strips("RagsHead", I, RAGC, skin_m); I = []
for i in range(38): y = rng.uniform(-1.1, 1.4); s = rng.choice((-1, 1)); I.append(rag2(sink((s * rng.uniform(.45, .72), y, 2.98 + rng.uniform(-.1, .15) - .1 * abs(y))), (s * .05, 0, -.05), rng.uniform(.4, 1.15), rng.uniform(.055, .13), .09, 7, (0, 1, 0), .14, i % 6))
strips("RagsBelly", I, RAGC, skin_m); I = []
for i in range(10): x = rng.uniform(-.24, .24); I.append((bez([HW(x, .04, 1.32), HW(x * 1.05, .02, 1.6), HW(x * .8, .11, 1.9)], 6), [.020, .009, .006, .006, .009, .018], 4, 1, (1, 0, 0), 0))
strips("JawStrings", I, lambda P, N: (tl(RAWD * 1.6, P) * (1 + .8 * noise(P, 30))[:, None], n0(P)), None, .35); I = []
for i in range(16): y = rng.uniform(-.55, 1.25); s = 1 if i % 3 else -1; I.append(rag2(sink((s * (.70 - .24 * max(0, y - .3)), y, 3.18 + rng.uniform(-.1, .2))), (s * .20, 0, -.05), rng.uniform(.6, 1.2), rng.uniform(.09, .17), .06, 9, (0, 1, 0), .07, i))
def plaid(P, N): j = .02 * noise(P, 9); u, v = np.abs((((P[:, 1] + j) * 8) % 1) - .5), np.abs((((P[:, 2] + j) * 8) % 1) - .5); f = fbm(P, 9, 3, 2); c = mixc(tl(CLOTH, P), DIRT, .25 + .45 * (u < .16) + .45 * (v < .16) + .7 * f); c = mixc(c, tl(lin("b9a98a"), P), .4 * (np.abs(u - .33) < .03) + .4 * (np.abs(v - .33) < .03)); return np.where((P[:, 1] > .55)[:, None], mixc(mixc(tl(DENIM, P), DIRT, .25 + f), tl(SK, P), .3 * sstep(.1, .4, fbm(P, 14, 2, 4))), c), n0(P)
strips("ClothScraps", I, plaid, cloth_m, .85); a_, b_ = np.array((-.35, .62, 3.25)), np.array((.62, .98, 4.78)); up_ = nrm(b_ - a_); sx_ = nrm(np.cross(up_, (.3, 1, .2))); fw_ = np.cross(up_, sx_); c_ = b_ - up_ * .16
def signf(P): q = P - V(*c_); u, v, w_ = q @ sx_, q @ up_, q @ fw_; bend = .05 * sstep(.05, .25, u) ; d = np.maximum(poly([(-.2, -.2), (.2, -.2), (.2, .145), (.11, .2), (-.2, .2)], u, v), np.abs(w_ - bend) - .008); return np.minimum(d, chain(P, [tuple(a_), tuple(a_ * .5 + b_ * .5 + (.03, 0, -.04)), tuple(b_)], [.030] * 3, .05)[0])
def signc(P, N): q = P - V(*c_); u, v = q @ sx_, q @ up_; pl = poly([(-.2, -.2), (.2, -.2), (.2, .145), (.11, .2), (-.2, .2)], u, v) < .01; ch_ = ((np.abs(v) * .9 + u + .02) * 6.5) % 1 < .5; c = np.where((pl & (np.abs(q @ fw_) < .08))[:, None], np.where(ch_[:, None], lin("c98a1c"), lin("1a1917")), RUST); return mixc(c, RUST * .8, sstep(.0, .25, fbm(P, 11, 4, 3)) * .85), n0(P)
part("Sign", signf, signc, np.minimum(a_, b_) - .35, np.maximum(a_, b_) + .30, .0065, 240, lambda P: .002 * fbm(P, 40, 2), .7)
# ---------------------------------------------------------------- worms: straight in the rest pose, along the way out of each hole. 10 bones each, evenly spaced over WL
WL = [2.0, 1.7, 1.8, 1.7, 1.6]; WR0 = [r * k for (_, _, r), k in zip(HOLES, (.62, .70, .66, .70, .72))]; WB = [HW(hx * .88, -.17, ht) for hx, ht, r in HOLES]; WD = [nrm(HW(hx, face_y(hx, ht), ht) - WB[i]) for i, (hx, ht, r) in enumerate(HOLES)]; NW = 10; WRING = 33
def wrad(i, u): return WR0[i] * (1 - .42 * np.asarray(u) ** 1.3)                                                       # centre-line radius, u = 0..1 along the worm
# ---------------------------------------------------------------- what makes the raw arms ours: strips of skin that still hang on, cloth wrapped round, rusty wire
rn2 = np.random.default_rng(11); ASK, AWR, AWI = [], [], []
def onlimb(s, half, t, an, out=0.):
    a, b = (np.array(SH[s]), np.array(EL[s])) if half == 0 else (np.array(EL[s]), np.array(WR[s])); ax, f1, s1 = frame(V(*b) - V(*a), (0.13, -1, .21)); c = a + (b - a) * t; d = np.array(f1 * math.cos(an) + s1 * math.sin(an), float); rr = np.arange(.02, .50, .008); v = PARTS["FrontArm_" + LR[s]]["raw"]((c + rr[:, None] * d).astype(F))[half]; i = np.nonzero(v < 0)[0]; r = rr[i[-1]] if len(i) else .1; return c, d, r + out, np.array(ax, float)
def wrapped(s, half, t0, t1, turns, w, flat, sides, cell, out, npt=9, wob=.0):
    n = int(turns * npt) + 1; u = np.linspace(0, 1, n); an = u * turns * 2 * math.pi + s; Q = [onlimb(s, half, t0 + (t1 - t0) * x + wob * math.sin(a * 1.0 + 1), a, out) for x, a in zip(u, an)]; r = np.array([q[2] for q in Q]); r = np.maximum(r, np.convolve(np.pad(r, 1, mode="edge"), [.25, .5, .25], "valid")); return np.array([q[0] + q[1] * x for q, x in zip(Q, r)]), np.full(n, w) * (1 + .15 * np.sin(u * 40)), sides, flat, Q[0][3], cell
AWR += [wrapped(1, 1, .40, .50, 2.6, .062, .09, 4, 0, .006), wrapped(-1, 0, .36, .47, 2.3, .056, .09, 4, 1, .006), wrapped(-1, 1, .66, .74, 2.4, .060, .09, 4, 2, .006)]; AWI += [wrapped(-1, 1, .28, .36, 3.2, .011, 1, 3, 0, .010, 10, .012), wrapped(1, 0, .40, .47, 2.2, .011, 1, 3, 1, .010, 10, .012)]
def peel(s, half, t, an, L, w, cell, tgt, lean=.10): c, d, r, ax = onlimb(s, half, t, an); p = c + d * (r - .03); q = rag(rn2, p, d * lean, L, w, .10, 6, ax if half == 0 else np.cross(ax, d), .10); rad = np.array(q[1]); rad[0] *= .8; tgt.append((q[0], rad, 4, q[3], q[4], cell))
for k_, (s, half, t, an) in enumerate([(1, 0, .42, 2.6), (1, 0, .60, .4), (1, 0, .80, 3.4), (1, 1, .12, 5.2), (1, 1, .24, 1.4), (1, 1, .62, 3.0), (1, 1, .74, .3), (-1, 0, .36, 3.6), (-1, 0, .52, .2), (-1, 0, .84, 2.4), (-1, 1, .14, .9), (-1, 1, .22, 4.2), (-1, 1, .48, 2.0), (-1, 1, .56, 5.4)]): peel(s, half, t, an, rn2.uniform(.28, .58), rn2.uniform(.05, .09), k_ % 6, ASK)
for s, half, t, an, c_id in ((1, 1, .50, .8, 3), (-1, 0, .46, 2.9, 4), (-1, 1, .74, 5.0, 5)): peel(s, half, t, an, rn2.uniform(.40, .6), .06, c_id, AWR, .06)
strips("ArmSkin", ASK, lambda P, N: (mixc(mixc(skinc(P, .55, 6), RAWD, sstep(.05, .3, fbm(P, 7, 3, 6)) * .8), DIRT, .15), n0(P)), skin_m)
def wrapc(P, N): n = fbm(P, 7, 3, 12); c = mixc(tl(lin("7d7258"), P), DIRT, .30 + 1.1 * n + .25 * noise(P, 60, 4)); c = mixc(c, RAWD * 1.2, sstep(.08, .22, fbm(P, 4, 3, 31)) * .75); return mixc(c, MOSS_, sstep(.20, .32, fbm(P, 6, 3, 35)) * .4), n0(P)
strips("ArmWrap", AWR, wrapc, cloth_m, .88); strips("ArmWire", AWI, lambda P, N: (mixc(tl(RUST * 1.3, P), lin("2a1c14"), .35 + 1.2 * noise(P, 30, 5)), n0(P)), None, .8)
