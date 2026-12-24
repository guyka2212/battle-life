# md remake: close-ups of the gloves on the guns, mounted as the game mounts them. args: <review .blend> <pistol fbx> <out folder> [WORKBENCH]
# rows: right hand on the rifle, left hand on the rifle, right pistol, left pistol; columns: front, below, outer side, inner side. Culls back faces like the game.
import bpy, math, os
from mathutils import Matrix, Vector
BL, PF, OD = SCRIPT_ARGS[:3]; bpy.ops.wm.open_mainfile(filepath=BL); sc = bpy.context.scene; vl = bpy.context.view_layer; rig = bpy.data.objects["SK_Player_Soldier_Rig"]; os.makedirs(OD, exist_ok=True); RXI = Matrix.Rotation(-math.pi / 2, 4, 'X')
def tree(o): return [o] + [c for k in o.children for c in tree(k)]
def mount(g, st): g.parent = bpy.data.objects[st]; g.matrix_parent_inverse = Matrix.Identity(4); g.matrix_basis = Matrix.Identity(4); return tree(g)
def imp(p): a = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p, use_anim=False); return next(o for o in bpy.data.objects if o not in a and o.type == 'MESH' and (o.parent is None or o.parent in a))
G = {"rifle": mount(bpy.data.objects["SM_Wpn_AssaultRifle"], "Socket_Weapon_R_Rifle"), "R": mount(imp(PF), "Socket_Weapon_R_Pistol"), "L": mount(imp(PF), "Socket_Weapon_L_Pistol")}; LOD = bpy.data.objects["SK_Player_Soldier_LOD0"]
for m in bpy.data.materials: m.use_backface_culling = True
w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.32, .36, .42, 1); bg.inputs[1].default_value = .9
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_start = .01; L = []
for e, sz in ((9, .3), (4, .5), (5, .3)): l = bpy.data.objects.new("l", bpy.data.lights.new("l", 'AREA')); l.data.energy = e; l.data.size = sz; sc.collection.objects.link(l); L.append(l)
eng = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]; sc.render.engine = 'BLENDER_WORKBENCH' if len(SCRIPT_ARGS) > 3 else next(e for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT') if e in eng or e == 'BLENDER_EEVEE'); sc.render.resolution_x = sc.render.resolution_y = 480; sc.render.image_settings.file_format = 'PNG'; sc.view_settings.view_transform = 'Standard'
def look(M, t, d, up, dist, o): d = (M @ Vector(d)).normalized(); u = M @ Vector(up); x = u.cross(d).normalized(); o.matrix_world = Matrix(((*x, 0), (*d.cross(x), 0), (*d, 0), (0, 0, 0, 1))).transposed(); o.matrix_world.translation = t + d * dist; m = Matrix((x, d.cross(x), d)).transposed().to_4x4(); m.translation = t + d * dist; o.matrix_world = m
def shoot(row, clip, g, grip, side, scale):
    a = bpy.data.actions["A_Soldier_" + clip]; rig.animation_data_create(); rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; sc.frame_set(0)
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = not (o is LOD or any(o in G[k] for k in g) or o.name.startswith("SK_Player_Soldier_GloveL_%s_LOD0" % ("Closed" if "Pistol" in clip else "Open")))
    vl.update(); T = G[g[-1]][0].matrix_world @ RXI; R = T.to_3x3().normalized(); t = T @ Vector(grip); cam.data.ortho_scale = scale; cam.data.clip_end = .85
    for i, (d, up) in enumerate((((.25 * side, -1, .15), (0, 0, 1)), ((.15 * side, -.25, -1), (0, -1, 0)), ((side, 0, .05), (0, 0, 1)), ((-side, -.1, .05), (0, 0, 1)))):
        look(R, t, d, up, .42, cam); V = cam.matrix_world.to_3x3()
        for l, q in zip(L, ((-.5, .6, .8), (.8, .1, .6), (.1, .8, -.5))): look(V, t, q, (0, 1, .01), .7, l)
        sc.render.filepath = OD + "/%s_%d.png" % (row, i); bpy.ops.render.render(write_still=True)
shoot("a", "RifleIdle", ("rifle",), (0, -.02, -.04), -1, .27); shoot("b", "RifleIdle", ("rifle",), (0, -.33, .0), 1, .27); shoot("c", "PistolIdle", ("R",), (0, -.03, -.02), -1, .27); shoot("d", "PistolIdle", ("L", "L"), (0, -.03, -.02), 1, .27)
result = sorted(os.listdir(OD))
