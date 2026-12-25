# md remake: SM_Wpn_Shotgun parts as distance fields, real metres. Barrel -Y, up +Z, +X = the gun's left (ejection side), origin at the top of the grip like the shipped one.
# Grip and trigger = the rifle's (x0.82), so both right gloves fit. The pump has about the cross-section of the rifle's handguard, because the open left glove is solved for that.
# The stock is a slim beam at z 34..74 mm: measured over the rifle clips, that band stays clear of forearm and upper arm.
BODY, METAL, GRIP, ACCENT, GLOW, GLASS = range(6)
SC = 1.0; PUMP_WRIST = (.0530, -.3150, -.0445); BZ, TZ = .051, .013                                              # barrel and magazine tube axes
def ax3(P): return P[:, 0], P[:, 1], P[:, 2]
def prof(P, pts, hw, ch, x0=0.0): return cmax(poly(pts, P[:, 1], P[:, 2]), np.abs(P[:, 0] - x0) - hw, ch)
def bx(P, c, s, ch=.001): q = np.abs(P - V(*c)); return cmax(cmax(q[:, 0] - s[0] / 2, q[:, 1] - s[1] / 2, ch), q[:, 2] - s[2] / 2, ch)
def rod(P, c, r, h, a='Y', ch=.0008): return cyl(P, c, {'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}[a], r, h, ch)
def cut(f, g): return np.maximum(f, -g)
def pin(f, P, hw, pts, r=.0036):
    """hex screws on both flanks (maps only)"""
    if not FINE: return f
    x = np.abs(P[:, 0])
    for y, z in pts:
        u, v = P[:, 1] - y, P[:, 2] - z; d = np.hypot(u, v); f = cut(f, np.maximum(d - r - .0007, hw - .0011 - x)); f = np.minimum(f, cmax(d - r, x - hw - .0005, .0006)); f = cut(f, np.maximum(np.maximum(np.abs(u) * .866 + np.abs(v) * .5, np.abs(v)) - r * .48, hw - .0013 - x))
    return f
def seam(f, P, hw, pts, w=.0012, dep=.0012): return f if not FINE else cut(f, np.maximum(line(pts, P[:, 1], P[:, 2]) - w / 2, hw - dep - np.abs(P[:, 0])))
def full(P, s): return np.full(len(P), s)
def metal_p(P): return full(P, METAL)
def rubber_p(P): return full(P, GRIP)
# ------------------------------------------------ receiver
UPR = [(.122, -.002), (.122, .050), (.104, .077), (-.190, .077), (-.212, .064), (-.212, -.002)]
FLK = [(.100, .008), (.100, .040), (.078, .062), (.012, .062), (-.006, .052), (-.118, .052), (-.136, .064), (-.196, .060), (-.204, .050), (-.204, .020), (-.186, .008)]
STRIP = [(.074, .016), (.074, .026), (.030, .026), (.014, .016)]
CELL = [(.070 - k * .0095, .0420) for k in range(6)]
PORT = (.024, -.085, .040); PS = (.022, .070, .025)
def upper_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, UPR, .0205, .0055); f = smax(f, a * .75 + z * .66 - .0610, .002)
    f = np.minimum(f, np.maximum(prof(P, FLK, .0238, .0030), a * .75 + z * .66 - .0590))
    f = np.minimum(f, cmax(cmax(np.abs(y + .2190) - .0095, cmax(a - .0210, np.abs(z - .033) - .0360, .007), .0025), a * .75 + z * .66 - .0590, .001))      # front collar: carries barrel and tube
    f = cut(f, bx(P, PORT, PS, .002)); f = cut(f, rod(P, (.006, -.085, .040), .0140, .096)); f = np.minimum(f, bx(P, (.0243, -.085, .0258), (.0030, .072, .0040), .0008))
    f = np.minimum(f, prof(P, [(-.044, .030), (-.044, .050), (-.032, .046), (-.032, .034)], .0060, .0015, .0225))                                         # case deflector
    f = cut(f, cmax(poly(STRIP, y, z), .0229 - a, .0002))
    for y0, z0 in CELL if FINE else (): f = cut(f, cmax(np.maximum(np.abs(y - y0 + .35 * (z - z0)) - .0030, np.abs(z - z0) - .0062), .0228 - a, .0002))
    for k in range(4): f = cut(f, np.maximum(np.maximum(np.abs(y + .150 + k * .0110 + .35 * (z - .040)) - .0021, np.abs(z - .040) - .0085), .0220 - a))  # cooling slots
    f = seam(f, P, .0238, [(.086, .008), (.086, .040), (.070, .062)]); f = seam(f, P, .0238, [(-.140, .008), (-.140, .064)]); f = cut(f, np.maximum(np.hypot(x, z - TZ) - .0128, y + .205)); f = cut(f, np.maximum(np.hypot(x, z - BZ) - .0126, y + .205))
    f = np.minimum(f, cmax(poly([(.116, .018), (.126, .020), (.126, .072), (.116, .072)], y, z), a - .0190, .002)); f = np.maximum(f, a * .75 + z * .66 - .0610)      # rear plate
    return pin(f, P, .0238, [(.092, .016), (-.194, .028), (-.146, .016), (-.012, .016)], .0036)
def upper_p(P):
    x, y, z = ax3(P); a = np.abs(x); s = full(P, BODY); s[(y < -.2090) | (y > .1165)] = METAL; s[(bx(P, PORT, PS, .002) < .0004) & (x > .006)] = METAL; s[(np.abs(y + .085) < .0365) & (np.abs(z - .0258) < .0022) & (x > .0240)] = METAL
    s[(poly(STRIP, y, z) < 0) & (a > .0222) & (a < .0233)] = ACCENT; s[(np.hypot(y + .038, z - .040) < .012) & (x > .0242)] = METAL
    for y0, z0 in CELL: s[(np.abs(y - y0 + .35 * (z - z0)) < .0029) & (np.abs(z - z0) < .0061) & (a > .0220) & (a < .0240)] = GLOW
    return s
def bolt_f(P):
    x, y, z = ax3(P); f = np.maximum(rod(P, (.006, -.085, .040), .0126, .094, 'Y', .0015), x - .0170); f = cut(f, bx(P, (.0180, -.066, .0405), (.005, .020, .0080), .0008))
    for k in range(5): f = cut(f, np.maximum(np.abs(y + .094 + k * .0056) - .0012, .0156 - x))
    return f
# ------------------------------------------------ lower receiver, magazine well, guard
LOW = [(.110, .004), (.110, -.010), (.097, -.0213), (.040, -.0246), (-.076, -.0246), (-.082, -.0330), (-.184, -.0360), (-.196, -.0290), (-.206, -.0100), (-.206, .004)]
WELL = [(-.0855, -.004), (-.0855, -.0370), (-.0780, -.0435), (-.1920, -.0440), (-.1880, -.0340), (-.1920, -.004)]
def lower_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, LOW, .0188, .003); f = np.minimum(f, prof(P, WELL, .0236, .0025)); f = cut(f, prof(P, [(-.0880, -.012), (-.0880, -.060), (-.1810, -.060), (-.1790, -.012)], .0197, .0004))
    for k in range(4): f = cut(f, np.maximum(np.abs(z + .0110 + k * .0062) - .0013, np.maximum(np.abs(y + .134) - .030 + k * .003, .0226 - a)))
    g = np.abs(poly([(.0033, -.0197), (-.0115, -.0545), (-.0180, -.0580), (-.0650, -.0580), (-.0752, -.0505), (-.0840, -.0230)], y, z) + .0028) - .0028; f = np.minimum(f, np.maximum(cmax(g, a - .0058, .0016), z + .0200))
    f = np.minimum(f, rod(P, (0, -.0745, -.0290), .0044, .0400, 'X', .0010)); f = np.minimum(f, rod(P, (0, .0360, -.0066), .0068, .0412, 'X', .0012)); f = np.minimum(f, cmax(box(P, (0, .0245, -.0045), (1, 0, 0), (0, 1, -.18), (0, .18, 1), (.0446, .0250, .0056), .0012), .0178 - a, .0008))      # magazine release, safety
    f = np.minimum(f, prof(P, [(.095, -.0170), (.108, -.0080), (.121, -.0080), (.121, -.0160), (.112, -.0270), (.100, -.0270)], .0040, .0010)); f = cut(f, rod(P, (0, .1120, -.0170), .0045, .03, 'X', .0002))      # sling loop
    return pin(f, P, .0188, [(.086, -.0080), (-.0500, -.0110), (.0030, -.0130)], .0036)
def lower_p(P):
    x, y, z = ax3(P); a = np.abs(x); s = full(P, METAL); s[(y < -.0775) & (y > -.194) & (z < -.0375) & (a > .0190)] = BODY; s[(a > .0196) & (np.hypot(y - .0360, z + .0066) < .0070)] = GRIP; s[(a > .0186) & (np.hypot(y + .0745, z + .0290) < .0047)] = ACCENT; return s
def trig_f(P):
    q = P / .82; x, y, z = ax3(q); tr = np.maximum(np.abs(np.hypot(y + .016, z + .046) - .0300) - .0034, np.maximum(-.060 - z, np.maximum(z + .022, y + .030))); return .82 * cmax(tr, np.abs(x) - .0042, .0015)
def trig_p(P): return full(P, ACCENT)
GP = [(.046, -.020), (-.016, -.020), (-.020, -.030), (-.010, -.046), (-.012, -.062), (-.002, -.078), (-.003, -.094), (.006, -.112), (.004, -.130), (.012, -.137), (.056, -.140), (.064, -.130), (.058, -.090), (.052, -.050), (.060, -.032)]
def grip_f(P):
    q = P / .82; x, y, z = ax3(q); a = np.abs(x); w = .0165 + .0022 * np.sin((z + .055) * 42); f = smax(poly(GP, y, z), a - w, .016); pan = poly([(.040, -.044), (.004, -.044), (.008, -.110), (.048, -.114), (.046, -.080)], y, z)
    if FINE: f = f - .0010 * sstep(.0004, -.0012, pan) * (np.abs((z / .0072) % 1 - .5) < .30); f = cut(f, np.maximum(np.abs(pan - .0016) - .0005, w - .0010 - a))
    f = np.minimum(f, prof(q, [(.008, -.131), (.010, -.1425), (.058, -.1455), (.066, -.133)], .0165, .003)); return .82 * pin(f, q, .0160, [(.030, -.032)], .004)
def grip_p(P): s = full(P, GRIP); s[P[:, 2] < -.1095] = METAL; return s
# ------------------------------------------------ barrel, heat shield, magazine tube
def barrel_f(P):
    x, y, z = ax3(P); a = np.abs(x); w = z - BZ; r = np.hypot(x, w); f = cmax(r - .0122, np.maximum(-.560 - y, y + .200), .0006)
    b = cmax(np.abs(y + .5130) - .0085, cmax(a - .0170, np.maximum(z - .0680, TZ - .0165 - z), .006), .002); f = np.minimum(f, cut(b, np.maximum(np.abs(z - .0325) - .0030, a - .0100)))      # band: barrel, tube and front sight
    f = np.minimum(f, prof(P, [(-.5060, .0660), (-.5095, .0800), (-.5165, .0800), (-.5205, .0660)], .0024, .0006))
    m = cmax(cmax(r - .0225, np.abs(y + .5745) - .0290, .0022), cmax(a - .0188, np.abs(w) - .0188, .005), .001)                                             # muzzle brake
    for k in range(3): m = cut(m, np.maximum(np.maximum(np.abs(y + .5600 + k * .0125 + .30 * w) - .0034, np.abs(w) - .0100), .0100 - a)); m = cut(m, np.maximum(np.maximum(np.abs(y + .5600 + k * .0125) - .0026, a - .0050), .0105 - w))
    m = cut(m, np.maximum(np.abs(y + .5490) - .0012, .0165 - np.maximum(a, np.abs(w)))); f = np.minimum(f, m)
    return cut(f, np.maximum(r - .0094 - np.maximum(-.5985 - y, 0) * .8, y + .50))
def barrel_p(P): x, y, z = ax3(P); s = full(P, METAL); s[(z > .0745) & (np.abs(y + .513) < .012)] = ACCENT; return s
def shield_f(P):
    x, y, z = ax3(P); a = np.abs(x); w = z - BZ; o = cmax(np.maximum(a - .0168, w - .0178), (a + w) * .7071 - .0182, .0008); f = cmax(np.maximum(o, .0370 - z), np.maximum(-.4980 - y, y + .2270), .0016)
    f = cut(f, np.maximum(a - .0140, np.maximum(w - .0150, (a + w) * .7071 - .0158)))
    for k in range(7): yy = np.abs(y + .2580 + k * .0350 + .5 * (z - .054)); f = cut(f, cmax(np.maximum(yy - .0125, np.abs(z - .0540) - .0046), .010 - a, .0001)); f = cut(f, np.maximum(cmax(yy - .0140, np.abs(z - .0540) - .0061, .001), .0161 - a))
    for k in range(6): f = cut(f, np.maximum(cmax(np.abs(y + .2760 + k * .0350) - .0110, a - .0032, .0015), .010 - w))
    return pin(f, P, .0168, [(-.2360, .0440), (-.4900, .0640)], .0026)
def shield_p(P): x, y, z = ax3(P); return np.where((np.abs(x) < .0143) & (z < .0655), METAL, BODY)
def tube_f(P):
    x, y, z = ax3(P); r = np.hypot(x, z - TZ); f = cmax(r - .0122, np.maximum(-.525 - y, y + .200), .0006); c = cmax(r - .0148, np.abs(y + .5310) - .0085, .0020); th = np.arctan2(z - TZ, x)
    if FINE: c = cut(c, np.maximum(.0142 - r, np.abs(((th / (2 * math.pi)) * 16) % 1 - .5) - .22))
    return np.minimum(f, c)
def tube_p(P): x, y, z = ax3(P); s = full(P, METAL); s[y < -.5392] = ACCENT; return s
# ------------------------------------------------ pump (own object): slides 60 mm back; its two action bars run into the receiver
PUP = [(-.2760, .0400), (-.2760, .0000), (-.2880, -.0160), (-.4460, -.0160), (-.4600, -.0040), (-.4600, .0330), (-.4520, .0400)]
RIB = [(-.2960, .0310), (-.2960, -.0300), (-.4400, -.0300), (-.4400, .0310)]
def pump_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, PUP, .0258, .003); f = smax(f, a * .72 - z * .69 - .0199, .003); d = poly(RIB, y, z)
    groove = np.maximum(np.abs((y / .0160) % 1 - .5) * .0160 - .0020, d + .001)
    for depth in (.0238 - a, .0182 - (a * .72 - z * .69), z + .0142): f = cut(f, np.maximum(groove, depth))      # finger ribs round flanks, corners and belly
    f = cut(f, np.maximum(a - .0176, .0330 - z)); f = cut(f, np.hypot(x, z - TZ) - .0128); f = cut(f, np.maximum(a - .0110, np.abs(z - .028) - .010))
    f = np.minimum(f, cmax(np.maximum(np.abs(a - .0162) - .0014, np.abs(z - .0180) - .0042), np.maximum(-.290 - y, y + .200), .0004)); f = seam(f, P, .0258, [(-.2915, .040), (-.2915, -.020)]); f = seam(f, P, .0258, [(-.4445, .040), (-.4445, -.020)]); return pin(f, P, .0258, [(-.2835, .0300), (-.4520, .0240)], .0026)
def pump_p(P): x, y, z = ax3(P); a = np.abs(x); s = full(P, GRIP); s[(y > -.2915) | (y < -.4445)] = BODY; s[(a < .0180) & (y > -.277)] = METAL; return s
# ------------------------------------------------ stock
WIN = [(.168, .0440), (.176, .0560), (.262, .0560), (.276, .0440)]
def stock_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(.118, .0665), (.118, .0300), (.140, .0340), (.268, .0360), (.292, .0220), (.300, -.0060), (.302, -.0420), (.3165, -.0460), (.3165, .0660), (.310, .0690), (.150, .0690)], .0138, .0035)
    f = cut(f, prof(P, WIN, .05, .0006)); f = cut(f, np.maximum(poly(WIN, y, z) - .0026, .0120 - a))
    f = np.minimum(f, cmax(poly([(.118, .0720), (.118, .0260), (.134, .0290), (.140, .0660)], y, z), a - .0165, .003)); f = np.maximum(f, a * .75 + z * .66 - .0590)
    for k in range(3): f = cut(f, np.maximum(np.abs(y - .1440 - k * .0070) - .0014, .0128 - a))
    f = seam(f, P, .0138, [(.286, .070), (.286, .030), (.300, .010)]); return pin(f, P, .0138, [(.3060, .0560), (.3090, -.0320)], .0030)
def stock_p(P): x, y, z = ax3(P); s = full(P, BODY); s[y < .1385] = METAL; s[(poly(WIN, y, z) < .0008) & (np.abs(x) < .0125)] = ACCENT; return s
def cheek_f(P):
    x, y, z = ax3(P); f = smax(prof(P, [(.160, .0660), (.172, .0745), (.290, .0745), (.300, .0660)], .0142, .003), np.abs(x) * .7 + z * .714 - .0585, .003)
    for k in range(9) if FINE else (): f = cut(f, np.maximum(np.abs(y - .184 - k * .0115) - .0011, .0737 - z))
    return f
def pad_f(P):
    x, y, z = ax3(P); f = smax(prof(P, [(.3150, .0720), (.3300, .0700), (.3370, .0600), (.3390, .0140), (.3345, -.0400), (.3260, -.0510), (.3150, -.0500)], .0150, .004), np.abs(x) - .0150, .001)
    for k in range(9): f = cut(f, np.maximum(np.abs(z - .0570 + k * .0118) - .0017, .3335 - y))
    return f
# ------------------------------------------------ rail and sight; Socket_ADS stays at (0, .0595, .1067)
def rail_f(P):
    x, y, z = ax3(P); a = np.abs(x); top = np.maximum(np.maximum(a - .0105, a + np.abs(z - .0850) - .0138), np.abs(z - .0850) - .0049); f = np.minimum(np.maximum(a - .0078, np.abs(z - .0785) - .006), top)
    f = cut(f, np.maximum(np.abs(((y + .5) / .0168) % 1 - .5) * .0168 - .0038, .0862 - z)); return np.maximum(f, np.maximum(-.188 - y, y - .028))
SY, SZ = .0595, .1067
def sight_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(.0960, .0750), (.0930, .0860), (.0890, .0905), (.0350, .0905), (.0300, .0860), (.0300, .0750)], .0150, .0020); yc = y - SY - .12 * (z - .106)
    o = cmax(cmax(a - .0186, np.abs(z - .1062) - .0176, .0045), np.abs(yc) - .0165, .0014); i = np.maximum(cmax(a - .0154, np.abs(z - SZ) - .0130, .0028), np.abs(y - SY) - .06); f = np.maximum(np.minimum(f, o), -i)
    f = cut(f, np.maximum(np.maximum(np.abs(np.abs(yc) - .0072) - .0013, np.abs(z - .1050) - .0085), .0178 - a)); f = np.minimum(f, cmax(np.maximum(a - .0045, np.abs(y - SY - .002) - .0100), np.abs(z - .1238) - .0010, .0005))
    f = np.minimum(f, rod(P, (0, .0840, .0838), .0036, .0330, 'X', .0006)); return np.minimum(f, rod(P, (0, .0400, .0838), .0036, .0330, 'X', .0006))
def sight_p(P): x, y, z = ax3(P); s = full(P, METAL); s[(np.abs(x) < .0048) & (z > .1239)] = ACCENT; return s
# ------------------------------------------------ side saddle on the right: five shells
SHY = [-.0380 - k * .0235 for k in range(5)]; SHX = -.0300
def saddle_f(P):
    x, y, z = ax3(P); f = bx(P, (-.0245, -.0850, .0330), (.0040, .1230, .0500), .0012); q = 9 * np.ones(len(P), F)
    for y0 in SHY: q = np.minimum(q, np.maximum(np.hypot(x - SHX, y - y0) - .0119, np.abs(z - .0310) - .0085))
    f = np.minimum(f, cmax(q, -.0400 - x, .0004))
    for y0 in SHY: f = cut(f, np.hypot(x - SHX, y - y0) - .0100)
    return f
def shells_f(P):
    x, y, z = ax3(P); f = 9 * np.ones(len(P), F)
    for y0 in SHY:
        r = np.hypot(x - SHX, y - y0); f = np.minimum(f, cmax(r - .0097, np.abs(z - .0330) - .0330, .0016)); f = np.minimum(f, cmax(r - .0106, np.abs(z - .0010) - .0012, .0004)); f = cut(f, np.maximum(r - .0030, z - .0006))
        if FINE: f = cut(f, np.maximum(np.abs(z - .0146) - .0005, .0092 - r))
    return f
def shells_p(P): return np.where(P[:, 2] < .0146, METAL, ACCENT)
# ------------------------------------------------ box magazine (own object, same pivot and reach as the shipped one so the reload clip's hand finds it)
def mag_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(-.0895, -.0205), (-.1715, -.0205), (-.1870, -.1500), (-.0940, -.1540)], .0186, .003); f = cut(f, np.maximum(np.maximum(a - .0135, np.abs(y + .1305) - .0350), -.0290 - z)); d = poly([(-.0960, -.0560), (-.1720, -.0560), (-.1800, -.1420), (-.1000, -.1440)], y, z)
    f = cut(f, cmax(d, .0172 - a, .0006)); f = np.minimum(f, np.maximum(cmax(np.maximum(np.abs(y + .1090 + .10 * (z + .1)) - .0028, np.abs(z + .1) - .0430), a - .0186, .0008), .0100 - a)); yy = np.abs(y + .1455 + .11 * (z + .1))
    for k in range(4): zz = z + .0690 + k * .0212; f = cut(f, np.maximum(cmax(yy - .0215, np.abs(zz) - .0052, .0015), .0140 - a)); f = np.minimum(f, np.maximum(np.maximum(np.hypot(zz, a - .0085) - .0072, yy - .0225), a - .0162))      # shells behind four windows
    f = np.minimum(f, prof(P, [(-.0880, -.1500), (-.1915, -.1445), (-.1932, -.1580), (-.1880, -.1625), (-.0905, -.1665), (-.0868, -.1610)], .0218, .0025))
    if FINE: f = cut(f, np.maximum(np.abs(z + .1565 + .045 * (y + .14)) - .0008, .0211 - a))
    return np.minimum(f, np.maximum(np.hypot(x, z + .0265) - .0095, np.abs(y + .1310) - .0310))
def mag_p(P):
    x, y, z = ax3(P); a = np.abs(x); s = full(P, METAL); s[(prof(P, [(-.0860, -.1495), (-.1935, -.1440), (-.1950, -.1640), (-.0860, -.1675)], .03, .0001) < 0)] = BODY; s[(np.hypot(x, z + .0265) < .0099) & (np.abs(y + .1310) < .0312) & (z > -.0288)] = ACCENT
    for k in range(4): zz = z + .0690 + k * .0212; s[(np.abs(zz) < .0053) & (np.abs(y + .1455 + .11 * (z + .1)) < .0216) & (a < .0166) & (a > .0100)] = ACCENT
    return s
def BB(y0, y1, z0, z1, w): return V(-w - .00013, y0 - .00017, z0 - .00019), V(w, y1, z1)      # odd offsets: see pistol_parts.py
PARTS = {  # field, paint, bounds, voxel, object (0 body, 1 magazine, 2 pump), tris, symmetric half
    "upper": (upper_f, upper_p, BB(-.230, .128, -.004, .079, .030), .0007, 0, 2500, 0), "bolt": (bolt_f, metal_p, BB(-.134, -.036, .024, .056, .021), .0006, 0, 300, 0), "lower": (lower_f, lower_p, BB(-.208, .123, -.060, .006, .025), .0007, 0, 1900, 1),
    "grip": (grip_f, grip_p, BB(-.020, .056, -.121, -.014, .017), .0007, 0, 620, 1), "trigger": (trig_f, trig_p, BB(-.046, -.020, -.052, -.015, .005), .0005, 0, 130, 1), "barrel": (barrel_f, barrel_p, BB(-.605, -.198, -.005, .082, .024), .0007, 0, 1700, 1),
    "shield": (shield_f, shield_p, BB(-.500, -.225, .035, .070, .019), .0006, 0, 1700, 1), "tube": (tube_f, tube_p, BB(-.541, -.198, -.003, .029, .016), .0007, 0, 420, 1), "stock": (stock_f, stock_p, BB(.116, .318, -.048, .074, .018), .0007, 0, 800, 1),
    "cheek": (cheek_f, rubber_p, BB(.158, .302, .064, .076, .016), .0006, 0, 150, 1), "pad": (pad_f, rubber_p, BB(.313, .341, -.053, .074, .017), .0006, 0, 340, 1), "rail": (rail_f, metal_p, BB(-.190, .030, .071, .091, .012), .0006, 0, 800, 1),
    "sight": (sight_f, sight_p, BB(.028, .098, .073, .126, .020), .0006, 0, 1100, 1), "saddle": (saddle_f, rubber_p, BB(-.148, -.022, .006, .060, .044), .0006, 0, 700, 0), "shells": (shells_f, shells_p, BB(-.146, -.024, -.002, .068, .043), .0006, 0, 900, 0),
    "pump": (pump_f, pump_p, BB(-.462, -.198, -.018, .042, .028), .0007, 2, 1700, 1), "mag": (mag_f, mag_p, BB(-.195, -.085, -.168, -.015, .024), .0007, 1, 1100, 1)}
