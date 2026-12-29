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
def style(center):
    """which of the 4 looks a building wears: 0 = M_Bld_Kit (07 orange), 1 = _B (12), 2 = _C (23), 3 = _D (31). Whole numbers from the centre in metres, no random draw"""
    x, z = int(round(center[0])) + 1000, int(round(center[2])) + 1000; return (x * 5 + z * 3 + x // 4 + z // 7) % 4
def tiles(nx, nz, used=(), big="Building_FloorPlate_4x4", small="Building_FloorPlate_2x2"):
    """covers nx x nz cells of 2 m with 4 m plates and fills the rest with 2 m plates -> [(piece, x, z)] from the -X / -Z corner"""
    used = set(used); out = []
    for i in range(nx):
        for j in range(nz):
            if (i, j) in used: continue
            q = {(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)}
            if i + 1 < nx and j + 1 < nz and not q & used: used |= q; out.append((big, 2 * i + 2, 2 * j + 2))
            else: used.add((i, j)); out.append((small, 2 * i + 1, 2 * j + 1))
    return out
ROOM = {"Room_Desk": (1.6, .75), "Room_Bunk": (2.0, .95), "Room_Shelf": (1.7, .50), "Room_Crates": (1.5, .80)}      # width along the wall, depth
def furnish(walls, sx, sz, n, st, seed):
    """ROOM PROPS, all relative to the building's centre. A prop stands in front of a closed wall and takes that wall's position and yaw (its mesh starts 0.25 m inside the wall's middle line).
      Kept free: 2 m behind every door (0.3 m wider on both sides), 1.1 m behind every window, the stair lane with 1.3 m before the foot and 1.8 m behind the top on every floor, and a corridor narrower than 2.5 m beside it.
      Which prop: the walls of a floor in their order; for each wall the prop used least on this floor that fits, ties in the order of the list turned by (seed + floor). At most one prop per 12 m2 of floor."""
    out = []; keep = {s: [] for s in range(n)}; side = lambda y: (-math.sin(math.radians(y)), -math.cos(math.radians(y))); al = lambda y: (math.cos(math.radians(y)), -math.sin(math.radians(y)))
    def rect(p, y, w, d0, d1): N, A = side(y), al(y); q = [(p[0] + A[0] * e + N[0] * d, p[2] + A[1] * e + N[1] * d) for e in (-w / 2, w / 2) for d in (d0, d1)]; return min(a for a, _ in q), min(b for _, b in q), max(a for a, _ in q), max(b for _, b in q)
    hit = lambda a, b, g=0.: a[0] < b[2] + g and b[0] < a[2] + g and a[1] < b[3] + g and b[1] < a[3] + g
    for k, p, y in walls:
        s = int(round(p[1] / STOREY))
        if "Door" in k: keep[s].append(rect(p, y, 2.1, 0, 2.2))
        elif "OpenBay" in k: keep[s].append(rect(p, y, 4., 0, 2.2))
        elif "Window" in k: keep[s].append(rect(p, y, 1.8 if "4m" in k else 1.2, 0, 1.3))
        elif "Damaged" in k: keep[s].append(rect(p, y, 2.4 if "4m" in k else 1.4, 0, 1.3))
    if st:
        yaw, (ox, oz), _ = st; A = al(yaw); ax = abs(A[0]) > .5; g = 1 if (A[0] if ax else A[1]) > 0 else -1; mid, lane, B = (ox, oz, sz) if ax else (oz, ox, sx); a, b = sorted((mid - g * 3.9, mid + g * 3.8)); lo, hi = lane - 1, lane + 1
        if lo + B / 2 < 2.5: lo = -B / 2
        if B / 2 - hi < 2.5: hi = B / 2
        [keep[s].append((a, lo, b, hi) if ax else (lo, a, hi, b)) for s in range(n)]
    for s in range(n):
        got = []; names = list(ROOM); names = names[(seed + s) % 4:] + names[:(seed + s) % 4]; used = {k: 0 for k in names}
        for k, p, y in walls:
            if int(round(p[1] / STOREY)) != s or k not in ("Wall_4m", "Wall_2m"): continue
            for nm in sorted(names, key=lambda k: used[k]):
                w, d = ROOM[nm]
                if k == "Wall_2m" and w > 1.75: continue
                q = rect(p, y, w, .1, .25 + d)
                if len(got) >= max(1, int(sx * sz / 12)) or any(hit(q, r_) for r_ in keep[s]) or any(hit(q, r_, 1.1) for r_ in got): continue
                got.append(q); out.append((nm, np.array(p, float), y)); used[nm] += 1; break
    return out
def crown(out, sx, sz, h, V):                                                                    # low edge walls and corners round a roof
    for yaw, nx, nz, L in ((0, 0, 1, sx), (180, 0, -1, sx), (90, 1, 0, sz), (270, -1, 0, sz)):
        x = -L / 2
        for w in split_wall(L): t = x + w / 2; x += w; out.append(("Roof_Edge_%dm" % w, V(nx * sx / 2 + (t if nz else 0), h, nz * sz / 2 + (t if nx else 0)), yaw))
    for yaw, a, b in ((0, 1, 1), (90, 1, -1), (180, -1, -1), (270, -1, 1)): out.append(("Roof_Corner", V(a * sx / 2, h, b * sz / 2), yaw))
def floors_up(out, sx, sz, n, st, V):                                                            # upper floors with the stair openings and flights
    yaw, (ox, oz), hole = st; nx, nz = int(sx / 2), int(sz / 2)
    for s in range(1, n):
        out += [(k, V(-sx / 2 + x, s * STOREY, -sz / 2 + z), 0) for k, x, z in tiles(nx, nz, hole, "Floor_Slab_4x4", "Floor_Slab_2x2")]
        out += [("Floor_StairOpening_2x4", V(ox, s * STOREY, oz), yaw), ("Stair_3m5", V(ox, (s - 1) * STOREY, oz), yaw)]
OUTPOST = {"TwoStory": dict(size=(8, 8), n=2, stair=(180, (0, -1), [(1, 1), (2, 1)]), hole=(-2, 2)), "Wide": dict(size=(12, 8), n=1, stair=None, hole=(0, -2))}
def outpost(kind):
    """the ready-made outposts, put together from the kit: same footprint, doors, windows, breaches and yaw as the shipped models -> [(piece, position, yaw)], (sx, h, sz)"""
    o = OUTPOST[kind]; (sx, sz), n = o["size"], o["n"]; V = lambda x, y, z: np.array((x, y, z), float); K = dict(W="WallWindow_4m", C="Wall_4m", D="WallDoor_4m", B="WallDamaged_4m", O="Wall_OpenBay_4m"); h = n * STOREY; w = []
    T = {"TwoStory": ((("WD", "CW", "WC", "WD"), ("BW", "CW", "WC", "CB"))), "Wide": ((("WOD", "WBC", "WC", "BD"),))}[kind]           # per floor: +Z and -Z walls from -X to +X, +X and -X walls from -Z to +Z
    for s, row in enumerate(T):
        for side, codes in enumerate(row):
            L = sx if side < 2 else sz
            for i, c in enumerate(codes): t = -L / 2 + 2 + 4 * i; w.append((K[c], V(t, s * STOREY, (sz / 2) * (1 - 2 * side)) if side < 2 else V((sx / 2) * (5 - 2 * side), s * STOREY, t), (0, 180, 90, 270)[side]))
        w += [("Wall_CornerPillar", V(a * sx / 2, s * STOREY, b * sz / 2), 0) for a in (-1, 1) for b in (-1, 1)]
    if kind == "Wide": w += [("Wall_CornerPillar", V(x, 0, z), 0) for x in (-2, 2) for z in (4, 0)]
    out = list(w); nx, nz = int(sx / 2), int(sz / 2); out += [(k, V(-sx / 2 + x, 0, -sz / 2 + z), 0) for k, x, z in tiles(nx, nz)]; hx, hz = o["hole"]
    out += [("Roof_DeckBroken_4x4" if (x - sx / 2, z - sz / 2) == (hx, hz) else k, V(-sx / 2 + x, h, -sz / 2 + z), 0) for k, x, z in tiles(nx, nz, (), "Roof_Deck_4x4", "Roof_Deck_2x2")]
    if o["stair"]: floors_up(out, sx, sz, n, o["stair"], V)
    crown(out, sx, sz, h, V); out.append(("Rubble_2m", V(hx, (n - 1) * STOREY, hz), 0)); out += furnish(w, sx, sz, n, o["stair"], 1 if n > 1 else 3)
    out += [("Roof_AirUnit", V(sx / 2 - 2.4, h + .3, -sz / 2 + 2.0), 0), ("Roof_Antenna", V(sx / 2 - 1.5, h + .3, sz / 2 - 1.5), 0)] if n > 1 else [("Roof_AirUnit", V(-sx / 2 + 2.4, h + .3, sz / 2 - 2.0), 0), ("Roof_Antenna", V(sx / 2 - 1.5, h + .3, -sz / 2 + 1.5), 0), ("Roof_Hatch", V(sx / 2 - 2.2, h + .3, sz / 2 - 2.2), 0)]
    return out, (sx, h, sz)
def layout(center, size, door, props=True, ivy=True, room=True):
    P, _, (sx, h, sz) = modular(center, size, door); c = np.array(center, float); out = []; n = round(h / STOREY); V = lambda x, y, z: c + np.array((x, y, z), float)
    for name, pos, yaw in P:
        s = round(pos[1] / STOREY); k = name.replace("SM_Env_", "")
        if "Damaged" in k and s < n - 1: k = k.replace("WallDamaged", "WallWindow" if s == 0 else "Wall")          # broken walls only in the top storey
        out.append((k, pos, yaw))
    walls = [(k, np.array(p, float) - c, y) for k, p, y in out]; nx, nz = int(sx / 2), int(sz / 2)
    out += [(k, V(-sx / 2 + x, 0, -sz / 2 + z), 0) for k, x, z in tiles(nx, nz)] + [(k, V(-sx / 2 + x, h, -sz / 2 + z), 0) for k, x, z in tiles(nx, nz, (), "Roof_Deck_4x4", "Roof_Deck_2x2")]
    st = stairs(sx, sz, n, door); look = style(center)
    if st: floors_up(out, sx, sz, n, st, V)
    crown(out, sx, sz, h, V)
    if room: out += [(k, c + p, y) for k, p, y in furnish(walls, sx, sz, n, st, look)]
    if props:                                                                                    # the same three places, mirrored by the look: 1 and 3 swap left and right, 2 and 3 front and back
        a, b = 1 - 2 * (look % 2), 1 - 2 * (look // 2); out += [("Roof_AirUnit", V(a * (sx / 2 - 2.6), h + .3, b * (-sz / 2 + 2.2)), 0 if a > 0 else 180), ("Roof_Antenna", V(a * (-sx / 2 + 1.7), h + .3, b * (-sz / 2 + 1.7)), 0)]
        if min(sx, sz) >= 8: out.append(("Roof_Hatch", V(a * (-sx / 2 + 2.6), h + .3, b * (sz / 2 - 3.0)), 0))
    if ivy:                                                                                      # creepers only in front of closed walls, never over a window or door
        for yaw, a, b in ((0, 1, 0), (90, 0, 1), (180, 0, 1), (270, 1, 1)):
            lo = [p for k, p, y in out if k == "Wall_4m" and y == yaw and abs(p[1]) < .1]; hi = [p for k, p, y in out if k == "Wall_4m" and y == yaw and abs(p[1] - (n - 1) * STOREY) < .1]
            if a and lo: out.append(("Ivy_Climb_A", lo[-1], yaw))
            if b and hi: out.append(("Ivy_Hang", hi[0] + np.array((0, STOREY, 0)), yaw))
        w2 = [(p, y) for k, p, y in out if k == "Wall_2m" and abs(p[1]) < .1]; out += [("Ivy_Climb_B", p, y) for p, y in w2[:1]]
    return out, (sx, h, sz)
SAMPLE = ((0, 0, 0), (14, 10, 12), 0)
