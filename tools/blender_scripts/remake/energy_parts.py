# md remake: SM_Wpn_EnergyRifle "Arc" parts as distance fields, real metres. Barrel -Y, up +Z, +X = the gun's left (the side the player sees), origin at the top of the grip like the shipped one.
# Grip and trigger = the rifle's (x0.82). The front grip has the section the rifle's left-hand hold is solved for. The plasma cell sits in front of the trigger guard: the shipped place behind the grip is where the right forearm goes.
# Everything on top stays under the line from the aiming eye (y .105, z .1159) through the lower edge of the sight window.
BODY, METAL, GRIP, ACCENT, GLOW, GLASS = range(6)
SC = 1.0; BZ = .0252; HAND_WRIST = (.0520, -.2800, -.0515); SY, SZ = -.0252, .1159      # barrel axis, left wrist on the front grip, Socket_ADS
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
# ------------------------------------------------ shell with the open core window
SHL = [(.1060, .0040), (.1060, .0470), (.0900, .0620), (-.1960, .0600), (-.2280, .0530), (-.2360, .0440), (-.2360, -.0100), (-.2200, -.0180), (-.0600, -.0180), (-.0480, .0000)]
WCO = [(-.0080, .0500), (.0060, .0290), (-.0980, .0290), (-.1160, .0500)]; CORE_Z = .0400
LNE = [(.0960, .0280), (.0340, .0280), (.0180, .0140), (-.1180, .0140), (-.1420, .0340), (-.2290, .0340)]
ACP = [(.0860, .0370), (.0860, .0520), (.0200, .0520), (.0320, .0370)]
def shell_f(P):
    x, y, z = ax3(P); a = np.abs(x); hw = .0275 - .0030 * sstep(-.170, -.236, y); f = cmax(poly(SHL, y, z), a - hw, .0050); f = smax(f, a * .72 + z * .69 - .0535, .003); f = smax(f, a * .80 - z * .60 - .0265, .003)
    f = cut(f, poly(WCO, y, z)); f = cut(f, cmax(poly(WCO, y, z) - .0035, .0245 - a, .0020)); f = cut(f, rod(P, (0, -.0550, CORE_Z), .0155, .130))
    if FINE: f = cut(f, np.maximum(line(LNE, y, z) - .0016, hw - .0014 - a)); f = cut(f, np.maximum(np.abs(poly(ACP, y, z)) - .0005, hw - .0011 - a))
    for k in range(4): f = cut(f, cmax(np.maximum(np.abs(y - .0520 - k * .0110 + .35 * (z - .0130)) - .0026, np.abs(z - .0130) - .0070), .0245 - a, .0008))
    f = cut(f, cmax(poly([(-.1300, -.0060), (-.1480, .0200), (-.2180, .0200), (-.2100, -.0060)], y, z), .0225 - a, .0010))
    for k in range(5): f = np.minimum(f, cmax(np.maximum(np.abs(y + .1520 + k * .0130 + .60 * (z - .0070)) - .0036, np.abs(z - .0070) - .0128), np.maximum(a - .0246, .0200 - a), .0010))
    f = cut(f, np.maximum(rod(P, (0, 0, BZ), .0140, .60), y + .2290)); f = cut(f, rod(P, (0, -.1130, 0), .0236, .0500, 'Z', .0004))
    f = seam(f, P, .0275, [(-.1240, .0600), (-.1240, .0310), (-.1300, .0230)]); return pin(f, P, .0275, [(.0960, .0140), (.0100, .0560), (-.0400, .0060), (-.2260, .0080)], .0030)
def shell_p(P):
    x, y, z = ax3(P); a = np.abs(x); hw = .0275 - .0030 * sstep(-.170, -.236, y); s = full(P, BODY); s[(poly(WCO, y, z) < .0004) | (np.hypot(x, z - CORE_Z) < .0158) & (np.abs(y + .055) < .0655)] = METAL; s[(poly(WCO, y, z) < .0036) & (a > .0235) & (a < hw - .0004)] = METAL
    s[(line(LNE, y, z) < .0017) & (a > hw - .0024) & (a < hw + .0005)] = GLOW; s[(poly(ACP, y, z) < -.0004) & (a > .020)] = ACCENT; s[(poly([(-.1300, -.0060), (-.1480, .0200), (-.2180, .0200), (-.2100, -.0060)], y, z) < .0004) & (a < .0249) & (a > .0190)] = METAL; return s
def core_f(P):      # the lit core behind the window: rod, windings, end cups
    x, y, z = ax3(P); r = np.hypot(x, z - CORE_Z); f = cmax(r - .0078, np.abs(y + .0550) - .0630, .0006)
    for k in range(7): f = np.minimum(f, cmax(np.maximum(r - .0128, .0060 - r), np.abs(y + .0550 - (k - 3) * .0140) - .0030, .0012))
    return np.minimum(f, np.minimum(cmax(r - .0150, np.abs(y - .0050) - .0045, .0010), cmax(r - .0150, np.abs(y + .1150) - .0045, .0010)))
def core_p(P): x, y, z = ax3(P); r = np.hypot(x, z - CORE_Z); s = full(P, METAL); s[r < .0081] = GLOW; s[(r > .0122) & (np.abs(((y + .0550) / .0140 + .5) % 1 - .5) < .0012 / .0140) & (np.abs(y + .055) < .048)] = ACCENT; return s
# ------------------------------------------------ lower frame, guard and the cell's collar
LOW = [(.0940, .0060), (.0940, -.0080), (.0820, -.0195), (.0400, -.0228), (-.0500, -.0228), (-.0620, -.0260), (-.0700, -.0100), (-.0560, .0060)]
CY, CR = -.1130, .0225      # cell axis and radius
def lower_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, LOW, .0190, .003); g = np.abs(poly([(.0033, -.0197), (-.0115, -.0545), (-.0180, -.0580), (-.0470, -.0580), (-.0560, -.0510), (-.0580, -.0230)], y, z) + .0028) - .0028; f = np.minimum(f, np.maximum(cmax(g, a - .0060, .0016), z + .0200))
    r = np.hypot(x, y - CY); o = cmax(np.maximum(np.maximum(a, np.abs(y - CY)) - .0290, (a + np.abs(y - CY)) * .7071 - .0315), np.maximum(z + .0100, -.0380 - z), .0030); f = np.minimum(f, o); f = np.minimum(f, prof(P, [(-.0560, -.0120), (-.0560, -.0250), (-.0900, -.0300), (-.0900, -.0120)], .0140, .002))
    f = np.minimum(f, prof(P, [(-.1300, -.0100), (-.1300, -.0330), (-.1500, -.0330), (-.2100, -.0210), (-.2340, -.0170), (-.2340, -.0100)], .0200, .0030)); f = cut(f, np.maximum(r - CR - .0011, -.0600 - z)); f = cut(f, np.maximum(np.abs(z + .0290) - .0012, np.maximum(.0268 - np.maximum(a, np.abs(y - CY)), (a + np.abs(y - CY)) * .7071 - .040)))
    f = np.minimum(f, cmax(np.maximum(np.abs(y - CY) - .0080, np.abs(z + .0240) - .0085), np.maximum(a - .0312, .0262 - a), .0014)); f = np.minimum(f, rod(P, (0, .0360, -.0060), .0068, .0416, 'X', .0012)); f = np.minimum(f, cmax(box(P, (0, .0245, -.0040), (1, 0, 0), (0, 1, -.18), (0, .18, 1), (.0450, .0250, .0056), .0012), .0180 - a, .0008))
    return pin(f, P, .0190, [(.0760, -.0070), (-.0360, -.0110), (.0030, -.0130)], .0034)
def lower_p(P): x, y, z = ax3(P); a = np.abs(x); s = full(P, METAL); s[(a > .0292) & (np.abs(y - CY) < .0082)] = ACCENT; s[(np.abs(z + .0290) < .0013) & (np.maximum(a, np.abs(y - CY)) > .0262) & (a < .0291)] = GLOW; return s
def trig_f(P):
    q = P / .82; x, y, z = ax3(q); tr = np.maximum(np.abs(np.hypot(y + .016, z + .046) - .0300) - .0034, np.maximum(-.060 - z, np.maximum(z + .022, y + .030))); return .82 * cmax(tr, np.abs(x) - .0042, .0015)
def trig_p(P): return full(P, ACCENT)
GP = [(.046, -.020), (-.016, -.020), (-.020, -.030), (-.010, -.046), (-.012, -.062), (-.002, -.078), (-.003, -.094), (.006, -.112), (.004, -.130), (.012, -.137), (.056, -.140), (.064, -.130), (.058, -.090), (.052, -.050), (.060, -.032)]
def grip_f(P):
    q = P / .82; x, y, z = ax3(q); a = np.abs(x); w = .0165 + .0022 * np.sin((z + .055) * 42); f = smax(poly(GP, y, z), a - w, .016); pan = poly([(.040, -.044), (.004, -.044), (.008, -.110), (.048, -.114), (.046, -.080)], y, z)
    if FINE: f = f - .0010 * sstep(.0004, -.0012, pan) * (np.abs((z / .0072) % 1 - .5) < .30); f = cut(f, np.maximum(np.abs(pan - .0016) - .0005, w - .0010 - a))
    f = np.minimum(f, prof(q, [(.008, -.131), (.010, -.1425), (.058, -.1455), (.066, -.133)], .0165, .003)); return .82 * pin(f, q, .0160, [(.030, -.032)], .004)
def grip_p(P): s = full(P, GRIP); s[P[:, 2] < -.1095] = METAL; return s
# ------------------------------------------------ front grip: closed chassis, winding field on the flanks, rubber palm shelf, trough for the coil line
FE = [(-.2350, .0450), (-.4400, .0450), (-.4500, .0400), (-.4500, -.0080), (-.4400, -.0230), (-.2450, -.0230), (-.2350, -.0170)]
PALM = [(-.2460, -.0060), (-.2460, -.0400), (-.4320, -.0400), (-.4440, -.0060)]; WF = [(-.2520, .0180), (-.2600, .0330), (-.4400, .0330), (-.4400, .0180)]
def cz(y): return .0460 + (y + .4550) * .0800      # axis of the coil line: it drops toward the muzzle, out of the sight picture
def fore_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, FE, .0250, .0028); f = smax(f, a * .72 + z * .69 - .0440, .002); f = smax(f, a * .72 - z * .69 - .0247, .003); f = cut(f, np.hypot(x, z - cz(y)) - .0152)
    f = cut(f, np.maximum(np.maximum(poly(WF, y, z), .0232 - a), .0016 - np.abs((y / .0080) % 1 - .5) * .0080)); f = cut(f, np.maximum(np.abs(poly(WF, y, z) - .0016) - .0006, .0240 - a)) if FINE else f
    gr = np.maximum(np.abs(((y + np.abs(z + .02) * .6) / .0130) % 1 - .5) * .0130 - .0016, poly(PALM, y, z) + .001)
    for dp in (.0238 - a, .0235 - (a * .72 - z * .69), z + .0217): f = cut(f, np.maximum(gr, dp))
    return f
def fore_p(P):
    x, y, z = ax3(P); a = np.abs(x); s = full(P, BODY); s[np.hypot(x, z - cz(y)) < .0156] = METAL; s[(poly(PALM, y, z) < 0)] = GRIP; s[(poly(WF, y, z) < .0004) & (a > .0225)] = METAL; return s
# ------------------------------------------------ coil line along the top: lit conduit, five coils on yokes, two guard rods
CO = [-.2460 - k * .0450 for k in range(5)]
def line_f(P):
    x, y, z = ax3(P); w = z - cz(y); r = np.hypot(x, w); a = np.abs(x); f = cmax(r - .0062, np.maximum(-.4480 - y, y + .2230), .0008); f = np.minimum(f, np.maximum(np.hypot(a - .0108, w) - .0017, np.maximum(-.4440 - y, y + .2160)))
    for y0 in CO: f = np.minimum(f, cmax(np.maximum(r - .0140, .0050 - r), np.abs(y - y0) - .0070, .0018)); f = cut(f, np.maximum(np.abs(np.abs(y - y0) - .0024) - .0008, .0126 - r)); f = np.minimum(f, bx(P, (0, y0, (cz(y0) + .0380) / 2), (.0150, .0100, cz(y0) - .0380), .0010))
    f = np.minimum(f, smax(prof(P, [(-.2300, .0480), (-.2300, .0740), (-.2240, .0800), (-.2150, .0790), (-.1840, .0620), (-.1760, .0560), (-.1760, .0480)], .0155, .0030), a * .72 + z * .69 - .0600, .002)); return np.minimum(f, cmax(r - .0138, np.abs(y + .4440) - .0050, .0020))
def line_p(P):
    x, y, z = ax3(P); r = np.hypot(x, z - cz(y)); s = full(P, METAL); s[r < .0065] = GLOW
    for y0 in CO: s[(np.abs(y - y0) < .0016) & (r > .0128)] = ACCENT
    return s
# ------------------------------------------------ emitter: fins round a lit core, forked muzzle with the lens
def emit_f(P):
    x, y, z = ax3(P); w = z - BZ; r = np.hypot(x, w); a = np.abs(x); th = np.arctan2(w, x); f = cmax(r - .0115, np.maximum(-.5080 - y, y + .4380), .0006)
    for y0, R0 in ((-.4540, .0245), (-.4650, .0290), (-.4760, .0300), (-.4870, .0290)): f = np.minimum(f, cmax(r - R0, np.abs(y - y0) - .0031, .0014))
    f = np.minimum(f, cmax(r - .0250, np.abs(y + .4985) - .0055, .0020)); rb = 9 * np.ones(len(P), F)
    for t in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6): q = x * math.cos(t) + w * math.sin(t); v = -x * math.sin(t) + w * math.cos(t); rb = np.minimum(rb, cmax(cmax(np.abs(v) - .0050, np.abs(q - .0265) - .0045, .0012), np.abs(y + .4720) - .0265, .0030))
    f = np.minimum(f, rb); tn = cmax(cmax(np.abs(a - .0170 + .12 * (-y - .505)) - .0052, np.abs(w) - (.0165 - .20 * (-y - .505)), .0025), np.maximum(-.5460 - y, y + .4980), .0020); tn = cut(tn, np.maximum(cmax(np.abs(y + .5260) - .0110, np.abs(w) - .0018, .0006), .0150 - a)); f = np.minimum(f, tn)
    return np.minimum(f, np.linalg.norm((P - V(0, -.5010, BZ)) * V(1, .9, 1), axis=1) - .0118)
def emit_p(P):
    x, y, z = ax3(P); w = z - BZ; r = np.hypot(x, w); a = np.abs(x); s = full(P, METAL); s[(r < .0119) & (y > -.4935)] = GLOW; s[(y < -.5035) & (np.linalg.norm((P - V(0, -.5010, BZ)) * V(1, .9, 1), axis=1) < .0003 + .0118) & (a < .0117)] = GLOW
    for t in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6): q = x * math.cos(t) + w * math.sin(t); v = -x * math.sin(t) + w * math.cos(t); s[(np.abs(v) < .0052) & (q > .0236) & (np.abs(y + .4720) < .0268)] = BODY
    s[(y < -.5055) & (a > .0095) & (np.abs(y + .5260) < .0113) & (np.abs(w) < .0019) & (a < .0205)] = GLOW; s[(np.abs(y + .4985) < .0016) & (r > .0244)] = ACCENT; return s
# ------------------------------------------------ stock: slim beam with three capacitors in its slot
SLT = [(.1500, .0440), (.1560, .0620), (.2640, .0620), (.2740, .0440)]
def stock_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(.1020, .0600), (.1020, .0100), (.1120, .0100), (.1300, .0350), (.2920, .0370), (.3100, .0420), (.3100, .0660), (.2960, .0705), (.1200, .0700)], .0128, .0035); f = np.minimum(f, cmax(poly([(.1020, .0560), (.1020, .0060), (.1120, .0060), (.1260, .0320), (.1260, .0620), (.1120, .0640)], y, z), a - .0200, .003))
    f = cut(f, prof(P, SLT, .05, .0006)); f = cut(f, np.maximum(poly(SLT, y, z) - .0022, .0112 - a)); f = np.maximum(f, a * .75 + z * .66 - .0560); return pin(f, P, .0128, [(.2920, .0520)], .0030)
def stock_p(P): x, y, z = ax3(P); s = full(P, BODY); s[(y < .1270)] = METAL; s[(poly(SLT, y, z) < .0023) & (np.abs(x) < .0118)] = METAL; return s
def caps_f(P):
    x, y, z = ax3(P); r = np.hypot(x, z - .0530); f = np.maximum(r - .0030, np.maximum(.1440 - y, y - .2760))
    for y0 in (.1760, .2110, .2460): f = np.minimum(f, cmax(r - .0072, np.abs(y - y0) - .0145, .0018)); f = np.minimum(f, cmax(r - .0082, np.abs(np.abs(y - y0) - .0110) - .0030, .0012))
    return f
def caps_p(P):
    x, y, z = ax3(P); r = np.hypot(x, z - .0530); s = full(P, METAL)
    for y0 in (.1760, .2110, .2460): s[(np.abs(y - y0) < .0079) & (r > .0050)] = GLOW
    return s
def cheek_f(P):
    x, y, z = ax3(P); f = smax(prof(P, [(.1600, .0660), (.1600, .0690), (.1700, .0735), (.2620, .0735), (.2720, .0690), (.2720, .0660)], .0118, .003), np.abs(x) * .7 + z * .714 - .0570, .003)
    for k in range(7) if FINE else (): f = cut(f, np.maximum(np.abs(y - .1800 - k * .0120) - .0011, .0727 - z))
    return f
def pad_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(.3060, .0700), (.3190, .0760), (.3190, -.0380), (.3120, -.0380), (.3040, .0360)], .0120, .0025); f = np.minimum(f, smax(prof(P, [(.3180, .0800), (.3280, .0780), (.3370, .0660), (.3390, .0200), (.3340, -.0360), (.3270, -.0500), (.3180, -.0480)], .0150, .004), a - .0150, .001))
    for k in range(10): f = cut(f, np.maximum(np.abs(z - .0600 + k * .0112 + .5 * a) - .0016, .3335 - y))
    return f
def pad_p(P): return np.where(P[:, 1] < .3178, METAL, GRIP)
# ------------------------------------------------ sight grown out of the shell, charge gauge at the back
def sight_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(.0340, .0560), (.0260, .0640), (.0080, .0740), (-.0020, .1000), (-.0380, .1000), (-.0460, .0820), (-.0640, .0640), (-.0720, .0560)], .0135, .0030); f = cut(f, prof(P, [(.0000, .0760), (-.0080, .0920), (-.0320, .0920), (-.0380, .0760)], .05, .0010)); yc = y - SY - .18 * (z - .1159)
    o = cmax(cmax(a - .0195, np.abs(z - .1150) - .0180, .0085), np.abs(yc) - .0130, .0016); i = np.maximum(cmax(a - .0158, np.abs(z - SZ) - .0132, .0060), np.abs(y - SY) - .06); f = np.maximum(np.minimum(f, o), -i); f = cut(f, np.maximum(cmax(np.abs(yc) - .0070, np.abs(z - .1130) - .0070, .003), .0184 - a))
    return pin(f, P, .0135, [(-.0520, .0680), (.0140, .0660)], .0026)
def sight_p(P): x, y, z = ax3(P); a = np.abs(x); s = full(P, METAL); s[(z < .0985) & (a > .0098)] = BODY; s[(poly([(.0000, .0760), (-.0080, .0920), (-.0320, .0920), (-.0380, .0760)], y, z) < .0004)] = METAL; s[(z < .0985) & (z > .0605) & (a < .0128) & (y > -.0075 + (.1000 - z) * .385)] = GRIP; yc = y - SY - .18 * (z - .1159); s[(np.abs(yc) < .0070) & (np.abs(z - .1130) < .0070) & (a > .0178) & (a < .0190)] = ACCENT; return s
GN, GU, GC = np.array((0, .906, .423), F), np.array((0, -.423, .906), F), V(0, .0760, .0720)                  # gauge: face normal, face up, centre
def gauge_f(P):
    q = P - GC; n, u, x = q @ GN, q @ GU, P[:, 0]; r = np.hypot(x, u); th = np.arctan2(x, u); f = cmax(r - .0150, np.maximum(n - .0020, -.0190 - n), .0014); f = cut(f, np.maximum(r - .0122, -n)); f = np.minimum(f, cmax(r - .0036, np.abs(n) - .0012, .0006))
    f = np.minimum(f, np.maximum(np.maximum(np.maximum(r - .0112, .0066 - r), np.abs(((th / (2 * math.pi)) * 8 + .5) % 1 - .5) * 2 * math.pi / 8 * r - .0022), np.maximum(np.abs(n) - .0006, -(9 * (np.abs(th) < 2.7) - 1) * .001))); return np.minimum(f, prof(P, [(.0480, .0560), (.0560, .0660), (.0700, .0720), (.0880, .0560)], .0100, .0015))
def gauge_p(P):
    q = P - GC; n, u, x = q @ GN, q @ GU, P[:, 0]; r = np.hypot(x, u); th = np.arctan2(x, u); s = full(P, METAL); s[(np.abs(n) < .0008) & (r > .0064) & (r < .0114) & (np.abs(((th / (2 * math.pi)) * 8 + .5) % 1 - .5) * 2 * math.pi / 8 * r < .0023) & (np.abs(th) < 2.7)] = GLOW; s[(r < .0037) & (n > .0004)] = ACCENT; return s
# ------------------------------------------------ plasma cell (own object): lit canister wound with wire, two caps, four guard ribs, pull loop
def cell_f(P):
    x, y, z = ax3(P); y = y - CY; r = np.hypot(x, y); th = np.arctan2(y, x); f = cmax(r - .0160, np.abs(z + .0870) - .0430, .0008); f = np.minimum(f, cmax(r - CR, np.maximum(z + .0130, -.0500 - z), .0022)); f = np.minimum(f, cmax(r - CR, np.maximum(z + .1240, -.1500 - z), .0030))
    f = cut(f, np.maximum(np.abs(z + .0450) - .0010, CR - .0012 - r)); f = cut(f, np.maximum(np.abs(np.abs(z + .1360) - .0040) - .0010, CR - .0012 - r)); c = np.minimum(np.abs(x), np.abs(y)); m = np.maximum(np.abs(x), np.abs(y)); d1 = np.abs(x * .7071 + y * .7071), np.abs(x * .7071 - y * .7071)
    rib = np.minimum(np.maximum(d1[0] - .0030, np.maximum(d1[1] - CR + .0002, .0150 - d1[1])), np.maximum(d1[1] - .0030, np.maximum(d1[0] - CR + .0002, .0150 - d1[0]))); f = np.minimum(f, np.maximum(rib, np.abs(z + .0870) - .0440))
    pt = .0105; zz = (z + .0870 - pt * th / (2 * math.pi)); zz = zz - np.round(zz / pt) * pt; f = np.minimum(f, np.maximum(np.hypot(r - .0172, zz) - .0021, np.abs(z + .0870) - .0370))                                             # winding
    f = np.minimum(f, cmax(np.maximum(np.hypot(y, (z + .1500) * 1.0) - .0125, .0080 - np.hypot(y, z + .1500)), np.maximum(np.abs(x) - .0050, z + .1480), .0012)); return cut(f, np.maximum(r - .0100, -.0170 - z))
def cell_p(P):
    x, y, z = ax3(P); y = y - CY; r = np.hypot(x, y); s = full(P, METAL); s[(r < .0163) & (np.abs(z + .0870) < .0372)] = GLOW; d1 = np.abs(x * .7071 + y * .7071), np.abs(x * .7071 - y * .7071); s[((np.minimum(*d1) < .0032) & (r > .0196) & (np.abs(z + .0870) < .0368))] = BODY
    s[(z < -.1245) & (z > -.1496) & (r > .0150)] = BODY; s[(np.abs(np.abs(z + .1360) - .0040) < .0011) & (r > .0208) & (r < .0216)] = ACCENT; s[(np.abs(z + .0450) < .0011) & (r > .0208) & (r < .0216)] = ACCENT; s[z < -.1512] = GRIP; return s
def BB(y0, y1, z0, z1, w): return V(-w - .00013, y0 - .00017, z0 - .00019), V(w, y1, z1)      # odd offsets: see pistol_parts.py
PARTS = {  # field, paint, bounds, voxel, object (0 body, 1 cell), tris, symmetric half
    "shell": (shell_f, shell_p, BB(-.238, .108, -.020, .064, .029), .0008, 0, 2600, 1), "core": (core_f, core_p, BB(-.121, .011, .023, .057, .017), .0006, 0, 1000, 1), "lower": (lower_f, lower_p, BB(-.236, .096, -.060, .008, .033), .0007, 0, 1500, 1),
    "grip": (grip_f, grip_p, BB(-.020, .056, -.121, -.014, .017), .0007, 0, 620, 1), "trigger": (trig_f, trig_p, BB(-.046, -.020, -.052, -.015, .005), .0005, 0, 130, 1), "fore": (fore_f, fore_p, BB(-.452, -.233, -.025, .047, .027), .0008, 0, 1600, 1),
    "line": (line_f, line_p, BB(-.451, -.174, .030, .082, .018), .0006, 0, 1900, 1), "emit": (emit_f, emit_p, BB(-.548, -.436, -.007, .058, .033), .0006, 0, 1900, 1), "stock": (stock_f, stock_p, BB(.100, .312, .004, .072, .022), .0008, 0, 700, 1), "caps": (caps_f, caps_p, BB(.142, .278, .044, .062, .010), .0006, 0, 700, 1),
    "cheek": (cheek_f, rubber_p, BB(.158, .274, .064, .076, .013), .0006, 0, 150, 1), "pad": (pad_f, pad_p, BB(.302, .341, -.052, .082, .017), .0006, 0, 420, 1), "sight": (sight_f, sight_p, BB(-.074, .036, .054, .135, .021), .0006, 0, 1000, 1), "gauge": (gauge_f, gauge_p, BB(.046, .092, .054, .088, .017), .0005, 0, 500, 1),
    "cell": (cell_f, cell_p, BB(-.137, -.089, -.164, -.011, .024), .0006, 1, 3000, 0)}
