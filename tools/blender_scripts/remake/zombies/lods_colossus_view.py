# md: Colossus LODs side by side, read back from the FBX (so what Unity gets). args: <folder with .blend + .fbx> <out.jpg> [width]
#   rows: poses, columns LOD0 LOD1 LOD2; last two rows: head close up, and the size each LOD has on screen at its distance (18 m, 40 m). Also counts edges stretched over 2x per LOD
import bpy, math, os, numpy as np
from mathutils import Matrix, Vector
R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; FD, OUT = SCRIPT_ARGS[:2]; WD_ = int(SCRIPT_ARGS[2]) if len(SCRIPT_ARGS) > 2 else 560; N_ = "SK_Zombie_Colossus"
bpy.ops.wm.open_mainfile(filepath=FD + "/" + N_ + ".blend"); sc = bpy.context.scene; RIG = bpy.data.objects[N_ + "_Rig"]; RIG.animation_data_clear()
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "colossus_parts.py", "colossus_rig.py", "colossus_motion.py", "colossus_clips.py", "colossus_stage.py"): exec(open(R_ + "zombies/" + f_, encoding="utf-8").read())
FLOOR_ = stage(); V_L = [bpy.data.objects["%s_LOD%d" % (N_, i)] for i in range(3)]; result = {}; before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=FD + "/" + N_ + ".fbx"); nw = [o for o in bpy.data.objects if o not in before]; result["fbx meshes"] = {o.name: [len(o.data.polygons), len(o.vertex_groups)] for o in nw if o.type == 'MESH'}; result["fbx bones"] = [len(o.data.bones) for o in nw if o.type == 'ARMATURE']; [bpy.data.objects.remove(o, do_unlink=True) for o in nw]
def at(n, f):
    if n == "Idle": D = solve(idle(f / 60)); [ride(i, loop_line(i, f / 60), D) for i in range(5)]; return D
    if n == "Worm_Strike": D = solve(strike(f / 60)); ls = strike_lines(f / 60, D); [ride(i, ls[i], D) for i in range(5)]; return D
    return build(n)[2][f]
PO_ = {("Idle", 0): at("Idle", 0), ("Worm_Strike", 90): at("Worm_Strike", 90), ("Reach_In", 100): at("Reach_In", 100), ("Death", 300): at("Death", 300)}; st_ = {}
for o in V_L:
    P = arr(o.data, "vertices", "co", 3); E_ = arr(o.data, "edges", "vertices", 2, np.int32); L = np.linalg.norm(P[E_[:, 0]] - P[E_[:, 1]], axis=1); gn = [g.name for g in o.vertex_groups]; X = np.zeros((len(P), len(gn)))
    for v in o.data.vertices:
        for g in v.groups: X[v.index, g.group] = g.weight
    P4 = np.c_[P, np.ones(len(P))]
    for k, D in PO_.items(): v = sum(X[:, j][:, None] * (P4 @ D[n].T)[:, :3] for j, n in enumerate(gn) if X[:, j].any()); x = np.linalg.norm(v[E_[:, 0]] - v[E_[:, 1]], axis=1) / np.maximum(L, 1e-5); x[L < .02] = 1; st_["%s %s%d" % (o.name[-4:], *k)] = [round(float(x.max()), 1), int((x > 2).sum())]
result["edge stretch max, over 2x"] = st_; T_ = OUT + "_t.png"; sc.render.image_settings.file_format = 'PNG'
def snap(L, K, y, p, c, d, fov, w, h):
    for i, o in enumerate(V_L): o.hide_render = i != L; o.hide_set(False)
    apply(trs(K)); sc.render.resolution_x, sc.render.resolution_y = w, h; y, p = math.radians(y), math.radians(p); T = Vector(c); look(T + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * d, T, fov); light(math.degrees(y)); sc.render.filepath = T_; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(T_, check_existing=False); a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)
H_ = int(WD_ * .72); rows = []
for (n, f), D in PO_.items(): rows.append(np.concatenate([snap(L, D, -42, 8, (0, -1.0 if n != "Idle" else 0, 2.2), 14, 38, WD_, H_) for L in range(3)], 1))
rows.append(np.concatenate([snap(L, PO_[("Idle", 0)], -20, 4, (0, -1.8, 3.1), 4.2, 38, WD_, H_) for L in range(3)], 1))
rows.append(np.concatenate([snap(a, PO_[("Idle", 0)], -42, 3, (0, 0, 2.2), d, 80 * WD_ / 1920, WD_, H_) for a, d in ((0, 18), (1, 18), (2, 40))], 1))      # 1:1 pixels of a 1920 wide game picture with an 80 degree view: LOD0 and LOD1 at 18 m, LOD2 at 40 m
# ---- does the switch show? same pose, same camera, 1:1 game pixels, both LODs: changed outline (% of the giant's own pixels) and mean colour change (0-255) inside the shared outline
sc.render.film_transparent = True; FLOOR_.hide_render = True; jw, wk = {}, build("Walk")[2]; pr = []
for a, b, d in ((0, 1, 18), (1, 2, 40)):
    for nm, D in [("Idle%d" % f, at("Idle", f)) for f in (0, 90, 260)] + [("Walk%d" % f, wk[f]) for f in (0, 50, 110, 170)]:
        for yw in (-42, 90):
            A_, B_ = [snap(L, D, yw, 3, (0, 0, 2.2), d, 80 * 900 / 1920, 900, 700) for L in (a, b)]; ma, mb = A_[..., 3] > .5, B_[..., 3] > .5; both = ma & mb; e = (ma ^ mb); thick = e.copy(); [thick.__iand__(np.roll(e, sh, ax)) for ax in (0, 1) for sh in (1, -1)]; glow = lambda q, m: int(((q[..., 0] > .8) & (q[..., 0] - q[..., 2] > .3) & m).sum())
            jw["LOD%d-%d %s view %d" % (a, b, nm, yw)] = dict(outline_pct=round(100 * float(e.sum() / ma.sum()), 1), blobs_over_2px=int(thick.sum()), colour=round(255 * float(np.abs(A_[both][:, :3] - B_[both][:, :3]).mean()), 1), brightness=round(255 * float((B_[both][:, :3] - A_[both][:, :3]).mean()), 1), glow_px=[glow(A_, ma), glow(B_, mb)])
            if yw == -42 and nm in ("Idle0", "Walk50"):
                k = 560 if a == 0 else 280; c = (slice(350 - k // 2, 350 + k // 2), slice(450 - k // 2, 450 + k // 2)); bgc = np.array([.36, .43, .50, 1], np.float32); q_ = [np.kron(bgc * (1 - x[c][..., 3:]) + x[c] * x[c][..., 3:], np.ones((560 // k, 560 // k, 1), np.float32)) for x in (A_, B_)]; pr.append(np.concatenate(q_, 1))
result["switch"] = jw; g_ = np.concatenate([np.concatenate(pr[:2], 1), np.concatenate(pr[2:], 1)][::-1], 0); g_[..., 3] = 1; im = bpy.data.images.new("j", g_.shape[1], g_.shape[0]); im.pixels.foreach_set(g_.astype(np.float32).ravel()); im.filepath_raw = OUT.replace(".jpg", "_switch.jpg"); im.file_format = 'JPEG'; im.save()
os.remove(T_); A = np.concatenate([np.pad(r, ((4, 0), (0, 0), (0, 0))) for r in rows][::-1], 0); A[..., 3] = 1; im = bpy.data.images.new("g", A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = OUT; im.file_format = 'JPEG'; im.save(); result["sheet"] = A.shape[:2]
