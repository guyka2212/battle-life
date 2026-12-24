# md remake: SM_Wpn_Pistol parts as distance fields, real metres (no export scale). Barrel -Y, up +Z, origin at the top of the grip like the shipped one.
# Every part is symmetrical: the game puts the SAME mesh in both hands, so slide stop, safety, magazine button and the top ejection port work from either side.
BODY, METAL, GRIP, ACCENT, GLOW, GLASS = range(6)
SC = 1.0
def ax3(P): return P[:, 0], P[:, 1], P[:, 2]
def prof(P, pts, hw, ch): return cmax(poly(pts, P[:, 1], P[:, 2]), np.abs(P[:, 0]) - hw, ch)
def bx(P, c, s, ch=.0008): q = np.abs(P - V(*c)); return cmax(cmax(q[:, 0] - s[0] / 2, q[:, 1] - s[1] / 2, ch), q[:, 2] - s[2] / 2, ch)
def rod(P, c, r, h, a='Y', ch=.0005): return cyl(P, c, {'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}[a], r, h, ch)
def cut(f, g): return np.maximum(f, -g)
def pin(f, P, hw, pts, r=.0021):
    """hex screws on both flanks (maps only)"""
    if not FINE: return f
    x = np.abs(P[:, 0])
    for y, z in pts:
        u, v = P[:, 1] - y, P[:, 2] - z; d = np.hypot(u, v); f = cut(f, np.maximum(d - r - .0005, hw - .0008 - x)); f = np.minimum(f, cmax(d - r, x - hw - .0002, .0004)); f = cut(f, np.maximum(np.maximum(np.abs(u) * .866 + np.abs(v) * .5, np.abs(v)) - r * .48, hw - .0010 - x))
    return f
def seam(f, P, hw, pts, w=.0008, dep=.0008): return f if not FINE else cut(f, np.maximum(line(pts, P[:, 1], P[:, 2]) - w / 2, hw - dep - np.abs(P[:, 0])))
# ------------------------------------------------ slide
SLP = [(.0445, .0015), (.0480, .0100), (.0470, .0330), (.0395, .0415), (-.1280, .0415), (-.1500, .0385), (-.1660, .0275), (-.1660, .0015)]
FLK = [(.0440, .0050), (.0440, .0305), (.0360, .0335), (-.0120, .0335), (-.0200, .0280), (-.0860, .0280), (-.0930, .0325), (-.1480, .0325), (-.1590, .0240), (-.1590, .0060), (-.0990, .0060), (-.0920, .0100), (-.0200, .0100), (-.0120, .0050)]
WIN = [(-.0990, .0265), (-.0950, .0135), (-.1180, .0135), (-.1220, .0265)]
STRIP = [(-.0240, .0165), (-.0270, .0220), (-.0815, .0220), (-.0785, .0165)]
def slide_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, SLP, .0142, .0016); f = smax(f, a * .72 + z * .69 - .0353, .0012)
    f = np.minimum(f, np.maximum(prof(P, FLK, .0164, .0014), a * .72 + z * .69 - .0366))
    f = cut(f, bx(P, (0, -.0550, .0400), (.0180, .0430, .0240), .0010)); f = cut(f, np.maximum(np.hypot(x, z - .020) - .0096, y + .0300))                         # top ejection port, barrel tunnel
    f = cut(f, cmax(poly(WIN, y, z), .0060 - a, .0001)); f = cut(f, np.maximum(poly(WIN, y, z) - .0013, .0153 - a))                                             # side window onto the barrel
    f = cut(f, cmax(poly(STRIP, y, z), .0157 - a, .0002))                                                                                                        # accent inlay
    for k in range(6): f = cut(f, np.maximum(np.maximum(np.abs(y - .0365 + k * .0062 + .30 * (z - .019)) - .0014, np.abs(z - .0190) - .0110), .0150 - a))         # grip cuts
    for k in range(3): f = cut(f, np.maximum(np.maximum(np.abs(y + .1310 + k * .0062 + .30 * (z - .019)) - .0014, np.abs(z - .0190) - .0100), .0150 - a))
    f = cut(f, cmax(np.maximum(a - .0100, np.abs(z - .0185) - .0115), .0465 - y, .0004)); f = np.minimum(f, cmax(cmax(a - .0088, np.abs(z - .0185) - .0103, .0015), np.abs(y - .0440) - .0036, .0006))     # back plate, the face the player looks at
    f = cut(f, np.maximum(np.hypot(x, z - .0195) - .0038, .0466 - y)); f = np.minimum(f, rod(P, (0, .0440, .0195), .0029, .0084))
    if FINE: f = cut(f, np.maximum(np.maximum(np.abs(np.abs(x) - .0058) - .0006, np.abs(z - .0195) - .0060), .0470 - y)); f = cut(f, np.maximum(np.maximum(np.abs(np.abs(x) - .0060) - .0004, np.abs(y + .1050) - .0230), .0409 - z))
    f = cut(f, rod(P, (0, -.166, .0066), .0040, .012)); f = np.minimum(f, prof(P, [(-.1440, .0380), (-.1450, .0452), (-.1500, .0452), (-.1545, .0360)], .0019, .0005))                                 # front post
    f = seam(f, P, .0164, [(.0010, .0050), (.0010, .0190), (-.0060, .0335)]); f = seam(f, P, .0142, [(-.0890, .0015), (-.0890, .0280)]); return pin(f, P, .0164, [(-.0060, .0090), (-.1530, .0110)], .0019)
def slide_p(P):
    x, y, z = ax3(P); a = np.abs(x); s = np.full(len(P), BODY); s[(np.hypot(x, z - .020) < .0099) & (y < -.029)] = METAL; s[(a < .0096) & (np.abs(y + .055) < .0222) & (z < .0400)] = METAL; s[(poly(WIN, y, z) < .0004) & (a < .0150)] = METAL
    s[(a < .0102) & (np.abs(z - .0185) < .0117) & (y > .0462)] = METAL; s[(np.hypot(x, z - .0195) < .0030) & (y > .0462)] = ACCENT; s[(a < .0021) & (z > .0412) & (y < -.143)] = METAL
    s[(poly(STRIP, y, z) < 0) & (a > .0150) & (a < .0161)] = ACCENT; return s
# ------------------------------------------------ barrel, chamber hood, recoil rod
def barrel_f(P):
    x, y, z = ax3(P); r = np.hypot(x, z - .020); f = cmax(r - .0076, np.maximum(-.1740 - y, y + .0320), .0007); f = np.minimum(f, cmax(r - .0088, np.abs(y + .1625) - .0045, .0006))
    f = np.minimum(f, cmax(cmax(np.abs(x) - .0081, np.abs(z - .0290) - .0096, .0014), np.abs(y + .0550) - .0202, .0006)); f = cut(f, np.maximum(r - .0046 - np.maximum(-.1718 - y, 0) * .8, y + .1400))
    if FINE: f = cut(f, np.maximum(np.maximum(np.abs(x) - .0030, np.abs(y + .0385) - .0014), .0378 - z)); f = cut(f, np.maximum(np.abs(np.abs(y + .0585) - .0100) - .0004, .0379 - z)); f = cut(f, np.maximum(np.abs(((y + .11) / .0060) % 1 - .5) * .0060 - .0006, np.maximum(.0071 - r, np.abs(y + .110) - .016)))
    return np.minimum(f, cut(rod(P, (0, -.1600, .0066), .0032, .0130), np.maximum(np.hypot(x, z - .0066) - .0014, y + .1650)))
def barrel_p(P): x, y, z = ax3(P); s = np.full(len(P), METAL); s[(z > .0287) & (np.abs(y + .055) < .0206)] = ACCENT; return s
# ------------------------------------------------ frame
FRP = [(.0440, .0011), (.0440, -.0060), (.0380, -.0125), (-.0080, -.0145), (-.0540, -.0145), (-.0660, -.0195), (-.1490, -.0180), (-.1580, -.0100), (-.1580, .0011)]
CHK = [(-.0720, -.0025), (-.0760, -.0150), (-.1430, -.0140), (-.1510, -.0080), (-.1510, -.0025)]
CELL = [(-.1130 - k * .0085, -.0080) for k in range(3)]
def frame_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, FRP, .0134, .0014); f = np.minimum(f, prof(P, [(.0400, .0011), (.0520, -.0010), (.0547, -.0045), (.0530, -.0075), (.0380, -.0135)], .0098, .0016)); f = np.minimum(f, prof(P, CHK, .0152, .0011))
    for k in range(3): f = cut(f, np.maximum(np.abs(y + .0880 + k * .0140) - .0030, z + .0162))                                                                           # accessory rail
    f = cut(f, np.maximum(np.maximum(np.abs(z + .0150) - .0009, .0118 - a), y + .0700))
    g = np.abs(poly([(.0040, -.0130), (.0005, -.0430), (-.0060, -.0488), (-.0500, -.0488), (-.0610, -.0400), (-.0660, -.0165)], y, z) + .0021) - .0021; f = np.minimum(f, np.maximum(cmax(g, a - .0050, .0012), z + .0135))    # guard
    f = np.minimum(f, cmax(poly([(-.0270, -.0040), (-.0240, -.0078), (.0020, -.0092), (.0085, -.0060), (.0060, -.0022), (-.0230, -.0022)], y, z), a - .0158, .0008))                 # slide stop
    f = np.minimum(f, rod(P, (0, .0330, -.0062), .0042, .0320, 'X', .0007)); f = np.minimum(f, cmax(box(P, (0, .0245, -.0050), (1, 0, 0), (0, 1, -.12), (0, .12, 1), (.0326, .0170, .0040), .0007), .0125 - a, .0004))   # safety
    if FINE:
        for k in range(4): f = cut(f, np.maximum(np.maximum(np.abs(y + .0215 - k * .0032) - .0006, np.abs(z + .0050) - .0040), .0152 - a))
        for k in range(3): f = cut(f, np.maximum(np.maximum(np.abs(y + .0330 + k * .0080) - .0030, np.abs(z + .0466) - .0100), .0044 - a) * 1.0 + 9 * (z > -.0445) + 0) if False else f
    for y0, z0 in CELL: f = cut(f, cmax(np.maximum(np.abs(y - y0 + .25 * (z - z0)) - .0026, np.abs(z - z0) - .0030), .0143 - a, .0002))
    return pin(f, P, .0134, [(-.0580, -.0070), (.0160, -.0070)], .0023)
def frame_p(P):
    x, y, z = ax3(P); a = np.abs(x); s = np.full(len(P), METAL)
    for y0, z0 in CELL: s[(np.abs(y - y0 + .25 * (z - z0)) < .0025) & (np.abs(z - z0) < .0029) & (a > .0130) & (a < .01445)] = GLOW
    s[(a > .0155) & (np.hypot(y - .0330, z + .0062) < .0044)] = GRIP; return s
# ------------------------------------------------ grip: narrower than the shipped block and tapering, so the closed gloves' fingertips lie on it
GP = [(.0420, -.0095), (-.0100, -.0110), (-.0045, -.0300), (.0050, -.0430), (.0052, -.0600), (.0080, -.0780), (.0115, -.0950), (.0095, -.1080), (.0520, -.1090), (.0530, -.0960), (.0495, -.0700), (.0470, -.0460), (.0385, -.0270), (.0385, -.0150)]
def grip_w(z): return curve([-.120, -.100, -.072, -.045, -.012, 0], [.0127, .0125, .0125, .0143, .0142, .0134], z)
MGP = [(.0140, -.0145), (.0365, -.0145), (.0475, -.1140), (.0195, -.1140)]
PAN = [(.0370, -.0310), (.0060, -.0310), (.0110, -.0440), (.0115, -.0610), (.0140, -.0790), (.0175, -.0980), (.0465, -.0990), (.0440, -.0720), (.0415, -.0480)]
def grip_f(P):
    x, y, z = ax3(P); a = np.abs(x); w = grip_w(z); f = smax(poly(GP, y, z), a - w, .0085); pn = poly(PAN, y, z)
    if FINE:
        t = np.abs(((y + z * .55) / .0027) % 1 - .5) + np.abs(((y - z * .55) / .0027) % 1 - .5); f = f - .0006 * sstep(.0002, -.0006, pn) * (.2 + np.clip(t, 0, 1)); f = cut(f, np.maximum(np.abs(pn - .0010) - .0004, w - .0007 - a))
        f = cut(f, np.maximum(np.abs(((z + .02) / .0042) % 1 - .5) * .0042 - .0007, np.maximum(a - .0070, np.maximum(.0455 - y - .06 * (z + .05), np.abs(z + .0720) - .0230))) - .0002)
    f = np.minimum(f, prof(P, [(.0088, -.1020), (.0070, -.1140), (.0540, -.1155), (.0552, -.1030)], .0150, .0013))                                        # magazine well collar
    f = np.minimum(f, rod(P, (0, .0030, -.0235), .0040, .0306, 'X', .0007))                                                                                  # magazine button
    f = cut(f, np.maximum(cmax(poly(MGP, y, z) - .0008, a - .0109, .0008), z + .0880) if True else f); f = cut(f, np.maximum(np.maximum(poly([(.0145, -.08), (.0445, -.08), (.0480, -.13), (.0190, -.13)], y, z), a - .0109), z + .0860))
    return pin(f, P, .0142, [(.0300, -.0225)], .0021)
def grip_p(P):
    x, y, z = ax3(P); a = np.abs(x); s = np.full(len(P), GRIP); s[z < -.1022] = METAL; s[(np.hypot(y - .0030, z + .0235) < .0042) & (a > .0138)] = ACCENT; return s
def trig_f(P):
    x, y, z = ax3(P); f = cmax(np.maximum(np.abs(np.hypot(y + .0040, z + .0290) - .0205) - .0021, np.maximum(-.0425 - z, np.maximum(z + .0120, y + .0120))), np.abs(x) - .0030, .0007); return f if not FINE else cut(f, np.maximum(np.abs(np.abs(x) - .0014) - .0003, np.hypot(y + .0040, z + .0290) - 9 + 0 * x + np.where(y < -.0240, 0, 18)))
def trig_p(P): return np.full(len(P), ACCENT)
# ------------------------------------------------ mini reflex sight; Socket_ADS stays at (0, .018, .0565)
SY, SZ = .018, .0567
def sight_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(.0370, .0400), (.0350, .0462), (.0325, .0480), (.0035, .0480), (-.0010, .0440), (-.0020, .0400)], .0116, .0014)
    yy = np.abs(y - SY - .14 * (z - .056)); o = cmax(cmax(a - .0122, np.abs(z - .0567) - .0113, .0030), yy - .0135, .0010); i = cmax(cmax(a - .0098, np.abs(z - SZ) - .0080, .0018), np.abs(y - SY) - .05, .0001); f = np.minimum(f, o); f = np.maximum(f, -i)
    f = cut(f, np.maximum(np.maximum(np.abs(np.abs(y - SY - .14 * (z - .056)) - .0060) - .0011, np.abs(z - .0560) - .0055), .0116 - a)); f = np.minimum(f, cmax(np.maximum(a - .0032, np.abs(y - SY - .0015) - .0085), np.abs(z - .0680) - .0008, .0004))
    f = np.minimum(f, rod(P, (0, .0275, .0442), .0024, .0252, 'X', .0004)); f = np.minimum(f, rod(P, (0, .0070, .0442), .0024, .0252, 'X', .0004)); return f
def sight_p(P):
    x, y, z = ax3(P); s = np.full(len(P), METAL); s[(np.abs(x) < .0034) & (z > .0681)] = ACCENT; s[np.abs(x) < 0] = GRIP; return s
# ------------------------------------------------ magazine
BPL = [(.0085, -.1162), (.0540, -.1172), (.0550, -.1210), (.0530, -.1240), (.0090, -.1240), (.0075, -.1205)]
def mag_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = cmax(poly([(.0140, -.0160), (.0365, -.0160), (.0478, -.1170), (.0197, -.1170)], y, z), a - .0102, .0022); f = cut(f, np.maximum(np.maximum(a - .0066, np.abs(y - .0250) - .0100), -.0200 - z))
    f = np.minimum(f, np.maximum(np.hypot(x, z + .0192) - .0047 + np.maximum(.0190 - y, 0) * .35, np.abs(y - .0250) - .0105)); f = np.minimum(f, prof(P, BPL, .0150, .0014))
    for k in range(5): f = cut(f, np.maximum(np.hypot(y - .0305 - k * .0016, z + .0400 + k * .0145) - .0026, .0092 - a))
    f = cut(f, np.maximum(np.maximum(np.abs(z + .0650) - .0350, np.abs(y - .0215 - (-.0650 - z) * -.0 + .11 * (z + .0650)) - .0011), .0096 - a))
    if FINE: f = cut(f, np.maximum(np.abs(z + .1200) - .0005, .0144 - a)); f = cut(f, np.maximum(np.maximum(np.hypot(x, y - .0310) - .0032, z + .1234), -9))
    return f
def mag_p(P):
    x, y, z = ax3(P); a = np.abs(x); s = np.full(len(P), METAL); s[z < -.1164] = ACCENT
    for k in range(5): s[(np.hypot(y - .0305 - k * .0016, z + .0400 + k * .0145) < .0027) & (a < .0097)] = ACCENT
    s[(z > -.0246) & (np.hypot(x, z + .0192) < .0049)] = ACCENT; return s
def BB(y0, y1, z0, z1, w): return V(-w - .00013, y0 - .00017, z0 - .00019), V(w, y1, z1)      # odd offsets: a flat face exactly on a voxel plane comes out doubled and cannot be reduced
PARTS = {  # field, paint, bounds, voxel, object, tris, symmetric half
    "slide": (slide_f, slide_p, BB(-.168, .050, .000, .047, .018), .0005, 0, 1800, 1), "barrel": (barrel_f, barrel_p, BB(-.176, -.030, .002, .040, .010), .0005, 0, 520, 1), "frame": (frame_f, frame_p, BB(-.160, .056, -.051, .002, .018), .0005, 0, 1500, 1),
    "grip": (grip_f, grip_p, BB(-.013, .057, -.117, -.008, .017), .0005, 0, 760, 1), "trigger": (trig_f, trig_p, BB(-.030, -.010, -.044, -.010, .005), .0004, 0, 90, 1), "sight": (sight_f, sight_p, BB(-.004, .039, .039, .070, .014), .0004, 0, 720, 1),
    "mag": (mag_f, mag_p, BB(.006, .057, -.125, -.013, .017), .0005, 1, 640, 1)}
