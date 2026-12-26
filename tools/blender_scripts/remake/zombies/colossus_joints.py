# md: joint speed test of the Colossus clips, no skinning, so it is quick. args: <blend> <clip,clip | all> [first-last frame to list per joint]. Goal: elbow / knee under about 10 m/s, speed change under about 10 cm per frame
import bpy, math, os, time, numpy as np
from mathutils import Matrix, Vector
R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; bpy.ops.wm.open_mainfile(filepath=SCRIPT_ARGS[0])
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "colossus_parts.py", "colossus_rig.py", "colossus_motion.py", "colossus_clips.py"): exec(open(R_ + "zombies/" + f_, encoding="utf-8").read())
def joints(name):
    ts, ps, DS = build(name); C = FIGHT[name]; r = {"lift, push": dict(SOFT)} if FIGHT[name].get("soft") else {}; loop = bool(C.get("loop")); LM = {"elbow_L": ("FrontLower_L", 1), "elbow_R": ("FrontLower_R", 1), "knee_L": ("HindLower_L", 1), "knee_R": ("HindLower_R", 1), "wrist_L": ("Hand_L", 0), "wrist_R": ("Hand_R", 0), "ankle_L": ("Foot_L", 0), "ankle_R": ("Foot_R", 0)}; W = {}
    for j, (b, _) in LM.items():
        X = np.array([ap(D[b], HEADP[b]) for D in DS]); X = np.vstack([X, X[1:3]]) if loop else X; v = np.diff(X, axis=0); s = np.linalg.norm(v, axis=1); a = np.linalg.norm(np.diff(v, axis=0), axis=1); W[j] = (X, s, a); r[j] = "%4.1f m/s @%d, change %4.1f cm @%d" % (s.max() * 60, s.argmax(), a.max() * 100, a.argmax() + 1)
        bad = [k + 1 for k in range(len(a)) if a[k] > .10]; r[j] += " bad %s" % bad if bad else ""
    lens = {}; pen = (9, 0, ""); lim = (9, 0, "")
    for h, (kind, s, base) in LEG.items():
        q = "Upper_" + h[-1]; m = ("Front" if kind == "Front" else "Hind"); d = [np.linalg.norm(ap(D[h], HEADP[h]) - ap(D[m + q], HEADP[m + q])) for D in DS]; lens[h] = [round(float(min(d)), 2), int(np.argmin(d)), round(float(max(d)), 2), int(np.argmax(d))]
    for k in range(0, len(DS), 2):
        D = DS[k]; H = lambda b: ap(D[b], HEADP[b])
        for x in "LR":
            e, w = H("FrontLower_" + x), H("Hand_" + x); P = e + (w - e) * np.linspace(.12, .98, 14)[:, None]
            for b in ("Chest", "Spine", "Pelvis"): M = np.linalg.inv(D[b]); q = (P @ M[:3, :3].T + M[:3, 3]).astype(F); z = body0(q); own_ = {"Chest": q[:, 1] < .3, "Spine": (q[:, 1] > -.1) & (q[:, 1] < 1.1), "Pelvis": q[:, 1] > .8}[b]; z = np.where(own_, z, 9.); i = z.argmin(); pen = min(pen, (round(float(z[i]) - .17, 3), k, x + " " + b))
            for y in "LR":
                c, f = H("HindLower_" + y), H("Foot_" + y); u = np.linspace(0, 1, 24)[:, None]; g = np.linalg.norm((e + (w - e) * u)[:, None] - (c + (f - c) * u)[None], axis=2).min() - .29; lim = min(lim, (round(float(g), 3), k, x + y))
    r["shoulder-wrist length min @, max @"] = lens; r["forearm skin to body m"] = pen; r["forearm skin to shin m"] = lim
    if len(SCRIPT_ARGS) > 2:
        a, b = map(int, SCRIPT_ARGS[2].split("-"))
        for k in range(a, min(b, len(DS) - 1) + 1, 2): print("K", name, k, " ".join("%s %s %.1f" % (j, np.round(W[j][0][k], 2).tolist(), W[j][1][min(k, len(W[j][1]) - 1)] * 60) for j in SCRIPT_ARGS[3].split(",")), flush=True)
    return r
result = {n: joints(n) for n in (FIGHT if SCRIPT_ARGS[1] == "all" else SCRIPT_ARGS[1].split(","))}
for n, r in result.items(): print("==", n); [print("  ", k, v) for k, v in r.items()]
result = "ok"
