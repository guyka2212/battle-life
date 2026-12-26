# md remake buildings: mt's check_overlaps.py rules on the full new layout (with floor plates, roof set, props and ivy), which its own --site mode does not know yet.
#   blender -b --factory-startup -P bld_check.py -- <kit folder> <lod> [zA,zB,zC,zD,sample]     exit 0 pass, 1 overlap
import sys
a = sys.argv[sys.argv.index("--") + 1:]; D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"
exec(compile(open(D + "buildings/bld_layout.py", encoding="utf-8").read(), "lay", "exec")); C = _g; C["SHIPPED"] = D + "../../Assets/_BattleLife/Art/Models/Environment"; ok = True; _eyes = C["eyes"]
def eyes(lo, hi, inside=True):                                                                    # also stand on every upper floor, and along the stair
    E = _eyes(lo, hi, inside); n = round((hi[2] - .3) / C["STOREY"]); c = (lo + hi) / 2; h = (hi - lo) / 2; E["inside"] = np.array([(c[0] + x * h[0], c[1] + y * h[1], 1.7 + z * C["STOREY"]) for x in (-.8, -.4, 0, .4, .8) for y in (-.8, -.4, 0, .4, .8) for z in range(n)]); return E
C["eyes"] = eyes
for n in (a[2].split(",") if len(a) > 2 else ["sample"]):
    c, s, d = SAMPLE if n == "sample" else C["ZB"][n]; it, (sx, h, sz) = layout(c, s, d); S = C["Soup"]()
    for k, p, y in it: C["put"](S, "SM_Env_" + k, p, y, a[0], int(a[1]))
    for g in ([] if n == "sample" else C["tiles_zombies"]((c[0] - sx / 2, c[2] - sz / 2), (c[0] + sx / 2, c[2] + sz / 2))):
        if "FloorPlate" not in g[0]: C["put"](S, g[0], g[1], g[2], a[0], 0)                          # the 4 m floor tiles are replaced by the building's own plates
    S.box("GroundQuad", (c[0], -.53, c[2]), (60, 1, 60), 0, "DirtGravel"); S.done(); F = C["analyse"](S, ((-c[0] - sx / 2, -c[2] - sz / 2, 0), (-c[0] + sx / 2, -c[2] + sz / 2, h + .3))); ok &= C["report"]("## %s LOD%s (%d triangles)" % (n, a[1], sum(len(t) for t in S.T) if isinstance(S.T, list) else len(S.T)), F, None)
sys.exit(0 if ok else 1)
