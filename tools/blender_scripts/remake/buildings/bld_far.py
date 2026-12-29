# md remake buildings: the far detail levels. trim() drops faces nobody can see (LOD1); FAR = {piece: builder} makes LOD2 from open strips along the wall profile. Load after bld_pieces.py.
def trim(k, L=None):
    """removes faces that always lie against a neighbour: wall ends at +-L/2, bottom z = 0 and top z = 3.5, and backs buried in the wall core"""
    for p in k.P:
        keep = []
        for i, f in enumerate(p["f"]):
            v = [p["v"][j] for j in f]; c = sum((v[0].cross(v[1]) for v in [((a - v[0]), (b - v[0])) for a, b in zip(v[1:], v[2:])]), Vector()); n = c.normalized() if c.length > 1e-12 else Vector((0, 0, 1)); out = False
            if L: out = any(all(abs(q.x - s * L / 2) < 2e-4 for q in v) for s in (-1, 1)) or all(abs(q.z) < 2e-4 for q in v) or all(abs(q.z - H) < 2e-4 for q in v) or (p["tag"] != "core" and abs(n.y) > .9 and all(abs(q.y) < .0999 for q in v))
            if not out: keep.append(i)
        p["uv"] = {a: p["uv"][b] for a, b in enumerate(keep) if b in p["uv"]}; p["f"] = [p["f"][i] for i in keep]; p["m"] = [p["m"][i] for i in keep]
    k.P = [p for p in k.P if p["f"]]
OUT = [((.232, 0), (.232, .28), CON), ((.232, .28), (.185, .42), CON), ((.185, .42), (.185, 1.40), ARM), ((.185, 1.40), (.185, 1.62), WNS), ((.185, 1.62), (.185, 3.19), ARM), ((.185, 3.19), (.225, 3.255), MET), ((.225, 3.255), (.225, 3.5), MET)]
INN = [((.185, 0), (.185, .29), WNS), ((.185, .29), (.145, .375), WNS), ((.145, .375), (.145, 2.70), LIN), ((.145, 2.70), (.15, 3.20), WNS), ((.15, 3.20), (.20, 3.25), MET), ((.20, 3.25), (.20, 3.5), MET)]
def strips(k, L, S, inside=False, hole=None, split=None):
    """profile strips along the wall; hole = (half width, z0, z1) stays open; split = {strip number: (x, cell left, cell right)}"""
    h = L / 2; at = lambda a, b, z: (a[0] + (b[0] - a[0]) * (z - a[1]) / max(1e-6, b[1] - a[1]), z)
    for i, (a, b, c) in enumerate(S):
        def full(x0, x1, p, q):
            if split and i in split and x0 < split[i][0] < x1: t, l, r = split[i]; k.run(x0, t, p, q, l, inside); k.run(t, x1, p, q, r, inside)
            else: k.run(x0, x1, p, q, c, inside)
        if not hole or b[1] <= hole[1] + 1e-6 or a[1] >= hole[2] - 1e-6: full(-h, h, a, b); continue
        w, z0, z1 = hole; lo, hi = max(a[1], z0), min(b[1], z1)
        if a[1] < z0: full(-h, h, a, at(a, b, z0))
        if b[1] > z1: full(-h, h, at(a, b, z1), b)
        if h - w > .04: k.run(-h, -w, at(a, b, lo), at(a, b, hi), c, inside); k.run(w, h, at(a, b, lo), at(a, b, hi), c, inside)
def card(k, x0, z0, x1, z1, o, cell, inside=False, r=None):                                     # flat mark in front of a wall face
    g = 1 if inside else -1; q = [(x0, g * o, z0), (x1, g * o, z0), (x1, g * o, z1), (x0, g * o, z1)]; u = [(r[0] / 2, r[1] / 2), (r[2] / 2, r[1] / 2), (r[2] / 2, r[3] / 2), (r[0] / 2, r[3] / 2)] if r else None; k.quad(q, cell, (0, g, 0), u)
def hood2(k, w, z0, d, h): k.quad([(-w, -.18, z0), (w, -.18, z0), (w, -d, z0), (-w, -d, z0)], ACC, (0, 0, -1)); k.quad([(-w, -d, z0), (w, -d, z0), (w, -d, z0 + .08), (-w, -d, z0 + .08)], ACC, (0, -1, 0)); k.quad([(-w, -d, z0 + .08), (w, -d, z0 + .08), (w, -.18, z0 + h), (-w, -.18, z0 + h)], ACC, (0, -1, 1))
def wall2(k, L):
    big = L == 4; strips(k, L, OUT, split={2: (.54, ARM, ARD), 4: (-.58, ARD, ARM)} if big else None); strips(k, L, INN, True); card(k, *((-1.55, 1.475, -.15, 1.545) if big else (-.70, 1.475, .10, 1.545)), .206, LGT); card(k, *((.25, 1.455, 1.55, 1.565) if big else (.35, 1.455, .75, 1.565)), .206, ACC); card(k, -L * .22, 3.035, L * .22, 3.105, .170, WRM, True)
    if big: card(k, .38, 1.98, 1.42, 2.78, .206, VNT); card(k, -1.62, 2.30, -1.12, 2.65, .206, DEC, r=(.02, .96, .78, 1.48))
def window2(k, L):
    w, z1 = (.8, 2.2) if L == 4 else (.5, 2.0); z0 = 1.; e = w + .17; t = z1 + .17; h = (e - .02, z0 - .15, t - .02); strips(k, L, OUT[:2] + [((.185, .42), (.185, .80), ARD), ((.185, .80), (.185, 3.19), ARM)] + OUT[5:], hole=h); strips(k, L, INN, True, h); R = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]; k.ring(R(-e, z0 - .17, e, t), R(-w, z0, w, z1), -.205, .235, MET, tag="frame")
    hood2(k, w + .02, t + .09, .36, .21); card(k, -L * .22, 3.035, L * .22, 3.105, .170, WRM, True); card(k, -w * .8, t + .062, w * .8, t + .088, .26, LGT)
    if L == 4:
        [card(k, min(s * 1.42, s * 1.58), 1.10, max(s * 1.42, s * 1.58), 1.95, .206, ACC) for s in (-1, 1)]; q = e + .06; zt = t + .42      # green plate over the window, same outline as near by
        for a, b, c, d in (((-1.97, zt), (1.97, zt), (1.97, 3.13), (-1.97, 3.13)), ((-(q + .035), t + .06), (q + .035, t + .06), (q + .385, zt), (-(q + .385), zt))): k.quad([(x, -.206, z) for x, z in (a, b, c, d)], ARD, (0, -1, 0))
def door2(k, L):
    w, z1 = .75, 2.4; e = min(1.03, L / 2 - .025); h = (e - .02, 0, 2.66); strips(k, L, OUT, hole=h); strips(k, L, INN, True, h); k.prism([(-e, 0), (-e, 2.68), (e, 2.68), (e, 0), (w, 0), (w, z1), (-w, z1), (-w, 0)], -.215, .262, MET, tag="frame"); hood2(k, w + .12, 2.70, .64, .23)
    card(k, -L * .22, 3.035, L * .22, 3.105, .170, WRM, True)
    for s in (-1, 1): m = s * (w + e) / 2; card(k, m - .035, .55, m + .035, 2.05, .283, LGT)
    if L == 4: card(k, -.74, 2.945, .74, 3.165, .206, DEC, r=(.02, .47, 1.98, .80))
def damaged2(k, L, ho):
    strips(k, L, [OUT[0], OUT[1], OUT[5], OUT[6]]); strips(k, L, [INN[0], INN[1], INN[4], INN[5]], True); o = [(x, max(.47, min(3.1, z))) for x, z in ho[::2]]; h = L / 2
    for g, d, z0, z1, c in ((-1, .185, .42, 3.19, ARM), (1, .145, .375, 3.20, LIN)):
        a = [(-h, z0), (h, z0), (h, z1), (-h, z1)]; q = [Vector((x, g * d, z)) for x, z in a + o]; T = tessellate_polygon([[Vector((x, z, 0)) for x, z in a], [Vector((x, z, 0)) for x, z in o]]); f = []
        for t in T: n = (q[t[1]] - q[t[0]]).cross(q[t[2]] - q[t[0]]); f.append(list(t) if n.y * g > 0 else list(t)[::-1])
        k.raw(q, f, [c] * len(f), None, "far")
    c = sum((Vector((x, 0, z)) for x, z in o), Vector()) / len(o)
    for a, b in zip(o, o[1:] + o[:1]): m = Vector(((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2)); k.quad([(a[0], -.185, a[1]), (b[0], -.185, b[1]), (b[0], .145, b[1]), (a[0], .145, a[1])], BRK, c - m)
def openbay2(k):
    top = [OUT[4], OUT[5], OUT[6]]; strips(k, 4, [((.185, 2.68), (.185, 3.19), ARM)] + top[1:]); strips(k, 4, [((.145, 2.68), (.15, 3.20), WNS)] + INN[4:], True); k.quad([(-2, -.185, 2.68), (2, -.185, 2.68), (2, .145, 2.68), (-2, .145, 2.68)], MET, (0, 0, -1)); card(k, -1.2, 2.84, 1.2, 2.92, .206, LGT)
def antenna2(k): k.pipe([(0, 0, 0), (0, 0, 2.9)], .035, MET, 5); k.pipe([(0, 0, 2.8), (0, 0, 3.98)], .014, MET, 5); [k.quad([(-.16, y, 1.95), (.16, y, 1.95), (.16, y, 2.75), (-.16, y, 2.75)], ARM, (0, g, 0)) for y, g in ((-.16, -1), (-.10, 1))]
def loop(k, pts, z0, z1, cell):                                                                  # upright band round a closed outline (counter-clockwise from above)
    for a, b in zip(pts, pts[1:] + pts[:1]): k.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], cell, (b[1] - a[1], a[0] - b[0], 0))
def pillar2(k):
    loop(k, octo(-.312, -.312, .312, .312, .05), 0, H, ARM)
    for a in range(4): i = len(k.P); card(k, -.03, .55, .03, 2.75, .333, LGT); k.move(i, Matrix.Rotation(math.pi / 2 * a, 4, "Z"))
def box2(k, x0, y0, x1, y1, z0, z1, top, side, bottom=None): k.rect(x0, y0, x1, y1, z0, z1, top, "up", b=0, side=side, back=side if bottom is None else bottom)
def edge2(k, L):
    P = [(.44, -.10), (.44, .36), (.32, .60), (-.155, .60), (-.155, .10)]; C = (ARM, ARM, MET, ARM); h = L / 2
    for a, b, c, n in zip(P, P[1:], C, ((0, -1, 0), (0, -1, .5), (0, 0, 1), (0, 1, 0))): k.quad([(-h, -a[0], a[1]), (h, -a[0], a[1]), (h, -b[0], b[1]), (-h, -b[0], b[1])], c, n)
    k.quad([(-h, -.13, -.10), (h, -.13, -.10), (h, -.44, -.10), (-h, -.44, -.10)], ARM, (0, 0, -1))
    if k.lod == 2: [card(k, x - .60, .085, x + .60, .175, .465, ACC) for x in ((-1, 1) if L == 4 else (0,))]
def corner2(k):
    k.prism(octo(-.50, -.50, .20, .20, .10), -.17, .64, ARM, "up")
    for (x0, z0, x1, z1), o, c in (((-.33, .06, .03, .40), .522, ACC), ((-.19, .13, -.11, .33), .540, LGT)): card(k, x0, z0, x1, z1, o, c); k.quad([(-o, x0, z0), (-o, x1, z0), (-o, x1, z1), (-o, x0, z1)], c, (-1, 0, 0))
def stair2(k):
    a, b = RUN0 + .02, 1.90; z = lambda x: sl(x) - .03; k.quad([(a, -.858, z(a)), (b, -.858, z(b)), (b, .858, z(b)), (a, .858, z(a))], FLR, (0, 0, 1)); k.quad([(a + .3, -.858, z(a)), (b, -.858, sl(b) - .30), (b, .858, sl(b) - .30), (a + .3, .858, z(a))], WNS, (0, 0, -1))
    for s in (-1, 1):
        y0, y1 = sorted((s * .862, s * .918)); k.prism([(RUN0 - .06, 0), (RUN0 + .30, 0), (1.90, sl(1.90) - .38), (1.90, sl(1.90) + .13), (RUN0 - .06, .12)], -y1, -y0, ARM, "out", tag="stringer")
        k.pipe([(RUN0 - .02, s * .89, sl(RUN0) + .93), (1.88, s * .89, sl(1.88) + .95)], .030, ACC, 5); [k.pipe([(x, s * .89, sl(x)), (x, s * .89, sl(x) + .93)], .026, MET, 5) for x in (RUN0 + .12, 1.84)]
    k.move(0, Matrix.Rotation(math.pi, 4, "Z"))
def opening2(k):
    for g in ((2., 1.), (1.925, .935)):
        q = [(-g[0], -g[1]), (g[0], -g[1]), (g[0], g[1]), (-g[0], g[1])]
        if g[0] < 2: q = q[::-1]; loop(k, q, -.215, .072, MET)
    for a, b in ((((-2, -1), (2, -1)), ((-1.925, -.935), (1.925, -.935))), (((-2, 1), (2, 1)), ((-1.925, .935), (1.925, .935))), (((-2, -1), (-2, 1)), ((-1.925, -.935), (-1.925, .935))), (((2, -1), (2, 1)), ((1.925, -.935), (1.925, .935)))): k.quad([(*a[0], .072), (*a[1], .072), (*b[1], .072), (*b[0], .072)], MET, (0, 0, 1))
    for s in (-1, 1): k.pipe([(-1.97, s * .969, 1.05), (1.97, s * .969, 1.05)], .032, ACC, 5); [k.quad([(-1.95, s * .969 + g * .008, .12), (1.95, s * .969 + g * .008, .12), (1.95, s * .969 + g * .008, .64), (-1.95, s * .969 + g * .008, .64)], ARD, (0, g, 0)) for g in (-1, 1)]
    k.move(0, Matrix.Rotation(math.pi, 4, "Z"))
FAR = {"Wall_2m": lambda k: wall2(k, 2), "Wall_4m": lambda k: wall2(k, 4), "WallWindow_2m": lambda k: window2(k, 2), "WallWindow_4m": lambda k: window2(k, 4), "WallDoor_2m": lambda k: door2(k, 2), "WallDoor_4m": lambda k: door2(k, 4), "Wall_OpenBay_4m": openbay2, "Wall_CornerPillar": pillar2,
       "Building_FloorPlate_2x2": lambda k: box2(k, -1, -1, 1, 1, -.12, .05, FLR, FLR), "Building_FloorPlate_4x4": lambda k: box2(k, -2, -2, 2, 2, -.12, .05, FLR, FLR), "Floor_Slab_2x2": lambda k: box2(k, -1, -1, 1, 1, -.18, .05, FLR, WNS, LIN), "Floor_Slab_4x4": lambda k: box2(k, -2, -2, 2, 2, -.18, .05, FLR, WNS, LIN), "Roof_Deck_2x2": lambda k: box2(k, -1, -1, 1, 1, .02, .30, ROF, WNS, LIN), "Roof_Deck_4x4": lambda k: box2(k, -2, -2, 2, 2, .02, .30, ROF, WNS, LIN),
       "Roof_Edge_2m": lambda k: edge2(k, 2), "Roof_Edge_4m": lambda k: edge2(k, 4), "Roof_Corner": corner2, "Roof_AirUnit": lambda k: box2(k, -.80, -.45, .80, .45, 0, .84, ARM, ARM), "Roof_Hatch": lambda k: box2(k, -.52, -.52, .52, .52, 0, .26, ARD, CON), "Roof_Antenna": antenna2, "Stair_3m5": stair2, "Floor_StairOpening_2x4": opening2}
