# md: where can a big monster walk in the Zombies arena? Rebuilds GrayboxArena's buildings, outposts, platform, ramp and seeded cover (same .NET random stream,
# seed 7) as a top-down map and reports, per body radius, how much of the open ground is reachable. Scattered props (cars, trees, rocks) are not included.
#   run with any python that has numpy and PIL. args: <out png>
import numpy as np, sys, math
from collections import deque
class NetRandom:                                              # System.Random(seed), the seeded .NET algorithm
    def __init__(s, seed):
        a = [0] * 56; mj = 161803398 - abs(seed); a[55] = mj; mk = 1
        for i in range(1, 55):
            ii = 21 * i % 55; a[ii] = mk; mk = mj - mk; mk += 2147483647 if mk < 0 else 0; mj = a[ii]
        for _ in range(4):
            for i in range(1, 56):
                n = i + 30; n -= 55 if n >= 55 else 0; a[i] = (a[i] - a[1 + n] + 2**31) % 2**32 - 2**31; a[i] += 2147483647 if a[i] < 0 else 0
        s.a, s.i, s.j = a, 0, 21
    def d(s):
        s.i = s.i + 1 if s.i < 55 else 1; s.j = s.j + 1 if s.j < 55 else 1; r = s.a[s.i] - s.a[s.j]; r -= 1 if r == 2147483647 else 0; r += 2147483647 if r < 0 else 0; s.a[s.i] = r; return r / 2147483647
snap = lambda v: max(4, math.floor(v / 2 + 1e-4) * 2)
B = [(x, z, snap(a), snap(b)) for x, z, a, b in ((-20, 15, 14, 12), (20, 18, 12, 14), (18, -20, 16, 10), (-22, -18, 10, 10))] + [(-35, -2, 8.4, 8.4), (34.5, 0, 8.4, 12.4)]
r = NetRandom(7); C = []
for i in range(26):
    x, z = [(r.d() * 2 - 1) * 37 for _ in range(2)]
    if math.hypot(x, z) < 8 or any(abs(x - b[0]) < b[2] / 2 + 1.5 and abs(z - b[1]) < b[3] / 2 + 1.5 for b in B): continue
    C.append((x, z, r.d() * 180, (4, .6) if i % 3 == 0 else (1.9, 1.5)))
S = .1; N = 900; g = (np.arange(N) + .5) * S - 45; X, Z = np.meshgrid(g, g)
def dist(cx, cz, w, h, yaw=0):
    a = math.radians(yaw); x, z = X - cx, Z - cz; u, v = x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a); du, dv = np.abs(u) - w / 2, np.abs(v) - h / 2
    return np.hypot(np.maximum(du, 0), np.maximum(dv, 0)) + np.minimum(np.maximum(du, dv), 0)
wall = 44.5 - np.maximum(np.abs(X), np.abs(Z)); solid = np.minimum.reduce([wall] + [dist(*b) for b in B]); cover = np.minimum.reduce([dist(x, z, *s, yaw) for x, z, yaw, s in C]); ramp = dist(0, 13.6, 4, 8.6)
legs = np.minimum(dist(-4.5, 22, 1, 1), dist(4.5, 22, 1, 1)); deck = dist(0, 22, 10, 8)
def reach(R, tall, over):                                     # tall: does not fit under the 3.7 m platform; over: steps over low cover
    d = np.minimum.reduce([solid, ramp, legs] + ([deck] if tall else []) + ([] if over else [cover])); ok = d > R; seen = np.zeros_like(ok); st = (N // 2 - 60, N // 2); q = deque([st]); seen[st] = ok[st]
    while q:
        a, b = q.popleft()
        for i, j in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
            if 0 <= i < N and 0 <= j < N and ok[i, j] and not seen[i, j]: seen[i, j] = True; q.append((i, j))
    # ground the monster can cover = every point within R of a place its centre can stand
    return seen
open_ = np.minimum(solid, cover) > .4; res = {}; im = []
from PIL import Image, ImageDraw
for name, R, tall, over in (("Brood r1.0", 1.0, False, False), ("Brood r1.3", 1.3, False, False), ("Brood r1.5", 1.5, False, False), ("Colossus r1.5, steps over cover", 1.5, True, True), ("Colossus r2.2, steps over cover", 2.2, True, True), ("Colossus r2.2, walks round cover", 2.2, True, False), ("Colossus r3.0, steps over cover", 3.0, True, True)):
    s = reach(R, tall, over); sp = [bool(s[int((z + 45) / S), int((x + 45) / S)]) for x, z in ((-40, -40), (40, -40), (-40, 40), (40, 40), (0, 40))]
    print("%-36s centre can stand on %4.1f%% of the open ground; spawn points reached %s" % (name, 100 * (s & open_).sum() / open_.sum(), sp))
    if name in ("Brood r1.3", "Colossus r2.2, steps over cover"):
        a = np.full((N, N, 3), 60, np.uint8); a[open_] = (150, 60, 50); a[s] = (70, 140, 80); a[solid <= 0] = (30, 30, 35); a[cover <= 0] = (210, 140, 50); a[ramp <= 0] = (120, 120, 170); a[(deck <= 0) & ~s] = (90, 90, 130); a[legs <= 0] = 0; p = Image.fromarray(a[::-1]); ImageDraw.Draw(p).text((8, 6), name + "   green: its centre can stand here   red: too tight   orange: cover   blue: platform and ramp", fill=(255, 255, 255)); im.append(p)
W = Image.new("RGB", (N * 2 + 8, N)); [W.paste(p, (i * (N + 8), 0)) for i, p in enumerate(im)]; W.save(sys.argv[1], quality=88)
print("cover pieces", len(C))
