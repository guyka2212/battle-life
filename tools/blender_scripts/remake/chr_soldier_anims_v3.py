# md remake: third-person soldier clips v3 (hand-made, 60 fps, in place). Run headless: args <staging folder with SK_Player_Soldier_v2.blend + rifle FBX> <out folder> [sets=Rifle,Pistol,Smg]
# Writes SK_Player_Soldier_Anims.fbx (new clips; the shipped clips of any set left out of [sets] are carried over), SK_Player_Soldier_Anims.json and a review .blend.
import os, sys, json
RD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; ST, OUT = SCRIPT_ARGS[:2]; SETS = (SCRIPT_ARGS[2] if len(SCRIPT_ARGS) > 2 else "Rifle,Pistol,Smg").split(",")
exec(open(RD + "anim_core.py", encoding="utf-8").read()); os.makedirs(OUT, exist_ok=True); FPS = 60; result = {}
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene; sc.render.fps = FPS; sc.render.fps_base = 1; vl = bpy.context.view_layer; SN = "SK_Player_Soldier"
with bpy.data.libraries.load(ST + "/SK_Player_Soldier_v2.blend") as (a, b): b.objects = [n for n in a.objects if n.startswith("SK_") or n.startswith("Socket_")]
for o in b.objects: sc.collection.objects.link(o)
rig = bpy.data.objects[SN + "_Rig"]; vl.update()
def imp(p, anim=False): a = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p, use_anim=anim); return [o for o in bpy.data.objects if o not in a]
GUN = imp(ST + "/SM_Wpn_AssaultRifle.fbx"); vl.update(); groot = next(o for o in GUN if o.name == "SM_Wpn_AssaultRifle"); RX = groot.matrix_world.copy(); GL = next(o for o in GUN if o.name.startswith("Socket_Grip_L")).matrix_world.copy()
# the mount as the game sees it (the shipped FBX's node, Unity axes on the gun side)
sold = imp(ST + "/SK_Player_Soldier.fbx"); vl.update(); r2 = next(o for o in sold if o.type == 'ARMATURE'); mnt = next(o for o in sold if o.name.startswith("Socket_Weapon_R_Rifle")); MNT = mnt.matrix_world.normalized(); HR = r2.matrix_world @ r2.data.bones["RightHand"].matrix_local
KR = RX.normalized() @ MNT.inverted() @ HR; KL = GL.normalized() @ Quaternion((.657152, -.657152, -.261059, .261059)).to_matrix().to_4x4()
for o in sold: bpy.data.objects.remove(o, do_unlink=True)
S = Solver(rig, KR, KL); S.sw = {"Right": (58, .3), "Left": (40, .5)}; result["wrists in gun space"] = [[round(v, 3) for v in K.translation] for K in (KR, KL)]
hipc = S.h["Hips"].copy()
def hips(x=0, y=0, z=0, pitch=0, roll=0, yaw=0): return Matrix.Translation(hipc + Vector((x, y, z))) @ (Rz(yaw) @ Rx(pitch) @ Ry(roll)).to_4x4() @ Matrix.Translation(-hipc)
def gun(butt, yaw, pitch, cant=0, d=(0, 0, 0), loc=(0, .345, .0)):
    """butt plate held at `butt` (rest coordinates of the chest = the shoulder pocket), muzzle direction in the world (yaw + = left, pitch + = down)"""
    R = Rz(yaw) @ Rx(pitch) @ Ry(cant); return lambda Cw: mat(R, Cw @ Vector(butt) + Vector(d) - R @ Vector(loc))
FL, FR = S.h["LeftFoot"], S.h["RightFoot"]
LOW = {"Right": (24, .5)}                                             # ready holds: elbow low and close; the gun is rolled a little outwards so the wrist stays straight
CLOW = {"Right": (15, .5)}
EL = {"Right": (-.55, .25, -.8), "Left": (.35, -.05, -.95)}
# ------------------------------------------------------------------------------------------------ clips: fn(t 0..1) -> pose, frames, info
CL = {}
def clip(name, n, loop=True, **info): return lambda f: CL.__setitem__(name, (f, n, loop, info)) or f
def stance_feet(): return {"Left": S.foot("Left", .155, -.20, 0, 8), "Right": S.foot("Right", -.165, .20, 0, -34)}
KN = {"Left": (.10, -1, 0), "Right": (-.42, -1, 0)}
def idle_pose(t, still=False):
    k = 0 if still else 1; b = k * .5 * (1 - cosw(t, .02)); w = k * math.sin(TAU * t); w2 = k * math.sin(TAU * (2 * t + .13)); w3 = k * math.sin(TAU * (t - .10))            # breath, weight shift (and its 2nd harmonic), follow-through
    return dict(hips=hips(-.024 + .015 * w + .003 * w2, .020 - .006 * w, -.043 - .005 * w * w + .003 * b, 4, 1.6 * w - 2.2, -12 + 1.6 * w3), spine=(7 - 1.6 * b + .4 * w2, -1.4 * w3 + 2.0, -20 - 1.0 * w3), clavL=(21, 1 + 1.5 * b), clavR=(-3, 1 + 1.8 * b),
                head=(2 + .7 * w2, 1.2 - .6 * w3, 3 + 4.0 * k * math.sin(TAU * (t - .22)) + 1.5 * w2), gun=gun((-.120, -.176, 1.395 + .003 * b), 3 + 1.0 * w3, 2 - 1.1 * b + .5 * w2, -20), feet=stance_feet(), knee=KN, elbow=EL, sw=LOW)
@clip("Idle", 240)
def _(t): return idle_pose(t)
def kick(f): f = f / 2.; return (f / 1.5) * math.exp(1 - f / 1.5) if f >= 0 else 0.
@clip("Fire", 36)
def _(t):
    f = t * 36; k = sum(kick((f - s) % 36) for s in (0, 12, 24)); P = idle_pose(0, True)
    P.update(sw={"Right": (32, .3)}, hips=hips(-.024, .006 + .004 * k, -.052, 5, -2, -12), spine=(10 - 1.6 * k, 1.6, -21 - .8 * k), head=(12 - 1.0 * k, -14, 2), clavL=(17, 3), clavR=(-2 - 3 * k, 6 + 1.0 * k), gun=gun((-.112, -.158, 1.505), 0, 0 - 1.5 * k, -8, d=(0, .020 * k, .002 * k))); return P
# ---- gaits: left foot lands at t = 0, right at t = .5 (CharacterAnimMath.FootPlantPhase)
def gait(T, v, L, R, sw): b = dict(u0=0, u1=L.pop("dur")); q = dict(L, **b); r = dict(R, u0=.5, u1=.5 + b["u1"]); return Walker(S, T, v, {"Left": q, "Right": r}, sw)
def feet(W, t): return {sd: W(sd, t)[:3] for sd in ("Left", "Right")}
def contacts(W): return {sd.lower(): [round(W.st[sd]["u0"] % 1, 3), round(W.st[sd]["u1"] % 1, 3)] for sd in ("Left", "Right")}
GW = gait(1.0, 1.5, dict(dur=.60, x=.088, yf=-.37, strike=20, off=46, a1=.16, a2=.52, yaw=5), dict(x=-.088, yf=-.37, strike=20, off=46, a1=.16, a2=.52, yaw=-9), dict(keys=[(.34, .30, .185, -42, .012), (.70, .86, .118, 6, .006)]))
@clip("Walk", 60, speed=1.5, contacts=contacts(GW))
def _(t):
    c = lambda ph, k=1: cosw(t, ph * k, k); z = -.072 - .019 * c(.055, 2); py = -10 - 5 * c(0); pr = -3.6 * c(.14); cy = -31 + 3.2 * c(.035); lag = -.019 * c(.095, 2)
    return dict(hips=hips(-.004 + .021 * c(.29), .012 + .008 * c(.18, 2), z, 6 + .9 * c(.06, 2), pr, py), spine=(6 + 1.3 * c(.10, 2), -.72 * pr + .6 * c(.33), cy - py), clavL=(21, 1 - 1.4 * c(.10, 2)), clavR=(-3, 1 - 1.4 * c(.10, 2)),
                head=(4 + .9 * c(.12, 2), .8 * c(.33), 1.5 * c(.06)), sw=LOW, gun=gun((-.120, -.176, 1.395), 3 + 1.6 * c(.09), 2 + 1.3 * c(.12, 2), -20, d=(0, 0, .45 * (.019 * c(.055, 2)) - .0 * lag)), feet=feet(GW, t), knee={"Left": (.12, -1, 0), "Right": (-.16, -1, 0)}, elbow=EL)
GR = gait(38 / 60, 5.6, dict(dur=.26, x=.075, yf=-.395, strike=5, off=58, a1=.14, a2=.40, yaw=2), dict(x=-.075, yf=-.345, strike=5, off=58, a1=.14, a2=.40, yaw=-4), dict(keys=[(.30, .16, .52, -98, .015), (.62, .80, .44, -34, .01), (.86, 1.10, .20, 4, 0)]))
@clip("Run", 38, speed=5.6, contacts=contacts(GR))
def _(t):
    c = lambda ph, k=1: cosw(t, ph * k, k); z = -.117 - .036 * c(.105, 2); py = -9 - 8 * c(.0); pr = -4.0 * c(.12); cy = -22 + 8.0 * c(.03)
    return dict(hips=hips(.013 * c(.13), -.01 + .012 * c(.2, 2), z, 8 + 2.0 * c(.10, 2), pr, py), spine=(18 + 2.4 * c(.16, 2), -.7 * pr + 1.5 * c(.2), cy - py), clavL=(14, 3 - 3 * c(.15, 2)), clavR=(0, 3 - 3 * c(.15, 2)),
                head=(7 + 1.5 * c(.17, 2), 1.2 * c(.2), 2.0 * c(.05)), sw={"Right": (4, 1)}, gun=gun((-.185, -.182, 1.345), 32 + 4.0 * c(.07), 14 + 3.0 * c(.18, 2), -18, d=(0, 0, .35 * .036 * c(.105, 2))), feet=feet(GR, t), knee={"Left": (.05, -1, .1), "Right": (-.07, -1, .1)}, elbow={"Right": (-1, .2, .28), "Left": EL["Left"]})          # elbow a little out: the stock runs past the forearm
def cstance(): return {"Left": S.foot("Left", .160, -.30, 0, 8), "Right": S.foot("Right", -.165, .27, -46, -20, pivot="ball")}
CK = {"Left": (.20, -1, .2), "Right": (-.42, -1, 0)}
@clip("CrouchIdle", 240)
def _(t):
    b = .5 * (1 - cosw(t, .02)); w = math.sin(TAU * t); w2 = math.sin(TAU * (2 * t + .13)); w3 = math.sin(TAU * (t - .10))
    return dict(hips=hips(-.008 + .010 * w, .035 - .008 * w, -.435 + .004 * b - .004 * w * w, 8, .8 * w - 1, -12 + 1.2 * w3), spine=(21 - 1.6 * b, -.8 * w3 + .8, -20 - .8 * w3), clavL=(15, 1 + 1.5 * b), clavR=(-3, 1 + 1.8 * b),
                head=(3 + .6 * w2, -2 - .5 * w3, 2 + 3.5 * math.sin(TAU * (t - .22)) + 1.2 * w2), sw=CLOW, gun=gun((-.120, -.172, 1.405 + .003 * b), 3 + .8 * w3, 1 - .9 * b + .4 * w2, -20), feet=cstance(), knee=CK, elbow=EL)
GC = gait(.8, 2.0, dict(dur=.58, x=.115, yf=-.46, strike=12, off=44, a1=.16, a2=.50, yaw=6), dict(x=-.115, yf=-.46, strike=12, off=44, a1=.16, a2=.50, yaw=-10), dict(keys=[(.34, .28, .20, -40, .02), (.70, .86, .135, 2, .01)]))
@clip("CrouchWalk", 48, speed=2.0, contacts=contacts(GC))
def _(t):
    c = lambda ph, k=1: cosw(t, ph * k, k); z = -.335 - .013 * c(.07, 2); py = -10 - 6 * c(0); pr = -3.4 * c(.14); cy = -31 + 3.0 * c(.035)
    return dict(hips=hips(-.004 + .022 * c(.28), .02 + .008 * c(.18, 2), z, 8 + 1.0 * c(.07, 2), pr, py), spine=(21 + 1.2 * c(.11, 2), -.75 * pr + .5 * c(.33), cy - py), clavL=(15, 1 - c(.10, 2)), clavR=(-3, 1 - c(.10, 2)),
                head=(4 + .8 * c(.13, 2), -2 + .8 * c(.33), 1.2 * c(.06)), sw=CLOW, gun=gun((-.120, -.172, 1.405), 3 + 1.4 * c(.09), 1 + 1.0 * c(.13, 2), -20, d=(0, 0, .45 * .013 * c(.07, 2))), feet=feet(GC, t), knee={"Left": (.10, -1, .2), "Right": (-.16, -1, .2)}, elbow=EL)
exec(open(RD + "anim_roll.py", encoding="utf-8").read())
if "Pistol" in SETS: exec(open(RD + "anim_dual.py", encoding="utf-8").read())
if "Smg" in SETS: exec(open(RD + "anim_smg.py", encoding="utf-8").read())
exec(open(RD + "anim_out.py", encoding="utf-8").read())
exec(open(RD + "anim_export.py", encoding="utf-8").read())
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/anims_review.blend", compress=True)
