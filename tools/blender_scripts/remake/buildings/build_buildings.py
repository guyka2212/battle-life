# md remake buildings: build the kit with LOD0, LOD1, LOD2 in one FBX per piece, the ready-made outposts, and the box colliders. Run headless through _headless.py.
#   args: <draft folder> <texture folder> [piece,piece,... | all | kit | ready]
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
import os, zlib, json
for f in ("_bl_tex.py", "remake/buildings/bld_parts.py", "remake/buildings/bld_pieces.py", "remake/buildings/bld_far.py", "remake/buildings/bld_big.py", "remake/buildings/bld_colliders.py"): exec(compile(open(D + f, encoding="utf-8").read(), f, "exec"))
_L = {"__name__": "lay"}; exec(compile(open(D + "remake/buildings/bld_layout.py", encoding="utf-8").read(), "lay", "exec"), _L)
ODIR, TEX = SCRIPT_ARGS[:2]; assert "Assets" not in ODIR; W = SCRIPT_ARGS[2] if len(SCRIPT_ARGS) > 2 else "all"; result = {}; mats = kitmats(TEX); over = []; BLD = ODIR + "/BldColliders.json"
def export(n, sub, make):
    os_ = [finish(make(l), "SM_Env_%s_LOD%d" % (n, l), mats) for l in (0, 1, 2)]; bpy.context.view_layer.update(); export_static(os_, "%s/%s/SM_Env_%s.fbx" % (ODIR, sub, n)); r = []
    for o in os_: v = np.array([q.co[:] for q in o.data.vertices]); r.append(len(o.data.polygons)); lo, hi = v.min(0), v.max(0); r += [np.round(lo, 2).tolist() + np.round(hi, 2).tolist()] if o is os_[0] else []; bpy.data.objects.remove(o)
    result[n] = str(r); t = [r[0], r[2], r[3]]
    if n in LIMIT and (t[1] > LIMIT[n][0] or t[2] > LIMIT[n][1]): over.append((n, t[1:], LIMIT[n]))
for n, (sub, fn) in PIECES.items():
    if W in ("all", "kit") or n in W.split(","): export(n, sub, lambda l, n=n: one(n, l))
SH = json.load(open(D + "../../Assets/_BattleLife/Art/Models/Environment/EnvColliders.json"))["models"]; COLLIDERS["WatchTower"] = SH["SM_Env_WatchTower"]
def world(items):
    """colliders of a ready-made building: the boxes of its pieces, turned into place"""
    out = []; r3 = lambda a: [round(float(x), 4) for x in a]
    for n, p, yaw in items:
        a = math.radians(yaw); qy = (0, math.sin(a / 2), 0, math.cos(a / 2)); Y = lambda v: (math.cos(a) * v[0] + math.sin(a) * v[2], v[1], -math.sin(a) * v[0] + math.cos(a) * v[2])
        for b in COLLIDERS.get(n, SH.get("SM_Env_" + n, [])):
            c = np.array(Y(b["center"])) + p; s = b["size"]
            if "rotation" in b: x, y, z, w = b["rotation"]; X, Y_, Z, W_ = qy; out.append(dict(center=r3(c), size=s, rotation=[round(v, 6) for v in (W_ * x + X * w + Y_ * z - Z * y, W_ * y - X * z + Y_ * w + Z * x, W_ * z + X * y - Y_ * x + Z * w, W_ * w - X * x - Y_ * y - Z * z)]))
            else: out.append(dict(center=r3(c), size=[s[2], s[1], s[0]] if round(yaw / 90) % 2 else s))
    return out
for n in READYMADE:
    it = _L["outpost"](n.split("_")[1])[0]; COLLIDERS[n] = world(it)
    if W in ("all", "ready") or n in W.split(","): export(n, "Buildings", lambda l, it=it: assemble(it, l))
json.dump(dict(models={"SM_Env_" + k: v for k, v in COLLIDERS.items()}), open(BLD, "w"), indent=1); result["over limit"] = over
