# md remake: dual pistols, third person (exec'd by chr_soldier_anims_v3.py after the rifle clips). Legs, hips and timing are the rifle clips' own (they passed review);
# the torso is squared up and both arms hold a pistol of their own at chest height, muzzles straight ahead. Fire: both arms extended, one shot per clip:
# A_Soldier_PistolFire_R / _L fire at frame 0 and are quiet again after 9 frames, the pair's shot interval (380 rpm); A_Soldier_PistolFire = _R (single-clip fallback).
exec(open(RD + "pistol_hold.py", encoding="utf-8").read())
PG = imp(ST + "/SM_Wpn_Pistol.fbx"); PG2 = imp(ST + "/SM_Wpn_Pistol.fbx"); vl.update()
for n, g_ in (("PistolR", PG), ("PistolL", PG2)):
    for o in g_: o.name = n if o.type == 'MESH' and not o.parent else n + "_" + o.name.split(".")[0]
SP = Solver(rig, KRPC, KLCC if SN + "_GloveL_Closed_LOD0" in bpy.data.objects else KLP); SP.sw = {"Right": (40, .4), "Left": (40, .4)}; GVP = np.array([[*(o.matrix_world @ v.co), 1] for o in PG if o.type == 'MESH' for v in list(o.data.vertices)[::3]], np.float32)
CLP = {}
def pclip(name, n, loop=True, **info): return lambda f: CLP.__setitem__(name, (f, n, loop, info)) or f
def pist(sd, x, y, z, yaw=0, pitch=0, cant=0, d=(0, 0, 0)):
    """top of the grip at (x outwards, y, z) in the chest's rest frame, muzzle direction in the world: yaw + = inwards, pitch + = down, cant + = sights lean inwards"""
    s = 1 if sd == "Left" else -1; R = Rz(-s * yaw) @ Rx(pitch) @ Ry(-s * cant); return lambda Cw: mat(R, Cw @ Vector((s * x, y, z)) + Vector(d))
PEL = {"Right": (-.42, .15, -.9), "Left": (.42, .10, -.9)}; TURN = 27.                # chest yaw taken out of the rifle's bladed stance
import json as _j
LOUT = _j.loads(os.environ.get("BL_LOUT", "{}"))
def lout(clip, x, lim=6):
    """left elbow of one clip: outward share of its direction. It stands as far out as the right one and clear of chest and thigh; the wrist may pull it only `lim` degrees"""
    x = LOUT.get(clip, x); return dict(elbow={"Right": PEL["Right"], "Left": (x, .10, -.9)}, sw={"Left": (lim, 1.)})
def pair(P, r, l=None, turn=TURN, clav=(8, 1), **kw):
    p, ro, y = P["spine"]; P = dict(P, spine=(p, ro, y + turn), clavR=clav, clavL=clav, elbow=PEL, sw={}); P.update(kw); P["gun"] = pist("Right", *r[:3], **(r[3] if len(r) > 3 else {})); l = l or r; P["gunL"] = pist("Left", *l[:3], **(l[3] if len(l) > 3 else {})); return P
IDL = (.128, -.455, 1.440)
def pidle(t, still=False):
    k = 0 if still else 1; b = k * .5 * (1 - cosw(t, .02)); w3 = k * math.sin(TAU * (t - .10)); w2 = k * math.sin(TAU * (2 * t + .13)); x, y, z = IDL; P = idle_pose(t, still)
    return pair(P, (x, y, z + .004 * b, dict(yaw=2 + .8 * w3, pitch=1 - 1.2 * b + .5 * w2, cant=8)), (x + .004, y + .012, z - .004 + .005 * b, dict(yaw=2 - .8 * w3, pitch=2 - 1.0 * b - .5 * w2, cant=8)), clav=(8, 1 + 1.5 * b), **lout("Idle", .49))
@pclip("Idle", 240)
def _(t): return pidle(t)
def pkick(f): return (f / 1.6) * math.exp(1 - f / 1.6) if f >= 0 else 0.
FIR = (.108, -.715, 1.565)
def pfire(sd):
    def fn(t):
        k = pkick(t * 24); P = idle_pose(0, True); x, y, z = FIR; a = {s: (x, y + (.040 * k if s == sd else .004 * k), z + (.018 * k if s == sd else 0), dict(yaw=2.0, pitch=-(9.0 * k if s == sd else 0), cant=4)) for s in ("Right", "Left")}; s = 1 if sd == "Left" else -1
        return pair(dict(P, spine=(8 - 1.0 * k, 1.6, -20 + 2.2 * k * s), hips=hips(-.024, .004 + .003 * k, -.052, 5, -2, -12), head=(5 - .6 * k, 0, 0)), a["Right"], a["Left"], turn=29, clav=(16, 3))
    return fn
pclip("Fire", 24, shot_frames=[0], hand="right")(pfire("Right")); pclip("Fire_R", 24, shot_frames=[0], hand="right")(pfire("Right")); pclip("Fire_L", 24, shot_frames=[0], hand="left")(pfire("Left"))
@pclip("Walk", 60, **CL["Walk"][3])
def _(t):
    c = lambda ph, k=1: cosw(t, ph * k, k); x, y, z = IDL; P = CL["Walk"][0](t); zz = dict(d=(0, 0, .45 * .019 * c(.055, 2)))
    return pair(P, (x, y + .012 * c(.52), z, dict(yaw=2 + 1.2 * c(.09), pitch=2 + 1.5 * c(.12, 2), cant=8, **zz)), (x + .003, y + .010 - .012 * c(.52), z, dict(yaw=2 - 1.2 * c(.09), pitch=2 + 1.5 * c(.17, 2), cant=8, **zz)), clav=(8, 1 - 1.4 * c(.10, 2)), **lout("Walk", .49))
@pclip("Run", 38, **CL["Run"][3])
def _(t):                                                                      # arms drive a little against the legs, pistols stay up and pointing ahead
    c = lambda ph, k=1: cosw(t, ph * k, k); P = CL["Run"][0](t); zz = dict(d=(0, 0, .35 * .036 * c(.105, 2)))
    return pair(P, (.160, -.400 + .050 * c(.52), 1.385 - .020 * c(.52), dict(yaw=5 + 3 * c(.07), pitch=12 + 3.5 * c(.18, 2) + 4 * c(.55), cant=10, **zz)), (.160, -.400 - .050 * c(.52), 1.385 + .020 * c(.52), dict(yaw=5 - 3 * c(.07), pitch=12 + 3.5 * c(.18, 2) - 4 * c(.55), cant=10, **zz)), turn=20, clav=(8, 3 - 3 * c(.15, 2)))
CID = (.128, -.450, 1.495)
@pclip("CrouchIdle", 240)
def _(t):
    b = .5 * (1 - cosw(t, .02)); w3 = math.sin(TAU * (t - .10)); w2 = math.sin(TAU * (2 * t + .13)); x, y, z = CID
    return pair(CL["CrouchIdle"][0](t), (x, y, z + .004 * b, dict(yaw=2 + .7 * w3, pitch=1 - .9 * b + .4 * w2, cant=8)), (x + .004, y + .010, z - .004 + .005 * b, dict(yaw=2 - .7 * w3, pitch=2 - .8 * b - .4 * w2, cant=8)), clav=(8, 1 + 1.5 * b), **lout("CrouchIdle", .53))
@pclip("CrouchWalk", 48, **CL["CrouchWalk"][3])
def _(t):
    c = lambda ph, k=1: cosw(t, ph * k, k); x, y, z = CID; zz = dict(d=(0, 0, .45 * .013 * c(.07, 2)))
    return pair(CL["CrouchWalk"][0](t), (x, y + .010 * c(.52), z, dict(yaw=2 + 1.0 * c(.09), pitch=1 + 1.2 * c(.13, 2), cant=8, **zz)), (x + .003, y + .008 - .010 * c(.52), z, dict(yaw=2 - 1.0 * c(.09), pitch=2 + 1.2 * c(.18, 2), cant=8, **zz)), clav=(8, 1 - c(.10, 2)), **lout("CrouchWalk", .57))
# ---- roll: same body path; both pistols tucked against the chest, muzzles up, out again during the settle
_PI = pidle(0); SP.solve(_PI); QHP = (SP.Cw.to_3x3().transposed() @ (Rz(_PI["head"][2]) @ Rx(_PI["head"][0]) @ Ry(_PI["head"][1]))).to_quaternion()
def ptuck(sd, w, G0, up=0.):
    s = 1 if sd == "Left" else -1; L = mat(Rz(-s * 24) @ Rx(-62) @ Ry(0), Vector((s * .125, -.300, 1.375)))
    def f(Cw): a, b = G0(Cw), Cw @ Matrix.Translation((s * .3 * up, -.4 * up, up)) @ L; return mat(a.to_quaternion().slerp(b.to_quaternion(), w).to_matrix(), a.translation.lerp(b.translation, w))
    return f
R_pw = Mono([(0, .15), (5, 1), (18, 1), (21, .92), (25, .40), (30, .06), (34, 0), (45, 0)])
def proll(f, z):
    P = roll_pose(f, z); u = smooth((f - 24) / 14); p, ro, y = P["spine"]; w = R_pw(f); h = R_hd(f); c = (8 - 4 * h, 1 + 6 * h)
    return dict(P, spine=(p, ro, y + TURN * (1 - .75 * h)), headq=QHP.slerp(QT, h), gun=ptuck("Right", w, _PI["gun"]), gunL=ptuck("Left", w, _PI["gunL"], .034 * math.exp(-((f - 20.5) / 2.4) ** 2)), clavR=c, clavL=c, **lout("Roll", .49))
_zp = None
@pclip("Roll", RN, loop=False, **CL["Roll"][3])
def _(t):
    global _zp
    if _zp is None: _zp = roll_height(proll)
    return proll(t * RN, _zp(t * RN))
