# md: zombie walk v2 - A_Zombie_Walk re-keyed for Walker, Runner and Tank on the foot-planted gait solver (_bl_gait.py).
# The hip drives, the rest hangs as dead weight: knees lead and feet trail (late swing), asymmetric feet (one lifts, one
# drags its toe), weight lands at the wrong moment and favours one side, the driving force moves around (hip drop,
# chest lurch, shoulder shrug, head jerk) with snap envelopes (1-2 frame attacks, held, then released) so it reads wired
# and jerky rather than floaty. Planted feet slide back at exactly the clip speed (no skating in place).
#   Walker: slow limp - right leg takes long heavy steps, left (bad) leg drags its toe and is loaded late and briefly;
#           left arm reaches and claws, right arm hangs lower and lags. 1.40 s, 0.85 m/s.
#   Runner: frantic uncoordinated lurch over 4 steps - pitched forward, a scuffed short step, near-fall, long catch step,
#           flailing uneven arms. 1.60 s, 2.40 m/s.
#   Tank:   heavy stomp (right) and drag (left), huge hip sway, body drop + chest shake on every stomp, right arm hangs
#           and swings like a pendulum, left arm reaches. 2.00 s, 0.70 m/s.
# In place, 30 fps, last frame == first frame. A_Zombie_Death is re-keyed with the same code as chr_anims.py.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
_src = open(D + "chr_anims.py", encoding="utf-8").read()
exec(_src[:_src.index("def empty(")])                     # Rig, ground, preview, export_anims, FPS, ANIM
exec(open(D + "_bl_gait.py", encoding="utf-8").read())
TAU = 2 * math.pi


def spos(x):
    return max(0.0, math.sin(x)) ** 2


def arm(Z, side, raise_, inward, elbow, wrist, wrist_side=0.0, forearm_twist=0.0, shoulder=0.0, adduct=18.0):
    sg = 1 if side == "Left" else -1
    Z.rot(side + "UpperArm", 'Y', sg * adduct)               # bring the arm in from the rest A-pose toward the body
    if shoulder:
        Z.rot(side + "Shoulder", 'X', -shoulder)
    Z.rot(side + "UpperArm", 'X', -raise_)                  # + raise forward
    Z.rot(side + "UpperArm", 'Z', -sg * inward)              # + toward the centre line
    Z.rot(side + "LowerArm", 'X', -elbow)                   # + forearm bends up
    if forearm_twist:
        Z.rot(side + "LowerArm", 'Y', sg * forearm_twist)
    Z.rot(side + "Hand", 'X', wrist)                        # + wrist droops / claws down
    if wrist_side:
        Z.rot(side + "Hand", 'Z', -sg * wrist_side)


# ====================================================================== WALKER
def walker_gait(rig):
    T, v = 1.4, 0.85
    return Gait(rig, T, v,
                {"Right": [dict(u0=0.0, u1=0.66, yf=-0.36, strike=14, off=28, yaw=-6, a1=0.12, a2=0.6)],
                 "Left": [dict(u0=0.62, u1=0.02, yf=-0.2, x=0.03, strike=3, off=8, yaw=18, a1=0.08, a2=0.8)]},
                {"Right": [dict(lift=0.09, peak=0.35, lag=1.5)],
                 "Left": [dict(lift=0.0, peak=0.5, lag=1.7, drag=1.0, drag_pitch=24)]})


def walker_body(t):
    load = snap(t, 0.62, 0.03, 0.05, 0.14)                   # weight dumps onto the bad leg, late and hard
    lurch = math.sin(math.pi * t / 0.64) ** 2 if t < 0.64 else 0.0
    x = -0.05 * lurch + 0.03 * load
    z = -0.035 * load + 0.018 * lurch
    return dict(x=x, z=z, roll=-6 * lurch + 7 * load, yaw=6 * math.sin(TAU * (t + 0.1)), pitch=10 + 5 * load)


def walker_upper(Z, t):
    p = TAU * t
    load = snap(t, 0.62, 0.03, 0.05, 0.14)
    lurch = math.sin(math.pi * t / 0.64) ** 2 if t < 0.64 else 0.0
    jerk_h = snap(t, 0.5, 0.02, 0.1, 0.08)                   # head snaps sideways, holds, lets go
    shrug = snap(t, 0.8, 0.025, 0.04, 0.1)                   # right shoulder twitch
    Z.rot("Spine", 'X', 7 + 3 * load); Z.rot("Spine", 'Y', 5 * lurch - 5 * load)
    Z.rot("Chest", 'X', 6 + 4 * snap(t, 0.66, 0.03, 0.02, 0.2)); Z.rot("Chest", 'Z', -7 * math.sin(p + 0.9))
    Z.rot("Chest", 'Y', 4 * math.sin(p + 2.0) - 3 * load)
    Z.rot("Neck", 'X', 10); Z.rot("Neck", 'Y', 9 * math.sin(p - 1.1) - 6)
    Z.rot("Head", 'Y', 14 * math.sin(p - 1.7) - 8 + 16 * jerk_h); Z.rot("Head", 'X', 5 * math.sin(2 * p - 1.3) + 6 + 9 * load)
    Z.rot("Head", 'Z', 7 * math.sin(p - 0.5) - 12 * jerk_h)
    # left arm reaches and claws, right arm hangs lower and lags the body
    arm(Z, "Left", 76 + 7 * math.sin(p + 0.5) + 3 * math.sin(3 * p), 14 + 4 * math.sin(2 * p + 1.0),
        22 + 10 * math.sin(p + 2.2), 18 + 28 * spos(2 * p + 0.3), wrist_side=8 * math.sin(p + 1.5),
        forearm_twist=10 * math.sin(2 * p), shoulder=6 + 3 * math.sin(p))
    arm(Z, "Right", 38 + 14 * math.sin(p - 1.4) - 8 * lurch, 6 + 4 * math.sin(p + 2.8),
        12 + 8 * math.sin(p - 0.9), 22 + 10 * math.sin(p - 1.8), wrist_side=-6 * math.sin(p + 0.2),
        forearm_twist=-14, shoulder=-2 + 14 * shrug, adduct=30)


# ====================================================================== RUNNER
def runner_gait(rig):
    T, v = 1.6, 2.4
    return Gait(rig, T, v,
                {"Left": [dict(u0=0.0, u1=0.2, yf=-0.4, strike=10, off=35, yaw=6, a1=0.15, a2=0.5),
                          dict(u0=0.5, u1=0.66, yf=-0.2, strike=0, off=20, yaw=16, x=-0.03, a1=0.05, a2=0.55)],
                 "Right": [dict(u0=0.24, u1=0.45, yf=-0.42, strike=12, off=35, yaw=-6, a1=0.15, a2=0.5),
                           dict(u0=0.7, u1=0.94, yf=-0.5, strike=18, off=30, yaw=-10, x=-0.04, a1=0.18, a2=0.55)]},
                {"Left": [dict(lift=0.05, peak=0.5, lag=1.4, drag=0.75, drag_pitch=20),
                          dict(lift=0.17, peak=0.38, lag=1.3)],
                 "Right": [dict(lift=0.13, peak=0.4, lag=1.4), dict(lift=0.11, peak=0.4, lag=1.3)]})


RUN_CONTACTS = (0.0, 0.24, 0.5, 0.7)


def runner_body(t):
    stumble = bump(t, 0.66, 0.05)
    z = -0.035 - sum(0.028 * bump(t, c + 0.04, 0.035) for c in RUN_CONTACTS) - 0.05 * stumble
    return dict(x=0.04 * math.sin(TAU * 2 * t + 0.4), z=z, roll=7 * math.sin(TAU * 2 * t) + 6 * stumble,
                yaw=8 * math.sin(TAU * 2 * t + 0.5) - 6 * stumble, pitch=20 + 14 * stumble)


def runner_upper(Z, t):
    p = TAU * t; q = 2 * p
    stumble = bump(t, 0.66, 0.05)
    jl = snap(t, 0.31, 0.02, 0.05, 0.06); jh = snap(t, 0.86, 0.02, 0.06, 0.08)
    Z.rot("Spine", 'X', 8 + 6 * stumble); Z.rot("Chest", 'X', 6 + 8 * stumble + 6 * jl)
    Z.rot("Chest", 'Z', -11 * math.sin(q + 0.3)); Z.rot("Spine", 'Y', -5 * math.sin(q))
    Z.rot("Neck", 'X', -12 - 8 * stumble); Z.rot("Head", 'X', -6 + 6 * math.sin(2 * q - 1.0) + 16 * stumble - 10 * jh)
    Z.rot("Head", 'Y', 10 * math.sin(q - 1.3) + 14 * jh); Z.rot("Head", 'Z', 7 * math.sin(p + 0.8))
    arm(Z, "Left", 80 + 14 * math.sin(q + 0.9) + 24 * stumble, 14, 26 + 14 * math.sin(q + 2.1) - 12 * stumble,
        20 + 28 * spos(q + 0.4) + 14 * jl, wrist_side=8 * math.sin(p + 1.2), forearm_twist=10 * math.sin(q),
        shoulder=6 + 8 * stumble)
    arm(Z, "Right", 58 + 22 * math.sin(q + 3.6 + 0.8 * math.sin(p)) + 34 * stumble, 10 + 8 * stumble,
        16 + 18 * math.sin(q + 4.9), 14 + 30 * spos(q + 2.3), wrist_side=-10 * math.sin(p + 0.3),
        forearm_twist=-10 * math.sin(q + 1.0), shoulder=8 + 8 * stumble + 10 * jh)


# ====================================================================== TANK
def tank_gait(rig):
    T, v = 2.0, 0.7
    return Gait(rig, T, v,
                {"Right": [dict(u0=0.0, u1=0.62, yf=-0.4, strike=4, off=20, yaw=-10, x=-0.03, a1=0.05, a2=0.65)],
                 "Left": [dict(u0=0.48, u1=0.02, yf=-0.3, strike=2, off=10, yaw=14, x=0.04, a1=0.05, a2=0.75)]},
                {"Right": [dict(lift=0.17, peak=0.4, lag=1.25)],
                 "Left": [dict(lift=0.0, peak=0.5, lag=1.6, drag=1.0, drag_pitch=15)]})


def tank_body(t):
    stomp = snap(t, 0.0, 0.02, 0.03, 0.16)
    sway = math.sin(TAU * (t - 0.05))
    return dict(x=-0.09 * sway, z=-0.055 * stomp + 0.02 * spos(math.pi * t / 0.62), roll=8 * sway - 3 * stomp,
                yaw=5 * math.sin(TAU * t + 0.6), pitch=12 + 4 * stomp)


def tank_upper(Z, t):
    p = TAU * t
    stomp = snap(t, 0.0, 0.02, 0.03, 0.16)
    shake = stomp * math.sin(TAU * t * 14)                   # chest/head shudder after impact
    sway = math.sin(TAU * (t - 0.05))
    Z.rot("Spine", 'X', 8 + 4 * stomp); Z.rot("Spine", 'Y', 6 * sway)
    Z.rot("Chest", 'X', 8 + 5 * stomp + 2 * shake); Z.rot("Chest", 'Z', -8 * math.sin(p + 0.8)); Z.rot("Chest", 'Y', 4 * sway)
    Z.rot("Neck", 'X', -14 + 4 * stomp); Z.rot("Head", 'X', -4 + 4 * math.sin(2 * p - 1.4) + 6 * stomp - 3 * shake)
    Z.rot("Head", 'Y', 9 * math.sin(p - 1.4)); Z.rot("Head", 'Z', 5 * math.sin(p + 0.2))
    swing = 28 * math.sin(p - 1.3) + 5 * math.sin(2 * p - 2.0) - 10 * stomp     # pendulum, lags the hips
    arm(Z, "Right", swing, -10 + 4 * sway, 10 + 8 * max(0.0, math.sin(p - 0.6)), 8 + 6 * math.sin(p - 2.0),
        forearm_twist=8 * math.sin(p - 1.0), shoulder=-8 + 4 * math.sin(p - 1.0) - 6 * stomp, adduct=30)
    tw = snap(t, 0.58, 0.02, 0.05, 0.08)
    arm(Z, "Left", 70 + 6 * math.sin(p + 0.4) + 12 * tw, 12, 24 + 10 * math.sin(p + 1.9) - 14 * tw,
        20 + 26 * spos(2 * p + 0.7) + 12 * tw, wrist_side=8 * math.sin(p + 1.0), shoulder=6 + 6 * stomp)


ZCFG = {"SK_Zombie_Walker": (walker_gait, walker_body, walker_upper, dict(Left=0.0, Right=0.08), 1.4),
        "SK_Zombie_Runner": (runner_gait, runner_body, runner_upper, dict(Left=0.05, Right=0.1), 1.6),
        "SK_Zombie_Tank": (tank_gait, tank_body, tank_upper, dict(Left=0.18, Right=0.2), 2.0)}
ONLY = globals().get("ONLY_ZOMBIE")


def strip(Z, act, nfr, zmesh, coll, name, tank):
    Z.rig.animation_data.action = act
    st = Stage("WalkV2_" + name, coll, [zmesh], floor_z=0.0)
    tiles = []
    try:
        for yaw in (90, 0):
            for k in range(8):
                scene.frame_set(round(k * nfr / 8))
                tiles.append(st.shoot(LOG_BLENDER + "/_wz_%d_%d.png" % (yaw, k), yaw_deg=yaw, pitch_deg=3, res=(240, 400),
                                      dist=4.3 if tank else 3.3, target=Vector((0, -0.1, 1.15 if tank else 0.92))))
        out = stitch(tiles, LOG_BLENDER + "/walk_v2_%s.png" % name, cols=8)
    finally:
        st.cleanup()
        for p_ in tiles:
            os.remove(p_)
        scene.frame_set(0); Z.rig.animation_data.action = None
    return rel(out)


def skate_check(Z, act, G, nfr):
    Z.rig.animation_data.action = act
    worst_err, worst_slip, prev = 0.0, 0.0, {}
    for fr in range(nfr + 1):
        scene.frame_set(fr); vl.update()
        t = (fr % nfr) / nfr
        for s in ("Left", "Right"):
            A, R, phi, ph = G.foot(s, t)
            got = Z.rig.matrix_world @ Z.pb[s + "Foot"].head
            worst_err = max(worst_err, (got - A).length)
            flat = False
            if ph[0] == "stance":
                st_ = G.stances[s][ph[1]]
                k_ = wrap(t - st_["u0"]) / (wrap(st_["u1"] - st_["u0"]) or 1.0)
                flat = st_.get("a1", 0.14) < k_ < st_.get("a2", 0.6)
            if flat:
                if s in prev and prev[s][0] == ph and fr - prev[s][2] == 1:
                    dy = got.y - prev[s][1].y
                    worst_slip = max(worst_slip, abs(dy - G.v / FPS), abs(got.x - prev[s][1].x), abs(got.z - prev[s][1].z))
                prev[s] = (ph, got, fr)
            else:
                prev.pop(s, None)
    scene.frame_set(0); Z.rig.animation_data.action = None
    return round(worst_err, 4), round(worst_slip, 4)


OUT = {}
for zn, (gfn, bfn, ufn, kout, T) in ZCFG.items():
    if ONLY and zn != ONLY:
        continue
    zrig = bpy.data.objects[zn + "_Rig"]; zmesh = bpy.data.objects[zn]
    coll = bpy.data.collections["BL_" + zn]
    Z = Rig(zrig)
    G = gfn(zrig)
    nfr = round(T * FPS)
    bodies = [(k / nfr, body_matrix(zrig, **bfn(k / nfr))) for k in range(nfr)]
    G.auto_drop(bodies, reach=0.97)
    frames = []
    for fr in range(nfr + 1):
        t = (fr % nfr) / nfr
        Z.reset()
        Mb = body_matrix(zrig, **bfn(t))
        Z.hips(Matrix.Translation((0, 0, -G.drop)) @ Mb)
        ufn(Z, t)
        vl.update()
        loc = Z.capture()
        Pm = G.legs(Mb, t, knee_out=kout)
        frames.append(locals_from(zrig, {k: v for k, v in Pm.items() if not k.startswith("_") and k != "Hips"}, loc))
    reach_err = max(G.errs) if G.errs else 0.0
    # ---- death (same as chr_anims.py)
    Z.reset(); vl.update()
    zs = [(zmesh.matrix_world @ v.co) for v in zmesh.data.vertices]
    py = max(c.y for c in zs if c.z > 0.3) - 0.02
    N = 36
    dframes = []
    for fr in range(N + 1):
        Z.reset()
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
        ground(Z, zmesh); vl.update(); dframes.append(Z.capture())
    for nm in ("A_Zombie_Walk", "A_Zombie_Death"):          # exact action names for this rig
        for a_ in [a for a in bpy.data.actions if a.name == nm or a.name.startswith(nm + ".")]:
            bpy.data.actions.remove(a_)
    walk = Z.key("A_Zombie_Walk", frames)
    death = Z.key("A_Zombie_Death", dframes)
    sk = skate_check(Z, walk, G, nfr)
    sp = strip(Z, walk, nfr, zmesh, coll, zn.split("_")[-1], "Tank" in zn)
    Z.push("A_Zombie_Walk", walk); Z.push("A_Zombie_Death", death)
    lc = vl.layer_collection.children["BL_" + zn]; was = lc.hide_viewport; lc.hide_viewport = False; vl.update()
    try:
        fbx = export_anims(zrig, zmesh, ANIM + "/" + zn + "_Anims.fbx")
    finally:
        lc.hide_viewport = was
    Z.clear()
    for a_ in (walk, death):                                  # keep the file clean for the next rig's exact names
        a_.use_fake_user = False
    OUT[zn] = {"fbx": fbx, "A_Zombie_Walk": dict(frames=[0, nfr], seconds=round(nfr / FPS, 3), loop=True,
                                                  clip_speed_mps=G.v, pelvis_drop_m=round(G.drop, 3),
                                                  leg_reach_err_m=round(reach_err, 4),
                                                  ankle_err_m=sk[0], planted_slip_m_per_frame=sk[1], strip=sp),
               "A_Zombie_Death": dict(frames=[0, N], seconds=round(N / FPS, 3))}
    bpy.data.actions.remove(walk); bpy.data.actions.remove(death)
result = OUT
