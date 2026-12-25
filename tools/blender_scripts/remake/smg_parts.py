# md remake: SM_Wpn_SMG "Wasp" parts as distance fields, real metres. Barrel -Y, up +Z, +X = the gun's left (the side the player sees), origin at the top of the grip like the shipped one.
# Overlapping plates like a wasp's abdomen on the receiver and the barrel jacket, a folded-back pair of wings that carries the sight. Grip and trigger = the rifle's (x0.82), the magazine runs through the grip like on the shipped gun.
# The stock is one thin spar: the forearm (third person, Run) comes to x -32 mm at z 25 and higher, x -10 mm at z 0. The front grip has the section the soldier's left glove closes around in the Smg clips.
BODY, METAL, GRIP, ACCENT, GLOW, GLASS = range(6)
SC = 1.0; BZ = .0350; SY, SZ = -.0480, .1135      # barrel axis, Socket_ADS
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
# ------------------------------------------------ receiver: three plates, each flaring over the front of the next one behind it
RCV = [(.1000, .0010), (.1000, .0500), (.0850, .0670), (-.1500, .0670), (-.1780, .0600), (-.1960, .0470), (-.1960, .0010)]
EDGE = [.1400, .0330, -.0960, -.2300]; WIN = [(-.0240, .0460), (-.0290, .0240), (-.0820, .0240), (-.0770, .0460)]
THR = [(-.1400, .0070), (-.1500, .0440), (-.1580, .0600), (-.2100, .0600), (-.2100, .0070)]      # thumb rest on both sides, where the soldier's thumb lies
def plate(y, z):
    """slanted plate coordinate, 0 at the front edge of a plate and 1 at its rear edge, and the distance to the nearest gap"""
    u = y + .45 * (z - .035); t = np.zeros_like(y); g = np.full_like(y, 9)
    for a, b in zip(EDGE, EDGE[1:]): m = (u <= a) & (u > b); t[m] = (u[m] - b) / (a - b)
    for e in EDGE[1:3]: g = np.minimum(g, np.abs(u - e))
    return t, g * .912
def rcv_f(P):
    x, y, z = ax3(P); a = np.abs(x); t, g = plate(y, z); w = .0004 + .0026 * t; f = cmax(poly(RCV, y, z), a - .0232 - w, .0035); f = smax(f, a * .72 + z * .69 - .0520 - w, .002); f = smax(f, a * .80 - z * .60 - .0185 - w, .002)
    f = cut(f, np.maximum(g - .0011, np.minimum(.0212 - a, .0500 - a * .72 - z * .69)))
    f = cut(f, cmax(poly(WIN, y, z), .0060 - a, .0004)); f = cut(f, cmax(poly(WIN, y, z) - .0030, .0236 - a, .0014))                                                     # ejection windows, both sides
    for k in range(4): f = cut(f, cmax(np.maximum(np.abs(y - .0520 - k * .0105 + .45 * (z - .0260)) - .0024, np.abs(z - .0260) - .0100), .0222 - a, .0008))
    f = cut(f, cmax(np.maximum(np.abs(z - .0520) - .0024, np.abs(y + .1270) - .0150), .0170 - a, .0004)); sc_ = poly(THR, y, z); f = cut(f, smax(sc_, .0172 + .30 * np.clip(.0040 + sc_, 0, .004) - a, .0020))
    for k in range(6): f = cut(f, np.maximum(np.maximum(np.abs(y + .1540 + k * .0062 + .20 * (z - .03)) - .0011, sc_ + .0040), .0162 - a)) if FINE else f
    f = cut(f, bx(P, (0, .0, -.004), (.0230, .0700, .0180), .0005)); f = cut(f, np.maximum(np.hypot(x, z - BZ) - .0150, y + .1720)); f = cut(f, np.maximum(np.maximum(np.abs(np.maximum(np.abs(y - .0540) - .0230, a - .0090)) - .0006, .0658 - z), 0 * x - 1)) if FINE else f; f = cut(f, cmax(np.maximum(a - .0065, np.abs(((y - .0540) / .0110 + .5) % 1 - .5) * .0110 - .0018), np.maximum(.0655 - z, np.abs(y - .0540) - .0190), .0004)); return pin(f, P, .0245, [(.0880, .0100), (-.1060, .0080)], .0030)
def rcv_p(P):
    x, y, z = ax3(P); a = np.abs(x); t, g = plate(y, z); s = full(P, BODY); s[(g < .0013) & (np.minimum(.0212 - a, .0500 - a * .72 - z * .69) > -.0009)] = ACCENT; s[(poly(WIN, y, z) < .0033) & (a < .0244) & (a > .0225)] = ACCENT; s[(poly(WIN, y, z) < .0004) & (a < .0234)] = METAL
    s[(np.abs(z - .0520) < .0026) & (np.abs(y + .1270) < .0152) & (a < .0205)] = METAL; s[(poly(THR, y, z) < -.0012) & (a > .0150) & (a < .0192)] = GRIP; return s
def bolt_f(P):      # bolt behind the windows, charging tabs in the front slots
    x, y, z = ax3(P); a = np.abs(x); f = cmax(cmax(a - .0165, np.abs(z - .0350) - .0125, .0040), np.abs(y + .0530) - .0330, .0010); f = cut(f, np.maximum(np.maximum(np.abs(y + .0640) - .0110, np.abs(z - .0370) - .0060), .0130 - a))
    for k in range(3): f = cut(f, np.maximum(np.abs(y + .0330 + k * .0050) - .0009, .0154 - a))
    return np.minimum(f, cmax(np.maximum(np.abs(z - .0520) - .0019, np.maximum(-.1330 - y, y + .1210)), np.maximum(a - .0205, .0160 - a), .0004))
def tab_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = cmax(poly([(-.1190, .0480), (-.1180, .0560), (-.1330, .0580), (-.1360, .0480)], y, z), np.maximum(a - .0315, .0190 - a), .0014)
    for k in range(3): f = cut(f, np.maximum(np.abs(y + .1225 + k * .0038) - .0007, .0305 - a))
    return f
# ------------------------------------------------ lower frame and guard
LOW = [(.0920, .0060), (.0920, -.0060), (.0800, -.0160), (.0400, -.0200), (-.0480, -.0200), (-.0640, -.0250), (-.1180, -.0330), (-.1680, -.0330), (-.1745, -.0165), (-.1920, -.0125), (-.1920, .0060)]
def yc(z): return .0115 - .15 * z      # middle of the magazine
def lower_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, LOW, .0188, .0030); g = np.abs(poly([(.0033, -.0160), (-.0115, -.0545), (-.0180, -.0580), (-.0470, -.0580), (-.0580, -.0500), (-.0660, -.0230)], y, z) + .0028) - .0028; f = np.minimum(f, np.maximum(cmax(g, a - .0060, .0016), z + .0180))
    f = cut(f, cmax(poly([(-.0760, -.0060), (-.0840, -.0190), (-.1240, -.0245), (-.1160, -.0060)], y, z), .0170 - a, .0008)); f = cut(f, np.maximum(np.maximum(a - .0112, np.abs(y - yc(z)) - .0146), z - .0050))
    f = np.minimum(f, rod(P, (0, .0400, -.0060), .0066, .0412, 'X', .0012)); f = np.minimum(f, cmax(box(P, (0, .0290, -.0040), (1, 0, 0), (0, 1, -.18), (0, .18, 1), (.0446, .0240, .0052), .0012), .0178 - a, .0008)); f = np.minimum(f, rod(P, (0, -.0040, -.0110), .0042, .0402, 'X', .0010))
    return pin(f, P, .0188, [(.0760, -.0060), (-.0560, -.0130), (-.1820, -.0060)], .0032)
def lower_p(P): x, y, z = ax3(P); a = np.abs(x); s = full(P, METAL); s[(a > .0189) & (np.hypot(y + .0040, z + .0110) < .0044)] = ACCENT; return s
def trig_f(P):
    q = P / .82; x, y, z = ax3(q); tr = np.maximum(np.abs(np.hypot(y + .016, z + .046) - .0300) - .0034, np.maximum(-.060 - z, np.maximum(z + .022, y + .030))); return .82 * cmax(tr, np.abs(x) - .0042, .0015)
def trig_p(P): return full(P, ACCENT)
GP = [(.046, -.020), (-.016, -.020), (-.020, -.030), (-.010, -.046), (-.012, -.062), (-.002, -.078), (-.003, -.094), (.006, -.112), (.004, -.130), (.012, -.137), (.056, -.140), (.064, -.130), (.058, -.090), (.052, -.050), (.060, -.032)]
def grip_f(P):
    q = P / .82; x, y, z = ax3(q); a = np.abs(x); w = np.maximum(.0165 + .0022 * np.sin((z + .055) * 42), .0168); f = smax(poly(GP, y, z), a - w, .012); pan = poly([(.040, -.044), (.004, -.044), (.008, -.110), (.048, -.114), (.046, -.080)], y, z)
    if FINE: h = np.abs(((y + z * .6) / .0062) % 1 - .5) + np.abs(((y - z * .6) / .0062) % 1 - .5); f = f - .0010 * sstep(.0004, -.0012, pan) * np.clip(h, 0, 1); f = cut(f, np.maximum(np.abs(pan - .0016) - .0005, w - .0010 - a))
    f = np.minimum(f, prof(q, [(.002, -.1290), (.000, -.1480), (.0700, -.1530), (.0720, -.1330)], .0190, .003)); f = .82 * f; x, y, z = ax3(P); return cut(f, np.maximum(cmax(np.abs(x) - .0109, np.abs(y - yc(z)) - .0141, .0026), z - .01))
def grip_p(P): x, y, z = ax3(P); s = full(P, GRIP); s[z < -.1062] = METAL; s[(np.abs(x) < .0115) & (np.abs(y - yc(z)) < .0149)] = METAL; return s
# ------------------------------------------------ front grip: waisted rubber body on a metal root, foot cap
def fg_y(z): return -.1500 + .10 * (z + .0750)
def fore_f(P):
    x, y, z = ax3(P); a = np.abs(x); w = curve([-.130, -.112, -.085, -.060, -.040, -.030], [.0142, .0136, .0146, .0138, .0146, .0150], z); d = curve([-.130, -.112, -.085, -.060, -.040, -.030], [.0178, .0168, .0184, .0172, .0186, .0195], z); v = y - fg_y(z)
    f = cmax(smax(a - w, np.abs(v) - d, .0190), np.maximum(-.1200 - z, z + .0360), .0010)
    for k in range(7) if FINE else (): f = cut(f, np.maximum(np.abs(z + .0500 + k * .0095 - .25 * a) - .0011, .0118 - np.abs(v)))
    if FINE: pn = np.maximum(np.abs(v) - .0095, np.abs(z + .0790) - .0300); h = np.abs(((v + z * .6) / .0056) % 1 - .5) + np.abs(((v - z * .6) / .0056) % 1 - .5); f = f - .0008 * sstep(.0004, -.0010, pn) * np.clip(h, 0, 1)
    f = np.minimum(f, cmax(smax(a - .0158, np.abs(v) - .0200, .0170), np.maximum(-.1285 - z, z + .1185), .0022)); f = np.minimum(f, cmax(smax(a - .0165, np.abs(y + .1460) - .0225, .0120), np.maximum(-.0400 - z, z + .0300), .0020)); return f
def fore_p(P): x, y, z = ax3(P); s = full(P, GRIP); s[z > -.0362] = METAL; s[(z < -.1192)] = METAL; return s
# ------------------------------------------------ barrel jacket: five plates getting smaller to the front, lit ring under the first gap, needle muzzle
NJ, JP, JL = 5, .0246, .0226
def oct8(x, w): a, b = np.abs(x), np.abs(w); return smax(smax(a * 1.04, b, .004), (a + b) * .7420, .004)
def jack_f(P):
    x, y, z = ax3(P); w = z - BZ; r = np.hypot(x, w); o = oct8(x, w); a = np.abs(x); f = 9 * np.ones(len(P), F)
    for k in range(NJ):
        y0 = -.1950 - k * JP; Rk = .0268 - k * .0019; t = np.clip((y0 - (y - .20 * w)) / JL, 0, 1); q = cmax(o - (Rk - .0030 * t), np.abs(y - .20 * w - y0 + JL / 2) - JL / 2, .0014); q = np.maximum(q, .0128 - r)
        q = cut(q, cmax(np.maximum(np.abs(w - .0010) - .0032, np.abs(y - .20 * w - y0 + JL / 2 + .0010) - .0068), .0120 - a, .0008)); q = cut(q, cmax(np.maximum(a - .0040, np.abs(y - .20 * w - y0 + JL / 2 + .0010) - .0068), .0120 - w, .0008)); f = np.minimum(f, q)
    return f
def jack_p(P):
    x, y, z = ax3(P); w = z - BZ; s = full(P, BODY); o = oct8(x, w)
    for k in range(NJ): y0 = -.1950 - k * JP; s[(np.abs(y - .20 * w - y0) < .0022) & (o > .0268 - k * .0019 - .0012)] = ACCENT if k in (1, 3) else BODY
    s[np.hypot(x, w) < .0132] = METAL; return s
def barrel_f(P):
    x, y, z = ax3(P); w = z - BZ; r = np.hypot(x, w); f = cmax(r - .0134, np.maximum(-.3190 - y, y + .1700), .0006); f = np.minimum(f, cmax(r - .0162, np.maximum(-.3240 - y, y + .3150), .0012)); f = np.minimum(f, cmax(r - .0112, np.maximum(-.3300 - y, y + .3000), .0006))
    R1 = .0146 - .0024 * np.clip((-.3290 - y) / .0270, 0, 1); f = np.minimum(f, cmax(r - R1, np.maximum(-.3560 - y, y + .3280), .0014)); th = np.arctan2(w, x)
    for t in range(6): c = math.pi * (t + .5) / 3; q = x * math.cos(c) + w * math.sin(c); v = -x * math.sin(c) + w * math.cos(c); f = cut(f, cmax(np.maximum(np.abs(v) - .0021, np.abs(y + .3410) - .0080), .0066 - q, .0004))
    return cut(f, np.maximum(r - .0056 - np.maximum(-.3530 - y, 0) * .8, y + .2900))
def barrel_p(P): x, y, z = ax3(P); r = np.hypot(x, z - BZ); s = full(P, METAL); s[(np.abs(((-.1950 - y) / JP + .5) % 1 - .5) < .30) & (y < -.2000) & (y > -.3100) & (r > .0130)] = GLOW; s[(y < -.3245) & (y > -.3275) & (r > .0100)] = ACCENT; return s
# ------------------------------------------------ stock: hinge block, one thin spar with a brace, short butt pad
def stock_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(.0960, .0540), (.0960, .0080), (.1080, .0080), (.1150, .0180), (.1150, .0500), (.1070, .0580)], .0165, .0028); f = cut(f, np.maximum(np.abs(z - .0330) - .0012, .0152 - a)) if FINE else f
    s = prof(P, [(.1080, .0360), (.1080, .0560), (.1200, .0600), (.2050, .0600), (.2150, .0660), (.2180, .0660), (.2180, .0020), (.2130, .0020), (.2040, .0200), (.1960, .0290), (.1740, .0340)], .0080, .0022); s = cut(s, prof(P, [(.1440, .0420), (.1500, .0525), (.1990, .0525), (.2030, .0470), (.2000, .0370), (.1780, .0410)], .05, .0004)); s = cut(s, np.maximum(poly([(.1440, .0420), (.1500, .0525), (.1990, .0525), (.2030, .0470), (.2000, .0370), (.1780, .0410)], y, z) - .0020, .0066 - a)); s = np.maximum(s, a * .8 + z * .6 - .0398 - .0040 * sstep(.200, .215, y))
    f = np.minimum(f, s); f = np.minimum(f, rod(P, (0, .1060, .0330), .0052, .0372, 'X', .0010)); return pin(f, P, .0080, [(.1260, .0480)], .0026)
def stock_p(P): x, y, z = ax3(P); s = full(P, BODY); s[y < .1155] = METAL; s[(poly([(.1440, .0420), (.1500, .0525), (.1990, .0525), (.2030, .0470), (.2000, .0370), (.1780, .0410)], y, z) < .0022) & (np.abs(x) < .0070)] = METAL; s[(np.abs(x) > .0172) & (np.hypot(y - .106, z - .033) < .0054)] = ACCENT; return s
def pad_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = smax(prof(P, [(.2170, .0720), (.2270, .0735), (.2340, .0660), (.2318, .0350), (.2350, .0080), (.2280, -.0060), (.2170, -.0050)], .0122, .0030), a - .0122, .001)
    for k in range(7): f = cut(f, np.maximum(np.abs(z - .0620 + k * .0098 + .5 * a) - .0014, .2295 - y))
    return f
# ------------------------------------------------ wings: two blades sweeping up from the receiver's shoulders to carry the reflex window
WNG = [(.0120, .0640), (-.0080, .0690), (-.0260, .0880), (-.0320, .1010), (-.0620, .1010), (-.0780, .0830), (-.1220, .0750), (-.1440, .0640)]; WH = [(-.0340, .0760), (-.0440, .0920), (-.0600, .0920), (-.0700, .0800), (-.0760, .0760)]
def wing_f(P):
    x, y, z = ax3(P); a = np.abs(x); xc = .0140 + .10 * np.clip(.0980 - z, 0, .04); f = cmax(poly(WNG, y, z), np.abs(a - xc) - .0024, .0010); f = cut(f, cmax(poly(WH, y, z), 0 * x - .05, .0006)); f = cut(f, np.maximum(line([(-.0800, .0775), (-.1240, .0700)], y, z) - .0010, xc + .0016 - a)) if FINE else f
    b = prof(P, [(.0080, .0640), (.0000, .0705), (-.1000, .0705), (-.1160, .0640)], .0150, .0014)
    for k in range(5): b = cut(b, np.maximum(np.abs(y + .0120 + k * .0190) - .0016, .0692 - z))
    return np.minimum(f, b)
def wing_p(P): x, y, z = ax3(P); a = np.abs(x); xc = .0140 + .10 * np.clip(.0980 - z, 0, .04); s = full(P, BODY); s[(a < xc - .0020) | (z < .0706) & (a < .0150)] = GRIP; s[(line([(-.0800, .0775), (-.1240, .0700)], y, z) < .0012) & (a > xc + .0010)] = ACCENT; s[(line([(.0120, .0640), (-.0080, .0690), (-.0260, .0880), (-.0320, .1010)], y, z) < .0012) & (z > .0660)] = GRIP; return s
def sight_f(P):
    x, y, z = ax3(P); a = np.abs(x); yy = y - SY - .22 * (z - SZ); o = cmax(cmax(cmax(a - .0186, np.abs(z - .1132) - .0162, .0090), a * .5 + (z - .1132) * .866 - .0190, .001), np.abs(yy) - .0145, .0018); i = np.maximum(cmax(a - .0150, np.abs(z - SZ) - .0122, .0070), np.abs(y - SY) - .06); f = np.maximum(o, -i)
    f = cut(f, cmax(poly([(-.0560, .1060), (-.0400, .1060), (-.0370, .1180), (-.0530, .1180)], y, z), .0174 - a, .0008)); f = cut(f, np.maximum(np.maximum(np.abs(yy) - .0110, np.abs(((yy + .05) / .0044) % 1 - .5) * .0044 - .0008), .1284 - z)); f = np.minimum(f, cmax(np.maximum(a - .0050, np.abs(y + .0430) - .0090), np.abs(z - .1000) - .0014, .0008))
    return np.minimum(f, cmax(rod(P, (0, -.0480, .1010), .0046, .0430, 'X', .0010), .0170 - a, .0004))
def sight_p(P): x, y, z = ax3(P); a = np.abs(x); s = full(P, METAL); s[(poly([(-.0560, .1060), (-.0400, .1060), (-.0370, .1180), (-.0530, .1180)], y, z) < 0) & (a > .0165) & (a < .0180)] = ACCENT; s[(y - SY - .22 * (z - SZ) > .0128)] = GRIP; return s
# ------------------------------------------------ magazine (own object): slim column, witness slots with the rounds, ribbed boot where the hand takes it
MP = (0, .0200, -.0100)
def mag_f(P):
    x, y, z = ax3(P); a = np.abs(x); v = y - yc(z); f = cmax(cmax(a - .0100, np.abs(v) - .0132, .0030), np.maximum(-.2000 - z, z + .0100 - .25 * np.minimum(v, 0)), .0008); f = np.minimum(f, cmax(rod(P, (0, .0080, -.0080), .0044, .0150, 'Y', .0014), z + .0050, .0002))
    bt = cmax(smax(a - .0136, np.abs(v) - .0172, .0100), np.maximum(-.2060 - z, z + .1370 + .20 * v), .0022)
    for k in range(5): bt = cut(bt, np.maximum(np.abs(z + .1520 + k * .0095 - .30 * np.abs(v)) - .0014, np.maximum(.0128 - a, np.abs(v) - .0105)))
    f = np.minimum(f, bt); f = np.minimum(f, cmax(smax(a - .0158, np.abs(v + .0010) - .0200, .0100), np.maximum(-.2120 - z, z + .1995), .0022))
    for k in range(4): f = cut(f, cmax(np.maximum(np.abs(v - .0010) - .0060, np.abs(z + .0420 + k * .0230 - .30 * v) - .0042), .0080 - a, .0008))
    return f
def mag_p(P):
    x, y, z = ax3(P); a = np.abs(x); v = y - yc(z); s = full(P, METAL); s[(z < -.1370 - .20 * v + .0004) & (np.maximum(a / .0136, np.abs(v) / .0172) > .72)] = GRIP; s[z < -.1998] = ACCENT; s[(z > -.0110) & (np.hypot(x, z + .0080) < .0046)] = ACCENT
    for k in range(4): s[(np.abs(v - .0010) < .0061) & (np.abs(z + .0420 + k * .0230 - .30 * v) < .0043) & (a < .0084)] = GLOW
    return s
def BB(y0, y1, z0, z1, w): return V(-w - .00013, y0 - .00017, z0 - .00019), V(w, y1, z1)      # odd offsets: see pistol_parts.py
PARTS = {  # field, paint, bounds, voxel, object (0 body, 1 magazine), tris, symmetric half
    "receiver": (rcv_f, rcv_p, BB(-.198, .102, -.001, .069, .028), .0008, 0, 3100, 1), "bolt": (bolt_f, metal_p, BB(-.135, -.018, .021, .055, .021), .0006, 0, 420, 1), "tabs": (tab_f, trig_p, BB(-.138, -.116, .046, .060, .033), .0005, 0, 160, 1), "lower": (lower_f, lower_p, BB(-.194, .094, -.060, .008, .024), .0007, 0, 1500, 1),
    "grip": (grip_f, grip_p, BB(-.020, .061, -.128, -.014, .018), .0007, 0, 900, 1), "trigger": (trig_f, trig_p, BB(-.046, -.020, -.052, -.015, .005), .0005, 0, 130, 1), "fore": (fore_f, fore_p, BB(-.178, -.121, -.131, -.028, .018), .0006, 0, 800, 1), "jacket": (jack_f, jack_p, BB(-.324, -.186, .006, .064, .028), .0006, 0, 3100, 1),
    "barrel": (barrel_f, barrel_p, BB(-.358, -.168, .016, .054, .018), .0006, 0, 1300, 1), "stock": (stock_f, stock_p, BB(.094, .220, .000, .068, .020), .0006, 0, 700, 1), "pad": (pad_f, rubber_p, BB(.215, .237, -.008, .075, .014), .0006, 0, 340, 1), "wings": (wing_f, wing_p, BB(-.146, .014, .062, .103, .021), .0006, 0, 1000, 1),
    "sight": (sight_f, sight_p, BB(-.070, -.026, .094, .132, .023), .0005, 0, 1100, 1), "mag": (mag_f, mag_p, BB(-.010, .066, -.214, -.002, .017), .0006, 1, 2400, 1)}
