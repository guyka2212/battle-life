# md remake: a gun's own reload clip, checked on the exported files. args: <any out png path> <arms folder> <anims fbx> <json> <gun> <clip> [old anims fbx]
# magazine, feed cover and both hands against the gun and each other, every 2nd frame (mm, <0 = inside); with [old anims fbx]: every clip that both files hold must be the same.
AR0 = list(SCRIPT_ARGS); RL_LIB = 1; SCRIPT_ARGS = AR0[:6] + ["0", "1", "100", "1"]; exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/fp_reload_sheet.py", encoding="utf-8").read())
from mathutils.bvhtree import BVHTree
ROT = Matrix((LOCAL_UP[GUNN].cross(LOCAL_FWD[GUNN]), -LOCAL_FWD[GUNN], LOCAL_UP[GUNN])).transposed().to_4x4(); result = {}; BGO = A_.guns[GUNN][[o.name.split(".")[0] for o in A_.guns[GUNN]].index("SM_Wpn_" + GUNN)]; gn = [g.name for g in A_.me.vertex_groups]; dom = [max(v.groups, key=lambda g: g.weight).group for v in A_.me.data.vertices]; LH = [i for i, d in enumerate(dom) if gn[d].startswith("Left")]; RH = [i for i, d in enumerate(dom) if gn[d].startswith("Right")]; dg = bpy.context.evaluated_depsgraph_get()
def tri(o): o.data.calc_loop_triangles(); return [t.vertices[:] for t in o.data.loop_triangles]
TR_ = {o.name: tri(o) for o in (BGO, MGO, CVO) if o}
def tree(o): V = [o.matrix_world @ v.co for v in o.data.vertices]; return BVHTree.FromPolygons(V, TR_[o.name]), V
WH = {}
def deep(bv, P, far=.03, tag=None, ids=None):
    """deepest point of P inside the closed surface bv: inside = all of five rays cross it an odd number of times"""
    w = 0.; at_ = None
    for i_, p in enumerate(P):
        q, n, _, d = bv.find_nearest(p, far)
        if q is None or (p - q).dot(n) >= 0 or d <= w: continue
        ok = True
        for r in RAYS:
            c, o = 0, p.copy()
            while c < 60:
                h = bv.ray_cast(o, r)
                if h[0] is None: break
                c += 1; o = h[0] + r * 1e-5
            ok &= c % 2 == 1
        if ok: w = d; at_ = i_
    if tag and at_ is not None and w * 1000 > WH.get(tag, (0,))[0]: WH[tag] = (round(w * 1000, 1), FN[0], gn[dom[ids[at_]]], [round(c * 1000) for c in GI[0] @ P[at_]])
    return round(-w * 1000, 1)
RAYS = [Vector(v).normalized() for v in ((.31, .52, .79), (-.62, .21, -.75), (.9, -.3, .11), (-.2, -.93, .3), (.05, .7, -.7))]; FN, GI = [0], [0]; rows = {}; D_, A2 = J_["detach_frame"], J_["attach_frame"]
for f in ([int(v) for v in os.environ['BL_FRAMES'].split(',')] if os.environ.get('BL_FRAMES') else range(0, J_["frames"] + 1, int(os.environ.get('BL_STEP', '2')))):
    GM = put(f); FN[0] = f; GI[0] = (GM.normalized() @ ROT).inverted(); dg.update(); e = A_.me.evaluated_get(dg); m = e.to_mesh(); V = [A_.me.matrix_world @ v.co for v in m.vertices]; L_, RI = [V[i] for i in LH], [V[i] for i in RH]; e.to_mesh_clear(); bb, bv_ = tree(BGO); bm_, mv = tree(MGO); r = {"left/gun": deep(bb, L_, tag='left/gun', ids=LH), "left/mag": deep(bm_, L_, tag='left/mag', ids=LH), "right/mag": deep(bm_, RI, tag='right/mag', ids=RH)}
    if D_ < f < A2: r["mag/gun"] = min(deep(bb, mv), deep(bm_, bv_))
    if CVO: bc, cv = tree(CVO); r["left/cover"] = deep(bc, L_, tag='left/cover', ids=LH); r["cover/gun"] = min(deep(bb, cv), deep(bc, bv_)); r["cover/mag"] = min(deep(bm_, cv), deep(bc, mv))
    rows[f] = r
result["deepest: mm, frame, bone, point in gun space mm"] = WH; KS = sorted({k for r in rows.values() for k in r}); result[CLIPN] = {k: {"deepest": min(r.get(k, 0) for r in rows.values()), "frames deeper than 2 mm": {f: r[k] for f, r in rows.items() if r.get(k, 0) < -2}} for k in KS}
if len(AR0) > 6:
    a0 = set(bpy.data.actions); bpy.ops.import_scene.fbx(filepath=AR0[6]); old = {x.name.split("|")[-1].split(".")[0]: x for x in bpy.data.actions if x not in a0}; w = {}
    def ev(rg, a, x): play(rg, a, x); bpy.context.view_layer.update(); return {b.name: b.matrix.copy() for b in rg.pose.bones}
    for n, a in old.items():
        b = A_.acts[n]; d = 0
        for q in range(9): fa, fb = [int(round(z.frame_range[0] + (z.frame_range[1] - z.frame_range[0]) * q / 8)) for z in (a, b)]; P, Q = ev(A_.rig, a, fa), ev(A_.rig, b, fb); d = max(d, max((P[k].translation - Q[k].translation).length * 1000 for k in P))
        w[n] = [round(d, 3), tuple(a.frame_range) == tuple(b.frame_range)]
    result["different clips: mm, same length"] = {n: v for n, v in w.items() if v[0] > .01 or not v[1]}; result["clips in both"] = len(w); result["largest difference mm"] = max(v[0] for v in w.values()); result["same length"] = all(v[1] for v in w.values()); result["new"] = sorted(set(A_.acts) - set(old)); result["missing"] = sorted(set(old) - set(A_.acts))
