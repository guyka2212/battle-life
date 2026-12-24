# md remake: SK_FP_Arms parts as distance fields. Needs _sdf.py and soldier_parts.py (same forearm guard, cuff, straps and elbow pad as the soldier).
# Canonical LEFT arm, straight, metres: +Y along the arm to the knuckles, wrist at 0, elbow at -.30, shoulder at -.62, +X thumb side, +Z back of the
# hand. The fingers stand in a half-open "author" pose, so curling to a fist or opening flat bends each joint only half as far.
LU, LF, ELY, SHY = .32, .30, -.30, -.62
FN = ["Index", "Middle", "Ring", "Pinky", "Thumb"]; SG = ["Proximal", "Intermediate", "Distal"]
# knuckle x, y, spread (deg about Z), bone lengths (all from the shipped rig), flesh radius
FG = {"Index": (.028, .088, 4., (.042, .026, .022), .0103), "Middle": (.009, .092, 0., (.046, .029, .023), .0105), "Ring": (-.010, .089, -4., (.043, .027, .022), .0100), "Pinky": (-.028, .081, -9., (.034, .021, .019), .0091)}
TH0 = ((.030, .020, -.016), (.6, .7, -.38), (.042, .032, .026), .0122)
AU = {"Index": (-7.5, (26, 32, 18)), "Middle": (-1., (28, 34, 18)), "Ring": (5.5, (30, 34, 18)), "Pinky": (13., (32, 32, 18)), "Thumb": (0, (6, 12, 8))}
def rx(d): a = math.radians(d); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], F)
def rz(d): a = math.radians(d); c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], F)
def frm(Y, Zh): Y = nrm(Y); Z = nrm(Zh - Y * float(Zh @ Y)); return np.stack([np.cross(Y, Z), Y, Z], 1).astype(F)
def smina(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25      # blend radius per point
def chain(fn):
    """author pose of a finger's three bones: [(rotation, head, length)], flesh radius"""
    ex, cu = AU[fn]
    if fn == "Thumb": p0, dv, L, r = TH0; R = frm(V(*dv), V(0, 0, 1)); p = V(*p0)
    else: kx, ky, sp, L, r = FG[fn]; R = rz(sp + ex); p = V(kx, ky, -.004)
    out = []
    for l, c in zip(L, cu): R = R @ rx(-c); out.append((R, p, l)); p = p + R[:, 1] * l
    return out, r
CH = {k: chain(k) for k in FN}
RAD = {"Thumb": ((1.22, 1.10), (1.08, .98), (.98, .84))}; RADF = ((1.04, .99), (.98, .93), (.94, .84))
def fbone(P, fn, j): R, p, l = CH[fn][0][j]; return (P - p) @ R, l, CH[fn][1]                 # local coords: x across, y along, z back
def fdist(P, fn):
    """flesh of one finger: tapered capsules with knuckle swells and a flatter pad side"""
    d = np.full(len(P), 9., F); r = CH[fn][1]; rr = RAD.get(fn, RADF)
    for j in range(3):
        q, l, _ = fbone(P, fn, j); z = q[:, 2]; q2 = q.copy(); q2[:, 2] = np.where(z < 0, z * 1.06, z); y1 = l if j < 2 else l - r * .55; d = smin(d, capsule(q2, (0, 0, 0), (0, y1, 0), r * rr[j][0], r * rr[j][1]), .0035)
        if j and fn != "Thumb" or j == 2: d = smin(d, ellipsoid((0, .0005, .0012), (r * 1.03, r * .85, r * 1.02))(q), .004)
    return d
WR = Loft((0, -.075, 0), (0, .030, 0), (1, 0, 0), [0, .035, .060, .080, .105], [.0275, .0265, .0265, .0265, .0265], [.0330, .0310, .0300, .0320, .0350], n=2.2, cap=.004)     # wrist: flat oval, no ball (a = thickness, b = width)
def palm(P):
    x, y, z = P.T; w = .0385 - .0065 * sstep(.045, .0, y); d = smax(smax(np.abs(x + .0002) - w, np.abs(z + .0045 - .0015 * sstep(.04, .09, y)) - (.0155 + .001 * np.cos(x / .03)), .024), np.maximum(-.004 - y, y - .091), .018)
    d = smin(d, ellipsoid((.024, .036, -.013), (.0185, .031, .0145))(P), .014); d = smin(d, ellipsoid((-.023, .038, -.010), (.0150, .036, .0140))(P), .012); return smin(d, WR(P), .022)
def near(P, lo, hi): return ((P > np.asarray(lo, F)) & (P < np.asarray(hi, F))).all(1)
def flesh(P):
    d = palm(P); n = len(P)
    for fn in FN:
        q, l, r = fbone(P, fn, 0); e = fdist(P, fn); d = smina(d, e, (.012 if fn == "Thumb" else .0065) * sstep(.034, .012, q[:, 1]) + .0004)
    return d
def seam(P):
    """distance to the glove's sewn lines: finger sides, thumb gusset, palm patch edge, back-of-hand darts"""
    s = np.full(len(P), 9., F)
    for fn in FN:
        for j in range(3):
            q, l, r = fbone(P, fn, j); s = np.minimum(s, np.where((q[:, 1] > (-.002 if j else .006)) & (q[:, 1] < l + (.0 if j < 2 else -.004)) & (np.abs(q[:, 2]) < r) & (np.abs(q[:, 0]) > r * .55), np.abs(q[:, 2] - r * .10), 9.))
    x, y, z = P.T; s = np.minimum(s, np.where((z > 0) & (y > .004) & (y < .080), np.minimum(np.abs(x - .0315 + .004 * np.cos(y * 40)), np.abs(x + .0300 - .003 * np.cos(y * 40))), 9.)); return s
PP = [(-.0300, .016), (-.0335, .060), (-.0270, .078), (.0230, .082), (.0290, .066), (.0100, .040), (.0040, .014)]            # palm patch outline (x, y)
def tippad(P):
    """grip patches on the finger pads: >0 outside, <0 inside"""
    d = np.full(len(P), 9., F)
    for fn in FN:
        for j in (0, 1, 2):
            q, l, r = fbone(P, fn, j); a, b = ((.014, l - .007), (.005, l - .005), (.004, l - .002))[j]; d = np.minimum(d, np.maximum(cmax(np.abs(q[:, 0]) - r * .66, np.abs(q[:, 1] - (a + b) / 2) - (b - a) / 2, .003), q[:, 2] + r * .35))
    return d
def glove_f(P):
    d = flesh(P); n = np.abs(d) < .006
    if not n.any(): return d
    Q = P[n]; e = d[n].copy(); x, y, z = Q.T; h = np.zeros(len(Q), F)
    for fn in FN:                                                                        # cloth bunches at each joint: creases inside, ribs on the back
        for j in (1, 2):
            q, l, r = fbone(Q, fn, j); g = np.exp(-(q[:, 1] / .0062) ** 2) * (np.abs(q[:, 0]) < r * 1.25) * (np.abs(q[:, 2]) < r * 1.5); h += np.where(q[:, 2] < 0, -.0008, .00055) * g * (.5 + .5 * np.cos(q[:, 1] * 1900 + (0 if j == 1 else .6)))
    k = np.exp(-((y + .012) / .020) ** 2); h += .0009 * k * np.sin(y * 560 + 2.2 * noise(Q, 34)) + .0007 * fbm(Q, 55, 2, 4) * sstep(-.03, .02, y); h += .0010 * np.exp(-((y - .070) / .012) ** 2) * (z > 0) * np.sin(x * 330)
    e = e - h; pp = np.maximum(poly(PP, x, y), z + .010); tp = tippad(Q); pad = np.minimum(pp, tp); e = e - .0009 * sstep(.0008, -.0006, pad)
    if FINE: s = seam(Q); e = e + .0007 * np.exp(-(s / .0008) ** 2) - .00035 * np.exp(-((s - .0022) / .0007) ** 2) * (np.sin((x + y - z) * 2600) > -.2); gr = np.maximum(np.sin((x + y) * 1250), np.sin((x - y) * 1250)); e = e + .00045 * (pad < -.0008) * sstep(.55, .85, gr)
    d = d.copy(); d[n] = e; return d
def glove_p(P):
    s = np.full(len(P), GLOVE); x, y, z = P.T; s[np.minimum(np.maximum(poly(PP, x, y), z + .010), tippad(P)) < .0002] = RUBBER; return s
# ---------------------------------------------------------------- hard parts of the hand
BKO = [(.0205, .010), (.0300, .026), (.0310, .058), (.0220, .0665), (-.0210, .0650), (-.0290, .055), (-.0270, .026), (-.0170, .010)]
BKR = [(.0130, .020), (.0185, .030), (.0170, .050), (.0100, .0560), (-.0105, .0550), (-.0170, .049), (-.0165, .030), (-.0110, .020)]
def bplate_f(P):
    b = palm(P); x, y, z = P.T; f = plate(b, np.maximum(poly(BKO, x, y), -z), .0002, .0058, .0024); f = np.minimum(f, plate(b, np.maximum(poly(BKR, x, y), -z), .004, .0094, .0026)); f = groove(f, b, np.abs(poly(BKO, x, y) + .0040), .0058, .0009, .0009)
    f = np.maximum(f, -np.maximum(cmax(np.abs(x) - .0026, np.abs(y - .038) - .0110, .0012), .0074 - b)); f = np.minimum(f, np.maximum(np.maximum(np.abs(x) - .0014, np.abs(y - .038) - .0096), np.maximum(b - .0083, .006 - b)))
    for sx in (-1, 1):
        for k in range(3): f = np.maximum(f, -np.maximum(np.maximum(np.abs(y - .031 - k * .0062) - .0013, np.abs(x - sx * .0098) - .0040), .0078 - b))
    return bolts(f, b, x, y, [(.0235, .0285), (.0235, .0565), (-.0225, .0285), (-.0225, .0545)], .0058, .0022)
def bplate_p(P):
    b = palm(P); x, y, z = P.T; s = np.full(len(P), ARM_B); s[poly(BKR, x, y) < .0004] = ARM_A; m = (np.abs(x) < .0030) & (np.abs(y - .038) < .0114); s[m & (b < .0088)] = FRAME; s[(np.abs(x) < .0016) & (np.abs(y - .038) < .0099) & (b < .0086) & (b > .0074)] = LIGHT
    s[(poly(BKO, x, y) > -.0010) & (b < .0035)] = FRAME; return s
def kbox(P, fn):
    kx, ky, sp, L, r = FG[fn]; q = (P - V(kx, ky - .0045, -.004)) @ (rz((sp + AU[fn][0]) * .6) @ rx(-10)); return q, r
def knuck_f(P):
    f = np.full(len(P), 9., F)
    for fn in FN[:4]:
        q, r = kbox(P, fn); c = np.sqrt(q[:, 0] ** 2 * .72 + (q[:, 2] + .001) ** 2) - r * 1.02; o = poly([(-r * .80, -.0085), (-r * .45, -.0120), (r * .45, -.0120), (r * .80, -.0085), (r * .84, .0050), (r * .40, .0098), (-r * .40, .0098), (-r * .84, .0050)], q[:, 0], q[:, 1]); g = plate(c, np.maximum(o, -q[:, 2]), .0002, .0062, .0022)
        g = np.minimum(g, plate(c, np.maximum(cmax(np.abs(q[:, 0]) - r * .42, np.abs(q[:, 1] + .001) - .0070, .0022), -q[:, 2]), .003, .0082, .0018)); f = np.minimum(f, g)
    return f
def knuck_p(P):
    s = np.full(len(P), FRAME)
    for fn in FN[:4]: q, r = kbox(P, fn); s[(np.maximum(np.abs(q[:, 0]) - r * .42, np.abs(q[:, 1] + .001) - .0070) < .0002) & (np.sqrt(q[:, 0] ** 2 * .72 + (q[:, 2] + .001) ** 2) - r * 1.02 > .0064) & (q[:, 2] > 0)] = ARM_B
    return s
def fpl(P, fn, j):
    """armour scale on the back of one finger bone"""
    q, l, r = fbone(P, fn, j); rr = RAD.get(fn, RADF)[j]; t = np.clip(q[:, 1] / l, 0, 1); c = np.sqrt(q[:, 0] ** 2 + q[:, 2] ** 2) - r * (rr[0] + (rr[1] - rr[0]) * t); a, b = ((.0155 if fn != "Thumb" else .012, l - .0055), (.0050, l - .0048), (.0045, l - .0035))[j]; w = r * (.86 - .05 * j); m = (a + b) / 2
    o = poly([(-w, a + .003), (-w * .55, a), (w * .55, a), (w, a + .003), (w, b - .004), (w * .5, b), (-w * .5, b), (-w, b - .004)], q[:, 0], q[:, 1]); f = plate(c, np.maximum(o, .0010 - q[:, 2]), .0002, .0034, .0014); f = np.minimum(f, plate(c, np.maximum(cmax(np.abs(q[:, 0]) - w * .48, np.abs(q[:, 1] - m) - (b - a) * .33, .0016), -q[:, 2]), .002, .0048, .0014))
    return np.maximum(f, -np.maximum(np.abs(q[:, 1] - m) - .0005, .0040 - c)) if FINE else f
def fplates_f(P):
    f = np.full(len(P), 9., F)
    for fn in FN:
        for j in range(3): f = np.minimum(f, fpl(P, fn, j))
    return f
def fplates_p(P): return np.full(len(P), FRAME)
def fowner(P): return np.argmin(np.stack([fpl(P, fn, j) for fn in FN for j in range(3)], 1), 1)          # index into finger bones
def wst(y): return np.abs(y - .0035 + 0 * y) - .0090
def gstrap_f(P):
    x, y, z = P.T; b = palm(P); f = plate(b, wst(y), -.001, .0030, .0009); f = np.minimum(f, plate(b, np.maximum(np.abs(y - .0035) - .0078, np.maximum(np.abs(x + .004) - .0135, -z)), .001, .0047, .001))
    bk = np.maximum(cmax(np.abs(y - .0035) - .0105, np.abs(x - .0145) - .0050, .002), -z); f = np.minimum(f, plate(b, bk, .001, .0072, .0018)); return np.maximum(f, -np.maximum(np.maximum(np.abs(y - .0035) - .0074, np.abs(x - .0145) - .0017), .0050 - b))
def gstrap_p(P): x, y, z = P.T; s = np.full(len(P), WEB); s[(np.abs(y - .0035) < .0112) & (np.abs(x - .0145) < .0054) & (z > 0) & (palm(P) > .0034)] = FRAME; return s
# ---------------------------------------------------------------- forearm and upper arm: the soldier's own parts, laid onto the straight arm
def tosold(L_, a, k, y0): ax, fr_, si = L_.ax, L_.f, -L_.s; return lambda P: (np.asarray(a, F) + ((P[:, 1] - y0) * k)[:, None] * ax + P[:, :1] * fr_ + P[:, 2:3] * si).astype(F)
KF = float(np.linalg.norm(WRI - ELB)) / LF; KU = float(np.linalg.norm(ELB - SHO)) / LU; S_F = tosold(farm, ELB, KF, ELY); S_U = tosold(uarm, SHO, KU, SHY)
def farmc(P): return farm(S_F(P))
def uarmc(P): return uarm(S_U(P))
def armc(P): return smin(farmc(P), uarmc(P), .025)
def onf(f): return lambda P: f(S_F(P))
def sleeve_f(P):
    y = P[:, 1]; b = armc(P); a = np.arctan2(P[:, 2], P[:, 0]); h = .0022 * np.exp(-((y - ELY) / .050) ** 2) * np.sin(y * 230 + 1.7 * np.sin(a) + 1.5 * noise(P, 14)) + .0014 * fbm(P * V(1, .5, 1), 26, 2, 3) + .0010 * np.sin(y * 150 + 3 * noise(P, 9) + 1.2 * np.cos(a)); b = b - h * sstep(-.075, -.11, y)
    if FINE: b = b + .0009 * np.exp(-((np.abs(np.arctan2(P[:, 2], P[:, 0]) - 2.6) * .05) / .0009) ** 2) - .0004 * np.exp(-(((np.abs(np.arctan2(P[:, 2], P[:, 0]) - 2.6) * .05) - .0026) / .0008) ** 2) * (np.sin(y * 2400) > -.2)
    return b
def sleeve_p(P): return np.full(len(P), SUIT)
def cuffc_f(P):
    """wrist bellows: three soft rubber rings that taper from the forearm to the glove, plus the soldier's clamp"""
    y = P[:, 1]; b = farmc(P); t = sstep(-.052, -.010, y); w = WR(P); d = b * (1 - t) + w * t; r = .0052 + .0022 * np.cos((y + .0505) * 2 * math.pi / .0135); f = np.maximum(cmax(d - r, np.abs(y + .0320) - .0225, .003), -.0025 - d); u, v = auv(farm, S_F(P), .055)
    return np.minimum(f, plate(b, np.maximum(np.abs(y + .0490) - .0068, -9), -.001, .0100, .0025))
def cuffc_p(P): s = np.full(len(P), RUBBER); s[(np.abs(P[:, 1] + .0490) < .0072)] = FRAME; s[np.abs(P[:, 1] + .0490) < .0019] = TRIM; return s
_ff = onf(fore_f)
def forec_f(P):
    """the soldier's forearm guard with first-person extras: thumb-side vents and data port on the lower panel"""
    f = _ff(P); u, v = auv(farm, S_F(P), .055); b = farmc(P)
    for k in range(3): f = np.maximum(f, -np.maximum(np.maximum(np.abs(v - (.168 + k * .010) - .35 * (u + .020)) - .0021, np.abs(u + .020) - .0135), .0100 - b))
    f = groove(f, b, line([(-.050, .150), (.020, .150), (.036, .134)], u, v), .0135, .0013, .0012); f = np.maximum(f, -np.maximum(cmax(np.abs(u + .010) - .0125, np.abs(v - .115) - .0085, .002), .0110 - b)); return np.minimum(f, np.maximum(np.maximum(np.abs(u + .010) - .0105, np.abs(v - .115) - .0065), np.maximum(b - .0126, .009 - b)))
def forec_p(P):
    s = fore_p(S_F(P)).copy(); u, v = auv(farm, S_F(P), .055); b = farmc(P); s[(np.abs(u + .010) < .0130) & (np.abs(v - .115) < .0090) & (b < .0131)] = FRAME; s[(np.abs(np.abs(u + .010) - .0055) < .0030) & (np.abs(v - .115) < .0018) & (b > .0118) & (b < .0131)] = LIGHT; return s
# inner forearm plate: first person looks at the palm side of the left forearm (hand under the handguard), which the soldier's guard leaves open
IPO = [(-.0220, -.2300), (.0220, -.2300), (.0310, -.2140), (.0270, -.0980), (.0170, -.0760), (-.0170, -.0760), (-.0270, -.0980), (-.0310, -.2140)]
IPR = [(-.0140, -.2210), (.0140, -.2210), (.0205, -.2090), (.0175, -.1040), (.0095, -.0880), (-.0095, -.0880), (-.0175, -.1040), (-.0205, -.2090)]
def ipu(P): return np.arctan2(P[:, 0], -P[:, 2]) * .046
def inner_f(P):
    b = farmc(P); u, y = ipu(P), P[:, 1]; o = poly(IPO, u, y); r = poly(IPR, u, y); f = plate(b, o, .0006, .0072, .0024); f = np.minimum(f, plate(b, r, .004, .0112, .0028)); f = groove(f, b, np.abs(o + .0040), .0072, .0009, .0010); f = groove(f, b, np.abs(y + .1530) - .0008, .0112, .0009, .0010); f = groove(f, b, np.abs(y + .1430) - .0008, .0112, .0009, .0010)
    f = np.maximum(f, -np.maximum(cmax(np.abs(u) - .0036, np.abs(y + .1180) - .0190, .0016), .0088 - b)); f = np.minimum(f, np.maximum(cmax(np.abs(u) - .0022, np.abs(y + .1180) - .0174, .0010), np.maximum(b - .0100, .007 - b)))
    for k in range(4): f = np.maximum(f, -np.maximum(cmax(np.abs(y + .1720 + k * .0095) - .0019, np.abs(u) - .0105, .0012), .0090 - b))
    return bolts(f, b, u, y, [(.0245, -.2060), (-.0245, -.2060), (.0208, -.1060), (-.0208, -.1060)], .0072, .0024)
def inner_p(P):
    b = farmc(P); u, y = ipu(P), P[:, 1]; s = np.full(len(P), ARM_B); r = poly(IPR, u, y); s[r < .0004] = ARM_A; s[(r < .0004) & (np.abs(y + .1480) < .0046)] = TRIM; s[(np.abs(u) < .0040) & (np.abs(y + .1180) < .0194) & (b < .0104)] = FRAME; s[(np.abs(u) < .0024) & (np.abs(y + .1180) < .0176) & (b < .0103) & (b > .0086)] = LIGHT
    for k in range(4): s[(np.abs(y + .1720 + k * .0095) < .0021) & (np.abs(u) < .0107) & (b < .0100)] = FRAME
    s[(poly(IPO, u, y) > -.0010) & (b < .0045)] = FRAME; return s
def ustrapc_p(P): return bstrap_p(S_U(P))
B2 = lambda y0, y1, r: ((-r, y0, -r), (r, y1, r))
FPARTS = {   # name: field, paint, bounds, voxel, LOD0 tris, weight rule
    "sleeve": (sleeve_f, sleeve_p, B2(-.70, -.040, .11), .0016, 1500, "arm"), "bstrap": (lambda P: bstrap_f(S_U(P)), ustrapc_p, B2(-.52, -.38, .11), .0014, 170, "LeftUpperArm"),
    "elbow": (onf(elbow_f), lambda P: elbow_p(S_F(P)), B2(-.38, -.22, .10), .0013, 260, "LeftLowerArm"), "estrap": (lambda P: plate(armc(P), np.abs(P[:, 1] - ELY) - .0125, -.001, .0050, .001), sleeve_p, B2(-.33, -.27, .09), .0014, 170, "arm"),
    "fore": (forec_f, forec_p, B2(-.30, -.03, .10), .0010, 1700, "LeftLowerArm"), "inner": (inner_f, inner_p, B2(-.245, -.06, .075), .0008, 1000, "LeftLowerArm"), "fstrap": (lambda P: np.maximum(fstrap_f(S_F(P)), .0015 - poly(IPO, ipu(P), P[:, 1])), lambda P: fstrap_p(S_F(P)), B2(-.16, -.07, .09), .0011, 300, "LeftLowerArm"), "cuff": (cuffc_f, cuffc_p, B2(-.065, -.004, .075), .0008, 1150, "wrist"),
    "glove": (glove_f, glove_p, ((-.055, -.062, -.115), (.10, .20, .035)), .00075, 5000, "hand"), "gstrap": (gstrap_f, gstrap_p, B2(-.010, .018, .055), .0007, 430, "wriststrap"), "bplate": (bplate_f, bplate_p, ((-.04, .004, -.005), (.04, .075, .035)), .00055, 1000, "LeftHand"),
    "knuck": (knuck_f, knuck_p, ((-.05, .055, -.02), (.05, .115, .03)), .0005, 820, "LeftHand"), "fplates": (fplates_f, fplates_p, ((-.055, .02, -.115), (.105, .20, .03)), .0005, 1700, "fplates")}
# ---------------------------------------------------------------- weights (bones without the side prefix)
def wdict(n): return {}
def w_wrist(P, a=-.034, b=.010): return sstep(a, b, P[:, 1])
def w_glove(P):
    """smooth finger weights: which finger by surface distance, which bone by the joint's bisecting plane"""
    n = len(P); D_ = np.stack([fdist(P, fn) for fn in FN], 1); m = np.exp(-np.clip(D_ - D_.min(1, keepdims=True), 0, 1) / .0011); m /= m.sum(1, keepdims=True); out = {}; tot = np.zeros(n, F)
    for k, fn in enumerate(FN):
        q0, l0, r = fbone(P, fn, 0); q1, l1, _ = fbone(P, fn, 1); q2, _, _ = fbone(P, fn, 2); a = sstep(-.009, .013, q0[:, 1]) if fn != "Thumb" else sstep(-.012, .024, q0[:, 1]); a = a * sstep(.016, .004, D_[:, k]) * m[:, k]
        s1 = sstep(-.0060, .0060, (q0[:, 1] - l0 + q1[:, 1]) / 2); s2 = sstep(-.0055, .0055, (q1[:, 1] - l1 + q2[:, 1]) / 2); out[fn + "Proximal"] = a * (1 - s1); out[fn + "Intermediate"] = a * s1 * (1 - s2); out[fn + "Distal"] = a * s1 * s2; tot += a
    h = w_wrist(P); r_ = 1 - tot; out["Hand"] = r_ * h; out["LowerArm"] = r_ * (1 - h); return out
def fweights(rule, P):
    n = len(P)
    if rule == "arm": s = sstep(-.050, .050, P[:, 1] - ELY); return {"UpperArm": 1 - s, "LowerArm": s}
    if rule == "wrist": h = w_wrist(P); return {"LowerArm": 1 - h, "Hand": h}
    if rule == "wriststrap": c = P * 0 + V(0, .0035, 0); h = w_wrist(c); return {"LowerArm": 1 - h, "Hand": h}
    if rule == "hand": return w_glove(P)
    return {rule.replace("Left", ""): np.ones(n, F)}
