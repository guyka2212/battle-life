# md remake: shipped Walker against the staged one, both read back from their FBX files. args: <staged fbx>
import bpy, math, numpy as np
ROOT = r"C:/Users/User/Documents/battle life/battle lifebattle life/"; ART = ROOT + "Assets/_BattleLife/Art/"; result = {}
def imp(p, an=False): a = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p, use_anim=an); return [o for o in bpy.data.objects if o not in a]
O = imp(ART + "Models/Characters/SK_Zombie_Walker.fbx"); N = imp(SCRIPT_ARGS[0]); C = imp(ART + "Animations/SK_Zombie_Walker_Anims.fbx", True); rig = lambda x: next(o for o in x if o.type == 'ARMATURE'); A, B = rig(O), rig(N)
bad = []; mxp = mxa = 0
for b in A.data.bones:
    c = B.data.bones.get(b.name)
    if c is None: bad.append(b.name + " missing"); continue
    dp = (b.head_local - c.head_local).length; an = math.degrees((b.matrix_local.inverted() @ c.matrix_local).to_quaternion().angle); mxp, mxa = max(mxp, dp), max(mxa, an)
    if (b.parent and b.parent.name) != (c.parent and c.parent.name) or dp > 1e-4 or an > .05: bad.append(b.name)
result["bones"] = dict(old=len(A.data.bones), new=len(B.data.bones), bad=bad, max_mm=round(mxp * 1000, 4), max_deg=round(mxa, 4)); result["rig_names"] = [A.name, B.name]; result["empties_new"] = [o.name for o in N if o.type == 'EMPTY']
acts = [a for a in bpy.data.actions if "A_Zombie" in a.name]; miss = set()
for a in acts:
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for f in cb.fcurves:
                    if "pose.bones" in f.data_path and f.data_path.split('"')[1] not in B.data.bones: miss.add(f.data_path.split('"')[1])
result["clips"] = {a.name: list(a.frame_range) for a in acts}; result["clip_bones_missing"] = sorted(miss)
for o in [x for x in O + N if x.type == 'MESH']:
    me = o.data; me.calc_loop_triangles(); M = o.matrix_world; co = np.array([M @ v.co for v in me.vertices]); t = np.array([l.vertices[:] for l in me.loop_triangles]); ar = np.linalg.norm(np.cross(co[t[:, 1]] - co[t[:, 0]], co[t[:, 2]] - co[t[:, 0]]), axis=1) / 2
    uv = np.array([d.uv[:] for d in me.uv_layers[0].data]); W = [[g.weight for g in v.groups if g.weight > 1e-4] for v in me.vertices]; su = np.array([sum(w) for w in W]); slots = {}
    for l in me.loop_triangles: k = me.materials[l.material_index].name if me.materials else "none"; slots[k] = slots.get(k, 0) + 1
    fn = np.array([l.normal[:] for l in me.loop_triangles]); cn = np.array([n.vector[:] for n in me.corner_normals]); lt = np.array([l.loops[:] for l in me.loop_triangles]); ag = (cn[lt].mean(1) * fn).sum(1); uvt = uv[lt]; ua = np.abs((uvt[:, 1, 0] - uvt[:, 0, 0]) * (uvt[:, 2, 1] - uvt[:, 0, 1]) - (uvt[:, 2, 0] - uvt[:, 0, 0]) * (uvt[:, 1, 1] - uvt[:, 0, 1])) / 2
    result[("new " if o in N else "old ") + o.name] = dict(tris_per_slot=slots, verts=len(co), parent=o.parent and o.parent.name, uv_layers=[u.name for u in me.uv_layers], uv_range=[round(float(uv.min()), 3), round(float(uv.max()), 3)], uv_zero_tris=int((ua < 1e-10).sum()), size=(co.max(0) - co.min(0)).round(3).tolist(), zmin=round(float(co[:, 2].min()), 4), max_influences=max(map(len, W)), unweighted=int((su < 1e-4).sum()), weight_sum=[round(float(su.min()), 3), round(float(su.max()), 3)], zero_area=int((ar < 1e-9).sum()), normals_against_face=int((ag < -.2).sum()), groups=len(o.vertex_groups))
