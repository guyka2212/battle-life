# md remake: what is left of the hair: flat tapered locks that grow from the sides and back of the skull and hang to the neck
def locks():
    """returns verts, tris, rest(u across, v along, lock id)"""
    rng = np.random.default_rng(8); V_, T_, R_ = [], [], []; n0 = 0; roots = []
    f = lambda p: np.minimum(skull_soft(p), neck_f(p @ HR.T + HO))                         # head space
    def g(p): return nrm(np.array([f((p + V(*e) * .001)[None])[0] - f((p - V(*e) * .001)[None])[0] for e in np.eye(3)], F))
    rows = [(th, z, L, w) for th, z, L, w in
            [(a, z, l, w) for z, l, w, A in ((.060, .150, .0175, (98, 122, 146, 170, 194, 218, 242)), (.030, .135, .0190, (88, 110, 133, 156, 180, 204, 227, 250)), (.004, .110, .0190, (118, 142, 166, 190, 214, 238)), (.088, .165, .0150, (75, 105, 135, 165, 200, 225)), (.098, .185, .0120, (40, 62)), (.050, .120, .0140, (70, 78, -76)))
             for a in A]]
    for i, (th, z, L, w) in enumerate(rows):
        a = math.radians(th + rng.uniform(-7, 7)); z += rng.uniform(-.008, .008); L *= rng.uniform(.65, 1.15); w *= rng.uniform(.8, 1.25); d = V(math.sin(a), -math.cos(a), 0); p = V(0, .020, z) + d * .15
        for _ in range(30): p = p - d * f(p[None])[0] * .8
        if scalpwound(p[None])[0] < .012: continue
        n = g(p); fall = nrm(V(d[0] * .25, d[1] * .25 + (.25 if th < 70 else 0), -1)); t = nrm(fall - n * fall.dot(n)); pts = [p - n * .002]; ns = [n]; K = 5; st = L / K; wob = rng.uniform(-1, 1)
        for k in range(1, K + 1):
            gr = nrm(t + V(0, 0, -.55) + V(wob * .10 * math.sin(k * 1.7), wob * .06, 0)); q = pts[-1] + gr * st; lift = .0035 + .0045 * math.sin(k / K * 2.2) + (.004 if z > .08 else 0)
            for _ in range(4):
                dd = f(q[None])[0]; m = g(q)
                if dd < lift: q = q + m * (lift - dd)
                elif dd < .020 and k < K: q = q - m * (dd - lift) * .5
            t = nrm(q - pts[-1]); pts.append(q); ns.append(nrm(g(q)))
        for k, (q, m) in enumerate(zip(pts, ns)):
            t = nrm(pts[min(k + 1, K)] - pts[max(k - 1, 0)]); m = nrm(m - t * m.dot(t)); s = np.cross(t, m); pr = (.80, 1.0, .95, .78, .50, .08)[k]; hw_, ht = w / 2 * pr, .0020 * (.6 + pr * .6); v = k / K * L
            for u, x, y in ((-1, -hw_, -ht * .4), (0, 0, ht), (1, hw_, -ht * .4), (0, 0, -ht * .8)): V_.append(q + s * x + m * y); R_.append((u * w / 2, v, i))
        for k in range(K):
            for j in range(4): a0, b0 = n0 + k * 4 + j, n0 + k * 4 + (j + 1) % 4; T_ += [(a0, b0, b0 + 4), (a0, b0 + 4, a0 + 4)]
        n0 += 4 * (K + 1)
    v = np.array(V_, F) @ HR.T + HO; t = np.array(T_, np.int32)
    c = v[t].mean(1); nr = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); mid = np.repeat(np.array([v[k * 24:(k + 1) * 24].reshape(6, 4, 3).mean(1) for k in range(len(v) // 24)]), 1, 0); lk = np.array([int(x[0]) // 24 for x in t]); sg = np.repeat(np.arange(5), 8)[np.arange(len(t)) % 40]; m = (mid[lk, sg] + mid[lk, sg + 1]) / 2
    return (v, t if ((c - m) * nr).sum() > 0 else t[:, ::-1]), np.array(R_, F)
