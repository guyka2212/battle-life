# md remake buildings: open bay, broken roof deck, rubble, room props, watchtower, platform with ramp, and the ready-made outposts put together from the kit. Load after bld_far.py. Every function looks at k.lod itself.
def openbay(k):                                                                                  # 4 m of open front: only the header beam, 2.68 m clear
    if k.lod == 2: openbay2(k); return
    k.rect(-2, 2.72, 2, H, -.10, .10, REC, b=0, tag="core"); span(k, -2, 2, lambda x0, x1: k.prof([(.08, 3.19), (.165, 3.19), (.225, 3.255), (.225, 3.5), (.08, 3.5)], x0, x1, MET, tag="beam")); span(k, -2, 2, lambda x0, x1: k.prof([(.08, 3.20), (.15, 3.20), (.20, 3.25), (.20, 3.5), (.08, 3.5)], x0, x1, MET, inside=True, tag="ibeam"), 4.)
    k.rect(-1.97, 2.76, -.04, 3.13, .09, .185, ARM, b=.022, tag="plate"); k.rect(.04, 2.76, 1.97, 3.13, .09, .185, ARM, b=.022, tag="plate"); k.rect(-1.97, 2.76, 1.97, 3.14, .09, .150, WNS, "inn", b=.014, tag="liner"); k.prof([(-.205, 2.68), (.205, 2.68), (.205, 2.74), (-.205, 2.74)], -2, 2, MET, b=.01, tag="soffit")
    k.rect(-1.25, 2.665, 1.25, 2.70, -.03, .03, LGT, b=0, tag="light"); [k.rect(min(s * 1.45, s * 1.75), 2.84, max(s * 1.45, s * 1.75), 3.05, .17, .200, ACC, c=.04, b=.010, tag="accent") for s in (-1, 1)]; k.bolts([(s * x, z) for s in (-1, 1) for x in (.14, 1.87) for z in (2.85, 3.04)], .185)
def deckbroken(k):
    """roof plate with a ragged hole; bars and broken edges hang in it"""
    r = k.rnd; n = 20; q = [(1.18 * r.uniform(.80, 1.08) * math.cos(TAU_ * i / n), 1.18 * r.uniform(.80, 1.08) * math.sin(TAU_ * i / n)) for i in range(n)]
    if k.lod == 2:
        o = q[::2]; a = [(-2, -2), (2, -2), (2, 2), (-2, 2)]; T = tessellate_polygon([[Vector((x, y, 0)) for x, y in a], [Vector((x, y, 0)) for x, y in o]])
        for z, g, c in ((.30, 1, ROF), (.02, -1, LIN)):
            v = [Vector((x, y, z)) for x, y in a + o]; f = [list(t) if (v[t[1]] - v[t[0]]).cross(v[t[2]] - v[t[0]]).z * g > 0 else list(t)[::-1] for t in T]; k.raw(v, f, [c] * len(f), None, "far")
        for a, b in zip(o, o[1:] + o[:1]): k.quad([(*a, .02), (*b, .02), (*b, .30), (*a, .30)], BRK, (-a[0], -a[1], 0))
        return
    k.rect(-2, -2, 2, 2, .02, .30, ROF, "up", b=.012, back=LIN, side=WNS, tag="deck"); k.rect(-2, -.09, 2, .09, -.17, .04, MET, "up", b=0, bb=.02, tag="rib"); k.rect(-.09, -2, .09, 2, -.16, .04, MET, "up", b=0, bb=.02, tag="rib"); wide = [(x * 1.03, y * 1.03) for x, y in q]
    k.cut(lambda p: (q, BRK, "up") if p["tag"] == "deck" else (wide, RST, "up"))
    for i in range(16 if not k.lod else 6): a = r.uniform(0, TAU_); d = Vector((-math.cos(a), -math.sin(a), 0)); p = Vector((1.12 * math.cos(a), 1.12 * math.sin(a), r.uniform(.10, .22))); ln = r.uniform(.2, .6); dn = Vector((r.uniform(-.2, .2), r.uniform(-.2, .2), -r.uniform(.3, .9))); k.pipe([p - d * .12, p + d * ln * .35, p + d * ln * .7 + dn * ln * .4, p + d * ln * .9 + dn * ln], .0095, RST, 5)
TAU_ = 2 * math.pi
def rubble(k):                                                                                   # low broken pieces on the floor under a hole, nobody trips over them: no collider
    r = k.rnd
    for i in range({0: 16, 1: 9, 2: 5}[k.lod]): a = r.uniform(0, TAU_); d = r.uniform(.1, 1.) ** .7 * .95; s = r.uniform(.07, .19) * (1.15 if i < 5 else .8); k.chunk((d * math.cos(a), d * math.sin(a), .05 + s * .22), (s, s * .85, s * .55), BRK if i % 4 else CON)
    if not k.lod: k.pipe([(-.55, .1, .075), (-.1, .22, .10), (.42, .12, .07)], .0095, RST, 5); k.pipe([(.1, -.5, .07), (.3, -.1, .16), (.5, .2, .07)], .0095, RST, 5)
# ---- room props. Origin = the wall's origin, back at y = .25, feet at z = .045 (the floor is at .05)
def desk(k):
    d = k.lod < 1; k.rect(-.80, .26, .80, .98, .735, .785, LIN, "up", b=.010, side=ACC); k.rect(-.77, .30, -.71, .94, .045, .74, ARD, "up", b=.006); k.rect(.28, .30, .77, .92, .045, .74, ARM, "up", b=.012)
    k.rect(-.50, .88, .20, 1.28, .46, .515, WNS, "inn", c=.03, b=.010)
    if k.lod < 2:
        k.rect(-.24, .42, -.06, .56, .78, .800, MET, "up", b=.004); k.rect(-.175, .435, -.125, .465, .79, 1.05, MET, "up", b=0)
        for z in (.12, .33, .54): k.rect(.32, z, .73, z + .175, .91, .937, ARD, "inn", b=.006)
        k.rect(-.70, .33, .29, .36, .30, .70, WNS, "up", b=0); k.rect(-.42, .68, .06, .84, .78, .800, REC, "up", b=.004)
    if d:
        for z in (.225, .435, .645): k.rect(.45, z, .60, z + .022, .93, .952, ACC, "inn", b=0)
        for x0, x1, z in ((-.44, -.05, 1.16), (-.44, .02, 1.09), (-.44, -.18, 1.02)): k.rect(x0, z, x1, z + .024, .51, .5215, LGT, "inn", b=0)
        k.rect(.40, .42, .62, .72, .78, .83, ARD, "up", b=.006); k.rect(.42, .43, .61, .70, .825, .862, WNS, "up", b=.006)
def bunk(k):
    for x in (-.98, .93):
        for y in (.26, 1.11): k.rect(x, y, x + .05, y + .05, .045, 1.75, MET, "up", b=0)
    for z in (.36, 1.28):
        k.rect(-.96, .275, .96, 1.145, z, z + .08, MET, "up", b=.006); k.rect(-.92, .295, .92, 1.125, z + .075, z + .20, LIN, "up", b=.03, c=.05)
        if k.lod < 2: k.rect(-.32, .290, .93, 1.132, z + .10, z + .222, ARD, "up", b=.028)
        if k.lod < 1: k.rect(-.86, .42, -.50, 1.00, z + .19, z + .265, WNS, "up", b=.028, c=.05)
    if k.lod < 2: [k.pipe([(x, 1.175, .06), (x, 1.175, 1.72)], .016, ACC, 6) for x in (.42, .78)]; [k.pipe([(.42, 1.175, z), (.78, 1.175, z)], .012, ACC, 5) for z in (.40, .72, 1.04)]
def shelf(k):
    if k.lod == 2:                                                                               # boards, posts and boxes as the faces one can see from the room
        Q = lambda q, c, n: k.quad(q, c, n); f = lambda x0, x1, y, z0, z1, c: Q([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], c, (0, 1, 0)); u = lambda x0, x1, y0, y1, z, c: Q([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], c, (0, 0, 1))
        for z in (.16, .72, 1.28, 1.84): f(-.83, .83, .698, z, z + .03, ACC); u(-.83, .83, .272, .698, z + .03, WNS)
        for x in (-.83, .83): f(x - .02, x + .02, .71, .045, 1.97, MET)
        for z, c in ((.19, ARD), (.75, ARM), (1.31, ARD)): f(-.74, .74, .68, z, z + .32, c); u(-.74, .74, .30, .68, z + .32, c); [Q([(s * .74, .30, z), (s * .74, .68, z), (s * .74, .68, z + .32), (s * .74, .30, z + .32)], c, (s, 0, 0)) for s in (-1, 1)]
        return
    for x in (-.85, .81):
        for y in (.26, .67): k.rect(x, y, x + .04, y + .04, .045, 1.97, MET, "up", b=0)
    for z in (.16, .72, 1.28, 1.84): k.rect(-.83, .272, .83, .698, z, z + .03, WNS, "up", b=.004 if k.lod < 1 else 0, side=ACC)
    r = k.rnd
    if k.lod < 2:
        for z, bs in ((.19, ((-.78, -.25, .36, ARD), (-.18, .22, .28, ARM), (.30, .76, .40, ARD))), (.75, ((-.76, -.40, .30, ACC), (-.30, .26, .38, ARM), (.34, .74, .24, WNS))), (1.31, ((-.74, -.20, .26, ARM), (-.10, .24, .34, ARD), (.36, .72, .30, ACC)))):
            for x0, x1, h, c in bs: k.rect(x0, .30, x1, .68, z - .004, z + h, c, "up", b=.012)
    else: [k.rect(-.74, .30, .74, .68, z, z + .32, c, "up", side=c) for z, c in ((.19, ARD), (.75, ARM), (1.31, ARD))]
def crates(k):
    def one(x0, y0, x1, y1, z0, z1, c, a):
        k.rect(x0, y0, x1, y1, z0, z1, c, "up", c=.05, b=.022, bb=.022)
        if k.lod == 2: return
        m = (x0 + x1) / 2; k.rect(m - .10, z1 - .24, m + .10, z1 - .10, y1 - .01, y1 + .020, a, "inn", b=.006)
        for x in (x0 + .11, x1 - .17): k.rect(x, y0 - .008, x + .06, y1 + .008, z0 - .004 if z0 > .1 else z0 + .03, z1 + .008, MET, "up", b=0)
    one(-.74, .27, -.03, .98, .045, .74, ARD, ACC); one(.03, .30, .74, .99, .045, .70, ARM, ACC); one(-.48, .32, .18, .95, .752, 1.35, ACC, WNS)
# ---- railings and flights for the tower
def railing(k, p0, p1, z, plate=True, dz=0.):
    p0, p1 = Vector((*p0, z)), Vector((*p1, z)); d = p1 - p0; L = d.length; i = len(k.P); n = max(1, round(L / 1.5)); xs = [.07 + (L - .14) * j / n for j in range(n + 1)]
    for x in (xs if k.lod < 2 else (xs[0], xs[-1])): k.rect(x - .024, -.024, x + .024, .024, -.01, 1.03 + dz, MET, "up", b=.006 if k.lod < 1 else 0)
    k.pipe([(-.03, 0, 1.05 + dz), (L + .03, 0, 1.05 + dz)], .032, ACC, 8)
    if plate:
        for a, b in (zip(xs, xs[1:]) if k.lod < 2 else ((xs[0], xs[-1]),)): k.prism(octo(a + .045, .12, b - .045, .84, .07) if not k.lod else [(a + .02, .12), (b - .02, .12), (b - .02, .84), (a + .02, .84)], *((-.02, .02) if not k.lod else (-.013, .013)), ARM, "out", b=.007, bb=.007); [k.rect(q - .035 * (s > 0) - .012 * (s < 0), z_, q + .012 * (s > 0) + .035 * (s < 0), z_ + .05, -.028, .028, MET, "out", b=0) for q, s in ((a + .06, 1), (b - .06, -1)) for z_ in (.25, .65) if not k.lod]
    else: k.pipe([(.07, 0, .55 + dz), (L - .07, 0, .55 + dz)], .014, MET, 6)
    k.move(i, Matrix.Translation(p0) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z"))
def flight(k, M, rails):
    """15 steps of 0.20 x 0.30 m, 1.2 m wide, rising from the origin to x = 4.5, z = 3.0; rails = sides (+-1) with a hand rail"""
    i = len(k.P); S = lambda x: x * 2 / 3; E = 4.494
    if k.lod < 2:
        for j in range(15): x = .3 * j; k.rect(x - .012, -.545, min(E, x + .294), .545, .2 * (j + 1) - .045, .2 * (j + 1), FLR if j not in (0, 14) else ACC, "up", b=.008, side=MET)
    else: k.quad([(0, -.54, .12), (E, -.54, 3.0), (E, .54, 3.0), (0, .54, .12)], FLR, (0, 0, 1)); k.quad([(0, -.54, .0), (E, -.54, 2.86), (E, .54, 2.86), (0, .54, .0)], WNS, (0, 0, -1))
    for s in (-1, 1):
        a, b = sorted((s * .541, s * .598)); k.prism([(-.05, 0), (.34, 0), (E, S(E) - .24), (E, S(E) + .10), (4.36, S(4.36) + .30 - .10), (-.05, .28)], -b, -a, ARM, "out", b=.010, bb=.010, tag="stringer")
        if k.lod < 2: q = .604; a, b = sorted((s * .597, s * q)); k.prism([(.5, S(.5) + .02), (4.0, S(4.0) + .02), (4.0, S(4.0) + .09), (.5, S(.5) + .09)], -b, -a, ACC, "out", b=0, tag="stripe")
        if s not in rails: continue
        for x in ((.10, 1.2, 2.3, 3.4, 4.40) if k.lod < 2 else (.10, 4.40)): k.rect(x - .022, s * .57 - .022, x + .022, s * .57 + .022, S(x) + .16, S(x) + 1.02, MET, "up", b=0)
        k.pipe([(-.02, s * .57, S(-.02) + 1.04), (4.47, s * .57, S(4.47) + 1.04)], .030, ACC, 8)
        if k.lod < 2: k.pipe([(.10, s * .57, S(.10) + .60), (4.40, s * .57, S(4.40) + .60)], .013, MET, 6)
    k.move(i, M)
def tower(k):
    """watchtower, deck at 6.0 m; posts, deck, roof, flights and landings stand exactly where the shipped tower has them, so its colliders and the loot place stay as they are"""
    P, Z, g, d0 = 2.2, 6.0, 1.95, k.lod < 1; Rz = lambda a: Matrix.Rotation(math.radians(a), 4, "Z"); T_ = Matrix.Translation
    for a in (-1, 1):
        for b in (-1, 1):
            x, y = a * g, b * g; k.rect(x - .32, y - .32, x + .32, y + .32, -.05, .32, CON, "up", c=.06, b=.04); k.rect(x - .15, y - .15, x + .15, y + .15, .30, 5.60, ARM, "up", b=.02, c=.04 if d0 else 0)
            if d0: k.rect(x - .175, y - .175, x + .175, y + .175, 2.90, 3.14, MET, "up", b=.012, bb=.012); k.rect(x - .168, y - .168, x + .168, y + .168, 1.02, 1.12, ACC, "up", b=.006, bb=.006)
    for f in range(4):
        i = len(k.P)
        for z0, z1 in ((.55, 2.92), (3.12, 5.45)):
            k.pipe([(-g, -g - .055, z0), (g, -g - .055, z1)], .042, MET, 6); k.pipe([(-g, -g + .055, z1), (g, -g + .055, z0)], .042, MET, 6)
            if d0: k.rect(-.13, (z0 + z1) / 2 - .13, .13, (z0 + z1) / 2 + .13, g - .02, g + .02, ARD, c=.05, b=.006, bb=.006)
        k.rect(-g, 2.96, g, 3.08, g - .05, g + .05, MET, b=0); k.move(i, Rz(90 * f))
    box = [(-P, -P), (P, -P), (P, P), (-P, P)]; k.ring(box, [(x * .91, y * .91) for x, y in box], 5.52, 5.80, MET, "up", b=.015)
    for x in ((-1.0, 0, 1.0) if k.lod < 2 else ()): k.rect(x - .05, -2.02, x + .05, 2.02, 5.60, 5.79, MET, "up", b=0)
    k.rect(-2.25, -2.25, 2.25, 2.25, 5.78, Z, FLR, "up", b=.014, side=ARM, back=LIN)
    if k.lod < 2:
        for f in range(4): i = len(k.P); k.rect(-1.6, 5.85, 1.6 if f != 2 else .6, 5.91, 2.24, 2.262, LGT, b=0) if f != 2 else k.rect(-.6, 5.85, 1.9, 5.91, 2.24, 2.262, LGT, b=0); k.move(i, Rz(90 * f))
    else:
        for f in range(4): i = len(k.P); card(k, -1.6 if f != 2 else -.6, 5.845, 1.6 if f != 2 else 1.9, 5.915, 2.268, LGT); k.move(i, Rz(90 * f))
    railing(k, (-P, -P), (P, -P), Z); railing(k, (P, -P), (P, P), Z, dz=.005); railing(k, (-P, P), (-P, -P), Z, dz=.005); railing(k, (.95, P), (-P, P), Z)
    for x0, z0, x1, z1, r in ((-.42, .24, .42, .72, (.02, .96, .78, 1.48)),): k.rect(x0 - .75 * 0, Z + z0, x1, Z + z1, P + .015, P + .040, MET, b=.006, tag="sign"); k.P[-1]["m"][-1] = DEC; k.P[-1]["uv"][len(k.P[-1]["f"]) - 1] = decaluv(k.P[-1], r)
    C = Z + 2.6                                                                                  # roof
    for a in (-1, 1):
        for b in (-1, 1): x, y = a * (P - .1), b * (P - .1); k.rect(x - .06, y - .06, x + .06, y + .06, Z - .01, C + .02, MET, "up", b=0)
    k.rect(-P - .3, -P - .3, P + .3, P + .3, C, C + .18, ARM, "up", c=.25, b=.035, bb=.03, back=LIN); k.rect(-1.75, -1.75, 1.75, 1.75, C + .17, C + .26, ROF, "up", c=.2, b=.02, side=MET)
    if k.lod < 2:
        k.rect(-.9, -.06, .9, .06, C - .04, C + .03, WRM, "up", b=0)
        for f in range(4): i = len(k.P); k.rect(-1.5, C + .055, 1.5, C + .125, P + .29, P + .312, ACC if f % 2 else LGT, b=0); k.move(i, Rz(90 * f))
    else:
        k.quad([(-.9, -.06, C - .02), (.9, -.06, C - .02), (.9, .06, C - .02), (-.9, .06, C - .02)], WRM, (0, 0, -1))
        for f in range(4): i = len(k.P); card(k, -1.5, C + .05, 1.5, C + .13, P + .318, ACC if f % 2 else LGT); k.move(i, Rz(90 * f))
    x, y = P - .75, -P + .75; k.rect(x - .14, y - .14, x + .14, y + .14, C + .24, C + .36, MET, "up", b=.012); k.pipe([(x, y, C + .30), (x, y, 9.95)], .022, MET, 6); k.rect(x - .035, y - .035, x + .035, y + .035, 9.93, 10.0, LGT, "up", b=0)
    fx, sw, ly, fy = -4.1, 1.2, 2.4, 3.0; flight(k, T_((fx, -2.1, 0)) @ Rz(90), (1,)); flight(k, T_((fx + sw / 2, fy, 3.0)), (1,))      # first flight up +y, second along +x
    k.rect(fx - .6, ly, fx + .6, ly + sw, 2.80, 3.0, FLR, "up", b=.012, side=ARM, back=LIN); k.rect(1.0, 2.256, P + .05, fy + .6, 5.78, Z, FLR, "up", b=.012, side=ARM, back=LIN)
    for x, y, z in ((fx - .52, ly + sw - .08, 2.81), (fx + .52, ly + sw - .08, 2.81), (fx + .52, ly + .08, 2.81), (fx - .52, ly + .08, 2.81), (P - .08, fy + .52, 5.79), (1.08, fy + .52, 5.79)): k.rect(x - .065, y - .065, x + .065, y + .065, .10 if k.lod < 2 else 0, z, MET, "up", b=0); k.lod < 2 and k.rect(x - .16, y - .16, x + .16, y + .16, -.05, .12, CON, "up", b=.02)
    railing(k, (fx - .57, ly), (fx - .57, ly + sw - .03), 3.0, False); railing(k, (fx - .57, ly + sw - .03), (fx + .57, ly + sw - .03), 3.0, False, .005); railing(k, (P + .02, P + .14), (P + .02, fy + .57), Z, False, .005); railing(k, (P + .02, fy + .57), (1.0, fy + .57), Z, False)
def platform(k):
    """10 x 8 m platform, top 4.3 m, two pylons, ramp towards Blender +y (Unity -Z). Pivot: middle of the platform on the ground. No lip anywhere on the walking surface"""
    T, R_ = 4.3, 9.28; d0 = k.lod < 1; o = [(-5, -4), (5, -4), (5, 4), (-5, 4)]; n = [(-4.905, -3.905), (4.905, -3.905), (4.905, 3.905), (-4.905, 3.905)]; k.ring(o, n, 3.72, T - .004, ARM, "up", b=.02)
    if d0: [k.rect(-4.9 + 1.96 * i, -3.9 + 1.95 * j, -4.9 + 1.96 * (i + 1), -3.9 + 1.95 * (j + 1), 4.04, T, FLR, "up", b=.010, back=LIN) for i in range(5) for j in range(4)]
    else: k.rect(-4.9, -3.9, 4.9, 3.9, 4.04, T, FLR, "up", back=LIN)
    if k.lod < 2:
        for y in (-2.6, 0, 2.6): k.rect(-4.92, y - .11, 4.92, y + .11, 3.76, 4.06, MET, "up", b=0)
        for x in (-2.5, 2.5): k.rect(x - .08, -3.92, x + .08, 3.92, 3.80, 4.05, MET, "up", b=0); k.rect(x - .6, -1.35, x + .6, -1.25, 4.00, 4.05, WRM, "up", b=0)
    for s in (-1, 1):
        x = s * 4.5; k.rect(x - .5, -.5, x + .5, .5, .30, 3.50, ARM, "up", c=.12, b=.03); k.rect(x - .58, -.58, x + .58, .58, -.05, .34, CON, "up", c=.13, b=.05); k.rect(x - .56 if s > 0 else x - .49, -.56, x + .49 if s > 0 else x + .56, .56, 3.46, 3.80, MET, "up", b=0)
        for g in (-1, 1): k.prism([(g * .45, 3.02), (g * 1.9, 3.74), (g * .45, 3.74)], x - .16, x + .16, ARD, "along", b=.012, bb=.012)
        k.prism([(x - s * .45, 3.02), (x - s * 1.9, 3.74), (x - s * .45, 3.74)], -.16, .16, ARD, "out", b=.012, bb=.012)
        if k.lod < 2:
            for a in range(4): i = len(k.P); k.rect(-.035, .7, .035, 2.7, .49, .512, LGT, b=0); k.rect(-.26, 2.86, .26, 3.06, .49, .518, ACC, b=.006, c=.04); k.move(i, Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.pi / 2 * a, 4, "Z"))
        else:
            for a in range(4): i = len(k.P); card(k, -.035, .7, .035, 2.7, .518, LGT); card(k, -.26, 2.86, .26, 3.06, .522, ACC); k.move(i, Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.pi / 2 * a, 4, "Z"))
    for a, L in ((0, 5), (90, 4), (180, 5), (270, 4)):                                           # number boards and light on the rim
        i = len(k.P); w = 4. if L == 5 else 5.; xb = 0 if a != 180 else 3.3; k.rect(xb - 1.0, 3.83, xb + 1.0, 4.16, w - .01, w + .018, MET, b=.006, tag="sign"); k.P[-1]["m"][-1] = DEC; k.P[-1]["uv"][len(k.P[-1]["f"]) - 1] = decaluv(k.P[-1], (.02, .42, 1.98, .86))
        if k.lod < 2: [k.rect(min(s * (xb + 1.3), s * (L - .4)), 3.93, max(s * (xb + 1.3), s * (L - .4)), 4.0, w - .01, w + .012, LGT, b=0) for s in (-1, 1) if a != 180]
        else: [card(k, min(s * (xb + 1.3), s * (L - .4)), 3.93, max(s * (xb + 1.3), s * (L - .4)), 4.0, w + .018, LGT) for s in (-1, 1) if a != 180]
        k.move(i, Matrix.Rotation(math.radians(a), 4, "Z"))
    z = lambda y, t=0.: T * (4 + R_ - y) / R_ - t; y0, y1 = 4.004, 4 + R_
    def slab(x0, x1, t0, t1, cell, side=None): e = R_ / T; k.prism([(y1 - t0 * e, 0), (y0, z(y0, t0)), (y0, z(y0, t1)), (y1 - t1 * e, 0)], x0, x1, cell, "along", b=0, side=side, back=cell)
    if d0:
        slab(-1.87, 1.87, .03, .30, WNS); N = 6
        for j in range(N):                                                                       # tread plates
            a, b = y0 + (y1 - .12 - y0) * j / N, y0 + (y1 - .12 - y0) * (j + 1) / N - .012; k.prism([(a, z(a)), (b, z(b)), (b, z(b, .05)), (a, z(a, .05))], -1.862, 1.862, FLR, "along", b=0)
    else: slab(-1.87, 1.87, 0, .30, FLR)
    for s in (-1, 1): a, b = sorted((s * 1.875, s * 2.0)); slab(a, b, 0, .42, ACC)
    if k.lod < 2:
        for s in (-1, 1): a, b = sorted((s * 1.99, s * 2.014)); e = lambda y: z(y, .24); k.prism([(5.2, e(5.2)), (11.2, e(11.2)), (11.2, e(11.2) + .07), (5.2, e(5.2) + .07)], a, b, LGT, "along", b=0)
    else:
        for s in (-1, 1): e = lambda y: z(y, .24); k.quad([(s * 2.018, 5.2, e(5.2)), (s * 2.018, 11.2, e(11.2)), (s * 2.018, 11.2, e(11.2) + .07), (s * 2.018, 5.2, e(5.2) + .07)], LGT, (s, 0, 0))
    for s in (-1, 1): k.rect(s * 1.85 - .09, 8.31, s * 1.85 + .09, 8.49, .05, z(8.5, .35), MET, "up", b=0); k.rect(s * 1.85 - .2, 8.2, s * 1.85 + .2, 8.6, -.05, .10, CON, "up", b=.02)
# ---- ready-made buildings
def unity(pos, yaw):                                                                             # Unity place -> Blender matrix
    a = math.radians(yaw); S = Matrix(((-1, 0, 0), (0, 0, -1), (0, 1, 0))); Y = Matrix(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a)))); return Matrix.Translation((-pos[0], -pos[2], pos[1])) @ (S @ Y @ S.transposed()).to_4x4()
LITE = {"Stair_3m5", "Room_Shelf", "Rubble_2m", "Roof_Corner", "Roof_Antenna", "Roof_Deck_4x4", "Roof_Deck_2x2", "Floor_Slab_2x2", "Floor_Slab_4x4"}      # ready-made buildings, LOD1: these pieces already use their far model
def lite(k, name):
    """walls of a ready-made building at LOD1: small fittings go, the inside becomes one plain strip profile"""
    if name == "Wall_CornerPillar": q = [i for i, p in enumerate(k.P) if p["tag"] == "q"]; gone = {i for j, i in enumerate(q) if j % 9 in (3, 4, 5, 6)}; k.P = [p for i, p in enumerate(k.P) if i not in gone]; return
    L = int(name.split("_")[1][0]); w = name.startswith("WallWindow"); d = name.startswith("WallDoor"); far = {"vent0", "box", "tray", "pipe"} | ({"liner", "kick", "ibeam"} if not d else set()); k.P = [p for p in k.P if p["tag"] not in far]
    if d: return
    k.P = [p for p in k.P if not (p["tag"] == "light" and min(v.y for v in p["v"]) > 0)]; card(k, -L * .22, 3.035, L * .22, 3.105, .170, WRM, True)
    a, z1 = (.8, 2.2) if L == 4 else (.5, 2.0); strips(k, L, INN, True, (a + .15, .85, z1 + .15) if w else None)
def one(name, lod, seed=0, thin=False):
    """one kit piece at one detail level, faces nobody sees already dropped in the far ones"""
    if thin and name in LITE: lod = 2
    k = Kit(lod, (zlib.crc32(name.encode()) & 0xffff) + seed); k.fit = lod == 2 or thin; k.lite = int(thin); sub, fn = PIECES[name]; far = lod == 2 and name in FAR; (FAR[name] if far else fn)(k); wl = name.startswith("Wall") and not name.endswith("Pillar")
    if thin and (name[:6] in ("Wall_2", "Wall_4", "Wall_C") or name.startswith(("WallWindow", "WallDoor"))): lite(k, name)
    if lod and not far: trim(k, float(name.split("_")[1][0]) if wl and "OpenBay" not in name else 4. if "OpenBay" in name else None)
    return k
def assemble(items, lod):
    K = Kit(lod, 7); K.fit = lod > 0; n = 0
    for name, pos, yaw in items:
        k = one(name, lod, 0, lod == 1); wl = name.startswith("Wall") and "Pillar" not in name
        if wl and lod == 0: trim(k, 4. if "4m" in name else 2.)
        k.move(0, unity(pos, yaw)); K.P += k.P
        for p in k.P:
            if p["nr"]: p["nr"] = [unity((0, 0, 0), yaw).to_3x3() @ q for q in p["nr"]]
    return K
PIECES.update({"Wall_OpenBay_4m": ("Walls", openbay), "Roof_DeckBroken_4x4": ("Buildings", deckbroken), "Rubble_2m": ("Buildings", rubble), "Room_Desk": ("Buildings", desk), "Room_Bunk": ("Buildings", bunk), "Room_Shelf": ("Buildings", shelf), "Room_Crates": ("Buildings", crates), "WatchTower": ("Buildings", tower), "Platform_Ramp": ("Buildings", platform)})
READYMADE = ("Outpost_TwoStory", "Outpost_Wide")
LIMIT = {"Wall_4m": (400, 60), "WallWindow_4m": (400, 140), "Wall_2m": (200, 36), "WallWindow_2m": (200, 100), "WallDoor_4m": (450, 110), "WallDoor_2m": (450, 110), "WallDamaged_4m": (600, 100), "WallDamaged_2m": (600, 100), "Wall_CornerPillar": (140, 36), "Stair_3m5": (700, 90), "Floor_StairOpening_2x4": (250, 40), "Ivy_Climb_A": (800, 150), "Ivy_Climb_B": (800, 150), "Ivy_Hang": (800, 150), **{n: (60, 12) for n in ("Building_FloorPlate_2x2", "Building_FloorPlate_4x4", "Floor_Slab_2x2", "Floor_Slab_4x4", "Roof_Deck_2x2", "Roof_Deck_4x4", "Roof_Edge_2m")}, "Roof_Edge_4m": (60, 14)}
