# md: short preview of the Brood walking, 30 fps, 1280x720 frames. args: <blend> <out folder> <first> <last>
#   0-3.4 s comes at the camera | 3.4-6.2 side | 6.2-8.4 from behind, sac and legs. The soldier (1.8 m) stands there for size
import bpy, math, os, time, numpy as np
from mathutils import Matrix, Vector
R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; BL, OUT = SCRIPT_ARGS[:2]; F0, F1 = int(SCRIPT_ARGS[2]), int(SCRIPT_ARGS[3]); os.makedirs(OUT, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=BL); sc = bpy.context.scene; bpy.data.objects["SK_Zombie_Brood_Rig"].animation_data_clear()
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "brood_parts.py", "brood_rig.py", "brood_motion.py", "colossus_stage.py"): exec(open(R_ + "zombies/" + f_, encoding="utf-8").read())
stage(24); sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=R_ + "final/SK_Player_Soldier.fbx"); new = [o for o in bpy.data.objects if o not in before]; SOL = bpy.data.objects.new("sol", None); sc.collection.objects.link(SOL)
for o in new:
    if o.parent is None: o.parent = SOL
    if o.type == 'MESH' and ("LOD1" in o.name or "LOD2" in o.name): o.hide_render = True
for f in range(F0, F1 + 1):
    t = f / 30; y = -WALK_V * t; rig.location = (0, y, 0); apply(trs(solve(walk(t % WALK_T))))
    if t < 3.4: look((-3.6 + .2 * t, y - 7.2 + .25 * t, 1.6), (.15, y - .1, 1.22), 42); light(-25); SOL.location = (2.3, -4.6, 0); SOL.rotation_euler = (0, 0, math.radians(150))
    elif t < 6.2: look((-6.4, y + .1, 1.5), (0, y + .35, 1.25), 44); light(-70); SOL.location = (1.9, -8.2, 0); SOL.rotation_euler = (0, 0, math.radians(180))
    else: look((3.3, y + 5.0, 2.1), (0, y + .5, 1.2), 42); light(150); SOL.location = (-2.4, -14.6, 0); SOL.rotation_euler = (0, 0, math.radians(200))
    sc.render.filepath = OUT + "/f%04d.jpg" % f; bpy.ops.render.render(write_still=True)
result = dict(done=[F0, F1])
