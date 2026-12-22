# md remake: quick clay previews of the rifle parts. args: cache out.png parts|all|none views res
RD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"
src = open(RD + "soldier_clay.py").read().replace("soldier_parts.py", "rifle_parts.py").replace("mirr, flip = PARTS[n][6], PARTS[n][7]", "mirr = flip = 0")
i = src.index("COL = {"); j = src.index("mats = []"); src = src[:i] + "COL = {0: (.17, .18, .2), 1: (.06, .062, .068), 2: (.025, .025, .027), 3: (.75, .28, .03), 4: (.1, .8, 1), 5: (.5, .5, .5), 6: (1, 1, 1), 7: (1, 1, 1), 8: (1, 1, 1), 9: (1, 1, 1)}\n" + src[j:]
src = src.replace("if i == 6:", "if i == 4:").replace("(1, .6, .2, 1); b.inputs", "(.1, .8, 1, 1); b.inputs").replace("[.8, .5, .45, .4, .75, .08, .5, .8, .35, .7]", "[.38, .32, .75, .45, .5, .1, .5, .8, .35, .7]").replace("[0, .15, .3, .7, 0, .6, 0, 0, .8, 0]", "[.7, .9, 0, .3, 0, 0, 0, 0, 0, 0]")
i = src.index("VW = {"); j = src.index("ims = []"); C = "(0, -.16, 0)"
src = src[:i] + 'VW = {"L": (90, 0, %s, 6.6, .42), "R": (-90, 0, %s, 6.6, .42), "q": (52, 14, %s, 6.6, .55), "qb": (130, 14, %s, 6.6, .55), "rec": (62, 14, (0, -.03, .02), 2.2, .6), "recR": (-62, 14, (0, -.03, .02), 2.2, .6), "front": (40, 10, (0, -.55, .03), 1.9, .6), "stock": (110, 12, (0, .28, 0), 1.9, .6), "sight": (150, 22, (0, -.02, .12), 1.6, .6)}\n' % (C, C, C, C) + src[j:]
src = src.replace("(1.02 if dist > 4 else dist * .185)", "(.27 if asp < .5 else .37 if dist > 4 else dist * .085)").replace("(RESX if asp > 1.5 else int(H / asp)), H", "RESX, int(RESX * asp)").replace("A = np.concatenate(arrs, 1)", "A = np.concatenate([np.pad(a, ((0, 0), (0, RESX - a.shape[1]), (0, 0))) for a in arrs[::-1]], 0)")
exec(src)
