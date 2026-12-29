# md remake buildings: walks a body through the BOX COLLIDERS (not the meshes), the way the game's NavMesh and players see them. Unity axes. exec'd by bld_walk.py; numpy only.
#   boxes(items, *collider files) -> list of (centre, size, 3x3 rotation);  nav(B, lo, hi, start, r) -> dict of what a body of radius r, 1.8 m tall, step .35 m reaches from the start point
import json, math, numpy as np
from collections import deque
def quat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def boxes(items, shipped, own):
    M = dict(json.load(open(shipped))["models"]); M.update(json.load(open(own))["models"]); out = [(np.array((0, -.5, 0.)), np.array((400, 1., 400)), np.eye(3))]
    for n, p, yaw in items:
        a = math.radians(yaw); Y = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
        for b in M.get("SM_Env_" + n, []): out.append((Y @ np.array(b["center"], float) + np.array(p, float), np.array(b["size"], float), Y @ quat(b["rotation"]) if "rotation" in b else Y))
    return out
def nav(B, lo, hi, start, r, g=.1, tall=1.8, step=.35):
    X, Z = np.arange(lo[0], hi[0], g), np.arange(lo[1], hi[1], g); H = [[] for _ in range(len(X) * len(Z))]
    for c, s, R in B:                                                                             # top of every box over every cell = where one can stand (slopes under 45 degrees)
        e = np.abs(R) @ (s / 2); i0, i1 = np.searchsorted(X, (c[0] - e[0], c[0] + e[0])); j0, j1 = np.searchsorted(Z, (c[2] - e[2], c[2] + e[2]))
        if i1 <= i0 or j1 <= j0: continue
        gx, gz = np.meshgrid(X[i0:i1], Z[j0:j1], indexing="ij"); o = np.stack([gx - c[0], np.zeros_like(gx), gz - c[2]], -1) @ R; d = R[1]; hi_ = np.full(gx.shape, 1e9); lo_ = -hi_; ax = np.zeros(gx.shape, int)
        for k in range(3):
            if abs(d[k]) < 1e-9: bad = np.abs(o[..., k]) > s[k] / 2; hi_[bad] = -1e9; continue
            t0, t1 = sorted(((-1) ** q * s[k] / 2 for q in (0, 1)), key=lambda v: v * d[k]); a, b = (t0 - o[..., k]) / d[k], (t1 - o[..., k]) / d[k]; ax = np.where(b < hi_, k, ax); hi_ = np.minimum(hi_, b); lo_ = np.maximum(lo_, a)
        ok = (hi_ > lo_) & (np.abs(d)[ax] > .7)
        for i, j in zip(*np.where(ok)): H[(i0 + i) * len(Z) + j0 + j].append(round(float(c[1] + hi_[i, j]), 3))
    ci, hh = [], []
    for k, h in enumerate(H):
        for v in sorted(set(h)):
            if v > -.4: ci.append(k); hh.append(v)
    ci, hh = np.array(ci), np.array(hh); P = np.stack([X[ci // len(Z)], hh, Z[ci % len(Z)]], 1); free = np.ones(len(P), bool)
    for c, s, R in B:                                                                             # spheres of radius r from the knees to the head must stay clear of every box
        e = np.abs(R) @ (s / 2) + r; k = np.where(free & (np.abs(P[:, 0] - c[0]) < e[0]) & (np.abs(P[:, 2] - c[2]) < e[2]) & (P[:, 1] < c[1] + e[1]) & (P[:, 1] + tall > c[1] - e[1]))[0]
        if not len(k): continue
        for y in np.linspace(1.27 * r + .02, max(1.27 * r + .02, tall - r), 6): q = (P[k] + (0, y, 0) - c) @ R; free[k[np.linalg.norm(np.maximum(np.abs(q) - s / 2, 0), axis=1) < r - 1e-3]] = False
        q = (P[k] + (0, .12, 0) - c) @ R; free[k[(np.abs(q) < s / 2).all(1)]] = False              # a floor point buried in another box is no place to stand
    at = {}; [at.setdefault(int(c), []).append(i) for i, c in enumerate(ci) if free[i]]; n = len(Z)
    s0 = [i for i in range(len(P)) if free[i] and np.hypot(P[i, 0] - start[0], P[i, 2] - start[2]) < .3 and abs(P[i, 1] - start[1]) < .3]; seen = np.zeros(len(P), bool); seen[s0] = True; Q = deque(s0)
    while Q:
        i = Q.popleft(); c = int(ci[i])
        for d in ((1, -1, n, -n)):
            if (d == 1 and c % n == n - 1) or (d == -1 and c % n == 0): continue
            for j in at.get(c + d, ()):
                if not seen[j] and abs(hh[j] - hh[i]) <= step: seen[j] = True; Q.append(j)
    return dict(P=P, free=free, seen=seen, start=len(s0))
def floors(N, ys, box, tol=.12):
    """per floor height: (share of the free standing room that can be reached, reachable m2)"""
    P, out = N["P"], []; ins = (P[:, 0] > box[0]) & (P[:, 0] < box[2]) & (P[:, 2] > box[1]) & (P[:, 2] < box[3])
    for y in ys: k = ins & N["free"] & (np.abs(P[:, 1] - y) < tol); out.append((round(float(N["seen"][k].sum() / max(1, k.sum())), 3), round(float(N["seen"][k].sum()) * .01, 1)))
    return out
