# md: checks of the boss fight clips on the real skinned mesh. args: <blend> <clip,clip,...>
import bpy, math, os, time, numpy as np
from mathutils import Matrix, Vector
R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; BL = SCRIPT_ARGS[0]; bpy.ops.wm.open_mainfile(filepath=BL)
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "colossus_parts.py", "colossus_rig.py", "colossus_motion.py", "colossus_clips.py", "colossus_checklib.py"): exec(open(R_ + "zombies/" + f_, encoding="utf-8").read())
result = {n: check(n, *build(n)) for n in (SCRIPT_ARGS[1].split(",") if SCRIPT_ARGS[1] != "all" else FIGHT)}
