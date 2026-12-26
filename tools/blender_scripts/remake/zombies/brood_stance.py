# md: pose script for monster_sheet.py: the Brood in its standing stance (BASE in brood_motion.py) instead of the bind pose
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "brood_parts.py", "brood_rig.py", "brood_motion.py"): exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/" + f_, encoding="utf-8").read())
apply(trs(solve(dict(jaw=(8, 0, 0), spine=(3, 0, 0), chest=(2, 0, 0), neck=(-3, 0, 0), fingR=[(6, 8)] * 4, fingL=[(4 + 5 * (i % 2), 9) for i in range(5)])))); bpy.context.view_layer.update()
