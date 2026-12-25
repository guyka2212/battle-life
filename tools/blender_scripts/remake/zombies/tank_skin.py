# md remake: Tank (a hulking firefighter), everything that is flesh, bone or nail, as distance fields in the shipped rest pose.
# Front = -Y, character's left = +X. Bones, sizes and pose are the shipped ones. Needs zsdf.py loaded before it.
# slots with a new meaning here: TEE fire hose, IRIS lamp lens, HAIR glass, MOSS helmet shell, SOCK cylinder paint, CORD webbing and rubber hose
(SKIN, FLESH, BONE, TOOTH, GUM, EYE, IRIS, HAIR, NAIL, TEE, JACKET, PANTS, LEATHER, METAL, SOLE, SOCK, MOSS, PUS, LINING, CORD) = range(20)
UP, FR = V(0, 0, 1), V(0, -1, 0)
JNT = {"Hips": V(0, 0, 1.1966), "Spine": V(0, 0, 1.3684), "Chest": V(0, -.0185, 1.5875), "Neck": V(0, -.1077, 1.8156), "Head": V(0, -.1669, 1.9441),
       "LSho": V(.308, -.1323, 1.7915), "LElb": V(.583, -.0988, 1.3984), "LWri": V(.7963, -.2116, 1.0379), "RSho": V(-.308, -.1323, 1.7915), "RElb": V(-.6059, -.1227, 1.4141), "RWri": V(-.8402, -.2308, 1.0654),
       "LHip": V(.183, 0, 1.16), "LKne": V(.1927, -.0832, .6917), "LAnk": V(.2204, .0057, .1738), "RHip": V(-.183, 0, 1.16), "RKne": V(-.1927, -.0832, .6917), "RAnk": V(-.2204, .0057, .1738)}
# ---------------------------------------------------------------- the spine leans in the rest pose: unbend it, so the torso is sculpted upright; height along the spine = world height at the hips
def _spine():
    c = np.array([(0, .70), (0, .95), (0, 1.1966), (0, 1.3684), (-.0185, 1.5875), (-.0943, 1.7829), (-.1200, 1.845), (-.1669, 1.9441), (-.2045, 2.0805), (-.235, 2.20), (-.26, 2.30)], float); out = []
    for i in range(1, len(c) - 2):
        a, b, d, e = c[i - 1:i + 3]
        for t in np.linspace(0, 1, 40, endpoint=False): out.append(.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3))
    p = np.array(out)
    for _ in range(60): p[1:-1] = .25 * p[:-2] + .5 * p[1:-1] + .25 * p[2:]
    return p
_SP = _spine(); _SS = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_SP, axis=0), axis=1))]); _SS += 1.1966 - np.interp(1.1966, _SP[:, 1], _SS)
_G0, _GH, _GN = np.array([-.85, .60]), .006, (270, 310)
def _lut():
    Y, Z = np.meshgrid(_G0[0] + np.arange(_GN[0]) * _GH, _G0[1] + np.arange(_GN[1]) * _GH, indexing='ij'); q = np.stack([Y, Z], -1).reshape(-1, 2); a, b = _SP[:-1], _SP[1:]; e = b - a; L2 = (e * e).sum(1); s = np.zeros(len(q)); o = np.zeros(len(q))
    for k in np.array_split(np.arange(len(q)), 60):
        w = q[k, None] - a[None]; t = (w * e[None]).sum(2) / L2; t[:, 1:-1] = np.clip(t[:, 1:-1], 0, 1); t[:, 0] = np.minimum(t[:, 0], 1); t[:, -1] = np.maximum(t[:, -1], 0); d = w - t[..., None] * e[None]; D = (d * d).sum(2); i = D.argmin(1); r = np.arange(len(k)); s[k] = _SS[i] + t[r, i] * np.sqrt(L2[i]); n = np.stack([e[i, 1], -e[i, 0]], 1) / np.sqrt(L2[i])[:, None]; o[k] = (d[r, i] * n).sum(1)
    return np.stack([o, s], -1).reshape(*_GN, 2).astype(F)
_LUT = _lut()
def canon(P):
    """world -> upright torso space (x, depth with front negative, height along the spine)"""
    u = np.clip((P[:, 1] - _G0[0]) / _GH, 0, _GN[0] - 1.01); v = (P[:, 2] - _G0[1]) / _GH; i = np.floor(u).astype(int); j = np.clip(np.floor(v).astype(int), 0, _GN[1] - 2); a = (u - i)[:, None].astype(F); b = (v - j)[:, None].astype(F)
    r = (_LUT[i, j] * (1 - a) + _LUT[i + 1, j] * a) * (1 - b) + (_LUT[i, j + 1] * (1 - a) + _LUT[i + 1, j + 1] * a) * b; return np.stack([P[:, 0], r[:, 0], r[:, 1]], 1).astype(F)
def uncanon(q):
    q = np.atleast_2d(np.asarray(q, float)); s = q[:, 2]; y = np.interp(s, _SS, _SP[:, 0]); z = np.interp(s, _SS, _SP[:, 1]); y1 = np.interp(s + .004, _SS, _SP[:, 0]); z1 = np.interp(s + .004, _SS, _SP[:, 1]); t = np.stack([y1 - y, z1 - z], 1); t /= np.linalg.norm(t, axis=1, keepdims=True)
    return np.stack([q[:, 0], y + t[:, 1] * q[:, 1], z - t[:, 0] * q[:, 1]], 1).astype(F)
def ab(x): return np.stack([np.abs(x[:, 0]), x[:, 1], x[:, 2]], 1)
def chain(P, pts, rs, k=.004):
    d = np.full(len(P), 9., F)
    for a, b, r0, r1 in zip(pts[:-1], pts[1:], rs[:-1], rs[1:]): d = smin(d, capsule(P, a, b, r0, r1), k)
    return d
# ---------------------------------------------------------------- torso (canonical space): a wedge, widest across the shoulders, with a hump of muscle behind the neck
trunk = Loft((0, 0, 0), (0, 0, 1), FR, [1.00, 1.08, 1.16, 1.24, 1.32, 1.40, 1.48, 1.58, 1.68, 1.77, 1.85, 1.93], [.170, .216, .240, .240, .236, .240, .256, .280, .296, .285, .225, .120], [.145, .180, .194, .190, .184, .184, .194, .210, .218, .205, .165, .100],
             cb=[0, 0, .004, .012, .014, .014, .012, .004, -.008, -.024, -.036, -.030], n=2.35, cap=.08)
def sang(q): return np.arctan2(q[:, 0], -q[:, 1])                                        # 0 = front, + = character's left
def trunk0(q):
    a = ab(q); z = q[:, 2]; d = trunk(q)
    d = smin(d, capsule(a, V(.085, .080, 1.120), V(.110, .070, 1.060), .105, .095), .07)                                         # buttocks
    d = smin(d, ellipsoid((.125, -.150, 1.660), (.130, .075, .098))(a), .035); d = d + .012 * np.exp(-(q[:, 0] / .018) ** 2) * sstep(-.08, -.16, q[:, 1]) * sstep(1.50, 1.58, z) * sstep(1.80, 1.74, z)          # slabs of chest muscle
    for k, (x, s, r) in enumerate(((.058, 1.500, .046), (.055, 1.418, .043), (.050, 1.338, .042))): d = smin(d, ellipsoid((x, -.176 + .004 * k, s), (.056, .036, r))(a), .022)                                     # belly muscles
    d = smin(d, capsule(a, V(.030, -.150, 1.800), V(.265, -.075, 1.825), .022, .026), .040)                                      # collarbones
    d = smin(d, chain(a, [V(.050, .055, 1.960), V(.150, .060, 1.930), V(.285, .010, 1.850)], [.085, .100, .085], .03), .080)      # trapezius up to the ears
    d = smin(d, ellipsoid((-.030, .130, 1.830), (.235, .125, .165))(q), .070)                                                    # the hump
    d = smin(d, chain(a, [V(.250, .030, 1.700), V(.235, .060, 1.560), V(.180, .070, 1.420)], [.080, .070, .045], .03), .060)      # back muscle
    sp = np.exp(-(q[:, 0] / .020) ** 2) * sstep(.05, .11, q[:, 1]); d = d + .016 * sp * sstep(1.72, 1.62, z) - .007 * np.exp(-(q[:, 0] / .010) ** 2) * sstep(.05, .11, q[:, 1]) * np.abs(np.sin(z * 74)) * sstep(1.70, 1.60, z)
    return d
HW = (-.055, 1.840)                                                                       # the hump has burst: centre (x, height)
def hwound(P, q):
    r = np.sqrt(((q[:, 0] - HW[0]) / .105) ** 2 + ((q[:, 2] - HW[1] - .25 * (q[:, 0] - HW[0])) / .088) ** 2); return np.where(q[:, 1] > .02, (r - 1) * .085 + .016 * noise(P, 17, 3) + .008 * noise(P, 48, 5), .09)
def bwound(P, q):
    """burnt-off skin on the left side of the belly"""
    r = np.sqrt(((sang(q) - .55) * .19 / .075) ** 2 + ((q[:, 2] - 1.455) / .070) ** 2); return (r - 1) * .058 + .012 * noise(P, 22, 9) + .006 * noise(P, 60, 2)
def torso_skin(P, q=None): q = canon(P) if q is None else q; return trunk0(q)
# ---------------------------------------------------------------- head and neck
HK = 1.17; HO = V(0, -.232, 2.000)                                                          # head size against a normal one; origin = eye level
def _R():
    p, y, r = math.radians(8), math.radians(5), math.radians(-5); cx, sx, cy, sy, cz, sz = math.cos(p), math.sin(p), math.cos(r), math.sin(r), math.cos(y), math.sin(y)
    return (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])).astype(F)
HR = _R()
def hd(P): return ((P - HO) @ HR) / HK
def hw(*a): return HO + HR @ (V(*a) * HK)
def neck_f(P):
    a, b = uncanon((0, .010, 1.84))[0], hw(0, .030, -.050); d = capsule(P, a, b, .112, .090)
    for s in (-1, 1): d = smin(d, chain(P, [hw(s * .066, .026, -.040), hw(s * .058, -.010, -.085), uncanon((s * .035, -.135, 1.812))[0]], [.022, .021, .016], .02), .022)          # neck straps
    return smin(d, chain(P, [hw(0, -.040, -.105), uncanon((0, -.110, 1.850))[0], uncanon((0, -.130, 1.79))[0]], [.028, .026, .020], .02), .025)
# ---------------------------------------------------------------- limbs
def limb(P, a, b, front, ts, ra, rb, cb=None, ca=None, cap=.03):
    k = (a.tobytes(), b.tobytes(), tuple(ts), tuple(ra)); L = limb.c.setdefault(k, Loft(a, b, front, ts, ra, rb, cb, ca, cap=cap)); return L(P)
limb.c = {}
def armframe(s): a, b, c = JNT[s + "Sho"], JNT[s + "Elb"], JNT[s + "Wri"]; return a, b, c
def armfront(s): a, b, c = armframe(s); d1 = nrm(b - a); f = nrm(FR - d1 * d1.dot(FR)); return f
def arm_f(P, s):
    a, b, c = armframe(s); L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b); out = V(1 if s == "L" else -1, 0, 0); d1, d2 = nrm(b - a), nrm(c - b); f1 = armfront(s); o1 = nrm(out - d1 * out.dot(d1)); f2 = nrm(f1 - d2 * f1.dot(d2)); o2 = nrm(out - d2 * out.dot(d2))
    d = limb(P, a, b, f1, (np.array([-.05, .08, .24, .42, .62, .82, 1.02]) * L1).tolist(), [.088, .108, .112, .104, .094, .082, .080], [.100, .122, .122, .116, .104, .086, .082], cap=.07)
    d = smin(d, ellipsoid(a + o1 * .040 + d1 * .050, (.112, .122, .135))(P), .040)                                                       # shoulder cap
    d = smin(d, capsule(P, a + d1 * .19 + f1 * .062, a + d1 * .36 + f1 * .050, .060, .044), .030); d = smin(d, capsule(P, a + d1 * .15 - f1 * .058 + o1 * .012, a + d1 * .36 - f1 * .040 + o1 * .010, .060, .040), .030)          # biceps, triceps
    e = limb(P, b, c, f2, (np.array([-.06, .08, .22, .42, .66, .88, 1.03]) * L2).tolist(), [.076, .092, .104, .101, .081, .062, .060], [.076, .092, .100, .094, .072, .053, .051], cap=.04)
    e = smin(e, capsule(P, b + d2 * .03 + o2 * .045 + f2 * .02, b + d2 * .20 + o2 * .036 + f2 * .02, .058, .042), .030); e = smin(e, ellipsoid(b - f1 * .066 + d2 * .004, (.032, .034, .038))(P), .028)                     # forearm muscle, elbow point
    e = smin(e, ellipsoid(c + o2 * .040 - f2 * .022 - d2 * .022, (.022, .022, .026))(P), .018)
    for w in (-.016, .012): e = smin(e, capsule(P, b + d2 * .24 + f2 * .060 + o2 * w, c + f2 * .043 + o2 * w * .8, .0080, .0070), .014)      # wrist tendons
    return smin(d, e, .035)
SW = JNT["RSho"] + V(-.092, -.080, -.075)                                                   # skin split over the right shoulder muscle
def swound(P): w = P - SW; ax = nrm(JNT["RElb"] - JNT["RSho"]); t = w @ ax; r = np.linalg.norm(w - t[:, None] * ax, axis=1); return (np.sqrt((t / .105) ** 2 + (r / .064) ** 2) - 1) * .060 + .012 * noise(P, 24, 8) + .006 * noise(P, 70, 2)
def fibres(P):
    """muscle strands under the lost skin"""
    ax = nrm(JNT["RElb"] - JNT["RSho"]); w = P - JNT["RSho"]; w = w - (w @ ax)[:, None] * ax; return .0030 * np.sin(np.arctan2(w @ armfront("R"), w @ np.cross(ax, armfront("R"))) * 34 + 2.5 * noise(P, 12, 4)) + .0012 * noise(P, 150)
def leg_f(P, s):
    a, b, c = JNT[s + "Hip"], JNT[s + "Kne"], JNT[s + "Ank"]; sg = 1 if s == "L" else -1
    d = limb(P, a, b, FR, [-.10, .05, .16, .28, .39, .475], [.128, .140, .134, .114, .098, .094], [.140, .152, .146, .126, .104, .098], cb=[0, 0, .006, .006, .002, 0], cap=.08)
    e = limb(P, b, c, FR, [0, .06, .13, .22, .34, .46, .52], [.094, .090, .098, .092, .072, .062, .062], [.098, .092, .106, .100, .078, .066, .068], cb=[0, 0, -.018, -.020, -.008, 0, 0], cap=.04)
    e = smin(e, ellipsoid(b + V(0, -.082, .004), (.050, .032, .056))(P), .028); return smin(d, e, .045)
# ---------------------------------------------------------------- feet live in boots: canonical foot space in the size of a normal foot
FS = 1.60; FZ = {"L": .0, "R": .0}
def ft(P, s): c = JNT[s + "Ank"]; q = P - V(c[0], c[1], FZ[s]); q = q.copy(); q[:, 0] *= 1 if s == "L" else -1; a = math.radians(6); x, y = q[:, 0].copy(), q[:, 1].copy(); q[:, 0] = x * math.cos(a) + y * math.sin(a); q[:, 1] = -x * math.sin(a) + y * math.cos(a); return q / FS
# ---------------------------------------------------------------- hands: a = toward the fingertips, s = toward the little finger, i = palm side; in the size of a normal hand
HS = 1.52
def hand_frame(s):
    d = nrm(JNT[s + "Wri"] - JNT[s + "Elb"]); d = nrm(d + V(0, .10, -.15)); out = V(1 if s == "L" else -1, 0, 0); n = nrm(-out + V(0, .25, 0)); n = nrm(n - d * n.dot(d)); side = np.cross(d, n); side = side if side[1] > 0 else -side; return JNT[s + "Wri"], d, side, n
HF = {s: hand_frame(s) for s in "LR"}
FING = [(-.0330, .086, (.050, .033, .026), .0112), (-.0110, .091, (.056, .037, .027), .0116), (.0110, .088, (.052, .035, .027), .0111), (.0320, .079, (.042, .028, .024), .0101)]
CURL = {"L": [(16, 34, 24), (22, 40, 28), (26, 42, 30), (24, 38, 28)], "R": [(30, 48, 30), (34, 54, 34), (38, 54, 34), (36, 48, 32)]}
THB = [(.016, -.026, .008), (.044, -.050, .024), (.074, -.060, .040), (.098, -.056, .056)]
SPR = (-9, -3, 4, 12)
def fpts(k, s):
    s0, a0, L, r = FING[k]; p = V(a0, s0, 0); out = [p]; an = 0; sp = math.radians(SPR[k]); u = V(math.cos(sp), math.sin(sp), 0)
    for l, c in zip(L, CURL[s][k]): an += math.radians(c); p = p + (u * math.cos(an) + V(0, 0, 1) * math.sin(an)) * l; out.append(p)
    return out, r
def hq(P, s): o, d, sd, n = HF[s]; q = P - o; return np.stack([q @ d, q @ sd, q @ n], 1) / HS
def hand_q(q, s, g=0.):
    """g = glove: thicker, softer, no veins"""
    a, w, i = q[:, 0], q[:, 1], q[:, 2]; hwid = .0420 + .005 * sstep(.02, .085, a) - .008 * sstep(.045, -.01, a)
    d = smax(smax(np.abs(w) - hwid, np.abs(i - .001) - (.0190 - .0030 * sstep(.04, .1, a)), .024), np.maximum(-.006 - a, a - .094), .020)
    d = smin(d, ellipsoid((.040, -.024, .014), (.034, .020, .017))(q), .014); d = smin(d, ellipsoid((.042, .027, .011), (.037, .015, .015))(q), .012); d = smin(d, capsule(q, V(-.040, 0, 0), V(.010, 0, 0), .031, .030), .022)
    for k in range(4):
        p, r = fpts(k, s); e = np.full(len(q), 9., F)
        for j in range(3): e = smin(e, capsule(q, p[j], p[j + 1], r * (1 - .08 * j), r * (.92 - .08 * j)), .0025)
        for j in (0, 1, 2): e = smin(e, ellipsoid(p[j] + V(0, 0, -r * .14), np.array((.0104, .0101, .0100)) * (r / .0094) * (1.04 - .08 * j))(q), .005)               # knuckles
        d = smin(d, e, .0050)
        if not g: d = smin(d, capsule(q, V(.012, (-.012, -.004, .004, .011)[k], -.0160), p[0] + V(-.004, 0, -r * .74), .0032, .0038), .0065)
    t = [V(*x) for x in THB]; e = chain(q, t, [.0190, .0156, .0130, .0102], .005); e = smin(e, ellipsoid(t[2], (.0132, .0132, .0132))(q), .005); d = smin(d, e, .010) - g
    for k in range(4):
        p, r = fpts(k, s)
        for j in (1, 2): t_ = (q - p[j]) @ nrm(p[j + 1] - p[j - 1]); near = np.linalg.norm(q - p[j], axis=1) < r * 1.9; d = d + np.where(near & (np.abs(w - p[j][1]) < r * 1.2), .0009 * np.exp(-((np.abs(t_) - .0026) / .0011) ** 2), 0)
    if g: return d
    ve = np.minimum(line([(.0, .010), (.030, .016), (.055, .008), (.085, .014)], a, w), line([(.010, -.012), (.035, -.004), (.060, -.012), (.082, -.020)], a, w)); return d - .0015 * np.exp(-(ve / .0020) ** 2) * (i < -.004) * sstep(-.01, .01, a) * sstep(.09, .075, a)
def hand_f(P, s): return hand_q(hq(P, s), s) * HS
def knuckles_f(P):
    """bare knuckle bones have worn through the skin of the right fist"""
    q = hq(P, "R"); d = np.full(len(P), 9., F)
    for k in range(4):
        p, r = fpts(k, "R")
        for j, m in ((0, 1.), (1, .78)): d = np.minimum(d, ellipsoid(p[j] + V(0, 0, -r * (.62 if j == 0 else .30)) + (V(0, 0, 0) if j == 0 else V(r * .45, 0, 0)), V(.0108, .0088, .0100) * m)(q))
    return (d + .0006 * noise(q, 160, 3)) * HS
def kwound(P):
    q = hq(P, "R"); d = np.full(len(P), 9., F)
    for k in range(4):
        p, r = fpts(k, "R")
        for j, m in ((0, 1.), (1, .8)): d = np.minimum(d, np.linalg.norm((q - p[j] - (V(0, 0, -r) if j == 0 else V(r * .8, 0, -r * .5))) * V(1, 1, .8), axis=1) - .0125 * m)
    return (d + .0022 * noise(q, 90, 4)) * HS
def nail_f(P, s, ks=(0, 1, 2, 3, 4)):
    q = hq(P, s); d = np.full(len(P), 9., F)
    for k in ks:
        if k < 4: p, r = fpts(k, s); r *= .76; tip, pre, hint = p[3], p[2], V(0, 0, -1)
        else: tip, pre, r, hint = V(*THB[3]), V(*THB[2]), .0104, V(.2, -.75, -.6)
        ax = nrm(tip - pre); up = nrm(V(ax[2], 0, -ax[0])) if k < 4 else nrm(hint - ax * ax.dot(hint)); if_ = np.cross(ax, up); L = r * (1.7 if (k * 7 + ord(s)) % 3 else 1.3); c = tip + ax * r * .80 + up * r * .56; w = q - c; b = w @ if_; t = w @ ax; h = w @ up + b * b / r * .60 + np.maximum(t, 0) ** 2 * 14
        d = np.minimum(d, smax(smax(np.abs(b) - r * .76 * (1 - .55 * sstep(-.1 * L, L, t)), np.abs(t) - L, .003), np.abs(h) - .0015, .001))
    return d * HS
