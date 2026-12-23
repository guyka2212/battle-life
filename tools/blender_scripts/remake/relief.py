# md remake: clearance cuts. Sweeps chest, back, yoke and pouches through all clips (plus crouch and slide for the legs) as seen from the
# upper-arm plate, shoulder pad, thigh plate and top stomach lamella, and stores the swept distance on a 3 mm grid -> relief.npz, which
# soldier_parts.py cuts away (an armhole, in effect). args: <mesh cache folder> <folder with SK_Player_Soldier_v2.blend> [frame step=3]
# Every plate is a distance field on one bone, so depth = -(field of B) at the surface points of A, both moved by their bones.
import os, re, bpy, math, numpy as np
from mathutils import Matrix, Vector
P0 = r"C:/Users/User/Documents/battle life/battle lifebattle life/"; RD = P0 + "tools/blender_scripts/remake/"
for _f in ("_sdf.py", "soldier_parts.py"): exec(open(RD + _f, encoding="utf-8").read())
FINE = False; CA, BL = SCRIPT_ARGS[:2]; STEP = int(SCRIPT_ARGS[2]) if len(SCRIPT_ARGS) > 2 else 2; LIM = float(SCRIPT_ARGS[3]) if len(SCRIPT_ARGS) > 3 else 1.5
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
with bpy.data.libraries.load(BL + "/SK_Player_Soldier_v2.blend") as (s, d): d.objects = [n for n in s.objects if n == "SK_Player_Soldier_Rig"]
rig = d.objects[0]; bpy.context.scene.collection.objects.link(rig); a0 = set(bpy.data.actions); bpy.ops.import_scene.fbx(filepath=P0 + "Assets/_BattleLife/Art/Animations/SK_Player_Soldier_Anims.fbx"); ACT = {x.name.split("|")[1] if "|" in x.name else x.name: x for x in bpy.data.actions if x not in a0}
ROF = {"Pauldron": "LeftUpperArm", "HipSide": "LeftUpperLeg", "HipGuard": "LeftUpperLeg", "Toe": "LeftFoot"}; _t = open(RD + "chr_player_soldier_v2.py", encoding="utf-8").read(); _m = re.search(r"^RIG_OF = (\{.*\})", _t, re.M); ROF.update(eval(_m.group(1)) if _m else {})
rng = np.random.default_rng(1); IT = {}
for n, (f, p, b, h, bone, tris, mirr, flip) in PARTS.items():
    if bone is None or n in ("visor", "crest", "belt", "buckle", "bstrap", "fstrap", "tstrap", "sstrap", "collar", "bguard"): continue
    fn = CA + "/" + n + ".npz"; v = np.load(fn)["v"] if os.path.exists(fn) else mesh(f, *b, h)[0]; v = v[rng.permutation(len(v))[:3500]].astype(F); bone = ROF.get(bone, bone)
    for sg, sfx in ((1, "_L"), (-1, "_R")):
        if not mirr and ((flip and sg == 1) or (not flip and sg == -1)): continue
        nm = n + (sfx if mirr or flip else ""); w = v * V(sg, 1, 1); IT[nm] = (f, sg, w, bone if sg == 1 else bone.replace("Left", "Right"), w.min(0) - .002, w.max(0) + .002)
NM = list(IT); rest = {b.name: np.array(b.matrix_local) for b in rig.data.bones}; pb = rig.pose.bones
def field(nm, P): f, sg = IT[nm][:2]; return f((P * V(sg, 1, 1)).astype(F))
def depth(a, b, T):
    """deepest point of a's surface inside b"""
    M = np.linalg.inv(T[IT[b][3]]) @ T[IT[a][3]]; q = IT[a][2] @ M[:3, :3].T + M[:3, 3]; k = ((q > IT[b][4]) & (q < IT[b][5])).all(1)
    return max(0., float(-field(b, q[k]).min())) * 1000 if k.sum() else 0.
def pose(): bpy.context.view_layer.update(); return {b.name: np.array(b.matrix) @ np.linalg.inv(rest[b.name]) for b in pb}
def rot(n, ax, deg): bpy.context.view_layer.update(); b = pb[n]; M = b.matrix.copy(); t = Matrix.Translation(M.translation); b.matrix = t @ Matrix.Rotation(math.radians(deg), 4, ax) @ t.inverted() @ M
def clear():
    rig.animation_data_clear()
    for b in pb: b.matrix_basis = Matrix.Identity(4)
POSES = []
for k, x in sorted(ACT.items()):
    rig.animation_data_create(); rig.animation_data.action = x
    try: rig.animation_data.action_slot = x.slots[0]
    except Exception: pass
    for fr in range(int(x.frame_range[0]), int(x.frame_range[1]) + 1, STEP if "Idle" not in k else STEP * 6): bpy.context.scene.frame_set(fr); POSES.append(pose())
nclip = len(POSES); clear()
for sd in ("Left", "Right"): rot(sd + "UpperLeg", 'X', -88); rot(sd + "LowerLeg", 'X', 112); rot(sd + "UpperArm", 'X', -48)
rot("Spine", 'X', 22); POSES.append(pose()); clear(); rot("LeftUpperLeg", 'X', -75); rot("RightUpperLeg", 'X', -62); rot("Spine", 'X', -20); rot("Chest", 'X', 25); POSES.append(pose())
SOL = {"chest": (lambda P: np.maximum(np.maximum(cbase(P) - .021, poly(CH, *tuv(P))), P[:, 1] - .03), "Chest"), "back": (lambda P: np.maximum(np.maximum(cbase(P) - .020, poly(BK, *tuv(P, True))), -.022 - P[:, 1]), "Chest"), "yoke": (lambda P: np.maximum(PARTS["yoke"][0](P), -9), "Chest"),
       "pouch1": (lambda P: PARTS["pouch1"][0](mir(P)), "Hips"), "belt": (lambda P: np.maximum(torso(P) - .0085, np.abs(P[:, 2] - 1.046) - .021), "Hips")}
JOBS = {"lam": ("LeftUpperArm", ("chest", "back"), 0), "paul": ("LeftUpperArm", ("chest", "back", "yoke"), 0), "thigh": ("LeftUpperLeg", ("pouch1", "belt"), 1), "abs": ("Spine", ("chest",), 1)}; out = {}
for n, (bone, bs, ex) in JOBS.items():
    lo, hi = PARTS[n][2]; nx = np.ceil((hi - lo) / .003).astype(int) + 1; G = np.stack(np.meshgrid(*[lo[i] + np.arange(nx[i]) * .003 for i in range(3)], indexing="ij"), -1).reshape(-1, 3).astype(F); k = np.nonzero(PARTS_RAW[n][0](G) < .012)[0]; f = np.full(len(G), .05, F); g = G[k]
    for T in POSES if ex else POSES[:nclip]:
        for sg, bn in ((1, bone), (-1, bone.replace("Left", "Right"))):
            for b in bs: M = np.linalg.inv(T[SOL[b][1]]) @ T[bn]; f[k] = np.minimum(f[k], SOL[b][0](((g * V(sg, 1, 1)) @ M[:3, :3].T + M[:3, 3]).astype(F)))
    out[n] = f.reshape(nx); out[n + "_lo"] = lo; result = globals().get("result") or {}; result[n] = [round(float((f[k] < .001).mean()), 3), round(float(f.min()), 4)]
np.savez_compressed(RD + "relief.npz", **out)
