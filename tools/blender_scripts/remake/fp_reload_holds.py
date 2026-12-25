# md remake: where the left hand holds the LMG's box and feed cover and the energy rifle's cell (exec'd by fp_reloads.py). Gun space, like fp_hold.py. Needs fp_hold.py. Hand axes: +Y wrist to fingers, +X thumb side, palm -Z.
def frame(Y, Z, p):
    Z = np.array(Z, float); Z /= np.linalg.norm(Z); Y = np.array(Y, float); Y -= Z * (Y @ Z); Y /= np.linalg.norm(Y); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(Y, Z), Y, Z, p; return M
def rot4(ax, d): M = np.eye(4); M[:3, :3] = rot3(ax, math.radians(d)); return M
FLAT = {n: 0 for n in SEGS}; PALMV = (DOM == 0) & (skin(np.eye(4), FLAT)[:, 2] < -.008) & (skin(np.eye(4), FLAT)[:, 1] > .012)
PALM_ = (DOM == 0) | np.isin(DOM, [SB.index("Left" + f + "Proximal") for f in HF])
def seat(f, H, gap=-.0006, mask=None):
    """slide the hand along its palm normal until the palm just touches"""
    m = PALM_ if mask is None else mask; a, b = -.06, .10; n = H[:3, 2]
    for _ in range(26):
        c = (a + b) / 2; T = H.copy(); T[:3, 3] += n * c; d = float(f(skin(T, FLAT, m)).min())
        if d < gap: a = c
        else: b = c
    T = H.copy(); T[:3, 3] += n * b; return T
def lay(f, H, piv=(0, .06, -.02), rolls=range(-24, 25, 6), pits=range(-16, 17, 4)):
    """small roll and pitch of the hand that bring the most of the palm onto the surface"""
    best = None; P = np.eye(4); P[:3, 3] = piv; Pi = np.linalg.inv(P)
    for r in rolls:
        for p in pits: T = seat(f, H @ P @ rot4((0, 1, 0), r) @ rot4((1, 0, 0), p) @ Pi); d = f(skin(T, FLAT, PALMV)); c = float(np.minimum(d, .02).mean()) * 1000 + .010 * abs(r) + .015 * abs(p); best = (c, T, r, p) if best is None or c < best[0] else best
    return best
def both(a, b): return lambda P: np.minimum(a(P), b(P))
LMG_BODY, ENE_BODY = ["rcv", "lower", "fore", "grip", "carry", "jacket", "sight", "rail"], ["shell", "lower", "fore", "grip"]
def solve_holds():
    """palm on the part itself; fingers and thumb also stay out of the rest of the gun while the part is still in it"""
    out = {}; BOX, COV, CELL = field("lmg_parts.py", ["box"]), field("lmg_parts.py", ["cover"]), field("energy_parts.py", ["cell"]); LB = field("lmg_parts.py", LMG_BODY); EB = field("energy_parts.py", ENE_BODY); a = math.radians(-38)
    for k, f, u, H, kw in (("box", BOX, both(field("lmg_parts.py", ["box", "belt", "rows"]), both(LB, COV)), frame((0, -1, .10), (1, 0, 0), (.075, -.112, -.130)), {}), ("cell", CELL, both(CELL, EB), frame((math.sin(a), -math.cos(a), .16), (math.cos(a), math.sin(a), 0), (.075, -.045, -.112)), dict(rolls=range(-12, 13, 6))),
                           ("cover", COV, both(COV, LB), frame((-1, -.10, 0), (0, 0, 1), (.085, -.135, .110)), dict(rolls=range(-18, 19, 6)))):
        c, H, r, p = lay(f, H, **kw); C = close(u, H, FLAT); C = thumb(f if k == "cell" else u, H, C); out[k] = (H, C, f, (r, p))
    return out
