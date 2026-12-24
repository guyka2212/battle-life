# md remake: quick workbench stills of the review .blend. args: <blend> <out png> <clip:f,f,f;clip:...> [views=front,side,34] [tile h]
import bpy, os, math, numpy as np
from mathutils import Matrix, Vector
BL, PNG, WHAT = SCRIPT_ARGS[:3]; VW = (SCRIPT_ARGS[3] if len(SCRIPT_ARGS) > 3 else "front,side,34").split(","); TH = int(SCRIPT_ARGS[4]) if len(SCRIPT_ARGS) > 4 else 420; F = np.float32
bpy.ops.wm.open_mainfile(filepath=BL); sc = bpy.context.scene; rig = bpy.data.objects["SK_Player_Soldier_Rig"]; vl = bpy.context.view_layer
for o in bpy.data.objects: o.hide_render = not (o.type == 'MESH' and ("LOD0" in o.name or "SM_Wpn" in o.name or o.name.startswith(("Pistol", "Smg"))))
g = bpy.data.objects["SM_Wpn_AssaultRifle"]; m = bpy.data.objects["Socket_Weapon_R_Rifle"]; g.parent = m; g.matrix_parent_inverse = Matrix.Identity(4); g.matrix_basis = Matrix.Identity(4); sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True; sh.show_shadows = False; sc.display.render_aa = '5'
for o in bpy.data.objects: o.color = (.22, .25, .3, 1) if "Wpn" in o.name or o.name.startswith(("Pistol", "Smg")) else (.62, .66, .6, 1)
for n, k in (("PistolR", "R_Pistol"), ("PistolL", "L_Pistol"), ("Smg", "R_Smg")):                        # dual pistols on their hold sockets, as in the game
    if n in bpy.data.objects: q = bpy.data.objects[n]; q.parent = bpy.data.objects["Socket_Weapon_" + k]; q.matrix_parent_inverse = Matrix.Identity(4); q.matrix_basis = Matrix.Identity(4)
def show(c):
    for o in bpy.data.objects:
        if o.type == 'MESH' and "GloveL_" in o.name: o.hide_render = "LOD0" not in o.name or ("Closed" in o.name) != ("Pistol" in c)
        elif o.type == 'MESH' and o.name.startswith("Smg"): o.hide_render = "_Smg" not in c
        elif o.type == 'MESH' and o.name.startswith("SM_Wpn"): o.hide_render = "_Rifle" not in c
        elif o.type == 'MESH' and o.name.startswith("Pistol"): o.hide_render = "Pistol" not in c
for z, c in ((0, (.32, .33, .35, 1)),): bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, -.001)); bpy.context.object.color = c
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; V = dict(front=(0, 4), side=(-90, 2), left=(90, 2), back=(180, 6), top=(0, 80)); V["34"] = (-38, 10); V["43"] = (40, 10); V["b34"] = (145, 12); rows = []; SEP = len(SCRIPT_ARGS) > 5
for part in WHAT.split(";"):
    c, fs = part.split(":"); show(c); rig.animation_data_create(); rig.animation_data.action = bpy.data.actions[c]
    try: rig.animation_data.action_slot = rig.animation_data.action.slots[0]
    except Exception: pass
    line = []
    for v in VW:
        row = []
        for f in fs.split(","):
            sc.frame_set(int(f)); y, p = map(math.radians, V[v]); t = Vector((0, 0, .95)); d = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))); cam.location = t + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = 2.15; sc.render.resolution_x = int(TH * .8); sc.render.resolution_y = TH; sc.render.filepath = PNG + "_t.png"; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); a = np.empty(im.size[0] * im.size[1] * 4, F); im.pixels.foreach_get(a); row.append(a.reshape(im.size[1], im.size[0], 4).copy()); bpy.data.images.remove(im)
        line.append(np.concatenate(row, 1))
    rows += line if SEP else [np.concatenate(line, 1)]
w = max(r.shape[1] for r in rows); A = np.concatenate([np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0))) for r in rows][::-1], 0); A[..., 3] = 1; im = bpy.data.images.new("g", A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = PNG; im.file_format = 'PNG'; im.save(); os.remove(PNG + "_t.png"); result = [A.shape[1], A.shape[0]]
