# md remake: first-person left hand on a long gun (exec'd). Skins the left hand in numpy in gun space, measures the signed gap of every segment to the gun's distance field and closes fingers and thumb onto it.
# Gun space: barrel -Y, up +Z, +X = the gun's left side. The right hand bone sits on GRIP_R in every long-gun clip, so gun matrix = right hand x GRIP_R^-1. Needs rig, body_ (skinned mesh).
import numpy as np, math, os
_g = {}; exec(open(os.path.dirname(RD.rstrip("/")) + "/_bl_fp_grips.py", encoding="utf-8").read(), _g); GRIP_R, GRIP_L = _g["GRIP_R"], _g["GRIP_L"]
HF = ["Index", "Middle", "Ring", "Pinky"]; SEG = ["Proximal", "Intermediate", "Distal"]; SEGS = ["Left" + f + s for f in HF + ["Thumb"] for s in SEG]
RST = {b.name: np.array(rig.matrix_world @ b.matrix_local) for b in rig.data.bones}; LOC = {n: np.linalg.inv(RST[n[:-len(s)] + SEG[k - 1] if k else "LeftHand"]) @ RST[n] for n in SEGS for k, s in enumerate(SEG) if n.endswith(s)}
def _skin():
    me = body_.data; nm = [g.name for g in body_.vertex_groups]; B = ["LeftHand"] + SEGS; co = []; W = []
    for v in me.vertices:
        w = {nm[g.group]: g.weight for g in v.groups if g.weight > .01}
        if any(n in w for n in B): co.append([*(body_.matrix_world @ v.co), 1]); t = sum(w.values()); W.append([w.get(b, 0) / t + (w.get("LeftLowerArm", 0) / t if b == "LeftHand" else 0) for b in B])
    return B, np.array(co), np.array(W)
SB, SCO, SW = _skin(); DOM = SW.argmax(1)
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1.]])
def basis(n, C):
    """curl in degrees (about the bone's X, closing), or a 3x3 for the thumb root"""
    c = C[n]
    if np.isscalar(c): return rx(math.radians(-c))
    M = np.eye(4); M[:3, :3] = c; return M
def bones(H, C):
    P = {"LeftHand": H}
    for f in HF + ["Thumb"]:
        p = "LeftHand"
        for s in SEG: n = "Left" + f + s; P[n] = P[p] @ LOC[n] @ basis(n, C); p = n
    return P
def skin(H, C, sel=None):
    P = bones(H, C); T = np.array([P[b] @ np.linalg.inv(RST[b]) for b in SB]); k = slice(None) if sel is None else sel; return np.einsum('vb,bij,vj->vi', SW[k], T, SCO[k])[:, :3]
def field(script, names):
    """min distance field of some parts of a <gun>_parts.py, in the gun's real metres"""
    ns = {"np": np, "math": math, "__builtins__": __builtins__}
    for f in ("_sdf.py", script): exec(open(RD + f, encoding="utf-8").read(), ns)
    ns["FINE"] = False; sc_ = ns.get("SC", 1.0); fs = [ns["PARTS"][n][0] for n in names]
    def f(P): P = np.asarray(P, np.float32) / sc_; return np.min([q(P) for q in fs], 0) * sc_
    f.ns = ns; return f
def gaps(f, H, C):
    d = f(skin(H, C)); return {b: round(float(d[DOM == i].min()) * 1000, 1) for i, b in enumerate(SB) if (DOM == i).any()}
def rot3(ax, a): return np.array(Matrix.Rotation(a, 3, Vector(ax)))
LIM = [(-5, 84), (8, 100), (5, 60)]; WANT = dict(Index=(52, 40, 24), Middle=(66, 40, 24), Ring=(74, 40, 22), Pinky=(78, 38, 20))      # the third-person support grip's curls: what a relaxed closed hand looks like
def close(f, H, C, fingers=HF, tgt=-.0002, prior=.5):
    """each finger: the three curls that bring all its segments onto the surface (gap tgt), never deeper than about 1.5 mm, near a natural curl ratio"""
    C = dict(C)
    for fg in fingers:
        ns_ = ["Left" + fg + s for s in SEG]; ids = [SB.index(n) for n in ns_]; sel = np.isin(DOM, ids); dm = DOM[sel]
        def cost(x):
            for n, a in zip(ns_, x): C[n] = float(a)
            d = f(skin(H, C, sel)); e = 0
            for w, i in zip((1., 1.2, 1.4), ids): m = float(d[dm == i].min()) * 1000 - tgt * 1000; e += w * (m * m if m > 0 else 6 * m * m)
            return e + prior * sum(((a - b) / q) ** 2 for a, b, q in zip(x, WANT[fg], (9, 11, 10)))
        best = None
        for s0 in ((30, 30, 20), (55, 45, 25), (75, 70, 35), (15, 60, 30)):
            x = np.array(s0, float); c = cost(x); st = 16.
            while st > .4:
                ok = False
                for j in range(3):
                    for sg in (1, -1):
                        y = x.copy(); y[j] = np.clip(y[j] + sg * st, *LIM[j]); cy = cost(y)
                        if cy < c - 1e-6: x, c, ok = y, cy, True
                for a, b in ((0, 1), (1, 2), (0, 2)):
                    for sg in (1, -1):
                        y = x.copy(); y[a] = np.clip(y[a] + sg * st, *LIM[a]); y[b] = np.clip(y[b] - sg * st, *LIM[b]); cy = cost(y)
                        if cy < c - 1e-6: x, c, ok = y, cy, True
                if not ok: st /= 2
            if best is None or c < best[0]: best = (c, x)
        cost(best[1])
    return C
def thumb(f, H, C, dirs=None, tgt=.0004, keep=.02, off=(.6, .6, .6)):
    """thumb root (two swings) and the two joints (own swings): all three segments along the near side, skin gap about tgt. dirs = wanted segment directions in hand space"""
    C = dict(C); ns_ = ["LeftThumb" + s for s in SEG]; ids = [SB.index(n) for n in ns_]; sel = np.isin(DOM, ids); dm = DOM[sel]
    def setx(x):
        C[ns_[0]] = rot3((1, 0, 0), x[0]) @ rot3((0, 0, 1), x[1]); C[ns_[1]] = rot3((1, 0, 0), x[2]) @ rot3((0, 0, 1), x[3]); C[ns_[2]] = rot3((1, 0, 0), x[4]) @ rot3((0, 0, 1), x[5])
    def cost(x):
        setx(x); d = f(skin(H, C, sel)); e = 0
        for w, i in zip((.5, 1.5, 3.), ids): m = float(d[dm == i].min()) * 1000 - tgt * 1000; e += w * (m * m if m > 0 else 5 * m * m)
        if dirs is not None:
            P = bones(H, C); R_ = H[:3, :3].T
            for n, q in zip(ns_, dirs): e += (1 - float((R_ @ P[n][:3, 1]) @ q)) * 1000 * keep
        return e + 1.2 * ((x[3]) ** 2 + (x[5]) ** 2) * 10 + .6 * (max(0, x[2]) ** 2 + max(0, x[4]) ** 2) * 60 + .4 * ((x[2]) ** 2 + (x[4]) ** 2 + (x[2] - x[4]) ** 2)
    best = None
    for s0 in ((-.2, 0, -.2, 0, -.15, 0), (.2, .4, -.1, 0, -.1, 0), (.2, -.4, -.1, 0, -.1, 0), (-.6, .3, -.3, 0, -.2, 0), (-.6, -.3, -.3, 0, -.2, 0)):
        x = np.array(s0, float); c = cost(x); st = .25
        while st > .004:
            ok = False
            for j in range(6):
                for sg in (1, -1):
                    y = x.copy(); y[j] = np.clip(y[j] + sg * st, -1.1, 1.1); y[3], y[5] = np.clip(y[3], -.2, .2), np.clip(y[5], -.15, .15); cy = cost(y)
                    if cy < c - 1e-7: x, c, ok = y, cy, True
            if not ok: st /= 2
        if best is None or c < best[0]: best = (c, x)
    setx(best[1]); C["_thumb"] = [round(math.degrees(a), 1) for a in best[1]]; return C
