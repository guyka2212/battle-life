# md remake: pose solver for the soldier clips (exec'd by chr_soldier_anims_v3.py). All maths in armature space: front -Y, left +X, up +Z, metres, degrees.
# Unity's Humanoid import decides what survives, so the solver only writes what it keeps:
#  * the avatar has no Chest: its rotation is thrown away on import -> Chest is never rotated here, the Spine carries the torso
#  * elbows and knees are hinges, clavicles have no twist -> arms and legs are solved as hinge chains, clavicles as pure swings
# The gun is posed first (butt in the shoulder, muzzle direction in the world); the right hand follows it exactly, the left hand goes to
# Socket_Grip_L with CharacterAnimMath.HandFromGrip, i.e. where the game's IK puts it, and the elbows turn to keep both wrists straight.
import bpy, math, numpy as np
from mathutils import Matrix, Vector, Quaternion
rad = math.radians; TAU = 2 * math.pi
def Rx(a): return Matrix.Rotation(rad(a), 3, 'X')
def Ry(a): return Matrix.Rotation(rad(a), 3, 'Y')
def Rz(a): return Matrix.Rotation(rad(a), 3, 'Z')
def mat(R, p): M = R.to_4x4(); M.translation = Vector(p); return M
def frame(y, n):
    """3x3 with Y along y and X along n (made square)"""
    y = Vector(y).normalized(); x = Vector(n); x = (x - y * x.dot(y)).normalized(); return Matrix((x, y, x.cross(y))).transposed()
def smooth(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def cosw(t, ph=0., k=1): return math.cos(TAU * (k * t - ph))
def bump(t, t0, w): d = (t - t0 + .5) % 1 - .5; return math.exp(-(d / w) ** 2)
class Spline:
    """clamped cubic spline through keys [(t, value or tuple)], end slopes default 0"""
    def __init__(s, keys, v0=None, v1=None):
        s.t = np.array([k[0] for k in keys], float); s.p = np.array([np.atleast_1d(k[1]) for k in keys], float); n = len(s.t); h = np.diff(s.t); A = np.zeros((n, n)); B = np.zeros_like(s.p); A[0, 0] = A[-1, -1] = 1
        B[0] = 0 if v0 is None else v0; B[-1] = 0 if v1 is None else v1
        for i in range(1, n - 1): A[i, i - 1] = 1 / h[i - 1]; A[i, i] = 2 / h[i - 1] + 2 / h[i]; A[i, i + 1] = 1 / h[i]; B[i] = 3 * ((s.p[i] - s.p[i - 1]) / h[i - 1] ** 2 + (s.p[i + 1] - s.p[i]) / h[i] ** 2)
        s.m = np.linalg.solve(A, B)
    def __call__(s, t):
        t = min(max(t, s.t[0]), s.t[-1]); i = min(int(np.searchsorted(s.t, t, 'right')) - 1, len(s.t) - 2); h = s.t[i + 1] - s.t[i]; u = (t - s.t[i]) / h
        r = (2 * u ** 3 - 3 * u * u + 1) * s.p[i] + (u ** 3 - 2 * u * u + u) * h * s.m[i] + (3 * u * u - 2 * u ** 3) * s.p[i + 1] + (u ** 3 - u * u) * h * s.m[i + 1]; return float(r[0]) if len(r) == 1 else r
class Mono:
    """monotone-ish keys (no overshoot): Fritsch-Carlson"""
    def __init__(s, keys):
        s.t = np.array([k[0] for k in keys], float); s.p = np.array([np.atleast_1d(k[1]) for k in keys], float); d = np.diff(s.p, axis=0) / np.diff(s.t)[:, None]; m = np.zeros_like(s.p)
        for i in range(1, len(s.t) - 1): a, b = d[i - 1], d[i]; m[i] = np.where(a * b > 0, 2 * a * b / np.where(np.abs(a + b) < 1e-12, 1, a + b), 0)
        s.m = m
    __call__ = Spline.__call__
class Solver:
    def __init__(s, rig, K_right, grip_left):
        """K_right: RightHand bone in gun space. grip_left: LeftHand bone in gun space. Gun space = barrel -Y, up +Z, origin at the top of the grip."""
        s.rig = rig; s.B = rig.data.bones; s.rest = {b.name: b.matrix_local.copy() for b in s.B}; s.ri = {k: m.inverted() for k, m in s.rest.items()}; s.KR, s.KL = K_right, grip_left; s.h = {b.name: b.head_local.copy() for b in s.B}; s.stat = {}
        s.tip = {sd: s.B[sd + "Toes"].tail_local.copy() for sd in ("Left", "Right")}; s.side = {"Left": 1, "Right": -1}; s.sw = {}
    def carry(s, parent, M, name): return M[parent] @ s.ri[parent] @ s.rest[name]
    def limb(s, M, up, lo, end, H, T, pole, n0, sgn, key):
        """hinge chain from H to T, bend towards pole. sgn: sign of cross(upper, lower) against the hinge axis n0 at rest"""
        a0, b0, c0 = s.h[up], s.h[lo], s.h[end]; l1, l2 = (b0 - a0).length, (c0 - b0).length; d = T - H; L = d.length; u = d / L; Lc = min(max(L, abs(l1 - l2) + 1e-4), (l1 + l2) * .9985); s.err[key] = max(s.err.get(key, 0), abs(L - Lc)); w = Vector(pole); w = (w - u * w.dot(u)).normalized()
        a = (l1 * l1 - l2 * l2 + Lc * Lc) / (2 * Lc); E = H + u * a + w * math.sqrt(max(0, l1 * l1 - a * a)); W = H + u * Lc; f = (E - H).normalized(); g = (W - E).normalized(); n = u.cross(w).normalized() * sgn            # cross(upper, lower) = -(u x w)
        for nm, y, p, r0 in ((up, f, H, (b0 - a0)), (lo, g, E, (c0 - b0))): M[nm] = mat(frame(y, n) @ frame(r0, n0).transposed() @ s.rest[nm].to_3x3(), p)
        return W, g
    def arm(s, M, sd, W, Rh, pref, key):
        """hand at W with rotation Rh; elbow swivel picked for a straight wrist near the preferred side"""
        up, lo, ha = sd + "UpperArm", sd + "LowerArm", sd + "Hand"; H = M[up].translation.copy(); d = (W - H); u = d.normalized(); p0 = Vector(pref); p0 = (p0 - u * p0.dot(u)).normalized(); q = u.cross(p0); hy = (Rh @ Vector((0, 1, 0))); l1, l2 = (s.h[lo] - s.h[up]).length, (s.h[ha] - s.h[lo]).length; L = min(max(d.length, 1e-3), (l1 + l2) * .9985); a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); hh = math.sqrt(max(0, l1 * l1 - a * a)); best = None
        lim, wt = s.swp.get(sd) or s.sw.get(sd, (50, .35))
        for k in range(-lim, lim + 1, 2):
            w = p0 * math.cos(rad(k)) + q * math.sin(rad(k)); E = H + u * a + w * hh; be = math.degrees((H + u * L - E).angle(hy)); c = max(0, be - 8) ** 2 + (wt * k) ** 2
            if best is None or c < best[0]: best = (c, k, be)
        k = best[1] if s.force.get(sd) is None else s.force[sd]; s.swv[sd] = best[1]; w = p0 * math.cos(rad(k)) + q * math.sin(rad(k)); g0 = s.side[sd]; ad = s.h[lo] - s.h[up]; n0 = Vector((0, 0, 1)); n0 = (n0 - ad * n0.dot(ad) / ad.length_squared).normalized()
        W2, g = s.limb(M, up, lo, ha, H, W, w, n0, g0, key); Mh = mat(Rh, W2); Ml = M[lo].to_3x3(); rel = (Rh @ s.rest[ha].to_3x3().transposed()) @ (Ml @ s.rest[lo].to_3x3().transposed()).transposed()   # hand vs forearm
        f = rel @ g; sw_ = g.rotation_difference(f).to_matrix(); tw = sw_.transposed() @ rel; qx = tw.to_quaternion(); ang = 2 * math.atan2(Vector(qx[1:]).dot(g), qx.w); ang = (ang + math.pi) % TAU - math.pi
        M[lo] = mat(Matrix.Rotation(ang * .5, 3, g) @ Ml, M[lo].translation); M[ha] = Mh; s.stat.setdefault(sd, []).append((math.degrees(g.angle(Rh @ Vector((0, 1, 0)))), math.degrees(ang), math.degrees((H - M[lo].translation).angle(W2 - M[lo].translation))))
    def solve(s, P, force=None):
        """P: hips (4x4 body transform), spine (pitch, roll, yaw), head (world pitch, roll, yaw) or None, gun (4x4 world or fn(chest frame)), clavL/R (forward, up), feet {side: (ankle, R, toe)}, knee {side: hint}, elbow {side: hint in the chest frame}, sw {side: (swivel limit, weight)}"""
        s.err = {}; s.swp = P.get("sw", {}); s.force = force or {}; s.swv = {}; M = {}; M["Hips"] = P["hips"] @ s.rest["Hips"]; X = lambda nm: M[nm].to_3x3() @ s.rest[nm].to_3x3().transposed()
        p, r, y = P["spine"]; sp = s.carry("Hips", M, "Spine"); M["Spine"] = mat(X("Hips") @ Rz(y) @ Rx(p) @ Ry(r) @ s.rest["Spine"].to_3x3(), sp.translation); M["Chest"] = s.carry("Spine", M, "Chest"); C = X("Chest"); Cw = M["Chest"] @ s.ri["Chest"]; s.Cw = Cw
        if P.get("head") is not None: p, r, y = P["head"]; Rh = Rz(y) @ Rx(p) @ Ry(r)
        else: Rh = C @ P["headq"].to_matrix()
        nq = C.to_quaternion().slerp(Rh.to_quaternion(), .45).to_matrix(); M["Neck"] = mat(nq @ s.rest["Neck"].to_3x3(), s.carry("Chest", M, "Neck").translation); M["Head"] = mat(Rh @ s.rest["Head"].to_3x3(), s.carry("Neck", M, "Head").translation)
        for sd, sg in s.side.items():
            f, u_ = P.get("clav" + sd[0], (0, 0)); R = Rz(-sg * f) @ Ry(-sg * u_); q = C @ R; M[sd + "Shoulder"] = mat(q @ s.rest[sd + "Shoulder"].to_3x3(), s.carry("Chest", M, sd + "Shoulder").translation); M[sd + "UpperArm"] = s.carry(sd + "Shoulder", M, sd + "UpperArm")
        G = P["gun"](Cw) if callable(P["gun"]) else P["gun"]; s.G = G; GL = P.get("gunL"); GL = GL(Cw) if callable(GL) else GL; s.GL = GL                          # gunL: a second gun in the left hand (dual pistols)
        for sd, K in (("Right", s.KR), ("Left", s.KL)):
            T = (GL if GL is not None and sd == "Left" else G) @ K; s.arm(M, sd, T.translation.copy(), T.to_3x3().normalized(), C @ Vector(P["elbow"][sd]), "arm" + sd[0])
        for sd, sg in s.side.items():
            A, R, toe = P["feet"][sd]; H = (M["Hips"] @ s.ri["Hips"]) @ s.h[sd + "UpperLeg"]; W, g = s.limb(M, sd + "UpperLeg", sd + "LowerLeg", sd + "Foot", H, A, P["knee"][sd], Vector((1, 0, 0)), -1, "leg" + sd[0]); M[sd + "Foot"] = mat(R @ s.rest[sd + "Foot"].to_3x3(), W); c = s.h[sd + "Toes"] - s.h[sd + "Foot"]; M[sd + "Toes"] = mat(R @ Rx(-toe) @ s.rest[sd + "Toes"].to_3x3(), W + R @ c); s.stat.setdefault("knee" + sd[0], []).append(math.degrees((H - M[sd + "LowerLeg"].translation).angle(W - M[sd + "LowerLeg"].translation)))
        return M
    def basis(s, M):
        """pose matrices -> matrix_basis per bone"""
        o = {}
        for b in s.B: o[b.name] = (s.ri[b.name] @ M[b.name]) if b.parent is None else (M[b.parent.name] @ s.ri[b.parent.name] @ s.rest[b.name]).inverted() @ M[b.name]
        return o
    def foot(s, sd, x, y, pitch=0., yaw=0., z=0., pivot="flat", toe=None):
        """foot standing on the floor at (x, y) = ankle position over the ground (absolute), pitch + = toes up about the heel, - = heel up about the ball"""
        a = s.h[sd + "Foot"]; b = s.h[sd + "Toes"]; pv = {"flat": Vector((a.x, a.y, 0)), "heel": Vector((a.x, a.y + .055, 0)), "ball": Vector((b.x, b.y - .02, 0))}[pivot]; Z = Rz(yaw); R = Z @ Rx(-pitch); g = Vector((x, y, z)); P = g + Z @ (pv - Vector((a.x, a.y, 0))); return P + R @ (a - pv), R, (max(0., -pitch) if toe is None else toe)
    def floor(s, sd, A, R, toe):
        """bend the toes, then lift the foot, until the boot is on or above the floor"""
        a, b, t = s.h[sd + "Foot"], s.h[sd + "Toes"], s.tip[sd]; J = A + R @ (b - a); q = Vector((t.x, t.y - .015, .0)) - b
        while toe < 62 and (J + R @ Rx(-toe) @ q).z < 0: toe += 1
        lo = min((J + R @ Rx(-toe) @ q).z, (A + R @ (Vector((b.x, b.y, 0)) - a)).z, (A + R @ (Vector((a.x, a.y + .06, 0)) - a)).z); return A + Vector((0, 0, max(0, -lo))), R, toe
class Walker:
    """contact-true foot path. stance u0..u1 slides back at exactly v (heel strike -> flat -> heel off over the ball); the swing is a spline that leaves and
    meets the ground with the stance's own velocity, so nothing snaps. st: x, yf (ankle at contact), strike, off, a1, a2, yaw. sw: keys (b, y share, z above, pitch)"""
    def __init__(s, S, T, v, st, sw):
        s.S, s.T, s.v, s.st, s.sw = S, T, v, st, sw; s.path = {}
        for sd in ("Left", "Right"):
            q = st[sd]; dur = (q["u1"] - q["u0"]) % 1; e = 1e-3; A1, _, _ = s.stance(sd, 1); A1b, _, _ = s.stance(sd, 1 - e); A0, _, _ = s.stance(sd, 0); A0b, _, _ = s.stance(sd, e); L = 1 - dur; k = L / dur / e; v0, v1 = (A1 - A1b) * k, (A0b - A0) * k; p0, p0b, p1, p1b = s.pitch(q, 1), s.pitch(q, 1 - e), s.pitch(q, 0), s.pitch(q, e)
            K = [(0, (A1.x, A1.y, A1.z, p0))] + [(b, (A1.x + (A0.x - A1.x) * b + dx * (1 if sd == "Left" else -1), A1.y + (A0.y - A1.y) * fy, z, pt)) for b, fy, z, pt, dx in sw["keys"]] + [(1, (A0.x, A0.y, A0.z, p1))]
            damp = sw.get("damp", (1, 1)); s.path[sd] = (Spline(K, np.array([v0.x, v0.y, v0.z, (p0 - p0b) * k]) * damp[0], np.array([v1.x, v1.y, v1.z, (p1b - p1) * k]) * damp[1]), dur, L)
    def pitch(s, q, k):
        if k < q["a1"]: return q["strike"] * (1 - k / q["a1"]) ** 2
        return 0. if k <= q["a2"] else -q["off"] * ((k - q["a2"]) / (1 - q["a2"])) ** 1.8
    def stance(s, sd, k):
        q = s.st[sd]; dur = (q["u1"] - q["u0"]) % 1; p = s.pitch(q, k); x = q["x"]; y = q["yf"] + s.v * s.T * dur * k; return s.S.foot(sd, x, y, p, q["yaw"], pivot="heel" if p > 0 else "ball" if p < 0 else "flat", toe=min(-p, 60) if p < 0 else 0)
    def __call__(s, sd, t):
        q = s.st[sd]; sp, dur, L = s.path[sd]; k = ((t - q["u0"]) % 1) / dur
        if k <= 1: A, R, toe = s.stance(sd, k); return A, R, toe, True
        b = (k - 1) * dur / L; x, y, z, p = sp(b); return (*s.S.floor(sd, Vector((x, y, z)), Rz(q["yaw"]) @ Rx(-p), min(60, q["off"]) * (1 - smooth(b / .3))), False)
