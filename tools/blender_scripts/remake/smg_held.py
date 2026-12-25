# md remake: the soldier with a long gun of the Smg clip set, mounted on Socket_Weapon_R_Smg like the game does; back faces culled.
#   args: <out png> <anims fbx> <clip:frame,clip:frame> <gun: SMG|Shotgun> [tile height] [samples]      one row per clip: body, back, right hand outside, left hand front / outside / below
A0 = list(SCRIPT_ARGS); FP_LIB = 1; SCRIPT_ARGS = [A0[0], "", "", A0[3], "x", A0[4] if len(A0) > 4 else "360", A0[5] if len(A0) > 5 else "10", "1"]
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/fp_view.py", encoding="utf-8").read())
b0 = set(bpy.data.actions); q0 = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=A0[1]); AC = {a.name.split("|")[-1]: a for a in bpy.data.actions if a not in b0}
for o in [o for o in bpy.data.objects if o not in q0]: bpy.data.objects.remove(o, do_unlink=True)
SO = imp(FRD + "final/next/SK_Player_Soldier.fbx"); RG = next(o for o in SO if o.type == 'ARMATURE'); ST = FRD + "final"; sm_ = sold_mat(1)
for o in SO:
    if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(sm_); o.hide_render = o.name.split(".")[0] not in ("SK_Player_Soldier_LOD0", "SK_Player_Soldier_GloveL_Open_LOD0")
s = next(o for o in SO if o.name.startswith("Socket_Weapon_R_Smg")); ob = gun_obs(A0[3]); b = root(ob, 0); b.parent = s; b.matrix_parent_inverse = Matrix.Identity(4); b.matrix_basis = Matrix.Diagonal((*b.scale, 1))
for m in bpy.data.materials: cull(m)
def hand(p, d, size):
    """camera fixed to the gun: p = target, d = direction to the camera in gun space (barrel -Y, up +Z, +X = the gun's left side)"""
    M = Matrix.Translation(s.matrix_world.translation) @ s.matrix_world.to_quaternion().to_matrix().to_4x4() @ Matrix.Rotation(-math.pi / 2, 4, 'X'); T = M @ Vector(p); d = (M.to_3x3() @ Vector(d)).normalized(); x = (M.to_3x3() @ Vector((0, 0, 1))).cross(d).normalized(); R_ = Matrix((x, d.cross(x), d)).transposed().to_4x4(); R_.translation = T + d * .5; cam.matrix_world = R_; cam.data.angle_y = 2 * math.atan(size / 2 / .5); cam.data.clip_start = .15
rows = []
for cf in A0[2].split(","):
    c, f = cf.split(":"); a = AC["A_Soldier_" + c]; play(RG, a, int(a.frame_range[0]) + int(f)); bpy.context.view_layer.update(); row = []; cam.data.clip_start = .01
    for y in (-28, 150): row.append(shot(y, 6, (0, -.1, 1.25 if "Crouch" not in c else .9), 1.0, 1.0))
    for p, d in (((0, .02, -.03), (-1, -.25, .1)), ((0, -.15, -.05), (.35, -1, .1)), ((0, -.15, -.05), (1, -.2, .1)), ((0, -.12, -.05), (.4, -.5, -1))): hand(p, d, .30); row.append(render(TH, 1.0))
    rows.append(row)
grid(rows, A0[0].rsplit("/", 1)[1])
