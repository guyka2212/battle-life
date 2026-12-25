# md remake: Runner hair: a half-undone ponytail that streams back from the tie, and loose strands at temples and nape. Flat tapered locks, 6 rings of 3 points each.
def locks():
    """returns (verts, tris), rest (u across, v along, lock id)"""
    rng = np.random.default_rng(12); V_, T_, R_ = [], [], []; n0 = 0; K = 5; f = lambda p: np.minimum(skull_soft(p), neck_f(p @ HR.T + HO))                         # head space
    def g(p): return nrm(np.array([f((p + V(*e) * .001)[None])[0] - f((p - V(*e) * .001)[None])[0] for e in np.eye(3)], F))
    L_ = []; e1 = nrm(np.cross(TAX, V(1, 0, 0))); e2 = np.cross(TAX, e1)
    for i in range(20):                                                                      # ponytail: ring of roots inside the tie
        a = i * 2.399963; r = .0095 * math.sqrt((i + .5) / 20); o = e1 * math.cos(a) * r + e2 * math.sin(a) * r; s_ = nrm(o); L = rng.uniform(.175, .275); w = rng.uniform(.014, .024); sp = rng.uniform(.10, .30) * (r / .0095); p = TIE + TAX * .004 + o; t = nrm(TAX + s_ * sp); pts = [p]; ns = [nrm(s_ + TAX * .1)]
        for k in range(1, K + 1): t = nrm(t + V(rng.uniform(-.10, .10), .10, -.36 - .05 * k)); q = pts[-1] + t * L / K; dd = f(q[None])[0]; q = q + g(q) * max(.010 - dd, 0); pts.append(q); ns.append(nrm(s_ + V(0, .5, .5)))
        L_.append((pts, ns, w, L, (.62, 1.0, 1.0, .84, .55, .08)))
    for th, z, l, w in ((62, .036, .115, .0075), (70, .022, .135, .0085), (296, .034, .130, .0080), (288, .020, .105, .0065), (118, -.012, .10, .008), (150, -.036, .095, .010), (172, -.040, .11, .011), (196, -.038, .10, .010), (222, -.030, .085, .009), (244, -.014, .10, .008)):
        a = math.radians(th + rng.uniform(-4, 4)); d = V(math.sin(a), -math.cos(a), 0); p = V(0, .020, z) + d * .15
        for _ in range(30): p = p - d * f(p[None])[0] * .8
        n = g(p); fall = nrm(V(d[0] * .25, .30, -1)); t = nrm(fall - n * fall.dot(n)); pts = [p - n * .001]; ns = [n]; st = l / K; wob = rng.uniform(-1, 1)
        for k in range(1, K + 1):
            q = pts[-1] + nrm(t + V(wob * .14 * math.sin(k * 1.7), .06, -.45)) * st; lift = .0040 + .0050 * math.sin(k / K * 2.2)
            for _ in range(4):
                dd = f(q[None])[0]; m = g(q)
                if dd < lift: q = q + m * (lift - dd)
                elif k < K - 1: q = q - m * (dd - lift) * .5
            t = nrm(q - pts[-1]); pts.append(q); ns.append(nrm(g(q)))
        L_.append((pts, ns, w, l, (.80, 1.0, .95, .78, .50, .08)))
    for i, (pts, ns, w, L, pr) in enumerate(L_):
        for k, (q, m) in enumerate(zip(pts, ns)):
            t = nrm(pts[min(k + 1, K)] - pts[max(k - 1, 0)]); m = nrm(m - t * m.dot(t)); s = np.cross(t, m); hw_, ht = w / 2 * pr[k], .0024 * (.6 + pr[k] * .6); v = k / K * L
            for u, x, y in ((-1, -hw_, -ht * .5), (0, 0, ht), (1, hw_, -ht * .5)): V_.append(q + s * x + m * y); R_.append((u * w / 2, v, i))
        for k in range(K):
            for j in range(3): a0, b0 = n0 + k * 3 + j, n0 + k * 3 + (j + 1) % 3; T_ += [(a0, b0, b0 + 3), (a0, b0 + 3, a0 + 3)]
        n0 += 3 * (K + 1)
    v = np.array(V_, F) @ HR.T + HO; t = np.array(T_, np.int32); c = v[t].mean(1); nr = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); mid = v.reshape(-1, 6, 3, 3).mean(2); lk = t[:, 0] // 18; sg = np.repeat(np.arange(5), 6)[np.arange(len(t)) % 30]; m = (mid[lk, sg] + mid[lk, sg + 1]) / 2
    return (v, t if ((c - m) * nr).sum() > 0 else t[:, ::-1]), np.array(R_, F)
