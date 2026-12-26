# md: props for the Brood size picture (pose script of monster_sheet.py): the 1.8 m soldier and a wall with the game's 1.5 x 2.4 m door
exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/brood_stance.py", encoding="utf-8").read())
before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/final/SK_Player_Soldier.fbx"); e_ = bpy.data.objects.new("sol", None); sc.collection.objects.link(e_)
for o in [o for o in bpy.data.objects if o not in before and o is not e_]:
    if o.parent is None: o.parent = e_
    if o.type == 'MESH' and ("LOD1" in o.name or "LOD2" in o.name): o.hide_render = True
e_.location = (-2.35, -.35, 0)
wm = bpy.data.materials.new("wall"); wm.use_nodes = True; next(n for n in wm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs["Base Color"].default_value = (.30, .31, .32, 1)
for x0, x1, z0, z1 in ((1.9, 2.5, 0, 3.0), (4.0, 4.6, 0, 3.0), (2.5, 4.0, 2.4, 3.0)):
    me = bpy.data.meshes.new("wall"); me.from_pydata([(x, y, z) for z in (z0, z1) for x, y in ((x0, .2), (x1, .2), (x1, .6), (x0, .6))], [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); me.materials.append(wm); sc.collection.objects.link(bpy.data.objects.new("wall", me))
