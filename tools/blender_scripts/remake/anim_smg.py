# md remake: SMG set, third person (exec'd by chr_soldier_anims_v3.py after the rifle clips). Legs, hips and timing are the rifle clips' own (they passed review);
# the SMG is carried up at the shoulder like the rifle: right hand on its pistol grip (Socket_Weapon_R_Smg), left hand (the open glove) around its vertical foregrip.
# The game does no left-hand IK for this set, so the clip's hand is final. Fire: one kick every 4 frames = the Wasp's 900 rounds per minute.
exec(open(RD + "pistol_hold.py", encoding="utf-8").read())
SG = imp(ST + "/SM_Wpn_SMG.fbx"); vl.update()
for o in SG: o.name = "Smg" if o.type == 'MESH' and not o.parent else "Smg_" + o.name.split(".")[0]
SM = Solver(rig, KRS, KLS); SM.sw = {"Right": (40, .4), "Left": (40, .4)}; GVS = np.array([[*(o.matrix_world @ v.co), 1] for o in SG if o.type == 'MESH' for v in list(o.data.vertices)[::2]], np.float32)
CLS = {}
def sclip(name, n, loop=True, **info): return lambda f: CLS.__setitem__(name, (f, n, loop, info)) or f
SLOC = (0, .235, .018)                                                # middle of the SMG's butt plate in gun space
def sgun(butt, yaw, pitch, cant=0, d=(0, 0, 0)): return gun(butt, yaw, pitch, cant, d, SLOC)
SEL = {"Right": (-.55, .25, -.8), "Left": (.55, .0, -.85)}; SSW = {"Right": (24, .5), "Left": (24, .5)}
def smg(P, g, **kw): P = dict(P, gun=g, elbow=SEL, sw=SSW); P.update(kw); return P
CEL = {"Right": (-1, .25, -.55), "Left": SEL["Left"]}                   # crouched: right elbow a little out, clear of the stock bars
SB = (-.115, -.215, 1.400); SC = (-.115, -.212, 1.412)
def sidle(t, still=False):
    k = 0 if still else 1; b = k * .5 * (1 - cosw(t, .02)); w2 = k * math.sin(TAU * (2 * t + .13)); w3 = k * math.sin(TAU * (t - .10)); x, y, z = SB
    return smg(idle_pose(t, still), sgun((x, y, z + .003 * b), 3 + 1.0 * w3, 2 - 1.1 * b + .5 * w2, -12))
@sclip("Idle", 240)
def _(t): return sidle(t)
def skick(f): return (f / 1.2) * math.exp(1 - f / 1.2) if f >= 0 else 0.
@sclip("Fire", 24, shot_frames=[0, 4, 8, 12, 16, 20])
def _(t):
    f = t * 24; k = .5 * sum(skick((f - s) % 24) for s in range(0, 24, 4)) - .35; P = CL["Fire"][0](0)
    return smg(dict(P, hips=hips(-.024, .006 + .002 * k, -.052, 5, -2, -12), spine=(10 - .8 * k, 1.6, -21 - .4 * k), head=(12 - .4 * k, -12, 2)), sgun((-.112, -.172, 1.500), 0, -.9 * k, -6, d=(0, .010 * k, .0015 * k)))
@sclip("Walk", 60, **CL["Walk"][3])
def _(t):
    c = lambda ph, k=1: cosw(t, ph * k, k); return smg(CL["Walk"][0](t), sgun(SB, 3 + 1.6 * c(.09), 2 + 1.3 * c(.12, 2), -12, d=(0, 0, .45 * .019 * c(.055, 2))))
@sclip("Run", 38, **CL["Run"][3])
def _(t):
    c = lambda ph, k=1: cosw(t, ph * k, k); return smg(CL["Run"][0](t), sgun((-.160, -.245, 1.425), 26 + 4.0 * c(.07), 10 + 3.0 * c(.18, 2), -12, d=(0, 0, .35 * .036 * c(.105, 2))), elbow={"Right": (-1, .2, .1), "Left": (.72, .0, -.72)}, sw={"Right": (10, 1), "Left": (16, 1)})
@sclip("CrouchIdle", 240)
def _(t):
    b = .5 * (1 - cosw(t, .02)); w2 = math.sin(TAU * (2 * t + .13)); w3 = math.sin(TAU * (t - .10)); x, y, z = SC
    return smg(CL["CrouchIdle"][0](t), sgun((x, y, z + .003 * b), 3 + .8 * w3, 1 - .9 * b + .4 * w2, -12), elbow=CEL)
@sclip("CrouchWalk", 48, **CL["CrouchWalk"][3])
def _(t):
    c = lambda ph, k=1: cosw(t, ph * k, k); return smg(CL["CrouchWalk"][0](t), sgun(SC, 3 + 1.4 * c(.09), 1 + 1.0 * c(.13, 2), -12, d=(0, 0, .45 * .013 * c(.07, 2))), elbow=CEL)
# ---- roll: same body path; the SMG is pulled in to the port position (across the chest, muzzle up and left) and comes up again during the settle
_SI = sidle(0); STK = dict(yaw=45, pitch=-40, cant=25, butt=(-.075, -.255, 1.370))
def stuck(w, f_):
    R = Rz(STK["yaw"]) @ Rx(STK["pitch"]) @ Ry(STK["cant"]); L = mat(R, Vector(STK["butt"]) - R @ Vector(SLOC)); G0 = _SI["gun"]
    def f(Cw): a, b = G0(Cw), Cw @ L; return mat(a.to_quaternion().slerp(b.to_quaternion(), w).to_matrix(), a.translation.lerp(b.translation, w) + Cw.to_3x3() @ (Vector((.03, -.06, 0)) * math.exp(-((f_ - 3.8) / 1.8) ** 2)) + Vector((0, 0, .075 * math.exp(-((f_ - 23.) / 3.2) ** 2))))      # the last term lifts gun and arms over the knees while the feet come under
    return f
def sroll(f, z):
    P = roll_pose(f, z); e = smooth((f - 24) / 12); er = Vector(P["elbow"]["Right"]).lerp(Vector(SEL["Right"]), e) + Vector((-.6, 0, .35)) * (math.exp(-((f - 28) / 5) ** 2) + math.exp(-(f / 2.2) ** 2))
    k = smooth(f / 4) * (1 - smooth((f - 32) / 9))                    # starts and ends on the idle's own elbows
    return dict(P, gun=stuck(R_gw(f), f), elbow={"Right": er, "Left": SEL["Left"]}, sw={"Right": (round(24 - 12 * k), .5 + .5 * k), "Left": (24, .5)})
_zs = None
@sclip("Roll", RN, loop=False, **CL["Roll"][3])
def _(t):
    global _zs
    if _zs is None: _zs = roll_height(sroll)
    return sroll(t * RN, _zs(t * RN))
