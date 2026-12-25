# md remake: Runner garments: offset field, torn outline (clip < 0 = cloth), pins and solver settings. Race kit: loose singlet, split shorts, half tights, paper number.
def legs(P): return np.minimum(leg_f(P, "L"), leg_f(P, "R"))
def arms(P): return np.minimum(arm_f(P, "L"), arm_f(P, "R"))
def isarm(P): return arms(P) - trunk0(canon(P)) < 0
def armt(P, s): a, b, c = armframe(s); d1, d2 = nrm(b - a), nrm(c - b); t1 = (P - a) @ d1; t2 = (P - b) @ d2; L = np.linalg.norm(b - a); return np.where(t1 < L, t1, L + np.maximum(t2, 0))
def collider_f(P):
    q = canon(P); d = trunk0(q); d = smin(d, arms(P), .03); d = smin(d, legs(P), .025); return smin(d, neck_f(P), .02)
def body_push(v, gap):
    """move points that ended up inside the body (or closer than gap) back out along the field"""
    out = np.zeros_like(v); gap = gap(v) if callable(gap) else np.full(len(v), gap)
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
    """angle round the leg (0 = front, + = outside), height"""
    a, b, c = JNT[s + "Hip"], JNT[s + "Kne"], JNT[s + "Ank"]; z = P[:, 2]; cx = np.where(z > b[2], a[0] + (b[0] - a[0]) * (a[2] - z) / (a[2] - b[2]), b[0] + (c[0] - b[0]) * (b[2] - z) / (b[2] - c[2])); cy = np.where(z > b[2], a[1] + (b[1] - a[1]) * (a[2] - z) / (a[2] - b[2]), b[1] + (c[1] - b[1]) * (b[2] - z) / (b[2] - c[2])); return np.arctan2((P[:, 0] - cx) * (1 if s == "L" else -1), -(P[:, 1] - cy)), z
def legang(P): return np.where(P[:, 0] > 0, legcoord(P, "L")[0], legcoord(P, "R")[0])
# ---------------------------------------------------------------- split running shorts, short and loose
def shorts_f(P):
    q = canon(P); z = P[:, 2]; d = smin(trunk0(q), legs(P), .035); return d - (.0085 + .017 * sstep(.99, .84, z))
def shorts_c(P):
    q = canon(P); z = P[:, 2]; L = P[:, 0] > 0; a = legang(P); c = q[:, 2] - 1.022; hem = np.where(L, .800, .790) + .034 * np.cos(a) * .6 + np.where(L, .5, 1.) * rag(P, .018, 3); c = np.maximum(c, hem - z)
    c = np.maximum(c, -np.maximum(np.abs(a - 1.50) * .085 - .034 * np.sqrt(np.clip((.915 - z) / .11, 0, 1)), z - .915))                                              # side split
    r = np.sqrt(((a + .35) * .085 / .020) ** 2 + ((z - .868) / .030) ** 2) - 1; c = np.maximum(c, np.where(~L, -(r * .02 + .006 * noise(P, 70, 2) + .003 * noise(P, 170, 1)), -9)); return c           # hole, right front
# ---------------------------------------------------------------- half tights under the shorts: they stretch with the skin, so they are shaped directly
def tights_f(P): return smin(trunk0(canon(P)), legs(P), .035) - .0030 - .0012 * np.clip(noise(P * V(1, 1, 2.2), 30, 12), 0, 1)
def tights_c(P):
    z = P[:, 2]; L = P[:, 0] > 0; a = legang(P); hem = np.where(L, .455 + .012 * np.sin(a + .6) + rag(P, .009, 13), .690 + .055 * np.sin(a * 1. + 1.1) + rag(P, .026, 33)); c = np.maximum(hem - z, z - .93)
    k = np.sqrt(((a - .25) * .055 / .024) ** 2 + ((z - .555 - .3 * (a - .25) * .055) / .026) ** 2) - 1; c = np.maximum(c, np.where(L, -(k * .02 + .006 * noise(P, 70, 4) + .003 * noise(P, 160, 1)), -9))                       # skinned knee
    k = np.sqrt(((a + 2.2) * .065 / .014) ** 2 + ((z - .700) / .052) ** 2) - 1; return np.maximum(c, np.where(L, -(k * .014 + .005 * noise(P, 75, 8)), -9))                                       # ladder at the back of the thigh
# ---------------------------------------------------------------- singlet: narrow straps, deep arm holes, open back
def singlet_f(P):
    q = canon(P); return smin(trunk0(q), neck_f(P) - .004, .03) - (.0090 + .012 * sstep(1.22, 1.00, q[:, 2]))
def singlet_c(P):
    q = canon(P); a, s = sang(q), q[:, 2]; x = np.abs(q[:, 0]); fr = q[:, 1] < 0; c = s - 1.470; n = .0025 * noise(P, 60, 7)
    st = np.where(fr, .078, .058); arm = np.where(fr, x - (st + .030 + .115 * np.maximum(1.330 - s, 0) / .12 + .05 * np.maximum(1.27 - s, 0) / .05), x - (st + .012 + .20 * np.maximum(1.345 - s, 0) / .12)); c = np.maximum(c, np.where(s > 1.18, arm, -9) + n)      # arm holes
    c = np.maximum(c, np.where(fr, (s - 1.385) - .85 * np.maximum(x - .030, 0) - 9 * np.maximum(x - .050, 0), (s - 1.400) - 1.6 * np.maximum(x - .012, 0) - 9 * np.maximum(x - .030, 0)) + n)                              # neck line
    hem = .925 + .028 * np.cos(a - .8) + rag(P, .030, 11); c = np.maximum(c, hem - s)
    w = wound1(P, q); c = np.maximum(c, -(w - .017 - .012 * noise(P, 45, 17) - .004 * noise(P, 130, 4)))                                                                       # bitten through on the right flank
    c = np.maximum(c, -(swound(P, q) * 1.0 - .014 - .010 * noise(P, 34, 27) - .004 * noise(P, 120, 14)))                                                                        # burst open along the backbone
    c = np.maximum(c, np.where(np.abs(a) < 2.2, -slit(a * .125, s, .115, .88, 1.105, .017) + .004 * noise(P, 80, 9), -9)); hl = np.sqrt(((a - .95) * .13 / .014) ** 2 + ((s - 1.285 + .5 * (a - .95) * .13) / .030) ** 2) - 1; return np.maximum(c, -(hl * .014 + .006 * noise(P, 60, 14)))
def singlet_pin(P): s = canon(P)[:, 2]; return .95 * sstep(1.385, 1.430, s)
BIB = (.02, 1.180, .108, .080)                                                                    # centre (unrolled x, height), half width, half height
def bibuv(R): q = canon(R); return sang(q) * .128 - BIB[0], q[:, 2] - BIB[1] - .02 * sang(q) * .128
def bib_c(R):
    u, v = bibuv(R); c = np.maximum(np.abs(u) - BIB[2], np.abs(v) - BIB[3]); e = (u * -.62 - v * .78) - .098 + .010 * noise(R, 40, 5) + .004 * noise(R, 140, 6); c = np.maximum(c, e); t = np.where(v > 0, np.abs(u - .052 - .25 * (v - .04)) - .0045 * np.clip((v - .025) / .05, 0, 1), 9); c = np.maximum(c, -t); return np.maximum(c, .004 - (np.hypot(u - .020, v + .030) - .0065 + .002 * noise(R, 150, 8)) - .004)
GARMENTS = {
    "shorts": dict(f=shorts_f, clip=shorts_c, lo=(-.26, -.24, .70), hi=(.26, .18, 1.12), h=.0058, frames=40, pin=lambda P: sstep(.985, 1.010, canon(P)[:, 2]), shrink=-.050, bend=.12, stiff=16, gap=.0062),
    "singlet": dict(f=singlet_f, clip=singlet_c, lo=(-.24, -.36, .86), hi=(.24, .20, 1.60), h=.0060, frames=42, pin=singlet_pin, shrink=-.060, bend=.12, stiff=14, gap=lambda v: .0060 + .0085 * sstep(1.075, 1.035, canon(v)[:, 2])),
    "tights": dict(f=tights_f, clip=tights_c, lo=(-.22, -.24, .40), hi=(.22, .16, .97), h=.0055, smooth=1, gap=.0024)}
