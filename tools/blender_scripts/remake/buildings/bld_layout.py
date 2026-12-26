# md remake buildings: where every new piece goes, on top of the game's own layout rules (EnvironmentDresser.ModularBuilding, copied by mt in check_overlaps.py). gp can copy these rules one to one.
#   layout(centre, size, door) -> [(piece without SM_Env_, unity position, yaw)], footprint (sx, h, sz)
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
import numpy as np, math
_g = {"__name__": "chk"}; exec(compile(open(D + "remake/check_overlaps.py", encoding="utf-8").read(), "chk", "exec"), _g); modular, split_wall, STOREY = _g["modular"], _g["split_wall"], _g["STOREY"]
def stairs(sx, sz, n, door):
    """PLACEMENT RULE of the upper floors. Pure arithmetic: no random draw, so every wall stays where the seed puts it today.
    Unity axes, cells of 2 m counted from the building's -X / -Z corner. Returns None (stay hollow) or (yaw, middle of the opening relative to the centre, the 2 open cells).
      1. Upper floors only if the building has 2 or 3 storeys, is at least 8 m long and at least 6 m wide.
      2. The stair runs along the longer side (equal: along X).
      3. Lane = the second 2 m cell from the -Z wall (stair along X) or from the -X wall (stair along Z); from the opposite wall if the door is in that wall. A free corridor of 2 m stays between stair and wall.
      4. Direction: climbs towards + of its axis; if the door is in the wall at the - end, towards -. So nobody runs into the stair foot when entering.
      5. Along the lane, cells k and k + 1 are open, k = (cells - 1) / 2 rounded down, counted from the foot end (at least 1.3 m free in front of the stair foot, 1.8 m behind its top).
      6. All storeys use the same cells and the same direction: the flights lie above each other. Flight s stands on floor s, the opening piece lies on floor s + 1, both with this yaw."""
    if n < 2 or max(sx, sz) < 8 or min(sx, sz) < 6: return None
    ax = sx >= sz; L, B = (sx, sz) if ax else (sz, sx); nl, nb = int(L / 2), int(B / 2); near, foot = (1, 3) if ax else (3, 1); lane = nb - 2 if door == near else 1; up = -1 if door == foot else 1
    k = (nl - 1) // 2; cells = [k, k + 1] if up > 0 else [nl - 1 - k, nl - 2 - k]; mid = -L / 2 + 2 * (min(cells) + 1); side = -B / 2 + 2 * lane + 1
    yaw = (0 if up > 0 else 180) if ax else (270 if up > 0 else 90); return yaw, ((mid, side) if ax else (side, mid)), [(c, lane) if ax else (lane, c) for c in cells]
def layout(center, size, door, props=True, ivy=True):
    P, _, (sx, h, sz) = modular(center, size, door); c = np.array(center, float); out = []; n = round(h / STOREY); V = lambda x, y, z: c + np.array((x, y, z), float)
    for name, pos, yaw in P:
        s = round(pos[1] / STOREY); k = name.replace("SM_Env_", "")
        if "Damaged" in k and s < n - 1: k = k.replace("WallDamaged", "WallWindow" if s == 0 else "Wall")          # broken walls only in the top storey
        out.append((k, pos, yaw))
    for i in range(int(sx / 2)):
        for j in range(int(sz / 2)): x, z = -sx / 2 + 1 + 2 * i, -sz / 2 + 1 + 2 * j; out += [("Building_FloorPlate_2x2", V(x, 0, z), 0), ("Roof_Deck_2x2", V(x, h, z), 0)]
    st = stairs(sx, sz, n, door)
    if st:
        yaw, (ox, oz), hole = st; nx, nz = int(sx / 2), int(sz / 2)
        for s in range(1, n):
            used = set(hole)
            for i in range(nx):
                for j in range(nz):
                    if (i, j) in used: continue
                    q = {(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)}
                    if i + 1 < nx and j + 1 < nz and not q & used: used |= q; out.append(("Floor_Slab_4x4", V(-sx / 2 + 2 * i + 2, s * STOREY, -sz / 2 + 2 * j + 2), 0))
                    else: used.add((i, j)); out.append(("Floor_Slab_2x2", V(-sx / 2 + 2 * i + 1, s * STOREY, -sz / 2 + 2 * j + 1), 0))
            out += [("Floor_StairOpening_2x4", V(ox, s * STOREY, oz), yaw), ("Stair_3m5", V(ox, (s - 1) * STOREY, oz), yaw)]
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
SAMPLE = ((0, 0, 0), (14, 10, 12), 0)
