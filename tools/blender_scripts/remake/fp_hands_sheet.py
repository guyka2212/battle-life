# md remake: review of the first-person left-hand pass. args: <out folder> <old anims fbx> <new anims fbx> <job,job> [tile height] [samples]
#   jobs: hold (per gun: old row, new row; view, front, near side, far side, below), stroke (A_FP_Shotgun_Fire with the pump moved by the JSON next to the new fbx), reload (new clips, view), gaps (finger gaps to the real gun meshes, every long gun, old and new)
A0 = list(SCRIPT_ARGS); FP_LIB = 1; JB = A0[3].split(","); FD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; SCRIPT_ARGS = [A0[0] + "/x.png", "", "", "", "", A0[4] if len(A0) > 4 else "300", A0[5] if len(A0) > 5 else "10", "1"]
exec(open(FD + "fp_view.py", encoding="utf-8").read())
import json, numpy as np
from mathutils.bvhtree import BVHTree
NUDGE["Rifle"] = NUDGE["Shotgun"] = (0, .02, .05); AR_ = {"old": FP(FD + "final", A0[1], "Recruit"), "new": FP(A0[2].rsplit("/", 1)[0], A0[2], "Recruit")}
def act(k):
    for n, a in AR_.items():
        a.me.hide_render = n != k
        if n != k:
            for v in a.guns.values():
                for o in v: o.hide_render = True
    return AR_[k]
def gmat(a, g, c, f): a.pose(c, f); M = a.gun(g, c, f); l, q, _ = M.decompose(); return Matrix.Translation(l) @ q.to_matrix().to_4x4() @ Matrix.Rotation(-math.pi / 2, 4, 'X')
def cl(GM, p, d, size):
    T = GM @ Vector(p); d = (GM.to_3x3() @ Vector(d)).normalized(); x = (GM.to_3x3() @ Vector((0, 0, 1))).cross(d).normalized(); R_ = Matrix((x, d.cross(x), d)).transposed().to_4x4(); R_.translation = T + d * .5; cam.matrix_world = R_; cam.data.angle_y = 2 * math.atan(size / 2 / .5); cam.data.clip_start = .12; im = render(TH, 1.); cam.data.clip_start = .01; return im
def cs(g): return CSET.get(g, "Rifle")
Y_ = {"Shotgun": -.36, "AssaultRifle": -.32, "Sniper": -.32}
if "hold" in JB:
    rows = []
    for g, ks in (("Shotgun", ("old", "new")), ("AssaultRifle", ("old", "new")), ("Sniper", ("old", "new"))):
        for k in ks:
            a = act(k); c = "A_FP_%s_Idle" % cs(g); a.col(g, "Idle:0"); r = [render(TH, 1.6)]; GM = gmat(a, g, c, 0)
            for d in ((.45, -1, .15), (1, -.15, .15), (-1, -.15, .1), (.2, .2, -1)): r.append(cl(GM, (0, Y_[g], 0), d, .24))
            rows.append(r)
    grid(rows, "fp_hands_old_new.png")
if "stroke" in JB:
    a = act("new"); T_ = json.load(open(A0[2].rsplit(".", 1)[0] + ".json"))["clips"]["A_FP_Shotgun_Fire"]["pump_mm"]; r1, r2 = [], []
    for f in ((0, 2, 4, 6, 8, 10) if len(T_) < 20 else (0, 4, 8, 14, 20, 28)):
        k_ = f // 2; a.col("Shotgun", "Fire:%d" % k_); GM = gmat(a, "Shotgun", "A_FP_Shotgun_Fire", k_); pu = next(o for o in a.guns["Shotgun"] if o.name.split(".")[0].endswith("_Pump")); pu.matrix_world = Matrix.Translation(GM.to_3x3() @ Vector((0, T_[f] / 1000, 0))) @ pu.matrix_world; bpy.context.view_layer.update(); c0 = cam.matrix_world.copy(); r1.append(render(TH, 1.6)); r2.append(cl(GM, (0, -.32, 0), (1, -.15, .1), .30))
    grid([[x for x in r1[:3]], [x for x in r1[3:]], r2[:3], r2[3:]], "fp_shotgun_pump_stroke.png")
if "reload" in JB:
    rows = []; a = act("new")
    for g in ("Shotgun", "AssaultRifle", "Sniper"): rows.append([(a.col(g, "Reload:%d" % f), render(TH, 1.5))[1] for f in (2, 4, 8, 14, 40, 48, 54, 58)])
    grid(rows, "fp_reload_hand_off_and_on.png")
if "gaps" in JB:
    SG_ = ["Hand"] + [f + s for f in ("Thumb", "Index", "Middle", "Ring", "Pinky") for s in ("Proximal", "Intermediate", "Distal")]
    for g in ("Shotgun", "AssaultRifle", "Sniper", "LMG", "EnergyRifle", "SMG"):
        for k in ("old", "new"):
            a = act(k); a.pose("A_FP_%s_Idle" % cs(g), 0); a.gun(g, "A_FP_%s_Idle" % cs(g), 0); bpy.context.view_layer.update(); V_, T3 = [], []
            for o in a.guns[g]:
                if o.type == 'MESH': o.data.calc_loop_triangles(); b = len(V_); V_ += [o.matrix_world @ v.co for v in o.data.vertices]; T3 += [[b + i for i in t.vertices] for t in o.data.loop_triangles]
            bv = BVHTree.FromPolygons(V_, T3); dg = bpy.context.evaluated_depsgraph_get(); e = a.me.evaluated_get(dg); m = e.to_mesh(); vg = {i: v.name for i, v in enumerate(a.me.vertex_groups)}; out = {}
            for v, v0 in zip(m.vertices, a.me.data.vertices):
                if not len(v0.groups): continue
                n = vg[max(v0.groups, key=lambda q: q.weight).group]
                if not n.startswith("Left") or n[4:] not in SG_: continue
                p = a.me.matrix_world @ v.co; q, nn, i, d = bv.find_nearest(p); s_ = -1 if (p - q).dot(nn) < 0 else 1; out[n[4:]] = min(out.get(n[4:], 99), s_ * d * 1000)
            e.to_mesh_clear(); result[g + " " + k] = {n: round(out[n], 1) for n in SG_ if n in out}
