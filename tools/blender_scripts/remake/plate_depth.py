# md remake: how deep (mm) do hard plates on different bones cut into each other, over all 12 clips plus crouch and slide?
#   args: <mesh cache folder> <folder with SK_Player_Soldier_v2.blend> [frame step=2] [print limit mm=1.5]
# Every plate is a distance field on one bone, so depth = -(field of B) at the surface points of A, both moved by their bones.
import os, re, bpy, math, numpy as np
from mathutils import Matrix, Vector
P0 = r"C:/Users/User/Documents/battle life/battle lifebattle life/"; RD = P0 + "tools/blender_scripts/remake/"
for _f in ("_sdf.py", "soldier_parts.py", "glove_grip.py"): exec(open(RD + _f, encoding="utf-8").read())
FINE = False; CA, BL = SCRIPT_ARGS[:2]; STEP = int(SCRIPT_ARGS[2]) if len(SCRIPT_ARGS) > 2 else 2; LIM = float(SCRIPT_ARGS[3]) if len(SCRIPT_ARGS) > 3 else 1.5
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
with bpy.data.libraries.load(BL + "/SK_Player_Soldier_v2.blend") as (s, d): d.objects = [n for n in s.objects if n == "SK_Player_Soldier_Rig"]
rig = d.objects[0]; bpy.context.scene.collection.objects.link(rig); a0 = set(bpy.data.actions); bpy.ops.import_scene.fbx(filepath=os.environ.get("BL_ANIMS", P0 + "Assets/_BattleLife/Art/Animations/SK_Player_Soldier_Anims.fbx")); ACT = {x.name.split("|")[1] if "|" in x.name else x.name: x for x in bpy.data.actions if x not in a0}
ROF = {"Pauldron": "LeftUpperArm", "HipSide": "LeftUpperLeg", "HipGuard": "LeftUpperLeg", "Toe": "LeftFoot"}; _t = open(RD + "chr_player_soldier_v2.py", encoding="utf-8").read(); _m = re.search(r"^RIG_OF = (\{.*\})", _t, re.M); ROF.update(eval(_m.group(1)) if _m else {})
rng = np.random.default_rng(1); IT = {}
for n, (f, p, b, h, bone, tris, mirr, flip) in PARTS.items():
    if bone is None or n in ("visor", "crest", "belt", "buckle", "bstrap", "fstrap", "tstrap", "sstrap", "collar", "bguard"): continue
    fn = CA + "/" + n + ".npz"; v = np.load(fn)["v"] if os.path.exists(fn) else mesh(f, *b, h)[0]; v = v[rng.permutation(len(v))[:3500]].astype(F); bone = ROF.get(bone, bone); v = grip_warp(v, GRIP_CURL, GRIP_THB).astype(F) if n == "gloveL" else v
    for sg, sfx in ((1, "_L"), (-1, "_R")):
        if not mirr and ((flip and sg == 1) or (not flip and sg == -1)): continue
        nm = n + (sfx if mirr or flip else ""); w = v * V(sg, 1, 1); IT[nm] = (f, sg, w, bone if sg == 1 else bone.replace("Left", "Right"), w.min(0) - .002, w.max(0) + .002)
NM = list(IT); rest = {b.name: np.array(b.matrix_local) for b in rig.data.bones}; pb = rig.pose.bones
def field(nm, P): f, sg = IT[nm][:2]; return np.full(len(P), 1., F) if nm == "gloveL" else f((P * V(sg, 1, 1)).astype(F))
def depth(a, b, T):
    """deepest point of a's surface inside b"""
    M = np.linalg.inv(T[IT[b][3]]) @ T[IT[a][3]]; q = IT[a][2] @ M[:3, :3].T + M[:3, 3]; k = ((q > IT[b][4]) & (q < IT[b][5])).all(1)
    return max(0., float(-field(b, q[k]).min())) * 1000 if k.sum() else 0.
def pose(): bpy.context.view_layer.update(); return {b.name: np.array(b.matrix) @ np.linalg.inv(rest[b.name]) for b in pb}
def rot(n, ax, deg): bpy.context.view_layer.update(); b = pb[n]; M = b.matrix.copy(); t = Matrix.Translation(M.translation); b.matrix = t @ Matrix.Rotation(math.radians(deg), 4, ax) @ t.inverted() @ M
def clear():
    rig.animation_data_clear()
    for b in pb: b.matrix_basis = Matrix.Identity(4)
PAIRS = [(a, b) for i, a in enumerate(NM) for b in NM[i + 1:] if IT[a][3] != IT[b][3]]; I_ = {b: np.eye(4) for b in rest}; REST = {p: max(depth(*p, I_), depth(p[1], p[0], I_)) for p in PAIRS}; BEST = {p: (REST[p], "rest") for p in PAIRS}
WHERE = {}
def where(a, b, T):
    """rest-space spots of the deepest contact on each of the two plates"""
    out = []
    for a, b in ((a, b), (b, a)):
        M = np.linalg.inv(T[IT[b][3]]) @ T[IT[a][3]]; q = IT[a][2] @ M[:3, :3].T + M[:3, 3]; k = np.nonzero(((q > IT[b][4]) & (q < IT[b][5])).all(1))[0]
        if len(k): f_ = field(b, q[k]); i = k[f_.argmin()]; out.append([a, IT[a][2][i].round(3).tolist(), b, q[i].round(3).tolist(), int((f_ < -.001).sum())])
    return out
def check(T, tag):
    for p in PAIRS:
        a, b = p; ca = T[IT[a][3]][:3, :3] @ IT[a][2].mean(0) + T[IT[a][3]][:3, 3]; cb = T[IT[b][3]][:3, :3] @ IT[b][2].mean(0) + T[IT[b][3]][:3, 3]
        if np.linalg.norm(ca - cb) > .5 * (np.linalg.norm(IT[a][5] - IT[a][4]) + np.linalg.norm(IT[b][5] - IT[b][4])): continue
        v = max(depth(a, b, T), depth(b, a, T))
        if v > BEST[p][0]: BEST[p] = (v, tag); WHERE[p] = where(a, b, T)
for k, x in sorted(ACT.items()):
    rig.animation_data_create(); rig.animation_data.action = x
    try: rig.animation_data.action_slot = x.slots[0]
    except Exception: pass
    for fr in range(int(x.frame_range[0]), int(x.frame_range[1]) + 1, STEP if "Idle" not in k else STEP * 6): bpy.context.scene.frame_set(fr); check(pose(), k.replace("A_Soldier_", "") + ":%d" % fr)
CLIPS = {p: BEST[p] for p in PAIRS}; BEST = {p: (REST[p], "rest") for p in PAIRS}
clear()
for sd in ("Left", "Right"): rot(sd + "UpperLeg", 'X', -88); rot(sd + "LowerLeg", 'X', 112); rot(sd + "Foot", 'X', -24); rot(sd + "UpperArm", 'X', -48)
rot("Spine", 'X', 22); check(pose(), "crouch"); clear()
rot("LeftUpperLeg", 'X', -75); rot("LeftLowerLeg", 'X', 12); rot("RightUpperLeg", 'X', -62); rot("RightLowerLeg", 'X', 105); rot("Spine", 'X', -20); rot("Chest", 'X', 25); rot("LeftUpperArm", 'X', 25); rot("RightUpperArm", 'X', -45); check(pose(), "slide")
fmt = lambda D: {a + "/" + b: [round(REST[(a, b)], 1), round(v, 1), t] for (a, b), (v, t) in sorted(D.items(), key=lambda q: -q[1][0]) if v > LIM}
result = {"clips [rest mm, worst mm, where]": fmt(CLIPS), "crouch_slide": fmt(BEST)}
if len(SCRIPT_ARGS) > 4: result["where"] = {a + "/" + b: WHERE[(a, b)] for a, b in WHERE if max(CLIPS[(a, b)][0], BEST[(a, b)][0]) > LIM and a[-2:] != "_R" and b[-2:] != "_R"}
