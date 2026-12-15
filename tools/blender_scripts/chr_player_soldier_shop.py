# md: shop portraits for the 6 SK_Player_Soldier skins - soldier holding the assault rifle (low-ready, two hands).
# Render-only: poses the shared rig with temporary IK constraints and a temporary copy of SM_Wpn_AssaultRifle parented to
# Socket_Weapon_R. Nothing is applied to the rest pose and nothing is exported; everything is restored/removed at the end.
# Needs chr_player_soldier.py and wpn_assault_rifle.py to have been built in this Blender session.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())

NAME = "SK_Player_Soldier"
ROOT = r"C:/Users/User/Documents/battle life/battle lifebattle life/"
TEX = ROOT + "Assets/_BattleLife/Art/Models/Characters/Textures/"
SHOP = ROOT + "Assets/_BattleLife/Resources/ShopIcons/"
SKINS = ["Recruit", "Arctic", "DesertOps", "CrimsonVanguard", "NeonCyan", "ApexWarden"]

vl = bpy.context.view_layer
rig = bpy.data.objects[NAME + "_Rig"]
lod0 = bpy.data.objects[NAME + "_LOD0"]
crest = bpy.data.objects[NAME + "_Crest"]
sock_r = bpy.data.objects["Socket_Weapon_R"]
coll = bpy.data.collections["BL_" + NAME]
src_rifle = bpy.data.objects["SM_Wpn_AssaultRifle"]
src_mag = bpy.data.objects["SM_Wpn_AssaultRifle_Mag"]
tmp = []          # temporary objects to delete at the end

# ------------------------------------------------------------------ pose (armature-space rotation deltas per bone)
pb = rig.pose.bones
for p in pb:
    p.rotation_mode = 'XYZ'
def rot(bone, ax, deg):
    """Rotate a pose bone by deg about an armature-space axis (applied on top of the parent's pose)."""
    b = rig.data.bones[bone]
    Mr = b.matrix_local.to_3x3()
    Q = Matrix.Rotation(math.radians(deg), 3, ax)
    L = Mr.inverted() @ Q @ Mr
    p = pb[bone]
    p.rotation_euler = (L @ p.rotation_euler.to_matrix()).to_euler('XYZ')
rot("Spine", 'X', 4); rot("Spine", 'Z', -7)
rot("Chest", 'X', 3); rot("Chest", 'Z', -10)
rot("Neck", 'Z', 7); rot("Head", 'X', -3); rot("Head", 'Z', 4)
rot("LeftUpperLeg", 'Y', -6); rot("LeftUpperLeg", 'X', -8)
rot("LeftLowerLeg", 'X', 6)
rot("LeftFoot", 'X', 2); rot("LeftFoot", 'Y', 6); rot("LeftFoot", 'Z', 12)
rot("RightUpperLeg", 'Y', 7); rot("RightUpperLeg", 'X', 6)
rot("RightLowerLeg", 'X', 4)
rot("RightFoot", 'X', -10); rot("RightFoot", 'Y', -7); rot("RightFoot", 'Z', -18)
vl.update()
MW = rig.matrix_world
def head(b):
    return MW @ pb[b].head
RS, LS = head("RightUpperArm"), head("LeftUpperArm")

# ------------------------------------------------------------------ rifle placement (world), low-ready across the body
f = Vector((math.sin(math.radians(24)) * math.cos(math.radians(12)), -math.cos(math.radians(24)) * math.cos(math.radians(12)),
            -math.sin(math.radians(12)))).normalized()            # barrel direction
up = (Vector((0, 0, 1)) - f * f.z).normalized()
Yl = -f; Zl = up; Xl = Yl.cross(Zl).normalized()               # rifle local axes (X = gun's left side)
grip = RS + Vector((0.07, -0.33, -0.36))
Mrifle = Matrix((Xl, Yl, Zl)).transposed().to_4x4(); Mrifle.translation = grip
rifle = src_rifle.copy(); coll.objects.link(rifle); tmp.append(rifle)
rifle.parent = None; rifle.matrix_world = Mrifle
mag = src_mag.copy(); coll.objects.link(mag); tmp.append(mag)
mag.parent = rifle; mag.matrix_parent_inverse = src_mag.matrix_parent_inverse.copy()
for c in list(src_rifle.children):
    pass

# ------------------------------------------------------------------ IK targets
def empty(name, loc):
    e = bpy.data.objects.new(name, None); coll.objects.link(e); e.location = loc; tmp.append(e); return e
r_wrist = grip - Xl * 0.03 + Yl * 0.07 - Zl * 0.075
r_dir = (f * 0.35 + Xl * 0.55 - Zl * 0.35).normalized()
hg = grip + f * 0.37 - Zl * 0.055
l_wrist = hg - f * 0.07 + Xl * 0.035 - Zl * 0.035
l_dir = (f * 0.75 - Xl * 0.35 + Zl * 0.25).normalized()
tr_r = empty("ShopIK_R", r_wrist); tr_l = empty("ShopIK_L", l_wrist)
ai_r = empty("ShopAim_R", r_wrist + r_dir * 0.3); ai_l = empty("ShopAim_L", l_wrist + l_dir * 0.3)
po_r = empty("ShopPole_R", RS + Vector((-0.35, 0.3, -0.45)))
po_l = empty("ShopPole_L", LS + Vector((0.35, -0.05, -0.5)))
cons = []
def ik(lower, tgt, pole):
    c = pb[lower].constraints.new('IK'); c.target = tgt; c.pole_target = pole; c.chain_count = 2; cons.append((lower, c))
    return c
def dtrack(hand, tgt):
    c = pb[hand].constraints.new('DAMPED_TRACK'); c.target = tgt; c.track_axis = 'TRACK_Y'; cons.append((hand, c))
ik_r = ik("RightLowerArm", tr_r, po_r); ik_l = ik("LeftLowerArm", tr_l, po_l)
dtrack("RightHand", ai_r); dtrack("LeftHand", ai_l)
def score(side, pole):
    vl.update()
    sh, el, wr = head(side + "UpperArm"), head(side + "LowerArm"), MW @ pb[side + "LowerArm"].tail
    ax = (wr - sh).normalized()
    pe = el - sh; pe -= ax * pe.dot(ax)
    pp = pole.location - sh; pp -= ax * pp.dot(ax)
    return pe.normalized().dot(pp.normalized()) if pe.length > 1e-6 and pp.length > 1e-6 else -1
best = {}
for side, c, pole in (("Right", ik_r, po_r), ("Left", ik_l, po_l)):
    sc = []
    for ang in (-90, 0, 90, 180):
        c.pole_angle = math.radians(ang); sc.append((score(side, pole), ang))
    s_, a_ = max(sc); c.pole_angle = math.radians(a_); best[side] = (a_, round(s_, 3))
vl.update()
err = {"R": round(((MW @ pb["RightLowerArm"].tail) - r_wrist).length, 4),
       "L": round(((MW @ pb["LeftLowerArm"].tail) - l_wrist).length, 4)}

# rifle follows the right hand: parent to Socket_Weapon_R keeping the placed transform
vl.update()
rifle.parent = sock_r
rifle.matrix_parent_inverse = sock_r.matrix_world.inverted()
rifle.matrix_world = Mrifle
vl.update()

# ------------------------------------------------------------------ skins
mt = lod0.active_material.node_tree.nodes
nb, ne, nm = mt["Image Texture"], mt["Image Texture.001"], mt["Image Texture.002"]
orig_imgs = (nb.image, ne.image, nm.image)
def img(path, data):
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    return im
def use(sid):
    nb.image = img(TEX + "T_Player_Soldier_%s_BaseColor.png" % sid, False)
    ne.image = img(TEX + "T_Player_Soldier_%s_Emission.png" % sid, False)
    nm.image = img(TEX + ("T_Player_Soldier_ApexWarden_MaskMap.png" if sid == "ApexWarden" else "T_Player_Soldier_MaskMap.png"), True)
    crest.hide_render = sid != "ApexWarden"

# ------------------------------------------------------------------ render
st = Stage(NAME + "_Shop", coll, [lod0, crest, rifle, mag], floor_z=0.0)
crest_hidden = crest.hide_render
outs = []
TARGET = Vector((0.0, -0.05, 0.98))
try:
    for sid in SKINS:
        use(sid)
        outs.append(st.shoot(SHOP + "skin_char_%s.png" % sid.lower(), yaw_deg=-34, pitch_deg=4, res=(512, 836),
                             dist=2.95, target=TARGET))
    sheet = stitch(outs, LOG_BLENDER + "/" + NAME + "_shop_poses.png", cols=6)
finally:
    st.cleanup()
    # restore: skin images, crest, pose, constraints, temp objects
    nb.image, ne.image, nm.image = orig_imgs
    crest.hide_render = False
    for bn, c in cons:
        pb[bn].constraints.remove(c)
    for p in pb:
        p.rotation_euler = (0, 0, 0); p.location = (0, 0, 0); p.rotation_quaternion = (1, 0, 0, 0)
    for o in tmp[::-1]:
        bpy.data.objects.remove(o, do_unlink=True)
    vl.update()

result = {"shop": [rel(p) for p in outs], "sheet": rel(sheet), "pole": best, "ik_err_m": err,
          "grip": [round(x, 3) for x in grip]}
