# md: Brood skeleton and skin weights (exec'd after brood_parts.py). Lessons from the giant: a joint bone carries half the turn between body and arm, its weight fades out softly,
# the fifth-largest weight is subtracted before cutting to four bones, palms stay on the hand bone, cloth and body share one function.
def rig_bones():
    h = lambda x, y, z: T_(HC + V(x, y, z)); K1, K2 = HK, HK + A_(.03, -.03, -.16)
    B = [("Root", (0, .3, 0), (0, -.1, 0), None), ("Hips", (0, .60, 1.05), (0, .10, 1.08), "Root"), ("Sac_1", (0, .74, 1.10), (0, 1.30, 1.17), "Hips"), ("Sac_2", (0, 1.30, 1.17), (0, 1.95, .90), "Sac_1"), ("Spine", (0, .10, 1.08), (0, .06, 1.50), "Hips"), ("Chest", (0, .06, 1.50), (0, .04, 2.0), "Spine"), ("Belly", (0, .02, 1.42), (0, -.55, 1.36), "Spine"), ("Neck", (0, .04, 2.0), h(0, .10, -.04), "Chest"), ("Head", h(0, .10, -.04), h(0, -.05, .22), "Neck"), ("Jaw", h(0, .01, -.085), h(0, -.18, -.25), "Head"), ("Hook_1", T_(K1), T_(K2), "Hips"), ("Hook_2", T_(K2), T_(K2 + A_(0, 0, -.30)), "Hook_1")]
    B += [("Skirt_F", (0, -.50, 1.08), (0, -.58, .62), "Hips"), ("Skirt_L", (.46, -.05, 1.20), (.54, -.05, .74), "Hips"), ("Skirt_R", (-.46, -.05, 1.20), (-.54, -.05, .74), "Hips")]
    for x in "RL":
        a, b, c = map(np.array, (SHO[x], ELB[x], WRI[x])); dg = DG[x]; palm = np.mean([d_[0] for d_ in dg[:-1]], 0); B += [("Shoulder_" + x, a, a * .7 + b * .3, "Chest"), ("UpperArm_" + x, a, b, "Shoulder_" + x), ("LowerArm_" + x, b, c, "UpperArm_" + x), ("Hand_" + x, c, palm, "LowerArm_" + x)]
        for i, (p, q, r, _) in enumerate(dg): B += [("Finger%d_1_%s" % (i + 1, x), p, q, "Hand_" + x), ("Finger%d_2_%s" % (i + 1, x), q, r, "Finger%d_1_%s" % (i + 1, x))]
    B.append(("Blade_L", BLD[0], BLD[-1], "LowerArm_L"))
    for n, (a, b, c, e) in LEGS.items(): B += [("Leg_%s_1" % n, a, b, "Hips"), ("Leg_%s_2" % n, b, c, "Leg_%s_1" % n), ("Leg_%s_3" % n, c, e, "Leg_%s_2" % n)]
    return B
def make_rig(coll):
    a = bpy.data.armatures.new("RIG_Brood"); o = bpy.data.objects.new("SK_Zombie_Brood_Rig", a); coll.objects.link(o); activate(o); bpy.ops.object.mode_set(mode='EDIT')
    for n, h, t, p in rig_bones():
        b = a.edit_bones.new(n); b.head, b.tail = Vector(T_(h)), Vector(T_(t)); b.roll = 0
        if p: b.parent = a.edit_bones[p]; b.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT'); return o
ss = sstep
JW = dict(R=(.16, .80, .45), L=(.10, .56, .50))
def joint_q(P, x):
    """0 on the body .. 1 on the limb, falling with the logarithm of the distance"""
    a, b = A_(*SHO[x]), A_(*ELB[x]); r0, r1, k = JW[x]; d = nrm(b - a); q = P - V(*a); t = q @ d; r = np.maximum(np.linalg.norm(q, axis=1) - k * np.maximum(t, 0), 1e-3); u = np.clip(np.log(r1 / r) / math.log(r1 / r0), 0, 1); u = u * u * (3 - 2 * u) * .5 + u * .5; pe = np.linalg.norm(q - t[:, None] * d, axis=1); return 1 - (1 - u) * (1 - ss(.10, .42, t) * ss(.48, .30, pe))
def body_w(P, limbs=True):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; b1 = ss(1.02, 1.38, z - .45 * np.maximum(y, 0)); b2 = ss(1.40, 1.78, z); b3 = ss(-.02, .13, (P - V(0, -.10, 2.08)) @ nrm((0, -.75, .45))) * ss(.30, .18, np.abs(x)) * ss(1.92, 2.02, z); be = .75 * ss(.44, .12, np.linalg.norm((P - V(0, -.48, 1.32)) * V(.8, 1, 1), axis=1))
    W = {"Hips": 1 - b1, "Spine": b1 * (1 - b2), "Chest": b1 * b2 * (1 - b3), "Neck": b1 * b2 * b3}
    for k in W: W[k] = W[k] * (1 - be)
    W["Belly"] = be
    if limbs:
        L = {}
        for s in "RL": q = joint_q(P, s); L["UpperArm_" + s] = np.maximum(2 * q - 1, 0); m = np.minimum(2 * q, 2 - 2 * q); L["Shoulder_" + s] = m * ss(.05, .22, m)
        t = sum(L.values()); f = np.maximum(t, 1.)
        for k in W: W[k] = W[k] * np.maximum(1 - t, 0)
        for k in L: W[k] = L[k] / f
        t = np.maximum(sum(W.values()), 1e-6)
        for k in W: W[k] = W[k] / t
    return W
def four(X):
    s = np.sort(X, 1)[:, ::-1]; Y = np.maximum(X - s[:, 4:5], 0) if X.shape[1] > 4 else X.copy(); np.put_along_axis(Y, np.argsort(-Y, 1)[:, 4:], 0, 1); Y[Y < .004] = 0; return Y / Y.sum(1, keepdims=True)
one = lambda n, P: {n: np.ones(len(P), F)}
def scale(W, k): return {n: w * k for n, w in W.items()}
def plus(*Ws):
    o = {}
    for W in Ws:
        for n, w in W.items(): o[n] = o.get(n, 0) + w
    return o
def items_of(n): return np.concatenate([np.full(len(it[0]) * it[2], i) for i, it in enumerate(STRIPS[n]["items"])]), np.concatenate([np.repeat(np.linspace(0, 1, len(it[0])), it[2]) for it in STRIPS[n]["items"]])
def weights(n, P):
    if n in ("Body", "Spurs", "Shirt", "Belt"): return body_w(P)
    if n in ("Skull", "Horns", "Eyes"): return one("Head", P)
    if n == "Jaw": return one("Jaw", P)
    if n == "JawStrings": t = ss(.2, .8, items_of(n)[1]); return {"Head": 1 - t, "Jaw": t}
    if n == "Blade": return one("Blade_L", P)
    if n == "Sac": y = P[:, 1]; a, b = ss(.60, .98, y), ss(1.15, 1.75, y); return {"Hips": 1 - a, "Sac_1": a * (1 - b), "Sac_2": a * b}
    if n[:4] == "Leg_":
        a, b, c, e = LEGS[n[4:]]; d1, d2, d3 = PARTS[n]["raw"](P); k = np.clip((d1 - d2) / .10 + .5, 0, 1); k = k * k * (3 - 2 * k); k = np.where(np.linalg.norm(P - V(*b), axis=1) > .32, np.round(k), k); k = np.maximum(k, ss(.05, .15, d1 - d3)); u = ss(-.05, .05, (P - V(*c)) @ nrm(nrm(c - b) + nrm(e - c))) * (np.linalg.norm(P - V(*c), axis=1) < np.linalg.norm(e - c) + .3); return {"Leg_%s_1" % n[4:]: 1 - k, "Leg_%s_2" % n[4:]: k * (1 - u), "Leg_%s_3" % n[4:]: k * u}
    if n[:3] == "Arm":
        x = n[-1]; a, b, c = map(np.array, (SHO[x], ELB[x], WRI[x])); dg = DG[x]; d1, d2 = PARTS[n]["raw"](P); r = np.linalg.norm(P - V(*b), axis=1); w0, cl = PRM[x]["eb"], PRM[x]["cleft"]; eb = w0 - (w0 - .012) * ss(cl, cl * 1.8, r); e = np.clip((d1 - d2) / (2 * eb) + .5, 0, 1); e = e * e * (3 - 2 * e); palm = np.mean([d_[0] for d_ in dg[:-1]], 0); wd = .09 if x == "R" else .045; h = ss(-wd, wd, (P - V(*c)) @ nrm(nrm(c - b) + nrm(palm - c)))
        D_ = np.stack([digd(P, [d_])[:, 0] for d_ in dg], 1); far = ss(.09, .03, D_.min(1)) if x == "R" else ss(.035, .014, D_.min(1)); sf = .016 if x == "R" else .006; S_ = np.exp(-(D_ - D_.min(1, keepdims=True)) / sf); S_ /= S_.sum(1, keepdims=True); S_ = np.where(S_ > .85, 1., S_) ; S_ /= S_.sum(1, keepdims=True); W = scale(body_w(P), 1 - e); W = plus(W, {"LowerArm_" + x: e * (1 - h)}); hh = e * h; tot = n0(P)
        for i, (p, q, s, R) in enumerate(dg):
            u1, u2 = nrm(q - p), nrm(s - q); f1 = ss(-.2 * R, 1.3 * R, (P - V(*p)) @ u1) * far * S_[:, i]; f2 = ss(-.7 * R, .7 * R, (P - V(*q)) @ nrm(u1 + u2)); W["Finger%d_1_%s" % (i + 1, x)] = hh * f1 * (1 - f2); W["Finger%d_2_%s" % (i + 1, x)] = hh * f1 * f2; tot = tot + f1
        W["Hand_" + x] = hh * np.maximum(1 - tot, 0); return W
    if n == "Chain":                                              # every link is stiff: it takes the weights at its own centre
        ii, _ = items_of(n); C = np.stack([np.mean(it[0], 0) for it in STRIPS[n]["items"]]).astype(F); W = body_w(C); m = np.arange(len(C)); hk = m >= NCH[1]; low_ = (m >= NCH[0]) & ~hk; z = ss(HK[2] - .06, HK[2] - .24, C[:, 2]) * hk; W = {k: np.where(hk | low_, 0, w) for k, w in W.items()}; W["Hips"] = W["Hips"] + low_ * 1.; W["Hook_1"] = hk * (z < .5) * 1.; W["Hook_2"] = hk * (z >= .5) * 1.; return {k: w[ii].astype(F) for k, w in W.items()}
    ii, t = items_of(n); it = STRIPS[n]["items"]; top = np.stack([i[0][0] for i in it]).astype(F)
    if n == "Skirt":                                              # hangs from the skin at its top end, swings with three bones lower down
        A = np.array(RGA)[ii]; k = ss(.0, .55, t); f = np.maximum(np.cos(A), 0) ** 2 * 1.; l = np.maximum(np.sin(A), 0) ** 1.5; r_ = np.maximum(-np.sin(A), 0) ** 1.5; q = f + l + r_; B_ = body_w(top); return plus({k_: w[ii] * (1 - k) for k_, w in B_.items()}, {"Skirt_F": k * f / q, "Skirt_L": k * l / q, "Skirt_R": k * r_ / q})
    if n == "ShirtRags": B_ = body_w(top); return {k_: w[ii].astype(F) for k_, w in B_.items()}
    raise KeyError(n)
