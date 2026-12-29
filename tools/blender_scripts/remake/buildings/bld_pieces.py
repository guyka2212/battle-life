# md remake buildings: the pieces. Same grid, pivots, openings and heights as the shipped kit. Load after bld_parts.py.
H = 3.5
def span(k, a, b, fn, step=2.):                                                                  # run of blocks along x with joints
    n = max(1, round((b - a) / step)) if not k.lod else 1; [fn(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]
def core(k, L, cell=REC, hole=None):
    if not hole: k.rect(-L / 2, 0, L / 2, H, -.10, .10, cell, b=0, tag="core"); return
    w, z0, z1 = hole; k.rect(-L / 2, 0, -w, H, -.10, .10, cell, b=0, tag="core"); k.rect(w, 0, L / 2, H, -.10, .10, cell, b=0, tag="core"); k.rect(-w, z1, w, H, -.10, .10, cell, b=0, tag="core")
    if z0 > 0: k.rect(-w, 0, w, z0, -.10, .10, cell, b=0, tag="core")
def bands(k, L, gap=0):                                                                          # plinth and top beam outside, kick band and top beam inside; gap = half width left free for a door
    runs = [(-L / 2, L / 2)] if not gap else [(-L / 2, -gap), (gap, L / 2)]
    for a, b in runs:
        if b - a < .04: continue
        span(k, a, b, lambda x0, x1: k.prof([(.08, 0), (.232, 0), (.232, .28), (.165, .40), (.08, .40)], x0, x1, CON, tag="plinth")); span(k, a, b, lambda x0, x1: k.prof([(.08, 0), (.185, 0), (.185, .29), (.15, .335), (.08, .335)], x0, x1, WNS, inside=True, tag="kick"))
    span(k, -L / 2, L / 2, lambda x0, x1: k.prof([(.08, 3.19), (.165, 3.19), (.225, 3.255), (.225, 3.5), (.08, 3.5)], x0, x1, MET, tag="beam")); span(k, -L / 2, L / 2, lambda x0, x1: k.prof([(.08, 3.20), (.15, 3.20), (.20, 3.25), (.20, 3.5), (.08, 3.5)], x0, x1, MET, inside=True, tag="ibeam"), 4.)
def cables(k, L):                                                                                # cable tray high on the inside, runs into the pillars
    k.rect(-L / 2, 2.72, L / 2, 3.13, .09, .128, WNS, "inn", b=0, tag="tray")
    for z, r, y in ((2.80, .024, .158), (2.875, .032, .162), (2.945, .018, .15))[:3 if not k.lod else 1]: k.pipe([(-L / 2, y, z), (L / 2, y, z)], r, RST if r == .018 else MET, 8, tag="pipe")
    for i in range(int(L) if not k.lod else 0): x = -L / 2 + .5 + i; k.rect(x - .035, 2.745, x + .035, 2.99, .12, .212, ARD, "inn", b=.01, tag="clamp")
    k.rect(-L * .22, 3.035, L * .22, 3.105, .12, .150, WRM, "inn", b=0, tag="light")
def liner(k, x0, x1, z0=.375, z1=2.68, cell=LIN, d=.145, c=.0): k.prism([(x0, z0), (x1, z0), (x1, z1 - c), (x1 - c, z1), (x0, z1)] if c else [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], .09, d, cell, "inn", b=.014, tag="liner")
def wall(k, L):
    core(k, L); bands(k, L); cables(k, L); h = L / 2 - .03
    if L == 4:
        k.prism([(-h, .445), (.30, .445), (.70, .845), (.70, 1.38), (-h, 1.38)], .09, .185, ARM, b=.024, tag="plate"); k.prism([(.385, .445), (h, .445), (h, 1.38), (.785, 1.38), (.785, .845)], .09, .165, ARD, b=.022, tag="plate")
        k.prism([(-h, 1.64), (-.62, 1.64), (-.62, 2.74), (-1.01, 3.13), (-h, 3.13)], .09, .165, ARD, b=.022, tag="plate"); k.prism([(-.54, 1.64), (h, 1.64), (h, 3.13), (-.90, 3.13), (-.54, 2.77)], .09, .185, ARM, b=.024, tag="plate")
        k.rect(-1.55, 1.475, -.15, 1.545, .09, .135, LGT, b=0, tag="light"); k.rect(.25, 1.455, 1.55, 1.565, .09, .15, ACC, c=.03, b=.012, tag="accent")
        o = lambda x0, z0, x1, z1, c: [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)]
        k.ring(o(.38, 1.98, 1.42, 2.78, .10), o(.46, 2.06, 1.34, 2.70, .07), .16, .228, MET, b=.014, tag="vent0"); k.rect(.43, 2.03, 1.37, 2.73, .17, .200, VNT, b=0, tag="vent")
        k.rect(-1.62, 2.30, -1.12, 2.65, .15, .177, MET, b=.006, decal=(.86, .95, 1.39, 1.49) if 0 else None, tag="sign"); k.P[-1]["m"][-1] = DEC; k.P[-1]["uv"][len(k.P[-1]["f"]) - 1] = decaluv(k.P[-1], (.02, .96, .78, 1.48))
        k.bolts([(-1.87, .55), (-.1, .55), (-1.87, 1.28), (.60, 1.28), (-.44, 1.74), (1.87, 1.74), (1.87, 3.03), (-.80, 3.03)], .185); k.bolts([(1.87, .55), (1.87, 1.28), (.885, 1.28), (-1.87, 1.74), (-.72, 1.74), (-1.87, 3.03)], .165)
        liner(k, -h, -.70, c=.0); liner(k, -.64, .64, cell=LIN, d=.152, c=.16); liner(k, .70, h); k.rect(-.42, .80, .42, 1.02, .14, .172, WNS, "inn", b=.01, tag="liner"); k.rect(-1.62, 1.55, -1.10, 1.95, .13, .172, MET, "inn", b=.012, tag="box"); k.rect(-1.56, 1.61, -1.16, 1.89, .16, .180, VNT, "inn", b=0, tag="box")
    else:
        k.prism([(-h, .445), (.22, .445), (.52, .745), (.52, 1.38), (-h, 1.38)], .09, .185, ARM, b=.024, tag="plate"); k.prism([(.305, .445), (h, .445), (h, 1.38), (.605, 1.38), (.605, .745)], .09, .165, ARD, b=.022, tag="plate"); k.prism([(-h, 1.64), (h, 1.64), (h, 2.75), (h - .38, 3.13), (-h, 3.13)], .09, .185, ARM, b=.024, tag="plate")
        k.rect(-.70, 1.475, .10, 1.545, .09, .135, LGT, b=0, tag="light"); k.rect(.35, 1.455, .75, 1.565, .09, .15, ACC, c=.03, b=.012, tag="accent"); k.bolts([(-.87, .55), (-.87, 1.28), (.42, 1.28), (-.87, 1.74), (.87, 1.74), (-.87, 3.03)], .185); liner(k, -h, -.03, c=.14); liner(k, .03, h)
def decaluv(p, r):
    q = [p["v"][i] for i in p["f"][-1]]; xs = [v.x for v in q]; zs = [v.z for v in q]; return [((r[0] + (v.x - min(xs)) / (max(xs) - min(xs)) * (r[2] - r[0])) / 2, (r[1] + (v.z - min(zs)) / (max(zs) - min(zs)) * (r[3] - r[1])) / 2) for v in q]
def sign(k, x0, z0, x1, z1, n0, n1, r, b=.006): k.rect(x0, z0, x1, z1, n0, n1, MET, b=b, tag="sign"); k.P[-1]["m"][-1] = DEC; k.P[-1]["uv"][len(k.P[-1]["f"]) - 1] = decaluv(k.P[-1], r)
def octo(x0, z0, x1, z1, c): return [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)]
def window(k, L):
    w, z1 = (.8, 2.2) if L == 4 else (.5, 2.0); z0 = 1.; e = w + .17; h = L / 2 - .03; core(k, L, hole=(w + .06, z0 - .06, z1 + .06)); bands(k, L); cables(k, L); g = .06; t = z1 + .17
    far = k.lod and L == 2; R4 = lambda a, b, c_, d_: [(a, b), (c_, b), (c_, d_), (a, d_)]
    if far: k.P = [p for p in k.P if p["tag"] not in ("pipe", "tray")]                          # the narrow window at LOD1: simple frame, no sills
    k.ring(octo(-e, z0 - .17, e, t, .13) if not far else R4(-e, z0 - .17, e, t), octo(-w, z0, w, z1, .035) if not far else R4(-w, z0, w, z1), -.205, .235, MET, b=.028, tag="frame")
    k.rect(-h, .445, h, z0 - .17 - g, .09, .165, ARD, b=.022, tag="plate"); q = e + g; c = min(.42, h - q - .05) if L == 4 else .0
    for s in (-1, 1):
        k.prism([(s * h, z0 - .17), (s * q, z0 - .17), (s * q, t - .06), (s * (q + c), t - .06 + c), (s * h, t - .06 + c)] if c else [(s * h, z0 - .17), (s * q, z0 - .17), (s * q, t + .03), (s * h, t + .03)], .09, .185, ARM, b=.024 if L == 4 else .018, tag="plate")
        if L == 4: k.rect(min(s * 1.42, s * 1.58), 1.10, max(s * 1.42, s * 1.58), 1.95, .17, .200, ACC, c=.04, b=.010, tag="accent"); k.bolts([(s * 1.87, .93), (s * 1.13, .93), (s * 1.87, t - .16 + c)], .185); liner(k, *sorted((s * (e + .05), s * h)))
    d = .085; zt = t - .06 + c; k.prism([(-h, zt + g), (-(q + c) + .035, zt + g), (-(q + .035), t + g), (q + .035, t + g), (q + c - .035, zt + g), (h, zt + g), (h, 3.13), (-h, 3.13)] if c else [(-h, t + .072), (h, t + .072), (h, 3.13), (-h, 3.13)], .09, .165 if L == 4 else .185, ARD if L == 4 else ARM, b=.022, tag="plate")
    k.prof([(.15, t + .09), (.345, t + .09), (.375, t + .13), (.375, t + .175), (.235, t + .30), (.15, t + .30)], -w - .02, w + .02, ACC, b=.016, tag="hood"); k.rect(-w * .8, t + .062, w * .8, t + .11, .25, .325, LGT, b=0, tag="light")
    if not far: k.prof([(.17, z0 - .155), (.30, z0 - .155), (.33, z0 - .125), (.33, z0 - .075), (.255, z0 - .022), (.17, z0 - .022)], -w - .06, w + .06, CON, b=.014, tag="sill"); k.prof([(.17, z0 - .11), (.235, z0 - .11), (.235, z0 - .035), (.215, z0 - .012), (.17, z0 - .012)], -w - .02, w + .02, LIN, b=.01, inside=True, tag="sill")
    k.rect(-e - .02, .375, e + .02, z0 - .17 - .05, .09, .145, LIN, "inn", b=.014, tag="liner"); k.rect(-e - .02, t + .05, e + .02, 2.68, .09, .145, LIN, "inn", b=.014, tag="liner")
def door(k, L):
    w, z1 = .75, 2.4; e = min(1.03, L / 2 - .025); h = L / 2 - .03; core(k, L, hole=(w + .06, 0, z1 + .06)); bands(k, L, gap=e - .02); cables(k, L); c = .22 if L == 4 else .16
    k.prism([(-e, 0), (-e, 2.68 - c), (-e + c, 2.68), (e - c, 2.68), (e, 2.68 - c), (e, 0), (w, 0), (w, z1), (-w, z1), (-w, 0)], -.215, .262, MET, b=.028, bb=.024, tag="frame")
    k.prof([(-.33, 0), (.33, 0), (.33, .018), (.24, .068), (-.24, .068), (-.33, .018)], -w - .03, w + .03, MET, b=0, tag="sill"); p = k.prism([(-w + .04, -.10), (w - .04, -.10), (w - .04, .10), (-w + .04, .10)], .05, .075, MET, "up", b=.004, tag="sill"); p["m"][-1] = DEC; p["uv"][len(p["f"]) - 1] = [((v.x + 1) / 2, (.22 + v.y) / 2) for v in [p["v"][i] for i in p["f"][-1]]]
    for s in (-1, 1): a, b = sorted((s * (w + .055), s * (e - .055))); m = (a + b) / 2; r = .035; k.rect(m - r, .55, m + r, 2.05, .24, .275, LGT, b=0, tag="light"); k.rect(a, .16, b, .44, .24, .285, ACC, b=.010, tag="accent"); k.rect(a, .30, b, 1.60, .20, .228, WNS, "inn", b=.008, tag="accent")
    k.prof([(.20, 2.70), (.60, 2.70), (.66, 2.75), (.66, 2.80), (.30, 2.93), (.20, 2.93)], -w - .12, w + .12, ACC, b=.02, tag="hood")
    for s in (-1, 1): k.prof([(.20, 2.52), (.27, 2.52), (.57, 2.68), (.57, 2.74), (.20, 2.74)], *sorted((s * .70, s * .76)), MET, b=.008, tag="hood")
    k.rect(-.45, 2.668, .45, 2.72, .40, .50, LGT, b=0, tag="light")
    if L == 4:
        for s in (-1, 1):
            q = e + .055; k.prism([(s * h, .445), (s * q, .445), (s * q, 2.46), (s * h, 2.46)], .09, .185, ARM, b=.024, tag="plate"); k.bolts([(s * 1.87, .55), (s * 1.87, 2.36), (s * 1.18, .55), (s * 1.18, 2.36)], .185); liner(k, *sorted((s * (e + .05), s * h)))
            k.prism([(s * h, 2.52), (s * (q - .02), 2.52), (s * .84, 2.735), (s * .84, 3.13), (s * h, 3.13)], .09, .165, ARD, b=.022, tag="plate")
        sign(k, 1.30, 1.42, 1.76, 1.75, .17, .197, (.02, .96, .78, 1.48)); sign(k, 1.30, 1.10, 1.76, 1.37, .17, .197, (.87, .95, 1.39, 1.49) if 0 else (.05, 1.70, .95, 1.93)); sign(k, -.74, 2.945, .74, 3.165, .09, .205, (.02, .47, 1.98, .80))
    else: k.rect(-h, 2.735, h, 3.13, .09, .165, ARD, b=.022, tag="plate")
def pillar(k):
    if k.lod: pillar1(k); return
    k.prism(octo(-.28, -.28, .28, .28, .035), .03, H - .03, WNS, "up", b=0, tag="core"); k.prism(octo(-.33, -.33, .33, .33, .07), 0, .30, CON, "up", b=.045, tag="foot"); k.prism(octo(-.33, -.33, .33, .33, .07), 3.25, H, MET, "up", b=0, bb=.03, tag="cap")
    for a in range(4):
        i = len(k.P)
        p = k.prism([(.10, .10), (.285, .10), (.312, .127), (.312, .270), (.270, .312), (.127, .312), (.10, .285)], .36, 3.19, ARM, "up", b=.022, bb=.022, tag="guard"); [p["m"].__setitem__(j, ARM + EDGE) for j in (9, 11, 13)]
        k.rect(-.03, .55, .03, 2.75, .26, .296, LGT, b=0, tag="light"); k.rect(-.095, 2.99, .095, 3.14, .26, .302, ACC, b=.01, tag="accent"); k.move(i, Matrix.Rotation(math.pi / 2 * a, 4, "Z"))
def pillar1(k):
    k.prism(octo(-.28, -.28, .28, .28, .035), .03, H - .03, WNS, "up", tag="core"); k.P[-1]["f"] = k.P[-1]["f"][1:-1]; k.P[-1]["m"] = k.P[-1]["m"][1:-1]
    k.prism(octo(-.33, -.33, .33, .33, .07), 0, .30, CON, "up", tag="foot"); k.P[-1]["f"] = k.P[-1]["f"][1:]; k.P[-1]["m"] = k.P[-1]["m"][1:]; k.prism(octo(-.33, -.33, .33, .33, .07), 3.25, H, MET, "up", tag="cap"); k.P[-1]["f"] = k.P[-1]["f"][:-1]; k.P[-1]["m"] = k.P[-1]["m"][:-1]
    for a in range(4):
        i = len(k.P); q = [(.312, .10), (.312, .270), (.270, .312), (.10, .312)]
        for u, v in zip(q, q[1:]): k.quad([(*u, .36), (*v, .36), (*v, 3.19), (*u, 3.19)], ARM, (v[1] - u[1], u[0] - v[0], 0))
        k.quad([(.27, .10, .36), (.312, .10, .36), (.312, .10, 3.19), (.27, .10, 3.19)], ARM, (0, -1, 0)); k.quad([(.10, .27, .36), (.10, .312, .36), (.10, .312, 3.19), (.10, .27, 3.19)], ARM, (-1, 0, 0)); k.quad([(*u, 3.19) for u in q], ARM, (0, 0, 1)); k.quad([(*u, .36) for u in q], ARM, (0, 0, -1))
        k.quad([(-.03, -.296, .55), (.03, -.296, .55), (.03, -.296, 2.75), (-.03, -.296, 2.75)], LGT, (0, -1, 0)); k.quad([(-.095, -.300, 2.99), (.095, -.300, 2.99), (.095, -.300, 3.14), (-.095, -.300, 3.14)], ACC, (0, -1, 0)); k.move(i, Matrix.Rotation(math.pi / 2 * a, 4, "Z"))
def damaged(k, L):
    """a wall with a breach blown through it; the top beam stays, so the roof is carried"""
    r = k.rnd
    if k.lod < 2: wall(k, L); k.P = [p for p in k.P if p["tag"] not in ("vent", "vent0", "accent", "sign", "box") + (("tray", "pipe") if getattr(k, "lite", 0) else ())]
    if k.lod < 2: k.P[0]["m"] = [CON] * len(k.P[0]["m"])
    cx, cz, rx, rz = (.05, 1.78, 1.28, .98) if L == 4 else (.02, 1.78, .66, .92)
    base = [r.uniform(.84, 1.08) for _ in range(22)]
    def hole(sc, j): n = 22; return [(cx + rx * sc * base[i] * (1 + r.uniform(-j, j)) * math.cos(2 * math.pi * i / n) * (1.0 + .12 * (i % 2)), min(3.1, cz + rz * sc * base[i] * (1 + r.uniform(-j, j)) * math.sin(2 * math.pi * i / n) * (1.0 + .10 * (i % 2)))) for i in range(n)]
    hc = hole(.86, .02); hi = hole(1.02, .03); ho = hole(1.0, .03)
    if k.lod == 2: damaged2(k, L, ho); return
    k.cut(lambda p: (hc, BRK) if p["tag"] == "core" else (ho, RST) if p["tag"] in ("plate", "light") and not all(v.z > 3.05 for v in p["v"]) else (hi, RST) if p["tag"] in ("liner", "pipe", "tray", "clamp") else None)
    def inside(x, z): return any(math.hypot(x - q[0], z - q[1]) < .05 for q in ho) or sum((a[1] > z) != (b[1] > z) and x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(ho, ho[1:] + ho[:1])) % 2 == 1
    k.P = [p for p in k.P if not (p["tag"] == "bolt" and inside(sum(v.x for v in p["v"]) / len(p["v"]), sum(v.z for v in p["v"]) / len(p["v"])))]      # no bolt may float in the hole
    for i in range((22 if L == 4 else 14) if not k.lod else 6):                                                        # bars bent out of the break
        a = r.uniform(0, 2 * math.pi); q = Vector((cx + rx * .88 * math.cos(a), r.choice((-.05, .05)), cz + rz * .88 * math.sin(a))); d = Vector((-math.cos(a), 0, -math.sin(a))); d = (Vector((0, 0, math.copysign(1, d.z))) if abs(d.z) > .7 else Vector((math.copysign(1, d.x), 0, 0))); ln = r.uniform(.16, .5); bend = Vector((r.uniform(-.2, .2), r.uniform(-.35, .35), r.uniform(-.25, .1)))
        k.pipe([q - d * .15, q + d * ln * .35, q + d * ln * .7 + bend * ln * .35, q + d * ln + bend * ln], .0095, RST, 5)
    for i in range((12 if L == 4 else 7) if not k.lod else 3): x = cx + r.uniform(-.55, .55) * rx; s = r.uniform(.05, .11); zz = min((q[1] for q in hc if abs(q[0] - x) < .35), default=1.) ; k.chunk((x, r.uniform(-.07, .07), zz + s * .5 - .012 * (i % 3)), (s, s * .8, s * .75))
def floorplate(k, a=1): k.rect(-a, -a, a, a, -.12, .05, FLR, "up", b=.012); k.bolts([(s * (a - .1), t * (a - .1)) for s in (-1, 1) for t in (-1, 1)], .05, "up", r=.022, h=.0065)
# roof: pivot at the wall tops. deck top +.30 (as the code-made box today), low edge wall +.60
def deck(k, a=1):
    k.rect(-a, -a, a, a, .02, .30, ROF, "up", b=.012, back=LIN, side=WNS); k.rect(-a, -.09, a, .09, -.17, .04, MET, "up", b=0, bb=.02, tag="rib")
    if a == 2: k.rect(-.09, -a, .09, a, -.16, .04, MET, "up", b=0, bb=.02, tag="rib"); [k.rect(s * 1. - .45, -.05, s * 1. + .45, .05, -.19, -.15, WRM, "up", b=0) for s in (-1, 1)]
def edge(k, L):
    if k.lod: edge2(k, L); k.prof([(-.168, .53), (.347, .53), (.347, .612), (-.168, .612)], -L / 2, L / 2, MET); [card(k, x - .7, .03, x + .7, .24, .462, ARD) or card(k, x - .58, .10, x + .58, .16, .478, ACC) for x in ((-1, 1) if L == 4 else (0,))]; return
    span(k, -L / 2, L / 2, lambda x0, x1: (k.prof([(-.13, .10), (.355, .10), (.355, -.10), (.385, -.14), (.44, -.08), (.44, .36), (.33, .47), (.30, .555), (-.07, .555), (-.13, .50)], x0, x1, ARM, b=.016), k.prof([(-.155, .54), (.31, .54), (.335, .565), (.335, .588), (.32, .60), (-.14, .60), (-.155, .585)], x0, x1, MET, b=.008)))
    span(k, -L / 2, L / 2, lambda x0, x1: (k.rect(x0 + .30, .03, x1 - .30, .24, .43, .468, ARD, c=.05, b=.014), k.rect(x0 + .42, .10, x1 - .42, .16, .45, .480, LGT if 0 else ACC, b=.006)))
def corner(k):                                                                                   # outer corner at -x, -y
    k.rect(-.50, -.50, .20, .20, -.17, .622, ARM, "up", c=.10, b=.05, bb=.03); k.rect(-.42, -.42, .12, .12, .60, .652, MET, "up", c=.08, b=.018)
    for a in (0, 1):
        i = len(k.P); k.rect(-.33, .06, .03, .40, .49, .525, ACC, c=.05, b=.012); k.rect(-.19, .13, -.11, .33, .51, .537, LGT, b=0)
        if a: k.move(i, Matrix.Rotation(-math.pi / 2, 4, "Z") @ Matrix.Scale(-1, 4, (1, 0, 0))); [p.update(f=[q[::-1] for q in p["f"]]) for p in k.P[i:]]
def hvac(k):                                                                                     # pivot on the deck
    N_ = 16 if not k.lod else 8; i0 = len(k.P)
    for x in (-.55, .55): k.rect(x - .06, -.42, x + .06, .42, -.02, .12, MET, "up", b=.01)
    k.rect(-.80, -.45, .80, .45, .10, .82, ARM, "up", c=.09, b=.04, bb=.02); k.rect(-.62, .22, .10, .70, .42, .468, VNT, b=0); k.ring(octo(-.68, .16, .16, .76, .05), octo(-.61, .23, .09, .69, .03), .43, .49, MET, b=.012); k.rect(.28, .24, .68, .68, .43, .475, ARD, c=.05, b=.012); k.rect(.36, .52, .60, .58, .46, .487, ACC, b=.005)
    for x in (-.38, .38):
        cc = lambda r, n=N_: [(x + r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]; k.ring(cc(.33), cc(.27), .80, .90, MET, "up", b=.012); k.prism(cc(.285), .79, .835, REC, "up", b=0); k.prism(cc(.07, 8), .83, .885, MET, "up", b=.01)
        for a in range(6 if not k.lod else 0): t = a * math.pi / 3; d = Vector((math.cos(t), math.sin(t), 0)); e = Vector((-d.y, d.x, 0)); k.raw([Vector((x, 0, .855)) + d * u + e * v + Vector((0, 0, h)) for h in (-.006, .006) for u, v in ((.05, -.02), (.26, -.05), (.26, .05), (.05, .02))], [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], [MET] * 6)
    k.pipe([(.78, .15, .45), (1.02, .15, .45), (1.08, .15, .39), (1.08, .15, -.05)], .05, MET, 8 - 3 * getattr(k, "lite", 0)); k.pipe([(.78, -.05, .35), (.96, -.05, .35), (1.0, -.05, .31), (1.0, -.05, -.05)], .035, RST, 8) if not getattr(k, "lite", 0) else 0
    if getattr(k, "lite", 0): k.P = [p for p in k.P[i0:] if len(p["v"]) and max(v.z for v in p["v"]) - min(v.z for v in p["v"]) > .03 and not (max(v.z for v in p["v"]) < .13 or min(v.z for v in p["v"]) > .82)]
def hatch(k):
    k.rect(-.55, -.55, .55, .55, -.02, .20, CON, "up", b=.03); k.rect(-.47, -.47, .47, .47, .18, .27, ARD, "up", c=.10, b=.025); k.rect(-.30, -.30, .30, .30, .26, .285, FLR, "up", c=.06, b=.008); k.pipe([(-.12, -.40, .26), (-.12, -.40, .33), (.12, -.40, .33), (.12, -.40, .26)], .014, ACC, 6)
    for x in (-.28, .28): k.rect(x - .07, .40, x + .07, .54, .19, .30, MET, "up", b=.012)
def antenna(k):
    k.prism(octo(-.24, -.24, .24, .24, .07), -.02, .16, CON, "up", b=.03); k.pipe([(0, 0, .10), (0, 0, 2.9)], .035, MET, 8); k.pipe([(0, 0, 2.8), (0, 0, 3.9)], .014, MET, 6); k.prism(octo(-.05, -.05, .05, .05, .015), 3.88, 3.98, LGT, "up", b=0)
    for a in range(3): t = a * 2.094 + .5; k.pipe([(math.cos(t) * .75, math.sin(t) * .75, .02), (math.cos(t) * .03, math.sin(t) * .03, 1.35)], .016, MET, 6); k.rect(math.cos(t) * .75 - .07, math.sin(t) * .75 - .07, math.cos(t) * .75 + .07, math.sin(t) * .75 + .07, -.01, .035, MET, "up", b=.006)
    for a, z in ((0, 2.35), (2.2, 2.0)): i = len(k.P); k.rect(-.16, -.42, .16, .42, .10, .16, ARM, c=.05, b=.014); k.rect(-.05, -.05, .05, .05, .02, .12, MET, b=0); k.move(i, Matrix.Translation((0, 0, z)) @ Matrix.Rotation(a, 4, "Z"))
# upper floors: pivot at the storey height (3.5 m steps); floor top +.05 like the ground floor, underside -.18
def slab(k, a):                                                                                  # a = half size: 1 or 2
    k.rect(-a, -a, a, a, -.18, .05, FLR, "up", b=.012, back=LIN, side=WNS); k.rect(-a, -.09, a, .09, -.225, -.16, MET, "up", b=0, bb=.02, tag="rib"); k.bolts([(s * (a - .1), t * (a - .1)) for s in (-1, 1) for t in (-1, 1)], .05, "up", r=.022, h=.0065)
    if a == 2: k.rect(-.09, -a, .09, a, -.215, -.16, MET, "up", b=0, bb=.02, tag="rib"); [k.rect(s * 1. - .45, -.05, s * 1. + .45, .05, -.245, -.20, WRM, "up", b=0) for s in (-1, 1)]
RUN0, RUN1, RISE, STEPS = -2.6, 2.0, 3.5, 20                                                     # stair foot and top edge along x, seen from the middle of the 2 x 4 m opening
def sl(x): return .05 + (x - RUN0) * RISE / (RUN1 - RUN0)                                        # walking line = ramp collider surface
def stair(k):
    """one flight of 3.5 m, 37 degrees, 1.72 m clear between the stringers. Built rising to +x, then turned: in Unity it climbs towards local +X. Pivot: middle of the opening, height of the floor it starts on"""
    t = (RUN1 - RUN0) / STEPS; r = RISE / STEPS; nose = lambda i: (RUN0 + t * i, .05 + r * i); p = [(nose(1)[0] + .03, -.05)]
    for i in range(1, STEPS): x, z = nose(i); p += [(x + .03, z - .035), (x + t + .03, z - .035)]
    p[-1] = (1.90, p[-1][1]); p += [(1.90, sl(1.90) - .30), (RUN0 + .20 / RISE * (RUN1 - RUN0), -.05)]; k.prism(p, -.858, .858, WNS, "out", b=0, tag="body")
    if k.lod:                                                                                    # LOD1: plain steps
        k.P.pop(); a = RUN0 + .20 / RISE * (RUN1 - RUN0); b = 1.90
        for i in range(1, STEPS): x, z = nose(i); e = min(b, x + t); k.quad([(x, -.857, z), (e, -.857, z), (e, .857, z), (x, .857, z)], FLR, (0, 0, 1)); k.quad([(x, -.857, z - r), (x, .857, z - r), (x, .857, z), (x, -.857, z)], ACC if i in (1, STEPS - 1) else MET, (-1, 0, 0))
        k.quad([(a, -.857, -.05), (b, -.857, sl(b) - .30), (b, .857, sl(b) - .30), (a, .857, -.05)], WNS, (0, 0, -1)); k.quad([(b, -.857, sl(b) - .30), (b, .857, sl(b) - .30), (b, .857, nose(STEPS - 1)[1]), (b, -.857, nose(STEPS - 1)[1])], WNS, (1, 0, 0))
    for i in range(1, STEPS if not k.lod else 1):
        x, z = nose(i); k.rect(x + .012, -.856, min(1.892, x + t + .05), .856, z - .045, z, FLR, "up", b=.008, tag="tread"); k.rect(x, -.80, x + .03, .80, z - .070, z + .0065, ACC if i in (1, STEPS - 1) else MET, "up", b=.005, tag="nose")
    for s in (-1, 1):
        a, b = sorted((s * .862, s * .918)); q = [(RUN0 - .06, .0), (RUN0 + .30, .0), (1.90, sl(1.90) - .38), (1.90, sl(1.90) + .13), (RUN0 + .06, sl(RUN0 + .06) + .13), (RUN0 - .06, .12)]; k.prism(q, -b, -a, ARM, "out", b=.010, bb=.010, tag="stringer")
        y0, y1 = sorted((s * .918, s * .926)); k.prism([(RUN0 + .55, sl(RUN0 + .55) - .19), (1.55, sl(1.55) - .19), (1.55, sl(1.55) - .11), (RUN0 + .55, sl(RUN0 + .55) - .11)], *((-y1, -y0) if s < 0 else (-y1, -y0)), ACC, "out", b=0, tag="stripe")
        y0, y1 = sorted((s * .852, s * .866)); k.prism([(RUN0 + .35, sl(RUN0 + .35) + .045), (1.75, sl(1.75) + .045), (1.75, sl(1.75) + .075), (RUN0 + .35, sl(RUN0 + .35) + .075)], -y1, -y0, WRM, "out", b=0, tag="light")
        for x in (RUN0 + .12, RUN0 + 1.22, RUN0 + 2.32, RUN0 + 3.42, 1.84): k.rect(x - .022, s * .89 - .022, x + .022, s * .89 + .022, sl(x) + .05, sl(x) + .93, MET, "up", b=0, tag="post")
        k.pipe([(RUN0 - .02, s * .89, sl(RUN0 - .02) + .80), (RUN0 + .06, s * .89, sl(RUN0 + .06) + .95), (1.88, s * .89, sl(1.88) + .95)], .030, ACC, 8, tag="hand"); k.pipe([(RUN0 + .12, s * .89, sl(RUN0 + .12) + .53), (1.84, s * .89, sl(1.84) + .53)], .014, MET, 6, tag="hand")
    k.move(0, Matrix.Rotation(math.pi, 4, "Z"))
def opening(k):
    """frame and railing of the 2 x 4 m stair opening. Same direction as the stair: people step off at local +X (Unity). The low end stays open: a second way down"""
    k.ring([(-2, -1), (2, -1), (2, 1), (-2, 1)], [(-1.925, -.935), (1.925, -.935), (1.925, .935), (-1.925, .935)], -.215, .072, MET, "up", b=.008, tag="frame"); k.rect(-1.985, -.80, -1.94, .80, .05, .080, ACC, "up", b=.004, tag="stripe") if not k.lod else k.quad([(-1.985, -.80, .080), (-1.94, -.80, .080), (-1.94, .80, .080), (-1.985, .80, .080)], ACC, (0, 0, 1))
    for s in (-1, 1):
        for x in (-1.93, -.65, .65, 1.93): k.rect(x - .03, s * .969 - .024, x + .03, s * .969 + .024, .05, 1.06, MET, "up", b=.008, tag="post")
        for x0, x1 in ((-1.88, -.70), (-.60, .60), (.70, 1.88)): k.prism(octo(x0, .16, x1, .62, .07) if not k.lod else [(x0, .16), (x1, .16), (x1, .62), (x0, .62)], -(s * .969 + .012), -(s * .969 - .012), ARD, "out", b=.005, bb=.005, tag="panel")
        for x, d in ((-1.90, 1), (-.68, -1), (-.62, 1), (.62, -1), (.68, 1), (1.90, -1)) if not k.lod else ():         # clips: every panel is held by the posts at two heights
            for z in (.25, .49): k.rect(min(x - d * .006, x + d * .05), z, max(x - d * .006, x + d * .05), z + .045, -(s * .969 + .018), -(s * .969 - .018), MET, "out", b=0, tag="clip")
        k.pipe([(-1.97, s * .969, 1.05), (1.97, s * .969, 1.05)], .032, ACC, 8, tag="rail"); k.pipe([(-1.93, s * .969, .82), (1.93, s * .969, .82)], .014, MET, 6, tag="rail")
    k.move(0, Matrix.Rotation(math.pi, 4, "Z"))
def ivy(k, W, top, seedling, hang=False):
    """creeper on a flat wall face: pivot at the foot of the wall on its middle line (hang: at the roof edge)"""
    r = k.rnd; o = .245 if not hang else .492; tips = [(r.uniform(-W, W) * .5, 0. if not hang else .30, r.uniform(-.35, .35)) for _ in range(seedling)]; leaves = []
    for x, z, lean in tips:
        ln = (r.uniform(.55, 1.) if not hang else r.uniform(.35, 1.)) * top; pts = []; t = 0.; n = int(ln / .16) + 2
        for i in range(n): pts.append(Vector((x, -o - r.uniform(.0, .02) , z))); x += lean * .10 + r.uniform(-.05, .05); lean += r.uniform(-.25, .25); lean = max(-.8, min(.8, lean)); z += (.16 if not hang else -.16)
        k.pipe(pts, .009, MOS, 4)
        for i, p in enumerate(pts):
            f = 1 - .55 * i / n
            for j in range(4 if r.random() < f + .25 else 2): leaves.append((p + Vector((r.gauss(0, .10 * f + .03), -r.uniform(.005, .06), r.uniform(-.09, .09))), r.uniform(.045, .085) * (.7 + .5 * f)))
    if k.lod: k.P = []                                                                           # far levels: no stems, fewer and larger leaves
    want = {0: 10 ** 9, 1: 390, 2: 35 if hang else 72}[k.lod]; pick = [leaves[int(i * len(leaves) / want)] for i in range(want)] if len(leaves) > want else leaves; big = min(3.2 if hang and k.lod == 2 else 2.6, math.sqrt(len(leaves) / len(pick)))
    for c, s in pick:
        yaw = r.uniform(-.6, .6); M = Matrix.Translation(c) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(r.uniform(-.75, -.05), 4, "X") @ Matrix.Rotation(r.uniform(-.7, .7), 4, "Y"); s = s * big
        Q = ((-s * .36, .0, s * .52), (-s * .62, .015, -s * .10), (0, -.14 * s, -s * 1.0), (s * .62, .015, -s * .10), (s * .36, .0, s * .52)) if not k.lod else ((-s * .60, .0, s * .25), (0, -.12 * s, -s), (s * .60, .0, s * .25), (0, .02, s * .55)); F_ = [[0, 1, 2], [0, 2, 4], [2, 3, 4]] if not k.lod else [[0, 1, 3], [1, 2, 3]]; v = [M @ Vector(q) for q in Q]
        if (v[F_[0][1]] - v[F_[0][0]]).cross(v[F_[0][2]] - v[F_[0][0]]).y > 0: F_ = [q[::-1] for q in F_]
        k.raw(v, F_, [LEF] * len(F_)); m = (M.to_3x3() @ Vector((0, -1, 0))).normalized(); k.P[-1]["nr"] = [((q - c) * (.9 / s) + m * .6 + Vector((0, -.8, .25))).normalized() for q in v]      # rounded, soft leaf normals
PIECES = {"Wall_2m": ("Walls", lambda k: wall(k, 2)), "Wall_4m": ("Walls", lambda k: wall(k, 4)), "WallWindow_2m": ("Walls", lambda k: window(k, 2)), "WallWindow_4m": ("Walls", lambda k: window(k, 4)), "WallDoor_2m": ("Walls", lambda k: door(k, 2)), "WallDoor_4m": ("Walls", lambda k: door(k, 4)), "WallDamaged_2m": ("Walls", lambda k: damaged(k, 2)), "WallDamaged_4m": ("Walls", lambda k: damaged(k, 4)), "Wall_CornerPillar": ("Walls", pillar),
          "Building_FloorPlate_2x2": ("Buildings", floorplate), "Building_FloorPlate_4x4": ("Buildings", lambda k: floorplate(k, 2)), "Floor_Slab_2x2": ("Buildings", lambda k: slab(k, 1)), "Floor_Slab_4x4": ("Buildings", lambda k: slab(k, 2)), "Floor_StairOpening_2x4": ("Buildings", opening), "Stair_3m5": ("Buildings", stair), "Roof_Deck_2x2": ("Buildings", deck), "Roof_Deck_4x4": ("Buildings", lambda k: deck(k, 2)), "Roof_Edge_2m": ("Buildings", lambda k: edge(k, 2)), "Roof_Edge_4m": ("Buildings", lambda k: edge(k, 4)), "Roof_Corner": ("Buildings", corner), "Roof_AirUnit": ("Buildings", hvac), "Roof_Hatch": ("Buildings", hatch), "Roof_Antenna": ("Buildings", antenna),
          "Ivy_Climb_A": ("Buildings", lambda k: ivy(k, 1.3, 3.1, 7)), "Ivy_Climb_B": ("Buildings", lambda k: ivy(k, .7, 1.9, 5)), "Ivy_Hang": ("Buildings", lambda k: ivy(k, 1.7, 1.5, 9, True))}
