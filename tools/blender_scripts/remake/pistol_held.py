# md remake: the soldier (final/next) with the pistol in both hands, mounted on the hold sockets like CharacterAnimator does; shipped pistol on top, new one below.
#   args: <out png> <clip:frame> <views: body,back,r_out,r_in,r_low,l_out,l_in,l_back> [tile height] [samples] [new only 0/1]        BL_GUN_DIR as in fp_view.py, BL_SOLDIER = another soldier fbx
A0 = list(SCRIPT_ARGS); FP_LIB = 1; SCRIPT_ARGS = [A0[0], "", "", "Pistol", "x", A0[3] if len(A0) > 3 else "360", A0[4] if len(A0) > 4 else "12", "1"]
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/fp_view.py", encoding="utf-8").read())
NX = FRD + "final/next/"; b0 = set(bpy.data.actions); q0 = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=NX + "SK_Player_Soldier_Anims.fbx"); AC = {a.name.split("|")[-1]: a for a in bpy.data.actions if a not in b0}
for o in [o for o in bpy.data.objects if o not in q0]: bpy.data.objects.remove(o, do_unlink=True)
SO = imp(os.environ.get("BL_SOLDIER") or NX + "SK_Player_Soldier.fbx"); RG = next(o for o in SO if o.type == 'ARMATURE'); ST = FRD + "final"; sm_ = sold_mat(1)
for o in SO:
    if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(sm_); o.hide_render = o.name.split(".")[0] not in ("SK_Player_Soldier_LOD0", "SK_Player_Soldier_GloveL_Closed_LOD0")
sock = {k: next(o for o in SO if o.name.startswith("Socket_Weapon_%s_Pistol" % k)) for k in "RL"}; G = {}
for g in ("PistolOld", "Pistol"):
    for k in "RL":
        ob = gun_obs(g); b = root(ob, 0); b.parent = sock[k]; b.matrix_parent_inverse = Matrix.Identity(4); b.matrix_basis = Matrix.Diagonal((*b.scale, 1)); G[g + k] = ob
c_, f_ = A0[1].split(":"); play(RG, AC["A_Soldier_" + c_], int(AC["A_Soldier_" + c_].frame_range[0]) + int(f_)); bpy.context.view_layer.update()
for m in bpy.data.materials: cull(m)
def hand(k, d, up, size):
    """camera fixed to the gun: d = direction to the camera in gun space (barrel -Y, up +Z, +X = the gun's left side)"""
    s = sock[k].matrix_world; M = Matrix.Translation(s.translation) @ s.to_quaternion().to_matrix().to_4x4() @ Matrix.Rotation(-math.pi / 2, 4, 'X'); T = M @ Vector((0, .0, -.035)); d = (M.to_3x3() @ Vector(d)).normalized(); u = M.to_3x3() @ Vector(up); x = u.cross(d).normalized(); R_ = Matrix((x, d.cross(x), d)).transposed().to_4x4(); R_.translation = T + d * .45; cam.matrix_world = R_; cam.data.angle_y = 2 * math.atan(size / 2 / .45); cam.data.clip_start = .12
VW = {"r_out": ("R", (-1, -.25, .1), (0, 0, 1)), "r_in": ("R", (1, -.25, .1), (0, 0, 1)), "r_low": ("R", (.5, -.5, -1), (0, 0, 1)), "r_back": ("R", (.35, 1, .35), (0, 0, 1)), "l_out": ("L", (1, -.25, .1), (0, 0, 1)), "l_in": ("L", (-1, -.25, .1), (0, 0, 1)), "l_back": ("L", (-.35, 1, .35), (0, 0, 1))}
rows = []
for g in (("Pistol",) if len(A0) > 5 and A0[5] == "1" else ("PistolOld", "Pistol")):
    for k, ob in G.items():
        for o in ob: o.hide_render = k[:-1] != g
    row = []
    for v in A0[2].split(","):
        if v in ("body", "back"): cam.data.clip_start = .01; row.append(shot({"body": -28, "back": 150}[v], 6, (0, -.1, 1.25), 1.0, 1.0))
        else: hand(*VW[v], .24); row.append(render(TH, 1.0))
    rows.append(row)
grid(rows, A0[0].rsplit("/", 1)[1])
