# md remake buildings: box colliders of the new pieces in Unity model space, same form as EnvColliders.json. Needs only math and json. exec'd by build_buildings.py; COLLIDERS = {piece: [boxes]}
# Walls, windows, doors and pillar keep the shipped colliders.
import math, json
RUN0, RUN1, RISE = -2.6, 2.0, 3.5
def bx(x0, x1, y0, y1, z0, z1): return dict(center=[round(-(x0 + x1) / 2, 3), round((z0 + z1) / 2, 3), round(-(y0 + y1) / 2, 3)], size=[round(x1 - x0, 3), round(z1 - z0, 3), round(y1 - y0, 3)])      # from Blender ranges
def stair_boxes():
    """one smooth ramp along the step noses, two sloped side rails and an upright box at each foot post, climbing towards Unity +X. Nothing reaches past the visible rail end, x = -2.62"""
    a = math.atan2(RISE, RUN1 - RUN0); q = [0., 0., round(math.sin(a / 2), 6), round(math.cos(a / 2), 6)]; L = math.hypot(RISE, RUN1 - RUN0); out = []
    for z0, z1, w, th in ((0, 0, 1.72, .24), (.89, .06, .06, .97), (-.89, .06, .06, .97)):
        off = -th / 2 if w > 1 else z1 + th / 2 - .1; c = .68 if w < 1 else 0; out.append(dict(center=[round((RUN0 + RUN1) / 2 - math.sin(a) * off + math.cos(a) * c / 2, 4), round(.05 + RISE / 2 + math.cos(a) * off + math.sin(a) * c / 2, 4), z0], size=[round(L - c, 4), th, w], rotation=q))
        if c: out.append(dict(center=[RUN0 + .23, .53, z0], size=[.50, 1.06, w]))
    return out
def ramp_z(z0, y0, z1, y1, w, th):                                                               # box whose top runs from (z0, y0) to (z1, y1) in Unity
    a = math.atan2(y1 - y0, z1 - z0); L = math.hypot(z1 - z0, y1 - y0); return dict(center=[0, round((y0 + y1) / 2 - math.cos(a) * th / 2, 4), round((z0 + z1) / 2 + math.sin(a) * th / 2, 4)], size=[w, th, round(L, 4)], rotation=[round(-math.sin(a / 2), 6), 0., 0., round(math.cos(a / 2), 6)])
br = lambda L, w: [bx(-L / 2, L / 2, -.2, .2, 0, .92), bx(-L / 2, -w, -.2, .2, .92, 2.75), bx(w, L / 2, -.2, .2, .92, 2.75), bx(-L / 2, L / 2, -.2, .2, 2.75, 3.5)]
def plate(a, z0, z1): return [bx(-a, a, -a, a, z0, z1)]
PT, PRAMP = 4.3, 9.28                                                                            # platform top and length of its ramp on the ground
COLLIDERS = {"WallDamaged_4m": br(4, 1.05), "WallDamaged_2m": br(2, .55), "Wall_OpenBay_4m": [bx(-2, 2, -.2, .2, 2.68, 3.5)], "Building_FloorPlate_2x2": plate(1, -.12, .05), "Building_FloorPlate_4x4": plate(2, -.12, .05), "Floor_Slab_2x2": plate(1, -.18, .05), "Floor_Slab_4x4": plate(2, -.18, .05),
     "Floor_StairOpening_2x4": [bx(-2, 2, s * .969 - .031, s * .969 + .031, .05, 1.08) for s in (-1, 1)], "Stair_3m5": stair_boxes(), "Roof_Deck_2x2": plate(1, 0, .30), "Roof_Deck_4x4": plate(2, 0, .30),
     "Roof_DeckBroken_4x4": [bx(-2, 2, -2, -1.15, 0, .30), bx(-2, 2, 1.15, 2, 0, .30), bx(-2, -1.15, -1.15, 1.15, 0, .30), bx(1.15, 2, -1.15, 1.15, 0, .30)], "Rubble_2m": [],
     "Roof_Edge_2m": [bx(-1, 1, -.44, .155, 0, .60)], "Roof_Edge_4m": [bx(-2, 2, -.44, .155, 0, .60)], "Roof_Corner": [bx(-.5, .2, -.5, .2, -.17, .65)], "Roof_AirUnit": [bx(-.8, 1.1, -.48, .45, 0, .88)], "Roof_Hatch": [bx(-.55, .55, -.55, .55, 0, .27)], "Roof_Antenna": [bx(-.24, .24, -.24, .24, 0, .16), bx(-.04, .04, -.04, .04, .16, 2.9)], "Ivy_Climb_A": [], "Ivy_Climb_B": [], "Ivy_Hang": [],
     "Room_Desk": [bx(-.8, .8, .25, .98, .04, .80), bx(-.52, .22, .42, .56, .80, 1.30)], "Room_Bunk": [bx(-1.0, 1.0, .25, 1.18, .04, .64), bx(-1.0, 1.0, .25, 1.18, 1.25, 1.75)], "Room_Shelf": [bx(-.85, .85, .25, .72, .04, 1.98)], "Room_Crates": [bx(-.75, .75, .25, 1.02, .04, .76), bx(-.50, .20, .30, .98, .76, 1.36)],
     "Platform_Ramp": [bx(-5, 5, -4, 4, 3.7, PT), bx(-5, -4, -.5, .5, 0, 3.7), bx(4, 5, -.5, .5, 0, 3.7), ramp_z(-4 - PRAMP, 0, -4, PT, 4, .4), bx(-1.95, -1.75, 8.3, 8.5, 0, 1.8), bx(1.75, 1.95, 8.3, 8.5, 0, 1.8)]}
