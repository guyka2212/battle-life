# md remake: SM_Wpn_Sniper parts as distance fields, real metres. Barrel -Y, up +Z, +X = the gun's left (ejection and bolt side), origin at the top of the grip like the shipped one.
# Grip and trigger = the rifle's (x0.82), so both right gloves fit. The forend has the section the rifle's left-hand hold is solved for (first and third person).
# Scope: the inner wall, front rim, lens and reticle are the shipped ones to the millimetre (eye 0.13 m behind Socket_ADS, 22 degree view); nothing else may enter the 6 degree cone from that eye.
# The stock is a slim beam at z 34..74 mm: the band that stays clear of forearm and upper arm in the rifle clips.
BODY, METAL, GRIP, ACCENT, GLOW, GLASS = range(6)
SC = 1.0; BZ, XZ = .024, .030; HAND_WRIST = (.0520, -.2900, -.0515); AY, SZ = -.0060, .1416      # barrel axis, bolt axis, left wrist on the forend, Socket_ADS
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
# ------------------------------------------------ action
ACPR = [(.106, -.002), (.106, .046), (.090, .064), (-.232, .064), (-.248, .054), (-.248, -.002)]
FLK = [(.088, .006), (.088, .034), (.070, .048), (-.004, .048), (-.018, .056), (-.096, .056), (-.112, .044), (-.226, .040), (-.238, .030), (-.238, .012), (-.226, .006)]
STRIP = [(-.128, .014), (-.120, .022), (-.216, .022), (-.224, .014)]
CELL = [(-.132 - k * .0115, .0310) for k in range(5)]                      # five cells: the magazine holds five
PORT = (.022, -.044, .034); PS = (.022, .078, .024)
def roof(P, k=.0525): return np.abs(P[:, 0]) * .75 + P[:, 2] * .66 - k
def action_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = smax(prof(P, ACPR, .0205, .0050), roof(P), .002); f = np.minimum(f, np.maximum(prof(P, FLK, .0236, .0028), roof(P, .0505)))
    f = np.minimum(f, cmax(cmax(np.abs(y + .2420) - .0085, cmax(a - .0225, np.abs(z - .0250) - .0330, .008), .002), roof(P, .0530), .001))      # barrel nut
    f = cut(f, bx(P, PORT, PS, .002)); f = cut(f, rod(P, (0, .010, XZ), .0128, .240)); f = np.minimum(f, bx(P, (.0236, -.044, .0195), (.0030, .080, .0036), .0008))
    f = cut(f, np.maximum(bx(P, (.020, .054, .0480), (.030, .092, .0110), .0015), 0 - x)); f = cut(f, np.maximum(bx(P, (.020, .0240, .0332), (.030, .0140, .0340), .0015), 0 - x))                                      # bolt raceway with its locking notch
    f = cut(f, bx(P, (.0220, .06165, .0375), (.0360, .07610, .0130), .0004))                                    # room for the raised handle stem (same cut as sniper_bolt_fix.py)
    f = cut(f, cmax(poly(STRIP, y, z), .0227 - a, .0002))
    for y0, z0 in CELL if FINE else (): f = cut(f, cmax(np.maximum(np.abs(y - y0 + .35 * (z - z0)) - .0036, np.abs(z - z0) - .0046), .0226 - a, .0002))
    for k in range(5): f = cut(f, np.maximum(np.maximum(np.abs(y + .012 - k * .0110 + .35 * (z - .026)) - .0021, np.abs(z - .026) - .0085), np.where(x > 0, 9., .0218 - a)))                                           # slots on the plain side
    f = seam(f, P, .0236, [(-.106, .006), (-.106, .050)]); f = cut(f, np.maximum(np.hypot(x, z - BZ) - .0132, y + .232)); f = np.maximum(f, y - .1060)
    return pin(f, P, .0236, [(.078, .014), (-.232, .020), (-.092, .012), (.004, .012)], .0036)
def action_p(P):
    x, y, z = ax3(P); a = np.abs(x); s = full(P, BODY); s[y < -.2333] = METAL; s[(bx(P, PORT, PS, .002) < .0004) & (x > .004)] = METAL; s[(np.abs(y + .044) < .0405) & (np.abs(z - .0195) < .0020) & (x > .0239)] = METAL
    s[(bx(P, (.020, .054, .0480), (.030, .092, .0110), .0015) < .0004) | (bx(P, (.020, .0240, .0332), (.030, .0140, .0340), .0015) < .0004)] = METAL; s[(poly(STRIP, y, z) < 0) & (a > .0222) & (a < .0231)] = ACCENT
    for y0, z0 in CELL: s[(np.abs(y - y0 + .35 * (z - z0)) < .0035) & (np.abs(z - z0) < .0045) & (a > .0220) & (a < .0238)] = GLOW
    return s
# ------------------------------------------------ bolt (own object, pivot on the bolt axis): turn about the barrel axis ~55 degrees up, then slide back 60 mm
BOLT_PIVOT = (0, .0240, XZ); HNDL = np.array((.940, 0, -.342), F)
def bolt_f(P):
    x, y, z = ax3(P); r = np.hypot(x, z - XZ); f = cmax(r - .0112, np.maximum(-.0830 - y, y - .0900), .0012)
    for k in range(4): f = cut(f, np.maximum(np.maximum(np.abs(y + .052 - k * .020) - .0070, np.abs(z - XZ - .002) - .0018), .0098 - x))                                                       # relief cuts in the bolt body
    f = np.minimum(f, cmax(r - .0126, np.abs(y - .0990) - .0100, .0022)); f = np.minimum(f, cmax(r - .0060, np.abs(y - .1100) - .0030, .0010))                                              # shroud, cocking indicator
    q = P - V(0, .0240, XZ); t = q @ HNDL; w = q - t[:, None] * HNDL; rr = np.sqrt((w * w).sum(1)); f = np.minimum(f, cmax(rr - .0046 - .0012 * sstep(.034, .014, t), np.maximum(.0040 - t, t - .0440), .0008))
    kn = cmax(rr - (.0098 - .0020 * sstep(.046, .036, t)), np.maximum(.0350 - t, t - .0600), .0025); th = np.arctan2(w[:, 1], w[:, 0] * .342 + w[:, 2] * .940)
    if FINE: kn = cut(kn, np.maximum(np.maximum(.0092 - rr, np.abs(t - .0480) - .0085), np.abs(((th / (2 * math.pi)) * 14) % 1 - .5) - .20))
    return np.minimum(f, kn)
def bolt_p(P):
    x, y, z = ax3(P); s = full(P, METAL); q = P - V(0, .0240, XZ); s[(q @ HNDL > .0352) & (np.abs(y - .024) < .012)] = GRIP; s[y > .1088] = ACCENT; return s
# ------------------------------------------------ lower receiver, magazine well, guard
LOW = [(.094, .004), (.094, -.008), (.082, -.0195), (.040, -.0228), (-.050, -.0228), (-.056, -.0290), (-.152, -.0310), (-.166, -.0240), (-.180, -.0060), (-.180, .004)]
WELL = [(-.0530, -.004), (-.0530, -.0320), (-.0480, -.0380), (-.1600, -.0390), (-.1550, -.0290), (-.1600, -.004)]
def lower_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, LOW, .0185, .003); f = np.minimum(f, prof(P, WELL, .0215, .0025)); f = cut(f, prof(P, [(-.0605, -.010), (-.0605, -.060), (-.1470, -.060), (-.1470, -.010)], .0170, .0004))
    for k in range(3): f = cut(f, np.maximum(np.abs(z + .0125 + k * .0066) - .0014, np.maximum(np.abs(y + .104) - .030 + k * .003, .0205 - a)))
    g = np.abs(poly([(.0033, -.0197), (-.0115, -.0545), (-.0180, -.0580), (-.0470, -.0580), (-.0560, -.0510), (-.0600, -.0230)], y, z) + .0028) - .0028; f = np.minimum(f, np.maximum(cmax(g, a - .0058, .0016), z + .0200))
    f = np.minimum(f, rod(P, (0, -.0500, -.0250), .0042, .0390, 'X', .0010)); f = np.minimum(f, rod(P, (0, .0360, -.0060), .0068, .0406, 'X', .0012)); f = np.minimum(f, cmax(box(P, (0, .0245, -.0040), (1, 0, 0), (0, 1, -.18), (0, .18, 1), (.0440, .0250, .0056), .0012), .0176 - a, .0008))      # magazine release, safety
    return pin(f, P, .0185, [(.076, -.0070), (-.0360, -.0110), (.0030, -.0130), (-.1690, -.0060)], .0034)
def lower_p(P):
    x, y, z = ax3(P); a = np.abs(x); s = full(P, METAL); s[(y < -.0475) & (y > -.162) & (z < -.0325) & (a > .0172)] = BODY; s[(a > .0194) & (np.hypot(y - .0360, z + .0060) < .0070)] = GRIP; s[(a > .0184) & (np.hypot(y + .0500, z + .0250) < .0045)] = ACCENT; return s
def trig_f(P):
    q = P / .82; x, y, z = ax3(q); tr = np.maximum(np.abs(np.hypot(y + .016, z + .046) - .0300) - .0034, np.maximum(-.060 - z, np.maximum(z + .022, y + .030))); return .82 * cmax(tr, np.abs(x) - .0042, .0015)
def trig_p(P): return full(P, ACCENT)
GP = [(.046, -.020), (-.016, -.020), (-.020, -.030), (-.010, -.046), (-.012, -.062), (-.002, -.078), (-.003, -.094), (.006, -.112), (.004, -.130), (.012, -.137), (.056, -.140), (.064, -.130), (.058, -.090), (.052, -.050), (.060, -.032)]
def grip_f(P):
    q = P / .82; x, y, z = ax3(q); a = np.abs(x); w = .0165 + .0022 * np.sin((z + .055) * 42); f = smax(poly(GP, y, z), a - w, .016); pan = poly([(.040, -.044), (.004, -.044), (.008, -.110), (.048, -.114), (.046, -.080)], y, z)
    if FINE: f = f - .0010 * sstep(.0004, -.0012, pan) * (np.abs((z / .0072) % 1 - .5) < .30); f = cut(f, np.maximum(np.abs(pan - .0016) - .0005, w - .0010 - a))
    f = np.minimum(f, prof(q, [(.008, -.131), (.010, -.1425), (.058, -.1455), (.066, -.133)], .0165, .003)); return .82 * pin(f, q, .0160, [(.030, -.032)], .004)
def grip_p(P): s = full(P, GRIP); s[P[:, 2] < -.1095] = METAL; return s
# ------------------------------------------------ free-floating forend: hollow octagon with long windows, rubber palm shelf
FE = [(-.2500, .0520), (-.5480, .0480), (-.5640, .0400), (-.5640, .0060), (-.5440, -.0130), (-.4500, -.0230), (-.2620, -.0230), (-.2500, -.0150)]
WN = [[(-.262 - k * .0700, .0400), (-.254 - k * .0700, .0180), (-.302 - k * .0700, .0180), (-.310 - k * .0700, .0400)] for k in range(4)]
PALM = [(-.2620, -.0060), (-.2620, -.0400), (-.4340, -.0400), (-.4480, -.0060)]
def fore_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, FE, .0250, .0028); f = smax(f, a * .72 + z * .69 - .0440, .002); f = smax(f, a * .72 - z * .69 - .0247, .003); f = cut(f, np.maximum(np.hypot(x, z - BZ) - .0170, y + .240))
    for w in WN: f = cut(f, cmax(poly(w, y, z), .010 - a, .0001)); f = cut(f, np.maximum(poly(w, y, z) - .0020, .0243 - a))
    for k in range(5): f = cut(f, np.maximum(cmax(np.abs(y + .290 + k * .056) - .0170, a - .0034, .0015), .030 - z))                                          # top vents
    gr = np.maximum(np.abs((y / .0130) % 1 - .5) * .0130 - .0016, poly(PALM, y, z) + .001)
    for dp in (.0238 - a, .0235 - (a * .72 - z * .69), z + .0217): f = cut(f, np.maximum(gr, dp))
    f = cut(f, np.maximum(np.maximum(np.abs(y + .5400) - .0070, np.abs(z - .0270) - .0070), .0236 - a)); f = seam(f, P, .0250, [(-.5180, .060), (-.5260, .020), (-.5180, -.030)]); return pin(f, P, .0250, [(-.2560, .0060), (-.5080, .0100)], .0030)
def fore_p(P):
    x, y, z = ax3(P); a = np.abs(x); s = full(P, BODY); s[np.hypot(x, z - BZ) < .0174] = METAL; s[(poly(PALM, y, z) < 0) & (np.hypot(x, z - BZ) > .0174)] = GRIP; s[(y < -.5245) & (np.hypot(x, z - BZ) > .0174)] = METAL
    s[(np.abs(y + .5400) < .0069) & (np.abs(z - .0270) < .0069) & (a > .0230) & (a < .0242)] = ACCENT; return s
# ------------------------------------------------ fluted heavy barrel and brake; the brake top stays under the scope's picture
def barrel_f(P):
    x, y, z = ax3(P); w = z - BZ; a = np.abs(x); r = np.hypot(x, w); R0 = .0135 - .0025 * sstep(-.560, -.780, y); f = cmax(r - R0, np.maximum(-.830 - y, y + .235), .0006); th = np.arctan2(w, x)
    fl = np.abs(((th / (2 * math.pi)) * 6 + .25) % 1 - .5) * 2 * math.pi / 6 * r - .0030; f = cut(f, cmax(np.maximum(fl, R0 - .0024 - r), np.abs(y + .6750) - .0950, .0015)); f = np.minimum(f, cmax(r - .0142, np.abs(y + .5800) - .0060, .0012)); f = np.minimum(f, cmax(r - .0130, np.abs(y + .7950) - .0050, .0010))
    m = cmax(cmax(a - .0178, np.abs(w) - .0112, .0045), np.maximum(-.8800 - y, y + .8080), .0022)
    for k in range(3): m = cut(m, np.maximum(np.maximum(np.abs(y + .8280 + k * .0165 - .55 * (a - .012)) - .0044, np.abs(w) - .0062), .0095 - a))
    m = cut(m, np.maximum(np.abs(y + .8130) - .0011, .0165 - a)); f = np.minimum(f, m); return cut(f, np.maximum(r - .0062 - np.maximum(-.8755 - y, 0) * .8, y + .78))
def barrel_p(P): x, y, z = ax3(P); s = full(P, METAL); s[np.abs(y + .7950) < .0048] = ACCENT; return s
# ------------------------------------------------ bipod folded forward under the barrel
def bipod_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(-.5080, -.0120), (-.5500, -.0080), (-.5640, .0040), (-.5640, -.0100), (-.5560, -.0190), (-.5180, -.0215)], .0125, .002); xa = a - .0150 - .02 * (-y - .555); rr = np.hypot(xa, z + .0085 + .02 * (-y - .555))
    f = np.minimum(f, cmax(rr - .0052, np.maximum(-.6700 - y, y + .5380), .0008)); f = np.minimum(f, cmax(rr - .0038, np.maximum(-.7440 - y, y + .66), .0006)); f = np.minimum(f, cmax(rr - .0064, np.abs(y + .6660) - .0060, .0010)); f = np.minimum(f, cmax(rr - .0066, np.abs(y + .7440) - .0090, .0025))
    return np.minimum(f, rod(P, (0, -.5480, -.0085), .0062, .0440, 'X', .0010))
def bipod_p(P): x, y, z = ax3(P); s = full(P, METAL); s[y < -.7345] = GRIP; return s
# ------------------------------------------------ stock: slim beam, two rods for the length, adjustable cheek pad
WIN = [(.150, .0420), (.156, .0560), (.226, .0560), (.240, .0420)]
def stock_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(.104, .0620), (.104, .0240), (.126, .0320), (.262, .0340), (.276, .0400), (.276, .0640), (.268, .0690), (.128, .0690)], .0140, .0035)
    f = np.minimum(f, cmax(poly([(.102, .0560), (.102, .0040), (.112, .0040), (.128, .0300), (.128, .0660), (.112, .0660)], y, z), a - .0175, .003)); f = cut(f, prof(P, WIN, .05, .0006)); f = cut(f, np.maximum(poly(WIN, y, z) - .0024, .0122 - a)); f = np.maximum(f, a * .75 + z * .66 - .0560)
    f = cut(f, rod(P, (0, .1385, XZ), .0135, .079)); f = cut(f, bx(P, (0, .1385, .0220), (.0270, .079, .0160), .0002)); f = np.minimum(f, rod(P, (0, .2540, .0440), .0068, .0330, 'X', .0012))                                     # hollow for the bolt shroud, clamp knob
    for zz in (.0430, .0590): f = np.minimum(f, np.maximum(np.hypot(x, z - zz) - .0048, np.maximum(.262 - y, y - .3160)))
    f = seam(f, P, .0140, [(.2440, .080), (.2440, .020)]); return pin(f, P, .0140, [(.1380, .0500), (.2620, .0600)], .0028)
def stock_p(P): x, y, z = ax3(P); s = full(P, BODY); s[(y < .1290) | (y > .2762)] = METAL; s[(np.abs(x) > .0145) & (np.hypot(y - .2540, z - .0440) < .0070)] = ACCENT; s[(poly(WIN, y, z) < .0008) & (np.abs(x) < .0127)] = ACCENT; return s
def cheek_f(P):
    x, y, z = ax3(P); f = smax(prof(P, [(.146, .0710), (.158, .0800), (.252, .0800), (.262, .0710)], .0150, .003), np.abs(x) * .7 + z * .714 - .0630, .003); f = np.minimum(f, np.maximum(np.maximum(np.hypot(x, np.abs(y - .204) - .032) - .0040, .060 - z), z - .074))
    for k in range(7) if FINE else (): f = cut(f, np.maximum(np.abs(y - .171 - k * .0115) - .0011, .0792 - z))
    return f
def cheek_p(P): return np.where(P[:, 2] < .0705, METAL, GRIP)
def pad_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(.3080, .0720), (.3180, .0760), (.3180, -.0440), (.3080, -.0400), (.3060, .0300)], .0125, .0025); f = np.minimum(f, smax(prof(P, [(.3170, .0800), (.3310, .0770), (.3390, .0660), (.3400, .0150), (.3360, -.0400), (.3290, -.0520), (.3170, -.0480)], .0150, .004), a - .0150, .001))
    for k in range(9): f = cut(f, np.maximum(np.abs(z - .0610 + k * .0120) - .0017, .3345 - y))
    return f
def pad_p(P): return np.where(P[:, 1] < .3168, METAL, GRIP)
# ------------------------------------------------ rail, scope mount, scope
def rail_f(P):
    x, y, z = ax3(P); a = np.abs(x); top = np.maximum(np.maximum(a - .0105, a + np.abs(z - .0720) - .0138), np.abs(z - .0720) - .0049); f = np.minimum(np.maximum(a - .0078, np.abs(z - .0655) - .006), top)
    f = cut(f, np.maximum(np.abs(((y + .5) / .0168) % 1 - .5) * .0168 - .0038, .0732 - z)); return np.maximum(f, np.maximum(-.236 - y, y - .072))
SC_OUT = [(.0640, .0198), (.0633, .0208), (.0620, .0222), (.0608, .0226), (.0400, .0226), (.0380, .0214), (.0300, .0214), (.0280, .0224), (-.0520, .0224), (-.0560, .0236), (-.0640, .0236), (-.0700, .0250), (-.1320, .0346), (-.1380, .0376), (-.1735, .0376), (-.1760, .0360)]
SC_IN = [(-.1760, .03152), (-.1712, .0332), (-.1440, .0324), (-.0440, .01904), (.0400, .01904), (.0560, .0132), (.0632, .0132), (.0640, .0140)]      # shipped inner wall x 0.8
RINGS = (.0140, -.0380)
def scope_f(P):
    x, y, z = ax3(P); r = np.hypot(x, z - SZ); f = poly(SC_OUT + SC_IN, y, r); th = np.arctan2(z - SZ, x) / (2 * math.pi)
    f = cut(f, np.maximum(np.maximum(np.abs((th * 30) % 1 - .5) - .24, np.abs(y - .0510) - .0080), .0218 - r)); return cut(f, np.maximum(np.abs(y + .1550) - .0010, .0366 - r))
def turret_f(P):      # elevation, windage and range strip: they sit on the tube
    x, y, z = ax3(P); r = np.hypot(x, z - SZ); f = np.maximum(cmax(np.hypot(x, y + .0120) - .0105, np.abs(z - SZ - .0290) - .0100, .0015), .0208 - r); f = np.minimum(f, np.maximum(cmax(np.hypot(z - SZ, y + .0120) - .0100, np.abs(x + .0280) - .0085, .0015), .0208 - r))                      # turrets: top and right
    f = np.minimum(f, np.maximum(cmax(np.abs(y + .0120) - .0150, np.maximum(np.abs(z - SZ) - .0050, np.abs(x - .0225) - .0025), .0010), .0200 - r))                                                                                             # range strip housing
    if FINE:
        t1 = np.arctan2(y + .0120, x) / (2 * math.pi); f = cut(f, np.maximum(np.maximum(np.abs((t1 * 22) % 1 - .5) - .25, np.abs(z - SZ - .0335) - .0040), .0099 - np.hypot(x, y + .0120)))
        t2 = np.arctan2(y + .0120, z - SZ) / (2 * math.pi); f = cut(f, np.maximum(np.maximum(np.abs((t2 * 22) % 1 - .5) - .25, np.abs(x + .0325) - .0030), .0094 - np.hypot(z - SZ, y + .0120)))
        f = cut(f, np.maximum(np.maximum(np.abs(y + .0120) - .0120, np.abs(z - SZ) - .0028), .0244 - x))
    return f
def lathe_low(seg=40):
    """the tube's game mesh: a clean lathe of the same profile (decimation leaves a ragged rim right in front of the aiming eye)"""
    pr = SC_OUT + SC_IN; n = len(pr); v = np.array([(math.cos(2 * math.pi * i / seg) * r, y, SZ + math.sin(2 * math.pi * i / seg) * r) for y, r in pr for i in range(seg)], F)
    q = np.array([(k * seg + i, k * seg + (i + 1) % seg, (k + 1) % n * seg + (i + 1) % seg, (k + 1) % n * seg + i) for k in range(n) for i in range(seg)], np.int32); c = v[q].mean(1); m = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]]); m /= np.linalg.norm(m, axis=1, keepdims=True)
    fl = scope_f(c + m * .0004) < scope_f(c - m * .0004); q[fl] = q[fl][:, ::-1]; return v, q
def scope_p(P):
    x, y, z = ax3(P); r = np.hypot(x, z - SZ); s = full(P, METAL); s[(y < .0290) & (y > -.1330) & (r > .0190)] = BODY; s[y > .0602] = GRIP; s[(np.abs(y + .0600) < .0042) & (r > .0200)] = METAL
    inn = np.interp(y, [p[0] for p in SC_IN], [p[1] for p in SC_IN]); s[(r < inn + .0009) & (y > -.1755) & (y < .0635)] = GRIP
    s[(z > SZ + .0230) & (np.hypot(x, y + .0120) < .0108)] = METAL; s[(x < -.0232) & (np.hypot(z - SZ, y + .0120) < .0103)] = METAL; s[(z > SZ + .0386) & (np.hypot(x, y + .0120) < .0092)] = ACCENT; s[(x < -.0361) & (np.hypot(z - SZ, y + .0120) < .0088)] = ACCENT
    s[(np.abs(y + .0120) < .0119) & (np.abs(z - SZ) < .0027) & (x > .0235)] = GLOW; s[(np.abs(y + .1550) < .0012) & (r > .0360)] = ACCENT; return s
def mount_f(P):
    x, y, z = ax3(P); a = np.abs(x); r = np.hypot(x, z - SZ); f = prof(P, [(.0360, .0700), (.0360, .0830), (.0300, .0880), (-.0540, .0880), (-.0600, .0830), (-.0600, .0700)], .0150, .0018)
    for yc in RINGS:
        f = np.minimum(f, cmax(poly([(yc + .0125, .0860), (yc - .0125, .0860), (yc - .0085, .1240), (yc + .0085, .1240)], y, z), a - .0110 - .0040 * sstep(.105, .122, z), .002)); q = cmax(r - .0262, np.abs(y - yc) - .0082, .0015)
        q = np.minimum(q, cmax(np.maximum(a - .0300, np.abs(z - SZ + .0040) - .0050), np.abs(y - yc) - .0070, .001)); f = np.minimum(f, q); f = cut(f, cmax(np.abs(y - yc) - .0045, np.abs(z - .1030) - .0080, .002))
        if FINE: f = cut(f, np.maximum(np.abs(z - SZ + .0040) - .0005, .0240 - a))
    f = cut(f, r - .0221); f = np.minimum(f, rod(P, (0, .0220, .0790), .0036, .0340, 'X', .0006)); return np.minimum(f, rod(P, (0, -.0460, .0790), .0036, .0340, 'X', .0006))
# ------------------------------------------------ five-round box magazine (own object, shipped pivot and reach)
def mag_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(-.0640, -.0180), (-.1430, -.0180), (-.1440, -.0880), (-.0650, -.0880)], .0158, .0028); f = cut(f, np.maximum(np.maximum(a - .0118, np.abs(y + .1035) - .0350), -.0260 - z)); f = cut(f, cmax(poly([(-.0720, -.0440), (-.1360, -.0440), (-.1365, -.0820), (-.0725, -.0820)], y, z), .0146 - a, .0006))
    for k in range(3): zz = z + .0505 + k * .0125; f = cut(f, np.maximum(cmax(np.abs(y + .1040) - .0270, np.abs(zz) - .0036, .0012), .0120 - a)); f = np.minimum(f, np.maximum(np.maximum(np.hypot(zz, a - .0075) - .0056 + .0026 * sstep(-.1165, -.1290, y), np.abs(y + .1040) - .0280), a - .0142))      # cartridges behind three windows
    f = np.minimum(f, prof(P, [(-.0630, -.0860), (-.1450, -.0860), (-.1465, -.0930), (-.1440, -.0990), (-.0650, -.0990), (-.0622, -.0930)], .0180, .0022))
    return np.minimum(f, np.maximum(np.hypot(x, z + .0215) - .0060 + .0034 * sstep(-.1060, -.1190, y), np.abs(y + .1035) - .0310))
def ctg(P): x, y, z = ax3(P); a = np.abs(x); return ((np.abs((z + .0505 + .0125) - np.clip(np.round((z + .063) / .0125), -1, 1) * .0125) < .0037) & (np.abs(y + .1040) < .0271) & (a < .0144) & (a > .0085) & (z < -.0400) & (z > -.0830)) | ((np.hypot(x, z + .0215) < .0064) & (np.abs(y + .1035) < .0312) & (z > -.0240))
def mag_p(P): s = full(P, METAL); s[P[:, 2] < -.0862] = BODY; s[ctg(P)] = ACCENT; return s
def BB(y0, y1, z0, z1, w): return V(-w - .00013, y0 - .00017, z0 - .00019), V(w, y1, z1)      # odd offsets: see pistol_parts.py
PARTS = {  # field, paint, bounds, voxel, object (0 body, 1 magazine, 2 bolt), tris, symmetric half
    "action": (action_f, action_p, BB(-.253, .108, -.012, .066, .027), .0007, 0, 2300, 0), "lower": (lower_f, lower_p, BB(-.182, .096, -.060, .006, .024), .0007, 0, 1600, 1), "grip": (grip_f, grip_p, BB(-.020, .056, -.121, -.014, .017), .0007, 0, 620, 1),
    "trigger": (trig_f, trig_p, BB(-.046, -.020, -.052, -.015, .005), .0005, 0, 130, 1), "fore": (fore_f, fore_p, BB(-.566, -.248, -.025, .055, .027), .0008, 0, 2300, 1), "barrel": (barrel_f, barrel_p, BB(-.882, -.233, .008, .040, .019), .0007, 0, 1500, 1),
    "bipod": (bipod_f, bipod_p, BB(-.756, -.506, -.024, .006, .028), .0006, 0, 900, 1), "stock": (stock_f, stock_p, BB(.100, .318, .002, .071, .020), .0007, 0, 900, 1), "cheek": (cheek_f, cheek_p, BB(.144, .264, .058, .082, .017), .0006, 0, 220, 1), "pad": (pad_f, pad_p, BB(.304, .342, -.054, .082, .017), .0006, 0, 420, 1),
    "rail": (rail_f, metal_p, BB(-.238, .074, .058, .078, .012), .0006, 0, 900, 1), "scope": (scope_f, scope_p, BB(-.178, .066, .102, .183, .040), .0006, 0, 1700, 0), "turret": (turret_f, scope_p, BB(-.029, .005, .128, .183, .040), .0005, 0, 700, 0), "mount": (mount_f, metal_p, BB(-.062, .038, .068, .170, .032), .0006, 0, 1100, 1),
    "bolt": (bolt_f, bolt_p, BB(-.085, .115, .004, .046, .062), .0006, 2, 900, 0), "mag": (mag_f, mag_p, BB(-.148, -.060, -.101, -.013, .020), .0006, 1, 900, 1)}
