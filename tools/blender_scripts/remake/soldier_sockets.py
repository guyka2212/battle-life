# md remake: hold sockets on the finished soldier (nothing else changes). args: <folder with SK_Player_Soldier_v2.blend> <out folder>
# Socket_Weapon_R_Pistol / _Rifle / _Smg are moved so the grip really sits in the closed right glove (it used to float about 6 cm beside the hand);
# Socket_Weapon_L_Pistol is new, child of Socket_Weapon_L. The game puts a gun on them with identity position and rotation. 21 bones, meshes and weights are untouched.
import os
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/pistol_hold.py", encoding="utf-8").read())
ST, OUTD = SCRIPT_ARGS[:2]; NAME = "SK_Player_Soldier"; TD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"; assert "Assets" not in OUTD; os.makedirs(OUTD, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=ST + "/" + NAME + "_v2.blend"); vl = bpy.context.view_layer; rig = bpy.data.objects[NAME + "_Rig"]; vl.update()
def hold_socket(sd, K, st="Pistol"):
    n = "Socket_Weapon_%s_%s" % (sd[0], st); p = bpy.data.objects["Socket_Weapon_" + sd[0]]; e = bpy.data.objects.get(n) or bpy.data.objects.new(n, None)
    if not e.users_collection: p.users_collection[0].objects.link(e)
    e.parent = p; e.matrix_parent_inverse = Matrix.Identity(4); e.matrix_basis = p.matrix_world.inverted() @ rig.matrix_world @ rig.data.bones[sd + "Hand"].matrix_local @ K.inverted() @ RX90; return e
hold_socket("Right", KRP); hold_socket("Left", KLP); hold_socket("Right", KRG, "Rifle"); hold_socket("Right", KRS, "Smg"); vl.update()
lods = [bpy.data.objects[NAME + "_LOD%d" % i] for i in range(3)]; crest = bpy.data.objects[NAME + "_Crest"]; socks = [o for o in bpy.data.objects if o.name.startswith("Socket_")]; hid = {o: (o.hide_get(), o.hide_render) for o in lods + [crest]}
for o in vl.objects: o.select_set(False)
for o in [rig, crest] + lods + socks: o.hide_set(False); o.hide_render = False; o.select_set(True)
vl.objects.active = rig; _old = open(TD + "chr_player_soldier.py", encoding="utf-8").read(); path = OUTD + "/" + NAME + ".fbx"; exec(_old[_old.index("bpy.ops.export_scene.fbx("):_old.index("rel_t = lambda")])
for o, (a, b) in hid.items(): o.hide_set(a); o.hide_render = b
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "/" + NAME + "_v2.blend", compress=True); result = {"sockets": sorted(o.name for o in socks), "bones": len(rig.data.bones)}
