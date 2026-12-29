# md remake buildings: build the new kit (LOD0 for the sample) and export the draft FBX. Run headless through _headless.py.
#   args: <draft folder> <texture folder> [piece,piece,... | all]
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
import os, zlib
for f in ("_bl_tex.py", "remake/buildings/bld_parts.py", "remake/buildings/bld_pieces.py"): exec(compile(open(D + f, encoding="utf-8").read(), f, "exec"))
OUT, TEX = SCRIPT_ARGS[:2]; W = SCRIPT_ARGS[2] if len(SCRIPT_ARGS) > 2 else "all"; result = {}; mats = kitmats(TEX)
for n, (sub, fn) in PIECES.items():
    if W != "all" and n not in W.split(","): continue
    k = Kit(0, zlib.crc32(n.encode()) & 0xffff); fn(k); o = finish(k, "SM_Env_%s_LOD0" % n, mats); used = sorted({p.material_index for p in o.data.polygons}); idx = [used.index(p.material_index) for p in o.data.polygons]; ms = [mats[i] for i in used]; o.data.materials.clear(); [o.data.materials.append(m) for m in ms]; o.data.polygons.foreach_set("material_index", idx)
    bpy.context.view_layer.update(); export_static([o], "%s/%s/SM_Env_%s.fbx" % (OUT, sub, n)); v = [q.co for q in o.data.vertices]; result[n] = "%d tris %s..%s" % (len(o.data.polygons), [round(min(q[i] for q in v), 2) for i in range(3)], [round(max(q[i] for q in v), 2) for i in range(3)]); bpy.data.objects.remove(o)
# box colliders in Unity model space, same form as EnvColliders.json. Walls, windows, doors and pillar keep the shipped colliders; only the pieces below are new or changed.
import json
def bx(x0, x1, y0, y1, z0, z1): return dict(center=[round(-(x0 + x1) / 2, 3), round((z0 + z1) / 2, 3), round(-(y0 + y1) / 2, 3)], size=[round(x1 - x0, 3), round(z1 - z0, 3), round(y1 - y0, 3)])
def stair_boxes():
    """one smooth ramp along the step noses, two sloped side rails and an upright box at each foot post, climbing towards Unity +X. Nothing reaches past the visible rail end, x = -2.62"""
    a = math.atan2(RISE, RUN1 - RUN0); q = [0., 0., round(math.sin(a / 2), 6), round(math.cos(a / 2), 6)]; L = math.hypot(RISE, RUN1 - RUN0); out = []
    for z0, z1, w, th in ((0, 0, 1.72, .24), (.89, .06, .06, .97), (-.89, .06, .06, .97)):
        off = -th / 2 if w > 1 else z1 + th / 2 - .1; c = .68 if w < 1 else 0; out.append(dict(center=[round((RUN0 + RUN1) / 2 - math.sin(a) * off + math.cos(a) * c / 2, 4), round(.05 + RISE / 2 + math.cos(a) * off + math.sin(a) * c / 2, 4), z0], size=[round(L - c, 4), th, w], rotation=q))
        if c: out.append(dict(center=[RUN0 + .23, .53, z0], size=[.50, 1.06, w]))
    return out
br = lambda L, w: [bx(-L / 2, L / 2, -.2, .2, 0, .92), bx(-L / 2, -w, -.2, .2, .92, 2.75), bx(w, L / 2, -.2, .2, .92, 2.75), bx(-L / 2, L / 2, -.2, .2, 2.75, 3.5)]
C = {"WallDamaged_4m": br(4, 1.05), "WallDamaged_2m": br(2, .55), "Building_FloorPlate_2x2": [bx(-1, 1, -1, 1, -.12, .05)], "Floor_Slab_2x2": [bx(-1, 1, -1, 1, -.18, .05)], "Floor_Slab_4x4": [bx(-2, 2, -2, 2, -.18, .05)],
     "Floor_StairOpening_2x4": [bx(-2, 2, s * .969 - .031, s * .969 + .031, .05, 1.08) for s in (-1, 1)], "Stair_3m5": stair_boxes(), "Roof_Deck_2x2": [bx(-1, 1, -1, 1, 0, .30)], "Roof_Edge_2m": [bx(-1, 1, -.44, .155, 0, .60)], "Roof_Edge_4m": [bx(-2, 2, -.44, .155, 0, .60)], "Roof_Corner": [bx(-.5, .2, -.5, .2, -.17, .65)], "Roof_AirUnit": [bx(-.8, 1.1, -.48, .45, 0, .88)], "Roof_Hatch": [bx(-.55, .55, -.55, .55, 0, .27)], "Roof_Antenna": [bx(-.24, .24, -.24, .24, 0, .16), bx(-.04, .04, -.04, .04, .16, 2.9)], "Ivy_Climb_A": [], "Ivy_Climb_B": [], "Ivy_Hang": []}
json.dump(dict(models={"SM_Env_" + k: v for k, v in C.items()}), open(OUT + "/BldColliders.json", "w"), indent=1)
