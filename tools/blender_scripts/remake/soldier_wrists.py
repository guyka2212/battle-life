# md remake: wrists that bend without a ball, and the pistols 12 mm higher, 9 mm further forward in both hands. args: <folder with SK_Player_Soldier_v2.blend> <out folder> [from mm] [to mm]
# The glove ends in a closed dome 70 mm up inside the cuff and used to follow the hand completely, so every hard bend swung the dome out of the cuff. Now the glove's
# end, the suit's end and the rubber cuff share one blend along the wrist (forearm at `from`, hand at `to`, mm along the hand bone, 0 = wrist joint), in all three LODs
# and all glove objects. Only weights change: no vertex, UV, normal or bone moves. The forearm armour stays rigid. Sockets: KRP / KLC of pistol_hold.py.
import os, collections, numpy as np
RD = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; IN_, OUT_ = SCRIPT_ARGS[:2]; Y0, Y1 = (float(a) for a in (SCRIPT_ARGS[2:4] or ("-46", "28")))
_s = open(RD + "soldier_sockets.py", encoding="utf-8").read(); _a = _s.index("def hold_socket"); _b = _s.index('hold_socket("Right", KRP)'); _c = _s.index("for o in vl.objects: o.select_set(False)")
exec(_s[:_a]); exec(_s[_a:_b])
_g = open(RD + "soldier_glove_l.py", encoding="utf-8").read(); exec(_g[_g.index("def pieces"):_g.index("def corners")])
MS = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(NAME + "_") and "Crest" not in o.name]; done = {}
for o in MS:
    lab = pieces(o.data); ix = {g.name: g.index for g in o.vertex_groups}; n = 0
    for sd in ("Left", "Right"):
        h, l = ix[sd + "Hand"], ix.get(sd + "LowerArm"); l = o.vertex_groups.new(name=sd + "LowerArm").index if l is None else l; B = rig.data.bones[sd + "Hand"].matrix_local.inverted() @ rig.matrix_world.inverted() @ o.matrix_world
        W = [{g.group: g.weight for g in v.groups if g.weight > 1e-4} for v in o.data.vertices]; soft = {int(lab[i]) for i, w in enumerate(W) if w.get(h, 0) > .001}          # glove, suit, cuff: every piece the hand moves at all
        for v in o.data.vertices:
            w = W[v.index]; s = w.get(h, 0) + w.get(l, 0)
            if s < .5 or int(lab[v.index]) not in soft: continue
            y = (B @ v.co).y * 1000
            if y < Y0 - 45: continue
            t = min(max((y - Y0) / (Y1 - Y0), 0), 1); t = t * t * (3 - 2 * t) * s; n += 1
            for g, x in ((h, t), (l, s - t)):
                if x > 1e-4: o.vertex_groups[g].add([v.index], x, 'REPLACE')
                elif g in w: o.vertex_groups[g].remove([v.index])
    done[o.name] = n
hold_socket("Right", KRP); hold_socket("Left", KLC); vl.update()
_t = _s[_c - _s[:_c][::-1].index("\n"):]; lods = [o for o in MS]; crest = bpy.data.objects[NAME + "_Crest"]; socks = [o for o in bpy.data.objects if o.name.startswith("Socket_")]; hid = {o: (o.hide_get(), o.hide_render) for o in lods + [crest]}
exec(_t); result["weights set"] = done; result["objects"] = sorted(o.name for o in MS)
