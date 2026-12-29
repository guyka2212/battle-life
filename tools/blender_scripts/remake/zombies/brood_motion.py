# md: Brood motion (exec'd after zsdf, monsters_lib, brood_parts, brood_rig; needs the opened SK_Zombie_Brood.blend). A pose = displacement matrices D[bone] in armature space; trs() turns them into bone keys.
from mathutils import Quaternion
rig = bpy.data.objects["SK_Zombie_Brood_Rig"]; FPS = 60; NB = [b.name for b in rig.data.bones]; PAR = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}; RN = {b.name: np.array(b.matrix_local, float) for b in rig.data.bones}; RM = {n: np.array(rig["bind"][n], float).reshape(4, 4) for n in NB} if "bind" in rig else RN; HEADP = {n: RM[n][:3, 3].copy() for n in NB}; RL = {n: np.linalg.inv(RN[PAR[n]]) @ RN[n] if PAR[n] else RN[n] for n in NB}; IRS = {n: RM[n] @ np.linalg.inv(RN[n]) for n in NB}          # RM = the pose the fields were modelled in (all motion is written from there), RN = the rest pose in the file (= the stance). IRS takes a rest-pose vertex back to the modelled pose: skinning = D[n] @ IRS[n]
A3 = lambda x: np.asarray(x, float)
def rot(ax, deg): return np.array(Matrix.Rotation(math.radians(deg), 3, Vector([float(v) for v in ax])))
def eul(p, y, r): return rot((0, 0, 1), y) @ rot((1, 0, 0), p) @ rot((0, 1, 0), r)          # nose down +, turn to its left +, roll
def about(c, R, t=(0, 0, 0)): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = A3(c) - R @ A3(c) + A3(t); return M
def ap(M, p): return M[:3, :3] @ A3(p) + M[:3, 3]
def fr(y, n): y = A3(y) / np.linalg.norm(y); x = np.cross(y, n); x /= np.linalg.norm(x); return np.stack([x, y, np.cross(x, y)], 1)
def st(a, b, x): t = min(1., max(0., (x - a) / (b - a))); return t * t * t * (t * (6 * t - 15) + 10)
def half(R): return np.array(Quaternion().slerp(Matrix(R.tolist()).to_quaternion(), .5).to_matrix())
OVER, FOLD = [], []
BASE = dict(upperR=(-26, -5, 0), lowerR=(-2, -2, 0), upperL=(-17, 4, -21), lowerL=(0, 1, 0)); BLEG = dict(Front_L=(0, .92, 0), Front_R=(0, .92, 0), Mid_L=(.08, .60, 0), Mid_R=(-.08, .60, 0), Rear_L=(0, .24, 0), Rear_R=(0, .24, 0))          # stance shared by every clip: arms held in, front feet set wider, so arms and front legs never pass through each other (the bind pose stands closer)
def based(p): q = dict(p); [q.__setitem__(k, tuple(np.add(q.get(k, (0, 0, 0)), v))) for k, v in BASE.items()]; L = dict(q.get("legs", {})); [L.__setitem__(n, (tuple(np.add(L.get(n, ((0, 0, 0), 0))[0], v)), L.get(n, (0, 0))[1])) for n, v in BLEG.items()]; q["legs"] = L; return q
def _fr2(u, f): u = A3(u) / np.linalg.norm(u); n = np.cross(u, f); n /= np.linalg.norm(n); return np.stack([u, n, np.cross(u, n)], 1)
UL0 = {x: (eul(*BASE["upper" + x]), eul(*BASE["lower" + x])) for x in "RL"}; AL = {x: (float(np.linalg.norm(A3(ELB[x]) - SHO[x])), float(np.linalg.norm(A3(WRI[x]) - ELB[x]))) for x in "RL"}; AR0 = {x: (UL0[x][0] @ (A3(ELB[x]) - SHO[x]) / AL[x][0], UL0[x][0] @ UL0[x][1] @ (A3(WRI[x]) - ELB[x]) / AL[x][1]) for x in "RL"}
def arm_dirs(D, x, u, f):
    """arm set by two directions in chest space: shoulder to elbow, elbow to wrist. The elbow only bends like a hinge"""
    U0, L0 = UL0[x]; F0 = _fr2(*AR0[x]); F1 = _fr2(u, f); U = F1 @ F0.T @ U0; ang = lambda a, b: math.degrees(math.acos(max(-1, min(1, float(A3(a) @ A3(b) / np.linalg.norm(a) / np.linalg.norm(b)))))); n = U0.T @ F0[:, 1]; Lw = rot(n, ang(u, f) - ang(*AR0[x])) @ L0; D["Shoulder_" + x] = D["Chest"] @ about(SHO[x], half(U)); D["UpperArm_" + x] = D["Chest"] @ about(SHO[x], U); D["LowerArm_" + x] = D["UpperArm_" + x] @ about(ELB[x], Lw)
def solve(p):
    """angles in degrees as (down, turn, roll). legs = {leg: (foot offset, spike tilt down/forward)}; a leg that is not named stays planted"""
    p = based(p); g = p.get; Z = (0, 0, 0); D = {"Root": np.eye(4)}; D["Hips"] = about(HEADP["Hips"], eul(*g("hips", Z)), g("move", Z))
    for n, k in (("Spine", "spine"), ("Chest", "chest"), ("Neck", "neck"), ("Head", "head"), ("Jaw", "jaw"), ("Belly", "belly"), ("Sac_1", "sac1"), ("Sac_2", "sac2"), ("Hook_1", "hook1"), ("Hook_2", "hook2"), ("Skirt_F", "skirtF"), ("Skirt_L", "skirtL"), ("Skirt_R", "skirtR")): D[n] = D[PAR[n]] @ about(HEADP[n], eul(*g(k, Z)))
    for x in "RL":
        U = eul(*g("upper" + x, Z)); D["Shoulder_" + x] = D["Chest"] @ about(SHO[x], half(U)); D["UpperArm_" + x] = D["Chest"] @ about(SHO[x], U); D["LowerArm_" + x] = D["UpperArm_" + x] @ about(ELB[x], eul(*g("lower" + x, Z))); D["Hand_" + x] = D["LowerArm_" + x] @ about(WRI[x], eul(*g("hand" + x, Z)))
        for i, (a, b, c, r) in enumerate(DG[x]): ax = np.cross(b - a, c - b); ax = ax / np.linalg.norm(ax); f1, f2 = g("fing" + x, [(0, 0)] * len(DG[x]))[i]; n = "Finger%d_%%d_%s" % (i + 1, x); D[n % 1] = D["Hand_" + x] @ about(a, rot(ax, f1)); D[n % 2] = D[n % 1] @ about(b, rot(ax, f2))
        if ("arm" + x) in p: arm_dirs(D, x, *p["arm" + x]); D["Hand_" + x] = D["LowerArm_" + x] @ about(WRI[x], eul(*g("hand" + x, Z))); [(D.__setitem__("Finger%d_1_%s" % (i + 1, x), D["Hand_" + x] @ about(a, rot(np.cross(b - a, c - b) / np.linalg.norm(np.cross(b - a, c - b)), f1))), D.__setitem__("Finger%d_2_%s" % (i + 1, x), D["Finger%d_1_%s" % (i + 1, x)] @ about(b, rot(np.cross(b - a, c - b) / np.linalg.norm(np.cross(b - a, c - b)), f2)))) for i, ((a, b, c, r), (f1, f2)) in enumerate(zip(DG[x], g("fing" + x, [(0, 0)] * len(DG[x]))))]
    D["Blade_L"] = D["LowerArm_L"] @ about(BLD[0], eul(*g("blade", Z)))
    for n, (a, b, c, e) in LEGS.items():
        off, tilt = g("legs", {}).get(n, (Z, 0)); R3 = rot((1, 0, 0), tilt); W = A3(e) + A3(off) + R3 @ (c - e); J = ap(D["Hips"], a); l1, l2 = np.linalg.norm(b - a), np.linalg.norm(c - b); v = W - J; d = np.linalg.norm(v)
        if d > (l1 + l2) * .995: OVER.append((n, round(d - l1 - l2, 3))); d = (l1 + l2) * .995
        if d < abs(l1 - l2) * 1.05: FOLD.append((n, round(d, 3))); d = abs(l1 - l2) * 1.05
        v = v / np.linalg.norm(v); po = b - (a + (c - a) * (b - a).dot(c - a) / (c - a).dot(c - a)); po = rot((0, 0, 1), math.degrees(math.atan2(v[1], v[0]) - math.atan2((c - a)[1], (c - a)[0]))) @ po; po = po - v * po.dot(v); po /= np.linalg.norm(po); x = (l1 * l1 - l2 * l2 + d * d) / (2 * d); K = J + v * x + po * math.sqrt(max(l1 * l1 - x * x, 1e-6)); C = J + v * d; m0, m1 = np.cross(b - a, c - b), np.cross(K - J, C - K)
        D["Leg_%s_1" % n] = about(a, fr(K - J, m1) @ fr(b - a, m0).T, J - a); D["Leg_%s_2" % n] = about(b, fr(C - K, m1) @ fr(c - b, m0).T, K - b); E = A3(e) + A3(off); D["Leg_%s_3" % n] = about(c, fr(E - C, m1) @ fr(e - c, m0).T, C - c)
    return D
def trs(D):
    o = {}
    for n in NB: B = np.linalg.inv(RL[n]) @ (np.linalg.inv(D[PAR[n]] @ RM[PAR[n]]) if PAR[n] else np.eye(4)) @ D[n] @ RM[n]; o[n] = (B[:3, 3].copy(), np.array(Matrix(B[:3, :3].tolist()).to_quaternion()))
    return o
def apply(K):
    for n, (l, q) in K.items(): b = rig.pose.bones[n]; b.rotation_mode = 'QUATERNION'; b.location = l.tolist(); b.rotation_quaternion = q.tolist()
# ---------------------------------------------------------------- walk: two groups of three legs, not quite together, heavy body over quick legs
WALK_T, WALK_V, DUTY = 54 / 60, 1.7, .60; PHL = {"Front_L": .00, "Mid_R": .05, "Rear_L": .11, "Front_R": .50, "Mid_L": .56, "Rear_R": .60}; STEP = WALK_V * DUTY * WALK_T
def stance(n, t): return ((t / WALK_T + PHL[n]) % 1) < DUTY
def walk(t):
    w = 2 * math.pi * t / WALK_T; s = lambda k, f=0.: math.sin(k * w + f); L = {}
    for n in LEGS:
        u = (t / WALK_T + PHL[n]) % 1
        if u < DUTY: y = -STEP / 2 + STEP * u / DUTY; z = 0.; ti = 9 * (.5 - u / DUTY)
        else:
            q = (u - DUTY) / (1 - DUTY); m = STEP / DUTY * (1 - DUTY); h = q * q * (3 - 2 * q); y = STEP / 2 * (1 - 2 * h) + m * (q * (1 - q) ** 2 - q * q * (1 - q)); z = (.34 if n[0] == "F" else .26) * 16 * (q * (1 - q)) ** 2 * (1.15 - .3 * q); ti = -4.5 + 9 * h - 16 * math.sin(math.pi * q) * (1 - q)
        L[n] = ((0, y, z), ti)
    return dict(legs=L, move=(.030 * s(1, .6), 0, -.035 + .022 * s(2, .4)), hips=(1.2 * s(2, .2), 2.5 * s(1, .2), 2.4 * s(1, .7)), spine=(4 + 1.0 * s(2, -.5), -2.2 * s(1, 0), -1.6 * s(1, .4)), chest=(3 + 1.4 * s(2, -.9), -3.5 * s(1, -.2), -2.8 * s(1, .2)), neck=(-4 - 1.4 * s(2, -1.2), 2.4 * s(1, -.1), 1.8 * s(1, 0)), head=(-3 - 2.0 * s(2, -1.6), 2.4 * s(1, -.2), 3.2 * s(1, -.4)), jaw=(9 + 4 * s(2, -2.0), 0, 0),
        belly=(3.5 * s(2, -1.3), 2.5 * s(1, -.8), 0), sac1=(2.6 * s(2, -1.0), -3.0 * s(1, -.5), 2 * s(1, -.4)), sac2=(3.4 * s(2, -1.7), -4.0 * s(1, -1.1), 0), upperR=(-9 * s(1, -.4), 0, 5 + 2 * s(2, -.8)), lowerR=(-4 - 6 * s(1, -.9), 0, 0), handR=(5 * s(1, -1.4), 0, 0), fingR=[(4 + 4 * s(1, -1.6 - .3 * i), 5 + 5 * s(1, -1.9 - .3 * i)) for i in range(4)],
        upperL=(6 * s(1, -.3), 0, -3 + 2 * s(2, -.6)), lowerL=(5 * s(1, -.8), 4 * s(1, -.6), 0), handL=(6 * s(2, -1.4), 0, 6 * s(1, -1.2)), fingL=[(6 + 9 * s(2, -1.1 * i), 8 + 10 * s(2, -.6 - 1.1 * i)) for i in range(5)], hook1=(11 * s(2, -1.2), 0, 9 * s(1, -.8)), hook2=(9 * s(2, -2.0), 0, 8 * s(1, -1.6)), skirtF=(5 + 6 * s(2, -1.1), 0, 5 * s(1, -.7)), skirtL=(5 * s(1, -.6), 0, -4 + 4 * s(2, -.9)), skirtR=(5 * s(1, -.6 + math.pi), 0, 4 - 4 * s(2, -.9)))
