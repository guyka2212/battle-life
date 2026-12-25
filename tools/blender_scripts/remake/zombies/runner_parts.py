# md remake: Runner part table (fields). f = distance, p = slot per point, lo/hi = box, h = voxel, bone = rigid bone or None for soft weights
def const(s): return lambda P: np.full(len(P), s)
def head_p(P):
    q = hd(P); s = np.full(len(P), SKIN); d, j, jf = headbase(q); t = tear(q); s[t < .0014] = FLESH; s[(t < .001) & (mandible(j, -.0035) < .0022)] = BONE
    s[(q[:, 1] < -.01) & (np.abs(q[:, 0]) < .040) & (q[:, 2] < -.0440) & (j[:, 2] > -.1000) & (d < -.0036)] = GUM; lip = np.minimum(np.abs(q[:, 2] + .0470), np.abs(j[:, 2] + .0805)); s[(lip < .0075) & (np.abs(q[:, 0]) < .036) & (q[:, 1] < -.055) & (s == SKIN)] = FLESH      # raw rims where the lips were
    sw = scalpwound(q); s[sw < .0012] = FLESH; s[sw < -.0035] = BONE; nw = nosewound(q); s[nw < .0022] = FLESH; r = np.sqrt((q[:, 0] / .0125) ** 2 + ((q[:, 2] + .0140) / .0190) ** 2); s[(nw < .0026) & (r > .80) & (r < 1.08) & (q[:, 1] < -.080)] = BONE; return s
def necktop(q): a = sang(q); return 1.420 - .030 * np.exp(-(a / .8) ** 2)
def neckzone(P, q): return smin(smin(trunk0(q), neck_f(P), .022), arms(P), .040)
def headneck_f(P):
    """face, skull and neck down to the collarbones"""
    q = canon(P); d = neckzone(P, q); k = np.linalg.norm(P - HO, axis=1) < .26
    if k.any(): d[k] = smin(head_f(P[k]), d[k], .006)
    return np.maximum(d, 1.436 - .020 * np.exp(-(sang(q) / .8) ** 2) - q[:, 2])
def headneck_p(P): s = head_p(P); q = hd(P); s[(q[:, 2] < -.140) | (q[:, 1] > .06)] = SKIN; return s
def torso_f(P):
    q = canon(P); d = torso_skin(P, q); w = wound1(P, q); d0 = trunk0(q); d = smax(d, -smax(w, -(d0 + .034), .008), .005); d = smax(d, -np.maximum(swound(P, q), -(d0 + .0085)), .004)
    for s in "LR": d = smin(d, arm_f(P, s), .040)
    d = smin(d, legs(P), .030); d = smin(d, neck_f(P), .022); return smax(d, -np.maximum(ewound(P), -(arm_f(P, "R") + .0080)), .003)
def torso_p(P): q = canon(P); s = np.full(len(P), SKIN); s[(wound1(P, q) < .0015) | (swound(P, q) < .0012) | (ewound(P) < .001)] = FLESH; return s
def body_f(P):
    q = canon(P); d = torso_f(P); d = np.maximum(d, np.where(np.abs(q[:, 0]) < .14, q[:, 2] - 1.4415 + .020 * np.exp(-(sang(q) / .8) ** 2), -9))
    for s in "LR": h = hq(P, s); n = np.linalg.norm(h, axis=1) < .2; d = np.where(n, np.maximum(d, h[:, 0] + .016), d)
    return np.maximum(d, .455 - P[:, 2])
def handp_f(s):
    def f(P): d = smin(arm_f(P, s), hand_f(P, s), .012); return np.maximum(d, -.034 - hq(P, s)[:, 0])
    return f
def shin(P, s):
    d = smin(leg_f(P, s), foot_f(P, s), .014)
    return smax(d, -np.maximum(lwound(P), -(leg_f(P, "L") + .0125)), .003) if s == "L" else d
def lowleg_f(s): return lambda P: np.maximum(np.maximum(shin(P, s), P[:, 2] - .470), .070 + FZ[s] - P[:, 2])
def lowlegL_p(P): s = np.full(len(P), SKIN); s[lwound(P) < .0014] = FLESH; return s
def toesR_f(P): return np.maximum(foot_f(P, "R"), ft(P, "R")[:, 1] + .080)
# ---------------------------------------------------------------- hair cap (pulled back), headband, tie
TIE = V(.004, .0890, .0900); TAX = nrm(V(.03, .78, .62))
def hairline(q): return poly([(.078, .20), (.0790, .0760), (.0640, .0560), (.0440, .0460), (.0370, .0200), (.0310, -.0060), (.0220, -.0040), (.0160, .0230), (-.0200, .0310), (-.0400, .0100), (-.0420, -.0250), (-.0560, -.0520), (-.20, -.0600), (-.20, .20)], -q[:, 1], q[:, 2]) + .0022 * noise(q, 120, 4) + .003 * noise(q, 45, 2)
def cap_f(P):
    q = hd(P); d = skull_soft(q); w = q - TIE; u = nrm(np.cross(TAX, V(1, 0, 0))); th = np.arctan2(w @ u, w @ V(1, 0, 0)); r = np.linalg.norm(w, axis=1); g = .0009 * np.sin(th * 58 + 5 * noise(q, 28, 3)) + .0006 * np.sin(th * 131 + 4 * noise(q, 40, 6)); hl = hairline(q); t = .0052 - .0040 * sstep(-.012, .0, hl) + .010 * np.exp(-(r / .020) ** 2) + .0016 * noise(q, 26, 8)
    return np.maximum(np.maximum(np.maximum(d - t - g * sstep(0, -.010, hl), hl), -d - .0035), .0035 - scalpwound(q))
def band_f(P): q = hd(P); d = skull_soft(q); zc = .0600 - .10 * (q[:, 1] + .03) + .0025 * np.sin(q[:, 0] * 60); return plate(d, np.abs(q[:, 2] - zc) - .0130 - .0008 * noise(P, 90), .0008, .0088 + .0010 * noise(P, 60, 3) - 20 * (np.abs(q[:, 2] - zc) / 1.) ** 2, .0025)
def tie_f(P): w = hd(P) - TIE - TAX * .012; t = w @ TAX; r = np.linalg.norm(w - t[:, None] * TAX, axis=1); return np.minimum(np.sqrt((r - .0125) ** 2 + (t + .0030) ** 2) - .0036, np.sqrt((r - .0125) ** 2 + (t - .0035) ** 2) - .0034)
# ---------------------------------------------------------------- running shoes: thick pale foam, bright knitted upper; the right toe has burst
def last(q):
    q = q - V(0, 0, .0165); d = smin(capsule(q, V(0, .036, .030), V(.001, .012, .060), .033, .033), capsule(q, V(-.004, -.010, .052), V(-.004, -.106, .025), .034, .0275), .035); d = smin(d, capsule(q, V(.010, .010, .026), V(.013, -.104, .024), .032, .033), .03); return smin(d, ellipsoid((-.004, -.136, .021), (.040, .041, .021))(q), .02)
def sole_o(q): return poly([(-.030, .072), (-.016, .084), (.016, .084), (.031, .072), (.038, .048), (.037, 0), (.046, -.060), (.054, -.110), (.049, -.150), (.026, -.184), (-.020, -.193), (-.045, -.178), (-.052, -.120), (-.038, -.055), (-.031, 0), (-.037, .048)], q[:, 0], q[:, 1])
def stop(q): return .0265 + .012 * sstep(.030, .080, q[:, 1]) - .0045 * sstep(-.06, -.14, q[:, 1]) + .0085 * sstep(-.155, -.195, q[:, 1])
def solef(s):
    def f(P):
        q = ft(P, s); x, y, z = q.T; o = sole_o(q) - .0050 * np.sin(np.clip((z - .002) / .024, 0, 1) * np.pi) * (.6 + .5 * sstep(-.05, .06, y)); bot = .0145 * sstep(-.135, -.195, y) ** 1.3 + .009 * sstep(.055, .088, y); d = cmax(o, np.maximum(z - stop(q), bot + .0004 - z), .0035); d = np.maximum(d, -np.maximum(np.abs(z - .0145 - .10 * np.abs(y + .05) * .3) - .0011, -(o + .0022)))
        tr = np.maximum(np.abs(y * 78 % 1 - .5) / 78 - .0021, z - bot - .0040); d = np.maximum(d, -np.maximum(tr, np.abs(x) - .036)); return np.maximum(d, -np.maximum(np.hypot((y - .036), (z - .0155)) - .0085, 9 * np.zeros(len(P)) + .024 - np.abs(x))) if s == "L" else np.maximum(d, -np.maximum(np.maximum(np.abs(y + .118 - .3 * x) - .0014, z - .012), -.004 - x))
    return f
def toehole(P, q): return poly([(-.056, -.22), (.052, -.22), (.048, -.150), (.026, -.128), (-.004, -.120), (-.030, -.128), (-.052, -.146)], q[:, 0], q[:, 1]) + .005 * noise(P, 70, 3) + .003 * noise(P, 190, 6)
def collar_(q): return q[:, 2] - (.0890 + .012 * sstep(.030, .068, q[:, 1]) - .010 * np.exp(-((q[:, 1] - .010) / .020) ** 2))
def throat(q): return np.maximum(np.abs(q[:, 0]) - (.0135 + .05 * np.maximum(q[:, 1] + .075, 0)), np.maximum(-q[:, 1] - .086, .055 - q[:, 2]))
def upperf(s):
    def f(P):
        q = ft(P, s); d0 = last(q); x, y, z = q.T; cr = .0020 * np.exp(-((y + .098 + .10 * np.abs(x)) / .0035) ** 2) + .0016 * np.exp(-((y + .085 + .06 * np.abs(x)) / .0035) ** 2); d = d0 + cr; c = np.maximum(np.maximum(collar_(q), .018 - z), -throat(q)); c = np.maximum(c, -toehole(P, q)) if s == "R" else c; u = plate(d, c, -.0042, 0, .0012)
        u = smin(u, plate(d, np.maximum(np.abs(collar_(q) + .0045) - .0050, -throat(q)), -.002, .0030, .002), .002); tg = plate(d, np.maximum(np.maximum(np.abs(x) - .021, -y - .088), np.maximum(z - .106, np.maximum(y - .012, .050 - z))), -.0062, -.0022, .001); hc = plate(d, np.maximum(np.maximum(.020 - z, z - .064 - .25 * (y - .04)), .036 - y), -.001, .0022, .0012); gd = plate(d, np.maximum(z - stop(q) - .0065 - .004 * noise(P, 60, 2), np.maximum(.018 - z, y + .06)), -.001, .0018, .001); r = np.minimum(np.minimum(u, tg), hc)
        return np.minimum(r, np.maximum(gd, -toehole(P, q)) if s == "R" else gd)
    return f
def upperp(s):
    def f(P): q = ft(P, s); r = np.full(len(P), LEATHER); r[(last(q) < -.0012) & (throat(q) < .002)] = LINING; return r
    return f
def lacef(s):
    def f(P):
        q = ft(P, s); d0 = last(q); d = np.full(len(P), 9., F); a = np.abs(q[:, 0])
        for k in range(5):
            y0 = -.077 + .0145 * k; hw_ = .0150 + .05 * (y0 + .075); path = np.abs(q[:, 1] - y0 - (.14 if k % 2 else -.12) * q[:, 0]) if (s, k) not in (("R", 1),) else np.full(len(P), .1, F); d = np.minimum(d, np.maximum(np.sqrt((path * .62) ** 2 + (d0 - .0012) ** 2) - .0019, np.maximum(a - hw_ - .004, .042 - q[:, 2])))
        pt = [V(.004, -.018, .098), V(.020, -.030, .100), V(.034, -.040, .086), V(.044, -.052, .060), V(.050, -.066, .036)] if s == "R" else [V(-.002, -.018, .098), V(-.016, -.028, .106), V(-.026, -.022, .098), V(-.014, -.018, .097)]; pt2 = [V(.0, -.018, .098), V(.018, -.030, .106), V(.026, -.022, .098), V(.012, -.018, .097)] if s == "L" else [V(0, -.018, .098), V(-.018, -.034, .096), V(-.036, -.050, .070)]; return np.minimum(d, np.minimum(chain(q, pt, [.0019] * len(pt), .001), chain(q, pt2, [.0019] * len(pt2), .001)))
    return f
def sockf(s):
    def f(P): d = smin(foot_f(P, s), leg_f(P, s), .014); z = P[:, 2] - FZ[s]; w = .0011 * np.sin(z * 520 + 3 * noise(P, 25)) + .0012 * noise(P, 60, 4); return plate(d, np.maximum(z - .126 - .006 * noise(P, 40, 5 + ord(s)) - (.016 * np.abs(noise(P, 22, 6)) if s == "R" else 0), .064 - z), 0, .0040 + w, .001)
    return f
# ---------------------------------------------------------------- waistband with cord, wrist band, phone on the arm
def waist_f(P): q = canon(P); b = trunk0(q); z = q[:, 2] - 1.012 - .004 * np.sin(sang(q) + .6); return plate(b, np.abs(z) - .0175, .004, .0125 + .0011 * np.sin(sang(q) * 62) * (np.abs(z) < .013), .0015)
def draw_f(P):
    q = canon(P); b = trunk0(q); d = np.full(len(P), 9., F)
    for sd, L_ in ((-1, .058), (1, .082)):
        p = [V(sd * .004, -.118, 1.010), V(sd * .014, -.126, 1.000), V(sd * (.020 + .004 * L_), -.128, 1.000 - L_ * .5), V(sd * (.018 + .10 * L_), -.126, 1.000 - L_)]; g = [uncanon(x)[0] for x in p]; d = np.minimum(d, chain(P, g, [.0026, .0025, .0025, .0025], .001)); d = np.minimum(d, np.linalg.norm(P - g[-1], axis=1) - .0040)
    return np.minimum(d, np.linalg.norm((P - uncanon((0, -.1185, 1.0085))[0]) * V(.8, 1, 1.1), axis=1) - .0062)
def wband_f(P): h = hq(P, "L"); b = smin(arm_f(P, "L"), hand_f(P, "L"), .012); return plate(b, np.abs(h[:, 0] + .052) - .030, -.001, .0074 + .0012 * noise(P, 70, 3) - 3.4 * np.maximum(np.abs(h[:, 0] + .052) - .016, 0) ** 1.5, .003)
def armat(P):
    """coordinates round the left upper arm: t along, angle (0 = outside), distance"""
    a, b, c = armframe("L"); ax = nrm(b - a); o = nrm(V(.88, -.48, 0) - ax * ax.dot(V(.88, -.48, 0))); s = np.cross(ax, o); q = P - a; return q @ ax, q @ s, q @ o, ax, s, o
def aband_f(P): t, s, o, *_ = armat(P); return plate(arm_f(P, "L"), np.abs(t - .172 + .02 * s) - .0150, -.001, .0034, .001)
PHC = .172
def phone_f(P):
    t, s, o, *_ = armat(P); c = JNT["LSho"]; g = .0505; d = cmax(smax(np.abs(s) - .0320, np.abs(t - PHC) - .0640, .010), np.abs(o - g) - .0052, .0018); scr = np.maximum(np.maximum(np.abs(s) - .0275, np.abs(t - PHC) - .0555), g + .0044 - o); d = np.maximum(d, -scr); cr = np.minimum(np.abs(s - .010 + .5 * (t - .150)), np.abs(s + .008 - .9 * (t - .150))) - .0004; return np.minimum(d, plate(arm_f(P, "L"), np.maximum(np.abs(t - PHC) - .050, np.where(o > 0, np.abs(s) - .022, 9)), -.001, .016, .002))
def phone_p(P): t, s, o, *_ = armat(P); r = np.full(len(P), LINING); r[(np.abs(s) < .0272) & (np.abs(t - PHC) < .0552) & (o > .0530)] = METAL; return r
def cable_f(P):
    a = JNT["LSho"]; t, s, o, ax, sv, ov = armat(P); g = lambda t_, s_, o_: a + ax * t_ + sv * s_ + ov * o_; pt = [g(.110, .0, .050), g(.094, .012, .062), g(.100, .032, .066), g(.140, .046, .062), g(.200, .050, .058), g(.236, .046, .054)]; d = chain(P, pt, [.0017] * 6, .001); return np.minimum(d, ellipsoid(pt[-1], (.0046, .0046, .0075))(P))
# ---------------------------------------------------------------- glowing cysts along the backbone, the neck and the right shoulder
rng_ = np.random.default_rng(33); PU = []
for k, (z, h) in enumerate(VTB):
    for sd in (-1, 1):
        if (k * 5 + sd) % 3 != 0: PU.append((sd * rng_.uniform(.017, .036), .16, z + rng_.uniform(-.012, .012), float(rng_.uniform(.0055, .0105))))
for _ in range(15): o_ = rng_.normal(0, 1, 2); PU.append((-.112 + o_[0] * .018, .16, 1.405 + o_[1] * .020, float(rng_.uniform(.0045, .0110))))
for _ in range(7): o_ = rng_.normal(0, 1, 2); PU.append((-.040 + o_[0] * .012, .16, 1.462 + o_[1] * .018, float(rng_.uniform(.0045, .0085))))
def _pus():
    out = []
    for x, y, z, r in PU:
        n = 220; ys = np.linspace(.19, -.02, n); p = np.concatenate([uncanon((x, yy, z)) for yy in ys]); d = neckzone(p, canon(p)); i = np.argmax(d < 0)
        if d[i] < 0: out.append((p[i], r))
    return out
PUL = _pus()
def pus_f(P):
    d = np.full(len(P), 9., F); g = neckzone(P, canon(P))
    for c, r in PUL: k = np.linalg.norm(P - c, axis=1); d = smin(d, k - r, .0035)
    h = smin(d, g + .0020, .0075); return np.maximum(h, np.maximum(-g - .003, d - .0050))
def pus_p(P):
    s = np.full(len(P), FLESH); g = neckzone(P, canon(P))
    for c, r in PUL: s[(np.linalg.norm(P - c, axis=1) < r * 1.10) & (g > r * .15)] = PUS
    return s
PARTS = {}
def part(n, f, p, lo, hi, h, bone=None, tris=500, **k): PARTS[n] = dict(f=f, p=p if callable(p) else const(p), lo=lo, hi=hi, h=h, bone=bone, tris=tris, **k)
def bx(c, r): c, r = np.asarray(c, float), np.ones(3) * r; return tuple((c - r).tolist()), tuple((c + r).tolist())
part("head", headneck_f, headneck_p, (-.17, -.38, 1.38), (.17, .04, 1.76), .0014, None, 5200)
part("teeth", teeth_f, TOOTH, *bx(hw(0, -.06, -.070), (.060, .065, .060)), .0006, "Head", 1000)
part("gums", gums_f, GUM, *bx(hw(0, -.05, -.075), (.060, .080, .065)), .0010, "Head", 360)
part("eyes", eyes_f, EYE, *bx(hw(0, -.066, 0), (.062, .035, .035)), .0010, "Head", 120)
part("jawbone", jawbone_f, BONE, *bx(hw(0, -.03, -.090), (.090, .085, .085)), .0010, "Head", 220)
part("masseter", masseter_f, FLESH, *bx(hw(-.05, -.03, -.06), (.050, .070, .070)), .0008, "Head", 300)
part("cap", cap_f, HAIR, *bx(hw(0, .02, .045), (.100, .130, .125)), .0011, "Head", 900)
part("band", band_f, SOCK, *bx(hw(0, .01, .060), (.095, .120, .050)), .0012, "Head", 420)
part("tie", tie_f, CORD, *bx(hw(*(TIE + TAX * .012)), .030), .0009, "Head", 130)
part("body", body_f, torso_p, (-.45, -.32, .44), (.46, .24, 1.56), .0030, None, 3400)
part("handL", handp_f("L"), SKIN, (.34, .02, .55), (.60, .34, .89), .0013, "LeftHand", 1500)
part("handR", handp_f("R"), SKIN, (-.59, .04, .55), (-.33, .38, .89), .0013, "RightHand", 1500)
part("lowlegL", lowleg_f("L"), lowlegL_p, (.03, -.24, .06), (.19, .09, .48), .0017, None, 1100)
part("lowlegR", lowleg_f("R"), SKIN, (-.19, -.21, .05), (-.03, .13, .48), .0019, None, 900)
part("toesR", toesR_f, SKIN, (-.19, -.21, 0), (-.05, -.06, .08), .0013, None, 420)
part("ribs", ribs_f, BONE, (-.17, -.24, 1.10), (.02, .04, 1.36), .0013, None, 420)
part("spine", spine_f, BONE, (-.03, -.10, 1.08), (.03, .20, 1.56), .0012, None, 560)
part("spur", spur_f, BONE, *bx((SPUR[0] + SPUR[1]) / 2, .085), .0011, "RightLowerArm", 200)
part("tibia", tibia_f, BONE, (.06, -.19, .12), (.16, -.02, .48), .0013, "LeftLowerLeg", 150)
part("nailL", lambda P: nail_f(P, "L"), NAIL, (.34, .02, .55), (.60, .34, .80), .0007, "LeftHand", 200)
part("nailR", lambda P: nail_f(P, "R"), NAIL, (-.59, .04, .55), (-.33, .38, .80), .0007, "RightHand", 200)
part("tnailR", lambda P: toenail_f(P, "R"), NAIL, (-.19, -.21, 0), (-.05, -.09, .07), .0008, "RightToes", 90)
for _s, _lo, _hi in (("L", (.04, -.25, 0), (.19, .08, .14)), ("R", (-.19, -.21, 0), (-.04, .13, .13))):
    part("upper" + _s, upperf(_s), upperp(_s), _lo, _hi, .0013, None, 900); part("sole" + _s, solef(_s), SOLE, _lo, (_hi[0], _hi[1], .06), .0013, None, 420); part("lace" + _s, lacef(_s), CORD, _lo, _hi, .0008, None, 380); part("sock" + _s, sockf(_s), SOCK, _lo, (_hi[0], _hi[1], .19), .0014, None, 260)
part("waist", waist_f, CORD, (-.18, -.17, .97), (.18, .17, 1.10), .0016, "Hips", 420)
part("draw", draw_f, CORD, (-.05, -.18, .88), (.05, -.05, 1.07), .0010, "Hips", 200)
part("wband", wband_f, SOCK, *bx(JNT["LWri"] - HF["L"][1] * .052, .075), .0013, "LeftLowerArm", 260)
part("aband", aband_f, LINING, *bx((JNT["LSho"] + JNT["LElb"]) / 2, .085), .0013, "LeftUpperArm", 180)
part("phone", phone_f, phone_p, *bx((JNT["LSho"] + JNT["LElb"]) / 2 + V(.04, -.02, 0), .110), .0011, "LeftUpperArm", 260)
part("cable", cable_f, CORD, *bx((JNT["LSho"] + JNT["LElb"]) / 2 + V(.04, -.02, 0), .125), .0008, "LeftUpperArm", 150)
part("pus", pus_f, pus_p, (-.20, -.27, 1.08), (.07, .16, 1.58), .0012, None, 700)
