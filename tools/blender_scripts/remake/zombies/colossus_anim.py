# md: Colossus clips -> SK_Zombie_Colossus_Anims.fbx + .json. args: <folder with SK_Zombie_Colossus.blend>. Staging only.
import bpy, math, os, json, time, numpy as np
from mathutils import Matrix, Vector
R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; OUTD = SCRIPT_ARGS[0]; N_ = "SK_Zombie_Colossus"; assert "Assets" not in OUTD; T0 = time.time()
bpy.ops.wm.open_mainfile(filepath=OUTD + "/" + N_ + ".blend"); sc = bpy.context.scene; vl = bpy.context.view_layer; rig = bpy.data.objects[N_ + "_Rig"]
if rig.animation_data:                                                                        # a second run on the same file starts clean: no old clips, rest pose
    [rig.animation_data.nla_tracks.remove(t) for t in list(rig.animation_data.nla_tracks)]; rig.animation_data_clear()
[bpy.data.actions.remove(a) for a in list(bpy.data.actions)]
for b_ in rig.pose.bones: b_.matrix_basis.identity()
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "colossus_parts.py", "colossus_rig.py", "colossus_motion.py", "colossus_clips.py", "../fbx_takes.py"): exec(open(R_ + "zombies/" + f_, encoding="utf-8").read())
result = {}; bad = []; nl = [loop_line(i, 0.) for i in range(5)]; NEU = worm_keys(nl); CL = {}
def clip(name, secs, f, meta): CL[name] = dict(n=round(secs * FPS), keys=[f(k / FPS) for k in range(round(secs * FPS) + 1)], meta=meta)
# ---- the clips
def f_loop(t): return worm_keys([loop_line(i, t) for i in range(5)])
def f_idle(t): return trs(pose(idle(t), nl))
STR = []
def f_strike(t): p = strike(t); D = solve(p); ls = strike_lines(t, D); [ride(i, ls[i], D) for i in range(5)]; STR.append((t, p, D, ls)); return trs(D)
OVER.clear(); FOLD.clear(); clip("Worm_Loop", TL, f_loop, {}); clip("Idle", IDLE_T, f_idle, {}); clip("Worm_Strike", STRIKE_T, f_strike, {}); result["legs over-reached, over-folded"] = [len(OVER), len(FOLD)]
def diff(A, B): return max(float(np.linalg.norm(A[n][0] - B[n][0])) for n in A), max(2 * math.degrees(math.acos(min(1, abs(float(A[n][1].dot(B[n][1])))))) for n in A)
result["loop closes (m, deg)"] = {n: [round(x, 5) for x in diff(CL[n]["keys"][0], CL[n]["keys"][-1])] for n in ("Worm_Loop", "Idle")}; result["strike starts/ends on idle frame 0"] = [[round(x, 5) for x in diff(CL["Worm_Strike"]["keys"][k], CL["Idle"]["keys"][0])] for k in (0, -1)]
OWNW = {}
def contacts(C, n):
    o = {}
    for h in ALLF:
        on = [h in C["plant"](k / FPS) for k in range(n + 1)]; r = []; a = None
        for k, v in enumerate(on + [False]):
            if v and a is None: a = k
            if not v and a is not None: r.append([a, k - 1]); a = None
        o[h] = r
    return o
for n in FIGHT:
    C = FIGHT[n]; ts, ps, DS = build(n); m = dict(loop=bool(C.get("loop")), worm_layer="fade out, the clip moves the worms itself" + (" (use 0.08 s for this one)" if n == "Hit" else "") + ("; stays off" if n == "Death" else "") if "worms" in C else "stays on"); m.update(C["meta"]); m["on_the_ground_frames"] = contacts(C, len(DS) - 1)
    CL[n] = dict(n=len(DS) - 1, keys=[trs(D) for D in DS], meta=m); print("BUILT", n, flush=True)
# ---- worms against skull, jaw, each other - every frame
def gaps(seq): g = np.array(seq); return dict(skull_cm=round(100 * float(g[:, 0].min()), 1), jaw_cm=round(100 * float(g[:, 1].min()), 1), other_worm_cm=round(100 * float(g[:, 2].min()), 1), hole_wall_cm=round(100 * float(g[:, 3].min()), 1))
def gap(ls, jaw=14.): return (*worm_clear(ls, jaw), min(rim_gap(l, i) for i, l in enumerate(ls)))
result["gaps loop"] = gaps([gap(lines_of(k)) for k in CL["Worm_Loop"]["keys"][::2]]); result["gaps strike"] = gaps([gap(lines_of({n: k[n] for n in WORMB}), s[1].get("jaw", 0)) for k, s in zip(CL["Worm_Strike"]["keys"], STR)]); result["gaps handover (20 loop moments x 4 weights)"] = gaps([gap(lines_of(fade(CL["Worm_Loop"]["keys"][k], NEU, w))) for k in range(0, 600, 30) for w in (.2, .4, .6, .8)])
# ---- handover in and out as the game does it: soft 0.35 s in, 0.30 s out, from 20 loop moments, against the old straight 0.15 s
h_sm = lambda x: x * x * (3 - 2 * x); h_SK, h_LO = CL["Worm_Strike"]["keys"], CL["Worm_Loop"]["keys"]; h_NS = len(h_SK) - 1; h_out = {}
for h_nm, h_fr, h_wt in (("in 0.35 s soft", range(0, 24), lambda h_k: 1 - h_sm(min(1, h_k / 21))), ("in 0.15 s straight (old)", range(0, 12), lambda h_k: max(0, 1 - h_k / 9)), ("out 0.30 s soft", range(h_NS - 20, h_NS + 1), lambda h_k: h_sm(max(0, (h_k - h_NS + 18) / 18)))):
    h_gp, h_sp = [], []
    for h_m0 in range(0, 600, 30):
        h_last = None
        for h_k in h_fr:
            h_ls = lines_of(fade({n: h_SK[h_k][n] for n in WORMB}, h_LO[(h_m0 + h_k) % (len(h_LO) - 1)], h_wt(h_k))); h_gp.append(gap(h_ls, STR[h_k][1].get("jaw", 0))); tip_ = np.array([l[-1] for l in h_ls])
            if h_last is not None: h_sp.append(float(np.linalg.norm(tip_ - h_last, axis=1).max()))
            h_last = tip_
    h_out[h_nm] = dict(gaps(h_gp), fastest_tip_mm_per_frame=round(1000 * max(h_sp)))
result["handover"] = h_out
# ---- never in step: how alike two worms' tip paths are
tips = np.array([[l[-1] for l in lines_of(k)] for k in CL["Worm_Loop"]["keys"][:-1:5]]); v = np.linalg.norm(np.diff(tips, axis=0), axis=2); c = np.corrcoef(v.T); result["highest speed correlation of two worms"] = round(float((c - np.eye(5)).max()), 2); result["tip speed m/s mean, max"] = [round(float(v.mean() * 12), 2), round(float(v.max() * 12), 2)]
# ---- strike: reach, and which wall distances let all five worms through a door and a window

def shown(K):                                                  # worm centre lines as the game shows them: the last bone is rigid, so they end a little before the ideal curve; + the fangs
    D = solve(K[1]); H = D["Head"]; o = []
    for i, l in enumerate(lines_of({n: K[0][n] for n in WORMB})): d = l[-1] - l[-2]; l = np.vstack([l, l[-1] + d / np.linalg.norm(d) * float(wrad(i, 1.)) * 2.6]); o.append(l @ H[:3, :3].T + H[:3, 3])
    return o
W = [shown((k, s[1])) for k, s in zip(CL["Worm_Strike"]["keys"], STR)]; tipy = np.array([[-l[-1][1] for l in w] for w in W]); ref = tipy.max(0); full = [k for k in range(len(W)) if (tipy[k] > ref - .35).all()]; hit = (full[0], full[-1]); KT = int(tipy.max(1).argmax()); TP = [[round(float(x), 2) for x in l[-1]] for l in W[KT]]; result["longest at frame, reach"] = [KT, round(float(ref.max()), 2)]
def through(y0, x0, x1, z0, z1):
    for k in range(hit[0], hit[1] + 1):
        for i, l in enumerate(W[k]):
            m = (-l[:, 1] > y0) & (-l[:, 1] < y0 + .4)
            if m.any() and (l[m, 0].min() - WR0[i] < x0 or l[m, 0].max() + WR0[i] > x1 or l[m, 2].min() - WR0[i] < z0 or l[m, 2].max() + WR0[i] > z1): return False
    return True
rng_ = np.arange(3.6, 6.01, .05); ok = {n: [round(float(y), 2) for y in rng_ if through(y, *b)] for n, b in dict(door=(-.75, .75, 0, 2.4), window=(-.8, .8, 1.0, 2.2)).items()}; band = [[round(float(min(l[(-l[:, 1] > a) & (-l[:, 1] < a + .1)][:, 2].min() for l in W[90] if ((-l[:, 1] > a) & (-l[:, 1] < a + .1)).any())), 2), round(float(max(l[(-l[:, 1] > a) & (-l[:, 1] < a + .1)][:, 2].max() for l in W[90] if ((-l[:, 1] > a) & (-l[:, 1] < a + .1)).any())), 2)] for a in (3.0, 4.0, 5.0, 6.0)]
result["hit frames"] = hit; result["tips"] = TP; result["wall distance ok"] = {k: [v[0], v[-1], len(v)] if v else None for k, v in ok.items()}; result["height band at 3,4,5,6 m"] = band; result["retracted by frame"] = next(k for k in range(hit[1], 193) if (tipy[k] < 2.6).all())
pulled = [k for k in range(192) if tipy[k].max() < 2.55 and k < 85]; result["pulled in frames"] = [pulled[0], pulled[-1]] if pulled else None
# ---- meta
CL["Worm_Loop"]["meta"] = dict(loop=True, layer="separate layer, mask = every bone whose name starts with Worm (50 bones), Override", handover=dict(neutral="frame 0 = last frame = neutral pose; Idle and every other body clip keep the worms in this same pose, and one-shot clips start and end in it", one_shot_in="fade the worm layer weight 1 -> 0 over 0.35 s from the first frame of the clip, with a soft start and end: w = 1 - x*x*(3 - 2*x), x = t / 0.35. A straight or shorter fade shows as a twitch", one_shot_out="fade 0 -> 1 over the last 0.30 s of the clip with the same soft curve (not after death). Do not restart the loop: any moment of it can be joined, tested at 20 moments", death="weight stays 0"), aiming="turn Head first (safe, the worms ride on it), then after the animation bend only bones _06 to _10 of each worm towards the player, at most 6 degrees per bone (30 in total). Never turn _01 to _05: they sit in the hole and would cut the skull. Measured over the whole loop: target up to 25 degrees off the face direction keeps 5 cm between worms, 45 degrees keeps 1 cm")
CL["Idle"]["meta"] = dict(loop=True, note="palms and feet stay planted; now and then single fingers lift and tap (right hand about 1.1-2.0 s, left hand about 4.0-4.8 s). Worms neutral, the Worm_Loop layer moves them")
CL["Worm_Strike"]["meta"] = dict(loop=False, warning_seconds=1.3, warning="rears up first with the head raised while the worms pull into the skull (highest at frame 33), then the head and body drop low and both hands step wider (frames 33-73), then it strikes", sound_and_glow_from_frame=33, hand_steps_frames_up_down=dict(Hand_R=[[6, 27], [141, 165]], Hand_L=[[25, 48], [162, 186]]), feet="hind feet planted throughout", hit_frames=[int(hit[0]), int(hit[1])], hit_seconds=[round(hit[0] / 60, 3), round(hit[1] / 60, 3)], worms_back_in_by_frame=int(result["retracted by frame"]), best_damage_window_frames=[int(hit[0]), int(result["retracted by frame"])], worm_tips_at_hit_x_forward_height=[[t[0], round(-t[1], 2), t[2]] for t in TP], reach_from_root_m=round(float(ref.max()), 2), height_band_m={"%d m ahead" % a: b for a, b in zip((3, 4, 5, 6), band)}, wall_front_face_distance_from_root_m=dict(door_1_5x2_4=[ok["door"][0], round(ok["door"][-1] - .05, 2)] if ok["door"] else None, window_sill_1_0_top_2_2=[ok["window"][0], min(4.3, round(ok["window"][-1] - .05, 2))] if ok["window"] else None, note="stand the giant square to the opening, its root this far from the outside of the wall (0.4 m thick); its hands need at least 3.6 m"), damage_test="use a short sphere sweep along each worm bone chain, radius 0.12 m, not one cone")
exec(open(R_ + "zombies/colossus_hits.py", encoding="utf-8").read())
# ---- write
if rig.animation_data: rig.animation_data_clear()
ad = rig.animation_data_create()
for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'
for n, C in CL.items():
    act = bpy.data.actions.new(n); act.use_fake_user = True; slot = act.slots.new('OBJECT', rig.name); bag = act.layers.new("L").strips.new(type='KEYFRAME').channelbag(slot, ensure=True); fr_ = np.arange(C["n"] + 1, dtype=np.float32)
    for b in C["keys"][0]:
        q = np.array([k[b][1] for k in C["keys"]]); l = np.array([k[b][0] for k in C["keys"]])
        for i in range(1, len(q)):
            if q[i].dot(q[i - 1]) < 0: q[i] *= -1
        for path, A in (("location", l), ("rotation_quaternion", q)):
            for j in range(A.shape[1]): fc = bag.fcurves.new('pose.bones["%s"].%s' % (b, path), index=j); fc.keyframe_points.add(len(fr_)); fc.keyframe_points.foreach_set("co", np.stack([fr_, A[:, j]], 1).astype(np.float32).ravel()); fc.keyframe_points.foreach_set("interpolation", np.ones(len(fr_), int)); fc.update()
    t = ad.nla_tracks.new(); t.name = n; s = t.strips.new(n, 0, act); s.name = n; s.action_slot = slot; C["act"] = act
mesh_ = bpy.data.objects[N_ + "_LOD0"]; sc.frame_set(0); bpy.ops.object.select_all(action='DESELECT'); mesh_.select_set(True); rig.select_set(True); vl.objects.active = rig; fps_for_export(FPS); P_ = OUTD + "/" + N_ + "_Anims.fbx"
bpy.ops.export_scene.fbx(filepath=P_, use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL', use_armature_deform_only=True, path_mode='STRIP', bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=True, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_step=1., bake_anim_simplify_factor=0.)
result["take times"] = check_takes(P_, {n: C["n"] / FPS for n, C in CL.items()}); result["fbx MB"] = round(os.path.getsize(P_) / 1e6, 2)
json.dump(dict(fps=FPS, axes="metres; x = its left, forward = distance ahead of the root, height = above the ground. Hitbox centres are in the rest pose: x left, y backwards (front is negative), z up", bones=dict(total=len(NB), worms=len(WORMB), naming="Worm1_01..Worm5_10 under Head, _01 inside the skull, _10 at the tip"), clips=[dict(clip=n, frames=C["n"], fps=FPS, seconds=round(C["n"] / FPS, 4), **C["meta"]) for n, C in CL.items()], hitboxes=HITB, hitbox_rule=HIT_RULE, lods={'tris': [45855, 14848, 4972], 'switch_distance_m': [18, 40], 'note': 'LOD meshes are in SK_Zombie_Colossus.fbx on the same 117 bones. Distances are for an 80 degree wide view; a short cross-fade of 0.2 s hides the rest'}, spawn_notes=dict(waves="10, 20, 30 ...; about half the usual zombies in a boss wave", navmesh_radius_m=2.2)), open(OUTD + "/" + N_ + "_Anims.json", "w"), indent=1)

for t in ad.nla_tracks: t.mute = t.name != "Idle"           # the file opens standing in Idle; un-mute one track to see another clip
sc.frame_set(0); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=OUTD + "/" + N_ + ".blend", compress=True, relative_remap=True); result["seconds"] = round(time.time() - T0)
