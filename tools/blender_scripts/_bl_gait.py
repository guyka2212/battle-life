# md: foot-planted gait solver for the shared 21-bone humanoid rig (walk v2). Not run on its own.
# Contact method: each foot has a list of stances (heel strike -> foot flat -> heel off -> toe off) and swings between them.
# During a stance the ground contact point slides back at exactly the clip speed v (in place clip: root does not travel),
# pivoting on the heel at strike and on the ball at toe-off, so a planted foot never skates when the game moves the root
# at v * playback rate. Legs are solved with analytic 2-bone IK (knee in the plane given by a forward hint).
# All maths is in armature space (rigs sit at the world origin, identity transform).
import math
from mathutils import Vector, Matrix


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def wrap(x):
    return x % 1.0


def bump(t, t0, w):
    """periodic gaussian bump on the unit loop."""
    d = (t - t0 + 0.5) % 1.0 - 0.5
    return math.exp(-(d / w) ** 2)


def snap(t, t0, attack, hold, release):
    """twitch envelope: 0 -> 1 in `attack` (loop units, ~1-2 frames = jerky), hold, then linear release."""
    d = (t - t0) % 1.0
    if d < attack:
        return d / attack
    d -= attack
    if d < hold:
        return 1.0
    d -= hold
    return max(0.0, 1.0 - d / release) if release > 0 else 0.0


def body_matrix(rig, x=0.0, y=0.0, z=0.0, roll=0.0, yaw=0.0, pitch=0.0):
    """pelvis transform: rotations about the Hips joint, then offsets (degrees, metres). pitch + = lean forward."""
    hp = rig.data.bones["Hips"].head_local
    R = (Matrix.Rotation(math.radians(roll), 4, 'Y') @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
         @ Matrix.Rotation(math.radians(-pitch), 4, 'X'))
    return Matrix.Translation((x, y, z)) @ Matrix.Translation(hp) @ R @ Matrix.Translation(-hp)


class Gait:
    """stances[side] = list of dict(u0, u1, yf, x=0, strike=15, off=30, yaw=0, a1=0.14, a2=0.6)
       swings[side]  = list of dict(lift=0.1, peak=0.4, lag=1.3, drag=0, drag_pitch=25, knee_out=0.1) - swing k follows stance k.
       yf = where the ankle lands, relative to its rest position (- = forward). v = clip speed m/s, T = loop seconds."""

    def __init__(self, rig, T, v, stances, swings):
        self.rig, self.T, self.v = rig, T, v
        self.stances, self.swings = stances, swings
        B = rig.data.bones
        self.B = B
        self.rest = {b.name: b.matrix_local.copy() for b in B}
        self.S = {}
        for s in ("Left", "Right"):
            ul, ll, ft, to = B[s + "UpperLeg"], B[s + "LowerLeg"], B[s + "Foot"], B[s + "Toes"]
            a0 = ft.head_local.copy(); c0 = to.head_local.copy(); tip = to.tail_local.copy()
            fwd = Vector((tip.x - a0.x, tip.y - a0.y, 0)); flen = fwd.length; fwd.normalize()
            a0g = Vector((a0.x, a0.y, 0))
            self.S[s] = dict(l1=(ll.head_local - ul.head_local).length, l2=(ft.head_local - ll.head_local).length,
                             hip=self.rest["Hips"].inverted() @ ul.head_local, a0=a0, a0g=a0g, c0=c0,
                             p={"heel": a0g - fwd * flen * 0.33, "ball": Vector((c0.x, c0.y, 0)),
                                "tip": Vector((tip.x, tip.y, 0)), "flat": a0g},
                             sgn=1 if s == "Left" else -1)
        self.drop = 0.0
        self.errs = []

    # ------------------------------------------------------------ foot pose helpers
    def _pose(self, s, G, theta, psi, pivot):
        """foot rigid transform: flat foot with its ankle-ground point at G, yaw psi, then pitched by theta (+ toes up)
        about the pivot point. returns ankle position A and rotation R (3x3)."""
        d = self.S[s]
        Rz = Matrix.Rotation(math.radians(psi), 3, 'Z')
        R = Rz @ Matrix.Rotation(math.radians(-theta), 3, 'X')
        p0 = d["p"][pivot]
        P = G + Rz @ (p0 - d["a0g"])
        return P + R @ (d["a0"] - p0), R

    def _stance_state(self, s, st, k):
        """k = 0..1 through the stance -> (A, R, toe_up)."""
        d = self.S[s]
        dur = wrap(st["u1"] - st["u0"]) or 1.0
        G = Vector((d["a0g"].x + st.get("x", 0.0), d["a0g"].y + st["yf"] + self.v * self.T * dur * k, 0.0))
        a1, a2 = st.get("a1", 0.14), st.get("a2", 0.6)
        psi = st.get("yaw", 0.0)
        if k < a1:
            th = st.get("strike", 15.0) * (1 - smooth(k / a1))
            A, R = self._pose(s, G, th, psi, "heel"); phi = 0.0
        elif k <= a2:
            A, R = self._pose(s, G, 0.0, psi, "flat"); phi = 0.0
        else:
            w = smooth((k - a2) / (1 - a2))
            th = -st.get("off", 30.0) * w
            A, R = self._pose(s, G, th, psi, "ball"); phi = -th
        return A, R, phi, G

    def foot(self, s, u):
        """ankle target, foot rotation, toe bend at loop time u for one foot."""
        sts, sws = self.stances[s], self.swings[s]
        n = len(sts)
        for i, st in enumerate(sts):
            dur = wrap(st["u1"] - st["u0"]) or 1.0
            e = wrap(u - st["u0"])
            if e <= dur:
                A, R, phi, _ = self._stance_state(s, st, e / dur)
                return A, R, phi, ("stance", i)
        # in a swing: find the stance that ended most recently
        best = None
        for i, st in enumerate(sts):
            e = wrap(u - st["u1"])
            if best is None or e < best[0]:
                best = (e, i)
        e, i = best
        st0, st1, sw = sts[i], sts[(i + 1) % n], sws[i]
        L = wrap(st1["u0"] - st0["u1"]) or 1.0
        b = min(1.0, e / L)
        As, Rs, phis, Gs = self._stance_state(s, st0, 1.0)
        Ae, Re, _, Ge = self._stance_state(s, st1, 0.0)
        th0, th1 = -st0.get("off", 30.0), st1.get("strike", 15.0)
        ps0, ps1 = st0.get("yaw", 0.0), st1.get("yaw", 0.0)
        lag = sw.get("lag", 1.3)                      # > 1: foot trails the knee, catches up late
        eb = smooth(b ** lag)
        psi = ps0 + (ps1 - ps0) * smooth(b)
        th = th0 + (th1 - th0) * smooth((b - 0.15) / 0.85) + sw.get("mid", 0.0) * math.sin(math.pi * b)
        Gm = Gs.lerp(Ge, eb)
        A, R = self._pose(s, Gm, th, psi, "flat")
        pk = sw.get("peak", 0.4)
        lift = sw.get("lift", 0.1) * (math.sin(math.pi * 0.5 * b / pk) if b < pk else math.cos(math.pi * 0.5 * (b - pk) / (1 - pk)))
        A = A + Vector((0, 0, max(0.0, lift)))
        A = A.lerp(As, (1 - smooth(b / 0.12)) * 0.0)
        phi = phis * (1 - smooth(b / 0.35))
        dg = sw.get("drag", 0.0)
        if dg > 0:                                    # toe tip scrapes along the ground, heel up
            tipP = Gs.lerp(Ge, smooth(b ** (lag * 1.2)))
            dth = -sw.get("drag_pitch", 25.0)
            Ad, Rd = self._pose(s, tipP, dth, psi, "tip")
            w = dg * smooth(b / 0.18) * (1 - smooth((b - 0.72) / 0.28))
            A = A.lerp(Ad, w)
            th = th + (dth - th) * w
            R = Matrix.Rotation(math.radians(psi), 3, 'Z') @ Matrix.Rotation(math.radians(-th), 3, 'X')
            phi = phi * (1 - w)
        # keep heel / toe tip above the floor
        d = self.S[s]
        low = min((A + R @ (d["p"][k] - d["a0"])).z for k in ("heel", "tip", "ball"))
        if low < 0:
            A = A + Vector((0, 0, -low))
        return A, R, phi, ("swing", i)

    # ------------------------------------------------------------ IK
    def legs(self, Mbody, t, knee_out=None):
        """pose matrices (armature space) of the 8 leg bones for loop time t, with the pelvis at Mbody (world through Hips)."""
        Mh = Matrix.Translation((0, 0, -self.drop)) @ Mbody @ self.rest["Hips"]
        out = {"Hips": Mh}
        for s in ("Left", "Right"):
            d = self.S[s]
            A, R, phi, ph = self.foot(s, t)
            H = Mh @ d["hip"]
            u = A - H
            dist = u.length
            L = d["l1"] + d["l2"]
            dd = max(abs(d["l1"] - d["l2"]) + 1e-4, min(dist, L * 0.9995))
            un = u / dist
            ko = (knee_out or {}).get(s, 0.08)
            yaw_body = Mbody.to_3x3() @ Vector((0, -1, 0))
            hint = Vector((yaw_body.x, yaw_body.y, 0)).normalized() + Vector((d["sgn"] * ko, 0, 0)) \
                + (R @ Vector((0, -1, 0))) * 0.5
            w = (hint - un * hint.dot(un)).normalized()
            l1, l2 = d["l1"], d["l2"]
            a = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd)
            h = math.sqrt(max(0.0, l1 * l1 - a * a))
            K = H + un * a + w * h
            Aa = H + un * dd
            self.errs.append((A - Aa).length)
            n = un.cross(w).normalized()
            for bn, head, tail in ((s + "UpperLeg", H, K), (s + "LowerLeg", K, Aa)):
                Y = (tail - head).normalized()
                X = n if n.dot(self.rest[bn].col[0].xyz) >= 0 else -n
                X = (X - Y * X.dot(Y)).normalized()
                Z = X.cross(Y)
                M = Matrix((X, Y, Z)).transposed().to_4x4(); M.translation = head
                out[bn] = M
            Mf = (R @ self.rest[s + "Foot"].to_3x3()).to_4x4(); Mf.translation = Aa
            out[s + "Foot"] = Mf
            Mt = (R @ Matrix.Rotation(math.radians(-phi), 3, 'X') @ self.rest[s + "Toes"].to_3x3()).to_4x4()
            Mt.translation = Aa + R @ (d["c0"] - d["a0"])
            out[s + "Toes"] = Mt
            out["_" + s] = (A, ph)
        return out

    def auto_drop(self, bodies, reach=0.97):
        """lower the pelvis (constant) so no leg has to stretch beyond reach * leg length. bodies = [(t, Mbody)]."""
        need = 0.0
        for t, Mb in bodies:
            Mh = Mb @ self.rest["Hips"]
            for s in ("Left", "Right"):
                d = self.S[s]
                A = self.foot(s, t)[0]
                H = Mh @ d["hip"]
                Lr = (d["l1"] + d["l2"]) * reach
                hz = Vector((H.x - A.x, H.y - A.y, 0)).length
                if hz >= Lr:
                    need = max(need, H.z - A.z)
                    continue
                need = max(need, (H.z - A.z) - math.sqrt(Lr * Lr - hz * hz))
        self.drop = max(0.0, need)
        return self.drop


def locals_from(rig, Pm, base_locals):
    """replace entries of a captured local-matrix dict with the given pose matrices (parents first)."""
    B = rig.data.bones
    full = {}
    # reconstruct pose matrices of the captured bones down the chain, then override
    for b in B:
        if b.name in Pm:
            full[b.name] = Pm[b.name]
        elif b.parent is None:
            full[b.name] = b.matrix_local @ base_locals[b.name]
        else:
            full[b.name] = full[b.parent.name] @ b.parent.matrix_local.inverted() @ b.matrix_local @ base_locals[b.name]
    out = dict(base_locals)
    for b in B:
        if b.name not in Pm:
            continue
        if b.parent is None:
            out[b.name] = b.matrix_local.inverted() @ full[b.name]
        else:
            out[b.name] = (full[b.parent.name] @ b.parent.matrix_local.inverted() @ b.matrix_local).inverted() @ full[b.name]
    return out
