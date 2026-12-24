# md remake: did a hold-socket change leave the clips alone? args: <old anims fbx> <old soldier fbx> <new anims fbx> <new soldier fbx> [clip filter] [Right|Left: the hand that was re-gripped]
# Compares, at 61 moments per clip, the gun (hand x socket, as the game mounts it) and every bone. Only that arm may differ.
import bpy, math, numpy as np
from mathutils import Matrix
HD = SCRIPT_ARGS[5] if len(SCRIPT_ARGS) > 5 else "Right"; ARM = tuple(HD + x for x in ("UpperArm", "LowerArm", "Hand")); FL = SCRIPT_ARGS[4] if len(SCRIPT_ARGS) > 4 else ""
def imp(p, anim):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    bpy.ops.import_scene.fbx(filepath=p, use_anim=anim); bpy.context.view_layer.update(); return next(o for o in bpy.data.objects if o.type == 'ARMATURE')
def load(anims, sold):
    r = imp(sold, False); mount = {st: (r.matrix_world @ r.data.bones[HD + "Hand"].matrix_local).inverted() @ next(o for o in bpy.data.objects if o.name.startswith("Socket_Weapon_%s_%s" % (HD[0], st))).matrix_world.normalized() for st in (("Rifle", "Smg", "Pistol") if HD == "Right" else ("Pistol",))}; r = imp(anims, True); d = {}
    for a in bpy.data.actions:
        n = a.name.split("|")[-1]
        if not n.startswith("A_Soldier_") or FL not in n: continue
        r.animation_data.action = a; r.animation_data.action_slot = a.slots[0]; f0, f1 = a.frame_range; st = next(s for s in mount if n[10:].startswith(s)); L = []
        for i in range(61): x = f0 + (f1 - f0) * i / 60; bpy.context.scene.frame_set(int(x), subframe=x - int(x)); L.append(({b.name: (r.matrix_world @ b.matrix).normalized() for b in r.pose.bones}, (r.matrix_world @ r.pose.bones[HD + "Hand"].matrix).normalized() @ mount[st]))
        d[n] = L
    return d
A, B = load(*SCRIPT_ARGS[:2]), load(*SCRIPT_ARGS[2:4]); ang = lambda p, q: math.degrees(p.to_quaternion().rotation_difference(q.to_quaternion()).angle); ang = (lambda f: lambda p, q: min(f(p, q), 360 - f(p, q)))(ang)
result = {n: {"gun mm": round(max((g.translation - h.translation).length for (_, g), (_, h) in zip(A[n], B[n])) * 1000, 3), "gun deg": round(max(ang(g, h) for (_, g), (_, h) in zip(A[n], B[n])), 3),
    "other bones mm": round(max((p[k].translation - q[k].translation).length for (p, _), (q, _) in zip(A[n], B[n]) for k in p if k not in ARM) * 1000, 3), "hand mm": round(max((p[HD + "Hand"].translation - q[HD + "Hand"].translation).length for (p, _), (q, _) in zip(A[n], B[n])) * 1000, 1)} for n in sorted(A) if n in B}
