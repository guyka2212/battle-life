# md remake buildings: where every new piece goes, on top of the game's own layout rules (EnvironmentDresser.ModularBuilding, copied by mt in check_overlaps.py). gp can copy these rules one to one.
#   layout(centre, size, door) -> [(piece without SM_Env_, unity position, yaw)], footprint (sx, h, sz)
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
import numpy as np, math
_g = {"__name__": "chk"}; exec(compile(open(D + "remake/check_overlaps.py", encoding="utf-8").read(), "chk", "exec"), _g); modular, split_wall, STOREY = _g["modular"], _g["split_wall"], _g["STOREY"]
def layout(center, size, door, props=True, ivy=True):
    P, _, (sx, h, sz) = modular(center, size, door); c = np.array(center, float); out = []; n = round(h / STOREY); V = lambda x, y, z: c + np.array((x, y, z), float)
    for name, pos, yaw in P:
        s = round(pos[1] / STOREY); k = name.replace("SM_Env_", "")
        if "Damaged" in k and s < n - 1: k = k.replace("WallDamaged", "WallWindow" if s == 0 else "Wall")          # broken walls only in the top storey
        out.append((k, pos, yaw))
    for i in range(int(sx / 2)):
        for j in range(int(sz / 2)): x, z = -sx / 2 + 1 + 2 * i, -sz / 2 + 1 + 2 * j; out += [("Building_FloorPlate_2x2", V(x, 0, z), 0), ("Roof_Deck_2x2", V(x, h, z), 0)]
    for yaw, nx, nz, L in ((0, 0, 1, sx), (180, 0, -1, sx), (90, 1, 0, sz), (270, -1, 0, sz)):
        x = -L / 2
        for w in split_wall(L): t = x + w / 2; x += w; out.append(("Roof_Edge_%dm" % w, V(nx * sx / 2 + (t if nz else 0), h, nz * sz / 2 + (t if nx else 0)), yaw))
    for yaw, a, b in ((0, 1, 1), (90, 1, -1), (180, -1, -1), (270, -1, 1)): out.append(("Roof_Corner", V(a * sx / 2, h, b * sz / 2), yaw))
    if props: out += [("Roof_AirUnit", V(sx / 2 - 2.6, h + .3, -sz / 2 + 2.2), 0), ("Roof_Hatch", V(-sx / 2 + 2.6, h + .3, sz / 2 - 3.0), 0), ("Roof_Antenna", V(-sx / 2 + 1.7, h + .3, -sz / 2 + 1.7), 0)]
    if ivy:                                                                                      # creepers only in front of closed walls, never over a window or door
        for yaw, a, b in ((0, 1, 0), (90, 0, 1), (180, 0, 1), (270, 1, 1)):
            lo = [p for k, p, y in out if k == "Wall_4m" and y == yaw and abs(p[1]) < .1]; hi = [p for k, p, y in out if k == "Wall_4m" and y == yaw and abs(p[1] - (n - 1) * STOREY) < .1]
            if a and lo: out.append(("Ivy_Climb_A", lo[-1], yaw))
            if b and hi: out.append(("Ivy_Hang", hi[0] + np.array((0, STOREY, 0)), yaw))
        w2 = [(p, y) for k, p, y in out if k == "Wall_2m" and abs(p[1]) < .1]; out += [("Ivy_Climb_B", p, y) for p, y in w2[:1]]
    return out, (sx, h, sz)
SAMPLE = ((0, 0, 0), (14, 7, 12), 0)
