# md remake: wrists close up, back faces culled. args: <out png> <anims fbx> <soldier fbx[,soldier fbx]> <clip:frame:L|R,...> [LODs, default 0,1,2] [tile height] [samples]
# one row per clip and LOD, for each soldier: the wrist from the outside of the bend, from the side and from the inside (camera fixed to the forearm and the bend).
A0 = list(SCRIPT_ARGS); FP_LIB = 1; SCRIPT_ARGS = [A0[0], "", "", "Pistol", "x", A0[5] if len(A0) > 5 else "260", A0[6] if len(A0) > 6 else "8", "1"]
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/fp_view.py", encoding="utf-8").read())
b0 = set(bpy.data.actions); q0 = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=A0[1]); AC = {a.name.split("|")[-1]: a for a in bpy.data.actions if a not in b0}
for o in [o for o in bpy.data.objects if o not in q0]: bpy.data.objects.remove(o, do_unlink=True)
ST = FRD + "final"; sm_ = sold_mat(1); SO = [imp(p) for p in A0[2].split(",")]
for so in SO:
    for o in so:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(sm_)
for m in bpy.data.materials: cull(m)
rows = []; result = {}
for cf in A0[3].split(","):
    c, f, k = cf.split(":"); a = AC["A_Soldier_" + c]; sd = {"L": "Left", "R": "Right"}[k]; glove = "Closed" if c.startswith("Pistol") else "Open"
    for lod in (A0[4] if len(A0) > 4 else "0,1,2").split(","):
        row = []
        for so in SO:
            for q in SO:
                for o in q:
                    if o.type == 'MESH': o.hide_render = q is not so or o.name.split(".")[0] not in ("SK_Player_Soldier_LOD" + lod, "SK_Player_Soldier_GloveL_%s_LOD%s" % (glove, lod))
            r = next(o for o in so if o.type == 'ARMATURE'); play(r, a, int(a.frame_range[0]) + int(f)); bpy.context.view_layer.update(); P = r.pose.bones; w = r.matrix_world @ P[sd + "Hand"].head; e = r.matrix_world @ P[sd + "LowerArm"].head
            y = (r.matrix_world.to_3x3() @ P[sd + "Hand"].matrix.to_3x3().col[1]).normalized(); fa = (w - e).normalized(); result[cf] = round(math.degrees(fa.angle(y)), 1); out = (fa - y).normalized(); n = fa.cross(y).normalized()
            for d in (out, n, -n): d = (d + .15 * out).normalized(); x = fa.cross(d).normalized(); R_ = Matrix((x, d.cross(x), d)).transposed().to_4x4(); R_.translation = w + d * .45; cam.matrix_world = R_; cam.data.angle_y = 2 * math.atan(.13 / .45); cam.data.clip_start = .2; row.append(render(TH, 1.0))
        rows.append(row)
grid(rows, A0[0].rsplit("/", 1)[1])
