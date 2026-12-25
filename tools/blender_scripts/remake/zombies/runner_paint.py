# md remake: Runner surface: micro height and colours. rest = undraped position for cloth, so prints and seams follow the folds.
def armuv(R):
    L = R[:, 0] > 0; out = np.zeros((len(R), 2), F)
    for s, m in (("L", L), ("R", ~L)):
        if not m.any(): continue
        a, b, c = armframe(s); d1 = nrm(b - a); f0 = nrm(np.cross(d1, V(1, 0, 0))); s0 = np.cross(d1, f0); q = R[m]; t = armt(q, s); d2 = nrm(c - b); ctr = np.where((t < np.linalg.norm(b - a))[:, None], a + d1 * t[:, None], b + d2 * (t - np.linalg.norm(b - a))[:, None]); w = q - ctr; out[m] = np.stack([np.arctan2(w @ s0, w @ f0) * .055, t], 1)
    return out
def shirtuv(R):
    q = canon(R); ar = isarm(R); u = np.stack([sang(q) * .135, q[:, 2]], 1).astype(F); u[ar] = armuv(R[ar]); return u, ar
def tri(x): return np.abs(x % 1 - .5) * 2
def strand(P):
    """hair cap: strands that all run to the tie"""
    q = hd(P); w = q - TIE; u = nrm(np.cross(TAX, V(1, 0, 0))); th = np.arctan2(w @ u, w @ V(1, 0, 0)); return .6 * np.sin(th * 150 + 5 * noise(q, 28, 3)) + .4 * np.sin(th * 290 + 6 * noise(q, 40, 6))
def zmicro(P, s, R):
    h = np.zeros(len(P), F)
    def on(k, fn):
        m = s == k
        if m.any(): h[m] = fn(P[m], R[m])
    on(SKIN, lambda p, r: .00012 * noise(p, 900) + .00016 * noise(p, 330, 3) + .00030 * noise(p, 110, 6) - .00022 * (1 - sstep(0, .30, np.abs(noise(p, 150, 11)))) * sstep(-.35, .45, noise(p, 24, 19)) - .00045 * sstep(.62, .85, noise(p, 95, 13)))
    on(FLESH, lambda p, r: .0008 * noise(p * V(1, 1, .3), 260) + .0007 * noise(p, 420, 2)); on(GUM, lambda p, r: .0004 * noise(p, 300)); on(BONE, lambda p, r: .00025 * noise(p, 500) - .0006 * (1 - sstep(0, .05, np.abs(noise(p, 90, 4))))); on(TOOTH, lambda p, r: .00012 * noise(p * V(1, 1, .3), 700)); on(NAIL, lambda p, r: .0002 * noise(p, 500))
    on(HAIR, lambda p, r: .00030 * strand(p))
    def shirt(p, r):                                                                         # thin running mesh: rows of tiny holes, flat seams
        u, ar = shirtuv(r); x, y = u[:, 0], u[:, 1]; q = canon(r); a = np.abs(sang(q)); pf = np.hypot(tri(x / .0052 + .5 * (np.floor(y / .0045) % 2)) - 0, tri(y / .0045) - 0); se = np.abs(a - 1.30) * .13; f = noise(np.stack([x, y * .5, 0 * x], 1), 40, 4); f2 = noise(np.stack([x + y * .5, y * .6, 0 * x], 1), 95, 7); return -.00028 * sstep(.55, .30, pf) + .0012 * f + .0007 * f2 + .0006 * np.exp(-(se / .0030) ** 2) - .0006 * np.exp(-(se / .0009) ** 2)
    on(JACKET, shirt)
    def den(p, r):
        z = r[:, 2]; a = legang(r); u = a * .085; f = noise(np.stack([u, z * .7, r[:, 0] * 0], 1), 42, 5); se = np.abs(a - 1.50) * .085; return .0013 * f + .0006 * noise(p, 120, 9) + .0006 * np.exp(-(se / .004) ** 2) - .0006 * np.exp(-(se / .0010) ** 2) + .00005 * np.sin(u * 2800) * np.sin(z * 2800)
    on(PANTS, den); on(TEE, lambda p, r: .00006 * np.sin((r[:, 2] + legang(r) * .02) * 2600) + .0007 * noise(p * V(1, 1, 3), 50, 3) - .0006 * np.exp(-((np.abs(np.abs(legang(r)) - 1.57) * .06) / .0010) ** 2)); on(SOCK, lambda p, r: .00055 * noise(p, 620) + .0006 * noise(p, 200) + .00025 * np.sin(p[:, 2] * 1700)); on(MOSS, lambda p, r: .0009 * np.abs(noise(p, 38, 5)) + .0006 * np.abs(noise(p, 90, 6)) + .00005 * noise(p, 800)); on(LINING, lambda p, r: .0002 * noise(p, 600))
    on(LEATHER, lambda p, r: .00030 * np.sin((p[:, 1] + p[:, 0] * .5) * 1900) * np.sin(p[:, 2] * 1900) + .0005 * noise(p, 160, 2)); on(METAL, lambda p, r: .00005 * noise(p, 300)); on(SOLE, lambda p, r: .00022 * noise(p, 700) + .0004 * noise(p, 130)); on(CORD, lambda p, r: .0003 * np.sin((p[:, 0] + p[:, 2]) * 2600)); on(PUS, lambda p, r: .0002 * noise(p, 200)); return h
VAR = {
 "": dict(skin=(.330, .305, .285), skin2=(.215, .190, .195), livor=(.150, .070, .115), vein=(.055, .045, .110), limb=(.060, .045, .065), flesh=(.24, .020, .018), blood=(.090, .007, .006), bone=(.56, .48, .33), tooth=(.42, .34, .18), hair=(.040, .020, .011), jacket=(.700, .150, .006), jacket2=(.030, .034, .050), jline=(.62, .60, .54), pants=(.030, .032, .040), pantfade=(.075, .078, .090), tee=(.016, .018, .024), stain=(.15, .085, .035), leather=(.350, .620, .015), foam=(.60, .58, .50), sock=(.52, .50, .45), moss=(.72, .70, .62), ink=(.018, .020, .030), glow=(.05, .85, 1.0), pus=(.09, .42, .50), dirt=(.070, .050, .032), cord=(.045, .050, .055), eye=(.60, .60, .56), grime=1.0),
 "Burnt": dict(skin=(.060, .038, .028), skin2=(.018, .014, .013), livor=(.140, .045, .022), vein=(.014, .010, .010), limb=(.012, .010, .010), flesh=(.26, .040, .012), blood=(.045, .008, .005), bone=(.30, .24, .16), tooth=(.36, .28, .15), hair=(.012, .010, .009), jacket=(.260, .050, .006), jacket2=(.014, .013, .013), jline=(.16, .13, .10), pants=(.014, .013, .013), pantfade=(.040, .036, .032), tee=(.010, .010, .010), stain=(.030, .018, .012), leather=(.110, .140, .012), foam=(.150, .130, .105), sock=(.110, .095, .080), moss=(.34, .26, .16), ink=(.014, .012, .010), glow=(1.0, .26, .025), pus=(.60, .16, .02), dirt=(.016, .013, .012), cord=(.020, .018, .016), eye=(.42, .36, .28), grime=.9, ember=1),
 "Frostbitten": dict(skin=(.360, .450, .530), skin2=(.225, .310, .420), livor=(.120, .110, .260), vein=(.050, .080, .240), limb=(.030, .035, .075), flesh=(.17, .025, .045), blood=(.060, .010, .020), bone=(.56, .58, .56), tooth=(.42, .42, .34), hair=(.100, .105, .110), jacket=(.420, .120, .035), jacket2=(.050, .065, .090), jline=(.60, .64, .68), pants=(.055, .068, .090), pantfade=(.15, .18, .22), tee=(.030, .040, .060), stain=(.10, .11, .13), leather=(.260, .430, .120), foam=(.62, .66, .70), sock=(.50, .54, .58), moss=(.66, .72, .78), ink=(.040, .055, .090), glow=(.38, .80, 1.0), pus=(.28, .60, .85), dirt=(.080, .095, .115), cord=(.080, .095, .115), eye=(.68, .76, .82), grime=.6, frost=1)}
ROUGHV = {SKIN: .42, FLESH: .70, BONE: .34, TOOTH: .55, GUM: .72, EYE: .88, IRIS: .88, HAIR: .46, NAIL: .50, TEE: .34, JACKET: .24, PANTS: .28, LEATHER: .26, METAL: .88, SOLE: .30, SOCK: .10, MOSS: .22, PUS: .84, LINING: .38, CORD: .26}
def prep(S, P, R, cv, ao):
    """everything the three looks share: noises and distance masks"""
    M = dict(n1=fbm(P, 22, 3, 1), n2=fbm(P, 90, 2, 5), n3=fbm(P, 5, 2, 8), n4=fbm(P, 11, 3, 14)); q = canon(R); hq_ = hd(P); drip = lambda f, sh: np.minimum.reduce([f(P + V(0, 0, k * sh)) + .006 * k for k in range(4)])
    w = np.full(len(P), 1., F); near = (P[:, 2] > 1.02) & (P[:, 2] < 1.40) & (np.abs(P[:, 0]) < .26); w[near] = wound1(R[near], q[near]); wd = w + 0; k = near & (P[:, 2] < 1.30)
    for i in (1, 2, 3): wd[k] = np.minimum(wd[k], wound1(R[k] + V(0, 0, .035 * i), canon(R[k] + V(0, 0, .035 * i))) + .010 * i + .012 * np.abs(noise(P[k] * V(1, 1, .08), 55, 3)))
    a = np.full(len(P), 1., F); k = (P[:, 0] < -.18) & (P[:, 2] > .80) & (P[:, 2] < 1.3); a[k] = ewound(P[k])
    for i in (1, 2, 3, 4): a[k] = np.minimum(a[k], ewound(P[k] - nrm(JNT["RWri"] - JNT["RElb"]) * .034 * i) + .006 * i + .010 * np.abs(noise(P[k] * V(1, 1, .08), 70, 3)))
    k = (P[:, 0] > .02) & (P[:, 2] < .48) & (np.abs(P[:, 0]) < .2); a[k] = np.minimum(a[k], lwound(P[k]))
    for i in (1, 2, 3): a[k] = np.minimum(a[k], lwound(P[k] + V(0, -.008, .034) * i) + .007 * i + .010 * np.abs(noise(P[k] * V(1, 1, .08), 70, 3)))
    k = (P[:, 2] > 1.0) & (np.abs(P[:, 0]) < .2) & (q[:, 1] > 0); a[k] = np.minimum(a[k], swound(R[k], q[k])); a[k] = np.minimum(a[k], swound(R[k] + V(0, 0, .04), canon(R[k] + V(0, 0, .04))) + .010 + .010 * np.abs(noise(P[k] * V(1, 1, .08), 70, 3)))
    t = np.full(len(P), 1., F); k = np.linalg.norm(P - HO, axis=1) < .26; t[k] = np.minimum(np.minimum(tear(hq_[k]), scalpwound(hq_[k]) + .001), np.where(hq_[k][:, 2] < -.045, np.maximum(np.abs(hq_[k][:, 0]) - .024 - .006 * noise(P[k] * V(1, 1, .2), 60), np.maximum(hq_[k][:, 1] + .045, -.18 - hq_[k][:, 2])) + .004, 1.)); t[k] = np.minimum(t[k], np.linalg.norm((hq_[k] - V(0, -.100, -.026)) * V(1, .5, .7), axis=1) - .019)
    ch = np.maximum(np.maximum(np.abs(sang(q)) - .46 - .22 * noise(R * V(1, 1, .15), 26, 6), 1.20 + .10 * M["n4"] - q[:, 2]), 0) * .1 + (q[:, 1] > 0) * 1.0 + sstep(1.425, 1.450, q[:, 2]) * 1.0           # what ran down from the mouth over the chest
    bd = np.minimum(np.minimum(wd, a), np.minimum(t, ch + .003)); M["blood"] = sstep(.016, -.002, bd + .010 * M["n1"] + .004 * M["n2"]); M["raw"] = sstep(.024, .002, np.minimum(np.minimum(w, a), t)); M["w"] = w
    M["dirt"] = np.clip(.60 * sstep(.75, .30, ao) + .9 * sstep(.42, .02, P[:, 2] + .12 * M["n3"] + .05 * M["n1"]) + .45 * sstep(.15, .55, M["n4"]), 0, 1); M["vein"] = np.clip((1 - sstep(.0, .085, np.abs(noise(P * V(1, 1, .6) + .02 * M["n1"][:, None], 26, 17)))) * sstep(-.15, .35, noise(P, 7, 5)) + .7 * (1 - sstep(.0, .07, np.abs(noise(P + .012 * M["n1"][:, None], 58, 23)))) * sstep(.0, .4, noise(P, 9, 6)), 0, 1)
    ext = np.minimum.reduce([np.linalg.norm(P - (HF[s][0] + HF[s][1] * .16), axis=1) for s in "LR"]); M["ext"] = np.clip(sstep(.20, .06, ext) + .9 * sstep(.22, .02, P[:, 2]), 0, 1); j = S == HAIR; M["cap"] = 0 * sstep(-.02, .03, np.where((hq_[:, 2] > -.045) & (hq_[:, 1] > -.030), np.maximum(.0, hq_[:, 1] + .030) * 1.0 + .020 * M["n2"] - .30 * np.maximum(hq_[:, 2] - .085, 0), -1.)) * (np.linalg.norm(P - HO, axis=1) < .2) * sstep(-.01, .01, hq_[:, 2] + .040 - .3 * np.maximum(.03 - hq_[:, 1], 0)); M["cv"], M["ao"], M["q"], M["hq"] = cv, ao, q, hq_; return M
def colour(S, P, R, M, vn):
    v = VAR[vn]; C = lambda k: np.array(v[k], F); n1, n2, n3, n4 = M["n1"], M["n2"], M["n3"], M["n4"]; c = np.zeros((len(P), 3), F); e = np.zeros((len(P), 3), F)
    def mix(a, b, t): return a + (b - a) * np.clip(t, 0, 1)[:, None]
    def put(k, fn):
        m = S == k
        if m.any(): c[m] = fn(m)
    def skin(m):
        x = mix(np.tile(C("skin"), (m.sum(), 1)), C("skin2"), sstep(-.25, .45, n4[m] + .4 * n1[m])); x = mix(x, C("livor"), .75 * sstep(.12, .50, fbm(P[m], 8, 3, 33)) + .0); x = mix(x, C("livor"), .80 * M["raw"][m]); x = mix(x, C("vein"), .55 * M["vein"][m]); x = mix(x, C("limb"), .80 * M["ext"][m]); h = M["hq"][m]; eyes_ = np.exp(-(np.linalg.norm((ab(h) - EYC - V(0, -.006, -.002)) * V(1, .8, 1.15), axis=1) / .024) ** 4); x = mix(x, C("livor") * .55, .85 * eyes_); x = mix(x, C("hair") * 1.5, .80 * M["cap"][m]); x = x * (1 + .55 * np.clip(M["cv"][m], -.5, .5)[:, None]); return x * (1 + .10 * n2[m] + .07 * noise(P[m], 420, 2))[:, None]
    put(SKIN, skin); put(FLESH, lambda m: mix(np.tile(C("flesh"), (m.sum(), 1)), C("blood") * .8, sstep(-.3, .5, n1[m] + n2[m]) * .8 + .5 * (1 - M["ao"][m])) * (1 + .8 * np.clip(M["cv"][m], -.5, .6))[:, None]); put(BONE, lambda m: mix(np.tile(C("bone"), (m.sum(), 1)), C("blood") * 1.6, .25 + .45 * sstep(0, .5, n1[m]) + .5 * (1 - M["ao"][m]))); put(GUM, lambda m: C("flesh") * .75 + (.05, .012, .015) + .02 * n1[m][:, None])
    put(TOOTH, lambda m: mix(np.tile(C("tooth"), (m.sum(), 1)), C("blood") + (.03, .015, 0), .20 + .6 * sstep(.0, .6, n2[m]) * .8 + .6 * (1 - M["ao"][m]))); put(NAIL, lambda m: mix(np.tile(C("limb") * .6 + (.20, .15, .06), (m.sum(), 1)), C("dirt") * .35, .30 + .9 * sstep(-.1, .5, n2[m]))); put(HAIR, lambda m: C("hair") * np.where(np.abs(R[m] - P[m]).sum(1) < 1e-3, 1 + .40 * strand(P[m]) + .25 * n2[m] + .5 * np.clip(M["cv"][m], -.6, .8), 1 + .45 * np.sin(R[m][:, 2] * 2.4) + .55 * n2[m] + .4 * np.sin(R[m][:, 0] * 5200))[:, None] + .004)
    def shirt(m):
        r = R[m]; q = canon(r); a, s = sang(q), q[:, 2]; j1, j2, jl = C("jacket"), C("jacket2"), C("jline"); aa = np.abs(a); x = np.tile(j1, (len(a), 1)); x = mix(x, j2, (aa > 1.30) * (aa < 1.86) * 1.0); x = mix(x, jl, ((np.abs(aa - 1.265) < .035) | (np.abs(aa - 1.895) < .035)) * 1.0); d = s - 1.000 - .16 * np.clip(aa, 0, 1.3); x = mix(x, j1 * .55, (d < 0) * (aa < 1.23) * .75); x = mix(x, jl, (np.abs(d - .006) < .004) * (aa < 1.23) * .9)
        x = mix(x, j2, (np.abs(q[:, 0]) > .010) * (s > 1.452) * 1.0); sw = sstep(-.2, .5, n4[m] + .4 * n1[m]); x = x * (1 - .22 * sw)[:, None]; return mix(x, x * .72 + .035, .5 * sstep(.05, .5, M["cv"][m] + .5 * n1[m])) * (1 + .10 * n3[m] + .08 * n2[m])[:, None]
    put(JACKET, shirt)
    def shorts(m): a, z = legang(R[m]), R[m][:, 2]; x = mix(np.tile(C("pants"), (m.sum(), 1)), C("pantfade"), .8 * sstep(.05, .6, M["cv"][m] + .4 * n1[m])); pi = np.abs(np.abs(a - 1.50) * .085 - .034 * np.sqrt(np.clip((.915 - z) / .11, 0, 1)) - .006) < .0035; x = mix(x, C("jacket") * .85, (pi & (z < .925)) * 1.0); return x * (1 + .14 * n2[m])[:, None]
    put(PANTS, shorts)
    def tights(m): a, z = legang(R[m]), R[m][:, 2]; x = np.tile(C("tee"), (m.sum(), 1)); x = mix(x, C("leather") * .8, (np.abs(a - 1.50) < .10) * 1.0); x = mix(x, C("jline") * .8, ((np.abs(a - .55) < .34) & (tri((z + .05 * np.abs(a - .55)) / .017) > .62) & (z > .600) & (z < .640) & (R[m][:, 0] > 0)) * 1.0); x = mix(x, x + .035, sstep(.1, .5, n1[m] + .3 * n2[m])); return x
    put(TEE, tights)
    def shoe(m):
        x = np.tile(C("leather"), (m.sum(), 1)); p = P[m]
        for sd, k in (("L", p[:, 0] > 0), ("R", p[:, 0] <= 0)):
            q = ft(p, sd); d = np.maximum(np.abs(q[:, 1] + .028 + .42 * (q[:, 2] - .05)) - .0085, .0); d2 = np.abs(q[:, 1] + .056 + .42 * (q[:, 2] - .05)) - .0045; dk = (d <= 0) | (d2 < 0) | (q[:, 1] > .030 - .25 * (q[:, 2] - .04)) | (collar_(q) > -.0105) | (np.abs(q[:, 0]) < .0195) & (q[:, 1] > -.088) & (q[:, 2] > .055); x[k & dk] = C("jacket2") * 1.1
        return x * (1 + .12 * n2[m])[:, None]
    put(LEATHER, shoe)
    def foam(m):
        x = np.tile(C("foam"), (m.sum(), 1)); p = P[m]
        for sd, k in (("L", p[:, 0] > 0), ("R", p[:, 0] <= 0)): q = ft(p, sd); h = q[:, 2] - sbot(q); x[k & (h < .0062)] = C("cord") * .6; l_ = k & (np.abs(q[:, 2] - .0215 - .055 * (q[:, 1] + .02)) < .0035) & (np.abs(q[:, 1] + .015) < .062); x[l_] = C("jacket")
        return mix(x, C("dirt"), .30 + .35 * sstep(-.2, .5, n1[m]))
    put(SOLE, foam)
    def bib(m):
        u, v = bibuv(R[m]); x = np.tile(C("moss"), (m.sum(), 1)); ink = v > .050; x[ink] = C("jacket2"); wt = ink & (np.abs(v - .0645) < .0045) & (np.sin(u * 420) + np.sin(u * 167 + 1) > .1) & (np.abs(u) < .085); x[wt] = C("moss") * .9; ln = (v < -.0635) & (v > -.0685) & (np.sin(u * 610) + np.sin(u * 233) > -.3) & (np.abs(u) < .070); k = ln.copy(); G = {"4": ((.66, 0), (.66, 1), (0, .32), (.95, .32)), "7": ((0, 1), (.9, 1), (.34, 0)), "3": ((.02, 1), (.86, 1), (.40, .60), (.80, .46), (.86, .20), (.52, 0), (.0, .08))}
        for i, ch in enumerate("473"): k |= line([np.array((-.074 + i * .057 + a * .039, -.050 + b * .086)) for a, b in G[ch]], u, v) < .0066
        x[k & (noise(P[m], 160, 3) > -.62)] = C("ink"); pin = np.minimum.reduce([np.hypot((u - a) * .35, v - b) for a, b in ((-.096, .070), (.096, .070), (-.096, -.068))]) < .0022; x[pin] = (.30, .30, .30); return mix(x, C("stain"), .38 * sstep(.05, .55, n4[m] + .5 * n1[m]))
    put(MOSS, bib); put(SOCK, lambda m: mix(mix(np.tile(C("sock"), (m.sum(), 1)), C("jacket"), ((np.linalg.norm(P[m] - HO, axis=1) < .2) & (np.abs(M["hq"][m][:, 2] - .0600 + .10 * (M["hq"][m][:, 1] + .03)) < .0042)) * 1.0), C("stain"), .75 * sstep(-.1, .5, n1[m] + n4[m])))
    put(CORD, lambda m: np.where(((P[m][:, 2] < .2))[:, None], C("foam") * .8, C("cord")) * (1 + .3 * n2[m])[:, None]); put(LINING, lambda m: C("jacket2") * .8 * (1 + .3 * n2[m])[:, None])
    def met(m): t, s_, *_ = armat(P[m]); o_ = np.array((.150, .008)); dr = [(.0, .9), (.8, 1.5), (1.7, .8), (2.4, 1.2), (3.3, .9), (4.1, 1.4), (5.0, .8), (5.7, 1.2)]; ck = np.maximum.reduce([1 - sstep(.0003, .0010, line([o_, o_ + .022 * np.array((math.cos(a), math.sin(a))), o_ + .06 * l * np.array((math.cos(a + .25), math.sin(a + .25)))], t, s_)) for a, l in dr] + [1 - sstep(.0003, .0009, np.abs(np.hypot(t - o_[0], s_ - o_[1]) - r_ - .002 * np.sin(5 * np.arctan2(s_ - o_[1], t - o_[0])))) for r_ in (.010, .023)]); return mix(np.tile(np.array((.010, .013, .018), F), (m.sum(), 1)), np.array((.30, .33, .36), F), .8 * ck)
    put(METAL, met); put(PUS, lambda m: mix(np.tile(C("pus"), (m.sum(), 1)), C("flesh") * .6, .6 * sstep(.05, .5, n1[m] + n2[m])))
    def eye(m):
        h = ab(M["hq"][m]) - EYC; r = np.linalg.norm((h - V(-.001, -.0115, -.0008))[:, [0, 2]], axis=1); x = mix(np.tile(C("eye"), (m.sum(), 1)), np.array((.35, .03, .02), F), .6 * sstep(.1, .5, n2[m]) + .5 * sstep(.006, .012, r)); x = mix(x, C("glow") * .5 + .15, sstep(.0062, .0054, r)); x = mix(x, C("glow") * .15, np.exp(-((r - .0056) / .0008) ** 2)); return mix(x, np.array((.55, .55, .48), F), sstep(.0026, .0018, r))
    put(EYE, eye); m = S == EYE
    if m.any(): h = ab(M["hq"][m]) - EYC; r = np.linalg.norm((h - V(-.001, -.0115, -.0008))[:, [0, 2]], axis=1); e[m] = C("glow") * (.55 * sstep(.0060, .0040, r) + .02)[:, None] * (h[:, 1] < 0)[:, None]
    m = S == PUS; e[m] = C("glow") * (.030 + .22 * sstep(-.3, .45, n1[m] - n2[m]) * np.clip(M["ao"][m] * 1.2, 0, 1))[:, None]
    fab = np.isin(S, (JACKET, TEE, PANTS, SOCK, LEATHER, CORD, METAL, HAIR, MOSS, SOLE, LINING)); st = sstep(.02, .42, fbm(P, 6.5, 3, 51) + .25 * n1) * np.isin(S, (JACKET, PANTS, TEE, SOCK)); c = mix(c, C("dirt") * .55 + c * .30, .55 * st); bl = M["blood"] * np.where(fab, .88, np.where(S == SKIN, .82, 0)); c = mix(c, C("blood") * (1.0 + .5 * n2[:, None]), bl)
    g = M["dirt"] * v["grime"] * np.where(np.isin(S, (EYE, PUS, FLESH, GUM, TOOTH)), .1, np.where(np.isin(S, (LEATHER, SOLE)), .38, np.where(np.isin(S, (JACKET, MOSS)), .45, .62))); c = mix(c, C("dirt") * (1 + .5 * n1[:, None]), g)
    if v.get("ember"):                                                                      # charred: ash on the high spots, cracks that still glow
        sk = np.isin(S, (SKIN, FLESH)); cr = (1 - sstep(0, .055, np.abs(noise(P + .010 * n1[:, None], 30, 41)))) * sstep(-.10, .30, noise(P, 8, 42)); cr = np.maximum(cr, .8 * (1 - sstep(0, .05, np.abs(noise(P + .006 * n2[:, None], 62, 43)))) * sstep(.10, .45, noise(P, 10, 44))) * sk; c = mix(c, np.array((.150, .135, .125), F), .45 * sstep(.15, .6, n4 + .6 * n2) * (S != EYE)); c = mix(c, np.array((.45, .10, .012), F), .85 * cr); e = e + np.array((1.0, .20, .015), F) * (.42 * cr * (.55 + .45 * noise(P, 22, 45)))[:, None]
        hole = sstep(.10, .45, noise(P, 13, 46) + .4 * n1) * np.isin(S, (JACKET, PANTS, TEE, SOCK, MOSS, LEATHER, SOLE)); c = mix(c, np.array((.012, .010, .009), F), .85 * hole)
    if v.get("frost"):                                                                      # rime on brows, shoulders, folds and hems; blackened tips come from "limb"
        RM = np.array(((.36, .48, -.80), (-.80, .60, 0), (.48, .64, .60)), F); w3 = np.stack([noise(P, 24, 63), noise(P, 24, 64), noise(P, 24, 65)], 1); q1 = P @ RM + .022 * w3; q2 = P @ RM.T + .012 * w3[:, [1, 2, 0]]; k = sstep(-.05, .55, .6 * noise(q1, 13, 61) + .4 * noise(q2, 31, 62) + .25 * noise(q1, 83, 66) + .18 * noise(q2, 210, 67) + .5 * np.clip(M["cv"], -.5, .5) + .12) * np.where(np.isin(S, (EYE, PUS, FLESH, GUM, METAL)), 0, np.where(S == HAIR, .8, .55)); c = mix(c, np.array((.70, .78, .86), F), k)
    c = c * (.50 + .50 * M["ao"])[:, None]; return np.clip(c, 0, 1), np.clip(e, 0, 1)
