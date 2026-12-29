# md: pictures of Brood clips. args: <blend> <out jpg> <"Clip:frame,frame,...:yaw:pitch|..." one row each> [tile height] [samples] [LOD 0-2] [size in metres]
import bpy, math, os, numpy as np
from mathutils import Matrix, Vector
R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"
bpy.ops.wm.open_mainfile(filepath=SCRIPT_ARGS[0]); bpy.data.objects["SK_Zombie_Brood_Rig"].animation_data_clear(); sc = bpy.context.scene
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "brood_parts.py", "brood_rig.py", "brood_motion.py", "brood_clips.py", "colossus_stage.py"): exec(open(R_ + f_, encoding="utf-8").read())
BL, OUT, SP = SCRIPT_ARGS[:3]; HT_ = int(SCRIPT_ARGS[3]) if len(SCRIPT_ARGS) > 3 else 300; SM = int(SCRIPT_ARGS[4]) if len(SCRIPT_ARGS) > 4 else 6; LOD = int(SCRIPT_ARGS[5]) if len(SCRIPT_ARGS) > 5 else 0; SZ = float(SCRIPT_ARGS[6]) if len(SCRIPT_ARGS) > 6 else 3.9          # after the exec: the parts file uses short names too
stage(SM); sc.render.image_settings.file_format = 'PNG'; sc.render.resolution_x, sc.render.resolution_y = int(HT_ * 1.15), HT_; rows = []; BU = {}
for o in bpy.data.objects:
    if "_LOD" in o.name and o.type == 'MESH': o.hide_render = not o.name.endswith("LOD%d" % LOD); o.hide_set(o.hide_render)
for r in SP.split("|"):
    n, fr_s, yw, pt = r.split(":"); BU[n] = BU.get(n) or build(n)[2]; row = []; y, p = math.radians(float(yw)), math.radians(float(pt)); d = SZ * 2.4
    for f in map(int, fr_s.split(",")):
        apply(trs(BU[n][min(f, len(BU[n]) - 1)])); T = Vector((0, -.1 if abs(math.sin(y)) < .5 else .2, 1.45)); look(T + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * d, T, math.degrees(2 * math.atan(SZ * 1.15 / 2 / d))); light(math.degrees(y)); t_ = OUT + "_t.png"; sc.render.filepath = t_; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(t_, check_existing=False); a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); row.append(a.reshape(im.size[1], im.size[0], 4)); bpy.data.images.remove(im)
    rows.append(np.concatenate(row, 1))
os.remove(OUT + "_t.png"); w = max(r.shape[1] for r in rows); A = np.concatenate([np.pad(r, ((4, 0), (0, w - r.shape[1]), (0, 0))) for r in rows][::-1], 0); A[..., 3] = 1; im = bpy.data.images.new("g", A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = OUT; im.file_format = 'JPEG'; im.save(); result = [A.shape[1], A.shape[0]]
