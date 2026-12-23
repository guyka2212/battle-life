# md remake: SK_Player_Soldier parts as distance fields. Bones, bind pose and size are those of the shipped soldier.
# part = dict(f=field, paint=(P)->slot ids, lo, hi, h, bone, tris, mirror). Character front = -Y, left = +X.
SUIT, ARM_A, ARM_B, FRAME, RUBBER, VISOR, LIGHT, WEB, TRIM, GLOVE = range(10)
K, W = 1.04, 1.06
def T(x, y, z): return V(x * W, y, z) * K
HIP, KNEE, ANK = T(.1, 0, .93), T(.11, -.01, .52), T(.12, .02, .09)
SHO, ELB, WRI, HTIP = T(.17, .03, 1.45), T(.416, .03, 1.224), T(.628, 0, 1.012), T(.77, -.02, .87)
UP = V(0, 0, 1); FR = V(0, -1, 0)
# ---------------------------------------------------------------- body forms
torso = Loft((0, 0, 0), (0, 0, 1), FR, [.90, .97, 1.05, 1.14, 1.25, 1.36, 1.45, 1.51, 1.56], [.168, .180, .174, .168, .182, .190, .180, .140, .086],
             [.112, .122, .112, .104, .114, .122, .112, .092, .070], cb=[0, -.006, 0, .002, 0, -.004, -.012, -.02, -.018], n=2.3, cap=.05)
neck = Loft((0, .02, 1.48), (0, .002, 1.68), FR, [0, .1, .2], [.074, .068, .068], [.072, .068, .068])
uarm = Loft(SHO, ELB, FR, [-.03, .05, .12, .22, .30, .36], [.060, .068, .066, .059, .051, .049], [.062, .069, .067, .059, .051, .050], cap=.05)
farm = Loft(ELB, WRI, FR, [0, .04, .10, .20, .28, .325], [.045, .049, .052, .044, .034, .031], [.046, .050, .053, .045, .035, .032], cap=.03)
thigh = Loft(HIP, KNEE, FR, [-.04, .05, .15, .27, .37, .427], [.086, .097, .095, .084, .068, .063], [.100, .108, .105, .091, .073, .067], cb=[0, .004, .008, .008, .006, .004], cap=.05)
calf = Loft(KNEE, ANK, FR, [0, .06, .14, .24, .34, .45], [.062, .062, .069, .060, .048, .045], [.066, .066, .074, .065, .053, .049], cb=[.004, 0, -.012, -.012, -.004, 0], cap=.03)
def mir(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); return Q
def arm(P): return smin(uarm(P), farm(P), .02)
def leg(P): return smin(thigh(P), calf(P), .02)
def body(P):
    Q = mir(P); d = smin(torso(Q), neck(Q), .05); d = smin(d, arm(Q), .06); return smin(d, leg(Q), .035)
def folds(P):
    """cloth: a few directional folds where a joint compresses, slack drape between, calm fabric elsewhere"""
    P = Q = mir(P); w = np.zeros(len(P), F); n1 = noise(P, 13, 21); n2 = noise(P, 8, 4)
    def fold(c, ax, r, gap, amp, chev, face, wide=1.2):
        """gap = spacing, chev = how far a fold climbs round the limb, face = direction of the tight side"""
        ax, f0, s0 = frame(ax, face); q = Q - c; t = q @ ax; a = np.arctan2(q @ s0, q @ f0); ph = (t - chev * np.abs(a) ** 1.3 + .016 * n1 + .010 * np.sin(a * 2 + 5 * n2)) / gap
        k = 1 - np.abs(ph - np.round(ph)) * 2; ridge = k ** 2.2; lane = np.round(ph); var = .55 + .45 * np.sin(lane * 2.4 + 1); m = np.exp(-(t / r) ** 2) * (.18 + .82 * np.exp(-(a / wide) ** 2)); return amp * ridge * m * var
    w += fold(ELB, WRI - SHO, .055, .021, .0052, .012, V(0, -1, .2)); w += fold(SHO + (ELB - SHO) * .30, ELB - SHO, .060, .030, .0045, -.020, V(-1, 0, -.6))
    w += fold(KNEE + V(0, 0, .01), UP, .060, .024, .0058, .012, V(0, 1, 0)); w += fold(HIP + V(-.02, 0, .0), nrm((.55, 0, 1)), .060, .030, .0060, .020, V(-.4, -1, 0)); w += fold(HIP + V(0, 0, -.045), UP, .045, .034, .0050, -.022, V(-.2, 1, 0))
    w += fold(V(0, 0, 1.105), UP, .050, .034, .0036, .022, V(1, -.3, 0), 1.0); w += fold(ANK + V(0, 0, .135), UP, .040, .022, .0045, .008, V(0, -1, 0))
    return w + .0024 * noise(P * V(1, 1, .5), 12, 9)
def suit_f(P):
    d = body(P) - folds(P)
    Q = mir(P)                                                                        # seams, ribbed neck
    nz = (P[:, 2] > 1.5) & (Q[:, 0] < .08); d = np.where(nz, d - .0022 * (np.abs(np.sin((P[:, 2] + .25 * P[:, 1]) * 175)) ** .6), d)
    return np.maximum(d, P[:, 2] - 1.675)
def suit_p(P):
    s = np.full(len(P), SUIT); return s

# ---------------------------------------------------------------- torso armour
def facet(d, P, pl, k=.012):
    for n, o in pl: d = smax(d, plane(P, n, o), k)
    return d
chest_l = Loft((0, 0, 0), (0, 0, 1), FR, [1.14, 1.20, 1.29, 1.38, 1.45, 1.50, 1.55], [.170, .180, .192, .196, .190, .168, .122],
               [.110, .120, .134, .138, .128, .108, .088], cb=[0, 0, .004, .004, -.006, -.016, -.02], n=3.0, cap=.02)
def through(n, p): return n, float(nrm(n).dot(V(*p)))
CPL = [through((.22, -.97, .06), (0, -.152, 1.36)), through((.66, -.75, .04), (.132, -.121, 1.36)), through((.14, -.78, .60), (0, -.150, 1.425)), through((.10, -.92, -.38), (0, -.150, 1.300)), ((.60, .80, 0), .186), ((.80, -.60, 0), .194)]
def cbase(P):
    Q = mir(P); Q[:, 1] = np.where(Q[:, 1] < 0, Q[:, 1] * .86, Q[:, 1])
    d = chest_l(Q); Q2 = mir(P); return facet(d, Q2, CPL, .005)
def tuv(P, back=False):
    a = np.arctan2(np.abs(P[:, 0]), P[:, 1] if back else -P[:, 1]); return a * .17, P[:, 2]
CH = [(-.05, 1.232), (.045, 1.222), (.085, 1.246), (.196, 1.254), (.248, 1.282), (.254, 1.350), (.234, 1.412), (.186, 1.464), (.136, 1.518), (.066, 1.532), (.046, 1.512), (-.05, 1.504)]
PEC = [(-.05, 1.340), (.026, 1.340), (.054, 1.318), (.208, 1.318), (.236, 1.346), (.236, 1.386), (.204, 1.430), (.126, 1.486), (.066, 1.494), (.040, 1.474), (-.05, 1.474)]
RIBP = [(-.05, 1.326), (.020, 1.326), (.048, 1.304), (.206, 1.304), (.234, 1.312), (.236, 1.286), (.196, 1.264), (.086, 1.254), (.046, 1.234), (-.05, 1.234)]
STER = [(-.05, 1.352), (.012, 1.352), (.019, 1.362), (.019, 1.420), (.012, 1.432), (-.05, 1.432)]
def chest_f(P):
    b = cbase(P); u, v = tuv(P); fr = P[:, 1] - .03
    c = np.maximum(poly(CH, u, v), fr)
    f = plate(b, c, .004, .016, .004)
    f = np.minimum(f, plate(b, poly(PEC, u, v), .010, .0265, .005)); f = np.minimum(f, plate(b, poly(RIBP, u, v), .010, .021, .003))
    f = np.minimum(f, plate(b, poly(STER, u, v), .012, .0315, .003)); f = np.maximum(f, -np.maximum(np.maximum(u - .0062, np.abs(v - 1.392) - .026), .0290 - b)); f = np.minimum(f, plate(b, np.maximum(u - .0050, np.abs(v - 1.392) - .0245), .02, .0300, .001))
    f = groove(f, b, line([(.019, 1.392), (.080, 1.392), (.112, 1.420), (.112, 1.494)], u, v), .0265)
    f = groove(f, b, line([(.112, 1.420), (.250, 1.420)], u, v), .0265); f = groove(f, b, np.abs(poly(CH, u, v) + .011), .016, .0014, .0012)
    for k in range(4): f = np.maximum(f, -np.maximum(np.maximum(np.abs(v - (1.338 + k * .0085)) - .0026, np.abs(u - .178 - k * .003) - .020), .0215 - b))
    f = bolts(f, b, u, v, [(.066, 1.332), (.128, 1.402), (.060, 1.476), (.226, 1.402)], .0265); f = bolts(f, b, u, v, [(.040, 1.290), (.200, 1.284)], .021, .0036)
    return f
def chest_p(P):
    u, v = tuv(P); s = np.full(len(P), ARM_A); b = cbase(P)
    s[(poly(PEC, u, v) > .0035) & (poly(RIBP, u, v) < .002)] = ARM_B; s[(poly(STER, u, v) < .002) & (b > .0275)] = FRAME
    s[(np.abs(u) < .0054) & (np.abs(v - 1.392) < .0250) & (b > .024)] = LIGHT
    s[(poly([(.130, 1.432), (.186, 1.432), (.180, 1.442), (.130, 1.442)], u, v) < 0) & (b > .022)] = TRIM
    s[b < .0055] = FRAME; return s
BK = [(-.05, 1.205), (.075, 1.198), (.130, 1.232), (.200, 1.275), (.224, 1.332), (.212, 1.384), (.166, 1.440), (.112, 1.504), (.070, 1.520), (-.05, 1.512)]
SCAP = [(.118, 1.262), (.178, 1.292), (.202, 1.338), (.188, 1.380), (.150, 1.428), (.118, 1.466), (.100, 1.440), (.108, 1.330)]
def back_f(P):
    b = cbase(P); u, v = tuv(P, True); c = np.maximum(poly(BK, u, v), -.022 - P[:, 1])
    f = plate(b, c, .004, .015, .004); f = np.minimum(f, plate(b, poly(SCAP, u, v), .009, .025, .005))
    f = groove(f, b, line([(.10, 1.372), (.150, 1.360), (.215, 1.372)], u, v), .025); f = groove(f, b, np.abs(poly(BK, u, v) + .011), .015, .0014, .0012)
    f = bolts(f, b, u, v, [(.150, 1.300), (.182, 1.345), (.142, 1.432)], .025); return f
def back_p(P):
    u, v = tuv(P, True); s = np.full(len(P), ARM_A); s[(v < 1.262) | (cbase(P) < .0055)] = ARM_B
    s[(poly([(.168, 1.402), (.196, 1.372), (.204, 1.380), (.176, 1.412)], u, v) < 0)] = TRIM; return s
# power pack: a low, tapered shell with a lit spine channel, side radiators and a grab bar
PC = V(0, .192, 1.362)
def pack_f(P):
    Q = mir(P); x, y, z = Q[:, 0], P[:, 1] - PC[1], P[:, 2] - PC[2]
    hw = .098 - .10 * np.maximum(-z - .03, 0) - .22 * np.maximum(z - .07, 0); dep = .044 - .10 * np.maximum(np.abs(z) - .06, 0)
    d = cmax(cmax(x - hw, np.abs(z) - .128, .02), y - dep, .013); d = np.maximum(d, -.075 - y)
    lid = poly([(.020, -.098), (.062, -.104), (.080, -.060), (.080, .060), (.058, .098), (.020, .098)], x, z)
    d = np.minimum(d, cmax(cmax(d - .009, lid, .004), -.02 - y, .001))
    d = np.maximum(d, -np.maximum(np.maximum(x - .0125, np.abs(z) - .105), dep - .010 - y))             # spine channel
    d = np.minimum(d, np.maximum(cmax(x - .006, np.abs(z) - .085, .002), np.maximum(y - (dep - .004), -y)))
    for k in range(7): d = np.maximum(d, -np.maximum(np.maximum(np.abs(z - (-.054 + k * .018)) - .0045, hw - .012 - x), -.034 - y))
    d = np.maximum(d, -np.maximum(np.abs(line([(.02, .036), (.05, .020), (.08, .020)], x, z)) - .0009, dep + .0072 - y))
    d = np.maximum(d, -np.maximum(np.abs(line([(.02, -.052), (.05, -.036), (.08, -.036)], x, z)) - .0009, dep + .0072 - y))
    for bx, bz in ((.064, .068), (.064, -.076), (.030, .082), (.030, -.084)):
        r = np.hypot(x - bx, z - bz); d = np.maximum(d, -np.maximum(r - .0042, dep + .0070 - y)); d = np.minimum(d, np.maximum(np.maximum(r - .003, y - dep - .0085), -y))
    hb = np.minimum(capsule(Q, PC + V(0, .004, .152), PC + V(.040, .004, .152), .0075, .0075), capsule(Q, PC + V(.040, .004, .152), PC + V(.052, -.012, .112), .0075, .0085))
    d = smin(d, hb, .006)
    cy = cyl(Q, PC + V(.060, .006, -.134), UP, .021, .050, .005); d = np.minimum(d, cy)
    return d
def pack_p(P):
    Q = mir(P); x, y, z = Q[:, 0], P[:, 1] - PC[1], P[:, 2] - PC[2]; s = np.full(len(P), ARM_B)
    lid = poly([(.020, -.098), (.062, -.104), (.080, -.060), (.080, .060), (.058, .098), (.020, .098)], x, z)
    s[(lid < .001) & (y > .028)] = ARM_A; s[(x < .0135) & (np.abs(z) < .107)] = FRAME; s[(x < .0055) & (np.abs(z) < .083) & (y > .01)] = LIGHT
    s[(z > .131) | (z < -.129)] = FRAME; s[(x > .078) & (np.abs(z) < .062) & (y < .032)] = FRAME; return s
AB = [[(-.05, 1.196), (.045, 1.186), (.128, 1.206), (.140, 1.232), (.120, 1.240), (.045, 1.216), (-.05, 1.226)],
      [(-.05, 1.152), (.045, 1.142), (.122, 1.160), (.132, 1.192), (.112, 1.196), (.045, 1.178), (-.05, 1.188)],
      [(-.05, 1.106), (.040, 1.096), (.100, 1.112), (.116, 1.146), (.100, 1.150), (.045, 1.134), (-.05, 1.144)]]
def abase(P): return torso(P) + .0065 * sstep(1.178, 1.222, P[:, 2])                    # the top lamella tucks in under the chest plate
def abs_f(P):
    b = abase(P); u, v = tuv(P); v = 1.096 + (v - 1.096) / .82; f = np.full(len(P), 9., F)
    f = plate(b, np.maximum(poly([(-.05, 1.09), (.09, 1.09), (.13, 1.15), (.14, 1.23), (-.05, 1.24)], u, v), P[:, 1]), -.002, .0065, .002)
    for p in AB: f = np.minimum(f, plate(b, np.maximum(poly(p, u, v), P[:, 1]), .001, .0165, .0045))
    for zc in (1.206, 1.165, 1.120): f = groove(f, b, line([(-.02, zc + .004), (.045, zc - .005), (.12, zc + .012)], u, v), .0165, .0014, .0012)
    return bolts(f, b, u, v, [(.108, 1.217), (.102, 1.173), (.088, 1.127)], .0165, .0036)
def abs_p(P):
    u, v = tuv(P); v = 1.096 + (v - 1.096) / .82; s = np.full(len(P), FRAME); s[abase(P) > .0072] = ARM_B; return s
def lumbar_f(P):
    b = torso(P); u, v = tuv(P, True); f = np.full(len(P), 9., F); y = -P[:, 1]
    for z0 in (1.096, 1.146): f = np.minimum(f, plate(b, np.maximum(poly([(-.05, z0), (.05, z0 - .004), (.118, z0 + .012), (.126, z0 + .036), (.05, z0 + .040), (-.05, z0 + .044)], u, v), y), .001, .015, .004))
    f = np.minimum(f, plate(b, np.maximum(poly([(-.05, 1.088), (.022, 1.088), (.026, 1.20), (-.05, 1.20)], u, v), y), .001, .020, .004))
    for k in range(6): f = np.maximum(f, -np.maximum(np.maximum(np.abs(v - (1.102 + k * .0165)) - .0028, u - .018), .0155 - b))
    return bolts(f, b, u, v, [(.10, 1.122), (.10, 1.172)], .015, .0036)
def lumbar_p(P):
    u, v = tuv(P, True); s = np.full(len(P), ARM_B); s[u < .027] = FRAME; return s
def collar_f(P):
    b = cbase(P); n = np.maximum(smin(neck(P), torso(P), .06), neck(P) - .040); z = P[:, 2] - .22 * (P[:, 1] - .02)
    f = cmax(cmax(n - .028, 1.500 - z, .004), z - 1.584, .006); f = np.maximum(f, .013 - n); f = np.maximum(f, -np.maximum(np.abs(z - 1.552) - .0014, .0275 - n))
    a = np.abs(np.arctan2(P[:, 0], -P[:, 1] + .02)); f = np.maximum(f, -np.maximum(a * .09 - .010, .0 - (P[:, 2] - 1.4)) if False else f)
    return f
def collar_p(P):
    s = np.full(len(P), ARM_B); z = P[:, 2] - .22 * (P[:, 1] - .02); s[z > 1.5535] = RUBBER; return s
def yk(P): return np.abs(np.abs(P[:, 0]) - .092 - .12 * np.maximum(1.5 - P[:, 2], 0))
def yoke_f(P):
    """hard shoulder yoke hooked over the chest and back plates"""
    b = cbase(P); x = np.abs(P[:, 0]); e = yk(P); f = plate(b, np.maximum(np.maximum(e - .035, 1.436 - P[:, 2]), .045 - x), .0045, .0225, .0045)
    f = np.maximum(f, -np.maximum(np.abs(e - .0255) - .0008, .0212 - b)); z = P[:, 2]
    return np.minimum(f, plate(b, np.maximum(np.maximum(e - .020, np.abs(z - 1.452) - .008), .045 - x), .004, .0285, .003))
def yoke_p(P): s = np.full(len(P), ARM_B); s[(np.abs(P[:, 2] - 1.452) < .0084) & (yk(P) < .0205)] = FRAME; return s
def sstrap_f(P):
    """side webbing that ties chest and back plate together, with buckles"""
    b2 = smin(cbase(P), torso(P), .02); f = np.full(len(P), 9., F); y = P[:, 1] - .004
    for z0 in (1.262, 1.312):
        f = np.minimum(f, plate(b2, np.maximum(np.abs(P[:, 2] - z0) - .0125, np.abs(y) - .062), .001, .0085, .0012)); f = np.minimum(f, plate(b2, np.maximum(np.abs(P[:, 2] - z0) - .0165, np.abs(np.abs(y) - .012) - .0045), .002, .0135, .0015))
    return np.maximum(f, .05 - np.abs(P[:, 0]))
def sstrap_p(P): s = np.full(len(P), WEB); b2 = smin(cbase(P), torso(P), .02); s[(np.abs(np.abs(P[:, 1] - .004) - .012) < .0055) & (b2 > .0088)] = FRAME; return s
# ---------------------------------------------------------------- belt
def hipuv(P): a = np.arctan2(np.abs(P[:, 0]), -P[:, 1]); return a * .165, P[:, 2]
def pouch(P, th, z, w, h, d, tilt=.06):
    a = math.radians(th); n = V(math.sin(a), -math.cos(a), 0); o = V(n[0] * .5, n[1] * .5, z); lo, hi = 0, .5
    for _ in range(18):
        m = (lo + hi) / 2; g = torso(V(n[0] * m, n[1] * m, z)[None])[0]; lo, hi = (m, hi) if g < 0 else (lo, m)
    c = V(n[0] * lo, n[1] * lo, z); X = V(n[1], -n[0], 0) * -1; Y = nrm(n + UP * tilt); Z = np.cross(X, Y); Z = Z if Z[2] > 0 else -Z
    q = P - (c + n * (d / 2 + .008)); x, y, zz = q @ X, q @ Y, q @ Z; bul = .003 * np.clip(1 - (x / w * 2) ** 2, 0, 1) * np.clip(1 - (zz / h * 2) ** 2, 0, 1)
    f = cmax(cmax(np.abs(x) - w / 2, np.abs(zz) - h / 2, .007), np.abs(y) - d / 2 - bul, .006)
    fl = cmax(cmax(np.abs(x) - w / 2 - .002, np.abs(zz - h * .34) - h * .20, .004), np.abs(y - .001) - d / 2 - .0036 - bul, .003); f = np.minimum(f, fl)
    st = np.maximum(np.abs(x) - .007, np.maximum(np.abs(zz - h * .10) - h * .30, np.abs(y - .001) - d / 2 - .0056 - bul)); f = np.minimum(f, st)
    f = np.minimum(f, cmax(np.maximum(np.abs(x) - .010, np.abs(zz + h * .06) - .0065), np.abs(y - .001) - d / 2 - .0086 - bul, .002)); return f, (np.abs(x) < .0108) & (np.abs(zz + h * .06) < .0075) & (y > d / 2 + .004)
POU = [(47, 1.040, .058, .050, .025), (84, 1.018, .052, .080, .035), (132, 1.022, .068, .072, .038)]
def belt_f(P): b = torso(P); z = np.abs(P[:, 2] - 1.046); f = plate(b, z - .021, -.001, .0085, .002); return np.maximum(f, -np.maximum(np.abs(z - .0165) - .0006, .0075 - b))
def belt_p(P): return np.full(len(P), WEB)
def buck_f(P):
    b = torso(P); u, v = hipuv(P); f = plate(b, np.maximum(poly([(-.05, 1.022), (.030, 1.022), (.040, 1.034), (.040, 1.058), (.030, 1.070), (-.05, 1.070)], u, v), P[:, 1]), .004, .019, .004)
    return np.maximum(f, -np.maximum(np.maximum(np.abs(np.maximum(u / .024, np.abs(v - 1.046) / .013) - 1) * .013 - .0008, P[:, 1]), .0175 - b))
def buck_p(P): u, v = hipuv(P); s = np.full(len(P), FRAME); s[(u < .012) & (np.abs(v - 1.046) < .0045) & (torso(P) > .015)] = LIGHT; return s
def mkpouch(a):
    def p(P): s = np.full(len(P), WEB); s[pouch(P, *a)[1]] = FRAME; return s
    return (lambda P: pouch(P, *a)[0]), p
def groin_f(P):
    b = smin(torso(P), leg(mir(P)), .035); x, z = np.abs(P[:, 0]), P[:, 2]; o = poly([(-.05, 1.022), (.052, 1.022), (.062, .992), (.040, .930), (.020, .900), (-.05, .892)], x, z)
    f = plate(b, np.maximum(o, P[:, 1] + .02), .003, .015, .004); f = np.minimum(f, plate(b, np.maximum(poly([(-.05, .982), (.030, .990), (.026, .940), (.010, .915), (-.05, .912)], x, z), P[:, 1] + .02), .008, .021, .004))
    return bolts(f, b, x, z, [(.044, 1.000)], .015, .0036)
def groin_p(P):
    s = np.full(len(P), ARM_B); return s
def sacral_f(P):
    b = smin(torso(P), leg(mir(P)), .035); x, z = np.abs(P[:, 0]), P[:, 2]; o = poly([(-.05, 1.020), (.060, 1.020), (.072, .990), (.040, .945), (-.05, .925)], x, z)
    f = plate(b, np.maximum(o, .02 - P[:, 1]), .003, .014, .004); f = groove(f, b, line([(-.05, .985), (.03, .985), (.055, 1.01)], x, z), .014); return bolts(f, b, x, z, [(.050, .994)], .014, .0036)
# ---------------------------------------------------------------- arm (left; mirrored)
def auv(L, P, R): return L.uv(P, R, side=1.0 if L.s[0] > 0 or L.s[2] > 0 else -1.0)
PAC = V(.206, .030, 1.494)
def pbase(P):
    d = ellipsoid(PAC, (.097, .102, .102))(P)
    return facet(d, P - PAC, [((.34, 0, .94), .080), ((.90, 0, .43), .081), ((.52, -.80, .30), .082), ((.52, .80, .30), .082), ((.98, 0, -.2), .080), ((0, -1, .1), .082), ((0, 1, .1), .082)], .010)
AAX = nrm(ELB - SHO)
def paul_f(P):
    b = pbase(P); q = P - SHO; s = q @ AAX; q2 = P - PAC; hz = q2 @ nrm((.35, 0, .94)); th = np.abs(P[:, 1] - .03)
    c = np.maximum(s - (.098 - .35 * np.maximum(th - .045, 0)), -hz - .010); c = np.maximum(c, .157 - .10 * (P[:, 2] - 1.5) - P[:, 0])
    f = plate(b, c, -.004, .008, .004); c2 = c + .0135; f = np.minimum(f, plate(b, np.maximum(c2, th - .062), .000, .0165, .005))
    f = groove(f, b, np.abs(s - .040), .0165); f = groove(f, b, np.maximum(np.abs(th - .030), .040 - s), .0165, .0016, .0016)
    for sg in (-1, 1):
        for a, r in ((.064, .010),):
            pass
    f = bolts(f, b, s, P[:, 1] - .03, [(.024, -.046), (.024, .046), (.066, -.044), (.066, .044)], .0165, .0042); return f
def paul_p(P):
    b = pbase(P); s = (P - SHO) @ AAX; th = P[:, 1] - .03; o = np.full(len(P), ARM_A); o[b < .0095] = ARM_B
    o[(np.abs(th) < .028) & (np.abs(s - .070) < .0055) & (b > .013)] = TRIM; o[b < -.002] = FRAME; return o
def lam_f(P):
    u, v = auv(uarm, P, .06); u = np.where(u < -.094, u + .37699, u); b = uarm(P); f = plate(b, poly([(.042, .086), (.084, .082), (.124, .086), (.126, .116), (.112, .138), (.098, .150), (.080, .150), (.064, .132), (.048, .104)], u, v), .003, .0135, .004)
    f = groove(f, b, line([(.0, .124), (.052, .148), (.136, .148), (.188, .124)], u, v), .0135); return f
def lam_p(P): return np.full(len(P), ARM_B)
def bstrap_f(P):
    b = uarm(P); u, v = auv(uarm, P, .06); f = plate(b, np.abs(v - .205) - .0125, 0, .0062, .0012); f = np.maximum(f, -np.maximum(np.abs(np.abs(v - .205) - .009) - .0006, .0052 - b))
    return np.minimum(f, plate(b, np.maximum(np.abs(v - .205) - .017, np.abs(u - .094) - .016), .002, .0115, .003))
def bstrap_p(P):
    u, v = auv(uarm, P, .06); s = np.full(len(P), WEB); s[(np.abs(u - .094) < .0175) & (uarm(P) > .0065)] = FRAME; return s
def elbow_f(P):
    ax = nrm(WRI - SHO); q = P - (ELB + V(0, .006, 0)); b = ellipsoid(ELB + V(0, .002, 0), (.056, .058, .056))(P); s = q @ ax; w = q @ np.cross(ax, V(0, 1, 0))
    f = plate(b, np.maximum(poly([(-.030, -.028), (0, -.040), (.030, -.028), (.036, 0), (.030, .028), (0, .040), (-.030, .028), (-.036, 0)], s, w), -.010 - q[:, 1]), -.002, .009, .004)
    f = np.minimum(f, plate(b, np.maximum(poly([(-.018, -.018), (.018, -.018), (.022, 0), (.018, .018), (-.018, .018), (-.022, 0)], s, w), -q[:, 1]), 0, .0145, .004))
    return f
def estrap_f(P): s = (P - ELB) @ nrm(WRI - SHO); return plate(arm(P), np.abs(s) - .0110 - .013 * np.exp(-((P[:, 1] - ELB[1] - .05) / .035) ** 2), -.001, .0050, .001)
def web_p(P): return np.full(len(P), RUBBER)
def elbow_p(P):
    ax = nrm(WRI - SHO); b = ellipsoid(ELB + V(0, .002, 0), (.056, .058, .056))(P); s = np.full(len(P), FRAME); q = P - ELB - V(0, .006, 0); w = q @ np.cross(ax, V(0, 1, 0)); s[poly([(-.018, -.018), (.018, -.018), (.022, 0), (.018, .018), (-.018, .018), (-.022, 0)], q @ ax, w) < .0012] = ARM_B; return s
def fbase(P): b = farm(P); return b
FAP = [(-.052, .066), (.030, .046), (.140, .046), (.168, .072), (.172, .200), (.150, .262), (.040, .262), (-.030, .244), (-.058, .190)]
RID = [(.046, .058), (.078, .050), (.112, .058), (.120, .110), (.108, .235), (.090, .250), (.066, .250), (.050, .235), (.040, .110)]
def fore_f(P):
    u, v = auv(farm, P, .055); b = facet(farm(P), P, [], .01); c = poly(FAP, u, v); f = plate(b, c, .003, .0135, .004)
    f = np.minimum(f, plate(b, poly(RID, u, v), .008, .0235, .006)); f = groove(f, b, np.abs(c + .010), .0135, .0014, .0012)
    f = groove(f, b, line([(.040, .150), (.120, .150)], u, v), .0235); f = np.maximum(f, -np.maximum(cmax(np.abs(u - .079) - .0062, np.abs(v - .195) - .032, .003), .0190 - b))
    f = np.minimum(f, np.maximum(np.maximum(np.abs(u - .079) - .0040, np.abs(v - .195) - .029), np.maximum(b - .0212, .015 - b)))
    for k in range(4): f = np.maximum(f, -np.maximum(np.maximum(np.abs(v - (.084 + k * .012)) - .0030, np.abs(u - .079) - .018), .0185 - b))
    return bolts(f, b, u, v, [(.012, .070), (.145, .080), (.150, .230), (-.030, .200)], .0135, .0038)
def fore_p(P):
    u, v = auv(farm, P, .055); b = farm(P); s = np.full(len(P), ARM_A); s[(poly(RID, u, v) > .0025)] = ARM_B
    s[(np.abs(u - .079) < .0066) & (np.abs(v - .195) < .0325) & (b < .0225)] = FRAME; s[(np.abs(u - .079) < .0043) & (np.abs(v - .195) < .0293) & (b < .0218) & (b > .0196)] = LIGHT
    s[(np.abs(u - .079) < .030) & (np.abs(v - .142) < .0035) & (b > .02)] = TRIM; return s
def cuff_f(P):
    b = farm(P); u, v = auv(farm, P, .055); f = plate(b, np.abs(v - .290) - .017, -.002, .0095, .003); f = np.maximum(f, -np.maximum(np.abs(v - .290) - .0022, .0068 - b))
    return np.minimum(f, plate(b, np.maximum(np.abs(v - .290) - .013, np.abs(np.abs(u) - .172) - .012), .002, .0135, .003))
def cuff_p(P): s = np.full(len(P), RUBBER); u, v = auv(farm, P, .055); s[(np.abs(np.abs(u) - .172) < .013) & (farm(P) > .0100)] = FRAME; return s
def fstrap_f(P):
    u, v = auv(farm, P, .055); b = farm(P); f = np.full(len(P), 9., F); u2 = np.abs(np.abs(u - .055) - .1728)
    for v0, w0 in ((.205, .0145),): f = np.minimum(f, plate(b, np.abs(v - v0) - w0, 0, .0060, .001)); f = np.minimum(f, plate(b, np.maximum(np.abs(v - v0) - w0 - .003, np.abs(u2 - .012) - .006), .001, .0105, .002))
    return f
def fstrap_p(P): u, v = auv(farm, P, .055); s = np.full(len(P), WEB); s[farm(P) > .0064] = FRAME; return s

# ---------------------------------------------------------------- gloves (one bone, so the fingers are sculpted holding the gun)
def hand_frame(sx):
    d = nrm(HTIP - WRI); side = nrm(V(0, 1, 0) - d * d[1]); inw = V(-1, 0, 0) - d * (-d[0]); inw = nrm(inw - side * inw.dot(side)); return d, side, inw
HD, HS, HI = hand_frame(1)                       # along the hand, toward the little finger, palm side
def hp(a, s, i): return WRI + HD * a + HS * s + HI * i
FING = [(-.033, .092, (.044, .030, .024), .0112), (-.011, .097, (.049, .033, .025), .0116), (.011, .094, (.046, .031, .025), .0112), (.032, .086, (.036, .025, .022), .0100)]
def finger_pts(k, curl):
    s0, a0, L, r = FING[k]; p = hp(a0, s0, -.002); ang = 0; out = [p]
    for l, c in zip(L, curl): ang += math.radians(c); p = p + (HD * math.cos(ang) + HI * math.sin(ang)) * l; out.append(p)
    return out, r
CURL = {"R": [(18, 40, 28), (62, 74, 40), (66, 76, 42), (70, 78, 42)], "L": [(34, 40, 28), (38, 44, 30), (42, 46, 30), (46, 48, 30)]}
THB = {"R": [(.018, -.030, .008), (.050, -.050, .030), (.076, -.044, .052), (.090, -.030, .064)], "L": [(.018, -.030, .008), (.048, -.058, .024), (.080, -.064, .040), (.104, -.058, .050)]}
def glove(k):
    fg = [finger_pts(i, CURL[k][i]) for i in range(4)]; tb = [hp(*p) for p in THB[k]]
    def f(P):
        q = P - WRI; a, s, i = q @ HD, q @ HS, q @ HI
        w = .043 + .004 * sstep(.02, .08, a) - .010 * sstep(.05, -.01, a); th = .0185 - .004 * sstep(.05, .1, a)
        palm = smax(smax(np.abs(s) - w, np.abs(i - .001) - th, .024), np.maximum(-.004 - a, a - .100), .02)
        palm = smin(palm, ellipsoid(hp(.040, -.022, .015), (.034, .021, .018))(P), .016); palm = smin(palm, ellipsoid(hp(.045, .026, .012), (.040, .017, .015))(P), .014)
        d = smin(palm, capsule(P, hp(-.035, 0, 0), hp(.012, 0, 0), .033, .031), .02)
        for pts, r in fg:
            e = np.full(len(P), 9., F)
            for j in range(3): e = smin(e, capsule(P, pts[j], pts[j + 1], r * (1 - .06 * j), r * (.94 - .07 * j)), .003)
            for j in (1, 2): e = smax(e, -(np.abs(np.linalg.norm(P - pts[j], axis=1) - r * 1.02) - .0007), .001) if False else e
            d = smin(d, e, .0065)
        e = np.full(len(P), 9., F)
        for j, (r0, r1) in enumerate(((.0175, .0145), (.0140, .0125), (.0122, .0100))): e = smin(e, capsule(P, tb[j], tb[j + 1], r0, r1), .006)
        d = smin(d, e, .010); d = d - .0011 * fbm(P, 60, 2, 4) - .0012 * np.sin(a * 420 + 3 * noise(P, 30)) * np.exp(-((a + .005) / .022) ** 2)
        # hard parts: back plate, knuckle guard, finger plates
        bk = np.abs(i + th) ; o = poly([(.014, -.026), (.030, -.034), (.070, -.036), (.078, 0), (.070, .034), (.030, .032), (.014, .022)], a, s)
        pl = np.maximum(cmax(d - .0070, o, .003), np.maximum(.0 - d, i)); pl = np.minimum(pl, np.maximum(cmax(d - .0100, poly([(.026, -.016), (.058, -.020), (.064, 0), (.058, .018), (.026, .014)], a, s), .003), np.maximum(-d, i)))
        pl = np.maximum(pl, -np.maximum(np.abs(s - .0) - .0008, .0085 - d)); d = np.minimum(d, pl)
        for kk, (pts, r) in enumerate(fg):
            for j in range(3):
                m = (pts[j] + pts[j + 1]) / 2; ax = nrm(pts[j + 1] - pts[j]); up = nrm(np.cross(ax, HS)); up = up if up.dot(HI) < 0 or j else -up
                up = -np.cross(HS, ax) if (-np.cross(HS, ax)).dot(-HI) > 0 else np.cross(HS, ax)
                L = np.linalg.norm(pts[j + 1] - pts[j]); q2 = P - m - up * (r * .80); d = np.minimum(d, box(P, m + up * r * .86, ax, HS, up, (L * .66, r * 1.35, .0062), .0022))
            c = pts[0] - HI * r * .55; d = np.minimum(d, box(P, c - HD * .004, HD, HS, HI, (.021, .0175, .012), .004))
        d = np.minimum(d, np.maximum(plate(np.linalg.norm(q - a[:, None] * HD, axis=1) - .032, np.abs(a + .004) - .0095, 0, .0052, .0012), -9))
        return d
    def p(P):
        q = P - WRI; a, s, i = q @ HD, q @ HS, q @ HI; o = np.full(len(P), GLOVE); th = .0185
        pl = poly([(.014, -.026), (.030, -.034), (.070, -.036), (.078, 0), (.070, .034), (.030, .032), (.014, .022)], a, s); o[(pl < .001) & (i < -.0205)] = ARM_B
        for kk, (pts, r) in enumerate(fg):
            for j in range(3):
                m = (pts[j] + pts[j + 1]) / 2; ax = nrm(pts[j + 1] - pts[j]); up = -np.cross(HS, ax) if (-np.cross(HS, ax)).dot(-HI) > 0 else np.cross(HS, ax); L = np.linalg.norm(pts[j + 1] - pts[j])
                o[box(P, m + up * r * .86, ax, HS, up, (L * .66, r * 1.35, .0062), .0022) < .0008] = FRAME
            o[box(P, pts[0] - HI * r * .55 - HD * .004, HD, HS, HI, (.021, .0175, .012), .004) < .0008] = FRAME
        o[(np.abs(a + .004) < .0100) & (np.linalg.norm(q - a[:, None] * HD, axis=1) > .0335)] = WEB; return o
    return f, p
# ---------------------------------------------------------------- leg (left; mirrored)
TH = [(-.062, .146), (-.032, .129), (.004, .124), (.050, .112), (.108, .126), (.120, .205), (.096, .290), (.052, .336), (-.018, .338), (-.052, .300), (-.066, .210)]
TH2 = [(-.034, .160), (.006, .144), (.054, .134), (.088, .148), (.096, .200), (.070, .268), (.036, .300), (-.006, .296), (-.032, .250)]
def tuv2(P): return auv(thigh, P, .085)
def thigh_f(P):
    u, v = tuv2(P); b = thigh(P); c = poly(TH, u, v); f = plate(b, c, .005, .0165, .0045); f = np.minimum(f, plate(b, poly(TH2, u, v), .010, .0255, .006))
    f = groove(f, b, np.abs(c + .010), .0165, .0014, .0012); f = groove(f, b, line([(-.034, .200), (.020, .214), (.040, .190), (.096, .190)], u, v), .0255)
    for k in range(3): f = np.maximum(f, -np.maximum(np.maximum(np.abs(v - (.158 + k * .0105) + .15 * (u - .05)) - .0028, np.abs(u - .050) - .022), .0205 - b))
    return bolts(f, b, u, v, [(-.018, .230), (.076, .220), (.024, .280)], .0255); 
def thigh_p(P):
    u, v = tuv2(P); b = thigh(P); s = np.full(len(P), ARM_A); s[(poly(TH2, u, v) > .003)] = ARM_B; s[(poly([(-.02, .250), (.060, .250), (.054, .259), (-.014, .259)], u, v) < 0) & (b > .02)] = TRIM; return s
def tstrap_f(P):
    b = thigh(P); u, v = tuv2(P); f = np.full(len(P), 9., F)
    for v0, w0 in ((.128, .0085), (.250, .0190)):
        vv = v - v0 - (.030 if v0 < .2 else .010) * np.sin(u / .085); f = np.minimum(f, plate(b, np.abs(vv) - w0, 0, .0066, .0012)); f = np.maximum(f, -np.maximum(np.abs(np.abs(vv) - w0 + .0035) - .0006, .0055 - b))
        f = np.minimum(f, plate(b, np.maximum(np.abs(vv) - w0 - .005, np.abs(u - .200) - .013), .002, .0120, .003)); f = np.maximum(f, -np.maximum(np.maximum(np.abs(vv) - w0 + .003, np.abs(np.abs(u - .200) - .0055) - .0018), .0095 - b))
    return f
def tstrap_p(P):
    b = thigh(P); u, v = tuv2(P); s = np.full(len(P), WEB); s[(np.abs(u - .200) < .0145) & (b > .0070)] = FRAME; return s
def tass_f(P):
    """hip side guard hanging from the belt"""
    u, v = tuv2(P); b = smin(thigh(P), torso(P), .04); c = poly([(.094, -.030), (.176, -.030), (.186, .040), (.168, .092), (.128, .104), (.100, .076)], u, v)
    f = plate(b, c, .010, .0225, .0045); f = np.minimum(f, plate(b, poly([(.112, -.012), (.160, -.012), (.166, .036), (.152, .074), (.130, .080), (.114, .060)], u, v), .015, .0290, .005)); return bolts(f, b, u, v, [(.138, .006), (.140, .056)], .0290)
def tass_p(P):
    u, v = tuv2(P); s = np.full(len(P), ARM_B); s[poly([(.112, -.012), (.160, -.012), (.166, .036), (.152, .074), (.130, .080), (.114, .060)], u, v) < .003] = ARM_A; return s
def kbase(P): return smin(ellipsoid(KNEE + V(0, -.008, -.004), (.062, .066, .074))(P), leg(P), .02)
def knee_f(P):
    b = facet(kbase(P), P - KNEE, [((0, -1, .0), .070), ((.62, -.78, 0), .066), ((-.62, -.78, 0), .066), ((0, -.86, .5), .070), ((0, -.86, -.5), .072)], .010); x, z = P[:, 0] - KNEE[0], P[:, 2] - KNEE[2]
    f = plate(b, np.maximum(poly([(-.032, .046), (.032, .046), (.054, .020), (.054, -.030), (.032, -.078), (-.032, -.078), (-.054, -.030), (-.054, .020)], x, z), P[:, 1] + .024), .000, .0125, .004)
    f = np.minimum(f, plate(b, np.maximum(poly([(-.022, .034), (.022, .034), (.038, .010), (.030, -.046), (-.030, -.046), (-.038, .010)], x, z), P[:, 1] + .024), .004, .0215, .006))
    return groove(f, b, np.maximum(np.abs(z + .012), P[:, 1]), .0215)
def kstrap_f(P): z = P[:, 2] - KNEE[2]; return plate(leg(P), np.abs(z + .050) - .0135, 0, .0060, .001)
def knee_p(P):
    x, z = P[:, 0] - KNEE[0], P[:, 2] - KNEE[2]; s = np.full(len(P), FRAME); s[(poly([(-.022, .034), (.022, .034), (.038, .010), (.030, -.046), (-.030, -.046), (-.038, .010)], x, z) < .002)] = ARM_B; return s
def cuv(P): return auv(calf, P, .062)
SH = [(-.030, .076), (.030, .076), (.072, .108), (.088, .160), (.080, .260), (.052, .318), (.034, .334), (-.034, .334), (-.052, .318), (-.080, .260), (-.088, .160), (-.072, .108)]
SH2 = [(-.016, .092), (.016, .092), (.034, .126), (.030, .240), (.016, .312), (-.016, .312), (-.030, .240), (-.034, .126)]
def shin_f(P):
    u, v = cuv(P); b = facet(calf(P), P, [], .01); c = poly(SH, u, v); ridge = .006 * np.clip(1 - np.abs(u) / .034, 0, 1)
    f = plate(b, c, .004, .0150, .0045); f = np.minimum(f, plate(b - ridge, poly(SH2, u, v), .009, .0215, .005)); f = groove(f, b, np.abs(c + .010), .0150, .0014, .0012)
    f = groove(f, b, line([(.034, .200), (.062, .186), (.088, .186)], np.abs(u), v), .0150)
    return bolts(f, b, np.abs(u), v, [(.056, .134), (.060, .238), (.042, .296)], .0150, .0038)
def shin_p(P):
    u, v = cuv(P); s = np.full(len(P), ARM_A); s[(np.abs(u) < .040) & (poly(SH2, u, v) < .0025)] = ARM_A; s[(np.abs(poly(SH2, u, v) - .0045) < .002)] = FRAME; s[(np.abs(u) > .062) & (v > .188)] = ARM_B
    s[(np.abs(u) < .03) & (np.abs(v - .262) < .0042) & (calf(P) > .018)] = TRIM; return s
def calfp_f(P):
    u, v = calf.uv(P, .062, 1.0, math.pi); b = calf(P); c = poly([(-.026, .070), (.026, .070), (.060, .110), (.062, .190), (.036, .256), (-.036, .256), (-.062, .190), (-.060, .110)], u, v)
    f = plate(b, c, .004, .0140, .0045); f = np.minimum(f, plate(b, poly([(-.012, .092), (.012, .092), (.036, .124), (.036, .180), (.018, .232), (-.018, .232), (-.036, .180), (-.036, .124)], u, v), .008, .0200, .005))
    f = np.maximum(f, -np.maximum(np.maximum(np.abs(u) - .0045, np.abs(v - .160) - .042), .0150 - b)); return bolts(f, b, np.abs(u), v, [(.046, .126), (.046, .188)], .0140, .0036)
def calfp_p(P):
    u, v = calf.uv(P, .062, 1.0, math.pi); s = np.full(len(P), ARM_B); s[(np.abs(u) < .0055) & (np.abs(v - .16) < .044)] = FRAME; return s
# ---------------------------------------------------------------- boot
FX = float(ANK[0]) + .004
FOOT = [(-.034, .078), (-.018, .092), (.018, .092), (.034, .078), (.038, .030), (.036, -.030), (.047, -.090), (.049, -.140), (.040, -.182), (.018, -.205), (-.010, -.206), (-.034, -.186), (-.044, -.145), (-.045, -.095), (-.036, -.030), (-.037, .030)]
def spl(p, k=6):
    """closed Catmull-Rom through the outline points: a round sole and toe cap instead of straight segments"""
    p = np.array(p, float); n = len(p); o = []
    for i in range(n):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % n], p[(i + 2) % n]
        for t in np.arange(k) / k: o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return o
FOOT = spl(FOOT, 5)
def bco(P): return P[:, 0] - FX - .06 * np.maximum(-P[:, 1], 0), P[:, 1], P[:, 2]
INS = [(-.019, -.108), (.019, -.108), (.026, -.050), (.021, -.012), (-.021, -.012), (-.026, -.050)]
bshaft = Loft(ANK + V(.002, .004, -.045), ANK + V(-.004, .0, .16), FR, [0, .05, .11, .165, .20], [.042, .046, .050, .057, .060], [.052, .052, .054, .062, .066], cap=.01)
def bup(P):
    x, y, z = bco(P); fp = poly(FOOT, x, y); top = curve([-.21, -.17, -.12, -.06, -.01, .10], [.046, .066, .078, .104, .150, .170], y)
    vamp = smax(smax(fp - .001 + .16 * np.maximum(z - .045, 0), z - top - .012 * (1 - (x / .05) ** 2), .036), .016 - z, .006); return smin(vamp, bshaft(P), .03)
def boot_f(P):
    x, y, z = bco(P); cr = np.exp(-((z - .125) / .03) ** 2); d = bup(P) - .0020 * np.sin((z + .35 * y) * 240 + 3 * noise(P, 20)) * cr - .0010 * fbm(P, 45, 2, 2)
    d = np.maximum(d, -np.maximum(np.abs(np.abs(x) - .030) - .0009, np.maximum(z - .24, np.maximum(y + .05, -.0012 - d))))                                                       # stitched side seams
    top = Loft(ANK + V(.002, .004, -.045), ANK + V(-.004, .0, .16), FR, [0, .05, .11, .165, .20], [.042, .046, .050, .057, .060], [.052, .052, .054, .062, .066])(P); return np.minimum(d, plate(top, np.abs(z - .243) - .011, -.004, .0055, .005))      # padded collar
def boot_p(P): x, y, z = bco(P); s = np.full(len(P), GLOVE); s[np.abs(z - .243) < .0125] = RUBBER; return s
def sole_f(P):
    x, y, z = bco(P); fp = poly(FOOT, x, y); f = cmax(cmax(fp - .0075 + .10 * z, z - .030 - .007 * sstep(.02, .06, y), .004), -z, .003); f = np.maximum(f, .011 * np.exp(-((y + .035) / .018) ** 2) - z)
    tr = np.abs(((y + .45 * np.abs(x)) / .021) % 1 - .5) * .021 - .0032; f = np.maximum(f, -np.maximum(tr, z - .0085)); return np.maximum(f, -np.maximum(np.abs(z - .0205) - .0012, -(fp - .0055 + .10 * z) - .0005))
def sole_p(P): return np.full(len(P), RUBBER)
def bguard_f(P):
    """toe cap, heel counter and instep guard"""
    x, y, z = bco(P); d = bup(P); lo = .0005 - d
    toe = np.maximum(cmax(d - .0062, np.maximum(y + .128 + .5 * np.maximum(z - .05, 0) - .2 * np.abs(x), .033 - z), .003), lo); heel = np.maximum(cmax(d - .0060, np.maximum(.040 - y + .3 * np.maximum(z - .05, 0), np.maximum(z - .094, .040 - z)), .003), lo)
    ins = np.maximum(cmax(d - .0085, np.maximum(poly(INS, x, y), np.maximum(.06 - z, z - .120)), .003), lo); ins = np.maximum(ins, -np.maximum(np.abs(y + .062) - .0010, .0070 - d)); return np.minimum(np.minimum(toe, heel), ins)
def bguard_p(P): x, y, z = bco(P); s = np.full(len(P), FRAME); s[(poly(INS, x, y) < .0008) & (z > .058)] = ARM_B; return s
def bstr(P): x, y, z = bco(P); return np.abs(z - .165 - .2 * y) - .011, np.maximum(np.abs(z + .9 * y - .072) * .74 - .0095, .036 - z)
def bst_f(P):
    x, y, z = bco(P); d = bup(P); a, c = bstr(P); f = plate(d, c, 0, .0066, .001); return np.minimum(f, plate(d, np.maximum(c - .0025, np.maximum(np.abs(z - .068) - .010, -x)), .001, .0115, .002))
def bst_p(P): x, y, z = bco(P); s = np.full(len(P), WEB); s[(bup(P) > .0072) & (np.abs(z - .068) < .0106)] = FRAME; return s
# ---------------------------------------------------------------- helmet
HC = V(0, -.004, 1.742)
def hbase(P):
    Q = mir(P); d = ellipsoid((0, .010, 1.764), (.113, .135, .118))(Q); d = smin(d, ellipsoid((0, -.040, 1.690), (.084, .094, .078))(Q), .045); d = smin(d, ellipsoid((0, .052, 1.702), (.092, .078, .076))(Q), .04)
    return facet(d, Q - HC, [((0, 0, 1), .1300), ((0, .60, .80), .1300), ((1, 0, .10), .1010), ((.74, -.62, .28), .1115), ((.0, -.55, .83), .1235), ((.62, -.66, -.42), .1045), ((0, -.94, -.34), .1290), ((.60, .72, .30), .1150), ((.62, .10, .78), .1235)], .014)
HS3, HCC = V(.925, .945, .975), V(0, 0, 1.752)
def slim(f): return lambda P: f(HCC + (P - HCC) / HS3) * .945
def slimp(p): return lambda P: p(HCC + (P - HCC) / HS3)
def aze(P):
    q = P - HC; r = np.linalg.norm(q, axis=1); az = np.degrees(np.arctan2(np.abs(q[:, 0]), -q[:, 1])); el = np.degrees(np.arcsin(np.clip(q[:, 2] / np.maximum(r, 1e-5), -1, 1))); return az * .0021, el * .0021
def D(*p): return [(a * .0021, e * .0021) for a, e in p]
VIS = D((-20, 19), (30, 18), (58, 13), (74, 4), (70, -5), (44, -9), (30, -17), (13, -22), (-20, -22))
BROW = D((-20, 25), (30, 24), (60, 19), (78, 24), (70, 38), (40, 46), (16, 44), (12, 34), (-20, 34))
JAW = D((-20, -29), (14, -29), (32, -23), (46, -15), (72, -11), (80, -22), (70, -44), (40, -58), (-20, -60))
EC = V(.100, .014, 1.738); FA = nrm((.55, -.80, -.24)); FL = V(.047, -.110, 1.668) - FA * .018
def neckcut(P): q = P - HC; y = q[:, 1]; return -(q[:, 2] + .122 - .24 * np.maximum(y, 0) - .10 * np.maximum(-y - .05, 0))
def helm_f(P):
    b = hbase(P); a, e = aze(P); q = P - HC; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; vis = poly(VIS, a, e)
    f = np.maximum(b, -np.maximum(vis - .0005, -.016 - b)); f = np.minimum(f, plate(b, np.maximum(np.abs(vis - .0062) - .0062, y - .05), -.010, .0042, .0025))    # opening + rim
    f = np.minimum(f, plate(b, np.maximum(poly(BROW, a, e), y - .05), -.004, .0075, .004)); f = np.maximum(f, neckcut(P))
    f = np.maximum(f, -np.maximum(np.maximum(poly(JAW, a, e) - .0022, y - .062), -.006 - b)); f = np.maximum(f, -cyl(mir(P), EC, (1, 0, .10), .0362, .050, .001))         # seats for the jaw and the ear modules
    f = np.minimum(f, plate(b, np.maximum(x - .017 - .05 * np.maximum(y, 0), np.maximum(-(y + .072), -z)), -.004, .0060, .0035)); f = groove(f, b, np.maximum(np.abs(x - .054), .045 - z), 0, .0024, .0022)
    f = groove(f, b, np.maximum(np.abs(z - .010 - .15 * y), .042 - y), 0, .0022, .0020); f = np.minimum(f, plate(b, np.maximum(poly([(-.05, -.082), (.050, -.082), (.066, -.052), (.058, -.012), (-.05, -.012)], x, z), .03 - y), -.004, .0075, .004))
    for k in range(4): f = np.maximum(f, -np.maximum(np.maximum(np.abs(z + .026 + k * .0115) - .0032, x - .040), np.maximum(.03 - y, .0015 - b)))
    return bolts(f, b, a, e, D((66, 30), (24, 40)), .0075, .0036)
def helm_p(P):
    b = hbase(P); a, e = aze(P); q = P - HC; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; s = np.full(len(P), ARM_A); vis = poly(VIS, a, e)
    s[(np.abs(vis - .0062) < .0068) & (y < .055) & (b < .0046)] = FRAME; s[(vis < .0005) & (b < -.002)] = FRAME; s[(poly(JAW, a, e) < .0026) & (y < .0626)] = FRAME; s[(cyl(mir(P), EC, (1, 0, .10), .0362, .050, .001) < .0006) & (b < -.0008)] = FRAME
    s[(poly([(-.05, -.082), (.050, -.082), (.066, -.052), (.058, -.012), (-.05, -.012)], x, z) < .0015) & (y > .03)] = ARM_B
    for k in range(4): s[(np.abs(z + .026 + k * .0115) < .0036) & (x < .0405) & (y > .03) & (b < .0062)] = FRAME
    s[(x < .0055) & (z > .03) & (y > -.066) & (b > .0045)] = TRIM; s[z < -.108] = RUBBER; return s
def jaw_f(P):
    b = hbase(P); a, e = aze(P); q = P - HC; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; Q = mir(P)
    f = np.maximum(plate(b, np.maximum(poly(JAW, a, e), y - .060), -.004, .0085, .0045), neckcut(P)); f = groove(f, b, np.abs(poly(JAW, a, e) + .010), .0085, .0014, .0012)
    f = np.minimum(f, cyl(Q, FL, FA, .0205, .054, .004)); q2 = Q - FL; h = q2 @ FA; rr = np.linalg.norm(q2 - h[:, None] * FA, axis=1)
    f = np.maximum(f, -np.maximum(np.abs((rr / .0062) % 1 - .5) * .0062 - .0013, np.maximum(rr - .0155, .0245 - h)))
    for k in range(3): f = np.maximum(f, -np.maximum(np.maximum(np.abs(z + .066 + k * .0098) - .0026, x - .017), np.maximum(y + .05, .0020 - b)))
    return bolts(f, b, a, e, D((64, -26), (58, -40)), .0085, .0036)
def jaw_p(P):
    b = hbase(P); q = P - HC; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; s = np.full(len(P), ARM_B)
    for k in range(3): s[(np.abs(z + .066 + k * .0098) < .003) & (x < .0175) & (b < .0072)] = FRAME
    q2 = mir(P) - FL; h = q2 @ FA; rr = np.linalg.norm(q2 - h[:, None] * FA, axis=1); s[(rr < .0210) & (h > .006)] = FRAME; s[z < -.110] = RUBBER; return s
def ear_f(P):
    f = cyl(P, EC, (1, 0, .10), .034, .034, .005); r = np.hypot(P[:, 1] - EC[1], P[:, 2] - EC[2]); f = np.maximum(f, -np.maximum(np.abs(r - .0235) - .0030, .1125 - P[:, 0])); f = np.minimum(f, cyl(P, EC + V(.004, 0, 0), (1, 0, .10), .0165, .034, .004))
    return np.minimum(f, box(P, EC + V(-.001, .010, .044), (1, 0, .16), (0, 1, 0), (0, 0, 1), (.026, .034, .048), .006))
def ear_p(P): r = np.hypot(P[:, 1] - EC[1], P[:, 2] - EC[2]); s = np.full(len(P), FRAME); s[(np.abs(r - .0235) < .0032) & (P[:, 0] > .106) & (P[:, 0] < .1145)] = LIGHT; return s
def visor_f(P):
    q = mir(P); b = smin(ellipsoid((0, -.004, 1.742), (.104, .127, .112))(q), 9, 0); a, e = aze(P); return plate(b, np.maximum(poly(VIS, a, e) - .003, P[:, 1] - .03), -.010, .0012, .001)
def visor_p(P): return np.full(len(P), VISOR)
def crest_f(P):
    q = P - HC; y, z = q[:, 1], q[:, 2]; b = hbase(P); f = cmax(np.abs(P[:, 0]) - .0065 + .05 * np.maximum(b - .01, 0), np.maximum(poly([(-.085, .06), (-.070, .118), (.010, .148), (.080, .140), (.122, .092), (.110, .050)], y, z), .003 - b), .003)
    an = capsule(P, V(-.112, .030, 1.775), V(-.114, .052, 1.945), .0036, .0022); return np.minimum(f, an)
def crest_p(P): s = np.full(len(P), TRIM); s[P[:, 0] < -.05] = FRAME; return s
# ---------------------------------------------------------------- thigh gear (unique per side, authored on the left)
def holster_f(P):
    u, v = tuv2(P); c = V(*(HIP + (KNEE - HIP) * .47)) + V(.104, .010, 0); Z = nrm(HIP - KNEE); X = nrm(V(0, 1, 0) - Z * Z[1]); Y = np.cross(X, Z); Y = Y if Y[0] > 0 else -Y; q = P - c; x, y, z = q @ X, q @ Y, q @ Z
    f = np.maximum(cmax(poly([(-.034, .062), (.036, .062), (.036, .010), (.018, -.002), (.012, -.090), (-.026, -.090), (-.034, -.02)], x, z), np.abs(y) - .017, .005), -9)
    g = cmax(poly([(.004, .050), (.040, .050), (.062, .108), (.034, .114), (.018, .078), (-.026, .076), (-.026, .050)], x, z), np.abs(y) - .0125, .004); f = np.minimum(f, g)
    f = np.maximum(f, -np.maximum(np.abs(line([(-.034, .030), (.036, .030)], x, z)) - .0009, .0155 - y)); f = np.minimum(f, cmax(np.maximum(np.abs(x + .002) - .040, np.abs(z - .044) - .008), np.abs(y) - .0195, .002))
    f = np.minimum(f, box(P, c - Y * .020, X, Y, Z, (.060, .016, .100), .004)); return f
def holster_p(P):
    c = V(*(HIP + (KNEE - HIP) * .47)) + V(.104, .010, 0); Z = nrm(HIP - KNEE); X = nrm(V(0, 1, 0) - Z * Z[1]); q = P - c; z = q @ Z; s = np.full(len(P), FRAME); s[np.abs(z - .044) < .0088] = WEB; s[z > .064] = GLOVE; return s
def tpouch_f(P):
    c = V(*(HIP + (KNEE - HIP) * .47)) + V(.104, .004, 0); Z = nrm(HIP - KNEE); X = nrm(V(0, 1, 0) - Z * Z[1]); Y = np.cross(X, Z); Y = Y if Y[0] > 0 else -Y; q = P - c; x, y, z = q @ X, q @ Y, q @ Z; f = np.full(len(P), 9., F)
    for sx in (-1, 1):
        xx = x - sx * .021; f = np.minimum(f, cmax(cmax(np.abs(xx) - .0190, np.abs(z + .004) - .052, .006), np.abs(y) - .0165, .005)); f = np.minimum(f, cmax(cmax(np.abs(xx) - .0200, np.abs(z - .034) - .018, .004), np.abs(y) - .0195, .003)); f = np.minimum(f, np.maximum(np.abs(xx) - .006, np.maximum(np.abs(z - .012) - .026, np.abs(y) - .0215)))
        f = np.minimum(f, cmax(np.abs(xx) - .009, np.maximum(np.abs(z + .008) - .006, np.abs(y) - .0245), .002))
    return np.minimum(f, box(P, c - Y * .020, X, Y, Z, (.078, .016, .096), .004))
def tpouch_p(P):
    c = V(*(HIP + (KNEE - HIP) * .47)) + V(.104, .004, 0); Z = nrm(HIP - KNEE); X = nrm(V(0, 1, 0) - Z * Z[1]); q = P - c; x, z = q @ X, q @ Z; s = np.full(len(P), WEB); s[(np.abs(z + .008) < .0068) & (np.abs(np.abs(x) - .021) < .0098)] = FRAME; return s

GR, GL = glove("R"), glove("L")
_rl = np.load(RD + "relief.npz") if os.path.exists(RD + "relief.npz") else None
def relieved(n, f, gap=.0015):
    """plate n minus the space its neighbours sweep through in the clips (relief.py)"""
    if _rl is None or n not in _rl: return f
    g, lo = _rl[n], _rl[n + "_lo"]; mx = np.array(g.shape) - 2
    def h(P):
        q = np.clip((P - lo) / .003, 0, mx + .999); i = np.minimum(q.astype(int), mx); r = q - i; w = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): w = w + g[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c] * np.abs(1 - a - r[:, 0]) * np.abs(1 - b - r[:, 1]) * np.abs(1 - c - r[:, 2])
        return smax(f(P), (gap - w).astype(F), .003)
    return h
def bb(c, r): c, r = np.asarray(c), np.asarray(r); return c - r, c + r
AM = (SHO + ELB) / 2; FM = (ELB + WRI) / 2
PARTS = {  # name: field, paint, bounds, voxel, bones, LOD0 tris, mirrored, flip (built left, used on the right only)
    "suit": (suit_f, suit_p, (V(-.78, -.18, .03), V(.78, .17, 1.70)), .0032, None, 9500, 0, 0),
    "chest": (chest_f, chest_p, (V(-.26, -.21, 1.18), V(.26, .06, 1.56)), .0016, "Chest", 3000, 0, 0), "back": (back_f, back_p, (V(-.26, -.04, 1.17), V(.26, .20, 1.56)), .0017, "Chest", 1900, 0, 0),
    "pack": (pack_f, pack_p, (V(-.13, .10, 1.19), V(.13, .27, 1.54)), .0015, "Chest", 2400, 0, 0), "abs": (abs_f, abs_p, (V(-.18, -.16, 1.07), V(.18, .02, 1.26)), .0015, "Spine", 1200, 0, 0),
    "lumbar": (lumbar_f, lumbar_p, (V(-.18, -.02, 1.07), V(.18, .16, 1.22)), .0016, "Spine", 1000, 0, 0), "collar": (collar_f, collar_p, (V(-.12, -.12, 1.47), V(.12, .15, 1.60)), .0016, "Chest", 700, 0, 0),
    "yoke": (yoke_f, yoke_p, (V(-.23, -.17, 1.42), V(.23, .18, 1.58)), .0016, "Chest", 1100, 0, 0), "sstrap": (sstrap_f, sstrap_p, (V(-.24, -.08, 1.23), V(.24, .09, 1.34)), .0015, "Chest", 700, 0, 0),
    "belt": (belt_f, belt_p, (V(-.22, -.16, 1.01), V(.22, .16, 1.08)), .0016, "Hips", 600, 0, 0), "buckle": (buck_f, buck_p, (V(-.06, -.17, 1.01), V(.06, -.08, 1.08)), .0014, "Hips", 260, 0, 0),
    "pouch1": (*mkpouch(POU[0]), (V(.05, -.20, .96), V(.22, -.02, 1.09)), .0015, "Hips", 520, 1, 0), "pouch2": (*mkpouch(POU[1]), (V(.11, -.09, .95), V(.27, .06, 1.09)), .0015, "HipSide", 420, 1, 0), "pouch3": (*mkpouch(POU[2]), (V(.05, .01, .96), V(.23, .20, 1.09)), .0015, "Hips", 420, 1, 0),
    "groin": (groin_f, groin_p, (V(-.1, -.18, .86), V(.1, 0, 1.05)), .0016, "Hips", 420, 0, 0), "sacral": (sacral_f, groin_p, (V(-.1, 0, .90), V(.1, .18, 1.05)), .0016, "Hips", 400, 0, 0),
    "helmet": (slim(helm_f), slimp(helm_p), (V(-.15, -.18, 1.58), V(.15, .17, 1.90)), .0013, "Head", 5400, 0, 0), "jaw": (slim(jaw_f), slimp(jaw_p), (V(-.13, -.18, 1.59), V(.13, .07, 1.73)), .0012, "Head", 1500, 0, 0), "ear": (slim(ear_f), slimp(ear_p), (V(.06, -.04, 1.68), V(.15, .07, 1.83)), .0012, "Head", 480, 1, 0), "visor": (slim(visor_f), slimp(visor_p), (V(-.13, -.16, 1.66), V(.13, .05, 1.82)), .0016, "Head", 1200, 0, 0), "crest": (slim(crest_f), slimp(crest_p), (V(-.13, -.12, 1.76), V(.02, .15, 1.96)), .0014, "Head", 260, 0, 0),
    "paul": (paul_f, paul_p, (V(.12, -.10, 1.36), V(.34, .16, 1.63)), .0016, "Pauldron", 2000, 1, 0), "lam": (lam_f, lam_p, (*bb(AM, (.14, .12, .14)),), .0016, "LeftUpperArm", 300, 1, 0), "bstrap": (bstrap_f, bstrap_p, (*bb(AM + V(.03, 0, -.02), (.12, .10, .12)),), .0016, "LeftUpperArm", 360, 1, 0),
    "elbow": (elbow_f, elbow_p, (*bb(ELB, (.10, .09, .10)),), .0016, "LeftLowerArm", 420, 1, 0), "estrap": (estrap_f, web_p, (*bb(ELB, (.10, .09, .10)),), .0016, None, 380, 1, 0), "fore": (fore_f, fore_p, (*bb(FM, (.18, .10, .18)),), .0015, "LeftLowerArm", 1300, 1, 0), "cuff": (cuff_f, cuff_p, (*bb(FM + V(.02, 0, -.02), (.16, .08, .16)),), .0016, None, 460, 1, 0), "fstrap": (fstrap_f, fstrap_p, (*bb(FM, (.16, .08, .16)),), .0016, "LeftLowerArm", 420, 1, 0),
    "gloveL": (GL[0], GL[1], (*bb(WRI + HD * .075 + HI * .03, (.135, .10, .135)),), .0013, "LeftHand", 2700, 0, 0), "gloveR": (GR[0], GR[1], (*bb(WRI + HD * .075 + HI * .03, (.135, .10, .135)),), .0013, "LeftHand", 2700, 0, 1),
    "thigh": (thigh_f, thigh_p, (V(0, -.16, .58), V(.25, .13, .95)), .0016, "LeftUpperLeg", 1350, 1, 0), "tstrap": (tstrap_f, tstrap_p, (V(0, -.14, .64), V(.25, .14, .87)), .0017, "LeftUpperLeg", 700, 1, 0), "tass": (tass_f, tass_p, (V(.08, -.12, .84), V(.28, .14, 1.03)), .0016, "HipGuard", 520, 1, 0),
    "knee": (knee_f, knee_p, (*bb(KNEE, (.10, .11, .11)),), .0016, "LeftLowerLeg", 1050, 1, 0), "kstrap": (kstrap_f, web_p, (*bb(KNEE, (.10, .11, .11)),), .0016, None, 380, 1, 0), "shin": (shin_f, shin_p, (V(.02, -.14, .17), V(.23, .06, .50)), .0016, "LeftLowerLeg", 1000, 1, 0), "calf": (calfp_f, calfp_p, (V(.02, -.10, .21), V(.23, .14, .50)), .0016, "LeftLowerLeg", 700, 1, 0),
    "boot": (boot_f, boot_p, (V(.05, -.23, -.01), V(.22, .12, .28)), .0016, None, 1900, 1, 0), "sole": (sole_f, sole_p, (V(.05, -.23, -.01), V(.22, .12, .05)), .0016, None, 620, 1, 0), "bguard": (bguard_f, bguard_p, (V(.05, -.23, .02), V(.22, .12, .14)), .0015, "Toe", 1500, 1, 0), "bstrap2": (bst_f, bst_p, (V(.05, -.16, .02), V(.22, .12, .21)), .0016, None, 460, 1, 0), "holster": (holster_f, holster_p, (V(.14, -.08, .66), V(.28, .12, .91)), .0015, "LeftUpperLeg", 700, 0, 1), "tpouch": (tpouch_f, tpouch_p, (V(.14, -.08, .66), V(.28, .10, .88)), .0015, "LeftUpperLeg", 800, 0, 0),
}
PARTS_RAW = dict(PARTS); PARTS.update({n: (relieved(n, PARTS[n][0]),) + PARTS[n][1:] for n in ("lam", "paul", "thigh", "abs")})
