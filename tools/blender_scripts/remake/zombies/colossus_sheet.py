# md: contact sheets of clips (EEVEE). args: <blend> <out.jpg> <clip:frame,frame,..;clip:..> <"yaw,pitch,x,y,z,size"> [width] [wall face distance: draws a door wall]
import bpy, math, os, time, numpy as np
from mathutils import Matrix, Vector
R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; BL, OUT, WHAT, VW = SCRIPT_ARGS[:4]; WD_ = int(SCRIPT_ARGS[4]) if len(SCRIPT_ARGS) > 4 else 420; WALLY = float(SCRIPT_ARGS[5]) if len(SCRIPT_ARGS) > 5 else 0
bpy.ops.wm.open_mainfile(filepath=BL); sc = bpy.context.scene; bpy.data.objects["SK_Zombie_Colossus_Rig"].animation_data_clear()
for f_ in ("zsdf.py", "zbake.py", "monsters_lib.py", "colossus_parts.py", "colossus_rig.py", "colossus_motion.py", "colossus_clips.py", "colossus_stage.py"): exec(open(R_ + "zombies/" + f_, encoding="utf-8").read())
stage(); (door_wall(WALLY) if WALLY > 0 else arena_wall()) if WALLY else None; sc.render.resolution_x = WD_; sc.render.resolution_y = int(WD_ * .72); rows = []; T_ = OUT + "_t.png"; sc.render.image_settings.file_format = 'PNG'; 
def frames(n):                                                 # any clip: the fight set, or Idle / Worm_Strike of the first delivery
    if n in FIGHT: return build(n)[2]
    if n == "Idle": 
        nl = [loop_line(i, 0.) for i in range(5)]; o = []
        for k in range(round(IDLE_T * FPS) + 1): D = solve(idle(k / FPS)); [ride(i, nl[i], D) for i in range(5)]; o.append(D)
        return o
    out = []
    for k in range(round(STRIKE_T * FPS) + 1): D = solve(strike(k / FPS)); ls = strike_lines(k / FPS, D); [ride(i, ls[i], D) for i in range(5)]; out.append(D)
    return out
VIEWS = [list(map(float, v.split(","))) for v in VW.split("/")]
for job in WHAT.split(";"):
    n, fs = job.split(":"); DS = frames(n); row = []
    for f, V_ in [(int(f), v) for f in fs.split(",") for v in VIEWS]:
        y, p, cx, cy, cz, sz = V_; y, p = math.radians(y), math.radians(p); apply(trs(DS[f])); T = Vector((cx, cy, cz)); d = sz * 1.9; look(T + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * d, T, math.degrees(2 * math.atan(sz / .72 / 2 / d))); light(math.degrees(y)); sc.render.filepath = T_; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(T_, check_existing=False); a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); row.append(a.reshape(im.size[1], im.size[0], 4)); bpy.data.images.remove(im)
    for i in range(0, len(row), 5): rows.append(np.concatenate(row[i:i + 5], 1))
os.remove(T_); w = max(r.shape[1] for r in rows); A = np.concatenate([np.pad(r, ((4, 0), (0, w - r.shape[1]), (0, 0))) for r in rows][::-1], 0); A[..., 3] = 1; im = bpy.data.images.new("g", A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = OUT; im.file_format = 'JPEG'; im.save(); result = {"sheet": A.shape[:2]}
