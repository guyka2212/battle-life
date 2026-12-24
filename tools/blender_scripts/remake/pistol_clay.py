# md remake: quick clay previews of the pistol parts. args: cache out.png parts|all|none views res
RD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"
src = open(RD + "rifle_clay.py").read(); src = src.replace('"rifle_parts.py").replace', '"pistol_parts.py").replace'); i = src.index("src = src[:i] + 'VW"); j = src.index("src = src.replace(\"(1.02")
C = "(0, -.06, -.028)"; VW = 'VW = {"L": (90, 0, %s, 1.3, .8), "R": (-90, 0, %s, 1.3, .8), "q": (55, 16, %s, 1.35, .8), "qb": (140, 18, %s, 1.35, .8), "fp": (184, 24, (0, 0, -.01), .9, .8), "top": (100, 62, (0, -.05, .03), 1.1, .5), "under": (60, -35, %s, 1.3, .8), "mag": (70, 10, (0, .03, -.07), .9, .9)}\n' % ((C,) * 5)
src = src[:i] + "src = src[:i] + %r + src[j:]\n" % VW + src[j:]; exec(src)
