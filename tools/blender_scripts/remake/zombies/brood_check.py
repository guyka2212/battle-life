# md: checks of every Brood clip on the skinned model: feet, reach limits, joint speed, ground, stretched skin, parts passing through each other, clip ends. args: <blend> [clips,comma] [frame step for the mesh tests]
import bpy, math, os, time, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"; bpy.ops.wm.open_mainfile(filepath=SCRIPT_ARGS[0])
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "brood_parts.py", "brood_rig.py", "brood_motion.py", "brood_clips.py"): exec(open(R_ + f_, encoding="utf-8").read())
SEL = [n for n in (SCRIPT_ARGS[1].split(",") if len(SCRIPT_ARGS) > 1 and SCRIPT_ARGS[1] != "all" else CLIPS)]; SK = int(SCRIPT_ARGS[2]) if len(SCRIPT_ARGS) > 2 else 3
m = bpy.data.objects["SK_Zombie_Brood_LOD0"]; P = arr(m.data, "vertices", "co", 3).astype(float); P4 = np.c_[P, np.ones(len(P))]; gn = [g.name for g in m.vertex_groups]; W = np.zeros((len(P), len(gn)))
for v in m.data.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
E = arr(m.data, "edges", "vertices", 2, np.int32); L0 = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1); own = np.array(gn)[W.argmax(1)]; T3 = np.array([p.vertices[:] for p in m.data.polygons]); G = own[T3[:, 0]]; EP_ = {n: (n[:2] + n[-2:] if n[:3] == "Leg" else n) for n in gn}
def skin(D): o = np.zeros((len(P), 3)); [np.add(o, W[:, i:i + 1] * (P4 @ (D[n] @ IRS[n]).T)[:, :3], out=o) for i, n in enumerate(gn) if W[:, i].any()]; return o
_s = open(R_ + "colossus_checklib.py", encoding="utf-8").read(); _i = _s.index("def joint_speed("); exec(_s[_i:_s.index("def check(", _i)])
AG = {"armR": ("LowerArm_R", "Hand_R") + tuple(n for n in gn if n[:6] == "Finger" and n[-1] == "R"), "armL": ("LowerArm_L", "Hand_L", "Blade_L") + tuple(n for n in gn if n[:6] == "Finger" and n[-1] == "L"), "skirt": ("Skirt_F", "Skirt_L", "Skirt_R"), "sac": ("Sac_1", "Sac_2"), "body": ("Hips", "Spine", "Chest", "Belly", "Neck", "Head", "Jaw"), "thighs": tuple("Leg_%s_1" % n for n in LEGS)}
for n in LEGS: AG["leg " + n] = ("Leg_%s_2" % n, "Leg_%s_3" % n)
ks = list(AG); FA = {k: T3[np.isin(G, AG[k])] for k in ks}; PR = [(a, b) for i, a in enumerate(ks) for b in ks[i + 1:] if "leg " in a + b or "arm" in a]; PR = [(a, b) for a, b in PR if not (a == "thighs" and b[:4] == "leg ")]
def hits(v): B = {q: BVHTree.FromPolygons(v.tolist(), FA[q].tolist()) for q in ks}; return {(a, b): len(B[a].overlap(B[b])) for a, b in PR}
result = {}; base = hits(skin(solve(R0)))
for name in SEL:
    C = CLIPS[name]; OVER.clear(); FOLD.clear(); ts, ps, DS = build(name); r = dict(over=[len(OVER), max([(x[1], x[0]) for x in OVER] + [(0, "")])], fold=[len(FOLD), min([(x[1], x[0]) for x in FOLD] + [(9, "")])]); slip = 0; old = {}
    for t, D in zip(ts, DS):
        on = C["plant"](t); y = C["yaw"](t) if "yaw" in C else 0
        for n in LEGS:
            if n not in on: old.pop(n, None); continue
            e = ap(D["Leg_%s_3" % n], LEGS[n][3]) - (0, C["dist"](t) if "dist" in C else 0, 0); e = rot((0, 0, 1), y) @ e if y else e; old.setdefault(n, e); s_ = float(np.linalg.norm(e - old[n]))
            if s_ > slip: slip = s_; r["slip_at"] = [n, round(t, 2)]
    r["slip_mm"] = round(slip * 1000, 1); lo, st_, ov, low_ = (9,), (0,), {}, {}
    for k in range(0, len(DS), SK):
        v = skin(DS[k]); i = v[:, 2].argmin(); lo = min(lo, (round(float(v[i, 2]), 3), k, str(own[i]))); [low_.__setitem__(q_, min(low_.get(q_, 9), round(float(v[np.unique(FA[q_]), 2].min()), 2))) for q_ in ("body", "sac", "armR", "armL", "skirt")]; x = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1); y = x / np.maximum(L0, .012); j = y.argmax(); st_ = max(st_, (round(float(y[j]), 2), k, str(own[E[j, 0]]), str(own[E[j, 1]]), int((y > 2.2).sum())))
        for q, c in hits(v).items():
            if c > base[q] + 2: o = ov.setdefault("%s x %s" % q, [0, 0, []]); o[0] = max(o[0], c); o[1] += 1; o[2].append(k)
    r.update(lowest=lo, low=low_, stretch=st_, through={q: [o[0], o[1], o[2][0], o[2][-1]] for q, o in ov.items()}); Dj = DS + DS[1:4] if C.get("loop") else DS; js = joint_speed(Dj, ["Leg_%s_2" % n for n in LEGS] + ["LowerArm_R", "LowerArm_L", "Head", "Sac_2"], HEADP); r["fast joints"] = {b: [o[0], o[1], o[2][:3], len(o[2])] for b, o in js.items() if o[2]}; r["fastest, change"] = [max(o[0] for o in js.values()), max(o[1] for o in js.values())]
    an = joint_speed(Dj, ["Leg_%s_3" % n for n in LEGS], HEADP); hd = joint_speed(Dj, ["Hand_R", "Hand_L"], HEADP); r["hands"] = [max(o[0] for o in hd.values()), max(o[1] for o in hd.values())]; r["ankles"] = [max(o[0] for o in an.values()), max(o[1] for o in an.values())]
    d = lambda A, B: [round(1000 * max(float(np.linalg.norm(A[n][0] - B[n][0])) for n in A), 2), round(max(2 * math.degrees(math.acos(min(1, abs(float(A[n][1].dot(B[n][1])))))) for n in A), 2)]; K0 = trs(solve(R0)); C0S = trs(solve(springs([CLIPS["Charge_Loop"]["f"](k / FPS) for k in range(round(CT * FPS) + 1)], CLIPS["Charge_Loop"])[0])); r["start, end off (mm, deg)"] = d(trs(DS[0]), trs(DS[-1])) if C.get("loop") else [d(trs(DS[0]), C0S if C.get("free_start") else K0), None if C.get("hold_end") else d(trs(DS[-1]), C0S if C.get("free_end") else K0)]
    if name in ("Club_Smash", "Blade_Stab", "Charge_Loop", "Charge_Wall", "Death"):
        z = {}
        for k in range(0, len(DS), 2): v = skin(DS[k]); z[k] = [round(float(-v[:, 1].min()), 2), round(float(v[:, 2].max()), 2), np.round(v[np.isin(own, ("Hand_R", "Finger1_2_R", "Finger2_2_R", "Finger3_2_R"))].mean(0), 2).tolist(), np.round(v[np.isin(own, ("Blade_L",))][v[np.isin(own, ("Blade_L",)), 1].argmin()], 2).tolist()]
        r["reach, top, club, blade tip"] = {k: z[k] for k in list(z)[::12] + [56, 62, 64, 70] if k in z}
    if name == "Blade_Stab":
        VS = {k: skin(DS[k]) for k in range(46, 90, 2)}; r["openings"] = {}
        for nm, (x1, z0, z1) in dict(door=(.75, 0, 2.4), window=(.8, 1., 2.2)).items():
            ok = []
            for w in np.arange(.8, 2.4, .05):
                b = (0., 0, "")
                for k, v in VS.items():
                    q = np.where((-v[:, 1] > w) & (-v[:, 1] < w + .4))[0]
                    if len(q): g = np.maximum(np.maximum(np.abs(v[q, 0]) - x1, z0 - v[q, 2]), v[q, 2] - z1); i = g.argmax(); b = max(b, (round(float(g[i]), 2), k, str(own[q[i]])))
                ok.append((round(float(w), 2), *b))
            r["openings"][nm] = ok
        v = VS[70]; r["in the room at frame 70, y and z range of the blade"] = [np.round(v[own == "Blade_L"].min(0), 2).tolist(), np.round(v[own == "Blade_L"].max(0), 2).tolist()]; r["foremost by part"] = {q_: round(float(-v[np.unique(FA[q_]), 1].min()), 2) for q_ in FA}
    result[name] = r; print("CLIP", name, r, flush=True)
