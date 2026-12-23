# md remake: numeric comparison of the staged FBXs with the shipped ones. args: <staging folder> [folder with the original Characters/ and Weapons/ FBXs, once Assets holds the new ones]
import bpy, math
from mathutils import Matrix
ART = r"C:/Users/User/Documents/battle life/battle lifebattle life/Assets/_BattleLife/Art/Models/" if len(SCRIPT_ARGS) < 2 else SCRIPT_ARGS[1] + "/"; ST = SCRIPT_ARGS[0]; result = {}
def load(p):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials):
        for x in list(c): c.remove(x)
    bpy.ops.import_scene.fbx(filepath=p, use_anim=False); bpy.context.view_layer.update(); out = dict(bones={}, tail={}, parent={}, emp={}, mesh={}, objpar={})
    for o in bpy.data.objects:
        out["objpar"][o.name] = (o.parent.name if o.parent else None, o.parent_bone)
        if o.type == 'ARMATURE':
            for b in o.data.bones: out["bones"][b.name] = o.matrix_world @ b.matrix_local; out["tail"][b.name] = o.matrix_world @ b.tail_local; out["parent"][b.name] = b.parent.name if b.parent else None
        elif o.type == 'EMPTY': out["emp"][o.name] = o.matrix_world.copy()
        elif o.type == 'MESH':
            c = [o.matrix_world @ v.co for v in o.data.vertices]; g = [sum(x.weight for x in v.groups) for v in o.data.vertices] if o.vertex_groups else []
            out["mesh"][o.name] = dict(tris=sum(len(p.vertices) - 2 for p in o.data.polygons), slot_tris={m.name.split('.')[0]: sum(len(p.vertices) - 2 for p in o.data.polygons if p.material_index == i) for i, m in enumerate(o.data.materials)}, mats=[m.name for m in o.data.materials], min=[round(min(v[i] for v in c), 3) for i in range(3)], max=[round(max(v[i] for v in c), 3) for i in range(3)], uv=[u.name for u in o.data.uv_layers], scale=[round(x, 4) for x in o.matrix_world.to_scale()], origin=[round(x, 4) for x in o.matrix_world.translation], groups=len(o.vertex_groups), max_infl=max((sum(x.weight > 0 for x in v.groups) for v in o.data.vertices), default=0), weight_sum=[round(min(g), 3), round(max(g), 3)] if g else None)
    return out
def ang(a, b): return math.degrees((a.to_quaternion().inverted() @ b.to_quaternion()).angle)
def dist(a, b): return (a.translation - b.translation).length * 1000
for tag, a, b in (("soldier", ART + "Characters/SK_Player_Soldier.fbx", ST + "/SK_Player_Soldier.fbx"), ("rifle", ART + "Weapons/SM_Wpn_AssaultRifle.fbx", ST + "/SM_Wpn_AssaultRifle.fbx")):
    A, B = load(a), load(b); r = dict(old_mesh=A["mesh"], new_mesh=B["mesh"]); f = lambda d, k: min(x % 360 for x in (d, -d)) if k else d
    if A["bones"]:
        r["bones"] = dict(old=len(A["bones"]), new=len(B["bones"]), same_names=set(A["bones"]) == set(B["bones"]), same_parents=A["parent"] == B["parent"], max_head_mm=round(max(dist(A["bones"][k], B["bones"][k]) for k in A["bones"] if k in B["bones"]), 4), max_tail_mm=round(max((A["tail"][k] - B["tail"][k]).length * 1000 for k in A["bones"] if k in B["bones"]), 4), max_rot_deg=round(max(f(ang(A["bones"][k], B["bones"][k]), 1) for k in A["bones"] if k in B["bones"]), 4))
    r["empties"] = {k: ([round(dist(A["emp"][k], B["emp"][k]), 3), round(f(ang(A["emp"][k], B["emp"][k]), 1), 3), A["objpar"][k] == B["objpar"][k]] if k in A["emp"] and k in B["emp"] else "ONLY IN " + ("old" if k in A["emp"] else "new")) for k in sorted(set(A["emp"]) | set(B["emp"]))}
    r["EMPTY_SLOTS"] = {n: [k for k, v in q["slot_tris"].items() if not v and (n not in A["mesh"] or A["mesh"][n]["slot_tris"].get(k, 1))] for n, q in B["mesh"].items()}      # must be empty lists
    result[tag] = r
