# md remake: SM_Wpn_AssaultRifle parts as distance fields, in the old design space (x0.82 on export). Barrel -Y, up +Z.
BODY, METAL, GRIP, ACCENT, GLOW, GLASS = range(6)
SC = .82; UP = V(0, 0, 1)
def ax3(P): return P[:, 0], P[:, 1], P[:, 2]
def prof(P, pts, hw, ch, x0=0.0): return cmax(poly(pts, P[:, 1], P[:, 2]), np.abs(P[:, 0] - x0) - hw, ch)
def bx(P, c, s, ch=.0015): q = np.abs(P - V(*c)); return cmax(cmax(q[:, 0] - s[0] / 2, q[:, 1] - s[1] / 2, ch), q[:, 2] - s[2] / 2, ch)
def rod(P, c, r, h, a='Y', ch=.001): return cyl(P, c, {'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}[a], r, h, ch)
def cut(f, g): return np.maximum(f, -g)
def pin(f, P, hw, pts, r=.0045):
    """round head pins / screws on both flanks"""
    x = np.abs(P[:, 0])
    if not FINE: return f
    for y, z in pts:
        d = np.hypot(P[:, 1] - y, P[:, 2] - z); f = cut(f, np.maximum(d - r - .0009, hw - .0014 - x)); f = np.minimum(f, cmax(d - r, x - hw - .0006, .0008)); f = cut(f, np.maximum(np.maximum(np.abs(P[:, 1] - y) * .866 + np.abs(P[:, 2] - z) * .5, np.abs(P[:, 2] - z)) - r * .48, hw - .0016 - x))
    return f
def seam(f, P, hw, pts, w=.0014, dep=.0014): return f if not FINE else cut(f, np.maximum(line(pts, P[:, 1], P[:, 2]) - w / 2, hw - dep - np.abs(P[:, 0])))
# ------------------------------------------------ receiver
UPR = [(.150, .006), (.150, .062), (.128, .088), (-.205, .088), (-.285, .080), (-.285, .006)]
RAISE = [(.128, .014), (.128, .058), (.108, .076), (-.020, .076), (-.040, .064), (-.128, .064), (-.148, .076), (-.262, .072), (-.262, .040), (-.236, .014)]
def upper_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, UPR, .0235, .0085); f = smax(f, a * .75 + z * .66 - .0735, .003)
    f = np.minimum(f, np.maximum(prof(P, RAISE, .0280, .0045), a * .75 + z * .66 - .0760))
    f = cut(f, bx(P, (.028, -.080, .045), (.018, .078, .026), .002)); f = cut(f, rod(P, (.010, -.080, .045), .0145, .112))          # port opens into the bolt tunnel
    f = np.minimum(f, bx(P, (.0290, -.080, .0305), (.0036, .080, .0050), .0012)); f = np.minimum(f, rod(P, (.0295, -.080, .0300), .0022, .086))
    f = np.minimum(f, prof(P, [(-.034, .034), (-.034, .056), (-.020, .050), (-.020, .040)], .0075, .002, .0265))                                               # case deflector
    f = cut(f, bx(P, (.029, -.010, .0700), (.018, .110, .0070), .001))                                                                                           # charging slot
    h = bx(P, (.040, .021, .0700), (.013, .024, .0125), .003); 
    f = np.minimum(f, cyl(P, (-.029, .062, .050), (-1, .55, 0), .0085, .022, .0015)); f = np.minimum(f, cyl(P, (-.034, .065, .050), (-1, .55, 0), .0064, .020, .001))      # forward assist
    f = seam(f, P, .0280, [(.092, .010), (.092, .044), (.070, .058), (.070, .080)]); f = seam(f, P, .0280, [(-.176, .010), (-.176, .080)]); f = seam(f, P, .0280, [(-.262, .040), (-.176, .040)])
    for k in range(4): f = cut(f, np.maximum(np.abs(y + .196 + k * .013 + .35 * (z - .056)) - .0027, np.maximum(np.abs(z - .056) - .0085, .0245 - a)))
    f = pin(f, P, .0280, [(.112, .024), (.112, .062), (-.250, .026), (-.158, .026)], .0042); f = cut(f, rod(P, (0, -.29, .025), .0125, .06)); return f
def bolt_f(P):
    x, y, z = ax3(P); f = np.maximum(rod(P, (.010, -.080, .045), .0128, .106, 'Y', .002), x - .0212); f = cut(f, bx(P, (.0225, -.060, .0455), (.006, .022, .0095), .001))
    for k in range(5): f = cut(f, np.maximum(np.abs(y + .092 + k * .0065) - .0014, .0195 - x))
    return f
def chg_f(P):
    x, y, z = ax3(P); f = bx(P, (.030, .020, .0700), (.018, .012, .0058), .001); h = bx(P, (.0405, .021, .0700), (.013, .024, .0125), .003); return np.minimum(f, cut(h, np.maximum(np.abs(((y - .021) / .0046) % 1 - .5) * .0046 - .0008, .0450 - x)))
def metal_p(P): return np.full(len(P), METAL)
def chg_p(P): s = np.full(len(P), METAL); s[P[:, 0] > .0345] = GRIP; return s
def upper_p(P):
    x, y, z = ax3(P); s = np.full(len(P), BODY); s[(np.abs(x) < .0238) & (z < .078)] = METAL
    s[(bx(P, (.028, -.080, .045), (.0184, .0784, .0264), .002) < .0004) & (x > .010)] = METAL; s[(np.abs(y + .080) < .044) & (z > .0265) & (z < .0335) & (x > .0278)] = METAL
    s[(np.abs(y + .01) < .0555) & (np.abs(z - .07) < .0068) & (x > .0200)] = METAL; s[x < -.0288] = METAL
    s[(poly([(.074, .016), (.074, .036), (.020, .036), (.000, .016)], y, z) < 0) & (np.abs(x) > .0274)] = ACCENT; return s
LOW = [(.135, .008), (.135, -.012), (.118, -.026), (.050, -.030), (-.020, -.030), (-.112, -.030), (-.128, -.040), (-.140, -.060), (-.254, -.060), (-.262, -.050), (-.275, -.014), (-.275, .008)]
def lower_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, LOW, .0225, .004); f = np.minimum(f, prof(P, [(-.134, .002), (-.150, -.052), (-.250, -.052), (-.262, -.014), (-.262, .002)], .0262, .003))
    f = np.minimum(f, prof(P, [(-.132, -.054), (-.142, -.066), (-.256, -.066), (-.262, -.054)], .0270, .003))                                                       # magwell flare
    f = cut(f, prof(P, [(-.151, -.02), (-.151, -.09), (-.243, -.09), (-.243, -.02)], .0165, .0005))
    for k in range(5): f = cut(f, np.maximum(np.abs(z + .012 + k * .0076) - .0016, np.maximum(np.abs(y + .204) - .032 + k * .003, .0250 - a)))
    g = np.abs(poly([(.004, -.024), (-.014, -.0665), (-.022, -.0705), (-.086, -.0705), (-.098, -.064), (-.116, -.028)], y, z) + .0035) - .0035; f = np.minimum(f, np.maximum(cmax(g, a - .0070, .002), z + .024))      # guard
    f = np.minimum(f, cmax(poly([(-.118, -.008), (-.118, -.022), (-.130, -.026), (-.138, -.020), (-.138, -.008)], y, z), a - .0262, .0015)); f = np.minimum(f, rod(P, (0, -.121, -.040), .0052, .049, 'X', .0012))      # mag release
    f = np.minimum(f, rod(P, (0, .044, -.008), .0085, .050, 'X', .0015)); f = np.minimum(f, cmax(box(P, (0, .030, -.0055), (1, 0, 0), (0, 1, -.18), (0, .18, 1), (.054, .030, .0068), .0015), .0215 - a, .001))     # selector
    f = np.minimum(f, cmax(poly([(-.098, .004), (-.098, -.016), (-.112, -.020), (-.112, .004)], y, z), np.maximum(np.abs(x - .024) - .0040, -9), .0015))                    # bolt catch
    return pin(f, P, .0225, [(.108, -.006), (-.060, -.012), (.004, -.016), (-.090, -.022)], .0046)
def trig_f(P):
    x, y, z = ax3(P); tr = np.maximum(np.abs(np.hypot(y + .016, z + .046) - .0300) - .0034, np.maximum(-.060 - z, np.maximum(z + .022, y + .030))); return cmax(tr, np.abs(x) - .0042, .0015)
def trig_p(P): return np.full(len(P), ACCENT)
def lower_p(P):
    x, y, z = ax3(P); s = np.full(len(P), METAL); a = np.abs(x); s[(np.abs(y + .204) < .058) & (z < -.0525) & (a > .02)] = BODY; s[(a > .0236) & (np.hypot(y - .044, z + .008) < .0088)] = GRIP
    s[(a > .0236) & (np.hypot(y + .121, z + .04) < .0056)] = ACCENT; return s
GP = [(.046, -.020), (-.016, -.020), (-.020, -.030), (-.010, -.046), (-.012, -.062), (-.002, -.078), (-.003, -.094), (.006, -.112), (.004, -.130), (.012, -.137), (.056, -.140), (.064, -.130), (.058, -.090), (.052, -.050), (.060, -.032)]
def grip_f(P):
    x, y, z = ax3(P); a = np.abs(x); w = .0165 + .0022 * np.sin((z + .055) * 42) ; e = poly(GP, y, z); f = smax(e, a - w, .016)
    pan = poly([(.040, -.044), (.004, -.044), (.008, -.110), (.048, -.114), (.046, -.080)], y, z); tex = np.abs(((y + z * .55) / .0052) % 1 - .5) + np.abs(((y - z * .55) / .0052) % 1 - .5)
    f = f - .0010 * sstep(.0004, -.0012, pan) * (.25 + np.clip(tex, 0, 1)); f = np.minimum(f, prof(P, [(.008, -.131), (.010, -.1425), (.058, -.1455), (.066, -.133)], .0165, .003)); return pin(f, P, .0160, [(.030, -.032)], .004)
def grip_p(P): s = np.full(len(P), GRIP); s[P[:, 2] < -.1335] = METAL; return s
# ------------------------------------------------ handguard: hollow octagon with real windows
HG = [(-.283, .078), (-.505, .070), (-.560, .050), (-.560, .002), (-.530, -.026), (-.283, -.030)]
WIN = [[(-.318, .040), (-.306, .012), (-.348, .012), (-.360, .040)], [(-.370, .040), (-.358, .012), (-.400, .012), (-.412, .040)], [(-.422, .040), (-.410, .012), (-.452, .012), (-.464, .040)]]
def hand_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, HG, .0300, .003); f = smax(f, a * .72 + z * .69 - .0610, .002); f = smax(f, a * .72 - z * .69 - .0315, .002)
    f = np.minimum(f, np.maximum(prof(P, [(-.283, .050), (-.300, .058), (-.480, .053), (-.500, .042), (-.488, .002), (-.300, -.002), (-.283, .006)], .0325, .0025), -9))
    f = cut(f, np.maximum(np.maximum(np.hypot(x, (z - .025) * .82) - .0215, .0 + y + .20), -.545 - y))
    for w in WIN: f = cut(f, cmax(poly(w, y, z), .012 - a, .0001)); f = cut(f, np.maximum(poly(w, y, z) - .0022, .0312 - a))
    for k in range(4): f = cut(f, np.maximum(cmax(np.abs(y + .330 + k * .046) - .0150, a - .0040, .002), z + .020)); f = cut(f, np.maximum(cmax(np.abs(y + .330 + k * .046) - .0150, np.abs(a * .69 + z * .72 - .0) * 0 + np.abs((z - .055) * .69 - (a - .0270) * .72) - .0032, .001), .0585 - (a * .72 + z * .69)))
    f = seam(f, P, .0300, [(-.506, .070), (-.514, .030), (-.506, -.026)]); f = cut(f, np.maximum(np.maximum(np.abs(y + .536) - .0085, np.abs(z - .026) - .0030), .0275 - a)); return pin(f, P, .0325, [(-.294, .026), (-.480, .026)], .0040)
def hand_p(P):
    x, y, z = ax3(P); s = np.full(len(P), BODY); a = np.abs(x); s[np.maximum(np.hypot(x, (z - .025) * .82) - .0222, y + .20) < 0] = METAL; s[(y < -.5145 + .2 * np.abs(z - .03)) & (a < .035)] = METAL; s[(np.abs(z - .0465) < .0022) & (a > .0315) & (y > -.47) & (y < -.31)] = ACCENT; return s
def barrel_f(P):
    x, y, z = ax3(P); c = (0, 0, .025); r = np.hypot(x, z - .025); th = np.arctan2(z - .025, x); f = np.maximum(r - .0100 + .0011 * sstep(.2, .8, np.cos(th * 6)) * sstep(-.60, -.59, -np.abs(y + .42) - .43), np.maximum(-.700 - y, y + .270))
    f = np.minimum(f, rod(P, (0, -.40, .049), .0046, .30)); f = np.minimum(f, cmax(poly([(-.556, .010), (-.556, .054), (-.566, .058), (-.590, .046), (-.594, .010)], y, z), np.abs(x) - .0125, .003)); f = np.minimum(f, rod(P, (0, -.606, .025), .0132, .016))
    m = cmax(cmax(r - .0195, np.abs(y + .709) - .046, .003), np.maximum(np.abs(x), np.abs(z - .025)) - .0178, .001)
    for k in range(3): m = cut(m, np.maximum(np.maximum(np.abs(y + .690 + k * .0165 + .25 * (z - .025)) - .0044, np.abs(z - .025) - .0092), .0070 - np.abs(x))); m = cut(m, np.maximum(np.maximum(np.abs(y + .690 + k * .0165) - .0032, np.abs(x) - .0045), .036 - z))
    m = cut(m, np.maximum(np.abs(y + .669) - .0014, .0165 - r)); f = np.minimum(f, m); f = cut(f, np.maximum(r - .0068, y + .62)); f = cut(f, np.maximum(r - .0068 - np.maximum(-.744 - y, 0) * .6, y + .735)); return f
def barrel_p(P): return np.full(len(P), METAL)
# ------------------------------------------------ stock
def stock_f(P, W='body'):
    x, y, z = ax3(P); a = np.abs(x); f = np.minimum(rod(P, (0, .225, .038), .0165, .20), cmax(np.maximum(np.abs(y - .155) - .0085, -9), np.maximum(a - .0215, np.abs(z - .034) - .0255), .005))
    for k in range(5): f = cut(f, np.maximum(np.abs(y - .182 - k * .012) - .0024, z - .026))
    b = prof(P, [(.232, .066), (.390, .064), (.412, .050), (.412, -.088), (.394, -.100), (.362, -.096), (.300, -.040), (.250, -.012), (.232, -.004)], .0205, .006); b = smax(b, a * .7 + z * .714 - .0530, .003)
    b = cut(b, prof(P, [(.300, .006), (.380, .006), (.388, -.004), (.388, -.066), (.372, -.074), (.318, -.028)], .06, .001)); b = cut(b, np.maximum(poly([(.300, .006), (.380, .006), (.388, -.004), (.388, -.066), (.372, -.074), (.318, -.028)], y, z) - .0040, .0175 - a))
    f0 = f; b = np.minimum(b, prof(P, [(.250, .044), (.262, .052), (.372, .050), (.384, .042), (.376, .022), (.262, .020)], .0232, .003)); b = cut(b, rod(P, (0, .235, .038), .0180, .15)); f = b
    if W == 'tube': return f0
    ck = smax(prof(P, [(.248, .060), (.262, .080), (.372, .078), (.388, .062)], .0160, .004), a * .7 + z * .714 - .0615, .004)
    if W == 'cheek': return ck
    f = np.maximum(f, -(ck - .0009))                       # cheek rest
    f = np.minimum(f, prof(P, [(.246, -.006), (.290, -.030), (.284, -.040), (.268, -.036), (.240, -.018)], .0080, .002)); f = np.minimum(f, rod(P, (0, .262, .006), .0070, .0475, 'X', .0015))
    pad = smax(prof(P, [(.410, .058), (.426, .056), (.434, .040), (.434, -.090), (.426, -.104), (.410, -.104)], .0215, .005), -1 + 0 * x, .001)
    for k in range(10): pad = cut(pad, np.maximum(np.abs(z - .044 + k * .0148) - .0022, np.maximum(.4305 - y, a - .015)))
    if W == 'pad': return pad
    f = np.maximum(f, y - .4092); f = seam(f, P, .0232, [(.330, .050), (.322, .020)]); f = pin(f, P, .0205, [(.400, .046), (.400, -.082)], .0042); return cut(f, cmax(np.abs(y - .398) - .0040, np.abs(z + .040) - .012, .002) + 0 * a)
def tube_f(P): return stock_f(P, 'tube')
def cheek_f(P): return stock_f(P, 'cheek')
def pad_f(P): return stock_f(P, 'pad')
def grip2_p(P): return np.full(len(P), GRIP)
def stock_p(P):
    x, y, z = ax3(P); s = np.full(len(P), BODY); 
    s[(poly([(.246, -.006), (.290, -.030), (.284, -.040), (.268, -.036), (.240, -.018)], y, z) < .001) & (np.abs(x) < .0085)] = ACCENT; s[(np.abs(x) > .0206) & (np.hypot(y - .262, z - .006) < .0074)] = ACCENT; return s
def rail_f(P):
    x, y, z = ax3(P); a = np.abs(x); d = np.maximum(np.maximum(a - .0110, np.abs(z - .096) - .0135), -9); d = np.maximum(d, a + np.abs(z - .1025) - .0148 + 0 * a) if False else d
    top = np.maximum(np.maximum(a - .0128, a + np.abs(z - .1015) - .0168), np.abs(z - .1015) - .0060); f = np.minimum(np.maximum(a - .0095, np.abs(z - .083) - .017), top)
    ph = ((y + .5) / .0205) % 1; f = cut(f, np.maximum(np.abs(ph - .5) * .0205 - .0046, .1030 - z)); f = np.maximum(f, np.maximum(-.482 - y, y - .070)); return np.maximum(f, -(z - .066))
def rail_p(P): return np.full(len(P), METAL)
SY = -.112
def sight_f(P):
    x, y, z = ax3(P); a = np.abs(x); f = prof(P, [(-.066, .110), (-.066, .124), (-.076, .131), (-.150, .131), (-.160, .122), (-.160, .110)], .0185, .003); f = np.minimum(f, prof(P, [(-.078, .098), (-.078, .114), (-.148, .114), (-.148, .098)], .0195, .003)); f = cut(f, np.maximum(a - .0132, .1062 - .2 - z) if False else np.maximum(np.maximum(a - .0135, z - .1085), .09 - z))
    o = cmax(cmax(a - .0232, np.abs(z - .1545) - .0255, .0065), np.abs(y - SY - .10 * (z - .154)) - .030, .003); i = cmax(cmax(a - .0170, np.abs(z - .154) - .0180, .004), np.abs(y - SY) - .06, .0001); f = np.minimum(f, cut(o, i))
    f = cut(f, np.maximum(np.maximum(np.abs(np.abs(y - SY) - .0135) - .0022, np.abs(z - .150) - .012), .0220 - a)); f = np.minimum(f, cmax(np.maximum(a - .0060, np.abs(y - SY) - .018), np.abs(z - .180) - .0020, .001))
    f = np.minimum(f, rod(P, (.019, -.136, .108), .0070, .014, 'X', .001)); f = np.minimum(f, rod(P, (.019, -.090, .108), .0070, .014, 'X', .001))
    for k in range(2): f = np.minimum(f, bx(P, (-.0190, -.100 - k * .018, .1225), (.0060, .0110, .0070), .001))
    return f
def sight_p(P):
    x, y, z = ax3(P); s = np.full(len(P), METAL); s[(x < -.0188) & (np.abs(z - .1225) < .0038) & (y > -.125) & (y < -.093)] = GRIP; s[(np.abs(x) < .0064) & (z > .1802)] = ACCENT; return s
CN = nrm((0, .30, 1))
def count_f(P):
    c = V(0, .108, .0945); Y = V(0, CN[2], -CN[1]); f = box(P, c, (1, 0, 0), Y, CN, (.046, .056, .018), .004); q = P - c; f = cut(f, cmax(np.maximum(np.abs(q[:, 0]) - .0185, np.abs(q @ Y) - .0230), .0072 - q @ CN, .0001)); return np.minimum(f, prof(P, [(.076, .080), (.076, .098), (.140, .076), (.140, .060)], .0190, .003))
def count_p(P):
    c = V(0, .108, .0945); Y = V(0, CN[2], -CN[1]); q = P - c; s = np.full(len(P), METAL); u, v = q[:, 0], -(q @ Y); inn = (np.abs(u) < .0186) & (np.abs(v) < .0231) & (q @ CN > .0060) & (q @ CN < .0082); s[inn] = GRIP
    seg = np.full(len(P), 9., F)                                                                                                                                    # "32"
    for x0, segs in ((-.0085, "abgcd"), (.0085, "abged")):
        L = {"a": [(-.0048, .0105), (.0048, .0105)], "b": [(.0056, .0095), (.0056, .001)], "c": [(.0056, -.001), (.0056, -.0095)], "d": [(-.0048, -.0105), (.0048, -.0105)], "e": [(-.0056, -.001), (-.0056, -.0095)], "g": [(-.0048, 0), (.0048, 0)]}
        for k in segs: seg = np.minimum(seg, line([(L[k][0][0] + x0, L[k][0][1] + .003), (L[k][1][0] + x0, L[k][1][1] + .003)], -u, -v if False else v))
    s[inn & (seg < .00135)] = GLOW; s[inn & (np.abs(v + .0165) < .0014) & (np.abs(u) < .015) & ((u / .0038) % 1 < .75)] = GLOW; return s
# ------------------------------------------------ magazine
def magc(P):
    x, y, z = ax3(P); t = -.012 - z; yc = -.197 - .30 * np.maximum(t - .045, 0) - .55 * np.maximum(t - .045, 0) ** 2; return x, y - yc, t
def mag_f(P):
    x, y, t = magc(P); a = np.abs(x); d = cmax(cmax(a - .0140, np.abs(y) - .0410, .004), np.maximum(-t, t - .226), .001); r = np.maximum(cmax(a - .0156, np.abs(y) - .0425, .004), np.maximum(.066 - t, t - .216)); f = np.minimum(d, cmax(r, np.full(len(P), -1, F), .001))
    for k in range(6): f = cut(f, np.maximum(np.maximum(np.abs(t - .086 - k * .0215) - .0032, np.abs(y - .012) - .0190), .0140 - a))
    f = cut(f, np.maximum(cmax(np.abs(y + .0245) - .0060, np.abs(t - .140) - .055, .003), .0135 - a)); rd = np.maximum(np.hypot((y + .0245) * 0 + (((t - .140) / .0135) % 1 - .5) * .0135, a - .0100) - .0058, np.maximum(np.abs(y + .0245) - .0075, np.abs(t - .140) - .056)); f = np.minimum(f, rd)
    bp = cmax(cmax(a - .0180, np.abs(y) - .0460, .005), np.abs(t - .227) - .0105, .003); f = np.minimum(f, bp); f = cut(f, np.maximum(np.abs(t - .2275) - .0012, np.maximum(.0172 - a, -9))); f = cut(f, np.maximum(np.maximum(a - .0095, np.abs(y) - .033), .008 - t) * 1.0 if False else np.maximum(np.maximum(a - .0100, np.abs(y) - .034), t - .004))
    return np.minimum(f, np.maximum(np.hypot(x, t - .0045) - .0058, np.abs(y) - .031))
def mag_p(P):
    x, y, t = magc(P); a = np.abs(x); s = np.full(len(P), METAL); s[t > .2165] = GRIP; s[(np.abs(y + .0245) < .0062) & (np.abs(t - .140) < .0552) & (a > .0085) & (a < .0142)] = ACCENT; s[(np.hypot(x, t - .0045) < .0061) & (np.abs(y) < .0312)] = ACCENT; return s
R1, R2 = V(-.05, 0, 0), V(.05, 0, 0)
def BB(y0, y1, z0, z1, w=.05): return V(-w, y0, z0), V(w, y1, z1)
PARTS = {  # field, paint, bounds, voxel, object, tris, symmetric half
    "upper": (upper_f, upper_p, BB(-.30, .16, -.002, .095, .056), .00085, 0, 2700, 0), "lower": (lower_f, lower_p, BB(-.285, .145, -.08, .014), .0009, 0, 2500, 0), "grip": (grip_f, grip_p, BB(-.03, .075, -.15, -.014), .0008, 0, 700, 1),
    "hand": (hand_f, hand_p, BB(-.57, -.275, -.04, .085), .0009, 0, 2600, 1), "barrel": (barrel_f, barrel_p, BB(-.765, -.26, -.005, .068, .03), .0009, 0, 1300, 1), "stock": (stock_f, stock_p, BB(.22, .42, -.115, .075), .0009, 0, 1300, 1), "tube": (tube_f, metal_p, BB(.13, .33, .0, .07), .0009, 0, 420, 1), "cheek": (cheek_f, grip2_p, BB(.24, .395, .045, .09), .0009, 0, 180, 1), "pad": (pad_f, grip2_p, BB(.40, .44, -.11, .065), .0009, 0, 380, 1),
    "bolt": (bolt_f, metal_p, BB(-.14, -.02, .025, .065), .0007, 0, 420, 0), "charge": (chg_f, chg_p, BB(.0, .04, .055, .085), .0006, 0, 260, 0), "trigger": (trig_f, trig_p, BB(-.055, -.025, -.066, -.02), .0006, 0, 160, 1),
    "rail": (rail_f, rail_p, BB(-.51, .08, .070, .112, .02), .0009, 0, 1300, 1), "sight": (sight_f, sight_p, BB(-.175, -.055, .095, .186, .034), .0008, 0, 1300, 0), "count": (count_f, count_p, BB(.06, .15, .055, .12, .03), .0008, 0, 300, 0),
    "mag": (mag_f, mag_p, BB(-.34, -.14, -.27, -.002, .024), .0009, 1, 1500, 1)}
