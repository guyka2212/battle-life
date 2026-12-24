# md remake: Walker LODs read back from the FBX. args: <staged folder> <out png folder> [tile]
#  glow = area (mm2, seen from that side at the size it has on screen) that lights up in the emission map, eyes and boils apart, all three variants; and close pictures of the three LODs, back faces culled
import bpy, math, os, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SA = list(SCRIPT_ARGS); ST, OUT = SA[:2]; TILE = int(SA[2]) if len(SA) > 2 else 380; SCRIPT_ARGS = [OUT, ST, "none", str(TILE), "20"]
exec(open("C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/zsheet.py", encoding="utf-8").read())
def emi(vn): i = bpy.data.images.load(ST + "/Textures/T_Zombie_Walker%s_Emission.png" % ("_" + vn if vn else "")); a = np.empty(i.size[0] * i.size[1] * 4, F); i.pixels.foreach_get(a); return a.reshape(i.size[1], i.size[0], 4)[..., :3].max(2)
E_ = {vn: emi(vn) for vn in ("", "Toxic", "Drowned")}; EYE = (Vector((-.016, -.336, 1.552)), Vector((.046, -.326, 1.560))); r = zed(1); g = {}; tris = {}
for o in sorted([o for o in r["all"] if o.type == 'MESH'], key=lambda o: o.name):
    l_ = o.name.split(".")[0][-4:]; me = o.data; me.calc_loop_triangles(); co = [(o.matrix_world @ v.co) for v in me.vertices]; T = [t.vertices[:] for t in me.loop_triangles]; UV = [[me.uv_layers[0].data[k].uv[:] for k in t.loops] for t in me.loop_triangles]; tr = BVHTree.FromPolygons(co, T); tris[l_] = len(T); st = .0005
    for yaw in (0, -30, 30):
        y = math.radians(yaw); d = Vector((-math.sin(y), math.cos(y), 0)); rt = Vector((math.cos(y), math.sin(y), 0))
        for side, e in zip(("R", "L"), EYE):
            hit = {vn: 0. for vn in E_}; n = 0
            for i in range(-26, 27):
                for j in range(-26, 27):
                    p = e + rt * i * st + Vector((0, 0, j * st)); og = p - d * .6; h = tr.ray_cast(og, d, 2)
                    while h[0] and h[1].dot(d) > 0: h = tr.ray_cast(h[0] + d * 1e-4, d, 2)
                    if not h[0] or (h[0] - e).length > .022: continue
                    a, b, c = [co[k] for k in T[h[2]]]; n_ = (b - a).cross(c - a); q = h[0]; ar = n_.length_squared; w = [(c - b).cross(q - b).dot(n_) / ar, (a - c).cross(q - c).dot(n_) / ar, (b - a).cross(q - a).dot(n_) / ar]; u, v = [sum(w[k] * UV[h[2]][k][m] for k in range(3)) for m in (0, 1)]
                    for vn, im in E_.items(): hit[vn] += float(im[min(im.shape[0] - 1, max(0, int(v * im.shape[0]))), min(im.shape[1] - 1, max(0, int(u * im.shape[1])))] > .35)
            for vn in E_: g.setdefault("eye glow mm2 " + (vn or "Base"), {}).setdefault(l_, {})["%s eye, view %d" % (side, yaw)] = round(hit[vn] * st * st * 1e6)
result.update(g); result["tris"] = tris; kill(r); rows = []
for vn in ("", "Toxic", "Drowned"):
    row = []
    for l_ in range(3): r = zed(1, vn, cull=True, lod=l_); row += [shot(12, 0, H, .36, 1.0), shot(-20, 0, H, .36, 1.0, bright=.06)]; kill(r)
    rows.append(row)
grid(rows, "walker_lod_eyes.png"); rows = []
for l_ in range(3): r = zed(1, cull=True, lod=l_); rows.append([shot(*s) for s in ((-32, 5, FULL, 1.86, .62), (150, 5, FULL, 1.86, .62), (-40, 6, (-.12, -.2, 1.42), .46, 1), (45, 8, (.16, -.12, 1.42), .46, 1), (165, 10, (0, 0, 1.36), .6, 1), (0, 4, (0, -.1, .8), .7, 1))]); kill(r)
grid(rows, "walker_lod_shapes.png")
