# md remake: Tank clips on the shipped 21-bone skeleton. Original keyed and procedural motion.
#   args: <staging folder with SK_Zombie_Tank.fbx> <out folder> [export 0/1] [clip,clip,...]
#   A_Zombie_Walk 1.1 s loop at 1.6 m/s, model at scale 1 (= how the game draws it and its ZombieAI speed), Idle, Attack (hammer blow, long warning), Hit, Death (to the knees, then on the face: the air cylinder stays in sight).
# What the game needs: the avatar has no Chest (its rotation is lost on import, so it is never turned here), elbows and knees are hinges, 60 fps.
import bpy, json, math, os, numpy as np
from mathutils import Matrix, Vector
Z = "C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"
exec(open(Z + "anim_core.py", encoding="utf-8").read()); exec(open(Z + "fbx_takes.py", encoding="utf-8").read())
ST, OUTD = SCRIPT_ARGS[:2]; assert "Assets" not in OUTD; EXPORT = len(SCRIPT_ARGS) < 3 or SCRIPT_ARGS[2] != "0"; FPS = 60; N_ = "SK_Zombie_Tank"; sc = bpy.context.scene; vl = bpy.context.view_layer; result = {}
bpy.ops.import_scene.fbx(filepath=ST + "/" + N_ + ".fbx"); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); LODS = {o.name[-1]: o for o in bpy.data.objects if o.type == 'MESH'}; sc.render.fps = FPS; sc.render.fps_base = 1.
exec(open(Z + "zombies/zhands.py", encoding="utf-8").read()); exec(open(Z + "zombies/anim_tank_clips.py", encoding="utf-8").read())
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
    sc.frame_set(0); bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); LODS["0"].select_set(True); LODS["0"].hide_set(False); vl.objects.active = rig; fps_for_export(FPS); P_ = OUTD + "/" + N_ + "_Anims.fbx"
    bpy.ops.export_scene.fbx(filepath=P_, use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL', use_armature_deform_only=True, path_mode='RELATIVE', bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=True, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_step=1., bake_anim_simplify_factor=0.)
    result["take times"] = check_takes(P_, {n: C["n"] / FPS for n, C in CL.items()}); result["fbx MB"] = round(os.path.getsize(P_) / 1e6, 2)
    json.dump(dict(fps=FPS, note="speed = natural ground speed in m/s at playback rate 1 and model scale 1; contacts are clip phases 0..1 [down, up]; hit_second = when an attack lands, in seconds from the clip start", clips=[dict(clip=n, frames=C["n"], fps=FPS, seconds=round(C["n"] / FPS, 4), **C["meta"]) for n, C in CL.items()]), open(OUTD + "/" + N_ + "_Anims.json", "w"), indent=1)
