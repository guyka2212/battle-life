# md: Colossus skeleton and skin weights (exec'd after colossus_parts.py). Every limb, finger, worm and hanging cloth has its own chain. All rest positions come from the parts file.
def rig_bones():
    B = [("Root", (0, 0, 0), (0, -.4, 0), None), ("Pelvis", (0, 1.6, 2.95), (0, 1.0, 3.1), "Root"), ("Spine", (0, 1.0, 3.1), (0, .3, 3.35), "Pelvis"), ("Chest", (0, .3, 3.35), (0, -.75, 3.55), "Spine"), ("Neck", (0, -.75, 3.55), HW(0, -.1, .1), "Chest"), ("Head", HW(0, -.1, .1), HW(0, -.05, 1.0), "Neck"), ("Jaw", HW(0, -.02, 1.02), HW(0, .15, 2.0), "Head")]
    for s in (1, -1): x = LR[s]; B += [("RagHead_" + x, HW(s * .42, -.05, .15), HW(s * .47, -.05, 1.1), "Head"), ("RagBelly_" + x, (s * .62, .25, 2.98), (s * .66, .25, 2.2), "Spine")]
    for i, (a, e, w) in enumerate(ARMP): B.append(("Reach_%d" % (i + 1), a, e, "Spine" if a[1] > .3 else "Chest"))
    for s in (1, -1):
        x = LR[s]; B += [("Shoulder_" + x, SH[s], tuple(np.array(SH[s]) * .7 + np.array(EL[s]) * .3), "Chest"), ("Hip_" + x, HP[s], tuple(np.array(HP[s]) * .7 + np.array(KN[s]) * .3), "Pelvis"), ("FrontUpper_" + x, SH[s], EL[s], "Shoulder_" + x), ("FrontLower_" + x, EL[s], WR[s], "FrontUpper_" + x), ("Hand_" + x, WR[s], PALM["Hand_" + x], "FrontLower_" + x), ("HindUpper_" + x, HP[s], KN[s], "Hip_" + x), ("HindLower_" + x, KN[s], AN[s], "HindUpper_" + x), ("Foot_" + x, AN[s], PALM["Foot_" + x], "HindLower_" + x)]
        for h in ("Hand_", "Foot_"):
            for i, c in enumerate(DIG[h + x]):
                q = c if h == "Hand_" else [c[0], c[1], c[3]]; par = h + x
                for k in range(len(q) - 1): n = "%s%s_Digit%d_%d" % (h, x, i + 1, k + 1); B.append((n, q[k], q[k + 1], par)); par = n
    for i in range(5):
        for k in range(NW): p = WB[i] + WD[i] * WL[i] * k / NW; B.append(("Worm%d_%02d" % (i + 1, k + 1), p, p + WD[i] * WL[i] / NW, "Worm%d_%02d" % (i + 1, k) if k else "Head"))
    return B
def make_rig(coll):
    a = bpy.data.armatures.new("RIG_Colossus"); o = bpy.data.objects.new("SK_Zombie_Colossus_Rig", a); coll.objects.link(o); activate(o); bpy.ops.object.mode_set(mode='EDIT')
    for n, h, t, p in rig_bones():
        b = a.edit_bones.new(n); b.head, b.tail = Vector(map(float, h)), Vector(map(float, t)); b.roll = 0
        if n.startswith("Worm"): b.align_roll(Vector((0, 0, 1)))
        if p: b.parent = a.edit_bones[p]; b.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT'); return o
def ss(a, b, x): return sstep(a, b, x)
# shoulder and hip: the turn of the limb is spread over the skin around the joint. q = 0 (body) .. 1 (limb), falling off with the logarithm of the distance, which keeps the shear even;
# the joint bone (Shoulder_/Hip_, half the turn) carries the middle. The same function is used for body, limb, spines, cloth and rags, so nothing can open up between them
JW = dict(Front=(.22, 1.9, .30), Hind=(.15, 1.05, .45)); HK = [.02, .16, .075, .125, .0, .12, .40, .60]; JT = [.30, 1.60, 1.20, .20]; JN = dict(Front="Shoulder_", Hind="Hip_")
def joint_q(P, a, b, kind):
    r0, r1, k = JW[kind]; d = nrm(np.array(b) - np.array(a)); q = P - V(*a); t = q @ d; r = np.maximum(np.linalg.norm(q, axis=1) - k * np.maximum(t, 0), 1e-3); u = np.clip(np.log(r1 / r) / math.log(r1 / r0), 0, 1); u = u * u * (3 - 2 * u) * .5 + u * .5; pe = np.linalg.norm(q - t[:, None] * d, axis=1); return 1 - (1 - u) * (1 - ss(JT[0], JT[1], t) * ss(JT[2], JT[3], pe))
def body_w(P, limbs=True):
    y = P[:, 1]; b1, b2, b3 = ss(1.25, .75, y), ss(.5, 0., y), ss(-.75, -1.25, y); W = {"Pelvis": 1 - b1, "Spine": b1 * (1 - b2), "Chest": b1 * b2 * (1 - b3), "Neck": b1 * b2 * b3}
    if limbs:
        L = {}
        for kind, n, A, B in (("Hind", "HindUpper_", HP, KN), ("Front", "FrontUpper_", SH, EL)):
            for s in (1, -1): q = joint_q(P, A[s], B[s], kind); L[n + LR[s]] = np.maximum(2 * q - 1, 0); L[JN[kind] + LR[s]] = np.minimum(2 * q, 2 - 2 * q)      # share of the turn = joint bone / 2 + limb bone = q
        t = sum(L.values()); f = np.maximum(t, 1.)
        for k in W: W[k] = W[k] * np.maximum(1 - t, 0)
        for k in L: W[k] = L[k] / f
        if CUT[0]:                                              # a joint bone lets go completely where it carries little, so the middle of the back does not hang on both shoulders and both hips at once
            for k in W:
                if k[:4] in ("Shou", "Hip_"): W[k] = W[k] * ss(JF[0], JF[1], W[k])
            t = np.maximum(sum(W.values()), 1e-6)
            for k in W: W[k] = W[k] / t
    return W
CUT = [1, 1]; JF = [.05, .22]
def four(X):
    """keeps four bones per vertex. The fifth-largest weight is taken off all of them first, so two neighbours never keep different bones with a jump"""
    s = np.sort(X, 1)[:, ::-1]; Y = np.maximum(X - s[:, 4:5], 0) if CUT[1] and X.shape[1] > 4 else X.copy(); np.put_along_axis(Y, np.argsort(-Y, 1)[:, 4:], 0, 1); Y[Y < .004] = 0; return Y / Y.sum(1, keepdims=True)
def joint(P, a, b, c, w): u, v = nrm(np.array(b) - np.array(a)), nrm(np.array(c) - np.array(b)); return ss(-w, w, (P - V(*b)) @ nrm(u + v))
def wrist(P, b, c): return ss(-.14, .10, (P - V(*c)) @ nrm(np.array(c) - np.array(b)))
def weights(n, P):
    x = n[-1]
    if n in ("Body", "Spine"): return body_w(P)
    if n == "Sign": W = body_w(np.tile(V(*(a_ * .75 + b_ * .25)), (len(P), 1)), False); return W
    if n.startswith("FrontArm") or n.startswith("HindLeg"):
        s = 1 if x == "L" else -1; fr = n[0] == "F"; a, b, c = (SH[s], EL[s], WR[s]) if fr else (HP[s], KN[s], AN[s]); W = body_w(P); up, lo, hd = ("FrontUpper_", "FrontLower_", "Hand_") if fr else ("HindUpper_", "HindLower_", "Foot_"); d1_, d2_ = PARTS[n]["raw"](P); eb = .24 - .22 * ss(.30, .46, np.linalg.norm(P - V(*b), axis=1)); e = np.clip((d1_ - d2_) / (2 * eb) + .5, 0, 1); e = e * e * (3 - 2 * e); h = wrist(P, b, c) * (np.linalg.norm(P - V(*c), axis=1) < .6)
        for k in list(W): W[k] = W[k] * (1 - e)
        W[lo + x] = e * (1 - h); W[hd + x] = e * h; return W
    if n[:5] in ("Hand_", "Foot_"):
        s = 1 if x == "L" else -1; b, c = (EL[s], WR[s]) if n[0] == "H" else (KN[s], AN[s]); h = wrist(P, b, c); W = {("FrontLower_" if n[0] == "H" else "HindLower_") + x: 1 - h}; D_ = np.stack([chain(P, [tuple(q) for q in ch], [0.] * 4, .0)[0] for ch in DIG[n]], 1); best = D_.argmin(1); base = h.copy()
        for i, ch in enumerate(DIG[n]):
            q = ch if n[0] == "H" else [ch[0], ch[1], ch[3]]; m = (best == i) * h; far = ss(HK[6], HK[7], np.linalg.norm(P - V(*q[0]), axis=1)); gap = np.sort(D_, 1); gap = gap[:, 1] - gap[:, 0]
            w1 = np.maximum(ss(HK[0], HK[1], (P - V(*q[0])) @ nrm(q[1] - q[0])) * ss(HK[3], HK[2], D_[:, i]) * ss(HK[4], HK[5], gap), far) * m;         # the palm and the skin between the finger roots stay on the hand
            base = base - w1; lv = [w1]
            for k in range(1, len(q) - 1): e = joint(P, q[k - 1], q[k], q[k + 1], .022) * (np.linalg.norm(P - V(*q[0]), axis=1) > .12); lv.append(lv[-1] * e); lv[-2] = lv[-2] * (1 - e)
            for k, w in enumerate(lv): W["%s_Digit%d_%d" % (n, i + 1, k + 1)] = w
        W[n] = np.maximum(base, 0); return W
    t = HL(P)[2]; one = np.ones(len(P), F)
    if n == "Mask": return {"Head": one}
    if n == "Jaw": j = ss(1.0, 1.22, t); return {"Head": 1 - j, "Jaw": j}
    if n == "JawStrings": j = ss(1.34, 1.88, t); return {"Head": 1 - j, "Jaw": j}
    if n in ("Hair", "RagsHead"): r = .9 * ss(.18, 1.0, t); l = ss(-.12, .12, HL(P)[0]); return {"Head": 1 - r, "RagHead_L": r * l, "RagHead_R": r * (1 - l)}
    if n in ("ArmSkin", "ArmWrap", "ArmWire"):                                 # wraps follow the limb under them, hanging strips their top
        A = P.copy(); i = 0
        for it in STRIPS[n]["items"]:
            m = len(it[0]) * it[2]; s = 1 if it[0][0][0] > 0 else -1; c = np.array(it[0][:20]).mean(0); a, b, w_ = map(np.array, (SH[s], EL[s], WR[s])); up_half = seg(V(*c)[None], a, b)[0][0] < seg(V(*c)[None], b, w_)[0][0]
            if len(it[0]) >= 8: o_, u_ = (a, nrm(b - a)) if up_half else (b, nrm(w_ - b)); t_ = (P[i:i + m] - V(*o_)) @ u_; A[i:i + m] = V(*o_) + t_[:, None] * u_                 # a wrap takes the weights of the limb's centre line
            if len(it[0]) < 8: A[i:i + m] = np.asarray(it[0][0], F)
            i += m
        l = A[:, 0] > 0; Wl, Wr = weights("FrontArm_L", A), weights("FrontArm_R", A); return {k: np.where(l, Wl.get(k, 0), 0) + np.where(l, 0, Wr.get(k, 0)) for k in {**Wl, **Wr}}
    if n in ("RagsBelly", "ClothScraps"):
        A = np.concatenate([np.tile(np.asarray(it[0][0], F), (len(it[0]) * it[2], 1)) for it in STRIPS[n]["items"]]); W = body_w(A); r = .85 * ss(2.95, 2.2, P[:, 2]) * ss(-.75, -.2, A[:, 1]); l = (P[:, 0] > 0) * 1.                 # every strip moves with the skin its top is fixed to
        for k in W: W[k] = W[k] * (1 - r)
        W["RagBelly_L"], W["RagBelly_R"] = r * l, r * (1 - l); return W
    if n.startswith("Reach"):
        a, e, w = ARMP[int(x) - 1]; q = ss(-.06, .10, (P - V(*a)) @ nrm(e - a)); W = body_w(P, False)
        for k in W: W[k] = W[k] * (1 - q)
        W[n] = q; return W
    if n.startswith("Worm"):
        i = int(x) - 1; u = np.clip((P - V(*WB[i])) @ WD[i] / WL[i] * NW, 0, NW - 1); k = np.minimum(u.astype(int), NW - 2); f = u - k; return {"Worm%d_%02d" % (i + 1, j + 1): np.where(k == j, 1 - f, 0) + np.where(k + 1 == j, f, 0) for j in range(NW)}
    raise KeyError(n)
