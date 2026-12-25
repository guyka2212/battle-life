# md remake: drops the faces of the first-person arms that the player can never see (exec'd by fp_clips.py once all clips are keyed).
# Every clip is sampled from the game's cameras (hip with HipNudge, aiming, and halfway between), with a wider view than the game allows and some tolerance on
# grazing faces; a face stays when one of its points is in view, turned to the camera and not behind another part of the arms. Guns are ignored (they may change). Two rings of neighbours stay as well.
from mathutils.bvhtree import BVHTree
TR_NUDGE = {"Pistol": [(0, .055, -.03)], "Rifle": [(0, .03, .10), (0, .02, .05)], "Shotgun": [(0, 0, 0), (0, .02, .05)], "SMG": [(0, 0, 0)]}; TR_NEAR = .01      # every HipNudge in use or proposed (long guns: 0, 0.02, 0.05); PlayerCameraRig.NearClip
TR_FOV = 108.; TR_ASP = 21 / 9
TR_EYE = {"Pistol": [(0, .13, .115)], "Rifle": [(0, .13, .165), (0, .13, .13), (0, .05, .15)], "SMG": [(0, .13, .165), (0, .05, .14)], "Shotgun": [(0, .13, .12), (0, .2, .16)]}      # eye while aiming in gun space (0.13 m behind the sights of the guns that use the set)
def trim_unseen(me_ob, steps=9):
    me = me_ob.data; me.calc_loop_triangles(); nv = len(me.vertices); T = np.array([t.vertices[:] for t in me.loop_triangles]); TP = np.array([t.polygon_index for t in me.loop_triangles]); names = [b.name for b in rig.data.bones]; ix = {me_ob.vertex_groups[n].index: k for k, n in enumerate(names) if n in me_ob.vertex_groups}; Wt = np.zeros((nv, len(names)), np.float32)
    for v in me.vertices:
        for g in v.groups:
            if g.group in ix: Wt[v.index, ix[g.group]] = g.weight
    Wt /= np.maximum(Wt.sum(1, keepdims=True), 1e-6); co = np.c_[np.array([v.co[:] for v in me.vertices]), np.ones(nv)]; seen = np.zeros(len(T), bool); views = 0; tv = math.tan(math.radians(TR_FOV / 2)); th = tv * TR_ASP; rig.animation_data_create()
    KEEP_ = os.environ.get("BL_KEEP_FACES", "")      # "<staged SK_FP_Arms.fbx>|<the full .blend it was cut from>": keep exactly the staged faces plus those that are new in the full mesh; nothing is sampled
    for nm, act in ({} if KEEP_ else ACTS).items():
        rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]; f0, f1 = act.frame_range; st = {"LMG": "Rifle", "EnergyRifle": "Rifle"}.get(nm.split("_")[2], nm.split("_")[2]); n = 4 if "Idle" in nm or "Fire" in nm or nm.endswith("ADS") else steps if "Walk" in nm else max(25, int(f1 - f0) // 6)
        for i in range(n):
            f = f0 + (f1 - f0) * i / max(1, n - 1); sc.frame_set(int(f)); A = np.array([np.array(rig.pose.bones[b].matrix @ RESTM[b].inverted()) for b in names]); P = np.einsum('vb,bij,vj->vi', Wt, A[:, :3], co); bv = BVHTree.FromPolygons(P.tolist(), T.tolist()); a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; N = np.cross(b - a, c - a); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); G = rig.pose.bones["RightHand"].matrix @ GRIP_R.inverted(); hips = [Matrix.Translation(Vector((-nu[0], nu[2], -nu[1]))) for nu in TR_NUDGE[st]]; cams = list(hips)
            if "Reload" not in nm and "Equip" not in nm:
                for e in TR_EYE[st]: C = G.copy(); C.translation = G @ Vector(e); cams += [C] + [mlerp(hip, C, .5) for hip in hips]
            for C in cams:                                                            # camera frame here: front -Y, up +Z
                views += 1; Ci = np.array(C.inverted()); eye = np.array(C.translation); Q = (a + b + c) / 3
                for X in (Q, a * .8 + Q * .2, b * .8 + Q * .2, c * .8 + Q * .2):
                    L_ = X @ Ci[:3, :3].T + Ci[:3, 3]; d = np.maximum(-L_[:, 1], 1e-4); V_ = eye - X; dist = np.linalg.norm(V_, axis=1); k = ~seen & (L_[:, 1] < -TR_NEAR) & (np.abs(L_[:, 0]) < d * th) & (np.abs(L_[:, 2]) < d * tv) & ((N * V_).sum(1) > -.12 * dist)
                    for j in np.nonzero(k)[0]:
                        r = Vector(V_[j] / dist[j]); h = bv.ray_cast(Vector(X[j]) + r * .0015, r, dist[j] - .03)
                        if h[0] is None: seen[j] = True
    rig.animation_data.action = None; vk = np.zeros(nv, bool); key = np.round(np.array([v.co[:] for v in me.vertices]) * 1e5).astype(np.int64); _, wid = np.unique(key, axis=0, return_inverse=True); wid = wid.ravel(); keep = seen.copy()
    for _ in range(2): w = np.zeros(wid.max() + 1, bool); w[wid[T[keep]].ravel()] = True; keep = w[wid[T]].any(1)
    if KEEP_:
        fb, bl = KEEP_.split("|"); ob0 = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=fb, use_anim=False); im_ = [o for o in bpy.data.objects if o not in ob0]; old = set().union(*[fkeys(o.data) for o in im_ if o.type == 'MESH']); [bpy.data.objects.remove(o, do_unlink=True) for o in im_]
        with bpy.data.libraries.load(bl) as (s_, d_): d_.objects = list(s_.objects)
        was = set().union(*[fkeys(o.data) for o in d_.objects if o and o.type == 'MESH']); key_ = [tuple(sorted(map(tuple, np.round(co[t, :3] * 1e5).astype(int)))) for t in T]; keep = np.array([k in old or k not in was for k in key_]); print("RESULT_JSON KEEP", len(old), len(was), int(keep.sum()), "new", sum(k not in was for k in key_))
    drop = set(range(len(me.polygons))) - set(TP[keep].tolist()); nrm_ = {}; bm = bmesh.new(); bm.from_mesh(me); li = bm.loops.layers.int.new("li_")
    for f in bm.faces:
        for l in f.loops: l[li] = l.index
    n0 = np.array([x.vector[:] for x in me.corner_normals]); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context='FACES'); bm.to_mesh(me); bm.free(); idx = np.empty(len(me.loops), np.int32); me.attributes["li_"].data.foreach_get("value", idx); me.attributes.remove(me.attributes["li_"]); me.normals_split_custom_set(n0[idx].tolist())
    return {"views": views, "triangles before": len(T), "seen": int(seen.sum()), "after": sum(len(p.vertices) - 2 for p in me.polygons)}
