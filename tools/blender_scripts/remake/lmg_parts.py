# md remake: SM_Wpn_LMG "Bulwark" parts as distance fields, real metres. Barrel -Y, up +Z, +X = the gun's left (the side the player sees; belt and ejection), origin at the top of the grip like the shipped one.
# Grip and trigger = the rifle's (x0.82), so both right gloves fit. The front grip has the section the rifle's left-hand hold is solved for (half width 25 mm, underside z -23 mm).
# The belt belongs to the box: it lies in a channel that is open downward, so the reload clip's straight 70 mm drop is free. The feed cover is its own object, hinge at the front.
# The stock is a recoil buffer tube at z 36..66 mm: the band that stays clear of forearm and upper arm in the rifle clips.
BODY, METAL, GRIP, ACCENT, GLOW, GLASS = range(6)
SC = 1.0; BZ = .0301; HAND_WRIST = (.0520, -.2800, -.0515); SY, SZ = -.0860, .1385      # barrel axis, left wrist on the front grip, Socket_ADS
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
# ------------------------------------------------ receiver: deep box, low feed tray in front, sight deck behind
RCV = [(.1060, .0000), (.1060, .0520), (.0920, .0660), (-.0920, .0660), (-.0990, .0620), (-.0990, .0490), (-.2300, .0490), (-.2360, .0440), (-.2360, -.0180), (-.2270, -.0290), (-.0620, -.0290), (-.0540, -.0200), (-.0480, .0000)]
FLK = [(.0980, .0140), (.0980, .0460), (.0860, .0560), (-.0880, .0560), (-.0990, .0450), (-.1360, .0450), (-.1360, -.0240), (-.0700, -.0240), (-.0560, -.0060), (-.0420, .0140)]
FLF = [(-.2170, .0440), (-.2320, .0400), (-.2320, -.0120), (-.2230, -.0240), (-.2170, -.0240)]
CHN = (-.2110, -.1430, .0125); PORT = (.0290, -.0830, .0400); PS = (.0220, .0420, .0230)                  # belt channel y range and wall, ejection port
def roof(P, k=.0525): return np.abs(P[:, 0]) * .75 + P[:, 2] * .66 - k
def rcv_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = smax(prof(P, RCV, .0256, .0045), roof(P, .0560), .002); f = np.minimum(f, smax(prof(P, FLK, .0300, .0030), roof(P, .0540), .001)); f = np.minimum(f, prof(P, FLF, .0290, .0030))
    f = cut(f, cmax(np.maximum(CHN[0] - y, y - CHN[1]), CHN[2] - x, .0005)); f = np.minimum(f, cmax(np.maximum(CHN[0] - y, y - CHN[1]) , np.maximum(x - .0126, np.maximum(z - .0360, -.0290 - z)), .0003))
    f = cut(f, bx(P, PORT, PS, .002)); f = cut(f, rod(P, (0, -.0700, .0400), .0125, .110)); f = np.minimum(f, bx(P, (.0296, -.0830, .0258), (.0060, .0440, .0040), .0012)); f = np.minimum(f, np.maximum(prof(P, [(-.0610, .0280), (-.0480, .0280), (-.0560, .0520), (-.0610, .0520)], .0350, .0020), .020 - x))
    f = cut(f, np.maximum(bx(P, (-.0300, -.0350, .0440), (.0120, .1180, .0068), .0010), x + .0245))                                                                                     # charging slot, plain side
    f = np.where(x > 0, f, cut(f, cmax(poly([(-.2050, -.0140), (-.1200, -.0140), (-.1040, .0060), (-.1040, .0300), (-.2050, .0300)], y, z), .0238 - a, .0008)))
    for k in range(4): f = np.where(x > 0, f, np.minimum(f, cmax(np.abs(y + .1920 - k * .0215 + .35 * (z - .008)) - .0042, np.maximum(np.abs(z - .008) - .0230, a - .0268), .0012)))    # ribs of the plain side
    f = cut(f, bx(P, (0, -.1130, -.0290), (.0290, .0720, .0240), .0006)); f = cut(f, rod(P, (0, -.2220, .0560), .0074, .0310, 'X', .0004)); f = cut(f, np.maximum(bx(P, (0, -.2220, .0600), (.0310, .0200, .0240), .0004), .0480 - z))      # box lug, hinge gap
    for sx in (-1, 1): f = np.minimum(f, cmax(np.hypot(y + .2220, z - .0560) - .0068, np.abs(x - sx * .0222) - .0060, .0010)); f = np.minimum(f, bx(P, (sx * .0222, -.2220, .0500), (.0120, .0136, .0100), .0008))
    f = np.minimum(f, rod(P, (0, .0360, .0040), .0070, .0560, 'X', .0012)); f = cut(f, np.maximum(rod(P, (0, 0, BZ), .0140, .60), y + .2290))
    f = seam(f, P, .0300, [(-.0560, .0000), (.0400, .0000 + .0140), (.0400, .0560)]); f = seam(f, P, .0300, [(.0660, .0100), (.0660, .0700)])
    return pin(f, P, .0300, [(.0840, .0230), (.0840, .0420), (-.0900, -.0150), (-.0680, .0120), (.0160, .0480)], .0036)
def rcv_p(P):
    x, y, z = ax3(P); a = np.abs(x); s = full(P, BODY); ch = (y > CHN[0] - .0006) & (y < CHN[1] + .0006) & (x > .0118); s[ch] = METAL; s[(y < -.0985) & (z > .0484)] = METAL; s[(bx(P, PORT, PS, .002) < .0004) & (x > .004)] = METAL; s[(x > .0302)] = METAL
    s[(bx(P, (-.0300, -.0350, .0440), (.0120, .1180, .0068), .0010) < .0004)] = METAL; s[(np.abs(y + .2220) < .0072) & (z > .0484)] = METAL; s[(np.hypot(y - .0360, z - .0040) < .0072) & (a > .0258)] = GRIP
    s[(y > .0668) & (z > .0020) & (a > .0262)] = METAL; s[(x < -.0230) & (poly([(-.2050, -.0140), (-.1200, -.0140), (-.1040, .0060), (-.1040, .0300), (-.2050, .0300)], y, z) < .0002) & (a > .0246)] = METAL; return s
def panel_f(P):
    """bolted side plates with the load gauge"""
    x, y, z = ax3(P); a = np.abs(x); q = [(.0560, .0180), (.0560, .0440), (.0480, .0510), (-.0360, .0510), (-.0420, .0460), (-.0420, .0180)]; f = cmax(poly(q, y, z), np.maximum(a - .0322, .0285 - a), .0012)
    f = cut(f, cmax(poly([(.0480, .0235), (.0480, .0305), (-.0300, .0305), (-.0360, .0235)], y, z), .0310 - a, .0003)); 
    for k in range(6): f = np.minimum(f, cmax(np.maximum(np.abs(y - .0400 + k * .0130 + .35 * (z - .027)) - .0048, np.abs(z - .027) - .0026), np.maximum(a - .0317, .0285 - a), .0004))
    return pin(f, P, .0322, [(.0490, .0390), (-.0340, .0420)], .0030)
def panel_p(P):
    x, y, z = ax3(P); a = np.abs(x); s = full(P, ACCENT); s[(poly([(.0480, .0235), (.0480, .0305), (-.0300, .0305), (-.0360, .0235)], y, z) < .0002) & (a < .0318)] = METAL
    for k in range(6): s[(np.abs(y - .0400 + k * .0130 + .35 * (z - .027)) < .0049) & (np.abs(z - .027) < .0027) & (a > .0312)] = GLOW
    return s
def charge_f(P):      # charging handle, plain side
    f = np.minimum(rod(P, (-.0330, .0080, .0440), .0030, .0230, 'X', .0006), rod(P, (-.0430, .0080, .0440), .0062, .0160, 'X', .0020)); x, y, z = ax3(P); th = np.arctan2(z - .044, y - .008) / (2 * math.pi)
    return cut(f, np.maximum(np.maximum(np.abs((th * 12) % 1 - .5) - .22, np.abs(x + .0430) - .0050), .0056 - np.hypot(y - .008, z - .044))) if FINE else f
def charge_p(P): return np.where(P[:, 0] < -.0349, GRIP, METAL)
# ------------------------------------------------ feed cover (own object, pivot on the hinge): opens upward about X, the rear edge goes up and forward
COVER_PIVOT = (0, -.2220, .0560)
CVR = [(-.1002, .0504), (-.1002, .0690), (-.1080, .0820), (-.1200, .0850), (-.1960, .0850), (-.2140, .0740), (-.2170, .0640), (-.2150, .0504)]
def cover_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = smax(prof(P, CVR, .0318, .0030), a * .72 + z * .69 - .0745, .002); f = np.minimum(f, cmax(np.hypot(y + .2220, z - .0560) - .0064, a - .0146, .0008)); f = np.minimum(f, cmax(poly([(-.2220, .0506), (-.2220, .0620), (-.2140, .0680), (-.2100, .0506)], y, z), a - .0146, .0006))
    for k in range(5): f = cut(f, cmax(np.maximum(np.abs(y + .1300 + k * .0150) - .0042, a - .0230), .0822 - z, .0008))                                                                   # ribs on the top
    f = cut(f, cmax(poly([(-.1240, .0560), (-.1240, .0650), (-.2040, .0650), (-.2060, .0560)], y, z), .0302 - a, .0004)); f = np.minimum(f, cmax(poly([(-.1006, .0520), (-.1006, .0620), (-.1110, .0660), (-.1170, .0620), (-.1170, .0520)], y, z), a - .0345, .0014))      # latches
    if FINE: f = cut(f, np.maximum(np.maximum(np.abs(((y) / .0024) % 1 - .5) - .25, np.abs(y + .1085) - .0052), .0340 - a))
    f = cut(f, np.maximum(np.maximum(np.abs(y + .1770) - .0320, z - .0535), a - .0240)); f = cut(f, np.maximum(np.hypot(y + .2220, z - .0560) - .0082, .0150 - a)); return pin(f, P, .0318, [(-.2090, .0580)], .0028)
def cover_p(P):
    x, y, z = ax3(P); a = np.abs(x); s = full(P, BODY); s[(np.hypot(y + .2220, z - .0560) < .0068) | (z < .0536)] = METAL; s[(a > .0321) & (y > -.1175)] = METAL; s[(poly([(-.1240, .0560), (-.1240, .0650), (-.2040, .0650), (-.2060, .0560)], y, z) < .0002) & (a > .0296)] = ACCENT
    s[(z > .0815) & (a < .0231) & (np.abs(((y + .1300) / .0150 + .5) % 1 - .5) < .0043 / .0150) & (y < -.1240) & (y > -.1960) & (z < .0846)] = METAL; return s
# ------------------------------------------------ lower frame and guard
LOW = [(.0940, .0040), (.0940, -.0080), (.0820, -.0195), (.0400, -.0228), (-.0500, -.0228), (-.0600, -.0290), (-.0640, -.0200), (-.0560, .0040)]
def lower_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, LOW, .0190, .003); g = np.abs(poly([(.0033, -.0197), (-.0115, -.0545), (-.0180, -.0580), (-.0470, -.0580), (-.0560, -.0510), (-.0580, -.0230)], y, z) + .0028) - .0028; f = np.minimum(f, np.maximum(cmax(g, a - .0062, .0016), z + .0200))
    f = np.minimum(f, cmax(box(P, (0, .0245, -.0060), (1, 0, 0), (0, 1, -.18), (0, .18, 1), (.0450, .0250, .0056), .0012), .0180 - a, .0008)); return pin(f, P, .0190, [(.0760, -.0070), (-.0360, -.0110), (.0030, -.0130)], .0034)
def lower_p(P): return full(P, METAL)
def trig_f(P):
    q = P / .82; x, y, z = ax3(q); tr = np.maximum(np.abs(np.hypot(y + .016, z + .046) - .0300) - .0034, np.maximum(-.060 - z, np.maximum(z + .022, y + .030))); return .82 * cmax(tr, np.abs(x) - .0042, .0015)
def trig_p(P): return full(P, ACCENT)
GP = [(.046, -.020), (-.016, -.020), (-.020, -.030), (-.010, -.046), (-.012, -.062), (-.002, -.078), (-.003, -.094), (.006, -.112), (.004, -.130), (.012, -.137), (.056, -.140), (.064, -.130), (.058, -.090), (.052, -.050), (.060, -.032)]
def grip_f(P):
    q = P / .82; x, y, z = ax3(q); a = np.abs(x); w = .0165 + .0022 * np.sin((z + .055) * 42); f = smax(poly(GP, y, z), a - w, .016); pan = poly([(.040, -.044), (.004, -.044), (.008, -.110), (.048, -.114), (.046, -.080)], y, z)
    if FINE: f = f - .0010 * sstep(.0004, -.0012, pan) * (np.abs((z / .0072) % 1 - .5) < .30); f = cut(f, np.maximum(np.abs(pan - .0016) - .0005, w - .0010 - a))
    f = np.minimum(f, prof(q, [(.008, -.131), (.010, -.1425), (.058, -.1455), (.066, -.133)], .0165, .003)); return .82 * pin(f, q, .0160, [(.030, -.032)], .004)
def grip_p(P): s = full(P, GRIP); s[P[:, 2] < -.1095] = METAL; return s
# ------------------------------------------------ front grip: closed chassis round the barrel, rubber palm shelf
FE = [(-.2350, .0470), (-.4480, .0470), (-.4600, .0400), (-.4600, .0060), (-.4520, -.0130), (-.4420, -.0230), (-.2450, -.0230), (-.2350, -.0170)]
WN = [[(-.262 - k * .0620, .0360), (-.254 - k * .0620, .0160), (-.300 - k * .0620, .0160), (-.308 - k * .0620, .0360)] for k in range(3)]
PALM = [(-.2460, -.0060), (-.2460, -.0400), (-.4340, -.0400), (-.4460, -.0060)]
def fore_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, FE, .0250, .0028); f = smax(f, a * .72 + z * .69 - .0440, .002); f = smax(f, a * .72 - z * .69 - .0247, .003); f = cut(f, np.maximum(np.hypot(x, z - BZ) - .0165, y + .2300))
    for w in WN: f = cut(f, np.maximum(poly(w, y, z), .0226 - a)); f = cut(f, np.maximum(poly(w, y, z) - .0020, .0243 - a))
    gr = np.maximum(np.abs((y / .0130) % 1 - .5) * .0130 - .0016, poly(PALM, y, z) + .001)
    for dp in (.0238 - a, .0235 - (a * .72 - z * .69), z + .0217): f = cut(f, np.maximum(gr, dp))
    return pin(f, P, .0250, [(-.4480, .0140), (-.4480, .0290)], .0028)
def fore_p(P):
    x, y, z = ax3(P); a = np.abs(x); r = np.hypot(x, z - BZ); s = full(P, BODY); s[r < .0168] = METAL; s[(poly(PALM, y, z) < 0) & (r > .0168)] = GRIP
    for w in WN: s[(poly(w, y, z) < .0002) & (a < .0240) & (a > .0200)] = METAL
    return s
# ------------------------------------------------ carry handle over the front grip; its top stays under the sight window
def carry_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(-.2640, .0410), (-.2640, .0500), (-.2720, .0805), (-.2800, .0890), (-.4120, .0890), (-.4220, .0825), (-.4380, .0500), (-.4380, .0410)], .0090, .0025); f = cut(f, prof(P, [(-.2830, .0560), (-.2870, .0745), (-.2920, .0770), (-.4030, .0770), (-.4080, .0745), (-.4180, .0560)], .05, .0006))
    f = np.minimum(f, prof(P, [(-.2580, .0400), (-.2580, .0480), (-.2660, .0520), (-.4380, .0520), (-.4460, .0480), (-.4460, .0400)], .0150, .0020)); f = np.minimum(f, cmax(cmax(np.abs(z - .0828) - .0092, a - .0125, .0045), np.abs(y + .3470) - .0560, .0030))
    for k in range(8): f = cut(f, np.maximum(np.abs(y + .3050 + k * .0120) - .0016, .0112 - np.maximum(a, np.abs(z - .0828) + .0034)))
    f = cut(f, prof(P, [(-.2930, .0490), (-.2930, .0530), (-.4100, .0530), (-.4100, .0490)], .0090, .0004)); return pin(f, P, .0150, [(-.2660, .0460), (-.4380, .0460)], .0026)
def carry_p(P): x, y, z = ax3(P); s = full(P, METAL); s[(np.abs(y + .3470) < .0565) & (z > .0735)] = GRIP; return s
# ------------------------------------------------ perforated cooling jacket
def jacket_f(P):
    x, y, z = ax3(P); w = z - BZ; r = np.hypot(x, w); f = cmax(r - .0262, np.maximum(-.6120 - y, y + .4540), .0012); f = cut(f, np.maximum(r - .0232, y + .4500)); th = np.arctan2(w, x) / (2 * math.pi)
    for k in range(5): t = ((th * 8 + .5 * (k % 2)) % 1 - .5) * 2 * math.pi / 8 * .0262; f = cut(f, np.maximum(cmax(np.abs(y + .4790 + k * .0245) - .0092, np.abs(t) - .0058, .0035), .012 - r))
    f = np.minimum(f, cmax(np.maximum(r - .0284, .0140 - r), np.abs(y + .4600) - .0060, .0014)); f = np.minimum(f, cmax(np.maximum(r - .0284, .0128 - r), np.abs(y + .6080) - .0090, .0018))
    f = np.minimum(f, prof(P, [(-.5980, .0530), (-.6020, .0640), (-.6100, .0640), (-.6160, .0530)], .0060, .0012)); return f
def jacket_p(P): x, y, z = ax3(P); r = np.hypot(x, z - BZ); s = full(P, BODY); s[(r < .0236) | (np.abs(y + .4600) < .0062) | (y < -.5985)] = METAL; s[(np.abs(y + .6080) < .0030) & (r > .0280) & (r < .0290)] = ACCENT; return s
# ------------------------------------------------ heavy barrel and block flash hider
def barrel_f(P):
    x, y, z = ax3(P); w = z - BZ; a = np.abs(x); r = np.hypot(x, w); f = cmax(r - .0140, np.maximum(-.7000 - y, y + .4400), .0006)
    for k in range(9): f = cut(f, np.maximum(np.abs(y + .4720 + k * .0150) - .0040, .0118 - r))
    f = np.minimum(f, cmax(r - .0165, np.abs(y + .6420) - .0070, .0014)); f = np.minimum(f, cmax(r - .0165, np.abs(y + .6620) - .0050, .0014))
    m = cmax(cmax(a - .0205, np.abs(w) - .0205, .0095), np.maximum(-.7396 - y, y + .6760), .0025); m = cut(m, np.maximum(np.abs(y + .6830) - .0012, .0190 - np.maximum(a, np.abs(w))))
    for k in range(2):
        yy = np.abs(y + .7000 + k * .0200) - .0055; m = cut(m, np.maximum(cmax(yy, np.abs(w) - .0080, .002), .0100 - a)); m = cut(m, np.maximum(cmax(yy, a - .0080, .002), .0100 - w))
    f = np.minimum(f, m); return cut(f, np.maximum(r - .0068 - np.maximum(-.7300 - y, 0) * .7, y + .6400))
def barrel_p(P): x, y, z = ax3(P); s = full(P, METAL); s[np.abs(y + .6620) < .0049] = ACCENT; return s
# ------------------------------------------------ bipod folded forward under the jacket, clear of the hand
def bipod_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(-.4560, .0060), (-.5020, .0060), (-.5060, .0000), (-.5000, -.0130), (-.4800, -.0170), (-.4560, -.0130)], .0170, .0022); q = np.abs(z + .0030) ; f = np.minimum(f, rod(P, (0, -.4920, -.0050), .0068, .0600, 'X', .0012)); xa = a - .0240
    f = np.minimum(f, cmax(cmax(np.abs(xa) - .0052, np.abs(z + .0050) - .0062, .0022), np.maximum(-.6020 - y, y + .4820), .0010)); f = cut(f, np.maximum(cmax(np.abs(z + .0050) - .0022, np.abs(y + .5550) - .0330, .001), .0275 - a)); f = np.minimum(f, cmax(np.hypot(xa, z + .0050) - .0040, np.maximum(-.6600 - y, y + .600), .0006))
    f = np.minimum(f, cmax(cmax(np.abs(xa) - .0068, np.abs(z + .0050) - .0078, .0020), np.abs(y + .5980) - .0070, .0010)); return np.minimum(f, cmax(cmax(np.abs(xa) - .0070, np.abs(z + .0070) - .0095, .0030), np.abs(y + .6620) - .0110, .0022))
def bipod_p(P): x, y, z = ax3(P); s = full(P, METAL); s[y < -.6508] = GRIP; s[(np.abs(x) > .0292) & (np.abs(y + .4920) < .0072)] = ACCENT; return s
# ------------------------------------------------ stock: recoil buffer tube, cheek plate, tall shoulder pad
TZ = .0510
def stock_f(P):
    x, y, z = ax3(P); r = np.hypot(x, z - TZ); a = np.abs(x); f = cmax(r - .0142, np.maximum(.1000 - y, y - .2380), .0012); f = np.minimum(f, cmax(poly([(.1020, .0560), (.1020, .0040), (.1120, .0040), (.1260, .0300), (.1260, .0620), (.1120, .0650)], y, z), a - .0215, .003))
    for k in range(6): f = cut(f, np.maximum(np.abs(y - .1420 - k * .0110) - .0030, .0122 - r))
    f = np.minimum(f, cmax(r - .0156, np.abs(y - .2280) - .0085, .0016)); f = np.minimum(f, np.maximum(r - .0104, np.maximum(.230 - y, y - .3140))); f = cut(f, np.maximum(np.abs(y - .2280) - .0010, .0146 - r)); return pin(f, P, .0215, [(.1120, .0200), (.1120, .0480)], .0032)
def stock_p(P): x, y, z = ax3(P); r = np.hypot(x, z - TZ); s = full(P, METAL); s[(y > .1290) & (y < .2170) & (r > .0125)] = BODY; s[(np.abs(y - .2280) < .0084) & (r > .0140)] = ACCENT; return s
def cheek_f(P):
    x, y, z = ax3(P); f = smax(prof(P, [(.1640, .0600), (.1640, .0660), (.1740, .0718), (.2460, .0718), (.2560, .0670), (.2560, .0600)], .0125, .003), np.abs(x) * .7 + z * .714 - .0570, .003); f = cut(f, np.hypot(x, z - TZ) - .0140)
    for k in range(7) if FINE else (): f = cut(f, np.maximum(np.abs(y - .1780 - k * .0105) - .0011, .0710 - z))
    return f
def pad_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(.3040, .0730), (.3180, .0770), (.3180, -.0420), (.3060, -.0360), (.3020, .0290)], .0140, .0025); f = np.minimum(f, smax(prof(P, [(.3170, .0830), (.3290, .0830), (.3390, .0690), (.3400, .0150), (.3360, -.0400), (.3290, -.0540), (.3170, -.0500)], .0165, .004), a - .0165, .001))
    for k in range(5): f = cut(f, np.maximum(np.maximum(np.abs(z - .0160 + k * .0110) - .0030, np.abs(y - .3110) - .0040), .0128 - a))
    for k in range(9): f = cut(f, np.maximum(np.abs(z - .0610 + k * .0125) - .0018, .3345 - y))
    return f
def pad_p(P): return np.where(P[:, 1] < .3168, BODY, GRIP)
# ------------------------------------------------ sight deck: rail, tall riser, open red-dot window at Socket_ADS, ammo counter
def rail_f(P):
    x, y, z = ax3(P); a = np.abs(x); top = np.maximum(np.maximum(a - .0105, a + np.abs(z - .0750) - .0138), np.abs(z - .0750) - .0049); f = np.minimum(np.maximum(a - .0078, np.abs(z - .0685) - .006), top)
    f = cut(f, np.maximum(np.abs(((y + .5) / .0168) % 1 - .5) * .0168 - .0038, .0762 - z)); return np.maximum(f, np.maximum(-.0930 - y, y - .0480))
def sight_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(-.0420, .0720), (-.0420, .0860), (-.0560, .0990), (-.0620, .1230), (-.0960, .1230), (-.1000, .1160), (-.0960, .0990), (-.0940, .0860), (-.0940, .0720)], .0150, .0022); f = cut(f, prof(P, [(-.0640, .0900), (-.0700, .1130), (-.0880, .1130), (-.0860, .0900)], .05, .0010)); yc = y - SY - .12 * (z - .138)
    o = cmax(cmax(a - .0192, np.abs(z - .1380) - .0182, .0050), np.abs(yc) - .0165, .0014); i = np.maximum(cmax(a - .0156, np.abs(z - SZ) - .0132, .0028), np.abs(y - SY) - .06); f = np.maximum(np.minimum(f, o), -i)
    f = cut(f, np.maximum(np.maximum(np.abs(np.abs(yc) - .0072) - .0013, np.abs(z - .1370) - .0085), .0184 - a)); f = np.minimum(f, cmax(np.maximum(a - .0045, np.abs(y - SY - .002) - .0100), np.abs(z - .1562) - .0010, .0005))
    f = np.minimum(f, rod(P, (0, -.0500, .0750), .0036, .0330, 'X', .0006)); return np.minimum(f, rod(P, (0, -.0880, .0750), .0036, .0330, 'X', .0006))
def sight_p(P): x, y, z = ax3(P); s = full(P, METAL); s[(np.abs(x) < .0048) & (z > .1563)] = ACCENT; return s
CNT = (np.array((0, .940, .342), F), np.array((0, -.342, .940), F), V(0, .0830, .0790))                     # counter: face normal, face up, face centre
def count_f(P):
    q = P - CNT[2]; n, u, x = q @ CNT[0], q @ CNT[1], np.abs(P[:, 0]); f = cmax(cmax(x - .0170, np.abs(u) - .0105, .0030), np.maximum(n - .0016, -.0160 - n), .0010); f = cut(f, np.maximum(np.maximum(x - .0140, np.abs(u) - .0075), -n)); f = np.minimum(f, prof(P, [(.0560, .0640), (.0560, .0700), (.0700, .0820), (.0860, .0700), (.0920, .0640)], .0120, .0015))
    for k in range(5): f = np.minimum(f, cmax(np.maximum(np.abs(P[:, 0] - (k - 2) * .0052) - .0018, np.abs(u) - .0056), np.abs(n) - .0006, .0002))
    return f
def count_p(P):
    q = P - CNT[2]; n, u = q @ CNT[0], q @ CNT[1]; s = full(P, METAL)
    for k in range(5): s[(np.abs(P[:, 0] - (k - 2) * .0052) < .0019) & (np.abs(u) < .0057) & (np.abs(n) < .0008)] = GLOW
    return s
# ------------------------------------------------ belt box (own object, shipped pivot and reach) and its belt
BXP = [(-.0660, -.0330), (-.2180, -.0330), (-.2270, -.0430), (-.2270, -.1560), (-.2120, -.1890), (-.0900, -.1890), (-.0660, -.1700)]
CH = (-.1470, -.2070)                                                          # chute the belt leaves the box by
PATH = np.array(((.0200, -.0520), (.0235, -.0340), (.0290, -.0160), (.0330, .0020), (.0330, .0180), (.0290, .0310), (.0215, .0395)), float)
_d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(PATH, axis=0), axis=1))]); NC = 9; CTR = np.stack([np.interp(np.linspace(0, _d[-1], NC), _d, PATH[:, k]) for k in (0, 1)], 1)
ROW = [-.0800 - k * .0125 for k in range(6)]
def round_f(rr, y, y0=-.1505):
    """one cartridge: rr = distance from its axis, base at y0, bullet forward"""
    t = y0 - y; R0 = np.where(t < .0020, .0046, np.where(t < .0030, .0040, .0046 - .0014 * sstep(.0330, .0370, t) - .0030 * sstep(.0420, .0530, t) ** 1.5)); return np.maximum(rr - R0, np.maximum(-t, t - .0530)) * .9
def box_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, BXP, .0325, .0050); f = smax(f, a * .74 - y * .67 - .1690, .003); f = np.minimum(f, prof(P, [(-.0800, -.0220), (-.1460, -.0220), (-.1460, -.0360), (-.0800, -.0360)], .0135, .0012))
    q = np.maximum(np.maximum(np.abs(y + .1770) - .0345, np.maximum(x - .0330, .0130 - x)), np.abs(z + .0320) - .0110); f = np.minimum(f, cmax(q, np.abs(y + .1770) - .0345, .001)); f = cut(f, np.maximum(np.maximum(np.abs(y + .1770) - .0318, np.maximum(x - .0305, .0142 - x)), -.0600 - z))      # chute
    f = cut(f, cmax(poly([(-.1420, -.0720), (-.2120, -.0720), (-.2120, -.1440), (-.1980, -.1520), (-.1420, -.1520)], y, z), .0215 - a, .0010))                                                   # belt windows
    f = cut(f, cmax(poly([(-.0780, -.0560), (-.1330, -.0560), (-.1330, -.1740), (-.1000, -.1740), (-.0780, -.1580)], y, z), .0306 - a, .0008)); f = np.minimum(f, cmax(np.maximum(np.abs(y + .1055) - .0100, np.abs(z + .1120) - .0430), np.maximum(a - .0322, .0290 - a), .0012))      # side rib field with the load bar
    for k in range(5): f = cut(f, np.maximum(cmax(np.abs(y + .1055) - .0055, np.abs(z + .0800 + k * .0160) - .0050, .0010), .0312 - a))
    f = np.minimum(f, prof(P, [(-.0640, -.1600), (-.0880, -.1892), (-.2140, -.1892), (-.2285, -.1580), (-.2285, -.1500), (-.2100, -.1800), (-.0920, -.1800), (-.0640, -.1530)], .0330, .0020)); f = np.minimum(f, bx(P, (0, -.0665, -.0480), (.0240, .0060, .0170), .0015))
    return pin(f, P, .0325, [(-.1380, -.0460), (-.2140, -.0540), (-.0740, -.0460)], .0030)
def box_p(P):
    x, y, z = ax3(P); a = np.abs(x); s = full(P, BODY); s[(z > -.0334)] = METAL; s[(prof(P, [(-.0600, -.1590), (-.0880, -.1910), (-.2140, -.1910), (-.2310, -.1580), (-.2310, -.1496), (-.2100, -.1796), (-.0920, -.1796), (-.0600, -.1526)], .04, .0001) < 0)] = METAL
    s[(poly([(-.1420, -.0720), (-.2120, -.0720), (-.2120, -.1440), (-.1980, -.1520), (-.1420, -.1520)], y, z) < .0002) & (a < .0318)] = GRIP; s[(np.abs(y + .1055) < .0101) & (np.abs(z + .1120) < .0431) & (a > .0300)] = ACCENT
    for k in range(5): s[(np.abs(y + .1055) < .0056) & (np.abs(z + .0800 + k * .0160) < .0051) & (a > .0305) & (a < .0318)] = GLOW
    s[(y > -.0655)] = METAL; return s
def rows_f(P):      # rounds behind the box windows
    x, y, z = ax3(P); a = np.abs(x); f = 9 * np.ones(len(P), F)
    for zz in ROW: f = np.minimum(f, round_f(np.hypot(a - .0245, z - zz), y))
    return np.minimum(f, np.maximum(np.maximum(np.abs(np.abs(y + .1690) - .0060) - .0018, np.abs(z + .1112) - .0360), np.abs(a - .0225) - .0012))
def belt_f(P):
    x, y, z = ax3(P); f = 9 * np.ones(len(P), F); ln = line(PATH, x, z)
    for cx, cz in CTR: rr = np.hypot(x - cx, z - cz); f = np.minimum(f, round_f(rr, y)); f = np.minimum(f, np.maximum(np.abs(rr - .0049) - .0007, np.minimum(np.abs(y + .1620) - .0030, np.abs(y + .1760) - .0030)))
    return np.minimum(f, np.maximum(ln - .0010, np.minimum(np.abs(y + .1620) - .0030, np.abs(y + .1760) - .0030)))
def ctg(P):
    x, y, z = ax3(P); c = np.zeros(len(P), bool)
    for cx, cz in CTR: c |= np.hypot(x - cx, z - cz) < .00475
    for zz in ROW: c |= np.hypot(np.abs(x) - .0245, z - zz) < .00475
    return c & (y < -.1500) & (y > -.2042)
def tip(P): return P[:, 1] < -.1872
def belt_p(P): s = full(P, METAL); s[ctg(P)] = ACCENT; return s
def BB(y0, y1, z0, z1, w): return V(-w - .00013, y0 - .00017, z0 - .00019), V(w, y1, z1)      # odd offsets: see pistol_parts.py
PARTS = {  # field, paint, bounds, voxel, object (0 body, 1 box, 2 feed cover), tris, symmetric half
    "rcv": (rcv_f, rcv_p, BB(-.238, .108, -.031, .068, .036), .0008, 0, 2700, 0), "panel": (panel_f, panel_p, BB(-.044, .058, .016, .053, .034), .0006, 0, 700, 1), "charge": (charge_f, charge_p, BB(.000, .016, .036, .052, .052), .0005, 0, 180, 0), "lower": (lower_f, lower_p, BB(-.066, .096, -.060, .006, .024), .0007, 0, 700, 1),
    "grip": (grip_f, grip_p, BB(-.020, .056, -.121, -.014, .017), .0007, 0, 620, 1), "trigger": (trig_f, trig_p, BB(-.046, -.020, -.052, -.015, .005), .0005, 0, 130, 1), "fore": (fore_f, fore_p, BB(-.462, -.233, -.025, .049, .027), .0008, 0, 1700, 1), "carry": (carry_f, carry_p, BB(-.448, -.256, .038, .104, .017), .0007, 0, 900, 1),
    "jacket": (jacket_f, jacket_p, BB(-.620, -.452, .000, .066, .030), .0007, 0, 2300, 1), "barrel": (barrel_f, barrel_p, BB(-.742, -.438, .008, .053, .022), .0008, 0, 1200, 1), "bipod": (bipod_f, bipod_p, BB(-.675, -.454, -.019, .008, .033), .0007, 0, 900, 1), "stock": (stock_f, stock_p, BB(.098, .316, .002, .068, .023), .0008, 0, 1000, 1),
    "cheek": (cheek_f, rubber_p, BB(.162, .258, .056, .074, .014), .0006, 0, 220, 1), "pad": (pad_f, pad_p, BB(.300, .342, -.056, .086, .018), .0006, 0, 480, 1), "rail": (rail_f, metal_p, BB(-.095, .050, .061, .081, .012), .0006, 0, 500, 1), "sight": (sight_f, sight_p, BB(-.106, -.040, .070, .159, .021), .0006, 0, 1100, 1),
    "count": (count_f, count_p, BB(.054, .094, .062, .092, .019), .0005, 0, 260, 1), "cover": (cover_f, cover_p, BB(-.230, -.098, .048, .088, .036), .0007, 2, 1300, 1),
    "box": (box_f, box_p, BB(-.230, -.062, -.191, -.019, .034), .0008, 1, 1500, 0), "rows": (rows_f, belt_p, BB(-.206, -.148, -.150, -.072, .031), .0006, 1, 700, 1), "belt": (belt_f, belt_p, BB(-.206, -.148, -.059, .047, .040), .0005, 1, 2200, 0)}
