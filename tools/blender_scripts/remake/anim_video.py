# md remake: old/new preview frames on the final soldier. args: <staging> <new anims fbx> <old anims fbx> <out folder> [set=Rifle] [segments=all] [fps=30] [frame step=1]
# Every tile is what the game plays: chest rotation dropped (the avatar has no Chest), left hand on the grip by the game's IK, playback rate from the ground speed,
# floor scrolling at the true ground speed. Old crouch / roll = the game's stand-in (crouch offset over the standing clips).
import sys, os
_A = list(SCRIPT_ARGS); SCRIPT_ARGS = [_A[3], _A[0], "none", "480", "8"]; RD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; exec(open(RD + "sheet.py", encoding="utf-8").read())
SET = _A[4] if len(_A) > 4 else "Rifle"; ONLY = _A[5].split(",") if len(_A) > 5 and _A[5] != "all" else None; VF = 30; FS = int(_A[7]) if len(_A) > 7 else 1; sc.render.fps = 60; up = lambda: bpy.context.view_layer.update()
def acts(p):
    a = set(bpy.data.actions); ob = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o not in ob]; return {x.name.split("|")[-1].split(".")[0]: x for x in bpy.data.actions if x not in a}
exec(open(RD + "pistol_hold.py", encoding="utf-8").read()); OLDFIX = RX90.inverted() @ KRG @ KRO.inverted() @ RX90       # old side: the gun where the old rifle socket held it
def dual(r, new):
    """new: a pistol on each hold socket; old: one pistol where the game had it (the old pistol mount = the rifle mount)"""
    smg = SET == "Smg"                                              # one SMG on its own hold socket on both sides
    for k in ("R", "L") if new and not smg else ("R",):
        ob = imp(ST + ("/SM_Wpn_SMG.fbx" if smg else "/SM_Wpn_Pistol.fbx")); b = root(ob, 0); b.parent = next(o for o in r["all"] if o.name.startswith("Socket_Weapon_%s_%s" % (k, SET))) if new or smg else r["mount"]; b.matrix_parent_inverse = Matrix.Identity(4); b.matrix_basis = (Matrix.Identity(4) if new or smg else OLDFIX) @ Matrix.Diagonal((*b.scale, 1)); r["all"] += ob
        for o in ob:
            if o.type == 'MESH':
                for s in o.material_slots: n = s.material.name.split(".")[0]; m = bpy.data.materials.get("PV_" + n) or bpy.data.materials.new("PV_" + n); m.diffuse_color = (*[min(1, v * 1.6 + .02) for v in WC.get(n, ((.3, .3, .3),))[0]], 1); s.material = m
NEW, OLD_ = acts(_A[1]), acts(_A[2]); sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 12
fm = bpy.data.materials.new("floor"); fm.use_nodes = True; nt = fm.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); ck = nt.nodes.new("ShaderNodeTexChecker"); tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], ck.inputs["Vector"]); ck.inputs["Scale"].default_value = 4.0; ck.inputs["Color1"].default_value = (.07, .078, .09, 1); ck.inputs["Color2"].default_value = (.20, .215, .235, 1); nt.links.new(ck.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .8; mp.inputs["Location"].default_value = (.01, 0, .05)
bg.inputs[0].default_value = (.055, .065, .08, 1); bg.inputs[1].default_value = 2.2; RIG = []; SPC = 1.72; GAP = .30; PIT = 11
for new in (0, 1):                                                # each soldier (its own rig) lives in a hidden collection that is shown three times
    r = soldier(1); hold(r, 1) if SET == "Rifle" else dual(r, new); bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=.84, depth=.04, location=(0, 0, -.02)); d = bpy.context.object; d.data.materials.append(fm); r["all"].append(d); c = bpy.data.collections.new("S%d" % new); r["col"] = c; RIG.append(r)
    for o in r["all"]:
        if "GloveL_" in o.name: o.hide_render = "LOD0" not in o.name or ("Closed" in o.name) != (SET == "Pistol" and new == 1)        # the closed left glove goes with the pistols
        if o.type == 'MESH' and o.hide_render: bpy.data.objects.remove(o, do_unlink=True); continue
        for q in list(o.users_collection): q.objects.unlink(o)
        c.objects.link(o)
    r["all"] = [o for o in c.objects]; sc.collection.children.link(c)
    for k, yw in enumerate((0, 90, 40)):                          # front, side, 3/4
        e = bpy.data.objects.new("i", None); e.instance_type = 'COLLECTION'; e.instance_collection = c; e.location = ((k + 3 * new - 2.5) * SPC + (new - .5) * GAP, 0, 0); e.rotation_euler = (0, 0, math.radians(yw)); sc.collection.objects.link(e)
    r["root"] = [o for o in c.objects if o.parent is None]
    for o in r["root"]: o.location.z += 100                       # the originals themselves stay far out of the picture
    c.instance_offset = (0, 0, 100)
for (o, q), e, rt in zip(L, (4.2, 2.6, 1.6), ((48, 0, -24), (60, 0, 158), (65, 0, 40))): o.data.energy = e; o.rotation_euler = [math.radians(v) for v in rt]
sc.render.resolution_x, sc.render.resolution_y = 2560, 640; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_shadows = True; sh.shadow_intensity = .35; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_specular_highlight = True; sc.display.light_direction = (-.35, -.55, .76); sc.display.render_aa = '8'; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = .55; sc.view_settings.gamma = 1.15; sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .09, .115)
ci = bpy.data.images.new("chk", 64, 64); a_ = np.ones((64, 64, 4), F); a_[..., :3] = .42; g_ = np.indices((64, 64)) // 32; a_[(g_[0] + g_[1]) % 2 == 0, :3] = .66; ci.pixels.foreach_set(a_.ravel()); ci.pack(); fm.node_tree.nodes.clear(); tn = fm.node_tree.nodes.new("ShaderNodeTexImage"); tn.image = ci; bo = fm.node_tree.nodes.new("ShaderNodeBsdfDiffuse"); mo = fm.node_tree.nodes.new("ShaderNodeOutputMaterial"); fm.node_tree.links.new(tn.outputs[0], bo.inputs[0]); fm.node_tree.links.new(bo.outputs[0], mo.inputs[0]); fm.node_tree.nodes.active = tn
for m_ in bpy.data.materials:                                       # workbench shows the active image: the base colour
    if m_.use_nodes and m_ is not fm:
        q_ = next((n for n in m_.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if q_ and q_.inputs["Base Color"].links: m_.node_tree.nodes.active = q_.inputs["Base Color"].links[0].from_node
def floor_scroll(d):
    """checker cells of 0.25 m, sliding back with the ground"""
    for r_ in RIG:
        me = next(o for o in r_["all"] if o.type == 'MESH' and fm.name in [x.name for x in o.data.materials if x]).data
        for l in me.loops: v = me.vertices[l.vertex_index].co; me.uv_layers[0].data[l.index].uv = (v.x * 2, (v.y - d) * 2)
        me.update()
cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.ortho_scale = 6 * SPC + GAP + .05; t = Vector((0, 0, 1.0)); d = Vector((0, -math.cos(math.radians(PIT)), math.sin(math.radians(PIT)))); cam.location = t + d * 20; cam.data.clip_end = 60; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
def pose(ac, ph, new, crouch=0):
    r = RIG[new]; rig = r["rig"]; pb = rig.pose.bones
    f0, f1 = ac.frame_range; f = f0 + (f1 - f0) * ph
    for x in pb: x.matrix_basis = Matrix.Identity(4)
    rig.animation_data_create(); rig.animation_data.action = ac; rig.animation_data.action_slot = ac.slots[0]; sc.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); keep = {x.name: x.matrix_basis.copy() for x in pb}; rig.animation_data.action = None; rig.location = (0, 0, 100)
    for n, m in keep.items(): pb[n].matrix_basis = m
    pb["Chest"].matrix_basis = Matrix.Identity(4); up()
    if crouch:                                                                                    # CharacterAnimator.CrouchPose: thigh, knee, foot, spine lean, body drop
        def rx(n, d): up(); x = pb[n]; M = x.matrix.copy(); T = Matrix.Translation(M.translation); x.matrix = T @ Matrix.Rotation(math.radians(d), 4, 'X') @ T.inverted() @ M
        for sd in ("Left", "Right"): rx(sd + "UpperLeg", -38 * crouch); rx(sd + "LowerLeg", 72 * crouch); rx(sd + "Foot", -30 * crouch)
        rx("Spine", 9 * crouch); up(); M = pb["Hips"].matrix.copy(); M.translation.z += 0 * crouch; lo = min(pb[s + "Toes"].matrix.translation.z for s in ("Left", "Right")); M.translation.z -= max(0, lo - .035); pb["Hips"].matrix = M; up()
    if SET == "Rifle": grip_ik(r)
K = lambda s: "A_Soldier_" + SET + s
SEG = [("idle", 3.6, 0), ("walk", 3.0, 1.35), ("back", 1.6, -1.35), ("run", 2.6, 5.0), ("fire", 1.2, 0), ("cidle", 2.4, 0), ("cwalk", 2.8, 2.4), ("roll", 1.8, 0), ("rollslow", 3.0, 0)]
os.makedirs(_A[3], exist_ok=True)
for seg, sec, sp in SEG:
    if ONLY and seg not in ONLY: continue
    v = sp / .9; n = round(sec * VF); x = 0.
    for i in range(0, n, FS):
        t = i / VF; dist = v * t; T = {}
        if seg in ("roll", "rollslow"): u = (t % .9) if seg == "roll" else t / 4; dist = 11 / .9 * min(u, .45)
        for new in (0, 1):
            A = NEW if new else OLD_; cr = 0; v3 = new or K("CrouchIdle") in OLD_      # v3: the clip set has crouch and roll clips of its own
            if seg == "idle": a, ph = K("Idle"), t / (4 if v3 else 2)
            elif seg == "fire" and SET == "Pistol": sh = int(t / (60 / 380)); a, ph = (K("Fire_L" if sh % 2 else "Fire_R"), min(.999, (t - sh * 60 / 380) / .4)) if new else (K("Fire"), t / .5333)      # right, left, right ... at 380 rpm
            elif seg == "fire": a, ph = K("Fire"), t / ((.4 if new else .5) if SET == "Smg" else .6)
            elif seg in ("walk", "back"): a, ph = K("Walk"), dist / (1.5 if v3 else 1.35)
            elif seg == "run": a, ph = K("Run"), dist / (5.6 * 38 / 60 if v3 else 5.0 * .7)
            elif seg == "cidle": a, ph, cr = (K("CrouchIdle"), t / 4, 0) if v3 else (K("Idle"), t / 2, 1)
            elif seg == "cwalk": a, ph, cr = (K("CrouchWalk"), dist / 1.6, 0) if v3 else (K("Walk"), dist / 1.35, 1)
            else: a, ph, cr = (K("Roll"), min(1, u / .75), 0) if v3 else ((K("Run"), min(u, .45) * 2.4 / .7, min(1, 5 * u) if u < .45 else max(0, 1 - 5 * (u - .45))) if u < .45 else (K("Idle"), (u - .45) / 2, max(0, 1 - 5 * (u - .45))))
            pose(A[a], ph % 1 if seg not in ("roll", "rollslow") or not v3 else ph, new, cr)
        floor_scroll(dist % 1.0); sc.render.filepath = _A[3] + "/%s_%04d.jpg" % (seg, i // FS); bpy.ops.render.render(write_still=True)
result["done"] = [s[0] for s in SEG]
