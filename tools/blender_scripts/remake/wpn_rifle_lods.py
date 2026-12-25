# md remake: LOD1 / LOD2 of an approved gun (rifle, pistol, shotgun with its pump) as separate, drop-in FBX files (LOD0 is only read). args: <SM_Wpn_X fbx> <out folder> <preview png> [LOD1 tris=6000] [LOD2 tris=2000]
# Same object names, hierarchy, pivots, sockets, material slots (order too), UVMap + UVTile. The display quad is kept as it is; normals: face-area weighted, split at 32 degrees.
import bpy, bmesh, math, os, numpy as np
from mathutils import Matrix, Vector
TD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"; exec(open(TD + "_bl_common.py", encoding="utf-8").read())
SRC, OUT, PNG = SCRIPT_ARGS[:3]; TG = [int(v) for v in SCRIPT_ARGS[3:5]] or [6000, 2000]; result = {}; vl = bpy.context.view_layer; sc = bpy.context.scene
def imp(p):
    a = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p); vl.update(); return {o.name.split(".")[0]: o for o in bpy.data.objects if o not in a}
def nodes(d): return {n: [round(v, 4) for r in o.matrix_world for v in r] for n, o in d.items()}
def slots(o):
    d = {m.name.split(".")[0]: 0 for m in o.data.materials}
    for p in o.data.polygons: d[o.data.materials[p.material_index].name.split(".")[0]] += len(p.vertices) - 2
    return d
def only(o): [x.select_set(False) for x in vl.objects]; o.select_set(True); vl.objects.active = o
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
L0 = imp(SRC); REF = nodes(L0); BD = os.path.basename(SRC)[:-4]; MG = BD + "_Mag"; PU = BD + ("_Bolt" if "Sniper" in BD else "_Cover" if "LMG" in BD else "_Pump"); TK = .28 if "Pistol" in BD else 1; MS = (BD, MG) + ((PU,) if PU in L0 else ()); RX = Matrix.Rotation(math.radians(90), 4, 'X'); result["LOD0"] = {n: slots(L0[n]) for n in MS}
for n in MS: L0[n].name = "L0_" + n
def empty_like(src):
    """no faces of its own, the hand-built ones are joined onto it"""
    me = bpy.data.meshes.new("tmp"); [me.materials.append(m) for m in src.data.materials]; [me.uv_layers.new(name=u.name) for u in src.data.uv_layers]; o = bpy.data.objects.new("tmp", me); sc.collection.objects.link(o); return o
def decim(src, target, small):
    """src: LOD0 object -> new object in Blender axes, local to its pivot"""
    me = src.data.copy(); me.transform(RX); o = bpy.data.objects.new("tmp", me); sc.collection.objects.link(o); names = [m.name.split(".")[0] for m in me.materials]; keep = {names.index(k) for k in KG[KK[0]] if k in names}
    bm = bmesh.new(); bm.from_mesh(me); seen = set(); dead = []
    for v in bm.verts:                                                     # loose bits smaller than `small` are invisible at this distance
        if v in seen: continue
        st, c = [v], []; seen.add(v)
        while st:
            q = st.pop(); c.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w not in seen: seen.add(w); st.append(w)
        s = max(max(q.co[i] for q in c) - min(q.co[i] for q in c) for i in range(3))
        if s < small and not any(f.material_index in keep for q in c for f in q.link_faces): dead += c
    bmesh.ops.delete(bm, geom=dead, context='VERTS'); bm.to_mesh(me); vg = o.vertex_groups.new(name="k"); bm.free(); fix = {i for p in me.polygons if p.material_index in keep for i in p.vertices}; vg.add([v.index for v in me.vertices if v.index not in fix], 1, 'REPLACE'); nf = sum(1 for p in me.polygons if p.material_index in keep)
    lo, hi = 0., 1.; m = o.modifiers.new("d", 'DECIMATE'); m.use_collapse_triangulate = True; m.vertex_group = "k"; m.vertex_group_factor = 10
    for _ in range(12):
        m.ratio = (lo + hi) / 2; vl.update(); n = m.face_count
        if n > target: hi = m.ratio
        else: lo = m.ratio
    m.ratio = lo; only(o); bpy.ops.object.modifier_apply(modifier="d"); [p.__setattr__("use_smooth", True) for p in o.data.polygons]
    bpy.ops.mesh.customdata_custom_splitnormals_clear(); o.data.set_sharp_from_angle(angle=math.radians(32)); d = o.modifiers.new("n", 'WEIGHTED_NORMAL'); d.keep_sharp = True; d.weight = 100; bpy.ops.object.modifier_apply(modifier="n"); o.vertex_groups.clear(); return o
exec(open(TD + "remake/lod_low.py", encoding="utf-8").read()); LOWF = {"SM_Wpn_LMG": lmg_low, "SM_Wpn_EnergyRifle": energy_low, "SM_Wpn_SMG": smg_low}.get(BD); MSH = {"SM_Wpn_LMG": (.21, .21), "SM_Wpn_EnergyRifle": (.10, .085), "SM_Wpn_SMG": (0, 0)}.get(BD); KG = [("M_Wpn_Display", "M_Wpn_Glow", "Glass")] * 2      # guns with pieces that need their own low version
if BD == "SM_Wpn_EnergyRifle": KG[1] = ("M_Wpn_Display", "Glass")      # LOD2: its lit pieces are built by hand
SHOW = [tuple(L0[n] for n in MS)]
KK = [0]
for k, tot in enumerate(TG, 1):
    KK[0] = k - 1
    LB, LM = LOWF(L0, BD, k) if LOWF else (None, None); tm = round(tot * (MSH[k - 1] if LOWF else .09 if TK == 1 else .12)); tp = round(tot * (.10 if PU.endswith("_Pump") else .05)) if PU in MS else 0; b = decim(LB.stripped(L0[BD]) if LB else L0[BD], tot - (LM.tris() if LM and LM.dead.all() else tm) - tp - (LB.tris() if LB else 0), (.006, .016)[k - 1] * TK); pu = decim(L0[PU], tp, (.006, .012)[k - 1]) if tp else None; g = empty_like(L0[MG]) if LM and LM.dead.all() else decim(LM.stripped(L0[MG]) if LM else L0[MG], tm - (LM.tris() if LM else 0), (.006, .012)[k - 1] * TK); [q.add(o, L0[n].matrix_world.translation) for q, o, n in ((LB, b, BD), (LM, g, MG)) if q]; keepn = {}
    for n in MS + tuple(x for x in L0 if x not in MS):
        x = bpy.data.objects.get(n)
        if x: x.name = "hold_" + n; keepn[n] = x
    b.name = BD; b.data.name = BD; g.name = MG; g.data.name = MG; g.parent = b; g.location = L0[MG].matrix_world.translation; objs = [b, g]
    if pu: pu.name = PU; pu.data.name = PU; pu.parent = b; pu.location = L0[PU].matrix_world.translation; objs.append(pu)
    for n, e in L0.items():
        if n not in MS: q = bpy.data.objects.new(n, None); sc.collection.objects.link(q); q.empty_display_size = .03; q.parent = b; q.matrix_basis = e.matrix_world @ RX.inverted(); objs.append(q); assert q.name == n, q.name
    vl.update(); fn = OUT + "/%s_LOD%d.fbx" % (BD, k); export_fbx(objs, fn)
    for x in objs: x.name = "e%d_" % k + x.name
    chk = imp(fn); N = nodes(chk); dv = {n: max(abs(p - q) for p, q in zip(N[n], REF[n])) for n in REF}; s = {n: slots(chk[n]) for n in MS}
    result["LOD%d" % k] = dict(tris=sum(sum(v.values()) for v in s.values()), slots=s, same_nodes=sorted(N) == sorted(REF), node_error=max(dv.values()), slot_order=[[m.name.split(".")[0] for m in chk[n].data.materials] == [m.name.split(".")[0] for m in L0[n].data.materials] for n in MS], uvs=[u.name for u in chk[BD].data.uv_layers])
    for n, x in chk.items(): x.name = "c%d_" % k + n
    SHOW.append(tuple(chk[n] for n in MS))
    for x in objs: bpy.data.objects.remove(x, do_unlink=True)
    for n, x in keepn.items(): x.name = n
# ---------------------------------------------------------------- preview: the three LODs, near and at the distance they are meant for
TX = os.path.dirname(SRC) + "/Textures/T_%s_" % BD[3:]; M = bpy.data.materials.new("P"); M.use_nodes = True; nt = M.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
def tx(f, cs): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(TX + f); t.image.colorspace_settings.name = cs; return t
nt.links.new(tx("Gunmetal_BaseColor.png", "sRGB").outputs[0], bs.inputs["Base Color"]); mm = tx("MaskMap.png", "Non-Color"); sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(mm.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[0], bs.inputs["Metallic"]); iv = nt.nodes.new("ShaderNodeMath"); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; nt.links.new(mm.outputs[1], iv.inputs[1]); nt.links.new(iv.outputs[0], bs.inputs["Roughness"])
nm = nt.nodes.new("ShaderNodeNormalMap"); nm.uv_map = "UVMap"; nt.links.new(tx("Normal.png", "Non-Color").outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bs.inputs["Normal"])
for i, gs in enumerate(SHOW):
    gs[0].location.z -= (.42 if TK == 1 else .21) * i
    for o in gs:
        for j, m in enumerate(o.data.materials):
            if m.name.split(".")[0] not in ("Glass", "M_Wpn_Display"): o.data.materials[j] = M
for o in bpy.data.objects:
    if o.type == 'MESH' and o not in [x for p in SHOW for x in p]: o.hide_render = True
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.35, .4, .47, 1)
for e, r in ((4, (50, 0, 60)), (2, (60, 0, -130))): l = bpy.data.lights.new("s", 'SUN'); l.energy = e; q = bpy.data.objects.new("s", l); q.rotation_euler = [math.radians(v) for v in r]; sc.collection.objects.link(q)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16; sc.render.image_settings.file_format = 'PNG'
c = Vector((0, -.13, -.42)) if TK == 1 else Vector((0, -.06, -.24)); d = Vector((1, -.25, .22)).normalized(); cam.location = c + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = 1.35 if TK == 1 else .66; sc.render.resolution_x, sc.render.resolution_y = 1400, 1400; sc.render.filepath = PNG; bpy.ops.render.render(write_still=True)
