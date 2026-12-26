# md remake: Tank surface: micro height and colours. R = undraped position for cloth, so bands, seams and stains follow the folds.
def armuv(R):
    L = R[:, 0] > 0; out = np.zeros((len(R), 2), F)
    for s, m in (("L", L), ("R", ~L)):
        if not m.any(): continue
        a, b, c = armframe(s); d1 = nrm(b - a); f0 = armfront(s); s0 = np.cross(d1, f0); q = R[m]; t = armt(q, s); d2 = nrm(c - b); L1 = np.linalg.norm(b - a); ctr = np.where((t < L1)[:, None], a + d1 * t[:, None], b + d2 * (t - L1)[:, None]); w = q - ctr; out[m] = np.stack([np.arctan2(w @ s0, w @ f0) * .12, t], 1)
    return out
def shirtuv(R): q = canon(R); ar = isarm(R); u = np.stack([sang(q) * .24, q[:, 2]], 1).astype(F); u[ar] = armuv(R[ar]); return u, ar
def tri(x): return np.abs(x % 1 - .5) * 2
def bandc(R):
    """distance to the middle of the nearest reflective band of the coat"""
    u, ar = shirtuv(R); v = u[:, 1]; return np.where(ar, np.minimum(np.abs(v - .335), np.abs(v - .590)), np.minimum(np.abs(v - 1.090), np.abs(v - 1.570)))
def bandp(R): return np.abs(R[:, 2] - .345)
def seamc(R):
    u, ar = shirtuv(R); q = canon(R); return np.where(ar, np.abs(np.abs(u[:, 0]) - .19), np.minimum(np.abs(np.abs(sang(q)) - 1.62) * .24, np.abs(q[:, 2] - np.where(q[:, 1] > 0, 1.735, 1.700) - .10 * np.abs(q[:, 0]))))
def armhole(R): return np.where(R[:, 2] > 1.50, np.abs(arms(R) - trunk0(canon(R)) + .012) * .62, 9.)          # where the sleeve is sewn in
def sfold(R): z = R[:, 2]; n = noise(R * V(7, 25, 25), 1., 81) + .45 * noise(R * V(15, 52, 52), 1., 82); k = sstep(1.48, 1.62, z) * sstep(.12, .20, np.abs(R[:, 0])); return (1 - sstep(0, .42, np.abs(n))) * k          # creases that run from the neck over the shoulders into the sleeves
def weave(x, y): return .00006 * np.sin(x * 1700) * np.sin(y * 1700)
def tape(d): return .0016 * sstep(.0415, .0390, d) + .0005 * np.exp(-((d - .0365) / .0010) ** 2) * -1 - .0006 * np.exp(-((d - .0175) / .0011) ** 2)
def stitch(d, along): return .0009 * np.exp(-(d / .0050) ** 2) - .0009 * np.exp(-(d / .0011) ** 2) + .0005 * np.exp(-((d - .0055) / .0008) ** 2) * (np.sin(along * 900) > 0)
def zmicro(P, s, R):
    h = np.zeros(len(P), F)
    def on(k, fn):
        m = s == k
        if m.any(): h[m] = fn(P[m], R[m])
    def skin(p, r):
        x = .00018 * noise(p, 700) + .00026 * noise(p, 260, 3) + .00050 * noise(p, 85, 6) - .00036 * (1 - sstep(0, .30, np.abs(noise(p, 110, 11)))) * sstep(-.35, .45, noise(p, 18, 19)); vn = np.abs(noise(p * V(1, 1, .6), 17, 17)); return x + .0018 * np.exp(-(vn / .05) ** 2) * sstep(.0, .35, noise(p, 5, 5))          # swollen veins
    on(SKIN, skin); on(FLESH, lambda p, r: .0011 * noise(p * V(1, 1, .4), 200) + .0009 * noise(p, 320, 2)); on(GUM, lambda p, r: .0004 * noise(p, 300)); on(BONE, lambda p, r: .0003 * noise(p, 400) - .0008 * (1 - sstep(0, .05, np.abs(noise(p, 80, 4))))); on(TOOTH, lambda p, r: .00015 * noise(p * V(1, 1, .3), 600)); on(NAIL, lambda p, r: .0003 * noise(p, 420))
    def coat(p, r): u, ar = shirtuv(r); x, y = u.T; f = noise(np.stack([x, y * .6, 0 * x], 1), 26, 4); f2 = noise(np.stack([x + y * .4, y, 0 * x], 1), 62, 7); return weave(x, y) + .0021 * f + .0012 * f2 + tape(bandc(r)) + stitch(seamc(r), x + y) + stitch(armhole(r), x + y) - .0036 * sfold(r)
    on(JACKET, coat)
    def trou(p, r):
        z = r[:, 2]; a = legang(r); u = a * .13; f = noise(np.stack([u, z * .7, r[:, 0]], 1), 28, 5); se = np.abs(np.abs(a) - 1.57) * .13; kp = np.maximum(np.abs(u) - .075, np.abs(z - .700) - .095); return weave(u, z) + .0022 * f + .0010 * noise(p, 80, 9) + tape(bandp(r)) + stitch(se, z) + .0014 * sstep(.002, -.002, kp) + stitch(np.abs(kp + .008), u + z)
    on(PANTS, trou); on(TEE, lambda p, r: .00030 * np.sin(wrapc(p)[0] * 1500 + 40 * np.sin(wrapc(p)[1])) + .0006 * noise(p, 150)); on(SOCK, lambda p, r: .00010 * noise(p, 260) - .0008 * sstep(.45, .60, noise(p, 60, 13))); on(MOSS, lambda p, r: .00012 * noise(p, 420) - .0010 * sstep(.42, .58, noise(p, 70, 13)) + .0004 * noise(p, 24, 3) * 0); on(LINING, lambda p, r: .0002 * noise(p, 600))
    on(LEATHER, lambda p, r: .0004 * noise(p, 420) - .0006 * (1 - sstep(0, .18, np.abs(noise(p, 120, 2)))) + .0005 * noise(p, 70, 5)); on(METAL, lambda p, r: .00012 * noise(p, 320) - .0004 * sstep(.4, .6, noise(p, 110, 4))); on(SOLE, lambda p, r: .00016 * noise(p, 600) + .0005 * noise(p, 90)); on(CORD, lambda p, r: .00016 * np.sin((p[:, 0] + p[:, 2] + p[:, 1]) * 780) + .0002 * noise(p, 500)); on(PUS, lambda p, r: .0005 * noise(p, 110)); return h
VAR = {
 "": dict(skin=(.400, .315, .265), skin2=(.255, .185, .170), livor=(.200, .070, .075), vein=(.090, .050, .090), limb=(.085, .050, .045), flesh=(.27, .022, .018), blood=(.095, .007, .006), bone=(.58, .49, .34), tooth=(.45, .36, .19), jacket=(.430, .270, .085), lime=(.560, .780, .020), silver=(.560, .585, .570), pants=(.385, .240, .078), helmet=(.480, .018, .010), leather=(.200, .105, .042), hose=(.560, .500, .360), stripe=(.420, .030, .020), web=(.028, .029, .033), rubber=(.024, .024, .026), trim=(.620, .420, .020), cyl=(.720, .430, .018), metal=(.42, .42, .43), brass=(.620, .380, .110), glow=(1.0, .13, .030), pus=(.62, .085, .030), dirt=(.070, .050, .034), soot=(.018, .016, .015), eye=(.62, .56, .48), grime=.85, scorch=.75),
 "Irradiated": dict(skin=(.360, .400, .190), skin2=(.225, .270, .110), livor=(.230, .160, .050), vein=(.060, .110, .020), limb=(.110, .110, .030), flesh=(.25, .055, .018), blood=(.085, .016, .006), bone=(.60, .56, .36), tooth=(.46, .40, .18), jacket=(.560, .555, .480), lime=(.900, .330, .010), silver=(.560, .585, .570), pants=(.480, .475, .410), helmet=(.700, .440, .012), leather=(.090, .085, .075), hose=(.250, .290, .180), stripe=(.700, .440, .012), web=(.050, .046, .036), rubber=(.030, .034, .026), trim=(.700, .300, .010), cyl=(.100, .110, .100), metal=(.40, .41, .38), brass=(.520, .400, .140), glow=(.32, 1.0, .035), pus=(.26, .62, .050), dirt=(.090, .085, .042), soot=(.030, .032, .022), eye=(.66, .70, .46), grime=.75, scorch=.35),
 "Rotten": dict(skin=(.190, .190, .130), skin2=(.100, .105, .070), livor=(.120, .070, .060), vein=(.028, .030, .024), limb=(.040, .036, .026), flesh=(.150, .026, .016), blood=(.050, .009, .006), bone=(.44, .40, .26), tooth=(.34, .28, .14), jacket=(.105, .110, .100), lime=(.660, .640, .100), silver=(.500, .500, .440), pants=(.085, .088, .080), helmet=(.045, .120, .200), leather=(.100, .066, .036), hose=(.270, .220, .130), stripe=(.045, .120, .200), web=(.030, .032, .024), rubber=(.022, .024, .018), trim=(.300, .270, .080), cyl=(.180, .050, .026), metal=(.28, .22, .17), brass=(.200, .300, .200), glow=(1.0, .62, .14), pus=(.60, .42, .10), dirt=(.050, .044, .024), soot=(.016, .017, .011), eye=(.56, .55, .40), grime=1.1, scorch=.45, moss=1, band=.055)}
ROUGHV = {SKIN: .40, FLESH: .70, BONE: .36, TOOTH: .55, GUM: .72, EYE: .90, IRIS: .88, HAIR: .90, NAIL: .48, TEE: .22, JACKET: .20, PANTS: .20, LEATHER: .36, METAL: .58, SOLE: .50, SOCK: .62, MOSS: .74, PUS: .86, LINING: .42, CORD: .30}
def prep(S, P, R, cv, ao):
    M = dict(n1=fbm(P, 15, 3, 1), n2=fbm(P, 62, 2, 5), n3=fbm(P, 3.6, 2, 8), n4=fbm(P, 7.5, 3, 14)); q = canon(R); hq_ = hd(P); wob = .014 * np.abs(noise(P * V(1, 1, .08), 40, 3)); w = np.full(len(P), 1., F)
    def drip(f, k, st, n):
        """distance to a wound, and to what ran down from it"""
        if not k.any(): return
        x = f(R[k])
        w[k] = np.minimum(w[k], x); y = x + 0
        for i in range(1, n): y = np.minimum(y, f(R[k] + V(0, 0, st * i)) + .008 * i + wob[k])
        dr[k] = np.minimum(dr[k], y)
    dr = np.full(len(P), 1., F); k = (P[:, 0] < -.20) & (P[:, 2] > 1.25) & (P[:, 2] < 1.95); drip(swound, k, .045, 6); k = (np.abs(P[:, 0]) < .40) & (P[:, 2] > 1.40) & (q[:, 1] > 0); drip(lambda p: hwound(p, canon(p)), k, .045, 5); k = (P[:, 2] > 1.10) & (P[:, 2] < 1.62) & (q[:, 1] < 0) & (np.abs(P[:, 0]) < .35); drip(lambda p: bwound(p, canon(p)), k, .040, 3); k = np.linalg.norm(P - HF["R"][0] - HF["R"][1] * .13, axis=1) < .24; drip(kwound, k, .020, 3)
    t = np.full(len(P), 1., F); k = np.linalg.norm(P - HO, axis=1) < .30; h = hq_[k]; t[k] = np.minimum(np.minimum(tear(h), scalpwound(h) + .001), np.where(h[:, 2] < -.050, np.maximum(np.abs(h[:, 0]) - .026 - .007 * noise(P[k] * V(1, 1, .2), 50), h[:, 1] + .045) + .004, 1.)) * HK; M["burn"] = np.zeros(len(P), F); M["burn"][k] = sstep(.012, -.012, burn(h)); w = np.minimum(w, t)
    ch = np.maximum(np.maximum(np.abs(sang(q)) - .30 - .26 * noise(R * V(1, 1, .15), 18, 6), 1.52 + .16 * M["n4"] - q[:, 2]), 0) * .1 + (q[:, 1] > 0) * 1.0 + sstep(1.89, 1.93, q[:, 2])          # what ran from the mouth over the chest
    M["blood"] = sstep(.022, -.003, np.minimum(np.minimum(dr, t), ch + .004) + .014 * M["n1"] + .006 * M["n2"]); M["raw"] = sstep(.036, .002, w); M["w"] = w; M["burn"] = np.maximum(M["burn"], np.where((q[:, 1] < 0) & (P[:, 2] > 1.1), sstep(.075, .0, bwound(R, q) + .02 * M["n1"]), 0) * .8)
    M["dirt"] = np.clip(.55 * sstep(.75, .30, ao) + .9 * sstep(.55, .03, P[:, 2] + .15 * M["n3"] + .06 * M["n1"]) + .40 * sstep(.15, .55, M["n4"]), 0, 1); M["vein"] = np.clip((1 - sstep(.0, .085, np.abs(noise(P * V(1, 1, .6), 17, 17)))) * sstep(-.05, .35, noise(P, 5, 5)) + .6 * (1 - sstep(.0, .07, np.abs(noise(P + .012 * M["n1"][:, None], 42, 23)))) * sstep(.0, .4, noise(P, 6, 6)), 0, 1)
    ext = np.minimum.reduce([np.linalg.norm(P - (HF[s][0] + HF[s][1] * .27), axis=1) for s in "LR"]); M["ext"] = np.clip(sstep(.28, .08, ext), 0, 1); M["wear"] = sstep(.10, .45, cv + .55 * M["n2"]); M["scorch"] = sstep(.05, .50, noise(P, 4.2, 71) + .5 * M["n1"] + .25 * M["n2"]) ; M["cv"], M["ao"], M["q"], M["hq"] = cv, ao, q, hq_; return M
def digits(txt, u, v, w, h, st, r):
    G = {"2": ((0, .82), (.45, 1), (.9, .78), (.0, 0), (.95, 0)), "7": ((0, 1), (.9, 1), (.34, 0))}; k = np.zeros(len(u), bool)
    for i, ch in enumerate(txt): k |= line([np.array((-st * (len(txt) - 1) / 2 - w / 2 + i * st + a * w, -h / 2 + b * h)) for a, b in G[ch]], u, v) < r
    return k
def colour(S, P, R, M, vn):
    v = VAR[vn]; C = lambda k: np.array(v[k], F); n1, n2, n3, n4 = M["n1"], M["n2"], M["n3"], M["n4"]; c = np.zeros((len(P), 3), F); e = np.zeros((len(P), 3), F)
    def mix(a, b, t): return a + (b - a) * np.clip(t, 0, 1)[:, None]
    def flat(k, m): return np.tile(C(k), (m.sum(), 1))
    def put(k, fn):
        m = S == k
        if m.any(): c[m] = fn(m)
    def skin(m):
        x = mix(flat("skin", m), C("skin2"), sstep(-.25, .45, n4[m] + .4 * n1[m])); x = mix(x, C("livor"), .65 * sstep(.12, .50, fbm(P[m], 5.5, 3, 33))); x = mix(x, C("livor"), .80 * M["raw"][m]); x = mix(x, C("flesh") * .75 + C("skin2") * .35, .80 * M["burn"][m] * (.65 + .5 * n2[m])); x = mix(x, C("vein"), .60 * M["vein"][m]); x = mix(x, C("limb"), .75 * M["ext"][m]); h = M["hq"][m]; x = mix(x, C("livor") * .45, .85 * np.exp(-(np.linalg.norm((ab(h) - EYC - V(0, -.006, -.001)) * V(1, .8, 1.25), axis=1) / .024) ** 4)); return x * ((1 + .55 * np.clip(M["cv"][m], -.5, .5)) * (1 + .10 * n2[m] + .07 * noise(P[m], 420, 2)))[:, None]
    put(SKIN, skin); put(FLESH, lambda m: mix(flat("flesh", m), C("blood") * .8, sstep(-.3, .5, n1[m] + n2[m]) * .8 + .5 * (1 - M["ao"][m])) * (1 + .8 * np.clip(M["cv"][m], -.5, .6))[:, None]); put(BONE, lambda m: mix(flat("bone", m), C("blood") * 1.6, .20 + .45 * sstep(0, .5, n1[m]) + .5 * (1 - M["ao"][m]))); put(GUM, lambda m: C("flesh") * .75 + (.05, .012, .015) + .02 * n1[m][:, None])
    put(TOOTH, lambda m: mix(flat("tooth", m), C("blood") + (.03, .015, 0), .18 + .5 * sstep(.0, .6, n2[m]) + .6 * (1 - M["ao"][m]))); put(NAIL, lambda m: mix(np.tile(C("limb") * .6 + (.16, .11, .05), (m.sum(), 1)), C("dirt") * .35, .30 + .9 * sstep(-.1, .5, n2[m])))
    def cloth(m, base, bd):
        x = flat(base, m); x = x * (1 - .24 * sstep(-.2, .5, n4[m] + .4 * n1[m]))[:, None]; x = mix(x, x * .80 + .06, .55 * sstep(.05, .5, M["cv"][m] + .5 * n1[m])); x = mix(x, C("soot"), v["scorch"] * .85 * M["scorch"][m]); b = bd < .0400; s_ = bd < .0170; worn = noise(P[m], 34, 8) + .5 * n2[m]; x[b] = mix(x, np.tile(C("lime"), (m.sum(), 1)), (.92 - .75 * sstep(.25, .55, worn)) * (1 - .55 * M["scorch"][m]))[b]; x[s_] = mix(x, np.tile(C("silver"), (m.sum(), 1)), (.95 - .7 * sstep(.25, .55, worn)) * (1 - .55 * M["scorch"][m]))[s_]
        e[np.nonzero(m)[0][b]] = (C("lime") * v.get("band", .020))[None] * (1 - M["scorch"][m][b])[:, None]; return x * (1 + .08 * n2[m] + .06 * noise(P[m], 300, 3))[:, None]
    put(JACKET, lambda m: cloth(m, "jacket", bandc(R[m])) * (1 - .30 * sfold(R[m]) - .38 * np.exp(-(np.minimum(armhole(R[m]), seamc(R[m])) / .0032) ** 2))[:, None])
    def trou(m): x = cloth(m, "pants", bandp(R[m])); a, z = legang(R[m]), R[m][:, 2]; kp = np.maximum(np.abs(a * .13) - .075, np.abs(z - .700) - .095) < 0; x[kp] = x[kp] * .30 + C("soot") * .7; return x
    put(PANTS, trou)
    def hel(m):
        q = M["hq"][m]; x = flat("helmet", m); w = q[:, 2] - brimz(q); bd = (np.abs(w - .0085) < .0052) & (dome(q) > .0008); x[bd] = C("web"); ch = sstep(.18, .42, noise(P[m], 46, 13) + .35 * n1[m] + .5 * np.clip(M["cv"][m], -.3, .6)); x = mix(x, C("soot") * 1.5 + .03, .85 * ch); x = mix(x, C("soot"), v["scorch"] * .75 * sstep(.0, .5, noise(P[m], 9, 77) + .4 * n1[m] + 2.2 * (q[:, 2] - .10))); ins = (dome(q) < -.003) & (w > .004); x[ins] = C("soot"); return x
    put(MOSS, hel)
    def lea(m):
        x = flat("leather", m); p = P[m]; g = np.linalg.norm(p - HF["L"][0], axis=1) < .5; q = hq(p[g], "L"); y = x[g]; pl = (q[:, 2] > .006) & (q[:, 0] > -.01); y[pl] = y[pl] * .55; cf = q[:, 0] < -.024; y[cf] = C("jacket") * .8; x[g] = y
        q = hd(p[~g]); u, w = q[:, 0], q[:, 2] - .1000; o = np.maximum(np.maximum(np.abs(u) - .0300 - .10 * w, w - .0340 + .25 * np.abs(u)), -.0400 - w + .55 * np.abs(u)); y = x[~g] * .45; k = digits("27", u, w - .000, .0165, .034, .0245, .0032) | (np.abs(o + .0040) < .0013); y[k & (noise(p[~g], 120, 3) > -.5)] = (.62, .56, .42); x[~g] = y; return x * (1 + .35 * np.clip(M["cv"][m], -.4, .6) + .15 * n2[m])[:, None]
    put(LEATHER, lea)
    def hosec(m): t, a, ph = wrapc(P[m]); u = ph - np.floor(ph); x = flat("hose", m); x = mix(x, C("stripe"), ((np.abs(u - .5) < .055) & (ph > WR0) & (ph < WR1)) * .9); return mix(x, C("dirt"), .30 * sstep(-.2, .5, n1[m]) + .35 * sstep(.25, .0, np.minimum(u, 1 - u) * 2)) * (1 + .12 * n2[m])[:, None]
    put(TEE, hosec); put(CORD, lambda m: flat("web", m) * (1 + .3 * n2[m])[:, None] + .010 * sstep(.1, .5, n1[m])[:, None]); put(LINING, lambda m: C("web") * 1.2 * (1 + .3 * n2[m])[:, None])
    def rub(m): p = P[m]; x = flat("rubber", m); x = mix(x, x + .035, sstep(.0, .5, M["cv"][m] + .5 * n1[m])); tr = (p[:, 2] > .4365) & (p[:, 2] < .4575); x[tr] = C("trim"); tc = np.zeros(len(p), bool); [tc.__ior__((ft(p, s)[:, 1] < -.119) & (ft(p, s)[:, 2] > .036) & (ft(p, s)[:, 2] < .0420) & (p[:, 0] * g > 0) & (p[:, 2] < .1)) for s, g in (("L", 1), ("R", -1))]; x[tc] = C("trim"); return x
    put(SOLE, rub)
    def met(m): p = P[m]; x = flat("metal", m); cp = np.linalg.norm(p - KA - KX * .05, axis=1) < .1; x[cp] = C("brass"); rust = sstep(.05, .45, n1[m] + .6 * n2[m] + .5 * (1 - M["ao"][m])) * (.8 if vn == "Rotten" else .45); return mix(x, np.array((.110, .042, .014), F), rust * ~cp) * (1 + .15 * n2[m])[:, None]
    put(METAL, met)
    def cy(m): t, r = cylc(canon(P[m])); x = flat("cyl", m); bd = (np.abs(t - .455) < .020) | (np.abs(t - .200) < .012); x[bd] = C("web"); ch = sstep(.20, .42, noise(P[m], 40, 13) + .4 * n1[m] + .4 * np.clip(M["cv"][m], -.3, .6)); x = mix(x, C("metal") * .5, .85 * ch); return mix(x, C("soot"), v["scorch"] * .7 * sstep(.05, .5, noise(P[m], 7, 78) + .5 * n1[m]))
    put(SOCK, cy); put(HAIR, lambda m: np.array((.030, .036, .040), F) + .25 * (1 - sstep(0, .035, np.abs(noise(P[m], 30, 44))))[:, None] * sstep(-.1, .3, noise(P[m], 14, 45))[:, None]); put(PUS, lambda m: mix(flat("pus", m) * .8, C("flesh") * .45, .85 * sstep(-.05, .40, n1[m] + n2[m]) + .5 * (1 - M["ao"][m])))
    def lens_(m): x = np.tile(C("glow") * .4 + .3, (m.sum(), 1)); g = M["q"][m][:, 1] > 0; x[g] = (.60, .60, .55); q = canon(P[m][g]) - (GAU + V(.024, .030, 0)); nd = np.abs(q[:, 0] - .5 * q[:, 2]) < .0016; y = x[g]; y[nd & (q[:, 2] > -.004)] = (.55, .02, .01); rr = np.hypot(q[:, 0], q[:, 2]); y[(rr > .0155) & (rr < .0190) & (np.sin(np.arctan2(q[:, 0], q[:, 2]) * 14) > .3)] = (.02, .02, .02); x[g] = y; return x
    put(IRIS, lens_); m = S == IRIS; e[m] = np.where((M["q"][m][:, 1] > 0)[:, None], .010, (C("glow") * .75 + .12) * np.exp(-(np.hypot(M["q"][m][:, 0] - LC[0], M["q"][m][:, 2] - LC[2] - .014) / .0150) ** 4)[:, None])
    def eye(m):
        h = ab(M["hq"][m]) - EYC; r = np.linalg.norm((h - V(-.001, -.0115, -.0008))[:, [0, 2]], axis=1); x = mix(flat("eye", m), np.array((.35, .03, .02), F), .6 * sstep(.1, .5, n2[m]) + .5 * sstep(.006, .012, r)); x = mix(x, C("glow") * .5 + .15, sstep(.0062, .0054, r)); return mix(x, C("glow") * .15, np.exp(-((r - .0056) / .0008) ** 2))
    put(EYE, eye); m = S == EYE
    if m.any(): h = ab(M["hq"][m]) - EYC; r = np.linalg.norm((h - V(-.001, -.0115, -.0008))[:, [0, 2]], axis=1); e[m] = C("glow") * (.85 * sstep(.0062, .0040, r) + .04)[:, None] * (h[:, 1] < 0)[:, None]
    m = S == PUS; e[m] = C("glow") * (.015 + .17 * sstep(-.20, .50, n1[m] - n2[m]) * np.clip(M["ao"][m] * 1.2, 0, 1))[:, None]
    soft = np.isin(S, (JACKET, PANTS, TEE)); hard = np.isin(S, (LEATHER, CORD, METAL, MOSS, SOLE, SOCK, LINING, HAIR)); st = sstep(.05, .45, fbm(P, 4.4, 3, 51) + .25 * n1) * soft; c = mix(c, C("dirt") * .55 + c * .30, .45 * st); bl = M["blood"] * np.where(soft, .86, np.where(S == SKIN, .82, np.where(hard, .55, 0))); c = mix(c, C("blood") * (1.0 + .5 * n2[:, None]), bl)
    g = M["dirt"] * v["grime"] * np.where(np.isin(S, (EYE, PUS, FLESH, GUM, TOOTH, IRIS)), .1, np.where(hard, .42, np.where(soft, .50, .55))); c = mix(c, C("dirt") * (1 + .5 * n1[:, None]), g)
    if v.get("moss"):                                                                       # moss in the folds and on what faces up, never on the raw or glowing parts
        w3 = np.stack([noise(P, 17, 63), noise(P, 17, 64), noise(P, 17, 65)], 1); q1 = P + .030 * w3; k = sstep(.02, .32, noise(q1, 6.5, 61) + .35 * noise(q1, 23, 62) - .30 * np.clip(M["cv"], -.5, .5) + .22 * sstep(1.55, 1.95, P[:, 2]) - .06) * np.where(np.isin(S, (EYE, PUS, FLESH, GUM, TOOTH, IRIS, HAIR)), 0, np.where(S == SKIN, .55, .85)); c = mix(c, np.array((.070, .115, .022), F) * (1 + .7 * noise(P, 210, 66) + .4 * n2)[:, None], k); e = e * (1 - k * soft)[:, None]
    c = c * (.50 + .50 * M["ao"])[:, None]; return np.clip(c, 0, 1), np.clip(e, 0, 1)
