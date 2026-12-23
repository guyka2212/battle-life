# md remake: does cloth poke through hard plates, and do plates cut into each other, in the real clips plus crouch and slide?
#   args: <folder with SK_Player_Soldier_v2.blend>. poke = undersuit points covered by a plate at rest that come out in front of it.
import re
_a = list(SCRIPT_ARGS); SCRIPT_ARGS = [_a[0], _a[0], "none"]; exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/sheet.py").read())
from mathutils.bvhtree import BVHTree
A, crig = clips()
with bpy.data.libraries.load(ST + "/SK_Player_Soldier_v2.blend") as (s, d): d.objects = [n for n in s.objects if n.startswith("SP_") or n == "SK_Player_Soldier_Rig"]
for o in d.objects: sc.collection.objects.link(o); o.hide_set(False)
rig = next(o for o in d.objects if o.type == 'ARMATURE'); P = {o.name[3:]: o for o in d.objects if o.type == 'MESH'}
HARD = [n for n in P if re.match("ChestPlate|BackPlate|AbdomenPlates|LumbarPlates|ShoulderPad|UpperArmPlate|ForearmGuard|ElbowPad|ThighPlate|HipGuard|KneePad|ShinGuard|CalfPlate|ShoulderYoke|GroinPlate|SacralPlate|PowerPack|HelmetShell|JawGuard|Pouch|Holster", n)]
def state():
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); S_ = P["Undersuit"].evaluated_get(dg); me = S_.data; V = [S_.matrix_world @ v.co for v in me.vertices]; N = [v.normal.copy() for v in me.vertices]; B = {n: BVHTree.FromObject(P[n], dg) for n in HARD}; return V, N, B
def cast(V, N, B, ids): return {i for i in ids if B.ray_cast(V[i] - N[i] * .0005, N[i], .035)[0] is not None}
exec("def _p():\n    pass"); V, N, B = state(); R = {n: cast(V, N, B[n], range(len(V))) for n in HARD}; pairs = [(a, b) for i, a in enumerate(HARD) for b in HARD[i + 1:]]; OV = {p: len(B[p[0]].overlap(B[p[1]])) for p in pairs}
pb = rig.pose.bones
def rot(n, ax, deg): bpy.context.view_layer.update(); b = pb[n]; M = b.matrix.copy(); t = Matrix.Translation(M.translation); b.matrix = t @ Matrix.Rotation(math.radians(deg), 4, ax) @ t.inverted() @ M; bpy.context.view_layer.update()
def crouch():
    for sd in ("Left", "Right"): rot(sd + "UpperLeg", 'X', -88); rot(sd + "LowerLeg", 'X', 112); rot(sd + "Foot", 'X', -24); rot(sd + "UpperArm", 'X', -48)
    rot("Spine", 'X', 22)
def slide():
    rot("LeftUpperLeg", 'X', -75); rot("LeftLowerLeg", 'X', 12); rot("RightUpperLeg", 'X', -62); rot("RightLowerLeg", 'X', 105); rot("Spine", 'X', -20); rot("Chest", 'X', 25); rot("LeftUpperArm", 'X', 25); rot("RightUpperArm", 'X', -45)
JOB = [("Idle", "A_Soldier_RifleIdle", 1), *[("Walk%d" % f, "A_Soldier_RifleWalk", f) for f in (1, 8, 16, 23)], *[("Run%d" % f, "A_Soldier_RifleRun", f) for f in (1, 6, 11, 16)], ("Fire", "A_Soldier_RifleFire", 3), ("PistolFire", "A_Soldier_PistolFire", 3), ("SmgRun", "A_Soldier_SmgRun", 6), ("Crouch", crouch, 1), ("Slide", slide, 1)]
for nm, act, fr in JOB:
    if callable(act):
        rig.animation_data_clear()
        for b in pb: b.matrix_basis = Matrix.Identity(4)
        act()
    else: play(rig, A[act], fr)
    V, N, B = state(); poke = {}
    for n in HARD:
        out = [i for i in R[n] if B[n].ray_cast(V[i] + N[i] * .0005, N[i], .035)[0] is None]; k = []
        for i in out:
            h = B[n].ray_cast(V[i], -N[i], .035)
            if h[0] is not None: k.append(h[3])
        if k: poke[n] = [len(k), round(max(k) * 1000, 1)]
    ov = {a + "/" + b: len(B[a].overlap(B[b])) - OV[(a, b)] for a, b in pairs}; result[nm] = {"poke": poke, "plates": {k: v for k, v in ov.items() if v > 6}}
