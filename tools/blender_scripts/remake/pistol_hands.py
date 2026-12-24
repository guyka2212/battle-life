# md remake: the gloves around the pistol, in gun space (barrel -Y, up +Z), from the staged first-person arms and the soldier. args: <out npz>
# keys: fpR / fpL (idle), fpRf / fpLf (fire), tpR / tpL (PistolIdle); each _v (N,3) and _t (M,3). The grip is shaped against these.
import bpy, math, numpy as np
from mathutils import Matrix
RD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/final/"; RXI = Matrix.Rotation(-math.pi / 2, 4, 'X'); out = {}; vl = bpy.context.view_layer; sc = bpy.context.scene
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
def grab(key, meshes, sock):
    vl.update(); m = sock.matrix_world; M = (Matrix.Translation(m.translation) @ m.to_quaternion().to_matrix().to_4x4() @ RXI).inverted(); dg = bpy.context.evaluated_depsgraph_get(); V, T, k = [], [], 0
    for o in meshes:
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); v = np.array([(M @ e.matrix_world @ p.co)[:] for p in me.vertices], np.float32); t = np.array([x.vertices[:] for x in me.loop_triangles], np.int32) + k; V.append(v); T.append(t); k += len(v); e.to_mesh_clear()
    v = np.concatenate(V); t = np.concatenate(T); q = (np.abs(v[t].mean(1) - np.array((0, .03, -.04))).max(1) < .16); out[key + "_v"], out[key + "_t"] = v, t[q]
def load(mesh, anims):
    clear(); bpy.ops.import_scene.fbx(filepath=anims); acts = {a.name.split("|")[-1]: a for a in bpy.data.actions}
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.import_scene.fbx(filepath=mesh, use_anim=False); return acts, next(o for o in bpy.data.objects if o.type == 'ARMATURE')
def play(rig, a, f): rig.animation_data_create(); rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; sc.frame_set(int(a.frame_range[0]) + f)
A, rig = load(RD + "SK_FP_Arms.fbx", RD + "SK_FP_Arms_Anims.fbx"); me = [o for o in bpy.data.objects if o.type == 'MESH']
for tag, cl, f in (("", "Idle", 0), ("f", "Fire_R", 2), ("g", "Fire_L", 2)):
    play(rig, A["A_FP_Pistol_" + cl], f)
    for s, n in (("R", "Socket_Weapon"), ("L", "Socket_Weapon_L")): grab("fp" + s + tag, me, bpy.data.objects[n])
A, rig = load(RD + "next/SK_Player_Soldier.fbx", RD + "next/SK_Player_Soldier_Anims.fbx"); play(rig, A["A_Soldier_PistolIdle"], 0); me = [o for o in bpy.data.objects if o.type == 'MESH' and o.name in ("SK_Player_Soldier_LOD0", "SK_Player_Soldier_GloveL_Closed_LOD0")]
grab("tpR", me, bpy.data.objects["Socket_Weapon_R_Pistol"]); grab("tpL", me, bpy.data.objects["Socket_Weapon_L_Pistol"]); np.savez_compressed(SCRIPT_ARGS[0], **out); result = {k: v.shape for k, v in out.items()}; result["me"] = [o.name for o in me]
