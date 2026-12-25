# md: Colossus skeleton and skin weights (exec'd after colossus_parts.py). Every limb, finger, worm and hanging cloth has its own chain. All rest positions come from the parts file.
def rig_bones():
    B = [("Root", (0, 0, 0), (0, -.4, 0), None), ("Pelvis", (0, 1.6, 2.95), (0, 1.0, 3.1), "Root"), ("Spine", (0, 1.0, 3.1), (0, .3, 3.35), "Pelvis"), ("Chest", (0, .3, 3.35), (0, -.75, 3.55), "Spine"), ("Neck", (0, -.75, 3.55), HW(0, -.1, .1), "Chest"), ("Head", HW(0, -.1, .1), HW(0, -.05, 1.0), "Neck"), ("Jaw", HW(0, -.02, 1.02), HW(0, .15, 2.0), "Head")]
    for s in (1, -1): x = LR[s]; B += [("RagHead_" + x, HW(s * .42, -.05, .15), HW(s * .47, -.05, 1.1), "Head"), ("RagBelly_" + x, (s * .62, .25, 2.98), (s * .66, .25, 2.2), "Spine")]
    for i, (a, e, w) in enumerate(ARMP): B.append(("Reach_%d" % (i + 1), a, e, "Spine" if a[1] > .3 else "Chest"))
    for s in (1, -1):
        x = LR[s]; B += [("FrontUpper_" + x, SH[s], EL[s], "Chest"), ("FrontLower_" + x, EL[s], WR[s], "FrontUpper_" + x), ("Hand_" + x, WR[s], PALM["Hand_" + x], "FrontLower_" + x), ("HindUpper_" + x, HP[s], KN[s], "Pelvis"), ("HindLower_" + x, KN[s], AN[s], "HindUpper_" + x), ("Foot_" + x, AN[s], PALM["Foot_" + x], "HindLower_" + x)]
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
def body_w(P, limbs=True):
    y = P[:, 1]; b1, b2, b3 = ss(1.25, .75, y), ss(.5, 0., y), ss(-.75, -1.25, y); W = {"Pelvis": 1 - b1, "Spine": b1 * (1 - b2), "Chest": b1 * b2 * (1 - b3), "Neck": b1 * b2 * b3}
    if limbs:
        for s in (1, -1):
            for n, a, b in (("FrontUpper_", SH[s], EL[s]), ("HindUpper_", HP[s], KN[s])):
                u = upper_w(P, a, b)
                for k in W: W[k] = W[k] * (1 - u)
                W[n + LR[s]] = u
    return W
def upper_w(P, a, b): d = nrm(np.array(b) - np.array(a)); q = P - V(*a); t = q @ d; r = np.linalg.norm(q - t[:, None] * d, axis=1); return ss(-.08, .38, t) * ss(.62, .34, r)
def joint(P, a, b, c, w): u, v = nrm(np.array(b) - np.array(a)), nrm(np.array(c) - np.array(b)); return ss(-w, w, (P - V(*b)) @ nrm(u + v))
def wrist(P, b, c): return ss(-.14, .10, (P - V(*c)) @ nrm(np.array(c) - np.array(b)))
def weights(n, P):
    x = n[-1]
    if n in ("Body", "Spine"): return body_w(P)
    if n == "Sign": W = body_w(np.tile(V(*(a_ * .75 + b_ * .25)), (len(P), 1)), False); return W
    if n.startswith("FrontArm") or n.startswith("HindLeg"):
        s = 1 if x == "L" else -1; fr = n[0] == "F"; a, b, c = (SH[s], EL[s], WR[s]) if fr else (HP[s], KN[s], AN[s]); W = body_w(P); up, lo, hd = ("FrontUpper_", "FrontLower_", "Hand_") if fr else ("HindUpper_", "HindLower_", "Foot_"); far = ss(.30, .60, (P - V(*a)) @ nrm(np.array(b) - np.array(a))); near_l = np.linalg.norm(P - V(*a), axis=1) > 1.0; far = np.where(near_l, 1, far)
        for k in list(W): W[k] = W[k] * (1 - far)
        W[up + x] = W[up + x] + far; e = joint(P, a, b, c, .045) * near_l; h = wrist(P, b, c) * (np.linalg.norm(P - V(*c), axis=1) < .6)
        for k in list(W): W[k] = W[k] * (1 - e)
        W[lo + x] = e * (1 - h); W[hd + x] = e * h; return W
    if n[:5] in ("Hand_", "Foot_"):
        s = 1 if x == "L" else -1; b, c = (EL[s], WR[s]) if n[0] == "H" else (KN[s], AN[s]); h = wrist(P, b, c); W = {("FrontLower_" if n[0] == "H" else "HindLower_") + x: 1 - h}; D_ = np.stack([chain(P, [tuple(q) for q in ch], [0.] * 4, .0)[0] for ch in DIG[n]], 1); best = D_.argmin(1); base = h.copy()
        for i, ch in enumerate(DIG[n]):
            q = ch if n[0] == "H" else [ch[0], ch[1], ch[3]]; m = (best == i) * h; w1 = ss(-.02, .10, (P - V(*q[0])) @ nrm(q[1] - q[0])) * m; base = base - w1; lv = [w1]
            for k in range(1, len(q) - 1): e = joint(P, q[k - 1], q[k], q[k + 1], .022) * (np.linalg.norm(P - V(*q[0]), axis=1) > .12); lv.append(lv[-1] * e); lv[-2] = lv[-2] * (1 - e)
            for k, w in enumerate(lv): W["%s_Digit%d_%d" % (n, i + 1, k + 1)] = w
        W[n] = np.maximum(base, 0); return W
    t = HL(P)[2]; one = np.ones(len(P), F)
    if n == "Mask": return {"Head": one}
    if n == "Jaw": j = ss(1.0, 1.22, t); return {"Head": 1 - j, "Jaw": j}
    if n == "JawStrings": j = ss(1.34, 1.88, t); return {"Head": 1 - j, "Jaw": j}
    if n in ("Hair", "RagsHead"): r = .9 * ss(.18, 1.0, t); l = ss(-.12, .12, HL(P)[0]); return {"Head": 1 - r, "RagHead_L": r * l, "RagHead_R": r * (1 - l)}
    if n in ("RagsBelly", "ClothScraps"):
        W = body_w(P, False); r = .85 * ss(2.95, 2.2, P[:, 2]); l = (P[:, 0] > 0) * 1.
        for k in W: W[k] = W[k] * (1 - r)
        W["RagBelly_L"], W["RagBelly_R"] = r * l, r * (1 - l); return W
    if n.startswith("Reach"):
        a, e, w = ARMP[int(x) - 1]; q = ss(-.06, .10, (P - V(*a)) @ nrm(e - a)); W = body_w(P, False)
        for k in W: W[k] = W[k] * (1 - q)
        W[n] = q; return W
    if n.startswith("Worm"):
        i = int(x) - 1; u = np.clip((P - V(*WB[i])) @ WD[i] / WL[i] * NW, 0, NW - 1); k = np.minimum(u.astype(int), NW - 2); f = u - k; return {"Worm%d_%02d" % (i + 1, j + 1): np.where(k == j, 1 - f, 0) + np.where(k + 1 == j, f, 0) for j in range(NW)}
    raise KeyError(n)
