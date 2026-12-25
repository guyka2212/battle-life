# md remake: how much of the picture each forearm covers in a clip (percent of all pixels, gun and hands in front count as cover). args: <any out png path> <arms folder> <anims fbx> <json> <gun> <clip> [frame step=6] [fov,fov=78,100]
AR0 = list(SCRIPT_ARGS); RL_LIB = 1; SCRIPT_ARGS = AR0[:6] + ["0", "1", "90", "1"]; exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/fp_reload_sheet.py", encoding="utf-8").read())
def flat(n, c):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*c, 1); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); m["culled"] = 1; return m
BK, RD_, GN_ = flat("a_k", (0, 0, 0)), flat("a_r", (1, 0, 0)), flat("a_g", (0, 1, 0)); sc.view_settings.view_transform = "Standard"
for o in bpy.data.objects:
    if o.type == 'MESH' and o is not A_.me:
        for s in o.material_slots: s.link = 'DATA'; s.material = BK
me = A_.me.data; gn = [g.name for g in A_.me.vertex_groups]; dom = [gn[max(v.groups, key=lambda g: g.weight).group] for v in me.vertices]; me.materials.clear(); [me.materials.append(m) for m in (BK, RD_, GN_)]
for p in me.polygons: b = [dom[v] for v in p.vertices]; p.material_index = 1 if b.count("RightLowerArm") * 2 > len(b) else 2 if b.count("LeftLowerArm") * 2 > len(b) else 0
result = {}
for fov in [float(v) for v in (AR0[7] if len(AR0) > 7 else "78,100").split(",")]:
    o = {}
    for f in range(0, J_["frames"] + 1, int(AR0[6]) if len(AR0) > 6 else 6):
        put(f); A_.hip(GUNN); cam.data.angle_y = math.radians(fov); a = render(180); bg_ = np.abs(a[..., 0] - a[..., 1]); o[f] = (round(float(((a[..., 0] > .5) & (a[..., 1] < .25)).mean()) * 100, 1), round(float(((a[..., 1] > .5) & (a[..., 0] < .25)).mean()) * 100, 1))
    result["fov %g: frame: right, left forearm %%" % fov] = o; result["fov %g: largest" % fov] = [max(v[i] for v in o.values()) for i in (0, 1)]
