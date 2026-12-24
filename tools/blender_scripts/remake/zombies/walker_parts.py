# md remake: Walker part table (fields). f = distance, p = slot per point, lo/hi = box, h = voxel, bone = rigid bone or None for soft weights
def const(s): return lambda P: np.full(len(P), s)
def head_p(P):
    q = hd(P); s = np.full(len(P), SKIN); d, j, jf = headbase(q); t = tear(q); s[(t < .0014)] = FLESH; s[(t < .001) & (np.minimum(mandible(j, -.0035), 9) < .0022)] = BONE
    m = np.maximum(mouth(q), q[:, 1] + .035); s[(q[:, 1] < -.01) & (np.maximum(np.abs(q[:, 0]) - .036, np.abs(q[:, 2] + .072) - .026) < 0) & (d < -.0042)] = GUM; sw = scalpwound(q); s[sw < .0012] = FLESH; s[sw < -.0035] = BONE
    r = ellipsoid((-.0035, -.1060, -.0265), (.0105, .0230, .0135))(q); s[r < .0012] = FLESH; return s
def torso_f(P):
    q = canon(P); d = torso_skin(P, q); w = wound1(P, q); d0 = trunk0(q); d = smax(d, -smax(w, -(d0 + .034), .008), .005)
    for s in "LR": d = smin(d, arm_f(P, s), .040)
    d = smin(d, np.minimum(leg_f(P, "L"), leg_f(P, "R")), .030); d = smin(d, neck_f(P), .022)
    aw, t, s_, h = awound(P); a_ = arm_f(P, "R"); d = smax(d, -np.maximum(aw, -(a_ + .0115)), .003); return d
def torso_p(P):
    q = canon(P); s = np.full(len(P), SKIN); s[wound1(P, q) < .0015] = FLESH; s[awound(P)[0] < .001] = FLESH; return s
def teetop(q): a = sang(q); return 1.448 - .038 * np.exp(-(a / .8) ** 2) + .010 * sstep(1.4, 2.4, np.abs(a))
def neckzone(P, q): return smin(smin(trunk0(q), neck_f(P), .022), np.minimum(arm_f(P, "L"), arm_f(P, "R")), .040)
def headneck_f(P):
    """face, skull and neck down to just under the undershirt collar"""
    q = canon(P); d = np.full(len(P), 9., F); up = P[:, 2] > 1.40; d[:] = neckzone(P, q); k = np.linalg.norm(P - HO, axis=1) < .24
    if k.any(): d[k] = smin(head_f(P[k]), d[k], .006)
    return np.maximum(d, teetop(q) - .030 - q[:, 2])
def headneck_p(P): s = head_p(P); q = hd(P); s[(q[:, 2] < -.135) | (q[:, 1] > .06)] = SKIN; k = scalpwound(q) < .0012; return s
def body_f(P):
    q = canon(P); d = torso_f(P); d = np.maximum(d, np.where(np.abs(q[:, 0]) < .15, q[:, 2] - teetop(q) + .012, -9))
    for s in "LR": h = hq(P, s); n = np.linalg.norm(h, axis=1) < .2; d = np.where(n, np.maximum(d, h[:, 0] + .016), d)
    return np.maximum(d, np.where(P[:, 0] < 0, .462, .150) - P[:, 2])
def handp_f(s):
    def f(P): d = smin(arm_f(P, s), hand_f(P, s), .012); return np.maximum(d, -.034 - hq(P, s)[:, 0])
    return f
def lowleg_f(P): d = smin(leg_f(P, "R"), foot_f(P, "R"), .014); return np.maximum(d, P[:, 2] - .478)
def toesL_f(P): return np.maximum(foot_f(P - V(0, 0, .0125), "L"), ft(P, "L")[:, 1] + .080)
def forebones_f(P):
    a, b, c = armframe("R"); aw, t, s, h = awound(P); ax = nrm(c - b); o = nrm(V(-1, -.75, 0) - ax * ax.dot(V(-1, -.75, 0))); sd = np.cross(ax, o); d = np.full(len(P), 9., F)
    for w_, r in ((-.0085, .0052), (.0085, .0060)): d = np.minimum(d, capsule(P, b + ax * .06 + o * .012 + sd * w_, c - ax * .03 + o * .007 + sd * w_ * .9, r, r * .9))
    return np.maximum(d, aw - .010)
# ---------------------------------------------------------------- left boot: worn through, the toe has opened
def boot_last(q):
    d = smin(capsule(q, V(0, .034, .034), V(.002, .004, .075), .035, .036), capsule(q, V(-.004, -.008, .058), V(-.004, -.108, .030), .036, .029), .035); d = smin(d, capsule(q, V(.010, .010, .030), V(.013, -.104, .029), .034, .037), .03); d = smin(d, ellipsoid((-.002, -.135, .026), (.043, .043, .024))(q), .02); return smin(d, capsule(q, V(.002, .004, .075), V(.004, .008, .130), .036, .041), .03)
def boot_mouth(P, q): return poly([(-.052, -.21), (.050, -.21), (.044, -.146), (.022, -.126), (-.006, -.121), (-.030, -.130), (-.050, -.142)], q[:, 0], q[:, 1]) + .005 * noise(P, 70, 3) + .003 * noise(P, 190, 6)
def boot_f(P):
    q = ft(P, "L"); d0 = boot_last(q); x, y, z = q.T; cr = .0030 * np.exp(-((y + .095 + .10 * np.abs(x)) / .0035) ** 2) + .0026 * np.exp(-((y + .080 + .06 * np.abs(x)) / .0035) ** 2) + .0022 * np.sin(z * 190 + 3 * noise(P, 30)) * sstep(.075, .10, z); d = d0 + cr
    d = plate(d, np.maximum(np.maximum(-boot_mouth(P, q), .010 - z), z - .128 - .012 * noise(P, 40, 2)), -.0045, 0, .001); up = np.abs(x) - .0125 - .0 * z; ln = np.maximum(np.abs(x) - .0135, np.maximum(.060 - z - .0, y + .0)); d = np.where(np.abs(np.abs(x) - .0145) < .0012, np.maximum(d, np.where((y < .0) & (z > .048) & (y > -.082), -(d0 + .0025) * -1 + .0 - .0, -9)), d)
    d = np.minimum(d, plate(d0, np.maximum(np.abs(z - .116) - .006, y * 0 - 1), -.002, .0032, .0015)); hc = plate(d0, np.maximum(np.maximum(np.abs(x) - .024, .012 - z), np.maximum(z - .078, -y)), -.001, .0022, .001); return np.minimum(d, hc)
def sole_f(P):
    q = ft(P, "L"); x, y, z = q.T; o = poly([(-.036, .058), (-.022, .074), (.022, .074), (.036, .058), (.040, 0), (.048, -.060), (.055, -.110), (.050, -.152), (.022, -.182), (-.022, -.190), (-.048, -.176), (-.054, -.120), (-.036, -.050), (-.034, 0)], x, y); top = .0145 + .010 * sstep(.005, .02, y)*0; d = cmax(o, np.maximum(z - .0145, .0008 - z), .002); d = np.maximum(d, -np.maximum(np.maximum(z - .0065, y + .016), -y - .044)); tr = np.maximum(np.abs(y * 90 % 1 - .5) / 90 - .0022, z - .0040); return np.maximum(d, -np.maximum(tr, np.abs(x) - .036))
def laces_f(P):
    q = ft(P, "L"); d0 = boot_last(q); d = np.full(len(P), 9., F)
    for k in range(5):
        y0 = -.070 + .017 * k; a = np.abs(q[:, 0]); path = np.abs(q[:, 1] - y0 - (.12 if k % 2 else -.10) * q[:, 0]) if k != 2 else np.full(len(P), .1, F); d = np.minimum(d, np.maximum(np.sqrt(path ** 2 + (d0 - .0012) ** 2) - .0021, np.maximum(a - .019, .042 - q[:, 2])))
        for s in (-1, 1): d = np.minimum(d, np.maximum(np.hypot(q[:, 0] - s * .0185, q[:, 1] - y0 - (.12 if k % 2 else -.10) * s * .0185) - .0042, np.maximum(np.abs(d0) - .0022, .042 - q[:, 2])))
    e = chain(q, [V(.014, -.068, .064), V(.034, -.074, .052), V(.052, -.084, .022), V(.060, -.098, .004)], [.0019, .0019, .0019, .0017], .001); return np.minimum(d, e)
def sock_f(P): q = ft(P, "L"); d = foot_f(P, "L"); d = smin(d, leg_f(P, "L"), .014); w = .0016 * np.sin(P[:, 2] * 420 + 4 * noise(P, 25)); return plate(d, np.maximum(np.maximum(P[:, 2] - .172 - .010 * noise(P, 40), .075 - P[:, 2]), -9), .0, .0052 + w, .001)
# ---------------------------------------------------------------- belt, lanyard, wrist pieces, debris, growths
def beltz(q): return q[:, 2] - (1.006 + .010 * np.sin(sang(q) + .6))
def belt_f(P):
    q = canon(P); b = trunk0(q); a = sang(q); z = beltz(q); f = plate(b, np.abs(z) - .0175, .0095, .0150, .0012); f = np.maximum(f, -np.maximum(np.abs(np.abs(z) - .0140) - .0006, .0142 - b))
    for a0 in (.62, -.70, 1.75, -1.85, 3.05): f = np.minimum(f, plate(b, np.maximum(np.abs((a - a0) * .13) - .0065, np.abs(z) - .0245), .0095, .0178, .0010))
    for k in range(4): f = np.maximum(f, -np.maximum(np.hypot((a - .22 - k * .16) * .12, z) - .0022, .012 - b))
    return f
def belt_p(P): q = canon(P); a = sang(q); s = np.full(len(P), LEATHER); m = np.zeros(len(P), bool)
def belt_p(P):
    q = canon(P); a = sang(q); s = np.full(len(P), LEATHER)
    for a0 in (.62, -.70, 1.75, -1.85, 3.05): s[(np.abs((a - a0) * .13) < .0072) & (trunk0(q) > .0152)] = PANTS
    return s
def tail_f(P):
    """loose end of the belt, hanging past the buckle"""
    q = canon(P); b0, z0 = trunk0(V(.050, -.09, .985)[None])[0], 0; p = [uncanon((.030, -.112, 1.004))[0], uncanon((.058, -.114, .985))[0], uncanon((.074, -.112, .945))[0], uncanon((.079, -.110, .890))[0], uncanon((.076, -.112, .840))[0]]; kk = np.linspace(0, 4, 10); p = list(np.stack([curve([0, 1, 2, 3, 4], [float(x[i]) for x in p], kk) for i in range(3)], 1)); d = np.full(len(P), 9., F)
    for a, b in zip(p[:-1], p[1:]): ax = nrm(b - a); n = nrm(V(.55, -.83, 0)); s = np.cross(ax, n); m = (a + b) / 2; w = P - m; t = w @ ax; L = np.linalg.norm(b - a) / 2; d = smin(d, np.maximum(np.maximum(np.abs(t) - L - .001, np.abs(w @ s) - .0160), np.abs(w @ n) - .0024), .0025)
    return d
def buckle_f(P):
    q = canon(P); a = sang(q); u = (a + .02) * .110; z = beltz(q); b = trunk0(q); fr = np.maximum(np.abs(u) - .0245, np.abs(z) - .0245); d = plate(b, np.maximum(fr, -(np.maximum(np.abs(u) - .0170, np.abs(z) - .0172))), .0135, .0205, .0016); return np.minimum(d, plate(b, np.maximum(np.abs(z) - .0021, np.abs(u - .005) - .0190), .0165, .0222, .001))
BDG = uncanon((.022, -.118, 1.190))[0]
def badge_f(P):
    q = P - BDG; n = nrm(V(.10, -.94, -.34)); r = nrm(np.cross(V(.12, 0, 1), n)); u = np.cross(n, r); x, y, z = q @ r, q @ u, q @ n; c = np.abs(P[:, 0]) * 0; d = cmax(cmax(np.abs(x) - .0290, np.abs(y) - .0420, .005), np.abs(z - .003 * np.sin(x * 60)) - .0022, .0008); d = np.maximum(d, -np.maximum(np.maximum(np.abs(x) - .0065, np.abs(y - .0355) - .0018), -9)); return np.minimum(d, cyl(P, BDG + u * .046, n, .0052, .006, .001))
def badge_uv(P): q = P - BDG; n = nrm(V(.10, -.94, -.34)); r = nrm(np.cross(V(.12, 0, 1), n)); return q @ r, q @ np.cross(n, r), q @ n
def cord_f(P):
    q = canon(P); a, s = sang(q), q[:, 2]; b = smin(trunk0(q), neck_f(P), .03) - tee_folds(P); d = np.full(len(P), 9., F); t = np.clip((s - 1.225) / (1.452 - 1.225), 0, 1.4)
    for sd in (-1, 1): x0 = .012 + sd * (.004 + .066 * t ** 1.1); d = np.minimum(d, np.maximum(np.abs(q[:, 0] - x0) - .0052, np.maximum(np.abs(b - .0092) - .0014, np.maximum(1.222 - s, s - 1.462))))
    return np.maximum(d, q[:, 1] + .0)
def watch_f(P):
    h = hq(P, "L"); a, w, i = h.T; b = np.minimum(arm_f(P, "L"), hand_f(P, "L")); z = a + .024; f = plate(smin(arm_f(P, "L"), hand_f(P, "L"), .012), np.abs(z) - .0095, -.001, .0034, .001); c = V(-.024, 0, -.0225); q = h - c; r = np.hypot(q[:, 0], q[:, 1]); cs = cmax(r - .0185, np.abs(q[:, 2]) - .0055, .0015); cs = np.maximum(cs, -np.maximum(r - .0150, q[:, 2] + .0036)); return np.minimum(np.minimum(f, cs), np.maximum(np.hypot(q[:, 1] - .020, q[:, 2]) - .0022, np.abs(q[:, 0]) - .0022))
def watch_p(P): h = hq(P, "L"); q = h - V(-.024, 0, -.0225); r = np.hypot(q[:, 0], q[:, 1]); s = np.full(len(P), LEATHER); s[(r < .0192) & (np.abs(q[:, 2]) < .0062)] = METAL; s[(r < .0148) & (q[:, 2] < 0)] = SOLE; return s
def bandage_f(P):
    h = hq(P, "R"); b = smin(arm_f(P, "R"), hand_f(P, "R"), .012); a = h[:, 0]; t = np.arctan2(h[:, 1], h[:, 2]); ph = (a + .010 + .0060 * t / np.pi + .002 * noise(P, 60)) / .0135; lay = ph % 1; f = plate(b, np.abs(a + .021) - .028 - .004 * noise(P, 90, 3), -.001, .0026 + .0026 * lay, .0008); e = chain(h, [V(-.030, .022, .010), V(-.012, .040, .016), V(.014, .050, .014), V(.040, .052, .022)], [.0055, .0065, .0060, .0030], .002)
    fl = np.maximum(e, np.abs(h @ nrm(V(.2, .5, -.85)) - (V(-.012, .040, .016) @ nrm(V(.2, .5, -.85))) - .003 * np.sin(h[:, 0] * 90)) - .0016); return np.minimum(f, fl)
RB0, RB1 = uncanon((.082, .165, 1.440))[0] + V(.03, .035, .05), uncanon((.052, -.010, 1.335))[0]
def rebar_f(P):
    ax = nrm(RB1 - RB0); q = P - RB0; t = q @ ax; w = q - t[:, None] * ax; r = np.linalg.norm(w, axis=1); s1 = nrm(np.cross(ax, UP)); an = np.arctan2(w @ np.cross(ax, s1), w @ s1); rib = .0014 * (np.abs(((t + .004 * np.sin(an)) / .0115) % 1 - .5) < .16) * (np.abs(np.sin(an)) > .22) + .0010 * (np.abs(np.sin(an)) < .16); d = np.maximum(r - .0072 - rib, np.maximum(-t - .003 * noise(P, 160), t - np.linalg.norm(RB1 - RB0))); B2 = RB0 - ax * 0; return d
def collar_f(P):
    q = canon(P); a, s = sang(q), q[:, 2]; b = neckzone(P, q); aa = np.abs(a); top = 1.492 - .020 * sstep(1.2, .3, aa); low = 1.458 - .016 * np.exp(-((aa - .75) / .25) ** 2) + .003 * noise(P, 70) + 1.2 * np.maximum(np.abs(q[:, 0]) - .088, 0); o = .0200 + .30 * np.maximum(top - s, 0) + .004 * noise(P, 18, 6); f = np.maximum(np.abs(b - o) - .0017, np.maximum(np.maximum(s - top, low - s), (.56 - aa) * .08)); st = np.maximum(np.abs(b - .0175) - .0017, np.maximum(np.maximum(s - top, 1.440 - s), (.46 - aa) * .08)); f = smin(f, st, .003)
    return np.maximum(f, -np.maximum(np.sqrt(((a + 1.2) * .08 / .012) ** 2 + ((s - 1.448) / .026) ** 2) * .012 - .012 + .005 * noise(P, 90, 3), -9))
rng_ = np.random.default_rng(21)
def _onfield(f, p, n, lift=0):
    p = np.asarray(p, F)[None]
    for _ in range(12): p = p - np.asarray(n, F)[None] * (f(p) - lift)[:, None] * .9
    return p[0]
PU = []
for (cx, cz, sp, k) in ((-.150, 1.395, .050, 13), (-.205, 1.300, .034, 7), (-.056, 1.455, .026, 6)):
    for _ in range(k): o_ = rng_.normal(0, 1, 2); r_ = float(rng_.uniform(.0050, .0135) * (1.15 - .25 * np.linalg.norm(o_))); PU.append((cx + o_[0] * sp * .55, cz + o_[1] * sp * .55, max(r_, .0040)))
def _pus():
    out = []
    for x, z, r in PU:
        y = -.35; f = lambda p: neckzone(p, canon(p)); ys = np.linspace(-.36, .02, 191); p = np.stack([np.full(191, x), ys, np.full(191, z)], 1).astype(F); d = f(p); i = np.argmax(d < 0)
        if d[i] < 0: out.append((p[i], r))
    return out
PUL = _pus()
def pus_f(P):
    d = np.full(len(P), 9., F); g = neckzone(P, canon(P))
    for c, r in PUL: d = smin(d, np.linalg.norm(P - c, axis=1) - r, .0035)
    h = smin(d, g + .0020, .0075); return np.maximum(h, np.maximum(-g - .003, d - .0060))
def pus_p(P):
    s = np.full(len(P), FLESH)
    for c, r in PUL: s[(np.linalg.norm(P - c, axis=1) < r * 1.10) & ((P - c)[:, 1] < -r * .15)] = PUS
    return s
def moss_f(P):
    q = canon(P); b = jacket_f(P) - .010; n = fbm(P, 60, 3, 3); a = np.minimum(np.linalg.norm((P - V(.122, -.128, 1.425)) * V(1, .8, 1), axis=1) - .066, np.linalg.norm((P - uncanon((.060, .125, 1.400))[0]) * V(1, 1, .9), axis=1) - .058); m = a + .026 * noise(P, 26, 8) + .004 * noise(P, 80, 2); return smax(b - .0015 - .0125 * np.sqrt(np.clip(-m / .035, 0, 1)) - .0045 * n, smax(m, -b - .006, .003), .006)
PARTS = {}
def part(n, f, p, lo, hi, h, bone=None, tris=500, **k): PARTS[n] = dict(f=f, p=p if callable(p) else const(p), lo=lo, hi=hi, h=h, bone=bone, tris=tris, **k)
part("head", headneck_f, headneck_p, (-.19, -.40, 1.33), (.20, -.02, 1.70), .0014, None, 5200)
part("teeth", teeth_f, TOOTH, (-.06, -.38, 1.43), (.06, -.27, 1.54), .0006, "Head", 1000)
part("gums", gums_f, GUM, (-.06, -.38, 1.42), (.06, -.23, 1.54), .0010, "Head", 360)
part("eyes", eyes_f, EYE, (-.06, -.36, 1.53), (.07, -.30, 1.60), .0010, "Head", 120)
part("jawbone", jawbone_f, BONE, (-.02, -.38, 1.42), (.09, -.24, 1.56), .0010, "Head", 160)
part("masseter", masseter_f, FLESH, (.0, -.38, 1.42), (.10, -.24, 1.56), .0008, "Head", 300)
part("body", body_f, torso_p, (-.50, -.32, .14), (.47, .14, 1.50), .0030, None, 3400)
part("handL", handp_f("L"), SKIN, (.34, -.14, .53), (.52, .12, .82), .0013, "LeftHand", 1500)
part("handR", handp_f("R"), SKIN, (-.58, -.20, .52), (-.38, .07, .82), .0013, "RightHand", 1500)
part("lowleg", lowleg_f, SKIN, (-.20, -.22, 0), (-.04, .09, .48), .0019, None, 1300)
part("toesL", toesL_f, SKIN, (.05, -.20, 0), (.19, -.06, .07), .0014, None, 420)
part("ribs", ribs_f, BONE, (-.02, -.25, 1.08), (.16, .0, 1.32), .0013, None, 420)
part("forebones", forebones_f, BONE, (-.50, -.16, .72), (-.28, .0, 1.08), .0013, "RightLowerArm", 140)
part("nailL", lambda P: nail_f(P, "L"), NAIL, (.34, -.14, .53), (.52, .12, .72), .0007, "LeftHand", 160)
part("nailR", lambda P: nail_f(P, "R"), NAIL, (-.58, -.20, .52), (-.38, .07, .72), .0007, "RightHand", 160)
part("tnailR", lambda P: toenail_f(P, "R"), NAIL, (-.19, -.21, 0), (-.05, -.10, .05), .0008, "RightToes", 90)
part("tnailL", lambda P: toenail_f(P - V(0, 0, .0125), "L"), NAIL, (.05, -.20, 0), (.19, -.09, .05), .0008, "LeftToes", 90)
part("boot", boot_f, LEATHER, (.05, -.20, 0), (.19, .09, .16), .0014, None, 1000)
part("sole", sole_f, SOLE, (.05, -.20, 0), (.19, .10, .04), .0014, None, 260)
part("laces", laces_f, CORD, (.07, -.13, 0), (.20, .04, .12), .0008, None, 420)
part("sock", sock_f, SOCK, (.05, -.08, .06), (.19, .09, .20), .0016, None, 200)
part("belt", belt_f, belt_p, (-.18, -.16, .92), (.18, .16, 1.07), .0016, "Hips", 640)
part("buckle", buckle_f, METAL, (-.05, -.16, .95), (.05, -.05, 1.05), .0011, "Hips", 180)
part("belttail", tail_f, LEATHER, (.0, -.16, .81), (.12, -.05, 1.03), .0012, None, 160)
part("badge", badge_f, METAL, (-.03, -.28, 1.10), (.09, -.12, 1.26), .0010, "Chest", 150)
part("cord", cord_f, CORD, (-.10, -.32, 1.17), (.12, -.12, 1.47), .0011, None, 260)
part("watch", watch_f, watch_p, (.34, -.07, .70), (.46, .06, .82), .0011, "LeftLowerArm", 300)
part("bandage", bandage_f, SOCK, (-.52, -.14, .66), (-.38, .02, .84), .0012, "RightLowerArm", 420)
part("rebar", rebar_f, METAL, (-.0, -.20, 1.24), (.22, .16, 1.56), .0012, "Chest", 200)
part("collar", collar_f, JACKET, (-.16, -.33, 1.32), (.17, .02, 1.53), .0014, None, 520)
part("pus", pus_f, pus_p, (-.28, -.30, 1.20), (.0, -.05, 1.52), .0012, None, 640)
part("moss", moss_f, MOSS, (.0, -.26, 1.28), (.26, .06, 1.52), .0020, None, 420)
