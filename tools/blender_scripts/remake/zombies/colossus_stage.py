# md: light, floor, camera and helpers shared by the clip sheets and the fight video
def mat(n, c, r=.8): m = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; return m
def box(n, lo, hi, m): v = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]; me = bpy.data.meshes.new(n); me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); return o
def door_wall(d): C_ = mat("wall", (.20, .20, .19), .9); return [box("w1", (-5, -d - .4, 0), (-.75, -d, 3.5), C_), box("w2", (.75, -d - .4, 0), (5, -d, 3.5), C_), box("w3", (-.75, -d - .4, 2.4), (.75, -d, 3.5), C_)]
def look(p, t, fov): cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(fov)
def light(yaw):
    for o, r in LS: o.rotation_euler = (math.radians(r[0]), 0, math.radians(yaw + r[2]))
def stage(samples=16):
    global cam, LS
    me = bpy.data.meshes.new("floor"); N = 40; me.from_pydata([(x * 2., y * 2., 0) for x in range(-N, N + 1) for y in range(-N, N + 1)], [], [(i * (2 * N + 1) + j, (i + 1) * (2 * N + 1) + j, (i + 1) * (2 * N + 1) + j + 1, i * (2 * N + 1) + j + 1) for i in range(2 * N) for j in range(2 * N)]); me.materials.append(mat("ga", (.080, .083, .086), .9)); me.materials.append(mat("gb", (.105, .108, .11), .9)); me.polygons.foreach_set("material_index", [(i + j) % 2 for i in range(2 * N) for j in range(2 * N)]); o = bpy.data.objects.new("floor", me); sc.collection.objects.link(o)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.20, .25, .32, 1); bg.inputs[1].default_value = .75; LS = []
    for e, r, a, c in ((4.6, (50, 0, -40), 4, (1, .90, .78)), (4.0, (62, 0, 150), 10, (.55, .74, 1)), (.8, (70, 0, 60), 30, (1, 1, 1))): l = bpy.data.lights.new("l", 'SUN'); l.energy = e; l.angle = math.radians(a); l.color = c; q = bpy.data.objects.new("l", l); sc.collection.objects.link(q); LS.append((q, r))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .03
    for e in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        try: sc.render.engine = e; break
        except TypeError: pass
    sc.eevee.taa_render_samples = samples; sc.eevee.use_raytracing = False; sc.view_settings.view_transform = 'AgX'; return o
def arena_wall(y=8.): C_ = mat("wall", (.20, .20, .19), .9); return [box("wA", (-14, y, 0), (14, y + 1, 8), C_)]
