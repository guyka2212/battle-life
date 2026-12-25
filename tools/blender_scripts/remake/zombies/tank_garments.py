# md remake: Tank garments: offset field, torn outline (clip < 0 = cloth), pins and solver settings. Turnout coat (burst over the hump, right sleeve gone) and turnout trousers (right leg torn off at the knee).
def legs(P): return np.minimum(leg_f(P, "L"), leg_f(P, "R"))
def arms(P): return np.minimum(arm_f(P, "L"), arm_f(P, "R"))
def isarm(P): return arms(P) - trunk0(canon(P)) < 0
def armt(P, s): a, b, c = armframe(s); d1, d2 = nrm(b - a), nrm(c - b); t1 = (P - a) @ d1; t2 = (P - b) @ d2; L = np.linalg.norm(b - a); return np.where(t1 < L, t1, L + np.maximum(t2, 0))
def collider_f(P):
    q = canon(P); d = trunk0(q); d = smin(d, arms(P), .05); d = smin(d, legs(P) - .020 * sstep(.50, .455, P[:, 2]), .045); return smin(d, neck_f(P), .03)
def field_n(f, v, e=.0015): g = np.stack([f(v + V(*x) * e) - f(v - V(*x) * e) for x in np.eye(3)], 1); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)
def body_push(v, gap):
    """move points that ended up inside the body (or closer than gap) back out along the field"""
    out = np.zeros_like(v); gap = gap(v) if callable(gap) else np.full(len(v), gap)
    for _ in range(4):
        p = v + out; d = collider_f(p); k = d < gap
        if not k.any(): break
        out[k] += field_n(collider_f, p[k]) * (gap[k] - d[k])[:, None]
    return out
def rag(P, amp, seed=0, f=1.0): return amp * (1.1 * noise(P * V(1, 1, .35), 11 * f, seed) + .55 * noise(P * V(1, 1, .5), 28 * f, seed + 1)) + .0045 * noise(P, 95, seed + 2)
def slit(u, v, u0, v0, v1, w): t = np.clip((v1 - v) / (v1 - v0), 0, 1); return np.where((v < v1) & (v > v0 - .3), np.abs(u - u0) - w * t ** .7, np.abs(u - u0) + np.maximum(v - v1, 0))
def legcoord(P, s):
    a, b, c = JNT[s + "Hip"], JNT[s + "Kne"], JNT[s + "Ank"]; z = P[:, 2]; cx = np.where(z > b[2], a[0] + (b[0] - a[0]) * (a[2] - z) / (a[2] - b[2]), b[0] + (c[0] - b[0]) * (b[2] - z) / (b[2] - c[2])); cy = np.where(z > b[2], a[1] + (b[1] - a[1]) * (a[2] - z) / (a[2] - b[2]), b[1] + (c[1] - b[1]) * (b[2] - z) / (b[2] - c[2])); return np.arctan2((P[:, 0] - cx) * (1 if s == "L" else -1), -(P[:, 1] - cy)), z
def legang(P): return np.where(P[:, 0] > 0, legcoord(P, "L")[0], legcoord(P, "R")[0])
# ---------------------------------------------------------------- harness of the air cylinder: the cloth is pulled in under it
SX, BLT = .178, 1.262
def strapc(q): x = np.abs(q[:, 0]) - SX + .10 * np.maximum(q[:, 2] - 1.80, 0); return np.maximum(np.abs(x) - .0245, BLT - q[:, 2])
def beltc(q): return np.abs(q[:, 2] - BLT - .010 * np.sin(sang(q) + .5)) - .0270
def tuck(v, r):
    out = v.copy(); q = canon(v); k = np.minimum(strapc(q), beltc(q)); w = sstep(.030, .002, k) * (~isarm(r))
    for _ in range(3):
        q = canon(out); d = trunk0(q); m = (w > 0) & (d > .019) & (d < .12)
        if m.any(): out[m] -= field_n(lambda p: trunk0(canon(p)), out[m]) * ((d[m] - .019) * w[m])[:, None]
    return out
# ---------------------------------------------------------------- trousers
def pants_f(P): q = canon(P); z = P[:, 2]; return smin(trunk0(q), legs(P), .045) - (.013 + .018 * sstep(1.10, .80, z) + .020 * sstep(.62, .46, z))
def pants_c(P):
    q = canon(P); z = P[:, 2]; L = P[:, 0] > 0; a = legang(P); hem = np.where(L, .205 + .020 * np.cos(a + .4), .610 + .050 * np.cos(a - .8)) + np.where(L, .8, 1.) * rag(P, .034, 3); c = np.maximum(q[:, 2] - 1.315, hem - z)
    r = np.sqrt(((a - .10) * .115 / .045) ** 2 + ((z - .905) / .052) ** 2) - 1; c = np.maximum(c, np.where(~L, -(r * .035 + .011 * noise(P, 45, 2) + .005 * noise(P, 120, 1)), -9)); s_ = slit(a * .12, z, -.09, .60, .78, .016); return np.maximum(c, np.where(~L, -s_ + .004 * noise(P, 70, 5), -9))
# ---------------------------------------------------------------- coat
def coat_f(P):
    q = canon(P); z = q[:, 2]; d = smin(trunk0(q), arms(P), .055); d = smin(d, legs(P), .055); d = smin(d, neck_f(P) - .004, .045); return d - (.015 + .034 * sstep(1.24, 1.00, z) * (~isarm(P)) + .008 * isarm(P))
def coat_c(P):
    q = canon(P); s, x = q[:, 2], q[:, 0]; fr = q[:, 1] < 0; ar = isarm(P); L = P[:, 0] > 0; n = .0035 * noise(P, 50, 7)
    hem = 1.000 + .030 * np.cos(sang(q) + 1.0) + rag(P, .040, 11); c = np.maximum(hem - s, np.minimum(s - 1.900 - .02 * noise(P, 9, 4), .135 + .03 * noise(P, 9, 5) - np.abs(x))); w = .050 + .075 * np.clip((1.80 - s) / .75, 0, 1) - .035 * sstep(1.32, 1.22, s) + .010 * noise(P, 14, 6); c = np.maximum(c, np.where(fr, w - np.abs(x + .012), -9) + n)
    tl, tr = armt(P, "L"), armt(P, "R"); sl = np.where(L, tl - .700 + rag(P, .034, 21), tr - .150 + rag(P, .036, 24)); c = np.where(ar, sl, c); c = np.maximum(c, np.where(~L, -(swound(P) - .016 - .012 * noise(P, 26, 17)), -9))
    c = np.maximum(c, -(hwound(P, q) - .014 - .016 * noise(P, 22, 27) - .006 * noise(P, 80, 14))); c = np.maximum(c, np.where(~fr, -slit(x, s, -.075, 1.46, 1.80, .030) + .006 * noise(P, 60, 9), -9))
    c = np.maximum(c, np.where(fr & ~ar, -slit(x, s, .175, .95, 1.17, .024) + .005 * noise(P, 60, 8), -9)); h = np.sqrt((x + .215) ** 2 / .040 ** 2 + (s - 1.385) ** 2 / .030 ** 2) - 1; c = np.maximum(c, np.where(fr, -(h * .028 + .010 * noise(P, 45, 14)), -9))
    b = tl - .455; h = np.sqrt(((P[:, 1] - JNT["LElb"][1] - .07) / .05) ** 2 + (b / .040) ** 2) - 1; return np.maximum(c, np.where(L & ar & (P[:, 1] > JNT["LElb"][1]), -(h * .035 + .010 * noise(P, 45, 19)), -9))          # worn through at the elbow
def coat_pin(P): q = canon(P); return np.where(isarm(P), .55 * sstep(.16, .04, np.minimum(armt(P, "L"), armt(P, "R"))), .95 * sstep(1.70, 1.80, q[:, 2]))
GARMENTS = {
    "pants": dict(f=pants_f, clip=pants_c, lo=(-.46, -.34, .12), hi=(.46, .32, 1.36), h=.0082, frames=36, pin=lambda P: sstep(1.265, 1.300, canon(P)[:, 2]), shrink=-.055, bend=1.2, stiff=22, gap=lambda v: .0060 + .012 * sstep(.52, .44, v[:, 2]), post=lambda v, r: tuck(v, r)),
    "coat": dict(f=coat_f, clip=coat_c, lo=(-.78, -.56, .86), hi=(.80, .42, 2.08), h=.0086, frames=36, pin=coat_pin, shrink=-.050, bend=1.4, stiff=24, gap=lambda v: .0070 + .012 * sstep(1.34, 1.28, canon(v)[:, 2]) * (~isarm(v)), post=lambda v, r: tuck(v, r))}
