# md remake buildings: the one shared 4096 texture sheet of the whole building kit (own work, numpy only). args: <out folder> [cell px 1024]
# 4 x 4 cells of 2 x 2 m (512 px per metre). In every cell: v 0..0.08 m = edge strip (v 0 is the worn edge of a plate), v 0.10..1.98 m = plain field for the middle of plates.
# Cells: 0 ARM armour paint, 1 ARD green-grey armour, 2 MET gunmetal, 3 CON concrete, 4 LIN inner liner, 5 WNS dark inner base, 6 FLR floor tread, 7 ROF roof deck, 8 ACC orange, 9 BRK broken concrete, 10 REC dark recess, 11 RST rusty steel, 12 VNT louvre metal, 13 LEF leaves, 14 DEC signs, 15 MOS moss and dirt
import numpy as np, os, sys
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_tex.py", encoding="utf-8").read())
OUT = SCRIPT_ARGS[0]; N = int(SCRIPT_ARGS[1]) if len(SCRIPT_ARGS) > 1 else 1024; M = 2.0
xs = (np.arange(N) + .5) / N * M; X, Y = np.meshgrid(xs, xs); os.makedirs(OUT, exist_ok=True)
def sc_(h): return h * 1024 / N
def lines(per, off=0., ax=0): q = (X, Y)[ax]; return np.abs((q + off + per / 2) % per - per / 2)
def base(seed): return fbm(N, 2.3, seed, lo=1, hi=18), fbm(N, 1.0, seed + 1, lo=60), fbm(N, 1.7, seed + 2, lo=6, hi=140)
def edge(seed, w=.012):                                                  # 1 at the worn rim of a plate, with ragged chips
    n = fbm(N, 1.4, seed, lo=12, hi=260); return sstep(w * 1.6, w * .3, Y + .012 * n) , sstep(.034, .004, Y + .055 * np.clip(fbm(N, 1.7, seed + 7, lo=5, hi=120) - .22, -.3, 1) * -1.0 + .006)
def runs(seed): return sstep(.30, .85, fbm(N, 2.1, seed, lo=2, hi=60, aniso=(1, 14)) * .5 + .5)       # rain streaks: long in v
def scratches(seed, dens=.965): return sstep(dens, .995, 1 - np.abs(fbm(N, 1.2, seed, lo=16, hi=420, aniso=(1, 9)))) * sstep(.05, .5, fbm(N, 2.2, seed + 3, lo=2, hi=12))
def paint(c, seed, metal=(.40, .40, .40), dirt=(.17, .145, .115), wear=1., smooth=.50, tone=.05):
    v, f, m = base(seed); e, ch = edge(seed + 11); ch = np.maximum(ch * sstep(-.1, .3, m), e) * wear; spots = sstep(.62, .72, fbm(N, 1.9, seed + 21, lo=5, hi=90)) * wear * (Y > .06); sc = scratches(seed + 31) * .6 * wear
    bare = np.clip(np.maximum(np.maximum(ch, spots), sc), 0, 1); r = runs(seed + 41); C = col(c, N) * (1 + tone * v + .022 * f + .035 * m)[..., None]
    C = mix(C, C * np.array((.80, .77, .71)), .50 * r); C = mix(C, col(dirt, N), .30 * sstep(.15, .7, v + .5 * m) + .22 * sstep(.09, .0, Y)); primer = sstep(.05, .5, blur(bare, sc_(3)) * 3) * (1 - bare)
    C = mix(C, C * .62, primer * .8); C = mix(C, col(metal, N) * (1 + .20 * m)[..., None], bare); rust = bare * sstep(.0, .5, fbm(N, 1.8, seed + 51, lo=4, hi=60)); C = mix(C, col((.36, .19, .10), N), rust * .55)
    h = -.55 * bare + .05 * f + .10 * m; return C, h, .9 * bare * (1 - .7 * rust), np.clip(smooth + .06 * v - .14 * r + .12 * bare - .25 * rust, .05, .9)
def concrete(c, seed, rough=1.):
    v, f, m = base(seed); r = runs(seed + 5); pits = sstep(.58, .80, fbm(N, .9, seed + 6, lo=70)); chip, _ = stamps(N, 46, 6, 26 * N / 1024, seed + 8); cr = cracks(N, seed + 9, freq=3.2, width=.018, density=.66); e, ch = edge(seed + 11, .016); bl = lines(1.0, .5, 0) < .004; bl |= lines(.94, .06, 1) < .004
    C = col(c, N) * (1 + .13 * v + .05 * f + .07 * m)[..., None]; C = mix(C, C * np.array((.70, .67, .61)), .55 * r); C = mix(C, C * 1.16, .5 * ch); C = mix(C, C * .55, .8 * cr); C = mix(C, C * .74, pits * .55); C = mix(C, C * .70, bl * .8); C = mix(C, C * .9, chip * .4)
    h = .16 * v + .10 * m + .07 * f * rough - .30 * pits - .40 * chip - .9 * cr - .7 * bl - .9 * ch; return C, h, np.zeros((N, N)), .22 + .06 * v - .12 * cr
FONT = dict(zip("ABCDEFGHIKLMNOPRSTUVXY0123456789-", ("0E11111F111111", "1E11111E11111E", "0E11101010110E", "1E11111111111E", "1F10101E10101F", "1F10101E101010", "0E11101713110F", "1111111F111111", "0E04040404040E", "11121418141211", "1010101010101F", "111B1515111111", "11191513111111", "0E11111111110E", "1E11111E101010", "1E11111E141211", "0F10100E01011E", "1F040404040404", "1111111111110E", "11111111110A04", "110A0404040A11", "11110A04040404", "0E11131519110E", "040C040404040E", "0E11010204081F", "1F02040201110E", "02060A121F0202", "1F101E0101110E", "0608101E11110E", "1F010204080808", "0E11110E11110E", "0E11110F01020C", "0000001F000000")))
def text(img, s, x, y, h, bold=.34):                                     # blocky 5 x 7 letters with cut corners, x y = lower left in metres
    u = h / 7
    for i, chh in enumerate(s):
        if chh == " ": continue
        rows = [int(FONT[chh][k:k + 2], 16) for k in range(0, 14, 2)]
        for r, bits in enumerate(rows):
            for b in range(5):
                if bits >> (4 - b) & 1: cx, cy = x + (i * 6 + b + .5) * u, y + (6 - r + .5) * u; img |= np.maximum(np.abs(X - cx), np.abs(Y - cy)) < u * .5
    return img
# four looks: number, armour paint, second paint, accent. Only the BaseColor differs: T_Bld_Kit_BaseColor.png and T_Bld_Kit_B_/C_/D_BaseColor.png (half size); normal, mask and emission are shared
LOOK = {"": ("07", (.690, .695, .670), (.375, .415, .340), (.840, .400, .070)), "B": ("12", (.560, .610, .650), (.215, .285, .370), (.850, .640, .080)), "C": ("23", (.700, .640, .525), (.400, .320, .235), (.720, .130, .070)), "D": ("31", (.560, .610, .520), (.250, .265, .275), (.070, .520, .560))}
NUM, C_ARM, C_ARD, C_ACC = LOOK[""]
def deco():
    C, h, me, sm = paint((.80, .80, .77), 700, wear=.7); blk = np.zeros((N, N), bool); org = np.zeros((N, N), bool); wh = np.zeros((N, N), bool); inn = lambda x0, y0, x1, y1: (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
    hz = inn(0, .10, 2, .34); org |= hz; blk |= hz & (((X + Y) % .24) < .12)                                          # hazard band   v .10-.34
    blk |= inn(0, .38, 2, .90) ; wh |= text(np.zeros((N, N), bool), "OUTPOST " + NUM, .14, .54, .20)                      # sign board    v .38-.90
    p = inn(.0, .94, .80, 1.50); org |= p; wh |= text(np.zeros((N, N), bool), NUM, .12, 1.02, .40)                    # number plate  u 0-.80 v .94-1.50
    p = inn(.86, .94, 1.40, 1.50); org |= p; tr = inn(.90, .98, 1.36, 1.46) & (np.abs(X - 1.13) < (1.44 - Y) * .5); blk |= tr; org &= ~tr; ex = (np.abs(X - 1.13) < .022) & (Y > 1.12) & (Y < 1.31) | (np.hypot(X - 1.13, Y - 1.06) < .026); wh |= ex & tr      # warning triangle u .86-1.40
    a = inn(1.46, .94, 1.98, 1.50); blk |= a; ar = a & ((np.abs(X - 1.72) < .05) & (Y > 1.02) & (Y < 1.24) | (Y > 1.22) & (Y < 1.44) & (np.abs(X - 1.72) < (1.44 - Y) * .8)); wh |= ar                                                                  # arrow u 1.46-1.98
    blk |= inn(0, 1.54, 2, 1.94); k = np.zeros((N, N), bool); text(k, "CAUTION", .06, 1.76, .12); text(k, "SECTOR " + NUM + " - LEVEL 1", .06, 1.60, .08); wh |= k & (Y > 1.7); org |= k & (Y < 1.7); blk &= ~inn(1.36, 1.54, 2, 1.94)      # label       v 1.54-1.94
    k = 1 - np.clip(sstep(.52, .66, fbm(N, 1.8, 731, lo=5, hi=120)) + .8 * scratches(741), 0, 1)
    for m_, c in ((blk, (.13, .135, .14)), (org, C_ACC), (wh, (.86, .86, .82))): C = mix(C, col(c, N) * (1 + .06 * fbm(N, 2, 9))[..., None], m_ * k)
    r = runs(751); C = mix(C, C * np.array((.78, .75, .69)), .5 * r)
    for m_, c in LAMPS: C = mix(C, col(c, N), inn(*m_))
    return C, h * .5, me * 0, sm
LAMPS = (((1.42, 1.56, 1.68, 1.92), (.30, .80, 1.)), ((1.72, 1.56, 1.98, 1.92), (1., .88, .70)))         # blue outside and warm inside light, field in the sign cell; the emission map glows there and nowhere else
def cell(i):
    v, f, m = base(40 + 17 * i)
    if i == 0: C, h, me, s = paint(C_ARM, 100); return C, h, me, s, 2.2
    if i == 1: C, h, me, s = paint(C_ARD, 130); return C, h, me, s, 2.2
    if i == 2: C, h, me, s = paint((.205, .215, .228), 160, metal=(.50, .50, .50), wear=.8, smooth=.46); return C, h, np.maximum(me, .35), s, 2.
    if i == 3: C, h, me, s = concrete((.560, .545, .510), 190); g = sstep(.50, .10, Y) * sstep(-.35, .45, v + .5 * m); C = mix(C, col((.27, .29, .17), N), .45 * g); return C, h, me, s, 3.
    if i == 4: C, h, me, s = paint((.640, .650, .640), 220, wear=.45, smooth=.42); dots = np.hypot((X + .02) % .04 - .02, (Y + .02) % .04 - .02) < .0062; dots &= (Y > .10); C = mix(C, C * .45, dots); return C, h - .5 * dots, me, s - .1 * dots, 2.
    if i == 5: C, h, me, s = paint((.255, .285, .300), 250, wear=.8); return C, h, me, s, 2.
    if i == 6:
        C, h, me, s = paint((.330, .345, .350), 280, metal=(.55, .55, .55), wear=.6, smooth=.44); a = np.pi / 4; p = .075; q1, q2 = (X * np.cos(a) + Y * np.sin(a)), (-X * np.sin(a) + Y * np.cos(a)); g = np.maximum(1 - (((q1 + p / 2) % p - p / 2) / .030) ** 2 - (((q2 + p / 2) % p - p / 2) / .0085) ** 2, 0); g2 = np.maximum(1 - (((q1) % p - p / 2) / .0085) ** 2 - (((q2) % p - p / 2) / .030) ** 2, 0); tr = np.sqrt(np.maximum(g, g2)) * (Y > .09)
        walk = sstep(-.2, .5, v); C = mix(C, col((.52, .52, .51), N), .55 * tr * walk); C = mix(C, col((.17, .15, .12), N), .45 * sstep(.0, .6, fbm(N, 2.2, 291, lo=2, hi=30)) * (1 - tr)); return C, h + .9 * tr, np.clip(me + .4 * tr * walk, 0, 1), s + .1 * tr, 2.6
    if i == 7: C, h, me, s = concrete((.385, .385, .375), 310); gr, _ = stamps(N, 5200, 2.5 * N / 1024, 6.5 * N / 1024, 311); C = C * (.80 + .40 * gr * (1 + .5 * f))[..., None]; g = sstep(.25, .6, fbm(N, 2.2, 312, lo=2, hi=26)); C = mix(C, col((.25, .27, .15), N) * (1 + .3 * m)[..., None], .7 * g); return C, h * .5 + .8 * gr, me, s, 2.4
    if i == 8: C, h, me, s = paint(C_ACC, 340, wear=1.1); return C, h, me, s, 2.2
    if i == 9: g1, ids = stamps(N, 900, 7 * N / 1024, 24 * N / 1024, 371); C = col((.50, .48, .44), N) * (1 + .16 * v + .10 * f + .10 * m)[..., None]; t = np.random.default_rng(3).uniform(.72, 1.22, ids.max() + 1); C = mix(C, C * t[ids][..., None], (ids > 0) * .8); cr = cracks(N, 372, freq=6); C = mix(C, C * .5, cr); return C, .9 * fbm(N, 2.0, 373, lo=4, hi=200) + .5 * g1 - cr, np.zeros((N, N)), .16 + .05 * v, 6.
    if i == 10: C, h, me, s = paint((.100, .106, .115), 400, wear=.3, smooth=.35); rb = sstep(.018, .010, lines(.10, 0, 0)) * (Y > .09); C = mix(C, C * .55, rb); return C, h - .9 * rb, me * .5 + .3, s, 2.4
    if i == 11: r = fbm(N, 1.9, 431, lo=3, hi=200) * .5 + .5; C = mix(mix(col((.20, .105, .065), N), col((.43, .235, .115), N), sstep(.25, .75, r)), col((.30, .29, .28), N), .7 * sstep(.62, .8, fbm(N, 2, 432, lo=2, hi=60))); return C * (1 + .10 * f)[..., None], r + .1 * f, .45 * np.ones((N, N)), .25 + .15 * r * 0, 3.
    if i == 12: C, h, me, s = paint((.150, .158, .168), 460, wear=.5); b = (Y / .0625) % 1; sl = (Y > .09) * (X % .5 > .03) * (X % .5 < .47); C = mix(C, C * (.35 + .9 * b)[..., None], sl); return C, h + 1.8 * b * sl, me, s, 3.
    if i == 13: C = col((.20, .30, .095), N) * (1 + .45 * v + .25 * f + .2 * m)[..., None]; C = mix(C, col((.40, .36, .12), N), .6 * sstep(.25, .6, fbm(N, 2, 491, lo=2, hi=30))); vn = np.minimum(np.abs((X % .25) - .125), .05 + np.abs(((Y + np.abs((X % .25) - .125)) % .04) - .02)) < .004; return mix(C, C * 1.35, vn * .6), .3 * f - .5 * vn, np.zeros((N, N)), .38 + .1 * v, 2.
    if i == 14: C, h, me, s = deco(); return C, h, me, s, 1.8
    g, _ = stamps(N, 4200, 3 * N / 1024, 9 * N / 1024, 521); C = mix(col((.20, .165, .115), N), col((.215, .285, .095), N), sstep(-.25, .35, v + .4 * m)) * (.70 + .55 * g)[..., None]; return C, g + .3 * f, np.zeros((N, N)), .14 + .05 * v, 4.
BC, MK, NR = (np.zeros((4 * N, 4 * N, 3), np.float32), np.zeros((4 * N, 4 * N, 4), np.float32), np.zeros((4 * N, 4 * N, 3), np.float32)); BC2 = BC
for i in range(16):
    C, h, me, s, ns = cell(i); ao = cavity_ao(h, px=max(2, N // 256), k=.6); C = C * (.72 + .28 * ao[..., None]); y, x = (i // 4) * N, (i % 4) * N; BC[y:y + N, x:x + N] = np.clip(C, 0, 1); MK[y:y + N, x:x + N] = np.stack([np.clip(me, 0, 1), ao, np.ones_like(h), np.clip(s, .03, .95)], -1); NR[y:y + N, x:x + N] = normal_from_height(h, ns * 1024 / N * N / 1024)
save(OUT + "/T_Bld_Kit_BaseColor.png", BC); save(OUT + "/T_Bld_Kit_MaskMap.png", MK, data=True); save(OUT + "/T_Bld_Kit_Normal.png", NR, data=True)
EM = np.zeros((1024, 1024, 3), np.float32); e_ = lambda u, v: (int((2 + u / 2) / 4 * 1024), int((3 + v / 2) / 4 * 1024))
for (x0, y0, x1, y1), c in zip([m for m, _ in LAMPS], ((.16, .66, 1.), (1., .74, .46))): (a, b), (c0, d) = e_(x0, y0), e_(x1, y1); EM[b:d, a:c0] = c
save(OUT + "/T_Bld_Kit_Emission.png", EM)
for s_ in "BCD":
    NUM, C_ARM, C_ARD, C_ACC = LOOK[s_]; V = BC.copy()
    for i in (0, 1, 8, 14): C, h, me, s, ns = cell(i); ao = cavity_ao(h, px=max(2, N // 256), k=.6); C = C * (.72 + .28 * ao[..., None]); y, x = (i // 4) * N, (i % 4) * N; V[y:y + N, x:x + N] = np.clip(C, 0, 1)
    save(OUT + "/T_Bld_Kit_%s_BaseColor.png" % s_, (V[::2, ::2] + V[1::2, ::2] + V[::2, 1::2] + V[1::2, 1::2]) / 4)
import bpy
k = max(1, 4 * N // 1400); P = np.concatenate([BC[::k, ::k], NR[::k, ::k]], 1); save(OUT + "/_view.png", P); result = dict(size=4 * N)
