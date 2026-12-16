# md: SK_Player_Soldier animation set v2 (30 fps, in place, loops end on their first frame).
#   Rifle:  A_Soldier_RifleIdle (2.0 s), A_Soldier_RifleWalk (walk v2, 1.0 s), A_Soldier_RifleFire (0.6 s, 3 kicks)
#   Pistol: A_Soldier_PistolIdle (2.0 s), A_Soldier_PistolWalk (1.0 s), A_Soldier_PistolFire (0.533 s, 2 shots, muzzle flip)
#   Smg:    A_Soldier_SmgIdle (2.0 s), A_Soldier_SmgWalk (1.0 s), A_Soldier_SmgFire (0.5 s, 5-round burst) - shotgun shares it
# Walk v2 = contact method on the foot-planted solver (_bl_gait.py): contact -> down -> passing -> up per foot, heel-to-toe
# roll, planted foot slides back at exactly WALK_V m/s (no skate), hips drive (3.6 cm bob, 2.4 cm weight shift, roll and
# twist), chest counter-rotates with a 2-frame lag, the weapon is stabilised in world space (only a damped share of the
# bob), the head is stabilised (eyes on target) with a small delayed nod on each down.
# Weapon mount: every SM_Wpn_* has its origin at the top of the pistol grip, so all weapons use the same mount;
# Socket_Weapon_R_Rifle / _Pistol / _Smg are identical children of Socket_Weapon_R (identity local on the weapon).
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
_src = open(D + "chr_anims.py", encoding="utf-8").read()
exec(_src[:_src.index("def empty(")])                     # Rig, ground, preview, export_anims, FPS, ANIM
exec(open(D + "_bl_gait.py", encoding="utf-8").read())
TAU = 2 * math.pi
WALK_T, WALK_V = 1.0, 1.35                                # loop seconds, ground speed m/s (stride 1.35 m, step 0.68 m)

SN = "SK_Player_Soldier"
srig = bpy.data.objects[SN + "_Rig"]; slod = bpy.data.objects[SN + "_LOD0"]; crest = bpy.data.objects[SN + "_Crest"]
scoll = bpy.data.collections["BL_" + SN]
sock_r = bpy.data.objects["Socket_Weapon_R"]
S = Rig(srig)
MW = srig.matrix_world
tmp = []


def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); scoll.objects.link(e); e.location = loc; tmp.append(e); return e


# right-hand grip frame in weapon space (same as chr_anims.py)
Ys = Vector((0.45, -0.5, -0.4)).normalized()
Zs = Vector((1, 0, 0)); Zs = (Zs - Ys * Zs.dot(Ys)).normalized()
Xs = Ys.cross(Zs).normalized()
S_local = Matrix((Xs, Ys, Zs)).transposed().to_4x4(); S_local.translation = Vector((-0.03, 0.0, -0.045))
hand_rest = MW @ srig.data.bones["RightHand"].matrix_local
S_b = hand_rest.inverted() @ sock_r.matrix_world
RX90 = Matrix.Rotation(math.radians(90), 4, 'X')
MOUNT_LOCAL = S_local.inverted() @ RX90
RS0, LS0 = S.head("RightUpperArm"), S.head("LeftUpperArm")

HOLDS = {
    "Rifle": dict(weapon="SM_Wpn_AssaultRifle", lw=(0.035, -0.30, -0.09), ld=(-0.35, -0.75, 0.25),
                  idle=dict(grip=(0.09, -0.32, -0.37), yaw=36, pitch=-14, twist=(-6, -9)),
                  walk=dict(grip=(0.08, -0.36, -0.27), yaw=28, pitch=-6, twist=(-7, -9)),
                  fire=dict(grip=(0.08, -0.38, -0.22), yaw=22, pitch=0, twist=(-8, -12), n=18, shots=(0, 6, 12), amp=1.0)),
    "Smg": dict(weapon="SM_Wpn_SMG", lw=(0.035, -0.115, -0.115), ld=(-0.75, -0.45, 0.25),
                idle=dict(grip=(0.1, -0.3, -0.33), yaw=32, pitch=-16, twist=(-5, -8)),
                walk=dict(grip=(0.09, -0.33, -0.25), yaw=24, pitch=-7, twist=(-6, -8)),
                fire=dict(grip=(0.08, -0.36, -0.2), yaw=18, pitch=0, twist=(-7, -10), n=15, shots=(0, 3, 6, 9, 12), amp=0.55)),
    "Pistol": dict(weapon="SM_Wpn_Pistol", lw=(0.045, 0.005, -0.075), ld=(-0.55, -0.45, -0.45),
                   idle=dict(grip=(0.15, -0.3, -0.24), yaw=3, pitch=-32, twist=(-2, -3)),
                   walk=dict(grip=(0.15, -0.36, -0.14), yaw=3, pitch=-20, twist=(-2, -3)),
                   fire=dict(grip=(0.15, -0.5, 0.02), yaw=1, pitch=0, twist=(-2, -3), n=16, shots=(0, 8), amp=1.5)),
}


def weapon_base(grip_off, yaw_rel, pitch):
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


def place(Rw, hold):
    Bw = Rw @ S_local @ S_b.inverted()
    tr_r.matrix_world = Matrix.Translation(Bw.translation)
    rot_r.matrix_world = Bw.to_quaternion().to_matrix().to_4x4()
    lw = Rw @ Vector(hold["lw"])
    tr_l.matrix_world = Matrix.Translation(lw)
    aim_l.matrix_world = Matrix.Translation(lw + Rw.to_3x3() @ Vector(hold["ld"]).normalized() * 0.3)


def pick_poles():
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


def arm_err():
    return max(((MW @ S.pb["RightLowerArm"].tail) - tr_r.location).length,
               ((MW @ S.pb["LeftLowerArm"].tail) - tr_l.location).length)


def stance():
    S.rot("LeftUpperLeg", 'Y', -6); S.rot("LeftUpperLeg", 'X', -8); S.rot("LeftLowerLeg", 'X', 6)
    S.rot("LeftFoot", 'X', 2); S.rot("LeftFoot", 'Y', 6); S.rot("LeftFoot", 'Z', 12)
    S.rot("RightUpperLeg", 'Y', 7); S.rot("RightUpperLeg", 'X', 6); S.rot("RightLowerLeg", 'X', 4)
    S.rot("RightFoot", 'X', -10); S.rot("RightFoot", 'Y', -7); S.rot("RightFoot", 'Z', -18)


# ------------------------------------------------------------------ idle + fire (stance legs, weapon in chest space)
def idle_or_fire(hold, kind):
    c = hold[kind]
    n = c.get("n", 60)
    base = weapon_base(c["grip"], c["yaw"], c["pitch"])
    frames, errs = [], []
    for fr in range(n + 1):
        S.reset()
        p = TAU * (fr % n) / n
        sp, ch = c["twist"]
        S.rot("Spine", 'Z', sp); S.rot("Chest", 'Z', ch)
        S.rot("Neck", 'Z', -0.5 * (sp + ch)); S.rot("Head", 'X', -3)
        stance()
        if kind == "idle":
            b = math.sin(p)
            S.rot("Spine", 'X', 4 + 0.6 * b); S.rot("Chest", 'X', 3 + 1.0 * b)
            S.rot("Head", 'Z', 4 + 2.5 * math.sin(p + 1.0)); S.rot("Head", 'X', 0.8 * math.sin(p + 0.5))
            S.hips(Matrix.Translation((0.006 * math.sin(p), 0, -0.004 + 0.002 * math.sin(2 * p))))
            delta = Matrix.Translation((0, 0, 0.004 * b)) @ Matrix.Rotation(math.radians(0.8 * b), 4, 'X')
        else:
            kk = sum(kick((fr - t0) % n) for t0 in c["shots"]) * c["amp"]
            S.rot("Spine", 'X', 5); S.rot("Chest", 'X', 3 - 2.5 * kk); S.rot("Head", 'X', -1.5 * kk)
            S.hips(Matrix.Translation((0, 0.004 * kk, -0.012)))
            flip = 1.8 if hold is HOLDS["Pistol"] else 1.0          # pistol: more muzzle flip, less push
            delta = (Matrix.Translation((0, 0.03 * kk / flip, 0.004 * kk * flip))
                     @ Matrix.Rotation(math.radians(-6 * kk * flip), 4, 'X'))
        vl.update()
        C = srig.data.bones["Chest"]
        Rw = (MW @ S.pb["Chest"].matrix) @ (MW @ C.matrix_local).inverted() @ base @ delta
        place(Rw, hold)
        if fr == 0:
            pick_poles()
        vl.update()
        errs.append(arm_err())
        frames.append(S.capture())
    return frames, max(errs)


# ------------------------------------------------------------------ walk v2
def mk_gait():
    st = dict(yf=-0.39, strike=16, off=32, a1=0.14, a2=0.58)
    sw = dict(lift=0.075, peak=0.42, lag=1.25)
    return Gait(srig, WALK_T, WALK_V,
                {"Left": [dict(st, u0=0.0, u1=0.6, yaw=6)], "Right": [dict(st, u0=0.5, u1=0.1, yaw=-6)]},
                {"Left": [dict(sw)], "Right": [dict(sw)]})


def walk_body(t):
    """hips: lowest on 'down' (just after each contact, t = .12/.62), highest on 'up' (t = .37/.87)."""
    ph = TAU * (2 * t - 0.24)
    z = -0.018 * math.cos(ph) - 0.004 * (bump(t, 0.1, 0.05) + bump(t, 0.6, 0.05))
    x = 0.012 * math.sin(TAU * (t - 0.05))                       # weight over the planted foot (left = +X)
    yaw = -5.0 * math.cos(TAU * t)                               # leading leg's hip forward
    roll = -3.0 * math.sin(TAU * (t - 0.05))                     # swing-side hip drops
    pitch = 7.0 - 0.8 * math.cos(ph)                             # tactical lean, a touch more on 'down'
    return x, z, roll, yaw, pitch


def walk_upper(t, c, T=WALK_T, amp=1.0):
    sp, ch = c["twist"]
    lag = 2.0 / (T * FPS)                                   # chest follows 2 frames late
    S.rot("Spine", 'X', 5); S.rot("Chest", 'X', 2 + 1.0 * bump(t, 0.12 + 3 * lag, 0.05) + 1.0 * bump(t, 0.62 + 3 * lag, 0.05))
    S.rot("Spine", 'Z', sp + 3.0 * amp * math.cos(TAU * (t - lag))); S.rot("Chest", 'Z', ch + 1.5 * amp * math.cos(TAU * (t - 2 * lag)))
    S.rot("Spine", 'Y', 1.5 * amp * math.sin(TAU * (t - 0.05 - lag)))
    S.rot("Neck", 'Z', -0.5 * (sp + ch))


def walk(hold, G, body=None, T=WALK_T, pitch0=7.0, gun_follow=0.55, upper_amp=1.0, knee=0.14):
    body = body or walk_body
    c = hold["walk"]
    n = round(T * FPS)
    base = weapon_base(c["grip"], c["yaw"], c["pitch"])
    # reference chest frame: mean body, no oscillation -> weapon frame stabilised in world
    S.reset()
    zs = [body(k / n)[1] for k in range(n)]; zmean = sum(zs) / n
    S.hips(Matrix.Translation((0, 0, -G.drop)) @ body_matrix(srig, z=zmean, pitch=pitch0))
    sp, ch = c["twist"]
    S.rot("Spine", 'X', 5); S.rot("Chest", 'X', 2); S.rot("Spine", 'Z', sp); S.rot("Chest", 'Z', ch)
    vl.update()
    C = srig.data.bones["Chest"]
    Rw0 = (MW @ S.pb["Chest"].matrix) @ (MW @ C.matrix_local).inverted() @ base
    H0 = MW @ srig.data.bones["Head"].matrix_local
    head_rot = (Matrix.Rotation(math.radians(-6), 3, 'Z') @ Matrix.Rotation(math.radians(-3), 3, 'X')) @ H0.to_3x3()
    frames, errs, aerr = [], [], []
    lag = 2.0 / n
    for fr in range(n + 1):
        t = (fr % n) / n
        S.reset()
        x, z, roll, yaw, pitch = body(t)
        Mb = body_matrix(srig, x=x, z=z, roll=roll, yaw=yaw, pitch=pitch)
        S.hips(Matrix.Translation((0, 0, -G.drop)) @ Mb)
        walk_upper(t, c, T, upper_amp)
        vl.update()
        xl, zl, _, yl, _ = body(t - lag)
        Rw = (Matrix.Translation((0.5 * xl, 0, gun_follow * (zl - zmean))) @ Rw0
              @ Matrix.Rotation(math.radians(0.6 * yl / 5.0), 4, 'Z'))
        place(Rw, hold)
        if fr == 0:
            pick_poles()
        vl.update()
        errs.append(arm_err())
        loc = S.capture()
        Pm = G.legs(Mb, t, knee_out={"Left": knee, "Right": knee})
        nod = -1.0 * bump(t, 0.12 + 3 * lag, 0.06) - 1.0 * bump(t, 0.62 + 3 * lag, 0.06)
        Mh = (Matrix.Rotation(math.radians(-nod), 3, 'X') @ head_rot).to_4x4()
        Mh.translation = S.pb["Head"].matrix.translation          # head stabilised: world orientation held
        over = {k: v for k, v in Pm.items() if not k.startswith("_") and k != "Hips"}
        over["Head"] = Mh
        frames.append(locals_from(srig, over, loc))
        aerr.append(max(G.errs[-2:]))
    return frames, max(errs), max(aerr)


# ------------------------------------------------------------------ run (sprint) - flight phase, short midfoot contacts
RUN_T, RUN_V = 0.7, 5.0                                   # 21 frames, stride 3.5 m, step 1.75 m, ~2.9 steps/s


def mk_run_gait():
    st = dict(yf=-0.47, strike=6, off=42, a1=0.1, a2=0.42)
    sw = dict(lift=0.3, peak=0.4, lag=0.95)               # heel kicks up under the hips, knee drives forward
    return Gait(srig, RUN_T, RUN_V,
                {"Left": [dict(st, u0=0.0, u1=0.28, yaw=3)], "Right": [dict(st, u0=0.5, u1=0.78, yaw=-3)]},
                {"Left": [dict(sw)], "Right": [dict(sw)]})


def run_body(t):
    """lowest at mid-stance (t = .13/.63, loading), highest mid-flight (t = .38/.88); strong forward lean."""
    ph = TAU * (2 * t - 0.26)
    z = -0.032 * math.cos(ph) - 0.006 * (bump(t, 0.06, 0.04) + bump(t, 0.56, 0.04))
    x = 0.008 * math.sin(TAU * (t - 0.08))
    yaw = -7.0 * math.cos(TAU * t)
    roll = -2.0 * math.sin(TAU * (t - 0.08))
    pitch = 15.0 - 1.5 * math.cos(ph)
    return x, z, roll, yaw, pitch


def walk_strip(act, nfr, targets, name, target=(0, 0, 0.95)):
    """side row + front row, 8 frames each -> log/blender/walk_v2_<name>.png"""
    S.rig.animation_data.action = act
    st = Stage("WalkV2_" + name, scoll, targets, floor_z=0.0)
    tiles = []
    try:
        for yaw in (90, 0):
            for k in range(8):
                fr = round(k * nfr / 8)
                scene.frame_set(fr)
                tiles.append(st.shoot(LOG_BLENDER + "/_wv2_%d_%d.png" % (yaw, k), yaw_deg=yaw, pitch_deg=3, res=(240, 400),
                                      dist=3.2, target=Vector(target)))
        out = stitch(tiles, LOG_BLENDER + "/walk_v2_%s.png" % name, cols=8)
    finally:
        st.cleanup()
        for p in tiles:
            os.remove(p)
        scene.frame_set(0); S.rig.animation_data.action = None
    return rel(out)


def skate_check(act, G, nfr):
    """evaluate the keyed action: ankle error vs the planted targets, max ground slip of planted feet (m per frame
    relative to the expected v/FPS)."""
    S.rig.animation_data.action = act
    worst_err, worst_slip, prev = 0.0, 0.0, {}
    for fr in range(nfr + 1):
        scene.frame_set(fr); vl.update()
        t = (fr % nfr) / nfr
        for s in ("Left", "Right"):
            A, R, phi, ph = G.foot(s, t)
            got = MW @ S.pb[s + "Foot"].head
            worst_err = max(worst_err, (got - A).length)
            flat = False
            if ph[0] == "stance":
                st_ = G.stances[s][ph[1]]
                k_ = wrap(t - st_["u0"]) / (wrap(st_["u1"] - st_["u0"]) or 1.0)
                flat = st_.get("a1", 0.14) < k_ < st_.get("a2", 0.6)
            if flat:                                            # whole sole on the floor: must move at exactly -v
                if s in prev and prev[s][0] == ph and fr - prev[s][2] == 1:
                    dy = got.y - prev[s][1].y
                    worst_slip = max(worst_slip, abs(dy - G.v / FPS), abs(got.x - prev[s][1].x), abs(got.z - prev[s][1].z))
                prev[s] = (ph, got, fr)
            else:
                prev.pop(s, None)
    scene.frame_set(0); S.rig.animation_data.action = None
    return round(worst_err, 4), round(worst_slip, 4)


# ------------------------------------------------------------------ build all clips
OUT = {}
G = mk_gait()
bodies = []
for k in range(30):
    x, z, r, y, pt = walk_body(k / 30)
    bodies.append((k / 30, body_matrix(srig, x=x, z=z, roll=r, yaw=y, pitch=pt)))
G.auto_drop(bodies, reach=0.965)
GR = mk_run_gait()
GR.auto_drop([(k / 21, body_matrix(srig, x=b[0], z=b[1], roll=b[2], yaw=b[3], pitch=b[4]))
              for k in range(21) for b in [run_body(k / 21)]], reach=0.975)
clips = {}
for W, hold in HOLDS.items():
    clips["A_Soldier_%sIdle" % W] = (hold, "idle")
    clips["A_Soldier_%sWalk" % W] = (hold, "walk")
    clips["A_Soldier_%sFire" % W] = (hold, "fire")
    clips["A_Soldier_%sRun" % W] = (hold, "run")
frames_all, info = {}, {}
for name, (hold, kind) in clips.items():
    if kind == "walk":
        fr, e, ae = walk(hold, G)
        info[name] = dict(arm_ik_err_m=round(e, 4), leg_reach_err_m=round(ae, 4))
    elif kind == "run":
        fr, e, ae = walk(hold, GR, body=run_body, T=RUN_T, pitch0=15.0, gun_follow=0.35, upper_amp=1.6, knee=0.1)
        info[name] = dict(arm_ik_err_m=round(e, 4), leg_reach_err_m=round(ae, 4), clip_speed_mps=RUN_V)
    else:
        fr, e = idle_or_fire(hold, kind)
        info[name] = dict(arm_ik_err_m=round(e, 4))
    frames_all[name] = fr

for bn, c_ in cons:
    S.pb[bn].constraints.remove(c_)
for o in tmp:
    bpy.data.objects.remove(o, do_unlink=True)
S.reset(); vl.update()

# weapon mounts (identical) under Socket_Weapon_R
mounts = []
for W in ("Rifle", "Pistol", "Smg"):
    mn = "Socket_Weapon_R_" + W
    m = bpy.data.objects.get(mn)
    if m is None:
        m = bpy.data.objects.new(mn, None); scoll.objects.link(m)
    m.empty_display_type = 'ARROWS'; m.empty_display_size = 0.06
    m.parent = sock_r; m.matrix_parent_inverse = Matrix.Identity(4); m.matrix_basis = MOUNT_LOCAL
    mounts.append(m)
mount = mounts[0]
crest_h = crest.hide_render; crest.hide_render = True
acts = {}
for name in frames_all:                                   # drop stale actions of the same name (keeps names exact)
    a_ = bpy.data.actions.get(name)
    if a_ is not None:
        bpy.data.actions.remove(a_)
for name, frames in frames_all.items():
    hold, kind = clips[name]
    act = S.key(name, frames); acts[name] = act
    src_r = bpy.data.objects[hold["weapon"]]; src_m = bpy.data.objects[hold["weapon"] + "_Mag"]
    prif = src_r.copy(); scoll.objects.link(prif); prif.parent = mount; prif.matrix_parent_inverse = Matrix.Identity(4)
    prif.matrix_basis = RX90.inverted()
    pmag = src_m.copy(); scoll.objects.link(pmag); pmag.parent = prif
    pmag.matrix_parent_inverse = src_m.matrix_parent_inverse.copy(); pmag.matrix_basis = src_m.matrix_basis.copy()
    try:
        d = dict(frames=[0, len(frames) - 1], loop=True, seconds=round((len(frames) - 1) / FPS, 3), **info[name])
        if kind in ("walk", "run"):
            d["no_skate_check"] = dict(zip(("ankle_err_m", "planted_slip_m_per_frame"), skate_check(act, G if kind == "walk" else GR, len(frames) - 1)))
            d["strip"] = walk_strip(act, len(frames) - 1, [slod, prif, pmag], name)
        else:
            d["preview"] = preview(S, act, len(frames), [slod, prif, pmag], name, target=(0, -0.1, 0.95), dist=2.9)
        OUT[name] = d
    finally:
        bpy.data.objects.remove(pmag, do_unlink=True); bpy.data.objects.remove(prif, do_unlink=True)
for name, act in acts.items():
    S.push(name, act)
def _unhide_all():
    """make every layer collection + object visible/selectable; returns a restore function."""
    saved = []
    def walk_lc(lc):
        saved.append((lc, lc.exclude, lc.hide_viewport, lc.collection.hide_viewport, lc.collection.hide_select))
        if lc.name != vl.layer_collection.name:
            lc.exclude = False
        lc.hide_viewport = False; lc.collection.hide_viewport = False; lc.collection.hide_select = False
        for ch_ in lc.children:
            walk_lc(ch_)
    walk_lc(vl.layer_collection)
    objs_ = [(o, o.hide_get(), o.hide_viewport, o.hide_select) for o in scene.objects]
    for o in scene.objects:
        o.hide_viewport = False; o.hide_select = False
    vl.update()
    for o in vl.objects:
        o.hide_set(False)
    def restore():
        for o, h, hv, hs in objs_:
            o.hide_viewport = hv; o.hide_select = hs
            if o.name in vl.objects:
                o.hide_set(h)
        for lc, ex, hv, chv, chs in reversed(saved):
            if lc.name != vl.layer_collection.name:
                lc.exclude = ex
            lc.hide_viewport = hv; lc.collection.hide_viewport = chv; lc.collection.hide_select = chs
        vl.update()
    return restore


def _check_size(path, min_kb=500):
    kb = os.path.getsize(path) / 1024
    assert kb > min_kb, "export too small (%.1f KB): %s" % (kb, path)
    return round(kb / 1024, 2)


_restore = _unhide_all()
try:
    OUT["soldier_anims_fbx"] = export_anims(srig, slod, ANIM + "/SK_Player_Soldier_Anims.fbx")
finally:
    _restore()
OUT["soldier_anims_mb"] = _check_size(ANIM + "/SK_Player_Soldier_Anims.fbx")
S.clear()
crest.hide_render = crest_h

# re-export the skinned soldier with the three mounts
objs = [srig, crest] + [bpy.data.objects[SN + "_LOD%d" % i] for i in range(3)] + \
       [bpy.data.objects[n] for n in ("Socket_Weapon_R", "Socket_Weapon_L", "Socket_Back")] + mounts
_restore = _unhide_all()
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
_restore()
OUT["soldier_fbx_mb"] = _check_size(ART + "/Characters/" + SN + ".fbx")
OUT["run_pelvis_drop_m"] = round(GR.drop, 4)
OUT["run_clip_speed_mps"] = RUN_V
OUT["pelvis_drop_m"] = round(G.drop, 4)
OUT["walk_clip_speed_mps"] = WALK_V
result = OUT
