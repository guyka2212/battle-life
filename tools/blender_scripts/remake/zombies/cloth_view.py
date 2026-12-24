D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/zombies/"
_a = SCRIPT_ARGS; CC, GN = _a[1], _a[4].split(","); src = open(D + "clay.py", encoding="utf-8").read(); i = src.index("hc = tuple(HO"); SCRIPT_ARGS = [_a[0], _a[1], _a[2], _a[3], "1.5"]
a_, b_ = src[:i], src[i:]; exec(a_.replace("for n in PL.split(\",\"):", "for n in [x for x in PL.split(',') if x]:"))
for n in [x for x in GN if x]:
    d = np.load(CC + "/cloth_%s.npz" % n); me = bpy.data.meshes.new(n); me.from_pydata(d["v"].tolist(), [], d["t"].tolist()); me.update(); me.shade_smooth(); ca = me.color_attributes.new("c", 'FLOAT_COLOR', 'POINT'); c = np.ones((len(d["v"]), 4), F); c[:, :3] = COL[{"pants": PANTS, "jacket": JACKET, "tee": TEE}[n]]; ca.data.foreach_set("color", c.ravel()); me.materials.append(m); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); s_ = o.modifiers.new("s", 'SOLIDIFY'); s_.thickness = .002
exec(b_)
