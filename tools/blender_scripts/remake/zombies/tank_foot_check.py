# md remake: how much the planted shoes slide, measured on the exported FBX files (mesh + clip) at the game's speed. args: <staging> [speed=1.6]
import bpy, numpy as np
ST = SCRIPT_ARGS[0]; V = float(SCRIPT_ARGS[1]) if len(SCRIPT_ARGS) > 1 else 1.6; sc = bpy.context.scene; result = {}
bpy.ops.import_scene.fbx(filepath=ST + "/SK_Zombie_Tank_Anims.fbx"); act = next(a for a in bpy.data.actions if "Walk" in a.name); act.use_fake_user = True; [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects)]
a0 = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=ST + "/SK_Zombie_Tank.fbx", use_anim=False); ob = [o for o in bpy.data.objects if o not in a0]; rig = next(o for o in ob if o.type == 'ARMATURE'); mesh = next(o for o in ob if o.type == 'MESH' and "LOD0" in o.name); rig.animation_data_create(); rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
f0, f1 = act.frame_range; n = round(f1 - f0); g = {s: [i for i, x in enumerate(mesh.vertex_groups) if x.name.split(":")[-1] in (s + "Foot", s + "Toes")] for s in ("Left", "Right")}; idx = {s: np.array([v.index for v in mesh.data.vertices if sum(w.weight for w in v.groups if w.group in g[s]) > .98]) for s in g}; P = []
for i in range(n + 1):
    x = f0 + (f1 - f0) * i / n; sc.frame_set(int(x), subframe=x % 1); e = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3); M = np.array(mesh.matrix_world); P.append(a @ M[:3, :3].T + M[:3, 3]); e.to_mesh_clear()
P = np.array(P); dt = 1 / 60; result["lowest_mm"] = round(float(P[..., 2].min()) * 1000, 1); result["loop_gap_mm"] = round(float(np.abs(P[0] - P[-1]).max()) * 1000, 2)
for s in idx:
    Q = P[:, idx[s]].copy(); air = 0; sl = []
    for i in range(n):
        k = (Q[i, :, 2] < .006) & (Q[i + 1, :, 2] < .006)                                   # touching in both frames
        if k.sum() < 3: air += 1; continue
        d = Q[i + 1, k] - Q[i, k]; d[:, 1] -= V * dt; sl.append(float(np.median(np.linalg.norm(d[:, :2], axis=1))) * 1000)      # the floor moves back (+y) under him
    result[s] = dict(slide_each_frame_mm=[round(x, 1) for x in sl], frames_on_floor=len(sl), slide_mm_per_frame_mean=round(np.mean(sl), 2), worst=round(max(sl), 2), floor_per_frame_mm=round(V * dt * 1000, 1))
