# md remake: is the split soldier the same soldier? args: <old soldier fbx> <new soldier fbx>. Compares the two exported files corner by corner: position, UV, normal, weights.
import bpy, collections
def load(p):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.import_scene.fbx(filepath=p, use_anim=False); bpy.context.view_layer.update(); d = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        m = o.data; uv = m.uv_layers[0].data; W = [tuple(sorted((o.vertex_groups[g.group].name, round(g.weight, 3)) for g in v.groups if g.weight > 1e-4)) for v in m.vertices]; P = [tuple(round(c, 4) + 0. for c in o.matrix_world @ v.co) for v in m.vertices]
        d[o.name] = dict(pos=collections.Counter(tuple(sorted((P[m.loops[l].vertex_index], tuple(round(c, 4) + 0. for c in uv[l].uv), W[m.loops[l].vertex_index]) for l in p.loop_indices)) for p in m.polygons),
            nrm={(P[m.loops[l].vertex_index], tuple(round(c, 4) + 0. for c in uv[l].uv), p_): m.corner_normals[l].vector.copy() for p in m.polygons for p_ in [tuple(round(c, 3) + 0. for c in p.center)] for l in p.loop_indices}, mats=[s.name.split(".")[0] for s in m.materials], tris=len(m.polygons))
    return d
A, B = load(SCRIPT_ARGS[0]), load(SCRIPT_ARGS[1]); N = "SK_Player_Soldier_"; result = {}
for i in range(3):
    a, b, o, c = A[N + "LOD%d" % i], B[N + "LOD%d" % i], B[N + "GloveL_Open_LOD%d" % i], B[N + "GloveL_Closed_LOD%d" % i]; n = {**b["nrm"], **o["nrm"]}; miss = [k for k in a["nrm"] if k not in n]
    uv = lambda q, right=None: {k[1] for k in q["nrm"]}; result["LOD%d" % i] = {"body + open glove = old mesh": b["pos"] + o["pos"] == a["pos"], "worst normal deg": round(max(a["nrm"][k].angle(n[k]) for k in a["nrm"] if k in n) * 57.3, 2), "corners not matched": len(miss), "tris body, open, closed": [b["tris"], o["tris"], c["tris"]], "closed glove UVs all from the old mesh": uv(c) <= uv(a), "materials": [b["mats"], o["mats"], c["mats"]], "closed weights": sorted({w for f in c["pos"] for q in f for w in q[2]})}
