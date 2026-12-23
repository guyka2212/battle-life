# md remake: re-poses the finished left glove's fingers so they wrap a handguard (palm under, fingers up the far side, thumb on the near side).
# Works on the finished low mesh, so topology, UVs and every baked texture stay exactly as they are. Needs soldier_parts.py loaded.
def _rot(ax, t): ax = nrm(np.asarray(ax, float)); K_ = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(t) * K_ + (1 - math.cos(t)) * K_ @ K_
def _chain(pts, frames):
    """rest joints + new segment directions -> one rigid transform per segment"""
    out = []; p = np.asarray(pts[0], float)
    for j, R3 in enumerate(frames): a = np.asarray(pts[j], float); out.append((R3, p - R3 @ a)); p = R3 @ np.asarray(pts[j + 1], float) + out[-1][1]
    return out
def _ftf(a, b): a, b = nrm(np.asarray(a, float)), nrm(np.asarray(b, float)); x = np.cross(a, b); s = np.linalg.norm(x); return np.eye(3) if s < 1e-7 else _rot(x, math.atan2(s, a @ b))
def grip_bones(curl, thb):
    """transforms of the 4 x 3 finger segments and the 3 thumb segments, old curl -> new curl"""
    ax = np.cross(HD, HI); o = []
    for k in range(4):
        d = np.cumsum(np.radians(np.array(curl[k], float) - np.array(CURL["L"][k], float))); o.append(_chain(finger_pts(k, CURL["L"][k])[0], [_rot(ax, t) for t in d]))
    a, b = [hp(*p) for p in THB["L"]], [hp(*p) for p in thb]; o.append(_chain(a, [_ftf(a[j + 1] - a[j], b[j + 1] - b[j]) for j in range(3)])); return o
def grip_weights(P):
    """(n, 5, 3) segment weights; what is left over belongs to the palm"""
    P = np.asarray(P, float); n = len(P); W3 = np.zeros((n, 5, 3)); D3 = np.full((n, 5), 9.); ch = [finger_pts(k, CURL["L"][k])[0] for k in range(4)] + [[hp(*p) for p in THB["L"]]]; rad = [FING[k][3] for k in range(4)] + [.0135]
    def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
    for k, c in enumerate(ch):
        c = [np.asarray(x, float) for x in c]
        for j in range(3): d = c[j + 1] - c[j]; t = np.clip(((P - c[j]) @ d) / (d @ d), 0, 1); D3[:, k] = np.minimum(D3[:, k], np.linalg.norm(P - c[j] - t[:, None] * d, axis=1) - rad[k])
        g = []
        for j in range(3):                                                         # soft bend plane at every joint
            d1 = nrm(c[j + 1] - c[j]); d0 = nrm(c[j] - c[j - 1]) if j else (HD.astype(float) if k < 4 else d1); nn_ = nrm(d0 + d1); w = .0055 if k < 4 else .009; g.append(ss(-w, w, (P - c[j] - (0 if k < 4 or j else .012) * d1) @ nn_))
        g = [g[0], g[0] * g[1], g[0] * g[1] * g[2]]; W3[:, k, 0] = g[0] - g[1]; W3[:, k, 1] = g[1] - g[2]; W3[:, k, 2] = g[2]
    m = np.exp(-np.clip(D3 - D3.min(1, keepdims=True), 0, 1) / .0016); m /= m.sum(1, keepdims=True); q = (P - WRI) @ HD; far = ss(.016, .008, D3); W3 = W3 * (m * np.where(np.arange(5) == 4, far, 1))[..., None]; return W3
def grip_warp(P, curl, thb, N=None, which=None):
    """P (and the per-corner normals N of vertices `which`) with the fingers in the new pose"""
    W3 = grip_weights(P); B_ = grip_bones(curl, thb); P = np.asarray(P, float); rest = 1 - W3.sum((1, 2)); M = rest[:, None, None] * np.eye(3)[None]; T_ = np.zeros_like(P)
    for k in range(5):
        for j in range(3): R3, t = B_[k][j]; M = M + W3[:, k, j, None, None] * R3; T_ += W3[:, k, j, None] * t
    out = np.einsum("nij,nj->ni", M, P) + T_
    if N is None: return out
    n2 = np.einsum("nij,nj->ni", np.linalg.inv(M).transpose(0, 2, 1)[which], np.asarray(N, float)); return out, n2 / np.maximum(np.linalg.norm(n2, axis=1, keepdims=True), 1e-9)
# ---------------------------------------------------------------- the support grip on SM_Wpn_AssaultRifle
GRIP_CURL = [(51, 40, 18), (67, 40, 20), (74, 40, 20), (80, 38, 18)]                    # degrees per joint: index, middle, ring, little
GRIP_THB = [(0.018, -0.03, 0.008), (0.0512, -0.0671, 0.0129), (0.0732, -0.0939, 0.0223), (0.0902, -0.1135, 0.0242)]   # thumb joints in hand space (along, toward little finger, palm side), metres
# wrist and hand axes in gun space (X gun's left, -Y barrel, Z up): knuckle direction and palm normal
GRIP_WRIST = (0.052, -0.277, -0.0515); GRIP_DIR = (-0.785012, -0.613319, -0.087156); GRIP_PALM = (-0.275106, 0.219093, 0.936117)
def grip_socket():
    """Socket_Grip_L in the hand-frame convention of _bl_fp_grips.py: Y wrist -> knuckles, Z back of the hand, X = Y x Z"""
    Y = nrm(np.array(GRIP_DIR, float)).astype(float); Z = -np.array(GRIP_PALM, float); Z -= Y * (Z @ Y); Z /= np.linalg.norm(Z); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(Y, Z), Y, Z, GRIP_WRIST; return M
