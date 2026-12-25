# md remake: Runner head: screaming jaw, no lips, no nose, no eyelids to speak of. q = head space: origin at eye level, front -Y, left +X, metres. Jaw parts are modelled closed and swung open on the hinge.
HNG = V(0, .004, -.026); GAPE = math.radians(27)
def jq(q):
    y, z = q[:, 1] - HNG[1], q[:, 2] - HNG[2]; c, s = math.cos(GAPE), math.sin(GAPE); return np.stack([q[:, 0] - .06 * np.minimum(z, 0) * 0, c * y + s * z + HNG[1], -s * y + c * z + HNG[2]], 1).astype(F)
def jw(p): x, y, z = p; y, z = y - HNG[1], z - HNG[2]; c, s = math.cos(GAPE), math.sin(GAPE); return V(x, c * y - s * z + HNG[1], s * y + c * z + HNG[2])
EYC = V(.0312, -.0660, .0000); EYR = .0116
def skull_soft(q):
    """cranium + upper face, skin stretched over bone"""
    a = ab(q); d = ellipsoid((0, .020, .040), (.0725, .0890, .0745))(q); d = smin(d, ellipsoid((0, -.040, .044), (.0560, .0480, .0520))(q), .030); d = smin(d, ellipsoid((0, .055, .005), (.055, .048, .050))(q), .03)
    d = smin(d, ellipsoid((0, -.030, -.030), (.052, .052, .042))(q), .025)
    d = smax(d, -ellipsoid((.088, -.042, .014), (.026, .034, .036))(a), .022)                                                                   # hollow temples
    d = smin(d, chain(a, [V(.008, -.0885, .0160), V(.026, -.0890, .0215), V(.046, -.0720, .0170), V(.056, -.052, .003)], [.0090, .0100, .0088, .0070], .006), .013)          # brow
    d = smin(d, chain(a, [V(.020, -.078, -.0330), V(.042, -.0690, -.0285), V(.0585, -.0450, -.0215), V(.0655, -.016, -.0170), V(.0655, .008, -.018)], [.0070, .0098, .0092, .0066, .006], .010), .016)          # cheekbone and arch
    d = smin(d, ellipsoid((0, -.066, -.044), (.0300, .0300, .0260))(q), .014)                                                                    # upper jaw
    d = smin(d, chain(q, [V(0, -.0890, .016), V(.0004, -.0975, -.002), V(.001, -.1065, -.0190)], [.0068, .0066, .0070], .004), .010)              # nose bridge
    d = smin(d, ellipsoid((.0105, -.0975, -.0235), (.0072, .0100, .0072))(q), .007); d = smin(d, ellipsoid((.001, -.108, -.0215), (.0078, .0070, .0065))(q), .006)
    return d
def orbit(q): a = ab(q); return smin(ellipsoid(EYC + V(-.001, -.014, .0000), (.0215, .0250, .0172))(a), ellipsoid(EYC + V(-.010, -.012, -.005), (.012, .020, .011))(a), .008)
def lids(q):
    """thin, drooping eyelids round the eyeball; the left one hangs lower"""
    a = ab(q); L = q[:, 0] > 0; w = a - EYC; r = np.linalg.norm(w, axis=1); sh = np.abs(r - (EYR + .0010)) - .0013; x = w[:, 0]; t = np.clip(1 - (x / .0118) ** 2, 0, 1)
    up = np.where(L, .0066, .0058) * t ** .6; lo = -np.where(L, .0056, .0062) * t ** .7 - .0004; slit = np.maximum(w[:, 2] - up - .0006 * x / .01, lo - w[:, 2]); slit = np.maximum(slit, w[:, 1] + .002); return smax(sh, -slit, .0012)
def mandible(j, k=0):
    a = ab(j); d = chain(a, [V(.060, .004, -.028), V(.0555, -.004, -.072), V(.036, -.050, -.094), V(.013, -.080, -.1045), V(0, -.084, -.1050)], [.0095 + k, .0115 + k, .0110 + k, .0115 + k, .0120 + k], .008); return d
def jawflesh(j):
    a = ab(j); d = mandible(j, .001); d = smin(d, ellipsoid((0, -.052, -.090), (.035, .036, .013))(j), .016); d = smin(d, ellipsoid((0, -.084, -.0800), (.022, .0090, .0150))(j), .012); d = smin(d, ellipsoid((0, -.0905, -.1040), (.014, .0085, .0095))(j), .009)
    d = smin(d, capsule(a, V(.0565, -.010, -.030), V(.0535, -.012, -.070), .0095, .0110), .012); return d                                          # chewing muscle
def cheek(q, j):
    """skin stretched between cheekbone and jaw; sucked in behind the teeth"""
    a = ab(q); b = [V(.0480, -.052, -.034), jw((.0475, -.044, -.070))]; e = capsule(a, b[0], b[1], .0062, .0062); e = smin(e, capsule(a, V(.055, -.020, -.030), jw((.053, -.016, -.070)), .0085, .0085), .016); e = smin(e, capsule(a, V(.036, -.071, -.044), jw((.0370, -.062, -.074)), .0046, .0046), .012); return e
def tear(q):
    """both corners of the mouth are split open, the right one back to the chewing muscle"""
    n = noise(q, 70, 4) * .0036 + noise(q, 190, 2) * .0016; j = jq(q); u = -q[:, 1]; v = .5 * (q[:, 2] + j[:, 2]); rt = q[:, 0] < 0; hz = np.where(rt, .0165, .0110) + .0020 * noise(q, 40, 9); back = np.where(rt, .020, .044); w = np.sqrt((np.maximum(back + .030 - u, 0) / .030) ** 2 + ((v + .0635) / hz) ** 2); gap = np.maximum(q[:, 2] + .0470, -.0800 - j[:, 2]); o = np.maximum(np.minimum((w - 1) * .013, np.maximum(gap + .004, back + .012 - u)), back - u)
    return np.maximum(np.maximum(o, .0205 - np.abs(q[:, 0])), u - .100) + n
def mouth(q):
    """the opening itself: upper edge follows the skull, lower edge the jaw"""
    j = jq(q); n = .0014 * noise(q, 150, 6); x = np.abs(q[:, 0] - .001); up = q[:, 2] + .0462 + 7 * np.maximum(x - .014, 0) ** 2; lo = -.0800 - 5 * np.maximum(x - .014, 0) ** 2 * -1 - j[:, 2]; return np.maximum(smax(smax(up, lo, .006), x - .0345, .010) + n, q[:, 1] + .010)
def scalpwound(q):
    """skin peeled off the right side of the skull"""
    w = q - V(.030, -.030, .112); return np.linalg.norm(w * V(.80, .72, .8), axis=1) - .0270 + .0045 * noise(q, 60, 9) + .002 * noise(q, 150, 3)
def nosewound(q):
    """bitten off flat; behind it the open nasal cavity with its dividing wall"""
    n = .0016 * noise(q, 120, 8); cut = np.maximum(q[:, 1] + .0905 + .10 * (q[:, 2] + .02) + n, (np.sqrt((q[:, 0] / .0190) ** 2 + ((q[:, 2] + .0165) / .0225) ** 2) - 1) * .016)
    half = .0098 * np.clip((.0020 - q[:, 2]) / .026, .05, 1) ** .7; cav = np.maximum(np.maximum(np.abs(q[:, 0]) - half, np.maximum(q[:, 2] - .0020, -.0325 - q[:, 2])), np.maximum(q[:, 1] + .062, .0011 - np.abs(q[:, 0] - .0006))); return np.minimum(cut, cav + .3 * n)
def ear_f(q, sd):
    a = q * V(sd, 1, 1); w = a - V(.0695, .018, -.008); y = w[:, 1] * .966 + w[:, 2] * -.259; z = w[:, 1] * .259 + w[:, 2] * .966; x = w[:, 0] - .20 * np.maximum(y, 0) - .10 * z
    k = np.sqrt((y / .0165) ** 2 + ((z - .002 * 0) / (.0300 - .006 * sstep(0, -.03, z))) ** 2); r = (k - 1) * .0165; rim = np.sqrt((r + .0030) ** 2 + (x - .0032) ** 2) - .0030; dish = np.maximum(np.abs(x + .0006) - .0018, r); d = smin(rim, dish, .004)
    k2 = np.sqrt(((y + .001) / .0090) ** 2 + ((z + .001) / .0170) ** 2); d = smin(d, np.maximum(np.sqrt(((k2 - 1) * .0090) ** 2 + (x - .0018) ** 2) - .0021, -y - .008), .003); d = smin(d, ellipsoid((.0008, -.0035, -.0235), (.0036, .0065, .0075))(np.stack([x, y, z], 1)), .004)
    if sd > 0: d = np.maximum(d, -(np.hypot(y - .012, z - .021) - .0130 + .002 * noise(q, 200)))                                                                  # bitten off
    return d
def wrinkles(q):
    a = ab(q); h = np.zeros(len(q), F); m = sstep(-.05, -.075, q[:, 1]); z = q[:, 2] + .010 * np.exp(-(q[:, 0] / .016) ** 2) * -.4 + .0016 * noise(q, 60, 5)
    for i, z0 in enumerate((.041, .0510, .0610)): h -= (.0008 - .0001 * i) * np.exp(-((z - z0) / .0015) ** 2) * m * sstep(.050, .030, a[:, 0])
    for x0 in (.0055, .0105): h -= .0009 * np.exp(-((a[:, 0] - x0 - .10 * (q[:, 2] - .02)) / .0013) ** 2) * sstep(.006, .012, q[:, 2]) * sstep(.038, .028, q[:, 2]) * m
    nl = line([(.0155, -.020), (.0225, -.034), (.0315, -.050), (.0350, -.066)], a[:, 0], q[:, 2]); h -= .0024 * np.exp(-(nl / .0022) ** 2) * m; h += .0018 * np.exp(-((nl - .0065) / .0045) ** 2) * m
    bag = line([(.0170, -.0140), (.0280, -.0185), (.0420, -.0140)], a[:, 0], q[:, 2]); h -= .0016 * np.exp(-(bag / .0014) ** 2) * m
    for t in (-.5, 0, .55): c = line([(.0475, .001 + t * .004), (.0600, .003 + t * .020)], a[:, 0], q[:, 2]); h -= .0008 * np.exp(-(c / .0010) ** 2) * sstep(-.028, -.036, q[:, 1])
    ch = sstep(.026, .040, a[:, 0]) * sstep(-.028, -.040, q[:, 2]) * sstep(-.115, -.090, q[:, 2]) * sstep(.0, -.02, q[:, 1]); h -= .0013 * ch * np.abs(np.sin((q[:, 1] * 1.0 + .35 * q[:, 2]) * 520 + 3 * noise(q, 40, 3))) ** 3           # stretched folds in the cheek
    return h
def headbase(q):
    j = jq(q); d = skull_soft(q); d = smax(d, -orbit(q), .0085); jf = jawflesh(j); d = smin(d, smin(jf, cheek(q, j), .012), .010); return d, j, jf
def head_f(P):
    q = hd(P); d, j, jf = headbase(q); d = d - wrinkles(q)
    cav = smin(ellipsoid((0, -.058, -.0730), (.0325, .042, .0225))(q), ellipsoid((0, -.030, -.066), (.026, .034, .020))(q), .01); d = smax(d, -smin(cav, np.maximum(mouth(q), q[:, 1] + .045), .004), .0045)
    d = smax(d, -nosewound(q), .0022)                                                                                                                # the nose is gone
    t = tear(q); d = smax(d, -np.maximum(t, -(d + .0115)), .0022); d = np.minimum(d, lids(q)); d = smax(d, -np.maximum(scalpwound(q), -(d + .0030)), .0014)
    for sd in (-1, 1): d = smin(d, ear_f(q, sd), .0035)
    nk = neck_f(P); d = smin(d, nk, .018); return d
def headp_masks(P):
    q = hd(P); return dict(q=q, tear=tear(q), scalp=scalpwound(q), mouth=mouth(q))
def jawbone_f(P):
    """bare jawbone and chewing muscle inside the torn cheek"""
    q = hd(P); j = jq(q); b = mandible(j, -.0035); t = j; return np.maximum(b, .012 - np.abs(q[:, 0]))
def masseter_f(P):
    q = hd(P) * V(-1, 1, 1); j = jq(q); d = np.full(len(P), 9., F)
    for k in range(5): u = k / 4; d = smin(d, capsule(q, V(.0565 - .001 * k, -.004 - .036 * u, -.0235 - .004 * u), jw((.0535, .004 - .034 * u, -.076 - .006 * u)), .0044, .0036), .0022)
    d = smin(d, chain(q, [V(.0440, -.052, -.036), jw((.0445, -.050, -.075))], [.0026, .0022]), .002); d = smin(d, chain(q, [V(.0395, -.060, -.041), jw((.0420, -.056, -.078))], [.0019, .0016]), .001)      # strands
    return d - .0007 * np.sin(q[:, 1] * 2600 + 2 * noise(q, 90))
def arch(n, upper):
    """tooth positions on the dental arch: x, y, half width, height, thickness"""
    out = []; s = .0
    for k, (w, h, t) in enumerate(((.0084, .0115, .0066), (.0068, .0100, .0060), (.0076, .0125, .0072), (.0070, .0092, .0078), (.0070, .0088, .0082), (.0098, .0080, .0098), (.0096, .0076, .0098)) if upper else ((.0056, .0098, .0058), (.0060, .0098, .0060), (.0070, .0115, .0070), (.0070, .0092, .0075), (.0070, .0088, .0080), (.0104, .0080, .0096), (.0100, .0076, .0096))):
        s += w / 2; a = s / .0285; x = .0265 * math.sin(min(a, 1.35)) + max(0, a - 1.35) * .0285 * .10; y = -.0895 + (1 - math.cos(min(a, 1.35))) * .026 + max(0, a - 1.35) * .0285 * .98; yaw = min(a, 1.45); out.append((x, y, yaw, w, h * (1.22 if k in (2,) else 1.10), t)); s += w / 2 + .0002
    return out
MISS = {(1, -1, 1), (0, 1, 1), (0, -1, 4)}                          # (upper, side, index) missing; others are chipped below
def teeth_f(P):
    q = hd(P); j = jq(q); d = np.full(len(P), 9., F); rng = np.random.default_rng(5)
    for up in (1, 0):
        Q = q if up else j
        for sd in (-1, 1):
            for k, (x, y, yaw, w, h, t) in enumerate(arch(0, up)):
                r1, r2, r3 = rng.random(3)
                if (up, sd, k) in MISS: continue
                h2 = h * (.55 if r1 < .16 else .92 + .16 * r2); ax = V(math.cos(yaw), math.sin(yaw), 0) * V(sd, 1, 1); nr = V(math.sin(yaw), -math.cos(yaw), 0) * V(sd, 1, 1); z0 = -.0500 if up else -.0775; dirz = -1 if up else 1; ti = (r3 - .5) * .28
                w_ = Q - V(x * sd, y, z0); u = w_ @ ax; v = w_ @ nr; z = w_[:, 2] * dirz; u = u - ti * z; hw_ = w / 2 * (.80 + .20 * sstep(0, h2 * .7, z)); th = t / 2 * (1 - .62 * sstep(h2 * .1, h2, z) * (1 if k < 3 else .25))
                e = smax(smax(np.abs(u) - hw_, np.abs(v) - th, .0022), np.maximum(-z - .003, z - h2 + (.0012 * noise(P, 420, k) + (0 if k != 2 else .30 * np.abs(u)))), .0014); d = np.minimum(d, e)
    return d
def gums_f(P):
    q = hd(P); j = jq(q); d = np.full(len(P), 9., F)
    for up, Q, z0 in ((1, q, -.0475), (0, j, -.0805)):
        a = ab(Q); pts = [V(x * .97, y + .0012, z0) for x, y, *_ in arch(0, up)]; pts = [V(0, -.0883, z0)] + pts; d = smin(d, chain(a, pts, [.0050] * len(pts), .003), .001)
    d = d - .0006 * np.abs(np.sin(q[:, 0] * 900)); tg = chain(q, [jw((.002, -.020, -.082)), jw((.003, -.055, -.0760)), jw((.006, -.082, -.0705))], [.0125, .0125, .0080], .006); return np.minimum(d, smax(tg, (jq(q)[:, 2] + .0660), .004))
def eyes_f(P): return np.linalg.norm(ab(hd(P)) - EYC, axis=1) - EYR
def skullbone_f(P): q = hd(P); return np.maximum(skull_soft(q) + .0028, scalpwound(q) - .008)
