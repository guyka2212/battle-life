# md: lobby animations on the shared 21-bone Humanoid rig (30 fps, in place, no root travel).
#   SK_Player_Soldier: A_Soldier_RifleIdle (loop), A_Soldier_RifleWalk (loop, 1.0 s), A_Soldier_RifleFire (loop, 0.6 s, 3 kicks)
#   SK_Zombie_Walker / Runner / Tank: A_Zombie_Walk (loop), A_Zombie_Death (1.2 s, no loop)
# Soldier arms are solved with temporary IK to a procedural rifle path (right hand fixed in rifle space, left hand on the
# handguard); the solved pose is captured per frame and keyed as local bone rotations, then the constraints are removed.
# The rifle mount (Socket_Weapon_R_Rifle, child of Socket_Weapon_R) is the exact rifle transform used here; parent
# SM_Wpn_AssaultRifle to it with an identity local transform. Each clip is an NLA strip with the exact clip name, exported
# as its own FBX take. Needs chr_player_soldier.py, wpn_assault_rifle.py and the three zombies built in this session.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())

FPS = 30
scene = bpy.context.scene
scene.render.fps = FPS; scene.render.fps_base = 1.0
vl = bpy.context.view_layer
ANIM = ART.replace("/Models", "/Animations")
os.makedirs(ANIM, exist_ok=True)
OUT = {}


import numpy as np


def ground(R_, mesh):
    """shift the root so the lowest evaluated vertex touches the floor (z = 0)."""
    vl.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = mesh.evaluated_get(dg); me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3, dtype=np.float32); me.vertices.foreach_get("co", co)
    M = np.array(ev.matrix_world)
    mz = float((co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])[:, 2].min())
    ev.to_mesh_clear()
    R_.hips(Matrix.Translation((0, 0, -mz)))


def kick(t):
    return (t / 1.5) * math.exp(1 - t / 1.5) if t >= 0 else 0.0


class Rig:
    def __init__(self, rig):
        self.rig = rig; self.pb = rig.pose.bones; self.bones = list(rig.data.bones)
        rig.animation_data_create(); rig.animation_data.action = None
        for t in list(rig.animation_data.nla_tracks):
            rig.animation_data.nla_tracks.remove(t)
        for p in self.pb:
            p.rotation_mode = 'QUATERNION'
        self.reset(); vl.update()

    def reset(self):
        for p in self.pb:
            p.matrix_basis = Matrix.Identity(4)

    def rot(self, bone, ax, deg):
        """deg about an armature-space axis, applied in the bone's rest frame (stacks with parents)."""
        if abs(deg) < 1e-6:
            return
        Mr = self.rig.data.bones[bone].matrix_local.to_3x3()
        L = (Mr.inverted() @ Matrix.Rotation(math.radians(deg), 3, ax) @ Mr).to_4x4()
        p = self.pb[bone]; p.matrix_basis = L @ p.matrix_basis

    def hips(self, M):
        """whole-body world transform M applied through the Hips (root) bone."""
        rest = self.rig.data.bones["Hips"].matrix_local
        p = self.pb["Hips"]; p.matrix_basis = rest.inverted() @ M @ rest @ p.matrix_basis

    def head(self, b):
        return self.rig.matrix_world @ self.pb[b].head

    def capture(self):
        Pm = {b.name: self.pb[b.name].matrix.copy() for b in self.bones}
        out = {}
        for b in self.bones:
            if b.parent is None:
                out[b.name] = b.matrix_local.inverted() @ Pm[b.name]
            else:
                out[b.name] = (Pm[b.parent.name] @ b.parent.matrix_local.inverted() @ b.matrix_local).inverted() @ Pm[b.name]
        return out

    def key(self, name, frames):
        ad = self.rig.animation_data; ad.action = None
        prev = {}
        for f, Bs in enumerate(frames):
            for bn, Bm in Bs.items():
                p = self.pb[bn]
                loc, q, _ = Bm.decompose()
                if bn in prev and q.dot(prev[bn]) < 0:
                    q.negate()
                prev[bn] = q
                p.rotation_quaternion = q
                p.keyframe_insert("rotation_quaternion", frame=f, group=bn)
                if bn == "Hips":
                    p.location = loc; p.keyframe_insert("location", frame=f, group=bn)
        act = ad.action; act.name = name; act.use_fake_user = True
        return act

    def push(self, name, act):
        ad = self.rig.animation_data
        tr = ad.nla_tracks.new(); tr.name = name
        s = tr.strips.new(name, 0, act); s.name = name
        ad.action = None

    def clear(self):
        ad = self.rig.animation_data; ad.action = None
        for t in list(ad.nla_tracks):
            ad.nla_tracks.remove(t)
        self.reset(); vl.update()


def preview(R, act, nfr, targets, name, n=6, target=(0, 0, 0.95), dist=2.9, yaw=-40):
    R.rig.animation_data.action = act
    st = Stage("Anim_" + name, bpy.data.collections["BL_SK_Player_Soldier"], targets, floor_z=0.0)
    tiles = []
    try:
        for k in range(n):
            fr = round(k * (nfr - 1) / (n - 1)) if n > 1 else 0
            scene.frame_set(fr)
            tiles.append(st.shoot(LOG_BLENDER + "/_anim_tmp_%d.png" % k, yaw_deg=yaw, pitch_deg=5, res=(300, 440),
                                  dist=dist, target=Vector(target)))
        out = stitch(tiles, LOG_BLENDER + "/anim_preview_%s.png" % name, cols=n)
    finally:
        st.cleanup()
        for p in tiles:
            os.remove(p)
        scene.frame_set(0)
        R.rig.animation_data.action = None
    return rel(out)


def export_anims(rig, mesh, path):
    for o in vl.objects:
        o.select_set(False)
    rig.select_set(True); mesh.select_set(True); vl.objects.active = rig
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH'},
        apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False,
        mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X',
        armature_nodetype='NULL', use_armature_deform_only=True, use_tspace=True, path_mode='RELATIVE',
        bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=True, bake_anim_use_all_actions=False,
        bake_anim_force_startend_keying=True, bake_anim_step=1.0, bake_anim_simplify_factor=0.0)
    for o in vl.objects:
        o.select_set(False)
    return rel(path)


# ====================================================================== soldier
SN = "SK_Player_Soldier"
srig = bpy.data.objects[SN + "_Rig"]; slod = bpy.data.objects[SN + "_LOD0"]; crest = bpy.data.objects[SN + "_Crest"]
scoll = bpy.data.collections["BL_" + SN]
sock_r = bpy.data.objects["Socket_Weapon_R"]
S = Rig(srig)
MW = srig.matrix_world
tmp = []
def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); scoll.objects.link(e); e.location = loc; tmp.append(e); return e

# right hand grip frame in rifle space (socket frame: Y along the hand, Z palm normal into the grip)
Ys = Vector((0.45, -0.5, -0.4)).normalized()
Zs = Vector((1, 0, 0)); Zs = (Zs - Ys * Zs.dot(Ys)).normalized()
Xs = Ys.cross(Zs).normalized()
S_local = Matrix((Xs, Ys, Zs)).transposed().to_4x4(); S_local.translation = Vector((-0.03, 0.0, -0.045))
hand_rest = MW @ srig.data.bones["RightHand"].matrix_local
S_b = hand_rest.inverted() @ sock_r.matrix_world                    # socket in hand-bone space (rest)
RX90 = Matrix.Rotation(math.radians(90), 4, 'X')
MOUNT_LOCAL = S_local.inverted() @ RX90                             # rifle mount (Unity frame: +Z barrel, +Y up) in socket space
L_WRIST = Vector((0.035, -0.30, -0.09)); L_DIR = Vector((-0.35, -0.75, 0.25)).normalized()

RS0, LS0 = S.head("RightUpperArm"), S.head("LeftUpperArm")
def rifle_base(grip_off, yaw_rel, pitch):
    y, p = math.radians(yaw_rel), math.radians(pitch)
    f = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))).normalized()
    up = (Vector((0, 0, 1)) - f * f.z).normalized()
    Yl = -f; Xl = Yl.cross(up).normalized()
    M = Matrix((Xl, Yl, up)).transposed().to_4x4(); M.translation = RS0 + Vector(grip_off)
    return M

tr_r = empty("AnimIK_R"); rot_r = empty("AnimRot_R"); tr_l = empty("AnimIK_L"); aim_l = empty("AnimAim_L")
po_r = empty("AnimPole_R", RS0 + Vector((-0.35, 0.3, -0.45))); po_l = empty("AnimPole_L", LS0 + Vector((0.35, -0.05, -0.5)))
cons = []
def con(bone, kind, **kw):
    c = S.pb[bone].constraints.new(kind)
    for k, v in kw.items():
        setattr(c, k, v)
    cons.append((bone, c)); return c
ik_r = con("RightLowerArm", 'IK', target=tr_r, pole_target=po_r, chain_count=2)
ik_l = con("LeftLowerArm", 'IK', target=tr_l, pole_target=po_l, chain_count=2)
con("RightHand", 'COPY_ROTATION', target=rot_r)
con("LeftHand", 'DAMPED_TRACK', target=aim_l, track_axis='TRACK_Y')


def place_rifle(Rw):
    Bw = Rw @ S_local @ S_b.inverted()
    tr_r.matrix_world = Matrix.Translation(Bw.translation)
    rot_r.matrix_world = Bw.to_quaternion().to_matrix().to_4x4()
    lw = Rw @ L_WRIST
    tr_l.matrix_world = Matrix.Translation(lw)
    aim_l.matrix_world = Matrix.Translation(lw + Rw.to_3x3() @ L_DIR * 0.3)


def stance():
    S.rot("LeftUpperLeg", 'Y', -6); S.rot("LeftUpperLeg", 'X', -8); S.rot("LeftLowerLeg", 'X', 6)
    S.rot("LeftFoot", 'X', 2); S.rot("LeftFoot", 'Y', 6); S.rot("LeftFoot", 'Z', 12)
    S.rot("RightUpperLeg", 'Y', 7); S.rot("RightUpperLeg", 'X', 6); S.rot("RightLowerLeg", 'X', 4)
    S.rot("RightFoot", 'X', -10); S.rot("RightFoot", 'Y', -7); S.rot("RightFoot", 'Z', -18)


def walk_legs(p, swing=24.0, kneemax=46.0):
    for side, ph in (("Left", 0.0), ("Right", math.pi)):
        q = p + ph
        a = swing * math.sin(q)                                   # + = leg forward
        k = 7 + kneemax * max(0.0, math.cos(q)) ** 1.5           # knee bend, max mid-swing
        S.rot(side + "UpperLeg", 'X', -a - 4)
        S.rot(side + "LowerLeg", 'X', k)
        toe = a - k + 4
        S.rot(side + "Foot", 'X', toe * 0.9 - 8 * max(0.0, math.sin(q)))
    return math.cos(2 * p)


CLIPS = {
    "A_Soldier_RifleIdle": dict(n=60, grip=(0.09, -0.32, -0.37), yaw=36, pitch=-14, twist=(-6, -9)),
    "A_Soldier_RifleWalk": dict(n=30, grip=(0.08, -0.36, -0.27), yaw=28, pitch=-6, twist=(-7, -9)),
    "A_Soldier_RifleFire": dict(n=18, grip=(0.08, -0.38, -0.22), yaw=22, pitch=0, twist=(-8, -12)),
}
frames_all, err_all = {}, {}
for clip, c in CLIPS.items():
    base = rifle_base(c["grip"], c["yaw"], c["pitch"])
    frames, errs = [], []
    for fr in range(c["n"] + 1):
        S.reset()
        p = 2 * math.pi * fr / c["n"]
        sp, ch = c["twist"]
        S.rot("Spine", 'Z', sp); S.rot("Chest", 'Z', ch)
        S.rot("Neck", 'Z', -0.5 * (sp + ch)); S.rot("Head", 'X', -3)
        delta = Matrix.Identity(4)
        if clip == "A_Soldier_RifleIdle":
            stance()
            b = math.sin(p)
            S.rot("Spine", 'X', 4 + 0.6 * b); S.rot("Chest", 'X', 3 + 1.0 * b)
            S.rot("Head", 'Z', 4 + 2.5 * math.sin(p + 1.0)); S.rot("Head", 'X', 0.8 * math.sin(p + 0.5))
            S.hips(Matrix.Translation((0.006 * math.sin(p), 0, -0.004 + 0.002 * math.sin(2 * p))))
            delta = Matrix.Translation((0, 0, 0.004 * b)) @ Matrix.Rotation(math.radians(0.8 * b), 4, 'X')
        elif clip == "A_Soldier_RifleWalk":
            bob = walk_legs(p)
            S.rot("Spine", 'X', 6); S.rot("Chest", 'X', 2)
            S.rot("Spine", 'Z', -4 * math.sin(p)); S.rot("Chest", 'Z', 3 * math.sin(p))
            S.rot("Spine", 'Y', 2 * math.sin(p))
            S.hips(Matrix.Translation((0, 0, -0.03 + 0.012 * bob)) @ Matrix.Rotation(math.radians(5 * math.sin(p)), 4, 'Z')
                   @ Matrix.Rotation(math.radians(2.5 * math.cos(p)), 4, 'Y'))
            ground(S, slod)
            delta = Matrix.Translation((0.004 * math.sin(p), 0, 0.006 * bob)) @ Matrix.Rotation(math.radians(1.2 * math.sin(p)), 4, 'Z')
        else:
            stance()
            kk = sum(kick((fr - t0) % c["n"]) for t0 in (0, 6, 12))
            S.rot("Spine", 'X', 5); S.rot("Chest", 'X', 3 - 2.5 * kk); S.rot("Head", 'X', -1.5 * kk)
            S.hips(Matrix.Translation((0, 0.004 * kk, -0.012)))
            delta = Matrix.Translation((0, 0.03 * kk, 0.004 * kk)) @ Matrix.Rotation(math.radians(-6 * kk), 4, 'X')
        vl.update()
        C = srig.data.bones["Chest"]
        Rw = (MW @ S.pb["Chest"].matrix) @ (MW @ C.matrix_local).inverted() @ base @ delta
        place_rifle(Rw)
        if fr == 0:
            for side, ikc, pole in (("Right", ik_r, po_r), ("Left", ik_l, po_l)):
                best = None
                for ang in (-90, 0, 90, 180):
                    ikc.pole_angle = math.radians(ang); vl.update()
                    sh, el, wr = S.head(side + "UpperArm"), S.head(side + "LowerArm"), MW @ S.pb[side + "LowerArm"].tail
                    ax = (wr - sh).normalized(); pe = el - sh; pe -= ax * pe.dot(ax)
                    pp = pole.location - sh; pp -= ax * pp.dot(ax)
                    sc = pe.normalized().dot(pp.normalized()) if pe.length > 1e-6 else -1
                    if best is None or sc > best[0]:
                        best = (sc, ang)
                ikc.pole_angle = math.radians(best[1])
        vl.update()
        errs.append(max(((MW @ S.pb["RightLowerArm"].tail) - tr_r.location).length,
                        ((MW @ S.pb["LeftLowerArm"].tail) - tr_l.location).length))
        frames.append(S.capture())
    frames_all[clip] = frames; err_all[clip] = round(max(errs), 4)

for bn, c_ in cons:
    S.pb[bn].constraints.remove(c_)
for o in tmp:
    bpy.data.objects.remove(o, do_unlink=True)
S.reset(); vl.update()

# rifle mount empty under Socket_Weapon_R (added to the skinned FBX) + a preview rifle on it
mount = bpy.data.objects.get("Socket_Weapon_R_Rifle")
if mount is None:
    mount = bpy.data.objects.new("Socket_Weapon_R_Rifle", None); scoll.objects.link(mount)
mount.empty_display_type = 'ARROWS'; mount.empty_display_size = 0.06
mount.parent = sock_r; mount.matrix_parent_inverse = Matrix.Identity(4); mount.matrix_basis = MOUNT_LOCAL
src_r = bpy.data.objects["SM_Wpn_AssaultRifle"]; src_m = bpy.data.objects["SM_Wpn_AssaultRifle_Mag"]
prif = src_r.copy(); scoll.objects.link(prif); prif.parent = mount; prif.matrix_parent_inverse = Matrix.Identity(4)
prif.matrix_basis = RX90.inverted()
pmag = src_m.copy(); scoll.objects.link(pmag); pmag.parent = prif
pmag.matrix_parent_inverse = src_m.matrix_parent_inverse.copy(); pmag.matrix_basis = src_m.matrix_basis.copy()
crest_h = crest.hide_render; crest.hide_render = True

sacts = {}
for clip, frames in frames_all.items():
    act = S.key(clip, frames); sacts[clip] = act
    tgt, dist = ((0, -0.1, 0.95), 2.9)
    OUT[clip] = dict(frames=[0, len(frames) - 1], loop=True, seconds=round((len(frames) - 1) / FPS, 3), ik_err_m=err_all[clip],
                     preview=preview(S, act, len(frames), [slod, prif, pmag], clip, target=tgt, dist=dist))
for clip, act in sacts.items():
    S.push(clip, act)
OUT["soldier_fbx"] = export_anims(srig, slod, ANIM + "/SK_Player_Soldier_Anims.fbx")
S.clear()
bpy.data.objects.remove(pmag, do_unlink=True); bpy.data.objects.remove(prif, do_unlink=True)
crest.hide_render = crest_h

# re-export the skinned soldier FBX with the extra rifle mount empty (same settings and objects as the build)
objs = [srig, crest] + [bpy.data.objects[SN + "_LOD%d" % i] for i in range(3)] + \
       [bpy.data.objects[n] for n in ("Socket_Weapon_R", "Socket_Weapon_L", "Socket_Back")] + [mount]
for o in vl.objects:
    o.select_set(False)
for o in objs:
    o.select_set(True)
vl.objects.active = srig
bpy.ops.export_scene.fbx(
    filepath=ART + "/Characters/" + SN + ".fbx", use_selection=True, object_types={'ARMATURE', 'MESH', 'EMPTY'},
    apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False,
    mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X',
    armature_nodetype='NULL', use_armature_deform_only=True, bake_anim=False, use_tspace=True, path_mode='RELATIVE')
for o in objs:
    o.select_set(False)
ml, mq, _ = MOUNT_LOCAL.decompose()
OUT["rifle_mount_blender_local"] = dict(pos=[round(x, 4) for x in ml], euler_deg=[round(math.degrees(a), 2) for a in mq.to_euler()])

# ====================================================================== zombies
ZCFG = {
    "SK_Zombie_Walker": dict(n=42, swing=(14, 22), knee=(26, 42), arms=38, bob=0.024, sway=6),
    "SK_Zombie_Runner": dict(n=36, swing=(20, 26), knee=(40, 50), arms=22, bob=0.03, sway=5),
    "SK_Zombie_Tank": dict(n=48, swing=(15, 18), knee=(24, 30), arms=12, bob=0.02, sway=8),
}
for zn, zc in ZCFG.items():
    zrig = bpy.data.objects[zn + "_Rig"]; zmesh = bpy.data.objects[zn]
    Z = Rig(zrig)
    # walk (shamble): asymmetric legs (left drags), lurching hips, reaching arms, lolling head
    frames = []
    for fr in range(zc["n"] + 1):
        Z.reset()
        p = 2 * math.pi * fr / zc["n"]
        for side, ph, sw, km in (("Left", 0.0, zc["swing"][0], zc["knee"][0]), ("Right", math.pi, zc["swing"][1], zc["knee"][1])):
            q = p + ph
            a = sw * math.sin(q); k = 9 + km * max(0.0, math.cos(q)) ** 1.5
            Z.rot(side + "UpperLeg", 'X', -a - 5); Z.rot(side + "LowerLeg", 'X', k)
            Z.rot(side + "Foot", 'X', (a - k + 5) * 0.85 - 6 * max(0.0, math.sin(q)))
        Z.rot("LeftFoot", 'Z', 10)                                       # dragged foot turned out
        for side, sg, ph in (("Left", 1, 0.0), ("Right", -1, math.pi)):
            Z.rot(side + "UpperArm", 'X', -zc["arms"] + 7 * math.sin(p + ph + 0.6))
            Z.rot(side + "UpperArm", 'Z', -sg * 18)
            Z.rot(side + "LowerArm", 'X', -14 - 6 * math.sin(p + ph))
            Z.rot(side + "Hand", 'X', 10)
        Z.rot("Spine", 'Y', 4 * math.sin(p)); Z.rot("Chest", 'Z', -5 * math.sin(p)); Z.rot("Spine", 'X', 3)
        Z.rot("Neck", 'Y', 6 * math.sin(p - 0.8)); Z.rot("Head", 'Y', 5 * math.sin(p - 1.3)); Z.rot("Head", 'X', 4 * math.sin(2 * p - 1.0))
        bob = math.cos(2 * p)
        Z.hips(Matrix.Translation((0.012 * math.sin(p), 0, -0.03 + zc["bob"] * 0.5 * bob))
               @ Matrix.Rotation(math.radians(zc["sway"] * math.sin(p)), 4, 'Y') @ Matrix.Rotation(math.radians(5 * math.sin(p)), 4, 'Z'))
        ground(Z, zmesh); vl.update(); frames.append(Z.capture())
    walk = Z.key("A_Zombie_Walk", frames)
    pw = preview(Z, walk, len(frames), [zmesh], zn + "_A_Zombie_Walk")
    Z.reset(); vl.update()
    # death: hit recoil, knees buckle, falls backward and lands on its back with a small bounce
    zs = [(zmesh.matrix_world @ v.co) for v in zmesh.data.vertices]
    py = max(c.y for c in zs if c.z > 0.3) - 0.02
    N = 36
    frames = []
    for fr in range(N + 1):
        Z.reset()
        t = fr / N
        hit = min(1.0, fr / 6.0)
        fall = max(0.0, min(1.0, (fr - 7) / 21.0)) ** 2
        land = max(0.0, (fr - 28) / 8.0)
        A = -89.0 * fall + (6.0 * math.sin(math.pi * min(1.0, land)) * (1 - land) if fr > 28 else 0.0)
        Z.rot("Chest", 'X', -16 * hit * (1 - fall)); Z.rot("Head", 'X', -24 * hit * (1 - 0.5 * fall))
        Z.rot("Head", 'Y', 22 * max(0.0, (fr - 26) / 10.0))
        knee = 50 * math.sin(math.pi * min(1.0, max(0.0, (fr - 5) / 24.0))) + 10 * fall
        for side, sg in (("Left", 1), ("Right", -1)):
            Z.rot(side + "UpperLeg", 'X', -knee * 0.6); Z.rot(side + "LowerLeg", 'X', knee)
            Z.rot(side + "UpperArm", 'Y', -sg * (40 * hit * (1 - fall) + 55 * fall))
            Z.rot(side + "UpperArm", 'X', -25 * hit)
            Z.rot(side + "LowerArm", 'X', -20 * hit + 10 * fall)
        piv = Vector((0, py, 0))
        Z.hips(Matrix.Translation(piv) @ Matrix.Rotation(math.radians(A), 4, 'X') @ Matrix.Translation(-piv)
               @ Matrix.Translation((0, 0.04 * hit, 0)))
        ground(Z, zmesh); vl.update(); frames.append(Z.capture())
    death = Z.key("A_Zombie_Death", frames)
    pd = preview(Z, death, len(frames), [zmesh], zn + "_A_Zombie_Death", target=(0, 0.45, 0.6), dist=3.6, yaw=-70)
    Z.push("A_Zombie_Walk", walk); Z.push("A_Zombie_Death", death)
    fbx = export_anims(zrig, zmesh, ANIM + "/" + zn + "_Anims.fbx")
    Z.clear()
    OUT[zn] = {"fbx": fbx, "A_Zombie_Walk": dict(frames=[0, zc["n"]], loop=True, seconds=round(zc["n"] / FPS, 3), preview=pw),
               "A_Zombie_Death": dict(frames=[0, N], loop=False, seconds=round(N / FPS, 3), preview=pd)}

result = OUT
