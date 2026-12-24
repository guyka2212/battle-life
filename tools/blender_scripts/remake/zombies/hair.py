# md remake: what is left of the hair: flat tapered locks that grow from the sides and back of the skull and hang to the neck
def locks():
    """returns verts, tris, rest(u across, v along, lock id)"""
    rng = np.random.default_rng(8); V_, T_, R_ = [], [], []; n0 = 0; roots = []
    f = lambda p: np.minimum(skull_soft(p), neck_f(p @ HR.T + HO))                         # head space
    def g(p): return nrm(np.array([f((p + V(*e) * .001)[None])[0] - f((p - V(*e) * .001)[None])[0] for e in np.eye(3)], F))
    rows = [(th, z, L, w) for z, l_, w, n, a0, a1 in ((.012, .125, .0125, 9, 112, 246), (.034, .140, .0130, 11, 92, 250), (.058, .150, .0125, 11, 86, 250), (.082, .165, .0115, 9, 72, 236), (.100, .175, .0100, 4, 60, 190)) for th in np.linspace(a0, a1, n) for L in (l_,)]
    for i, (th, z, L, w) in enumerate(rows):
        a = math.radians(th + rng.uniform(-7, 7)); z += rng.uniform(-.008, .008); L *= rng.uniform(.60, 1.18); w *= rng.uniform(.75, 1.45); d = V(math.sin(a), -math.cos(a), 0); p = V(0, .020, z) + d * .15
        for _ in range(30): p = p - d * f(p[None])[0] * .8
        if scalpwound(p[None])[0] < .012: continue
        n = g(p); fall = nrm(V(d[0] * .25, d[1] * .25 + (.25 if th < 70 else 0), -1)); t = nrm(fall - n * fall.dot(n)); pts = [p - n * .002]; ns = [n]; K = 5; st = L / K; wob = rng.uniform(-1, 1)
        for k in range(1, K + 1):
            gr = nrm(t + V(0, 0, -.55) + V(wob * .10 * math.sin(k * 1.7), wob * .06, 0)); q = pts[-1] + gr * st; lift = .0035 + .0045 * math.sin(k / K * 2.2) + (.004 if z > .08 else 0)
            for _ in range(4):
                dd = f(q[None])[0]; m = g(q)
                if dd < lift: q = q + m * (lift - dd)
                elif k < K - 1 or dd < .014: q = q - m * (dd - lift) * (.8 if k < K else .4)
            t = nrm(q - pts[-1]); pts.append(q); ns.append(nrm(g(q)))
        for k, (q, m) in enumerate(zip(pts, ns)):
            t = nrm(pts[min(k + 1, K)] - pts[max(k - 1, 0)]); m = nrm(m - t * m.dot(t)); s = np.cross(t, m); pr = (.80, 1.0, .95, .78, .50, .08)[k]; hw_, ht = w / 2 * pr, .0020 * (.6 + pr * .6); v = k / K * L
            for u, x, y in ((-1, -hw_, -ht * .5), (0, 0, ht), (1, hw_, -ht * .5)): V_.append(q + s * x + m * y); R_.append((u * w / 2, v, i))
        for k in range(K):
            for j in range(3): a0, b0 = n0 + k * 3 + j, n0 + k * 3 + (j + 1) % 3; T_ += [(a0, b0, b0 + 3), (a0, b0 + 3, a0 + 3)]
        n0 += 3 * (K + 1)
    v = np.array(V_, F) @ HR.T + HO; t = np.array(T_, np.int32)
    c = v[t].mean(1); nr = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); mid = np.repeat(np.array([v[k * 18:(k + 1) * 18].reshape(6, 3, 3).mean(1) for k in range(len(v) // 18)]), 1, 0); lk = np.array([int(x[0]) // 18 for x in t]); sg = np.repeat(np.arange(5), 6)[np.arange(len(t)) % 30]; m = (mid[lk, sg] + mid[lk, sg + 1]) / 2
    return (v, t if ((c - m) * nr).sum() > 0 else t[:, ::-1]), np.array(R_, F)
