# md remake: Walker clips on the shipped 21-bone skeleton. Original keyed and procedural motion.
#   args: <staging folder with SK_Zombie_Walker.fbx> <out folder> [export 0/1] [clip,clip,...]
#   A_Zombie_Walk 0.9 s loop at 2.0 m/s (= ZombieAI.MoveSpeed(Walker), so the game plays it at rate 1), A_Zombie_Death, and drafts Idle, Attack, Hit.
# What the game needs: the avatar has no Chest (its rotation is lost on import, so it is never turned here), elbows and knees are hinges, 60 fps.
import bpy, json, math, os, numpy as np
from mathutils import Matrix, Vector
Z = "C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"
exec(open(Z + "anim_core.py", encoding="utf-8").read()); exec(open(Z + "fbx_takes.py", encoding="utf-8").read())
ST, OUTD = SCRIPT_ARGS[:2]; assert "Assets" not in OUTD; EXPORT = len(SCRIPT_ARGS) < 3 or SCRIPT_ARGS[2] != "0"; FPS = 60; N_ = "SK_Zombie_Walker"; sc = bpy.context.scene; vl = bpy.context.view_layer; result = {}
bpy.ops.import_scene.fbx(filepath=ST + "/" + N_ + ".fbx"); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); LODS = {o.name[-1]: o for o in bpy.data.objects if o.type == 'MESH'}; sc.render.fps = FPS; sc.render.fps_base = 1.
exec(open(Z + "zombies/hand_check.py", encoding="utf-8").read()); exec(open(Z + "zombies/anim_walker_clips.py", encoding="utf-8").read())
DEEP = {n: v for n, v in result.items() if n.endswith("deepest hand, mm") and max(x[0] for x in v.values()) > 2}
if DEEP and not os.environ.get("ALLOW_HANDS"): raise RuntimeError("hand inside the clothes, nothing exported: %s" % DEEP)
if EXPORT:
    os.makedirs(OUTD, exist_ok=True)
    for a in [a for a in bpy.data.actions]: bpy.data.actions.remove(a)
    rig.animation_data_create(); ad = rig.animation_data; pb = rig.pose.bones
    for b in pb: b.rotation_mode = 'QUATERNION'
    for nm, C in CL.items():
        act = bpy.data.actions.new(nm); ad.action = act; last = {}
        for f, B in enumerate(C["basis"]):
            for b in pb:
                l, q, s = B[b.name].decompose()
                if b.name in last and last[b.name].dot(q) < 0: q.negate()
                last[b.name] = q; b.rotation_quaternion = q; b.keyframe_insert("rotation_quaternion", frame=f)
                if b.name == "Hips": b.location = l; b.keyframe_insert("location", frame=f)
        act.use_fake_user = True; C["act"] = act; ad.action = None
    for b in pb: b.matrix_basis = Matrix()
    for nm, C in CL.items(): t = ad.nla_tracks.new(); t.name = nm; q = t.strips.new(nm, 0, C["act"]); q.name = nm; q.action_slot = C["act"].slots[0]
    sc.frame_set(0); bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); LODS["2"].select_set(True); LODS["2"].hide_set(False); vl.objects.active = rig; fps_for_export(FPS); P_ = OUTD + "/" + N_ + "_Anims.fbx"
    bpy.ops.export_scene.fbx(filepath=P_, use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL', use_armature_deform_only=True, path_mode='RELATIVE', bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=True, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_step=1., bake_anim_simplify_factor=0.)
    result["take times"] = check_takes(P_, {n: C["n"] / FPS for n, C in CL.items()}); result["fbx MB"] = round(os.path.getsize(P_) / 1e6, 2)
    json.dump(dict(fps=FPS, note="speed = natural ground speed in m/s at playback rate 1 and model scale 1; contacts are clip phases 0..1 [down, up]; draft clips are not used by the game yet", clips=[dict(clip=n, frames=C["n"], fps=FPS, seconds=round(C["n"] / FPS, 4), **C["meta"]) for n, C in CL.items()]), open(OUTD + "/" + N_ + "_Anims.json", "w"), indent=1)
