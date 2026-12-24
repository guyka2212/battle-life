# md remake: quick pose sheets of the exported (or in-memory) Walker clips. args: <staging> <anims fbx> <out png> <clip> <frames a:b:step or list> <yaws> [tile h] [size] [engine]
import bpy, math, re, os, numpy as np
from mathutils import Vector
ST, AN, OUTP, CLIP, FRS, YWS = SCRIPT_ARGS[:6]; TH = int(SCRIPT_ARGS[6]) if len(SCRIPT_ARGS) > 6 else 300; SIZE = float(SCRIPT_ARGS[7]) if len(SCRIPT_ARGS) > 7 else 2.05; F = np.float32; sc = bpy.context.scene; result = {}
fr = list(range(*map(int, FRS.split(":")))) if ":" in FRS else [int(x) for x in FRS.split(",")]
bpy.ops.import_scene.fbx(filepath=AN); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects)]; A = {re.sub(r"\.\d+$", "", a.name.split("|")[-1]): a for a in bpy.data.actions}; act = A["A_Zombie_" + CLIP]; act.use_fake_user = True
bpy.ops.import_scene.fbx(filepath=ST + "/SK_Zombie_Walker.fbx", use_anim=False); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); me = [o for o in bpy.data.objects if o.type == 'MESH']
m = bpy.data.materials.new("z"); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(ST + "/Textures/T_Zombie_Walker_BaseColor.png"); m.node_tree.links.new(t.outputs[0], b.inputs[0]); m.node_tree.nodes.active = t
for o in me: o.data.materials.clear(); o.data.materials.append(m); o.hide_render = not o.name.endswith("LOD0")
fl = bpy.data.meshes.new("fl"); g = [(x * .5, y * .5, -.001) for y in range(-6, 7) for x in range(-6, 7)]; fl.from_pydata(g, [], [(i + j * 13, i + 1 + j * 13, i + 14 + j * 13, i + 13 + j * 13) for j in range(12) for i in range(12)]); fo = bpy.data.objects.new("fl", fl); sc.collection.objects.link(fo)
for k, c in enumerate(((.30, .32, .35, 1), (.38, .40, .43, 1))): q = bpy.data.materials.new("f"); q.diffuse_color = c; q.use_nodes = True; next(n for n in q.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs[0].default_value = c; fl.materials.append(q)
for i, p in enumerate(fl.polygons): p.material_index = (i % 12 + i // 12) % 2
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_shadows = True; sh.show_cavity = True; sc.display.render_aa = '8'; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 1.1
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = SIZE; w = bpy.data.worlds.new("w"); sc.world = w
rig.animation_data_create(); rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]; f0 = act.frame_range[0]; rows = []; CX = eval(SCRIPT_ARGS[8]) if len(SCRIPT_ARGS) > 8 else (0, -.05, .88)
sc.render.resolution_x = int(TH * (float(SCRIPT_ARGS[9]) if len(SCRIPT_ARGS) > 9 else .8)); sc.render.resolution_y = TH; cam.data.sensor_fit = 'VERTICAL'
for yw in map(float, YWS.split(",")):
    row = []; y, p = math.radians(yw), math.radians(5); T = Vector(CX); cam.location = T + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * 6; cam.rotation_euler = (T - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for f in fr: sc.frame_set(int(f0) + f); sc.render.filepath = OUTP + "_t.png"; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); a = np.empty(len(im.pixels), F); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4).copy(); a[:, -2:] = (0, 0, 0, 1); row.append(a); bpy.data.images.remove(im)
    rows.append(np.concatenate(row, 1))
G = np.concatenate(rows[::-1], 0); im = bpy.data.images.new("g", G.shape[1], G.shape[0]); im.pixels.foreach_set(G.ravel()); im.filepath_raw = OUTP; im.file_format = 'PNG'; im.save(); os.remove(OUTP + "_t.png"); result["size"] = G.shape[:2]
