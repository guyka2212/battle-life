# md remake: quick clay previews of the SMG parts. args: cache out.png parts|all|none views res
RD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"
src = open(RD + "rifle_clay.py").read(); assert '"rifle_parts.py").replace' in src; src = src.replace('"rifle_parts.py").replace', '"smg_parts.py").replace'); i = src.index("src = src[:i] + 'VW"); j = src.index("src = src.replace(\"(1.02")
C = "(0, -.06, -.03)"; VW = 'VW = {"L": (90, 0, %s, 3.6, .55), "R": (-90, 0, %s, 3.6, .55), "q": (52, 14, %s, 3.6, .6), "qR": (-52, 14, %s, 3.6, .6), "qb": (130, 16, %s, 3.6, .6), "rec": (62, 16, (0, -.05, .02), 1.8, .62), "front": (45, 14, (0, -.26, .02), 1.6, .6), "top": (120, 40, (0, -.10, .05), 2.0, .5), "stock": (112, 12, (0, .15, .03), 1.5, .6), "sight": (150, 18, (0, -.04, .09), 1.4, .7), "mag": (70, 5, (0, .03, -.12), 1.6, .7), "under": (60, -35, %s, 3.6, .55)}\n' % ((C,) * 6)
src = src[:i] + "src = src[:i] + %r + src[j:]\n" % VW + src[j:]; exec(src)
