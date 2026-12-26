# md: the measurements themselves
_m = bpy.data.objects["SK_Zombie_Colossus_LOD0"]; _P = arr(_m.data, "vertices", "co", 3).astype(float); _P4 = np.c_[_P, np.ones(len(_P))]; _gn = [g.name for g in _m.vertex_groups]; _W = {n: np.zeros(len(_P)) for n in _gn}
for _v in _m.data.vertices:
    for _g in _v.groups: _W[_gn[_g.group]][_v.index] = _g.weight
def skin(D): out = np.zeros((len(_P), 3)); [np.add(out, w[:, None] * (_P4 @ D[n].T)[:, :3], out=out) for n, w in _W.items() if w.any()]; return out
_own = np.array(_gn)[np.stack([_W[n] for n in _gn], 1).argmax(1)]; _E = arr(_m.data, "edges", "vertices", 2, np.int32); _EL = np.linalg.norm(_P[_E[:, 0]] - _P[_E[:, 1]], axis=1)
def segd(a, b, c, d):
    s = np.linspace(0, 1, 24)[:, None]; return float(np.linalg.norm((a + (b - a) * s)[:, None] - (c + (d - c) * s)[None], axis=2).min())
def joint_speed(DS, joints, heads, fps=60, lim_v=10., lim_a=.10):
    """top speed (m/s) and biggest speed change per frame (cm) of each joint, with the frames over the limits; for every monster rig"""
    o = {}
    for b in joints:
        X = np.array([ap(D[b], heads[b]) for D in DS]); v = np.diff(X, axis=0); s = np.linalg.norm(v, axis=1); a = np.linalg.norm(np.diff(v, axis=0), axis=1); o[b] = [round(float(s.max() * fps), 1), round(float(a.max() * 100), 1), sorted(set((np.where(s * fps > lim_v)[0]).tolist() + (np.where(a > lim_a)[0] + 1).tolist()))]
    return o
def check(name, ts, ps, DS):
    C = FIGHT[name]; r = {}; OVER.clear(); FOLD.clear(); ang = []
    worst = (9, 0, "")
    for k, p in enumerate(ps):
        a0 = len(FOLD); solve(p); worst = min([worst] + [(round(x[1], 3), k, x[0]) for x in FOLD[a0:]])
    r["over/fold"] = [len(OVER), len(FOLD), max([x[1] for x in OVER] + [0]), worst]; lo = (9, 0, ""); st_ = (0, 0, "")
    for k in range(0, len(DS), 3):
        v = skin(DS[k]); i = v[:, 2].argmin(); lo = min(lo, (round(float(v[i, 2]), 3), k, str(_own[i]))); e = np.linalg.norm(v[_E[:, 0]] - v[_E[:, 1]], axis=1); x = (e - _EL) * (~np.char.startswith(_own[_E[:, 0]].astype(str), "Worm")); j = x.argmax(); st_ = max(st_, (round(float(x[j]), 3), k, str(_own[_E[j, 0]])))
    if name in ("Death", "Body_Drop", "Stagger", "Entrance"): jm = np.isin(_own, ["Jaw", "Head"]); r["lowest head/jaw vertex"] = min((round(float(skin(D)[jm, 2].min()), 3), k * 6) for k, D in enumerate(DS[::6])); r["head/jaw at the end"] = round(float(skin(DS[-1])[jm, 2].min()), 3)
    r["lowest vertex"] = lo; r["longest edge stretch"] = st_; slip = 0.; V = C.get("speed", 0.); Y = C.get("yaw")
    for h in ALLF:
        tips = [A3(c[-1]) for c in DIG[h]]; old = None
        for k, t in enumerate(ts):
            on = h in C["plant"](t)
            if not on: old = None; continue
            q = np.array([ap(DS[k][h], x) for x in tips]); q[:, 1] -= V * t
            if Y: q = q @ rot((0, 0, 1), Y(t)).T
            if old is None: old = q
            slip = max(slip, float(np.linalg.norm(q - old, axis=1).max()))
    r["slip of planted fingertips mm"] = round(slip * 1000, 1); arms = (9, 0)
    for k in range(0, len(DS), 2):
        s = {(n, x): [ap(DS[k][n + x], HEADP[n + x]) for n in ("FrontUpper_", "FrontLower_", "Hand_", "HindUpper_", "HindLower_", "Foot_")] for x in "LR" for n in [""]} if 0 else {x: {n: ap(DS[k][n + x], HEADP[n + x]) for n in ("FrontUpper_", "FrontLower_", "Hand_", "HindUpper_", "HindLower_", "Foot_")} for x in "LR"}; L, R = s["L"], s["R"]
        d = min(segd(L["FrontLower_"], L["Hand_"], R["FrontLower_"], R["Hand_"]), *[segd(z["FrontLower_"], z["Hand_"], z["HindLower_"], z["Foot_"]) for z in (L, R)]); arms = min(arms, (round(d, 2), k))
    r["elbows, knees: m/s, change cm, frames over 10 m/s or 10 cm"] = joint_speed(DS, ("FrontLower_L", "FrontLower_R", "HindLower_L", "HindLower_R"), HEADP)
    r["closest limbs m (centre lines)"] = arms; H_ = lambda k, b: ap(DS[k][b], HEADP[b]); j = [(np.linalg.norm(H_(k, b) - 2 * H_(k - 1, b) + H_(k - 2, b)), k, b) for k in range(2, len(DS)) for b in ("Chest", "Head", "Pelvis")]; r["biggest body jerk mm"] = [round(1000 * float(max(j)[0]), 1), max(j)[1], max(j)[2]]
    if name == "Reach_In":
        VS = [skin(DS[k]) for k in range(48, 156, 2)]; r["openings"] = {}
        for nm, (x1, z0, z1) in dict(door=(.75, 0, 2.4), window=(.8, 1., 2.2)).items():
            ok = []
            for w in np.arange(4.0, 6.0, .05):
                b = 0.
                for v in VS: m = (-v[:, 1] > w) & (-v[:, 1] < w + .4); q = v[m]; b = max(b, *( [float((np.abs(q[:, 0]) - x1).max()), float((z0 - q[:, 2]).max()), float((q[:, 2] - z1).max())] if len(q) else [0.]))
                ok.append((round(float(w), 2), round(b, 2)))
            r[nm + " at 4.6: worst x,low,high (over by, frame)"] = [max((round(float(f(v[(-v[:, 1] > 4.6) & (-v[:, 1] < 5.0)]).max()), 2), 48 + 2 * i) for i, v in enumerate(VS) if ((-v[:, 1] > 4.6) & (-v[:, 1] < 5.0)).any()) for f in (lambda q: np.abs(q[:, 0]) - x1, lambda q: z0 - q[:, 2], lambda q: q[:, 2] - z1)]
            r["openings"][nm] = dict(clear=[w for w, b in ok if b <= .0], least=min(ok, key=lambda x: x[1]))
        v = np.concatenate([skin(DS[k]) for k in range(74, 119, 3)]); r["reach_fwd_m, side"] = [round(float((-v[:, 1]).max()), 2), round(float(np.abs(v[-v[:, 1] > 6.3][:, 0]).max()), 2)]
    if name == "Entrance":
        b = (0, 0, "")
        for k in range(0, len(DS), 3):
            v = skin(DS[k]); m = (v[:, 1] > WALL_Y) & (v[:, 1] < WALL_Y + 1) & (v[:, 2] < 8) & (v[:, 2] > 0)
            if m.any(): q = v[m]; d = np.minimum(np.minimum(q[:, 1] - WALL_Y, WALL_Y + 1 - q[:, 1]), 8 - q[:, 2]); i = d.argmax(); b = max(b, (round(float(d[i]), 2), k, str(_own[m][i])))
        r["deepest in the wall (m, frame)"] = b
    if "worms" in C:
        g = [(*worm_clear(D["_lines"], p.get("jaw", 0)), min(rim_gap(l, i) for i, l in enumerate(D["_lines"])), k) for k, (D, p) in enumerate(zip(DS, ps)) if k % 4 == 0]; r["worm gaps cm skull jaw worm hole (frame)"] = [(round(100 * min(g, key=lambda x: x[j])[j], 1), min(g, key=lambda x: x[j])[4]) for j in range(4)]
    A, B = trs(DS[0]), trs(DS[-1]); r["ends match m,deg"] = [round(x, 3) for x in (max(float(np.linalg.norm(A[n][0] - B[n][0])) for n in A), max(2 * math.degrees(math.acos(min(1, abs(float(A[n][1].dot(B[n][1])))))) for n in A))] if not (C.get("hold_end") or C.get("free_start")) else None
    return r
