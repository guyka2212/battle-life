# md: movie-style zombie shamble - replaces A_Zombie_Walk on the three zombie rigs (original procedural animation).
#   Walker: left leg drags (stiff knee, foot turned in, toes scraping), heavy limping step on the right, lurch to the good side,
#           lolling head, both arms reaching at chest height, clawing out of sync, wrist grasps + twitches. 51 fr = 1.70 s.
#   Runner: same reaching arms, fast lurching stagger (two strides per loop), left foot scuffs on every other step,
#           stumble + catch in the second stride. 36 fr = 1.20 s.
#   Tank:   heavy lumbering drag, both feet scrape, huge right arm hangs low and swings, left arm reaches. 60 fr = 2.00 s.
# In place (Hips: up/down + side to side + rotation only, no forward travel), 30 fps, last frame == first frame.
# A_Zombie_Death is re-keyed with the exact same code as chr_anims.py so the FBX keeps both takes.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
_src = open(D + "chr_anims.py", encoding="utf-8").read()
exec(_src[:_src.index("def empty(")])                     # framework: Rig, ground, preview, export_anims, FPS, ANIM

TAU = 2 * math.pi


def bump(t, t0, w):
    """periodic gaussian bump on the unit loop."""
    d = (t - t0 + 0.5) % 1.0 - 0.5
    return math.exp(-(d / w) ** 2)


def pos(x):
    return max(0.0, x)


def smooth_pulse(x):
    """max(0, sin x)^2 - C1 continuous."""
    return pos(math.sin(x)) ** 2


def leg(Z, side, hip, knee, foot, toes=0.0, turn=0.0, roll=0.0, spread=0.0):
    Z.rot(side + "UpperLeg", 'X', -hip)                     # + hip = leg forward
    if spread:
        Z.rot(side + "UpperLeg", 'Y', spread)
    Z.rot(side + "LowerLeg", 'X', knee)                     # + = knee bend
    Z.rot(side + "Foot", 'X', foot)                         # + = toes down (plantar flex)
    if turn:
        Z.rot(side + "Foot", 'Z', turn)
    if roll:
        Z.rot(side + "Foot", 'Y', roll)
    if toes:
        Z.rot(side + "Toes", 'X', toes)


def arm(Z, side, raise_, inward, elbow, wrist, wrist_side=0.0, forearm_twist=0.0, shoulder=0.0):
    sg = 1 if side == "Left" else -1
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


def body(Z, x=0.0, z=0.0, roll=0.0, yaw=0.0, pitch=0.0):
    """rotations about the Hips joint (so no forward travel), then side/vertical offset."""
    hp = Z.rig.data.bones["Hips"].head_local
    R = (Matrix.Rotation(math.radians(roll), 4, 'Y') @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
         @ Matrix.Rotation(math.radians(-pitch), 4, 'X'))
    Z.hips(Matrix.Translation((x, 0, z)) @ Matrix.Translation(hp) @ R @ Matrix.Translation(-hp))


# ---------------------------------------------------------------- walker (left = bad, dragged leg; right = good leg)
def walker(Z, t):
    p = TAU * t
    # good leg: long heavy stride, high knee in swing (swing ~ t 0.55..1.0), heavy plant at t=0
    hipR = 21 * math.sin(p + 1.35) + 3 * math.sin(2 * p + 0.6)
    swingR = smooth_pulse(p + math.pi * 0.95)                     # >0 in the second half
    leg(Z, "Right", hipR, 10 + 48 * swingR ** 0.8, (hipR - 10 - 48 * swingR ** 0.8 + 8) * 0.8 + 4 * swingR,
        turn=-6, roll=0)
    # bad leg: drags forward slowly while the good leg stands (t 0..0.55), short stiff stance after.
    drag = 16 * math.sin(p - 0.25) - 4 * math.sin(2 * p - 0.5)   # skewed: slow forward slide, quick push back
    dragging = smooth_pulse(p - 0.05)                             # first half
    kL = 6 + 5 * dragging
    footL = (drag - kL) * 0.9 * (1 - dragging) + (22 + 14 * dragging - 0.5 * drag) * dragging
    leg(Z, "Left", drag, kL, footL, toes=-14 * dragging,
        turn=-20, roll=-9, spread=-3)
    # lurch toward the good (right, -X) side on the good-leg plant, hip drop when the bad leg takes weight
    lurch = smooth_pulse(p + 0.25) * 1.0
    badload = bump(t, 0.78, 0.09)
    body(Z, x=-0.055 * lurch + 0.02 * badload, z=-0.035 - 0.03 * badload + 0.012 * lurch,
         roll=-7 * lurch + 6 * badload, yaw=4 * math.sin(p + 0.4), pitch=8)
    # torso: compensating bend, shoulders roll with the lurch
    Z.rot("Spine", 'X', 6 + 2 * math.sin(2 * p)); Z.rot("Spine", 'Y', 5 * lurch - 4 * badload)
    Z.rot("Chest", 'X', 5); Z.rot("Chest", 'Z', -6 * math.sin(p + 0.9)); Z.rot("Chest", 'Y', 3 * math.sin(p + 2.0))
    # head lolls: heavy roll lagging the body, nod on impacts, twitch
    tw = bump(t, 0.55, 0.025)
    Z.rot("Neck", 'X', 8); Z.rot("Neck", 'Y', 9 * math.sin(p - 1.0) - 6)
    Z.rot("Head", 'Y', 14 * math.sin(p - 1.6) - 8 + 12 * tw); Z.rot("Head", 'X', 6 * math.sin(2 * p - 1.2) + 4 + 6 * badload)
    Z.rot("Head", 'Z', 7 * math.sin(p - 0.4) - 10 * tw)
    # arms: reaching forward at chest height, out of sync, clawing
    twL = bump(t, 0.32, 0.03); twR = bump(t, 0.86, 0.03)
    arm(Z, "Left", 74 + 7 * math.sin(p + 0.5) + 3 * math.sin(3 * p), 14 + 4 * math.sin(2 * p + 1.0),
        20 + 10 * math.sin(p + 2.2) + 14 * twL,
        18 + 26 * smooth_pulse(2 * p + 0.3) - 10 * twL, wrist_side=8 * math.sin(p + 1.5),
        forearm_twist=10 * math.sin(2 * p), shoulder=6 + 3 * math.sin(p))
    arm(Z, "Right", 80 + 6 * math.sin(2 * p + 2.4) - 4 * lurch, 12 + 5 * math.sin(p + 2.8),
        14 + 12 * math.sin(p + 4.4) - 16 * twR,
        12 + 30 * smooth_pulse(3 * p + 1.1) + 14 * twR, wrist_side=-10 * math.sin(2 * p + 0.2),
        forearm_twist=-12 * math.sin(p + 0.7), shoulder=5 + 4 * math.sin(p + 2.0))


# ---------------------------------------------------------------- runner (two strides per loop)
def runner(Z, t):
    p = TAU * t
    q = 2 * p                                                     # stride phase
    first = 0.5 * (1 + math.cos(p))                               # ~1 in stride 1 (around t=0), ~0 in stride 2
    first = smooth_pulse(p + math.pi / 2) ** 0.5                  # >0 for t in [0..0.25] U [0.75..1] wrap -> scuff stride
    scuff = smooth_pulse(p + 0.15)                                # left swing of the first stride (t ~0..0.5)
    stumble = bump(t, 0.72, 0.06)
    for side, ph in (("Left", 0.0), ("Right", math.pi)):
        s = q + ph
        h = 30 * math.sin(s) + 4 * math.sin(2 * s)
        sw = smooth_pulse(s + math.pi / 2)
        k = 14 + 62 * sw
        f = (h - k + 10) * 0.75 - 6 * sw
        toes, turn = 0.0, (-8 if side == "Left" else -4)
        if side == "Left":                                        # scuff: knee stays low, toe down drags
            k = k - 46 * sw * scuff
            h = h - 10 * sw * scuff
            f = f + 30 * sw * scuff
            toes = -18 * sw * scuff; turn = -8 - 12 * scuff
        if side == "Right":
            h = h + 10 * stumble; k = k + 25 * stumble           # catch step
        leg(Z, side, h, k, f, toes=toes, turn=turn)
    bob = math.cos(2 * q)
    lur = math.sin(q)
    body(Z, x=0.045 * lur, z=-0.045 + 0.022 * bob - 0.07 * stumble, roll=7 * lur + 4 * stumble,
         yaw=7 * math.sin(q + 0.5), pitch=18 + 16 * stumble)
    Z.rot("Spine", 'X', 8 + 3 * bob + 8 * stumble); Z.rot("Chest", 'X', 6 + 6 * stumble)
    Z.rot("Chest", 'Z', -10 * math.sin(q + 0.3)); Z.rot("Spine", 'Y', -5 * lur)
    Z.rot("Neck", 'X', -10 - 6 * stumble); Z.rot("Head", 'X', -6 + 5 * math.sin(2 * q - 1.0) + 14 * stumble)
    Z.rot("Head", 'Y', 10 * math.sin(q - 1.3) + 6 * math.sin(p)); Z.rot("Head", 'Z', 6 * math.sin(p + 0.8))
    tw = bump(t, 0.4, 0.03)
    arm(Z, "Left", 78 + 12 * math.sin(q + 0.9) + 20 * stumble, 14, 24 + 12 * math.sin(q + 2.1) - 10 * stumble,
        20 + 26 * smooth_pulse(q + 0.4) + 12 * tw, wrist_side=8 * math.sin(p + 1.2), forearm_twist=10 * math.sin(q),
        shoulder=6 + 6 * stumble)
    arm(Z, "Right", 70 + 14 * math.sin(q + 3.6 + 0.7 * math.sin(p)) + 28 * stumble, 12 + 6 * stumble,
        18 + 14 * math.sin(q + 4.9) + 20 * tw, 14 + 30 * smooth_pulse(q + 2.3) - 8 * tw,
        wrist_side=-10 * math.sin(p + 0.3), forearm_twist=-10 * math.sin(q + 1.0), shoulder=8 + 6 * stumble)


# ---------------------------------------------------------------- tank (both feet scrape, right arm hangs, left reaches)
def tank(Z, t):
    p = TAU * t
    for side, ph in (("Left", 0.0), ("Right", math.pi)):
        s = p + ph
        h = 15 * math.sin(s) - 3 * math.sin(2 * s)
        sw = smooth_pulse(s + math.pi / 2)
        k = 12 + 12 * sw                                          # barely lifts
        leg(Z, side, h, k, (h - k + 10) * 0.6 + 16 * sw, toes=-12 * sw,
            turn=(-10 if side == "Left" else 8), spread=(-5 if side == "Left" else 5))
    sway = math.sin(p)
    load = 0.5 * (1 - math.cos(2 * p))
    body(Z, x=0.08 * sway, z=-0.05 - 0.03 * load, roll=9 * sway, yaw=5 * math.sin(p + 0.6), pitch=12)
    Z.rot("Spine", 'X', 8); Z.rot("Spine", 'Y', -6 * sway); Z.rot("Chest", 'X', 8 + 3 * load)
    Z.rot("Chest", 'Z', -8 * math.sin(p + 0.8)); Z.rot("Chest", 'Y', -4 * sway)
    Z.rot("Neck", 'X', -14); Z.rot("Head", 'X', -4 + 4 * math.sin(2 * p - 1.4))
    Z.rot("Head", 'Y', 9 * math.sin(p - 1.4)); Z.rot("Head", 'Z', 5 * math.sin(p + 0.2))
    # huge right arm hangs low and swings like a pendulum (lags the body), slightly out to the side
    swing = 26 * math.sin(p - 1.2) + 5 * math.sin(2 * p - 2.0)
    arm(Z, "Right", swing, -10 - 4 * sway, 10 + 8 * pos(math.sin(p - 0.6)), 8 + 6 * math.sin(p - 2.0),
        forearm_twist=8 * math.sin(p - 1.0), shoulder=-8 + 4 * math.sin(p - 1.0))
    tw = bump(t, 0.6, 0.03)
    arm(Z, "Left", 70 + 6 * math.sin(p + 0.4) + 10 * tw, 12, 24 + 10 * math.sin(p + 1.9) - 12 * tw,
        20 + 26 * smooth_pulse(2 * p + 0.7) + 10 * tw, wrist_side=8 * math.sin(p + 1.0), shoulder=6)


ZCFG = {"SK_Zombie_Walker": (51, walker), "SK_Zombie_Runner": (36, runner), "SK_Zombie_Tank": (60, tank)}
ONLY = globals().get("ONLY_ZOMBIE")
OUT = {}
for zn, (nfr, fn) in ZCFG.items():
    if ONLY and zn != ONLY:
        continue
    zrig = bpy.data.objects[zn + "_Rig"]; zmesh = bpy.data.objects[zn]
    Z = Rig(zrig)
    frames = []
    for fr in range(nfr + 1):
        Z.reset()
        t = (fr % nfr) / nfr                                      # last frame == first frame exactly
        fn(Z, t)
        vl.update(); ground(Z, zmesh); vl.update(); frames.append(Z.capture())
    # in place: no forward travel; fix Y of the hips to the loop average (ground() only moves Z)
    walk = Z.key("A_Zombie_Walk", frames)
    tmp_coll = bpy.data.collections["BL_" + zn]
    # 6-frame strip, 3/4 front
    Z.rig.animation_data.action = walk
    st = Stage("Shamble_" + zn, tmp_coll, [zmesh], floor_z=0.0)
    tiles = []
    try:
        for k in range(6):
            fr = round(k * nfr / 6)
            scene.frame_set(fr)
            tiles.append(st.shoot(LOG_BLENDER + "/_sh_%d.png" % k, yaw_deg=-55, pitch_deg=4, res=(320, 460),
                                  dist=4.4 if "Tank" in zn else 3.4, target=Vector((0, -0.15, 1.15 if "Tank" in zn else 0.95))))
        strip = stitch(tiles, LOG_BLENDER + "/zombie_shamble_%s.png" % zn.split("_")[-1], cols=6)
    finally:
        st.cleanup()
        for pth in tiles:
            os.remove(pth)
        scene.frame_set(0); Z.rig.animation_data.action = None
    Z.reset(); vl.update()
    # ---- death (verbatim from chr_anims.py)
    zs = [(zmesh.matrix_world @ v.co) for v in zmesh.data.vertices]
    py = max(c.y for c in zs if c.z > 0.3) - 0.02
    N = 36
    frames = []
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
        ground(Z, zmesh); vl.update(); frames.append(Z.capture())
    death = Z.key("A_Zombie_Death", frames)
    Z.push("A_Zombie_Walk", walk); Z.push("A_Zombie_Death", death)
    lc = vl.layer_collection.children["BL_" + zn]; was = lc.hide_viewport; lc.hide_viewport = False; vl.update()
    try:
        fbx = export_anims(zrig, zmesh, ANIM + "/" + zn + "_Anims.fbx")
    finally:
        lc.hide_viewport = was
    Z.clear()
    # loop check: first vs last captured pose
    OUT[zn] = {"fbx": fbx, "A_Zombie_Walk": dict(frames=[0, nfr], seconds=round(nfr / FPS, 3), loop=True,
                                                  strip=rel(strip)),
               "A_Zombie_Death": dict(frames=[0, N], seconds=round(N / FPS, 3))}
result = OUT
