# md remake: Tank head: heavy clenched jaw, broken nose, the right half burnt down to the teeth and a lidless eye. q = head space in the size of a normal head: origin at eye level, front -Y, left +X.
HNG = V(0, .006, -.026); GAPE = math.radians(1)
def jq(q):
    y, z = q[:, 1] - HNG[1], q[:, 2] - HNG[2]; c, s = math.cos(GAPE), math.sin(GAPE); return np.stack([q[:, 0], c * y + s * z + HNG[1], -s * y + c * z + HNG[2]], 1).astype(F)
def jw(p): x, y, z = p; y, z = y - HNG[1], z - HNG[2]; c, s = math.cos(GAPE), math.sin(GAPE); return V(x, c * y - s * z + HNG[1], s * y + c * z + HNG[2])
EYC = V(.0320, -.0690, -.0010); EYR = .0118
def skull_soft(q):
    a = ab(q); d = ellipsoid((0, .020, .038), (.0740, .0890, .0740))(q); d = smin(d, ellipsoid((0, -.040, .040), (.0620, .0480, .0480))(q), .030); d = smin(d, ellipsoid((0, .055, .002), (.062, .050, .052))(q), .03)
    d = smin(d, ellipsoid((0, -.030, -.030), (.060, .054, .044))(q), .025)
    d = smin(d, chain(a, [V(.006, -.0930, .0165), V(.026, -.0965, .0200), V(.048, -.0800, .0165), V(.062, -.054, .004)], [.0110, .0128, .0120, .0090], .006), .014)          # heavy brow
    d = smin(d, chain(a, [V(.022, -.080, -.0330), V(.046, -.0720, -.0290), V(.0665, -.0460, -.0225), V(.0735, -.014, -.0180), V(.0715, .010, -.018)], [.0100, .0135, .0125, .0090, .007], .010), .018)          # cheekbone
    d = smin(d, ellipsoid((0, -.068, -.045), (.0360, .0310, .0280))(q), .016)                                                                    # upper jaw
    n = chain(q, [V(0, -.0930, .014), V(.0045, -.1040, -.004), V(-.0010, -.1130, -.0240)], [.0085, .0100, .0105], .004); n = smin(n, ellipsoid((.0140, -.1010, -.0290), (.0098, .0115, .0088))(q), .007); n = smin(n, ellipsoid((-.0140, -.1010, -.0290), (.0098, .0115, .0088))(q), .007); d = smin(d, n, .010)          # flattened, broken nose
    return smax(d, -np.minimum(ellipsoid((.0068, -.1070, -.0375), (.0042, .0075, .0050))(q), ellipsoid((-.0072, -.1070, -.0372), (.0046, .0075, .0054))(q)), .003)
def orbit(q): a = ab(q); d = ellipsoid(EYC + V(-.001, -.016, .0000), (.0200, .0250, .0135))(a); return np.where(q[:, 0] < 0, np.minimum(d, ellipsoid(EYC + V(0, -.012, -.001), (.0225, .0250, .0205))(a)), d)          # right eye: no lids, wide open
def lids(q):
    w = q - EYC; r = np.linalg.norm(w, axis=1); sh = np.abs(r - (EYR + .0014)) - .0017; x = w[:, 0]; t = np.clip(1 - (x / .0125) ** 2, 0, 1); up = .0030 * t ** .6 - .16 * x; lo = -.0050 * t ** .7 - .0004; slit = np.maximum(np.maximum(w[:, 2] - up, lo - w[:, 2]), w[:, 1] + .002); return smax(sh, -slit, .0014)          # left eye: scowling
def mandible(j, k=0):
    a = ab(j); return chain(a, [V(.066, .006, -.028), V(.0665, -.004, -.076), V(.046, -.052, -.102), V(.020, -.088, -.1130), V(0, -.093, -.1140)], [.0110 + k, .0155 + k, .0140 + k, .0145 + k, .0150 + k], .008)
def jawflesh(j):
    a = ab(j); d = mandible(j, .002); d = smin(d, ellipsoid((0, -.052, -.096), (.046, .040, .018))(j), .016); d = smin(d, ellipsoid((0, -.088, -.0850), (.030, .0110, .0170))(j), .012); d = smin(d, ellipsoid((0, -.1010, -.1140), (.021, .0100, .0110))(j), .009)
    return smin(d, capsule(a, V(.0670, -.012, -.030), V(.0655, -.012, -.076), .0140, .0165), .014)
def cheek(q, j):
    a = ab(q); e = capsule(a, V(.0520, -.056, -.036), jw((.0550, -.050, -.076)), .0100, .0100); e = smin(e, capsule(a, V(.062, -.024, -.030), jw((.063, -.018, -.074)), .0120, .0120), .016); return smin(e, capsule(a, V(.040, -.075, -.046), jw((.0440, -.068, -.080)), .0080, .0080), .012)
def tear(q):
    """the right cheek is burnt away back to the chewing muscle; on the left only the corner of the lip"""
    n = noise(q, 60, 4) * .0045 + noise(q, 170, 2) * .0018; j = jq(q); u = -q[:, 1]; v = .5 * (q[:, 2] + j[:, 2]); rt = q[:, 0] < 0; hz = np.where(rt, .0225, .0085) + .0030 * noise(q, 34, 9); back = np.where(rt, .020, .056); w = np.sqrt((np.maximum(back + .030 - u, 0) / .030) ** 2 + ((v + .0640 + np.where(rt, .12, .70) * np.maximum(np.abs(q[:, 0]) - .024, 0)) / hz) ** 2); o = np.maximum((w - 1) * .015, back - u); return np.maximum(np.maximum(o, .0205 - np.abs(q[:, 0])), u - .108) + n
def mouth(q):
    """lips drawn back from clenched teeth"""
    j = jq(q); n = .0014 * noise(q, 150, 6); x = np.abs(q[:, 0]); up = q[:, 2] + .0500 + 6 * np.maximum(x - .016, 0) ** 2; lo = -.0800 - 9 * np.maximum(x - .016, 0) ** 2 - j[:, 2]; return np.maximum(smax(smax(up, lo, .006), x - .0360, .010) + n, q[:, 1] + .010)
def burn(q):
    """right side of the face: signed distance to the burnt patch"""
    w = q - V(-.070, -.060, -.012); return np.linalg.norm(w * V(.95, .75, .72), axis=1) - .047 + .009 * noise(q, 30, 9) + .004 * noise(q, 85, 3)
def scalpwound(q): return np.linalg.norm((q - V(-.066, -.052, -.010)) * V(.9, .8, 1.5), axis=1) - .0185 + .005 * noise(q, 55, 12) + .002 * noise(q, 150, 3)          # cheekbone laid bare
def ear_f(q, sd):
    a = q * V(sd, 1, 1); w = a - V(.0745, .020, -.010); y = w[:, 1] * .966 + w[:, 2] * -.259; z = w[:, 1] * .259 + w[:, 2] * .966; x = w[:, 0] - .14 * np.maximum(y, 0) - .10 * z
    k = np.sqrt((y / .0165) ** 2 + (z / (.0290 - .006 * sstep(0, -.03, z))) ** 2); r = (k - 1) * .0165; rim = np.sqrt((r + .0040) ** 2 + (x - .0032) ** 2) - .0042; dish = np.maximum(np.abs(x + .0006) - .0024, r); d = smin(rim, dish, .005); d = smin(d, ellipsoid((.0008, -.0035, -.0225), (.0046, .0075, .0085))(np.stack([x, y, z], 1)), .004)
    return d if sd > 0 else np.maximum(d, -(np.hypot(y - .004, z - .012) - .0190 + .003 * noise(q, 160)))
def wrinkles(q):
    a = ab(q); h = np.zeros(len(q), F); m = sstep(-.05, -.075, q[:, 1])
    for x0 in (.0050, .0105): h -= .0016 * np.exp(-((a[:, 0] - x0 - .15 * (q[:, 2] - .02)) / .0016) ** 2) * sstep(.004, .010, q[:, 2]) * sstep(.040, .028, q[:, 2]) * m
    nl = line([(.0185, -.026), (.0275, -.038), (.0385, -.056), (.0420, -.076)], a[:, 0], q[:, 2]); h -= .0030 * np.exp(-(nl / .0026) ** 2) * m; h += .0022 * np.exp(-((nl - .0080) / .0050) ** 2) * m
    for z0 in (-.0080, -.0010): h -= .0010 * np.exp(-((q[:, 2] - z0 + .3 * np.abs(q[:, 0])) / .0012) ** 2) * sstep(.012, .006, a[:, 0]) * sstep(-.092, -.10, q[:, 1])
    bag = line([(.0170, -.0140), (.0290, -.0190), (.0440, -.0140)], a[:, 0], q[:, 2]); h -= .0018 * np.exp(-(bag / .0016) ** 2) * m
    b = sstep(.004, -.010, burn(q)); h += b * (.0022 * np.abs(noise(q, 70, 21)) - .0024 * np.exp(-(noise(q, 48, 22) / .10) ** 2)); return h                                     # melted ridges
def headbase(q):
    j = jq(q); d = skull_soft(q); d = smax(d, -orbit(q), .0085); jf = jawflesh(j); d = smin(d, smin(jf, cheek(q, j), .014), .010); return d, j, jf
def head_f(P):
    q = hd(P); d, j, jf = headbase(q); d = d - wrinkles(q); d = np.where(q[:, 0] > .012, np.minimum(d, lids(q)), d)
    cav = smin(ellipsoid((0, -.062, -.0700), (.0385, .043, .0200))(q), ellipsoid((0, -.030, -.066), (.030, .034, .020))(q), .01); d = smax(d, -smin(cav, np.maximum(mouth(q), q[:, 1] + .045), .004), .0045)
    t = tear(q); d = smax(d, -np.maximum(t, -(d + .0150)), .0025); d = smax(d, -np.maximum(scalpwound(q), -(d + .0040)), .0016)
    for sd in (-1, 1): d = smin(d, ear_f(q, sd), .0040)
    return smin(d * HK, neck_f(P), .030)
def masseter_f(P):
    q = hd(P) * V(-1, 1, 1); d = np.full(len(P), 9., F)
    for k in range(6): u = k / 5; d = smin(d, capsule(q, V(.0640 - .001 * k, -.004 - .044 * u, -.0255 - .004 * u), jw((.0640 - .004 * u, .004 - .042 * u, -.080 - .008 * u)), .0058, .0050), .0024)
    return (d - .0008 * np.sin(q[:, 1] * 2300 + 2 * noise(q, 90))) * HK
def arch(up):
    out = []; s = .0
    for k, (w, h, t) in enumerate(((.0108, .0130, .0080), (.0086, .0115, .0074), (.0096, .0140, .0088), (.0088, .0110, .0094), (.0088, .0106, .0098), (.0120, .0096, .0112), (.0116, .0090, .0112)) if up else ((.0076, .0125, .0074), (.0080, .0125, .0076), (.0092, .0150, .0088), (.0088, .0115, .0092), (.0088, .0110, .0096), (.0122, .0096, .0110), (.0118, .0090, .0110))):
        s += w / 2; a = s / .0335; x = .0315 * math.sin(min(a, 1.35)) + max(0, a - 1.35) * .0335 * .10; y = -.0945 + (1 - math.cos(min(a, 1.35))) * .029 + max(0, a - 1.35) * .0335 * .98; out.append((x, y, min(a, 1.45), w, h, t)); s += w / 2 + .0002
    return out
MISS = {(1, 1, 1), (0, -1, 3)}
def teeth_f(P):
    q = hd(P); j = jq(q); d = np.full(len(P), 9., F); rng = np.random.default_rng(8)
    for up in (1, 0):
        Q = q if up else j
        for sd in (-1, 1):
            for k, (x, y, yaw, w, h, t) in enumerate(arch(up)):
                r1, r2, r3 = rng.random(3)
                if (up, sd, k) in MISS: continue
                h2 = h * (.60 if r1 < .14 else .94 + .12 * r2); ax = V(math.cos(yaw), math.sin(yaw), 0) * V(sd, 1, 1); nr = V(math.sin(yaw), -math.cos(yaw), 0) * V(sd, 1, 1); z0 = -.0505 if up else -.0810; dirz = -1 if up else 1; ti = (r3 - .5) * .20
                w_ = Q - V(x * sd, y, z0); u = w_ @ ax; v = w_ @ nr; z = w_[:, 2] * dirz; u = u - ti * z; hw_ = w / 2 * (.80 + .20 * sstep(0, h2 * .7, z)); th = t / 2 * (1 - .55 * sstep(h2 * .1, h2, z) * (1 if k < 3 else .25))
                d = np.minimum(d, smax(smax(np.abs(u) - hw_, np.abs(v) - th, .0026), np.maximum(-z - .004, z - h2 + (.0012 * noise(P, 420, k) + (0 if k != 2 else .26 * np.abs(u)))), .0016))
    return d * HK
def gums_f(P):
    q = hd(P); j = jq(q); d = np.full(len(P), 9., F)
    for up, Q, z0 in ((1, q, -.0480), (0, j, -.0840)):
        a = ab(Q); pts = [V(0, -.0930, z0)] + [V(x * .97, y + .0012, z0) for x, y, *_ in arch(up)]; d = smin(d, chain(a, pts, [.0062] * len(pts), .003), .001)
    d = d - .0007 * np.abs(np.sin(q[:, 0] * 800)); return np.minimum(d, chain(q, [jw((.0, -.020, -.082)), jw((.0, -.072, -.0800))], [.0150, .0130], .006)) * HK
def eyes_f(P): return (np.linalg.norm(ab(hd(P)) - EYC, axis=1) - EYR) * HK
