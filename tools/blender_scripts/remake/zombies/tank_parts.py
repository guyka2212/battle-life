# md remake: Tank part table (fields). f = distance, p = slot per point, lo/hi = box, h = voxel, bone = rigid bone or None for soft weights
def const(s): return lambda P: np.full(len(P), s)
def surfy(x, s, sg):
    """depth of the torso's skin at (x, height), front sg = -1, back sg = +1"""
    ys = np.linspace(.55, -.02, 400) * sg; d = trunk0(np.stack([np.full(400, x), ys, np.full(400, s)], 1).astype(F)); return float(ys[np.argmax(d < 0)])
# ---------------------------------------------------------------- flesh
def neckzone(P, q): return smin(smin(trunk0(q), neck_f(P), .030), arms(P), .055)
def headcut(q): return 1.880 - .050 * np.exp(-(sang(q) / .8) ** 2) - q[:, 2]
def headneck_f(P):
    q = canon(P); d = neckzone(P, q); k = np.linalg.norm(P - HO, axis=1) < .32
    if k.any(): d[k] = smin(head_f(P[k]), d[k], .008)
    return np.maximum(d, headcut(q))
def headneck_p(P):
    q = hd(P); s = np.full(len(P), SKIN); d, j, jf = headbase(q); near = np.linalg.norm(q, axis=1) < .2; t = tear(q); s[(t < .0014) & near] = FLESH; s[(t < .001) & (mandible(j, -.0045) < .0024) & near] = BONE; lip = np.minimum(np.abs(q[:, 2] + .0505), np.abs(j[:, 2] + .0808)); s[(lip < .0070) & (np.abs(q[:, 0]) < .040) & (q[:, 1] < -.060) & (s == SKIN) & near] = FLESH
    s[(q[:, 1] < -.01) & (np.abs(q[:, 0]) < .043) & (q[:, 2] < -.0500) & (j[:, 2] > -.0990) & (d < -.0036)] = GUM; sw = scalpwound(q); s[sw < .0016] = FLESH; s[sw < -.0036] = BONE; return s
def torso_f(P):
    q = canon(P); d = neckzone(P, q); w = hwound(P, q); d = smax(d, -np.maximum(w, -(d + .014)), .006); w2 = bwound(P, q); d = d + .0035 * sstep(.004, -.004, w2) + .0016 * noise(P, 60, 31) * sstep(.006, -.004, w2); d = smin(d, legs(P), .045)
    k = P[:, 0] < -.2
    if k.any(): w3 = swound(P[k]); d[k] = smax(d[k], -np.maximum(w3, -(arm_f(P[k], "R") + .013 + fibres(P[k]))), .004)
    return d
def torso_p(P): q = canon(P); s = np.full(len(P), SKIN); s[(hwound(P, q) < .002) | (bwound(P, q) < .0) | (swound(P) < .0015)] = FLESH; return s
def body_f(P):
    q = canon(P); d = torso_f(P); d = np.maximum(d, np.where((np.abs(q[:, 0]) < .30) & (q[:, 2] > 1.7), -headcut(q) - .006, -9))
    for s in "LR": h = hq(P, s); n = np.linalg.norm(h, axis=1) < .2; d = np.where(n, np.maximum(d, (h[:, 0] + .016) * HS), d)
    return np.maximum(d, .405 - P[:, 2])
def handR_f(P): d = smin(arm_f(P, "R"), hand_f(P, "R"), .016); d = smax(d, -np.maximum(kwound(P), -(hand_f(P, "R") + .0050)), .003); return np.maximum(d, (-.034 - hq(P, "R")[:, 0]) * HS)
def handR_p(P): s = np.full(len(P), SKIN); s[kwound(P) < .0015] = FLESH; return s
# left hand: a work glove with two burst finger tips, over the last of the sleeve
def tips(q): return np.maximum(q[:, 0] - 9, -9)
def bare(q):
    """> 0 beyond the torn glove tips of the first two fingers"""
    o = np.full(len(q), -9., F)
    for k in (0, 1): p, r = fpts(k, "L"); ax = nrm(p[2] - p[1]); w = q - p[1] - (p[2] - p[1]) * .45; o = np.where(np.linalg.norm(q - (p[2] + p[3]) / 2, axis=1) < .034, np.maximum(o, np.where(np.abs(q[:, 1] - p[2][1]) < r * 1.35, w @ ax + .0022 * noise(q, 120, 3 + k), -9)), o)
    return o
def glove_f(P):
    q = hq(P, "L"); g = smin(hand_q(q, "L", .0032) * HS, arm_f(P, "L") - .012 - .020 * sstep(-.01, -.060, q[:, 0]), .016); h = hand_f(P, "L"); d = np.where(bare(q) > 0, np.maximum(h, -9), g); cuff = (-.066 - q[:, 0] + .004 * noise(P, 40, 3)) * HS; d = np.maximum(d, cuff)
    d = smin(d, plate(g, (np.abs(q[:, 0] + .012) - .0105) * HS, -.002, .0045, .003), .003); return np.maximum(d, -np.maximum(arm_f(P, "L") - .008, (q[:, 0] + .050) * HS))
def glove_p(P): return np.where(bare(hq(P, "L")) > 0, SKIN, LEATHER)
# ---------------------------------------------------------------- helmet: high crown, wide brim that drops at the back; a bite is missing over his left eye
def dome(q): e = ellipsoid((0, .014, .038), (.0965, .1190, .0975))(q); a = np.arctan2(q[:, 0], .75 * (q[:, 1] - .014)); r = np.exp(-(q[:, 0] / .0075) ** 2) * .0120 * sstep(.055, .085, q[:, 2]); s_ = np.abs((a / (np.pi / 4) + .5) % 1 - .5) * np.pi / 4 * np.hypot(q[:, 0], q[:, 1] - .014); return e - r - .0042 * np.exp(-(s_ / .0050) ** 2) * sstep(.050, .070, q[:, 2]) + .012 * np.exp(-np.sum(((q - V(-.050, -.060, .115)) / .026) ** 2, 1))
def brimz(q): return .0500 - .42 * np.maximum(q[:, 1] - .050, 0) + 2.2 * np.maximum(np.abs(q[:, 0]) - .095, 0) ** 1.6 - .10 * np.maximum(-q[:, 1] - .095, 0)
def brimo(q): y = q[:, 1] - .030; b = np.where(y < 0, .178, .186); return (np.sqrt((q[:, 0] / .134) ** 2 + (y / b) ** 2) - 1) * .140
def bite(q): return np.linalg.norm((q - V(.105, -.122, .060)) * V(1, 1, .8), axis=1) - .046 + .007 * noise(q, 45, 6) + .003 * noise(q, 130, 7)
def helmet_f(P):
    q = hd(P); e, zb, o = dome(q), brimz(q), brimo(q); w = q[:, 2] - zb; sh = np.maximum(np.maximum(e, -.0060 - e), -w); br = np.maximum(np.maximum(np.abs(w) - .0030, o), -e - .0060); rim = np.sqrt(np.maximum(np.abs(o), 0) ** 2 + w ** 2) - .0052; bd = plate(e, np.abs(w - .0085) - .0050, -.002, .0050, .0015)
    d = smin(smin(sh, br, .006), rim, .003); d = np.minimum(d, bd); ck = np.abs(q[:, 0] - .052 - .35 * (q[:, 1] + .06) - .006 * np.sin(q[:, 2] * 130) - .003 * noise(q, 160)) - .0016 * sstep(.135, .07, q[:, 2]); return np.maximum(np.maximum(d, -bite(q)), -np.maximum(ck, np.maximum(q[:, 1] + .02, .055 - q[:, 2]))) * HK
def shield_f(P):
    q = hd(P); u, v = q[:, 0], q[:, 2] - .1000; e = dome(q); o = np.maximum(np.maximum(np.abs(u) - .0300 - .10 * v, v - .0340 + .25 * np.abs(u)), -.0400 - v + .55 * np.abs(u)); y = q[:, 1] + .1010 - .46 * v - 5 * u * u; d = cmax(o, np.abs(y) - .0026, .0015); return np.minimum(d, np.maximum(np.abs(np.abs(o + .0040) - 0) - .0010, np.maximum(-(y + .0026) - .0012, y))) * HK
def chinq(q): y, z = q[:, 1] - .004, q[:, 2] - .030; return y * .902 - z * .431, -y * .431 - z * .902          # across the strap, along it (0 = under the helmet, .17 = under the chin)
def chin_f(P):
    """one unbroken band on top of the skin: out of the helmet, in front of the ears, under the chin; a steel buckle on his left"""
    q = hd(P); b, s = chinq(q); d0 = smin(headbase(q)[0] * HK, neck_f(P), .020); lim = np.maximum(q[:, 2] - .046, -.165 - q[:, 2]) * HK; d = plate(d0, np.maximum((np.abs(b) - .0080) * HK, lim), -.002, .0055, .0015); return np.minimum(d, plate(d0, np.maximum(np.maximum(np.abs(b) - .0118, np.abs(s - .088) - .0105), -q[:, 0]) * HK, -.002, .0088, .002))
def chin_p(P): q = hd(P); b, s = chinq(q); return np.where((q[:, 0] > 0) & (np.abs(s - .088) < .0108) & (np.abs(np.abs(s - .088) - .0055) > .0018), METAL, CORD)
# ---------------------------------------------------------------- fire boots
def last(q):
    q = q * V(.93, 1, 1); d = smin(capsule(q, V(0, .036, .034), V(.001, .012, .060), .036, .036), capsule(q, V(-.004, -.010, .054), V(-.003, -.110, .033), .037, .0330), .035); d = smin(d, capsule(q, V(.010, .010, .028), V(.013, -.108, .028), .034, .034), .03); return smin(d, ellipsoid((-.001, -.140, .031), (.0430, .044, .0300))(q), .02)
def bootb(P, s): q = ft(P, s); return smin(last(q) * FS, np.maximum(leg_f(P, s) - .016, .09 - P[:, 2]), .050)
def bstop(q): return .0300 + .0080 * sstep(.010, .070, q[:, 1]) + .0040 * sstep(-.150, -.180, q[:, 1])
def bootf(s):
    def f(P):
        q = ft(P, s); x, y, z = q.T; d0 = bootb(P, s); w = P[:, 2]; cr = .0032 * np.exp(-((y + .090 + .10 * np.abs(x)) / .0045) ** 2) + .0030 * np.exp(-((y + .070 + .06 * np.abs(x)) / .0045) ** 2) + .0040 * np.exp(-((w - .205 - .25 * (P[:, 1])) / .011) ** 2) * (y < .02) + .0030 * np.exp(-((w - .245 - .20 * P[:, 1]) / .011) ** 2); d0 = d0 + cr; c = np.maximum(w - .455, (.020 - z) * FS); u = plate(d0, c, -.0070, 0, .002)
        u = smin(u, plate(d0, np.maximum(np.abs(w - .447) - .010, -9), -.004, .0050, .003), .003); u = smin(u, plate(d0, (np.maximum(y + .118 + .004 * np.abs(x) * 0, z - .064)) * FS, -.002, .0040, .003), .002); u = smin(u, plate(d0, np.maximum((np.abs(z - bstop(q) - .0035) - .0040) * FS, -9), -.002, .0042, .002), .002); hl = plate(d0, np.maximum((.030 - y) * FS, np.maximum(w - .190, -9)), -.002, .0032, .002); u = np.minimum(u, hl)
        a = JNT[s + "Kne"]; b = JNT[s + "Ank"]; ct = a + (b - a) * ((a[2] - .430) / (a[2] - b[2])); r_ = .108
        for sg in (-1, 1): e = ct + V(sg * r_, 0, 0); lp = np.sqrt((np.hypot((P[:, 1] - e[1]) * 1.0, (w - .455) * .62) - .026) ** 2 * 1.0 + np.maximum(np.abs(P[:, 0] - e[0]) - .000, 0) ** 2) - .0052; u = np.minimum(u, np.maximum(lp, .425 - w))
        return u
    return f
def bsolef(s):
    def f(P):
        q = ft(P, s); x, y, z = q.T; p = q.copy(); p[:, 2] = .040; o = last(p) - .0050; u = np.clip(z / .03, 0, 1); b = .0110 * sstep(-.135, -.190, y) ** 1.4; d = cmax(o - .0015 * (1 - u), np.maximum(z - bstop(q), b + .0002 - z), .0020); d = np.maximum(d, -np.maximum(last(q) + .0040, .0200 - z)); tr = np.maximum(np.abs(y * 52 % 1 - .5) / 52 - .0034, np.maximum(z - b - .0100, .010 - np.abs(x))); d = np.maximum(d, -np.where(np.abs(y + .022) > .016, tr, 9.)); return np.maximum(d, -np.maximum(np.abs(y + .022) - .015, z - .0085)) * FS          # deep lugs, a step in front of the heel
    return f
# ---------------------------------------------------------------- harness, cylinder, mask, lamp
def straps_f(P): q = canon(P); b = strapb(P, q); return plate(b, strapc(q) + .0006 * np.sin(q[:, 2] * 700), .0205, .0320, .002)
def straps_p(P): return np.full(len(P), CORD)
BKY = surfy(0, BLT, -1) - .036
def belt_f(P):
    q = canon(P); d = plate(trunk0(q), beltc(q), .0215, .0330, .002); u, v, y = q[:, 0] + .004, q[:, 2] - BLT - .004, q[:, 1] - BKY; bk = cmax(cmax(np.abs(u) - .040, np.abs(v) - .036, .010), np.abs(y) - .0090, .003); bk = np.maximum(bk, -cmax(np.maximum(np.abs(u) - .017, np.abs(v) - .015), -.0035 - y * -1 * -1, .001)); sl = [plate(trunk0(q), np.maximum(np.abs(np.abs(q[:, 0]) - x) - .013, np.abs(q[:, 2] - BLT) - .036), .030, .0390, .002) for x in (.120,)][0]; return np.minimum(np.minimum(d, bk), np.where(q[:, 1] < 0, sl, 9))
def belt_p(P): q = canon(P); s = np.full(len(P), CORD); s[(q[:, 1] < 0) & ((np.abs(q[:, 0] + .004) < .0415) & (q[:, 1] < BKY + .0095) | (trunk0(q) > .0334))] = METAL; return s
CA, CB_ = V(.020, .318, 1.215), V(.092, .340, 1.735); CR = .086; CX_ = nrm(CB_ - CA)
def cylc(q): w = q - CA; t = w @ CX_; r = np.linalg.norm(w - t[:, None] * CX_, axis=1); return t, r
CL_ = float(np.linalg.norm(CB_ - CA)); GAU = CA - CX_ * .058 + V(.050, -.004, .0)
def tank_f(P):
    """air cylinder, dented, with valve and gauge at the bottom"""
    q = canon(P); t, r = cylc(q); d = capsule(q, CA + CX_ * CR, CB_ - CX_ * CR, CR, CR); d = d + .010 * np.exp(-np.sum(((q - V(.135, .395, 1.60)) / .040) ** 2, 1)); d = np.minimum(d, np.maximum(r - .026, np.abs(t + .012) - .030)); v = CA - CX_ * .050; d = np.minimum(d, box(q, v, V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), (.085, .045, .040), .006)); d = np.minimum(d, cyl(q, v + V(-.070, 0, 0), V(1, 0, 0), .026, .034, .004) - .0016 * np.cos(np.arctan2(q[:, 1] - v[1], q[:, 2] - v[2]) * 9) * (q[:, 0] < v[0] - .045)); return np.minimum(d, cyl(q, GAU + V(.024, .030, 0), V(.35, 1, .1), .026, .022, .003))
def tank_p(P): q = canon(P); t, r = cylc(q); s = np.full(len(P), METAL); s[(t > .010) & (r > .040)] = SOCK; g = (q - GAU - V(.024, .030, 0)); ax = nrm(V(.35, 1, .1)); h = g @ ax; s[(h > .0095) & (np.linalg.norm(g - h[:, None] * ax, axis=1) < .0215)] = IRIS; return s
def frame_f(P):
    """back plate and the two bands that hold the cylinder"""
    q = canon(P); u = q - (CA + CB_) / 2; sx = u[:, 0] - u[:, 2] * CX_[0] / CX_[2]; o = smax(np.abs(sx) - .105 + .10 * np.abs(u[:, 2] * .3), np.abs(u[:, 2]) - .235, .040); holes = smax(np.abs(np.abs(sx) - .062) - .018, np.abs(np.abs(u[:, 2]) - .110) - .060, .014); d = np.where(q[:, 1] > 0, plate(trunk0(q), np.maximum(o, -holes), .024, .046, .006), 9.); t, r = cylc(q); w = q - CA; near = np.abs(r - CR - .0030) - .0036
    for t0 in (.130, .390): d = np.minimum(d, cmax(near, np.abs(t - t0) - .016, .0015)); c = CA + CX_ * t0; d = np.minimum(d, box(q, c + V(0, -.078, 0), V(1, 0, 0), V(0, 1, 0), CX_, (.080, .060, .030), .004)); d = np.minimum(d, box(q, c + V(.050, .076, 0), V(.8, -.6, 0), V(.6, .8, 0), CX_, (.034, .018, .040), .003))
    return d
_mc = V(-.092, 0, 1.520); MC = V(_mc[0], surfy(_mc[0], 1.52, -1) - .058, _mc[2]); _mf = nrm(V(-.16, -1, -.22)); _mr = nrm(np.cross(_mf, V(.18, 0, 1))); _mu = np.cross(_mr, _mf)          # mask: facing, right, up
def mq(P): w = canon(P) - MC; return np.stack([w @ _mr, w @ _mf, w @ _mu], 1)
def mask_f(P):
    """breathing mask, hanging in front of the chest: rubber rim, scratched window, regulator"""
    m = mq(P); x, y, z = m.T; e = ellipsoid((0, -.022, 0), (.074 , .076, .098))(m * V(1 + 0, 1, 1) + np.stack([0 * x, 0 * x, 0 * x], 1)); wd = .0; sh = np.maximum(np.maximum(e, -.0050 - e), -.016 - y); rim = np.sqrt(np.maximum(np.abs(e + .001), 0) ** 2 + (y + .014) ** 2) - .0115; d = smin(sh, rim, .006); fr = np.maximum(np.abs(e) - .0050, np.abs(lens(m)) - .0055); d = np.minimum(d, fr); n = cyl(m, V(0, .046, -.052), V(0, 1, -.35), .0300, .050, .005); n = np.minimum(n, cyl(m, V(0, .066, -.060), V(0, 1, -.35), .0225, .040, .004)); d = np.minimum(d, n); return np.minimum(d, box(m, V(-.030, .052, -.056), V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), (.050, .026, .024), .004))
def lens(m): x, z = m[:, 0], m[:, 2]; return smax(np.abs(x) - .064, np.maximum(z - .066 - 0 * x, -.022 - z + 3.0 * x * x), .022)
def mask_p(P): m = mq(P); e = ellipsoid((0, -.022, 0), (.074, .076, .098))(m); s = np.full(len(P), SOLE); s[(lens(m) < -.0050) & (m[:, 1] > 0) & (e < .004)] = HAIR; s[(m[:, 1] > .030) & (np.hypot(m[:, 0], (m[:, 2] + .054) * .9) < .034) & (e > .0045) | (np.abs(m[:, 0] + .040) < .018) & (np.abs(m[:, 2] + .056) < .014) & (m[:, 1] > .037)] = METAL; return s
def _hose():
    """from the cylinder valve round his right side, over the belt, up to the mask"""
    a = [CA - CX_ * .050 + V(-.030, .010, .010)]
    for x, s, sg, g in ((-.130, 1.215, 1, .055), (-.215, 1.240, 1, .060)): a.append(V(x, surfy(x, s, sg) + sg * g, s))
    a += [V(-.292, .02, 1.295), V(-.268, -.115, 1.345)]
    for x, s, g in ((-.190, 1.380, .062), (-.130, 1.418, .072)): a.append(V(x, surfy(x, s, -1) - g, s))
    a.append(MC + _mf * .062 + _mu * -.066 + _mr * -.040); a = np.array(a); n = len(a); p = np.concatenate([[2 * a[0] - a[1]], a, [2 * a[-1] - a[-2]]]); return np.array([.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3) for i in range(1, n) for t in np.linspace(0, 1, 7, endpoint=False)] + [a[-1]], F)
HOSE = _hose(); HOSEL = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(HOSE, axis=0), axis=1))])
def hosepar(q):
    b = np.full(len(q), 9., F); L = np.zeros(len(q), F)
    for i in range(len(HOSE) - 1): e = HOSE[i + 1] - HOSE[i]; t = np.clip((q - HOSE[i]) @ e / (e @ e), 0, 1); d = np.linalg.norm(q - HOSE[i] - t[:, None] * e, axis=1); k = d < b; b[k] = d[k]; L[k] = HOSEL[i] + t[k] * (HOSEL[i + 1] - HOSEL[i])
    return b, L
def hose_f(P): d, L = hosepar(canon(P)); return d - .0145 - .0014 * np.sin(L * 520)
LC = V(SX, surfy(SX, 1.590, -1) - .046, 1.590)
def lamp_f(P): q = canon(P) - LC; d = cmax(cmax(np.abs(q[:, 0]) - .030, np.abs(q[:, 2]) - .050, .008), np.abs(q[:, 1]) - .018, .004); d = np.minimum(d, cyl(q, V(0, -.020, .014), V(0, 1, 0), .0225, .016, .003)); d = np.maximum(d, -cyl(q, V(0, -.031, .014), V(0, 1, 0), .0175, .010, .001)); d = np.minimum(d, cmax(np.abs(q[:, 0]) - .018, np.maximum(np.abs(q[:, 2] + .028) - .009, np.abs(q[:, 1] + .018) - .004), .002)); return np.minimum(d, capsule(q, V(.018, 0, .045), V(.018, .002, .088), .0040, .0032))
def lamp_p(P): q = canon(P) - LC; s = np.full(len(P), LINING); s[(np.hypot(q[:, 0], q[:, 2] - .014) < .0172) & (q[:, 1] < -.020)] = IRIS; return s
# ---------------------------------------------------------------- the fire hose wound round the right forearm, its end folded back over the turns with the brass coupling lashed to the outside, clear of the hand
WA_, WB_, WC_ = armframe("R"); D2 = nrm(WC_ - WB_); WO_ = nrm(V(-1, 0, 0) - D2 * D2.dot(V(-1, 0, 0))); WF_ = np.cross(D2, WO_); PIT = .064
def wrapc(P): w = P - WB_; t = w @ D2; a = np.arctan2(w @ WF_, w @ WO_); ph = t / PIT + a / (2 * np.pi); return t, a, ph
WR0, WR1 = 1.15, 5.45; TD = nrm(WO_ * .80 - WF_ * .60)          # outer front of the forearm
def _onarm(t, up): p = WB_ + D2 * t; r = np.linspace(.02, .20, 600); d = arm_f((p + r[:, None] * TD).astype(F), "R"); return (p + TD * (float(r[np.argmax(d > 0)]) + up)).astype(F)
KA = _onarm(.245, .046); KX = nrm(_onarm(.150, .056) - KA)
def wrap_f(P):
    t, a, ph = wrapc(P); u = ph - np.floor(ph); d0 = arm_f(P, "R"); hi = .0085 + .0090 * u + .0035 * np.sin(np.pi * u) + .0010 * noise(P, 40, 2); c = np.maximum(WR0 - ph, ph - WR1) * PIT; g = np.minimum(u, 1 - u) * PIT; hi = hi - .0070 * np.exp(-(g / .0030) ** 2); d = plate(d0, c, -.002, hi, .003)
    q = P * 1.; tl = TAIL; fl = np.full(len(P), 9., F)
    for i in range(3): fl = smin(fl, np.maximum(capsule(P, tl[i], tl[i + 1], .024, .024), np.abs((P - tl[i]) @ TNRM[i]) - .0085), .006)
    return smin(d, fl, .004)
TAIL = [_onarm(.352, .006), _onarm(.325, .022), _onarm(.285, .036), KA + KX * .012]; TNRM = [nrm(np.cross(nrm(b - a), np.cross(TD, D2))) for a, b in zip(TAIL[:-1], TAIL[1:])]
def coup_f(P):
    d = np.minimum(cyl(P, KA + KX * .030, KX, .0300, .050, .004), cyl(P, KA + KX * .070, KX, .0375, .034, .005)); w = P - KA; t = w @ KX; e = nrm(np.cross(KX, V(1, 0, 0))); g = np.cross(KX, e); a = np.arctan2(w @ e, w @ g); r = np.linalg.norm(w - t[:, None] * KX, axis=1); lug = np.maximum(np.maximum(np.abs((a / (np.pi / 2) + .5) % 1 - .5) * np.pi / 2 * r - .0070, r - .0460), np.abs(t - .070) - .012); d = np.minimum(d, np.maximum(lug, .02 - r)); return np.maximum(d, -np.maximum(r - .0245, .050 - t))
# ---------------------------------------------------------------- glowing growths that have burst out of the hump, some on the neck and the torn shoulder
rng_ = np.random.default_rng(41); PU = []
for x, z, r in ((-.030, 1.865, .046), (-.110, 1.830, .040), (-.055, 1.785, .034), (.018, 1.812, .030), (-.085, 1.895, .031), (-.140, 1.880, .023), (.022, 1.880, .024), (-.112, 1.772, .024), (-.010, 1.925, .020)): PU.append((x, z, r * 1.28))
for _ in range(16): o_ = rng_.normal(0, 1, 2); PU.append((-.055 + o_[0] * .060, 1.845 + o_[1] * .048, float(rng_.uniform(.010, .021))))
def _pus():
    out = []
    for x, z, r in PU:
        ys = np.linspace(.46, .0, 300); p = np.concatenate([uncanon((x, y, z)) for y in ys]); d = neckzone(p, canon(p)); i = np.argmax(d < 0)
        if d[i] < 0: out.append((p[i] + (field_n(lambda v: neckzone(v, canon(v)), p[i][None])[0]) * r * .30, r))
    ax = nrm(JNT["RElb"] - JNT["RSho"])
    for t, g, r in ((-.055, -.10, .022), (-.020, -.36, .017), (-.070, .28, .014), (.030, .22, .013), (.055, -.20, .016), (.010, .0, .0125), (-.030, .10, .010)):
        o1 = nrm(np.cross(ax, V(0, 0, 1))); o2 = np.cross(o1, ax); n = nrm(SW - JNT["RSho"] - ax * ax.dot(SW - JNT["RSho"])); b = np.cross(ax, n); p = JNT["RSho"] + ax * (ax.dot(SW - JNT["RSho"]) + t); u = n * math.cos(g * 2) + b * math.sin(g * 2); s = np.linspace(.30, .02, 260); X = p + s[:, None] * u; d = torso_f(X.astype(F)); i = np.argmax(d < 0); out.append((X[i].astype(F) + u * r * .25, r))
    return out
PUL = _pus()
def pus_f(P):
    d = np.full(len(P), 9., F); g = torso_f(P)
    for c, r in PUL: d = smin(d, np.linalg.norm(P - c, axis=1) - r, .0060)
    h = smin(d, g + .0030, .0130); return np.maximum(h, np.maximum(-g - .004, d - .0080))
def pus_p(P):
    s = np.full(len(P), FLESH)
    for c, r in PUL: s[(np.linalg.norm(P - c, axis=1) < r * 1.10)] = PUS
    return s
PARTS = {}
def part(n, f, p, lo, hi, h, bone=None, tris=500, **k): PARTS[n] = dict(f=f, p=p if callable(p) else const(p), lo=lo, hi=hi, h=h, bone=bone, tris=tris, **k)
def bx(c, r): c, r = np.asarray(c, float), np.ones(3) * r; return tuple((c - r).tolist()), tuple((c + r).tolist())
def bc(c, r): return bx(uncanon(c)[0], r)
part("head", headneck_f, headneck_p, (-.30, -.42, 1.76), (.30, .16, 2.20), .0019, None)
part("teeth", teeth_f, TOOTH, *bx(hw(0, -.06, -.070), (.080, .085, .075)), .0008, "Head")
part("gums", gums_f, GUM, *bx(hw(0, -.05, -.075), (.080, .095, .075)), .0013, "Head")
part("eyes", eyes_f, EYE, *bx(hw(0, -.069, 0), (.070, .040, .040)), .0012, "Head")
part("masseter", masseter_f, FLESH, *bx(hw(-.056, -.03, -.055), (.062, .080, .085)), .0011, "Head")
part("helmet", helmet_f, MOSS, *bx(hw(0, .030, .050), (.200, .270, .170)), .0016, "Head")
part("shield", shield_f, LEATHER, *bx(hw(0, -.115, .100), (.065, .060, .070)), .0011, "Head")
part("chin", chin_f, chin_p, *bx(hw(0, -.03, -.06), (.130, .140, .150)), .0013, "Head")
part("body", body_f, torso_p, (-.98, -.42, .38), (.98, .36, 2.06), .0044, None)
part("handR", handR_f, handR_p, *bx(HF["R"][0] + HF["R"][1] * .13, (.17, .21, .22)), .0018, "RightHand")
part("glove", glove_f, glove_p, *bx(HF["L"][0] + HF["L"][1] * .10, (.18, .22, .25)), .0019, "LeftHand")
part("knuckles", knuckles_f, BONE, *bx(HF["R"][0] + HF["R"][1] * .15, (.13, .15, .14)), .0012, "RightHand")
part("nailR", lambda P: nail_f(P, "R"), NAIL, *bx(HF["R"][0] + HF["R"][1] * .15, (.17, .19, .19)), .0010, "RightHand")
part("nailL", lambda P: nail_f(P, "L", (0, 1)), NAIL, *bx(HF["L"][0] + HF["L"][1] * .20, (.20, .20, .20)), .0010, "LeftHand")
for _s, _x in (("L", .22), ("R", -.22)): part("boot" + _s, bootf(_s), SOLE, (_x - .15, -.36, .0), (_x + .15, .16, .50), .0025, None); part("sole" + _s, bsolef(_s), SOLE, (_x - .15, -.36, 0), (_x + .15, .16, .09), .0020, None)
part("straps", straps_f, straps_p, (-.28, -.42, 1.22), (.28, .34, 2.10), .0026, None)
part("belt", belt_f, belt_p, (-.29, -.28, 1.19), (.29, .27, 1.33), .0022, "Spine")
part("tank", tank_f, tank_p, *bc((.05, .33, 1.46), (.19, .22, .38)), .0022, "Chest")
part("frame", frame_f, METAL, *bc((.055, .27, 1.475), (.20, .24, .34)), .0024, "Chest")
part("mask", mask_f, mask_p, *bc(MC, .150), .0015, "Chest")
part("hose", hose_f, CORD, (-.36, -.40, 1.12), (.06, .42, 1.60), .0018, None)
part("lamp", lamp_f, lamp_p, *bc(LC, .100), .0013, "Chest")
part("wrap", wrap_f, TEE, *bx(WB_ + D2 * .22, (.22, .20, .26)), .0021, "RightLowerArm")
part("coupling", coup_f, METAL, *bx(KA + KX * .05, .085), .0013, "RightLowerArm")
part("pus", pus_f, pus_p, (-.52, -.36, 1.62), (.12, .36, 2.10), .0021, None)
