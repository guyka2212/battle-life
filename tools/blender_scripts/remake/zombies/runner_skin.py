# md remake: Runner, everything that is flesh, bone, tooth or nail, as distance fields in the shipped rest pose (leaning, arms swept back).
# Front = -Y, character's left = +X. Bones, sizes and pose are the shipped ones. Needs zsdf.py loaded before it.
(SKIN, FLESH, BONE, TOOTH, GUM, EYE, IRIS, HAIR, NAIL, TEE, JACKET, PANTS, LEATHER, METAL, SOLE, SOCK, MOSS, PUS, LINING, CORD) = range(20)
UP, FR = V(0, 0, 1), V(0, -1, 0)
JNT = {"Hips": V(0, 0, .9679), "Spine": V(0, 0, 1.0706), "Chest": V(0, -.0412, 1.2516), "Neck": V(-.0042, -.1592, 1.4662), "Head": V(-.0062, -.2208, 1.5544),
       "LSho": V(.1533, -.1591, 1.4122), "LElb": V(.3149, .0623, 1.1413), "LWri": V(.4192, .1235, .8154), "RSho": V(-.1614, -.1379, 1.4183), "RElb": V(-.2979, .0843, 1.1346), "RWri": V(-.4067, .1514, .8113),
       "LHip": V(.0927, 0, .937), "LKne": V(.102, -.1403, .5176), "LAnk": V(.1112, -.033, .0868), "RHip": V(-.0927, 0, .937), "RKne": V(-.102, -.0979, .5051), "RAnk": V(-.1112, .0095, .0743)}
# ---------------------------------------------------------------- the spine is bent in the rest pose: unbend it, so the torso is sculpted upright
def _spine():
    c = np.array([(0, .62), (0, .82), (0, .9679), (-.003, 1.0706), (-.0412, 1.2516), (-.1180, 1.410), (-.1592, 1.4662), (-.2120, 1.550), (-.250, 1.640), (-.28, 1.73)], float); out = []
    for i in range(1, len(c) - 2):
        a, b, d, e = c[i - 1:i + 3]
        for t in np.linspace(0, 1, 40, endpoint=False): out.append(.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3))
    p = np.array(out)
    for _ in range(60): p[1:-1] = .25 * p[:-2] + .5 * p[1:-1] + .25 * p[2:]
    return p
_SP = _spine(); _SS = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_SP, axis=0), axis=1))]); _SK = 1.031; _SS /= _SK; _SS += .9434 - np.interp(.9679, _SP[:, 1], _SS)      # height along the spine is scaled so the torso numbers (hips .9434, neck 1.461) stay the same for every zombie
_G0, _GH, _GN = np.array([-.62, .55]), .005, (200, 270)
def _lut():
    Y, Z = np.meshgrid(_G0[0] + np.arange(_GN[0]) * _GH, _G0[1] + np.arange(_GN[1]) * _GH, indexing='ij'); q = np.stack([Y, Z], -1).reshape(-1, 2); a, b = _SP[:-1], _SP[1:]; e = b - a; L2 = (e * e).sum(1); s = np.zeros(len(q)); o = np.zeros(len(q))
    for k in np.array_split(np.arange(len(q)), 40):
        w = q[k, None] - a[None]; t = (w * e[None]).sum(2) / L2; t[:, 1:-1] = np.clip(t[:, 1:-1], 0, 1); t[:, 0] = np.minimum(t[:, 0], 1); t[:, -1] = np.maximum(t[:, -1], 0); d = w - t[..., None] * e[None]; D = (d * d).sum(2); i = D.argmin(1); r = np.arange(len(k)); s[k] = _SS[i] + t[r, i] * np.sqrt(L2[i]) / _SK; n = np.stack([e[i, 1], -e[i, 0]], 1) / np.sqrt(L2[i])[:, None]; o[k] = (d[r, i] * n).sum(1)
    return np.stack([o, s], -1).reshape(*_GN, 2).astype(F)
_LUT = _lut()
def canon(P):
    """world -> upright torso space (x, depth with front negative, height along the spine)"""
    u = (P[:, 1] - _G0[0]) / _GH; v = (P[:, 2] - _G0[1]) / _GH; i = np.clip(np.floor(u).astype(int), 0, _GN[0] - 2); j = np.clip(np.floor(v).astype(int), 0, _GN[1] - 2); a = (u - i)[:, None].astype(F); b = (v - j)[:, None].astype(F)
    r = (_LUT[i, j] * (1 - a) + _LUT[i + 1, j] * a) * (1 - b) + (_LUT[i, j + 1] * (1 - a) + _LUT[i + 1, j + 1] * a) * b; return np.stack([P[:, 0] + .004 * sstep(1.2, 1.4, r[:, 1]), r[:, 0], r[:, 1]], 1).astype(F)
def uncanon(q):
    q = np.atleast_2d(np.asarray(q, float)); s = q[:, 2]; y = np.interp(s, _SS, _SP[:, 0]); z = np.interp(s, _SS, _SP[:, 1]); y1 = np.interp(s + .004, _SS, _SP[:, 0]); z1 = np.interp(s + .004, _SS, _SP[:, 1]); t = np.stack([y1 - y, z1 - z], 1); t /= np.linalg.norm(t, axis=1, keepdims=True)
    return np.stack([q[:, 0], y + t[:, 1] * q[:, 1], z - t[:, 0] * q[:, 1]], 1).astype(F)
def ab(x): return np.stack([np.abs(x[:, 0]), x[:, 1], x[:, 2]], 1)
def chain(P, pts, rs, k=.004):
    d = np.full(len(P), 9., F)
    for a, b, r0, r1 in zip(pts[:-1], pts[1:], rs[:-1], rs[1:]): d = smin(d, capsule(P, a, b, r0, r1), k)
    return d
# ---------------------------------------------------------------- torso (canonical space)
trunk = Loft((0, 0, 0), (0, 0, 1), FR, [.86, .92, .98, 1.03, 1.08, 1.13, 1.19, 1.26, 1.33, 1.39, 1.44, 1.48], [.106, .130, .134, .121, .108, .109, .124, .137, .140, .130, .094, .057], [.086, .098, .090, .074, .059, .063, .085, .098, .098, .088, .068, .053],
             cb=[0, -.004, .002, .004, .002, .004, .008, .008, .002, -.010, -.016, -.014], n=2.25, cap=.05)
def sang(q): return np.arctan2(q[:, 0], -q[:, 1])                                        # 0 = front, + = character's left
def ribline(q):
    """signed distance along the height to the nearest rib, rib index"""
    a = np.abs(sang(q)); z = q[:, 2] + .052 * np.sin(np.clip(a, 0, 2.2) * .95) - .020 * np.clip(a - 1.5, 0, 2); r = (z - 1.176) / .0285; i = np.round(r); return (r - i) * .0285, i
def trunk0(q):
    a = ab(q); d = trunk(q); d = smin(d, capsule(a, V(.030, .046, .93), V(.070, .040, .88), .055, .052), .05)                     # buttocks
    d = smin(d, capsule(a, V(.016, -.074, 1.424), V(.150, -.022, 1.437), .0100, .0125), .024)                                    # collarbones
    d = smin(d, capsule(a, V(.030, -.062, 1.412), V(.034, -.072, 1.378), .0150, .0130), .022)                                    # breastbone and first ribs: no hollow under the collarbones
    d = smin(d, capsule(a, V(.022, .010, 1.505), V(.135, .012, 1.432), .030, .026), .045)                                        # trapezius
    d = smin(d, ellipsoid((.078, -.066, 1.345), (.064, .030, .042))(a), .030)                                                    # thin chest muscle
    d = smin(d, chain(a, [V(.062, .092, 1.395), V(.070, .100, 1.330), V(.082, .092, 1.268)], [.020, .017, .011], .01), .026)      # shoulder blades
    d = smin(d, capsule(a, V(.060, .094, 1.392), V(.150, .040, 1.428), .011, .013), .022)
    d = smin(d, chain(a, [V(.064, -.088, .965), V(.106, -.056, 1.006), V(.124, .000, 1.018)], [.010, .014, .012], .01), .024)     # hip bones
    d = smax(d, -ellipsoid((0, -.112, 1.085), (.085, .042, .070))(q), .055)                                                      # sunken belly
    z = q[:, 2]; vb = np.abs(np.abs((z - 1.0) / .034 % 1 - .5) - 0) * 2; sp = np.maximum(np.abs(q[:, 0]) - .004, 0); d = d + .009 * np.exp(-(q[:, 0] / .017) ** 2) * sstep(.03, .06, q[:, 1]) * sstep(1.52, 1.42, z)
    return smin(d, np.sqrt(sp ** 2 + (d - 0) ** 2) * 0 + d - .0065 * np.exp(-(q[:, 0] / .010) ** 2) * sstep(.03, .06, q[:, 1]) * (.35 + .65 * vb), .004)
def ribrelief(q):
    dz, i = ribline(q); a = np.abs(sang(q)); m = sstep(1.125, 1.165, q[:, 2]) * sstep(1.385, 1.330, q[:, 2]) * sstep(.16, .42, a) * (1 - .75 * sstep(2.0, 2.6, a)) * (1 - .55 * np.exp(-(((a - .75) / .5) ** 2 + ((q[:, 2] - 1.35) / .05) ** 2)))
    return .0058 * (np.exp(-(dz / .0072) ** 2) - .45) * m
W1 = dict(a=-1.12, z=1.200)                                                               # big wound: right flank, down to the ribs
def wound1(P, q):
    u = (sang(q) - W1["a"]) * .115; v = q[:, 2] - W1["z"]; r = np.sqrt((u / .056) ** 2 + ((v - .35 * u) / .058) ** 2); return (r - 1) * .050 + .010 * noise(P, 34, 3) + .005 * noise(P, 85, 5)
def torso_skin(P, q=None):
    q = canon(P) if q is None else q; return trunk0(q) - ribrelief(q)
def ribs_f(P):
    q = canon(P); d0 = trunk0(q) + .0125; dz, i = ribline(q); a = sang(q); r = .0062 + .0012 * noise(P, 40, 2); d = np.sqrt((d0 * 1.0) ** 2 + (dz * .92) ** 2) - r
    d = np.where(np.abs(i - 2) < .5, np.maximum(d, (.055 - np.abs(a - W1["a"] - .1 - .35 * dz - .05 * noise(P, 110))) * .11), d)                       # one snapped rib
    return np.maximum(np.maximum(d, wound1(P, q) - .016), np.abs(i - 2) - 2.6)
# ---------------------------------------------------------------- neck
HO = V(-.003, -.238, 1.6215)                                                                # head origin = eye level
def _R():
    p, y, r = math.radians(3), math.radians(-7), math.radians(6); cx, sx, cy, sy, cz, sz = math.cos(p), math.sin(p), math.cos(r), math.sin(r), math.cos(y), math.sin(y)
    return (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])).astype(F)
HR = _R()
def hd(P): return (P - HO) @ HR
def hw(*a): return HO + HR @ V(*a)
def neck_f(P):
    a, b = uncanon((0, -.006, 1.40))[0], hw(0, .018, -.052); d = capsule(P, a, b, .051, .045)
    for s in (-1, 1): d = smin(d, chain(P, [hw(s * .056, .022, -.040), hw(s * .046, -.004, -.085), uncanon((s * .017, -.052, 1.418))[0]], [.0110, .0100, .0075], .01), .012)           # neck straps
    d = smin(d, chain(P, [hw(0, -.026, -.092), uncanon((0, -.046, 1.462))[0], uncanon((0, -.036, 1.415))[0]], [.0125, .0115, .0090], .01), .012); d = smin(d, ellipsoid(hw(0, -.034, -.114), (.011, .012, .013))(P), .010)            # windpipe, Adam's apple
    for s in (-1, 1): d = smin(d, capsule(P, hw(s * .030, .062, -.030), uncanon((s * .034, .036, 1.45))[0], .017, .022), .022)
    return d
# ---------------------------------------------------------------- limbs
def limb(P, a, b, front, ts, ra, rb, cb=None, ca=None, cap=.03):
    k = (a.tobytes(), b.tobytes(), tuple(ts), tuple(ra)); L = limb.c.setdefault(k, Loft(a, b, front, ts, ra, rb, cb, ca, cap=cap)); return L(P)
limb.c = {}
def armframe(s): a, b, c = JNT[s + "Sho"], JNT[s + "Elb"], JNT[s + "Wri"]; return a, b, c
def arm_f(P, s):
    a, b, c = armframe(s); k = .93; e1_, e2_ = np.linalg.norm(b - a) / .361, np.linalg.norm(c - b) / .325; out = V(1 if s == "L" else -1, 0, 0); d1, d2 = nrm(b - a), nrm(c - b); f1 = nrm(np.cross(d1, out)); f1 = f1 if f1[1] < 0 else -f1
    d = limb(P, a, b, f1, (np.array([-.02, .04, .10, .18, .26, .33, .362]) * e1_).tolist(), np.array([.040, .043, .037, .034, .030, .031, .034]) * k, np.array([.044, .048, .043, .040, .034, .031, .033]) * k, cb=[0, .002, .004, .004, .002, 0, 0], cap=.03)
    d = smin(d, ellipsoid(a + out * .010 + V(0, 0, -.018), np.array((.042, .046, .058)) * k)(P), .030)
    d = smin(d, capsule(P, a + d1 * .10 + f1 * .020, a + d1 * .25 + f1 * .018, .021 * k, .015 * k), .016)                                # biceps
    e = limb(P, b, c, f1, (np.array([-.02, .03, .08, .15, .23, .30, .335]) * e2_).tolist(), np.array([.032, .038, .040, .034, .026, .024, .025]) * k, np.array([.031, .034, .036, .029, .021, .0175, .018]) * k, cb=[0, 0, .002, .002, 0, 0, 0], cap=.02)
    e = smin(e, ellipsoid(b - f1 * .026, (.015, .017, .020))(P), .014); e = smin(e, ellipsoid(c + out * .014 - f1 * .015 - d2 * .012, (.0095, .0095, .011))(P), .008)     # elbow point, wrist knob
    for w in (-.008, .006): e = smin(e, capsule(P, b + d2 * .17 + f1 * .021 + out * w, c + f1 * .0145 + out * w * .8, .0040, .0036), .007)       # wrist tendons
    return smin(d, e, .018)
def armfront(s): a, b, c = armframe(s); out = V(1 if s == "L" else -1, 0, 0); f1 = nrm(np.cross(nrm(b - a), out)); return f1 if f1[1] < 0 else -f1
SPUR = (JNT["RElb"] + nrm(JNT["RWri"] - JNT["RElb"]) * .060 - armfront("R") * .004, JNT["RElb"] - armfront("R") * .030 + V(-.004, 0, .002), JNT["RElb"] - armfront("R") * .092 + V(-.012, 0, .040))          # the broken forearm bone comes out behind the right elbow
def ewound(P): return np.linalg.norm((P - JNT["RElb"] + armfront("R") * .034) * V(1, 1, .8), axis=1) - .031 + .006 * noise(P, 55, 8) + .003 * noise(P, 130, 2)
def spur_f(P):
    a, m, b = SPUR; r = np.array([.0088, .0080, .0062]); ax = nrm(b - m); q = P - b; t = q @ ax; d = smin(capsule(P, a, m, r[0], r[1]), capsule(P, m, b + ax * .012, r[1], .0040), .006)
    return np.maximum(d, t + .004 + .55 * (q @ nrm(np.cross(ax, V(1, 0, 0)))) + .006 * noise(P, 170, 4))                                        # splintered end
def lshin(P):
    """long split over the left shin bone"""
    b, c = JNT["LKne"], JNT["LAnk"]; ax = nrm(c - b); q = P - b; t = q @ ax; o = nrm(V(.22, -1, 0) - ax * ax.dot(V(.22, -1, 0))); s = q @ np.cross(ax, o); h = q @ o; return t, s + .010 * np.sin(t * 26), h
def lwound(P): t, s, h = lshin(P); r = np.sqrt(((t - .205) / .098) ** 2 + (s / .0215) ** 2); return np.where(h > 0, (r - 1) * .024 + .005 * noise(P, 55, 8) + .0025 * noise(P, 130, 2), .05)
def tibia_f(P):
    b, c = JNT["LKne"], JNT["LAnk"]; ax = nrm(c - b); o = nrm(V(.22, -1, 0) - ax * ax.dot(V(.22, -1, 0))); d = capsule(P, b + ax * .05 + o * .030, c - ax * .06 + o * .012, .0108, .0088); t, s, h = lshin(P); cr = np.abs(t - .215 - .5 * s - .004 * noise(P, 120, 3)) - .0016; return np.maximum(np.maximum(d, -np.maximum(cr, .004 - (h - .018))), lwound(P) - .010)
# the backbone breaks through the skin between the shoulder blades
VTB = [(1.115 + .0345 * k, .020 + .021 * math.sin(math.pi * (k + .6) / 11.2) + (.005 if k % 3 == 1 else 0)) for k in range(11)]
def swound(P, q):
    w = np.sqrt((q[:, 0] / (.0165 + .010 * noise(P, 30, 5) * .6)) ** 2 + ((q[:, 2] - 1.290) / .185) ** 2); return np.where(q[:, 1] > 0, (w - 1) * .017 + .005 * noise(P, 48, 12) + .0025 * noise(P, 130, 6), .05)
def spine_f(P):
    q = canon(P); d = np.full(len(P), 9., F)
    for k, (z, h) in enumerate(VTB):
        y0 = trunk0(V(0, .0, z)[None])[0]; y = .062
        for _ in range(12): y -= trunk0(V(0, y, z)[None])[0]
        a, b = V(0, y - .012, z + .006), V(.0025 * (-1) ** k, y + h, z - .016 - .10 * h); e = smin(capsule(q * V(1.35, 1, 1), a * V(1.35, 1, 1), b * V(1.35, 1, 1), .0105, .0040), ellipsoid((0, y - .010, z), (.017, .010, .0125))(q), .008); d = np.minimum(d, e)
    return d - .0008 * noise(P, 120, 3)
def leg_f(P, s):
    a, b, c = JNT[s + "Hip"], JNT[s + "Kne"], JNT[s + "Ank"]; sg = 1 if s == "L" else -1
    d = limb(P, a, b, FR, [-.06, .05, .155, .28, .383, .447], [.068, .072, .064, .052, .045, .045], [.078, .083, .075, .060, .049, .047], cb=[0, 0, .004, .004, .002, 0], cap=.05)
    e = limb(P, b, c, FR, [0, .05, .11, .185, .30, .41, .448], [.044, .042, .048, .042, .028, .026, .028], [.046, .044, .054, .046, .032, .029, .032], cb=[0, 0, -.012, -.012, -.004, 0, 0], cap=.03)
    e = smin(e, ellipsoid(b + V(0, -.040, .004), (.026, .018, .030))(P), .016); e = smin(e, capsule(P, b + V(0, -.038, -.05), c + V(sg * -.004, -.030, .03), .0105, .0085), .012)           # kneecap, shin edge
    for w in (-1, 1): e = smin(e, ellipsoid(c + V(w * .029, .004, .010 if w * sg < 0 else 0), (.011, .015, .014))(P), .010)
    e = smin(e, capsule(P, c + (b - c) * .27 + V(0, .012, 0), c + V(0, .030, -.02), .0080, .0115), .016); return smin(d, e, .03)
# ---------------------------------------------------------------- feet: canonical, x toward the little toe, y back, z up, ankle over the origin
TOES = [(-.030, -.122, .0135, .050), (-.0095, -.130, .0092, .046), (.0065, -.125, .0086, .042), (.0210, -.116, .0082, .037), (.0345, -.104, .0080, .032)]
FZ = {"L": .0125, "R": .0}; FIN = .0165                                                   # height of each shoe's sole in the rest pose (the shipped left ankle is higher), height of the foot inside the shoe
def ft(P, s): c = JNT[s + "Ank"]; q = P - V(c[0], c[1], FZ[s]); q = q.copy(); q[:, 0] *= 1 if s == "L" else -1; return q
def toe_pts(i): x, y, r, L = TOES[i]; dx = (x * .10); return [V(x, y + .012, .021 - i * .0012), V(x + dx, y - L * .30, .0215 - i * .001), V(x + dx * 1.5, y - L * .66, r + .0025), V(x + dx * 1.6, y - L * .92, r + .0005)], r
def foot_f(P, s):
    q = ft(P, s) - V(0, 0, FIN); x, y, z = q[:, 0], q[:, 1], q[:, 2]
    d = smin(capsule(q, V(0, .034, .028), V(.002, .000, .070), .029, .031), capsule(q, V(-.004, -.012, .056), V(-.010, -.104, .026), .029, .021), .03); d = smin(d, capsule(q, V(.016, .010, .026), V(.022, -.092, .019), .022, .017), .025); d = smin(d, ellipsoid((-.026, -.112, .019), (.018, .022, .018))(q), .015)
    d = smin(d, ellipsoid((.004, -.108, .017), (.042, .020, .016))(q), .012); d = smax(d, -ellipsoid((-.034, -.040, .004), (.024, .045, .019))(q), .018)                                   # arch
    for i in range(5):
        p, r = toe_pts(i); e = chain(q, p, [r * .92, r * .86, r, r * .90], .003); d = smin(d, e, .0055 if i else .007); d = smin(d, capsule(q, V(-.004 + i * .003, -.030, .070 - i * .006), p[0] + V(0, 0, .0045), .0035, .0042), .009)      # tendons
    return smax(d, .0006 - z, .004)
def toenail_f(P, s):
    q = ft(P, s) - V(0, 0, FIN); d = np.full(len(P), 9., F)
    for i in range(5):
        p, r = toe_pts(i); ax = nrm(p[3] - p[2]); up = nrm(np.cross(V(1, 0, 0), ax)); up = up if up[2] > 0 else -up; c = p[3] - ax * r * .12 + up * r * .64; w = q - c; b = np.abs(w @ V(1, 0, 0)); d = np.minimum(d, smax(smax(b - r * .66, np.abs(w @ ax) - r * .74, .003), np.abs(w @ up + b * b / r * .55) - r * .20, .0015))
    return d
# ---------------------------------------------------------------- hands: a = toward the fingertips, s = toward the little finger, i = palm side
def hand_frame(s):
    d = nrm(JNT[s + "Wri"] - JNT[s + "Elb"]); d = nrm(d + V(0, -.10, 0)); out = V(1 if s == "L" else -1, 0, 0); n = nrm(-out + V(0, .28, 0)); n = nrm(n - d * n.dot(d)); side = np.cross(d, n); side = side if side[1] > 0 else -side; return JNT[s + "Wri"], d, side, n
HF = {s: hand_frame(s) for s in "LR"}
FING = [(-.0310, .088, (.053, .035, .027), .0088), (-.0105, .093, (.059, .040, .028), .0091), (.0100, .090, (.055, .037, .028), .0087), (.0290, .080, (.044, .030, .025), .0078)]
CURL = {"L": [(4, 40, 34), (12, 46, 36), (18, 48, 38), (10, 42, 36)], "R": [(10, 46, 36), (2, 38, 34), (12, 46, 36), (22, 50, 38)]}
THB = [(.016, -.024, .006), (.046, -.046, .020), (.078, -.056, .030), (.104, -.054, .042)]
SPR = (-13, -4, 5, 16)
def fpts(k, s):
    s0, a0, L, r = FING[k]; p = V(a0, s0, 0); out = [p]; an = 0; sp = math.radians(SPR[k]); u = V(math.cos(sp), math.sin(sp), 0)
    for l, c in zip(L, CURL[s][k]): an += math.radians(c); p = p + (u * math.cos(an) + V(0, 0, 1) * math.sin(an)) * l; out.append(p)
    return out, r
def hq(P, s): o, d, sd, n = HF[s]; q = P - o; return np.stack([q @ d, q @ sd, q @ n], 1)
def hand_f(P, s):
    q = hq(P, s); a, w, i = q[:, 0], q[:, 1], q[:, 2]; hwid = .0375 + .004 * sstep(.02, .085, a) - .011 * sstep(.045, -.01, a)
    d = smax(smax(np.abs(w) - hwid, np.abs(i - .001) - (.0150 - .0030 * sstep(.04, .1, a)), .020), np.maximum(-.006 - a, a - .094), .018)
    d = smin(d, ellipsoid((.040, -.020, .012), (.032, .017, .013))(q), .014); d = smin(d, ellipsoid((.042, .023, .009), (.036, .013, .012))(q), .012); d = smin(d, capsule(q, V(-.040, 0, 0), V(.010, 0, 0), .0205, .0235), .022)
    for k in range(4):
        p, r = fpts(k, s); e = np.full(len(P), 9., F)
        for j in range(3): e = smin(e, capsule(q, p[j], p[j + 1], r * (1 - .09 * j), r * (.90 - .09 * j)), .0025)
        for j in (0, 1, 2): e = smin(e, ellipsoid(p[j] + V(0, 0, -r * .12), np.array((.0098, .0096, .0094)) * (r / .0094) * (1.04 - .09 * j))(q), .005)               # knuckles
        d = smin(d, e, .0050); d = smin(d, capsule(q, V(.012, w0(k), -.0125), p[0] + V(-.004, 0, -r * .72), .0028, .0032), .0065)
    t = [V(*x) for x in THB]; e = chain(q, t, [.0150, .0122, .0100, .0078], .005); e = smin(e, ellipsoid(t[2], (.0104, .0104, .0104))(q), .005); d = smin(d, e, .009)
    for k in range(4):                                                                       # creases over the joints, veins on the back of the hand
        p, r = fpts(k, s)
        for j in (1, 2): t_ = (q - p[j]) @ nrm(p[j + 1] - p[j - 1]); near = np.linalg.norm(q - p[j], axis=1) < r * 1.7; d = d + np.where(near & (np.abs(w - p[j][1]) < r), .0008 * np.exp(-((np.abs(t_) - .0022) / .0009) ** 2), 0)
    ve = np.minimum(line([(.0, .010), (.030, .016), (.055, .008), (.085, .014)], a, w), line([(.010, -.012), (.035, -.004), (.060, -.012), (.082, -.020)], a, w)); return d - .0013 * np.exp(-(ve / .0018) ** 2) * (i < -.004) * sstep(-.01, .01, a) * sstep(.09, .075, a)
def w0(k): return (-.012, -.004, .004, .011)[k]
def nail_f(P, s):
    q = hq(P, s); d = np.full(len(P), 9., F)
    for k in range(5):
        if k < 4: p, r = fpts(k, s); r *= .72; tip, pre, hint = p[3], p[2], V(0, 0, -1)
        else: tip, pre, r, hint = V(*THB[3]), V(*THB[2]), .0080, V(.2, -.75, -.6)
        ax = nrm(tip - pre); up = nrm(hint - ax * ax.dot(hint)); if_ = np.cross(ax, up); L = r * (2.1 if (k * 7 + ord(s)) % 3 else 1.5); c = tip + ax * r * .95 + up * r * .50; w = q - c; b = w @ if_; t = w @ ax; h = w @ up + b * b / r * .60 + np.maximum(t, 0) ** 2 * 18
        d = np.minimum(d, smax(smax(np.abs(b) - r * .74 * (1 - .82 * sstep(-.2 * L, L, t)), np.abs(t) - L, .003), np.abs(h) - .00125, .001))
    return d
