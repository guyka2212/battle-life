# md remake: first-person dual pistols (exec'd by fp_clips.py). One pistol per hand; the left hand holds its gun as the exact mirror of the right one.
# Aiming needs no clip of its own: the game brings the right gun's sight to the eye with the whole rig, and in these poses the left gun then stands low at the left edge.
# Every clip is a function of the time in 30ths of a second (the shipped frame numbers); the reload keeps the shipped length and magazine frames: detach 12, attach 41 of 54.
exec(open(TD + "_bl_fp_grips.py", encoding="utf-8").read())
TAU = 2 * math.pi; RX90 = Matrix.Rotation(math.pi / 2, 4, 'X'); SX_ = Matrix.Diagonal((-1, 1, 1, 1)); GR_ = {"Right": GRIP_R, "Left": SX_ @ GRIP_R @ SX_}; PMAG = Matrix.Identity(4)
def place(pos, yaw=0., pitch=0., roll=0.): return Matrix.Translation(pos) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Y')
def sm(a, b, x): x = min(1., max(0., (x - a) / (b - a))); return x * x * (3 - 2 * x)
def mlerp(A, B, w): la, qa, _ = A.decompose(); lb, qb, _ = B.decompose(); return Matrix.Translation(la.lerp(lb, w)) @ qa.slerp(qb, w).to_matrix().to_4x4()
def keyed(keys, t):
    for (a, A), (b, B) in zip(keys, keys[1:]):
        if t <= b: return mlerp(A, B, sm(a, b, t))
    return keys[-1][1]
# hold of the right gun in the eye's space (front -Y): position of the grip's top, yaw + = inwards, pitch + = muzzle up here, roll + = sights lean in. The left gun mirrors it, a touch lower and further back
HIPD = {"Right": ((-.118, -.350, -.150), 2.5, 1., 5.), "Left": ((-.122, -.338, -.156), 3.0, 1., 6.)}
def both(f):
    """f(side) -> right-handed local matrix after the hold; the left side is mirrored"""
    o = {}
    for sd in ("Right", "Left"): p, y, pi, r = HIPD[sd]; M = place(Vector(p), y, pi, r) @ f(sd); o[sd] = M if sd == "Right" else SX_ @ M @ SX_
    return o
CURLD = {"Index": (22, 36, 20), "Middle": (84, 88, 42), "Ring": (86, 90, 44), "Pinky": (88, 86, 40), "Thumb": (14, 28, 22)}
def didle(t):
    p = TAU * t / 75; return both(lambda sd: (lambda q: place(Vector((.0012 * math.sin(q + .7), .002 * math.sin(q), .0032 * math.sin(q))), .35 * math.sin(q + 1.2), .5 * math.sin(q + .5), .5 * math.sin(q + 2.)))(p + (.55 if sd == "Left" else 0))), 0., None
def dwalk(t):
    p = TAU * t / 30; bmp = lambda c: math.exp(-((((t / 30 - c + .5) % 1) - .5) / .05) ** 2)
    def f(sd):
        s = 1 if sd == "Right" else -1; q = p - (.18 if sd == "Left" else 0); dz = -.0055 * (1 - math.cos(2 * q - .5)) * .5 - .002 * (bmp(.14) + bmp(.64)); return place(Vector((s * .007 * math.sin(q - .3), .003 * math.sin(2 * q) + s * .006 * math.sin(q - .2), dz)), s * .9 * math.sin(q - .3), .6 * math.sin(2 * q - .8) + s * .5 * math.sin(q), s * 1.3 * math.sin(q - .6))
    return both(f), 0., None
def dfire(hand):
    def g(t):
        k = t / 4.5; env = (k / .22) if k < .22 else max(0., 1 - (k - .22) / .78) ** 2; e2 = env * .14                                   # quiet again before the other gun's shot (380 rpm = 4.74 thirtieths)
        return both(lambda sd: place(Vector((0, .024 * (env if sd == hand else e2 * .5), .005 * (env if sd == hand else 0))), 0, 7.5 * (env if sd == hand else e2 * .3), .8 * (env if sd == hand else 0))), (1. if .2 < t < 3.2 else 0.), hand
    return g
UPR = place(Vector((-.012, .035, .045)), 4, 26, -16); LOWR = place(Vector((.020, .040, -.165)), 8, 34, -8); SEAT = place(Vector((.012, .060, -.135)), 6, 24, -8); SEAT2 = place(Vector((.012, .060, -.105)), 6, 30, -8)
RK = [(0, Matrix.Identity(4)), (8, UPR), (14, UPR), (24, LOWR), (32, LOWR), (39.5, SEAT), (41.5, SEAT2), (44, SEAT2), (54, Matrix.Identity(4))]
def dreload(t): return both(lambda sd: keyed(RK, max(0, t - (1.2 * sm(0, 6, t) * (1 - sm(34, 39, t)) if sd == "Left" else 0)))), 0., None
def dmag(sd, t, G, gun_at):
    """magazine in gun space: in the gun, dropping out (straight down in the world), hidden, waiting below the gun, pushed home while the gun comes down on it"""
    if t < 12 or t >= 41: return G
    if t < 26: M = gun_at(12.).copy(); d = (t - 12) / 30; ax = M.to_3x3() @ Vector((0, 0, -1)); M.translation += ax * min(.9 * d, .10) + Vector((0, 0, -4.9 * d * d)); return M @ Matrix.Rotation(-1.6 * d, 4, 'X')
    return G @ Matrix.Translation((0, .012 * (1 - sm(34, 39, t)), -.16 * (1 - sm(33, 39.5, t))))
EQ = [(0, place(Vector((.03, .10, -.30)), 14, -38, -18)), (7, place(Vector((0, -.012, .010)), 0, 5, 2)), (12, Matrix.Identity(4))]
def dequip(t): return both(lambda sd: keyed(EQ, max(0., t - (1.3 * (1 - t / 12) if sd == "Left" else 0)))), 0., None
def aimed(fn):
    """the same moment with the left pistol lowered to the corner of the aiming view (optional clips: the game may blend them in while aiming)"""
    LO = SX_ @ place(Vector((-.055, .085, -.105)), 6, 10, 10) @ SX_
    def g(t): G, trig, hand = fn(t); G = dict(G); G["Left"] = Matrix.Translation(SX_ @ Vector((-.055, .085, -.105))) @ G["Left"] @ LO.to_3x3().to_4x4(); return G, trig, hand
    return g
DUAL = {"Idle": (didle, 75), "Walk": (dwalk, 30), "Fire": (dfire("Right"), 5), "Fire_R": (dfire("Right"), 5), "Fire_L": (dfire("Left"), 5), "Reload": (dreload, 54), "Equip": (dequip, 12), "ADS": (aimed(didle), 75), "ADSFire_R": (aimed(dfire("Right")), 5), "ADSFire_L": (aimed(dfire("Left")), 5)}
def dual_pose(fn, n, t, loop):
    """world matrices of every posed bone and finger curls of one moment"""
    tt = t % n if loop else t; G, trig, hand = fn(tt); P = {"FP_Root": Matrix.Identity(4)}; C = {}
    for sd in ("Right", "Left"):
        P[sd + "Hand"] = G[sd] @ GR_[sd]; P["Prop_Mag" + ("" if sd == "Right" else "_L")] = dmag(sd, tt, G[sd], lambda x: fn(x)[0][sd]) @ PMAG if fn is dreload else G[sd] @ PMAG
        for k, c in CURLD.items():
            for j in range(3): C[sd + k + SG[j]] = c[j] + (14 * trig if k == "Index" and sd == hand else 0)
    return P, C
