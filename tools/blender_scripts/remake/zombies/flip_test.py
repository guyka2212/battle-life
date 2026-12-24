# md remake: how many triangles turn inside out in the clips, for different arm-hole blends. args: <staging folder>
import bpy, re
ROOT = r"C:/Users/User/Documents/battle life/battle lifebattle life/"; D = ROOT + "tools/blender_scripts/remake/zombies/"; ST = SCRIPT_ARGS[0]
for f in ("zsdf.py", "walker_skin.py", "walker_head.py", "garments.py", "walker_parts.py"): exec(open(D + f, encoding="utf-8").read())
src = open(D + "build_walker.py", encoding="utf-8").read(); wsrc = src[src.index("def weights(P):"):src.index("def skin_(")]
bpy.ops.import_scene.fbx(filepath=ROOT + "Assets/_BattleLife/Art/Animations/SK_Zombie_Walker_Anims.fbx", use_anim=True); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); BN = [b.name for b in rig.data.bones]; BNS = BN; MATS = []
for a in [a for a in bpy.data.actions if "A_Zombie" in a.name]:
    rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]
    for fr in range(int(a.frame_range[0]), int(a.frame_range[1]) + 1, 3): bpy.context.scene.frame_set(fr); MATS.append((a.name.split("_")[-1], fr, np.stack([np.array(rig.matrix_world @ rig.pose.bones[b].matrix @ rig.data.bones[b].matrix_local.inverted() @ rig.matrix_world.inverted()) for b in BN]).astype(np.float64)))
with bpy.data.libraries.load(ST + "/SK_Zombie_Walker_v2.blend") as (s, d): d.objects = [n for n in s.objects if n in ("ZP_WorkShirt", "ZP_Body", "ZP_Trousers", "ZP_Undershirt")]
result = {}
def arr3(me): a = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get("co", a); return a.reshape(-1, 3)
exec(wsrc)
def smooth(A, v, t, n, pin=None):
    key = np.unique(np.round(v, 5), axis=0, return_inverse=True)[1].ravel(); m = key.max() + 1; e = np.unique(np.sort(key[np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])], 1), axis=0); e = e[e[:, 0] != e[:, 1]]; X = np.zeros((m, A.shape[1])); X[key] = A; ln = np.zeros((m, 3)); ln[key] = v; w = 1 / np.maximum(np.linalg.norm(ln[e[:, 0]] - ln[e[:, 1]], axis=1), .002); dg = np.bincount(e.ravel(), np.repeat(w, 2), m)
    for _ in range(n): Y = np.zeros_like(X); np.add.at(Y, e[:, 0], X[e[:, 1]] * w[:, None]); np.add.at(Y, e[:, 1], X[e[:, 0]] * w[:, None]); X = .5 * X + .5 * Y / np.maximum(dg, 1e-9)[:, None]
    return X[key]
o = next(o for o in d.objects if "WorkShirt" in o.name); me = o.data; me.calc_loop_triangles(); v = arr3(me); t = np.array([l.vertices[:] for l in me.loop_triangles]); w = weights(v); A0 = np.stack([w[b] for b in BN], 1); A0 /= A0.sum(1, keepdims=True); n0 = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); hv = np.c_[v, np.ones(len(v))]
def score(A):
    th = np.sort(A, 1)[:, -4][:, None]; A = np.where((A >= th) & (A > .02), A, 0); A = A / A.sum(1, keepdims=True); wor = tot = 0; per = {}; hit = np.zeros(len(t))
    for nm, fr, M in MATS:
        B = np.einsum("vb,bij->vij", A, M); p = np.einsum("vij,vj->vi", B, hv)[:, :3]; n1 = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); nn = np.einsum("tij,tj->ti", B[t].mean(1)[:, :3, :3], n0); c = ((n1 * nn).sum(1) < 0) & (np.linalg.norm(n1, axis=1) > 2e-6); hit += c; wor = max(wor, int(c.sum())); tot += float(np.linalg.norm(n1, axis=1)[c].sum() / 2 * 1e4)
    c = v[t].mean(1); k = hit > 0; return [wor, round(tot / len(MATS), 1), [np.round(c[k & s_].mean(0), 2).tolist() + [int((k & s_).sum())] for s_ in (c[:, 0] > 0, c[:, 0] < 0) if (k & s_).any()]]
result["now"] = score(A0)
for n in (5, 15, 40, 100): result["smooth%d" % n] = score(smooth(A0, v, t, n))
