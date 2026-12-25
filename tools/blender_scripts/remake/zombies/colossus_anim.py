# md: Colossus clips -> SK_Zombie_Colossus_Anims.fbx + .json. args: <folder with SK_Zombie_Colossus.blend>. Staging only.
import bpy, math, os, json, time, numpy as np
from mathutils import Matrix, Vector
R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; OUTD = SCRIPT_ARGS[0]; N_ = "SK_Zombie_Colossus"; assert "Assets" not in OUTD; T0 = time.time()
bpy.ops.wm.open_mainfile(filepath=OUTD + "/" + N_ + ".blend"); sc = bpy.context.scene; vl = bpy.context.view_layer; rig = bpy.data.objects[N_ + "_Rig"]
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "colossus_parts.py", "colossus_rig.py", "colossus_motion.py", "../fbx_takes.py"): exec(open(R_ + "zombies/" + f_, encoding="utf-8").read())
result = {}; bad = []; nl = [loop_line(i, 0.) for i in range(5)]; NEU = worm_keys(nl); CL = {}
def clip(name, secs, f, meta): CL[name] = dict(n=round(secs * FPS), keys=[f(k / FPS) for k in range(round(secs * FPS) + 1)], meta=meta)
# ---- the clips
def f_loop(t): return worm_keys([loop_line(i, t) for i in range(5)])
def f_idle(t): return trs(pose(idle(t), nl))
STR = []
def f_strike(t): p = strike(t); D = solve(p); ls = strike_lines(t, D); [ride(i, ls[i], D) for i in range(5)]; STR.append((t, p, D, ls)); return trs(D)
OVER.clear(); clip("Worm_Loop", TL, f_loop, {}); clip("Idle", IDLE_T, f_idle, {}); clip("Worm_Strike", STRIKE_T, f_strike, {}); result["legs over-reached"] = len(OVER)
def diff(A, B): return max(float(np.linalg.norm(A[n][0] - B[n][0])) for n in A), max(2 * math.degrees(math.acos(min(1, abs(float(A[n][1].dot(B[n][1])))))) for n in A)
result["loop closes (m, deg)"] = {n: [round(x, 5) for x in diff(CL[n]["keys"][0], CL[n]["keys"][-1])] for n in ("Worm_Loop", "Idle")}; result["strike starts/ends on idle frame 0"] = [[round(x, 5) for x in diff(CL["Worm_Strike"]["keys"][k], CL["Idle"]["keys"][0])] for k in (0, -1)]
# ---- worms against skull, jaw, each other - every frame
def gaps(seq): g = np.array(seq); return dict(skull_cm=round(100 * float(g[:, 0].min()), 1), jaw_cm=round(100 * float(g[:, 1].min()), 1), other_worm_cm=round(100 * float(g[:, 2].min()), 1), hole_wall_cm=round(100 * float(g[:, 3].min()), 1))
def gap(ls, jaw=14.): return (*worm_clear(ls, jaw), min(rim_gap(l, i) for i, l in enumerate(ls)))
result["gaps loop"] = gaps([gap(lines_of(k)) for k in CL["Worm_Loop"]["keys"][::2]]); result["gaps strike"] = gaps([gap(lines_of({n: k[n] for n in WORMB}), s[1].get("jaw", 0)) for k, s in zip(CL["Worm_Strike"]["keys"], STR)]); result["gaps handover (20 loop moments x 4 weights)"] = gaps([gap(lines_of(fade(CL["Worm_Loop"]["keys"][k], NEU, w))) for k in range(0, 600, 30) for w in (.2, .4, .6, .8)])
# ---- never in step: how alike two worms' tip paths are
tips = np.array([[l[-1] for l in lines_of(k)] for k in CL["Worm_Loop"]["keys"][:-1:5]]); v = np.linalg.norm(np.diff(tips, axis=0), axis=2); c = np.corrcoef(v.T); result["highest speed correlation of two worms"] = round(float((c - np.eye(5)).max()), 2); result["tip speed m/s mean, max"] = [round(float(v.mean() * 12), 2), round(float(v.max() * 12), 2)]
# ---- strike: reach, and which wall distances let all five worms through a door and a window
W = [[l @ D["Head"][:3, :3].T + D["Head"][:3, 3] for l in ls] for t, p, D, ls in STR]; tipy = np.array([[-l[-1][1] for l in w] for w in W]); ref = tipy[90]; full = [k for k in range(len(W)) if (tipy[k] > ref - .35).all()]; hit = (full[0], full[-1]); TP = [[round(float(x), 2) for x in l[-1]] for l in W[90]]
def through(y0, x0, x1, z0, z1):
    for k in range(hit[0], hit[1] + 1):
        for i, l in enumerate(W[k]):
            m = (-l[:, 1] > y0) & (-l[:, 1] < y0 + .4)
            if m.any() and (l[m, 0].min() - WR0[i] < x0 or l[m, 0].max() + WR0[i] > x1 or l[m, 2].min() - WR0[i] < z0 or l[m, 2].max() + WR0[i] > z1): return False
    return True
rng_ = np.arange(3.5, 6.01, .05); ok = {n: [round(float(y), 2) for y in rng_ if through(y, *b)] for n, b in dict(door=(-.75, .75, 0, 2.4), window=(-.8, .8, 1.0, 2.2)).items()}; band = [[round(float(min(l[(-l[:, 1] > a) & (-l[:, 1] < a + .1)][:, 2].min() for l in W[90] if ((-l[:, 1] > a) & (-l[:, 1] < a + .1)).any())), 2), round(float(max(l[(-l[:, 1] > a) & (-l[:, 1] < a + .1)][:, 2].max() for l in W[90] if ((-l[:, 1] > a) & (-l[:, 1] < a + .1)).any())), 2)] for a in (3.0, 4.0, 5.0, 6.0)]
result["hit frames"] = hit; result["tips"] = TP; result["wall distance ok"] = {k: [v[0], v[-1], len(v)] if v else None for k, v in ok.items()}; result["height band at 3,4,5,6 m"] = band; result["retracted by frame"] = next(k for k in range(hit[1], 193) if (tipy[k] < 2.6).all())
pulled = [k for k in range(192) if tipy[k].max() < 2.55 and k < 85]; result["pulled in frames"] = [pulled[0], pulled[-1]] if pulled else None
# ---- meta
CL["Worm_Loop"]["meta"] = dict(loop=True, layer="separate layer, mask = every bone whose name starts with Worm (50 bones), Override", handover=dict(neutral="frame 0 = last frame = neutral pose; Idle and every other body clip keep the worms in this same pose, and one-shot clips start and end in it", one_shot_in="fade the worm layer weight 1 -> 0 over 0.15 s from the first frame of strike / notice / hit / stagger / death; the clips keep the worms near neutral during that time", one_shot_out="fade 0 -> 1 over the last 0.30 s of the clip (not after death). Do not restart the loop: any moment of it can be joined, tested at 20 moments", death="weight stays 0"), aiming="aim by turning Head and Worm1_01..Worm5_02 after the animation; keep each worm root within 12 degrees so it stays clear of its hole edge")
CL["Idle"]["meta"] = dict(loop=True, note="hands and feet stay planted; worms neutral, the Worm_Loop layer moves them")
CL["Worm_Strike"]["meta"] = dict(loop=False, warning_seconds=1.3, warning="head drops, body lowers, worms pull into the skull, head shakes; frames 0-78", sound_and_glow_from_frame=33, hit_frames=[int(hit[0]), int(hit[1])], hit_seconds=[round(hit[0] / 60, 3), round(hit[1] / 60, 3)], worms_back_in_by_frame=int(result["retracted by frame"]), best_damage_window_frames=[int(hit[0]), int(result["retracted by frame"])], worm_tips_at_hit_x_forward_height=[[t[0], round(-t[1], 2), t[2]] for t in TP], reach_from_root_m=round(float(ref.max()), 2), height_band_m={"%d m ahead" % a: b for a, b in zip((3, 4, 5, 6), band)}, wall_front_face_distance_from_root_m=dict(door_1_5x2_4=[ok["door"][0], ok["door"][-1]] if ok["door"] else None, window_sill_1_0_top_2_2=[ok["window"][0], ok["window"][-1]] if ok["window"] else None, note="stand the giant square to the opening, its root this far from the outside of the wall (0.4 m thick); its hands need at least 3.5 m"), damage_test="use a short sphere sweep along each worm bone chain, radius 0.12 m, not one cone")
HITB = [dict(name="Boils side", bone="Spine", shape="sphere", centre=[-.72, .24, 3.62], radius=.36, damage=2.0), dict(name="Boils hip", bone="Pelvis", shape="sphere", centre=[.50, .98, 2.92], radius=.24, damage=2.0), dict(name="Boils belly", bone="Spine", shape="sphere", centre=[0, .55, 2.40], radius=.24, damage=2.0), dict(name="Worms", bone="Worm1_01..Worm5_10", shape="capsule per 2 bones", radius=.10, damage=1.5, note="only the part outside the skull"), dict(name="Mask", bone="Head", shape="capsule", start=HW(0, 0, .15).round(2).tolist(), end=HW(0, 0, 1.30).round(2).tolist(), radius=.36, damage=.5), dict(name="Jaw", bone="Jaw", shape="capsule", start=HW(0, .05, 1.2).round(2).tolist(), end=HW(0, .15, 2.0).round(2).tolist(), radius=.22, damage=.5), dict(name="Body", bone="Chest", shape="capsule", start=[0, -.75, 3.35], end=[0, .1, 3.45], radius=.85, damage=1.0), dict(name="Hips", bone="Pelvis", shape="capsule", start=[0, .7, 3.0], end=[0, 1.5, 2.95], radius=.48, damage=1.0)] + [dict(name=k + s, bone=k + s, shape="capsule", start=np.round(HEADP[k + s], 2).tolist(), end=np.round(HEADP[e + s], 2).tolist(), radius=r, damage=.7) for s in ("L", "R") for k, e, r in (("FrontUpper_", "FrontLower_", .24), ("FrontLower_", "Hand_", .17), ("HindUpper_", "HindLower_", .20), ("HindLower_", "Foot_", .13))]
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
json.dump(dict(fps=FPS, axes="metres; x = its left, forward = distance ahead of the root, height = above the ground. Hitbox centres are in the rest pose: x left, y backwards (front is negative), z up", bones=dict(total=len(NB), worms=len(WORMB), naming="Worm1_01..Worm5_10 under Head, _01 inside the skull, _10 at the tip"), clips=[dict(clip=n, frames=C["n"], fps=FPS, seconds=round(C["n"] / FPS, 4), **C["meta"]) for n, C in CL.items()], still_to_come=["Entrance", "Walk", "Turn_L", "Turn_R", "Notice", "Hand_Slam", "Sweep", "Body_Drop", "Roar", "Hit", "Stagger", "Death"], hitboxes=HITB, spawn_notes=dict(waves="10, 20, 30 ...; about half the usual zombies in a boss wave", navmesh_radius_m=2.2)), open(OUTD + "/" + N_ + "_Anims.json", "w"), indent=1)
ad.nla_tracks[0].mute = False; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=OUTD + "/" + N_ + ".blend", compress=True, relative_remap=True); result["seconds"] = round(time.time() - T0)
