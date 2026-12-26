# md remake: checks on an exported zombie clip file, read back from the FBX. args: <staging> <SK_Zombie_Tank> [clip,clip] [limit m/s=10]
#  joint speeds with the Colossus' limits (elbow and knee under about 10 m/s, speed change under about 10 cm per frame), knee and elbow angle jumps, loop gap, take lengths, bones, Chest never turned
import bpy, json, math, re, numpy as np
exec(open("C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/fbx_takes.py", encoding="utf-8").read())
ST, NM = SCRIPT_ARGS[:2]; ONLY = SCRIPT_ARGS[2].split(",") if len(SCRIPT_ARGS) > 2 and SCRIPT_ARGS[2] else None; LIM = float(SCRIPT_ARGS[3]) if len(SCRIPT_ARGS) > 3 else 10.; AN = ST + "/" + NM + "_Anims.fbx"; J = json.load(open(ST + "/" + NM + "_Anims.json")); sc = bpy.context.scene; tk, hd = fbx_times(AN); bpy.ops.import_scene.fbx(filepath=AN); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); pb = rig.pose.bones; A = {re.sub(r"\.\d+$", "", a.name.split("|")[-1]): a for a in bpy.data.actions}; BAD = []
print("CHK bones", len(pb), "takes", {k: round(v, 3) for k, v in tk.items()})
for m in J["clips"]:
    n, N = m["clip"], m["frames"]
    if ONLY and n[9:] not in ONLY: continue
    a = A[n]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; f0 = int(round(a.frame_range[0])); X = {}; R = {}; ch = 0
    for f in range(N + 1):
        sc.frame_set(f0 + f); q = pb["Chest"].matrix_basis.to_quaternion(); ch = max(ch, 2 * math.degrees(math.acos(min(1, abs(q.w)))))
        for b in pb: X.setdefault(b.name, []).append(b.matrix.translation[:]); R.setdefault(b.name, []).append(b.matrix_basis.to_quaternion())
    X = {k: np.array(v) for k, v in X.items()}; print("CHK ==", n, "chest", round(ch, 3), "length off ms", round(abs(tk[n] - m["seconds"]) * 1000, 2), "loop gap mm", round(max(np.linalg.norm(v[0] - v[-1]) for v in X.values()) * 1000, 3) if m["loop"] else "-")
    if ch > .1 or abs(tk[n] - m["seconds"]) > .001: BAD.append((n, "chest or length"))
    for j, b in [(s[0].lower() + " " + p, s + q) for s in ("Left", "Right") for p, q in (("elbow", "LowerArm"), ("wrist", "Hand"), ("knee", "LowerLeg"), ("ankle", "Foot"))] + [("head", "Head"), ("hips", "Hips")]:
        Y = X[b]; Y = np.vstack([Y, Y[1:3]]) if m["loop"] else Y; v = np.diff(Y, axis=0); s = np.linalg.norm(v, axis=1) * 60; c = np.linalg.norm(np.diff(v, axis=0), axis=1) * 100; an = [math.degrees(x.rotation_difference(y).angle) for x, y in zip(R[b][:-1], R[b][1:])]; k = [i for i, x in enumerate(s) if x > LIM]; kc = [i + 1 for i, x in enumerate(c) if x > 10]
        print("CHK   %-9s %4.1f m/s @%d, change %4.1f cm @%d, turns %4.1f deg @%d%s" % (j, s.max(), s.argmax(), c.max(), c.argmax() + 1, max(an), int(np.argmax(an)), "  OVER %s change %s" % (k, kc) if k or kc else ""), flush=True)
        if k or kc: BAD.append((n, j, "frames", k, "change", kc))
result = dict(over=BAD)
