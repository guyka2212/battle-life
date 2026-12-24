# md remake: Walker garments: offset field, torn outline (clip < 0 = cloth), pins and solver settings
def legs(P): return np.minimum(leg_f(P, "L"), leg_f(P, "R"))
def collider_f(P):
    q = canon(P); d = trunk0(q); d = smin(d, np.minimum(arm_f(P, "L"), arm_f(P, "R")), .03); d = smin(d, legs(P), .025); return smin(d, neck_f(P), .02)
def body_push(v, gap):
    """move points that ended up inside the body (or closer than gap) back out along the field"""
    out = np.zeros_like(v)
    gap = gap(v) if callable(gap) else np.full(len(v), gap)
    for _ in range(4):
        p = v + out; d = collider_f(p); k = d < gap
        if not k.any(): break
        pk = p[k]; g = np.stack([collider_f(pk + V(*e) * .001) - collider_f(pk - V(*e) * .001) for e in np.eye(3)], 1); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6); out[k] += g * (gap[k] - d[k])[:, None]
    return out
def rag(P, amp, seed=0, f=1.0):
    """ragged edge: long tongues, small bites and fray"""
    return amp * (1.1 * noise(P * V(1, 1, .35), 15 * f, seed) + .55 * noise(P * V(1, 1, .5), 38 * f, seed + 1)) + .0035 * noise(P, 130, seed + 2)
def slit(u, v, u0, v0, v1, w):
    """a tear that opens downwards from v1 to v0"""
    t = np.clip((v1 - v) / (v1 - v0), 0, 1); return np.where((v < v1) & (v > v0 - .3), np.abs(u - u0) - w * t ** .7, np.abs(u - u0) + np.maximum(v - v1, 0))
def legcoord(P, s):
    a, b, c = JNT[s + "Hip"], JNT[s + "Kne"], JNT[s + "Ank"]; z = P[:, 2]; cx = np.where(z > b[2], a[0] + (b[0] - a[0]) * (a[2] - z) / (a[2] - b[2]), b[0] + (c[0] - b[0]) * (b[2] - z) / (b[2] - c[2])); cy = np.where(z > b[2], a[1] + (b[1] - a[1]) * (a[2] - z) / (a[2] - b[2]), b[1] + (c[1] - b[1]) * (b[2] - z) / (b[2] - c[2])); return np.arctan2((P[:, 0] - cx) * (1 if s == "L" else -1), -(P[:, 1] - cy)), z
# ---------------------------------------------------------------- trousers
def pants_f(P):
    q = canon(P); z = P[:, 2]; l = smin(legs(P), 9 * np.ones(len(P), F), 0); d = smin(trunk0(q), l, .035); return d - (.0075 + .013 * sstep(.98, .80, z) + .006 * sstep(.45, .25, z))
def pants_c(P):
    q = canon(P); z = P[:, 2]; L = P[:, 0] > 0; aL, _ = legcoord(P, "L"); aR, _ = legcoord(P, "R"); c = q[:, 2] - 1.036; hem = np.where(L, .190 + .030 * np.sin(aL + 1), .335 + .060 * np.sin(aR * 1.0 + 2.2)); c = np.maximum(c, hem + rag(P, .034, 3) - z)
    knee = np.sqrt(((aL + .10) * .058 / .034) ** 2 + ((z - .497) / .030) ** 2) - 1; c = np.maximum(c, np.where(L, -(knee * .03 + .009 * noise(P, 60, 4) + .004 * noise(P, 160, 1)), -9))                                       # blown-out left knee
    th = np.sqrt(((aR - .55) * .078 / .021) ** 2 + ((z - .700 - .25 * (aR - .55) * .078) / .058) ** 2) - 1; c = np.maximum(c, np.where(~L, -(th * .02 + .006 * noise(P, 70, 2) + .003 * noise(P, 170, 1)), -9))                            # slash on the right thigh
    c = np.maximum(c, np.where(~L & (np.abs(aR) < 2.6), -slit(aR * .058, z, .030, .28, .440, .017) + .004 * noise(P, 80, 6), -9)); c = np.maximum(c, np.where(L & (np.abs(aL) < 2.6), -slit(aL * .058, z, .070, .15, .30, .014) + .004 * noise(P, 80, 7), -9)); return c
# ---------------------------------------------------------------- open work shirt
def arms(P): return np.minimum(arm_f(P, "L"), arm_f(P, "R"))
def jacket_f(P):
    q = canon(P); d = smin(smin(trunk0(q), arms(P), .045), neck_f(P) - .004, .03); return d - (.0165 + .010 * sstep(1.15, .95, q[:, 2]))
def armt(P, s): a, b, c = armframe(s); d1, d2 = nrm(b - a), nrm(c - b); t1 = (P - a) @ d1; t2 = (P - b) @ d2; L = np.linalg.norm(b - a); return np.where(t1 < L, t1, L + np.maximum(t2, 0))
def isarm(P): return np.minimum(arm_f(P, "L"), arm_f(P, "R")) - trunk0(canon(P)) < 0
def jacket_c(P):
    q = canon(P); a = sang(q); s = q[:, 2]; ar = isarm(P); L = P[:, 0] > 0; tors = ~ar
    op = np.where(a > 0, .20 + .80 * sstep(1.43, 1.25, s), .16 + .12 * sstep(1.40, 1.05, s)) + .018 * noise(P, 22, 5) + .008 * noise(P, 70, 5); front = np.where(np.abs(a) < 1.6, (op * 1.0 - np.where(a > 0, a, -a)) * .11, -9)
    c = np.where(tors, front, -9); hem = .905 + .030 * np.cos(a * 1.0 + .5) + rag(P, .030, 11); c = np.where(tors, np.maximum(c, hem - s), c); c = np.maximum(c, s - (1.478 + .010 * np.cos(a)))
    tl, tr = armt(P, "L"), armt(P, "R"); c = np.where(ar & L, np.maximum(c, tl - .500 - rag(P * V(1, 1, 1), .040, 21)), c); c = np.where(ar & ~L, np.maximum(c, tr - .100 - rag(P, .034, 23)), c)
    c = np.maximum(c, np.where(tors & (np.abs(a) > 1.7), -slit((np.abs(a) - 2.25) * .12 * np.where(a > 0, 1, 1), s, 0, .90, np.where(a > 0, 1.14, 1.05), .020) + .005 * noise(P, 70, 9), -9))                          # torn back tails
    el = np.linalg.norm((P - JNT["LElb"] - V(.0, .035, 0)) * V(1, 1, .7), axis=1) - .030 + .008 * noise(P, 55, 3) + .004 * noise(P, 140, 3); c = np.maximum(c, np.where(ar & L, -el, -9))                                 # elbow worn through
    hl = np.sqrt(((a + 2.55) * .13 / .030) ** 2 + ((s - 1.255) / .046) ** 2) - 1; return np.maximum(c, np.where(tors, -(hl * .028 + .010 * noise(P, 50, 14) + .004 * noise(P, 140, 5)), -9))                       # hole over the ribs, right back
def jacket_pin(P): q = canon(P); s = q[:, 2]; return .9 * sstep(1.400, 1.455, s) * (np.abs(q[:, 0]) < .125)
# ---------------------------------------------------------------- undershirt (tight, so shaped directly)
def tee_folds(P):
    q = canon(P); a, s = sang(q), q[:, 2]; n = noise(P, 9, 31); w = np.zeros(len(P), F)
    for a0, s0, dx, ds, gap, amp in ((0, 1.09, .9, -.25, .022, .0042), (.66, 1.21, .75, .55, .020, .0040), (-.6, 1.18, .8, .5, .024, .0036)):
        u = (a - a0) * .115 * ds + (s - s0) * dx + .010 * n; k = np.abs(u / gap % 1 - .5) * 2; w += amp * k ** 1.8 * np.exp(-(((a - a0) * .115 / .085) ** 2 + ((s - s0) / .060) ** 2))
    return w + .0016 * noise(P * V(1, 1, .5), 16, 12)
def tee_f(P): q = canon(P); d = smin(trunk0(q), neck_f(P), .03); d = smin(d, arms(P), .035); return d - .0058 - tee_folds(P)
def tee_c(P):
    q = canon(P); a, s = sang(q), q[:, 2]; c = np.maximum(s - (1.448 - .038 * np.exp(-(a / .8) ** 2) + .010 * sstep(1.4, 2.4, np.abs(a))), np.abs(q[:, 0]) - .118 + .10 * sstep(1.40, 1.30, s) * -1)
    hem = 1.030 + .055 * np.exp(-((a - .55) / .5) ** 2) + rag(P, .022, 41); c = np.maximum(c, hem - s); w = wound1(P, q); c = np.maximum(c, -(w - .020 - .010 * noise(P, 45, 17) - .004 * noise(P, 130, 4)))
    c = np.maximum(c, -slit(a * .115, s, .115, .99, 1.150, .020) - .004 * noise(P, 90, 8)); c = np.maximum(c, -(np.sqrt(((a + .55) * .115 / .016) ** 2 + ((s - 1.300 + .4 * (a + .55) * .115) / .036) ** 2) - 1) * .016 - .005 * noise(P, 80, 19)); return c
GARMENTS = {
    "pants": dict(f=pants_f, clip=pants_c, lo=(-.26, -.24, .05), hi=(.26, .16, 1.10), h=.0065, frames=45, pin=lambda P: sstep(.985, 1.015, canon(P)[:, 2]), shrink=-.060, bend=.4, stiff=30, gap=.0045),
    "jacket": dict(f=jacket_f, clip=jacket_c, lo=(-.40, -.36, .82), hi=(.47, .16, 1.58), h=.0068, frames=50, pin=jacket_pin, shrink=-.085, bend=.25, stiff=20, gap=lambda v: .0095 + .0115 * sstep(1.085, 1.045, canon(v)[:, 2])),
    "tee": dict(f=tee_f, clip=tee_c, lo=(-.20, -.32, .95), hi=(.20, .14, 1.52), h=.0050, smooth=1, gap=.0035)}
