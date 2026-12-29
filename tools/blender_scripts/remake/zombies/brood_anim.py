# md: Brood clips -> SK_Zombie_Brood_Anims.fbx + .json. args: <folder with SK_Zombie_Brood.blend>. Staging only.
import bpy, math, os, json, time, numpy as np
from mathutils import Matrix, Vector
R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; OUTD = SCRIPT_ARGS[0]; N_ = "SK_Zombie_Brood"; assert "Assets" not in OUTD; T0 = time.time()
bpy.ops.wm.open_mainfile(filepath=OUTD + "/" + N_ + ".blend"); sc = bpy.context.scene; vl = bpy.context.view_layer; rig = bpy.data.objects[N_ + "_Rig"]
if rig.animation_data:                                                                        # a second run on the same file starts clean: no old clips, rest pose
    [rig.animation_data.nla_tracks.remove(t) for t in list(rig.animation_data.nla_tracks)]; rig.animation_data_clear()
[bpy.data.actions.remove(a) for a in list(bpy.data.actions)]
for b_ in rig.pose.bones: b_.matrix_basis.identity()
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "brood_parts.py", "brood_rig.py", "brood_motion.py", "brood_clips.py", "brood_hits.py", "../fbx_takes.py"): exec(open(R_ + "zombies/" + f_, encoding="utf-8").read())
result = {}; CL = {}; DSS = {}; m_ = bpy.data.objects[N_ + "_LOD0"]; P = arr(m_.data, "vertices", "co", 3).astype(float); P4 = np.c_[P, np.ones(len(P))]; gn = [g.name for g in m_.vertex_groups]; W = np.zeros((len(P), len(gn)))
for v in m_.data.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
own = np.array(gn)[W.argmax(1)]; r2 = lambda v: [round(float(x), 2) for x in v]
def skin(D): o = np.zeros((len(P), 3)); [np.add(o, W[:, i:i + 1] * (P4 @ (D[n] @ IRS[n]).T)[:, :3], out=o) for i, n in enumerate(gn) if W[:, i].any()]; return o
def contacts(C, n):
    o = {}
    for h in ALLL:
        on = [h in C["plant"](k / FPS) for k in range(n + 1)]; r = []; a = None
        for k, v in enumerate(on + [False]):
            if v and a is None: a = k
            if not v and a is not None: r.append([a, k - 1]); a = None
        o["Leg_" + h] = r
    return o
OVER.clear(); FOLD.clear()
for n, C in CLIPS.items():
    ts, ps, DS = build(n); DSS[n] = DS; m = dict(loop=bool(C.get("loop"))); m.update(C["meta"]); m["on_the_ground_frames"] = contacts(C, len(DS) - 1); CL[n] = dict(n=len(DS) - 1, keys=[trs(D) for D in DS], meta=m); print("BUILT", n, flush=True)
result["legs over-reached, over-folded"] = [len(OVER), len(FOLD)]
# ---- numbers measured on the skinned model
CLUB = np.isin(own, ("Hand_R",) + tuple(n for n in gn if n[:6] == "Finger" and n[-1] == "R")); BL_ = own == "Blade_L"; v = skin(DSS["Club_Smash"][62]); c = v[CLUB].mean(0); tops = {n: max(float(skin(DSS[n][k])[:, 2].max()) for k in range(0, len(DSS[n]), 4)) for n in DSS}
CL["Club_Smash"]["meta"].update(hit_centre_x_forward=[round(float(c[0]), 2), round(float(-c[1]), 2)], club_front_edge_m=round(float(-v[CLUB, 1].min()), 2), highest_point_m=round(tops["Club_Smash"], 2), note="open ground only, for a player inside use Blade_Stab")
z = [skin(DSS["Blade_Stab"][k])[BL_] for k in range(62, 79, 2)]; far = max(float(-q[:, 1].min()) for q in z); tip = [q[q[:, 1].argmin()] for q in z]; a_ = np.concatenate(z)
CL["Blade_Stab"]["meta"].update(reach_from_root_m=round(far, 2), blade_tip_x_forward_height=[r2((t[0], -t[1], t[2])) for t in tip[::4]], height_band_m=[round(float(a_[:, 2].min()), 2), round(float(a_[:, 2].max()), 2)], rake_side_m=dict(left=.6, right=.35), wall_front_face_distance_from_root_m=dict(door_1_5x2_4=[2.1, 2.3], window_of_4m_wall=[2.1, 2.3], best=2.1), works_through=["door", "window_of_4m_wall"], not_through=["window_of_2m_wall"], reach_inside_the_room_m=round(far - 2.1 - .4, 2), damage_test="capsule from 1.2 m to %.2f m ahead of the root at 1.3 m height, radius 0.35 m, frames 62 to 78" % far, note="stand him square to the opening, his root 2.1 m from the outside of the wall (0.4 m thick). At 1.9 m his fingers touch the door frame as the arm pulls back, closer still his skirt and head push into the wall in the lunge. Use it only through doors and the windows of 4 m walls: the window opening of a 2 m wall is just 0.96 m wide and the blade cuts through the wall there. He plants all six feet again 0.52 m further back while he lunges, the root does not move")
v = skin(DSS["Charge_Loop"][0]); q = np.isin(own, ("Head", "Jaw", "Chest", "Spine", "Belly", "Hips", "Neck")); al = [skin(D) for D in DSS["Charge_Loop"][::5]]
for n in ("Charge_Start", "Charge_Loop", "Charge_Stop"): CL[n]["meta"].update(hit_shape=dict(kind="box in front of the root", forward_m=[.2, round(max(float(-a[:, 1].min()) for a in al), 2)], half_width_m=round(max(float(np.abs(a[q, 0]).max()) for a in al) + .35, 2), height_m=[0., 2.0], note="one hit per charge, throws the player to the side"))
CL["Charge_Wall"]["meta"]["wall_contact_distance_m"] = 1.45; result["wall clip, foremost point by part"] = {n: round(max(float(-skin(D)[g, 1].min()) for D in DSS["Charge_Wall"][:104:2]), 2) for n, g in dict(blade=BL_, club=CLUB, head=np.isin(own, ("Head", "Jaw")), rest=~(BL_ | CLUB | np.isin(own, ("Head", "Jaw")))).items()}
CL["Walk"]["meta"].update(suggested_speed_mps=[1.7, 2.6], suggested_rate=[1.0, 1.53], speed_note="set rate = real speed / 1.7. Player: walk 5.0, sprint 8.5; he is slow on foot and closes the distance with the charge")
result["top of each clip m"] = {k: round(x, 2) for k, x in tops.items()}; result["measured"] = {n: {k: x for k, x in CL[n]["meta"].items() if k in ("hit_centre_x_forward", "club_front_edge_m", "reach_from_root_m", "blade_tip_x_forward_height", "height_band_m", "reach_inside_the_room_m", "hit_shape", "wall_contact_distance_m")} for n in ("Club_Smash", "Blade_Stab", "Charge_Loop", "Charge_Wall")}
# ---- do the hitboxes cover him? share of the skin inside a hitbox + 4 cm, by part
def seg(p, a, b): d = b - a; t = np.clip((p - a) @ d / max(float(d @ d), 1e-9), 0, 1); return np.linalg.norm(p - a - t[:, None] * d, axis=1)
dd = np.min([seg(P, np.array(h.get("start", h.get("centre"))), np.array(h.get("end", h.get("centre")))) - h["radius"] for h in HITB], axis=0); GP = {"head": ("Head", "Jaw"), "body": ("Chest", "Spine", "Belly", "Hips", "Neck"), "sac": ("Sac_1", "Sac_2"), "arms": tuple(n for n in gn if "Arm" in n or "Hand" in n), "blade": ("Blade_L",), "legs": tuple(n for n in gn if n[:3] == "Leg")}; result["skin covered by hitboxes %"] = {k: round(100 * float((dd[np.isin(own, g)] < .04).mean())) for k, g in GP.items()}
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
LT = [len(bpy.data.objects["%s_LOD%d" % (N_, i)].data.polygons) for i in range(3)]
json.dump(dict(fps=FPS, axes="metres; x = its left, forward = distance ahead of the root, height = above the ground. Hitbox points are in the rest pose of the FBX: x left, y backwards (front is negative), z up", rest_pose="the FBX rests in his fighting stance, all six legs apart, so he never shows crossed legs, also with no clip playing", bones=dict(total=len(NB), naming="Leg_Front/Mid/Rear_L/R_1..3 (3 = the spike on the ground), Blade_L on the left forearm, Sac_1 and Sac_2 the back sac, Skirt_*, Hook_*, Belly swing by themselves in the clips"), clips=[dict(clip=n, frames=C["n"], fps=FPS, seconds=round(C["n"] / FPS, 4), **C["meta"]) for n, C in CL.items()], hitboxes=HITB, hitbox_rule=HIT_RULE, lods={"tris": LT, "switch_distance_m": [6, 15], "screen_height": [.38, .147, .012], "reference_size_m": 3.6, "note": "LOD meshes are in SK_Zombie_Brood.fbx on the same %d bones. Distances are for the game's 78 degree view, the screen heights decide; a short cross-fade of 0.2 s hides the rest" % len(NB)}, spawn_notes=dict(waves="7 and later, at most two at once", boss=False, navmesh_radius_m=1.3, standing_height_m=round(float(skin(DSS["Idle"][0])[:, 2].max()), 2), stays_outside="too wide for the 1.5 m doors. He reaches players on the ground floor with Blade_Stab through a door or the window of a 4 m wall (not a 2 m wall)", first_floor="cannot reach it: his highest point in any clip is %.2f m, the first-floor window sill is at about 4.55 m (floor 3.55 m)" % max(tops.values()), crawlers="none: Sac_Burst is an effect only")), open(OUTD + "/" + N_ + "_Anims.json", "w"), indent=1)

for t in ad.nla_tracks: t.mute = t.name != "Idle"           # the file opens standing in Idle; un-mute one track to see another clip
sc.frame_set(0); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=OUTD + "/" + N_ + ".blend", compress=True, relative_remap=True); result["seconds"] = round(time.time() - T0)
