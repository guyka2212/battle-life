# md remake: exploded view and one-flat-colour-per-piece view, from the separate named pieces in the draft .blend files.
#   args: <sheet out folder> <folder with the .blend files> <soldier,rifle> [tile height]
import re
_a = list(SCRIPT_ARGS); SCRIPT_ARGS = [_a[0], _a[1], "none"] + _a[3:]; exec(open(r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/sheet.py").read())
import colorsys
def load(p, pre):
    with bpy.data.libraries.load(p) as (s, d): d.objects = [n for n in s.objects if n.startswith(pre)]
    out = [o for o in d.objects if o and o.type == 'MESH']
    for o in out:
        if o.name not in sc.collection.objects: sc.collection.objects.link(o)
        M = o.matrix_basis.copy(); o.parent = None; o.modifiers.clear(); o.matrix_world = M; o.hide_render = False; o.hide_set(False)
    return out
def flat(obs):
    names = sorted({re.sub(r"_[LR]$", "", o.name) for o in obs}); sv = []
    for o in obs:
        i = names.index(re.sub(r"_[LR]$", "", o.name)); c = colorsys.hsv_to_rgb((i * .381966) % 1, .45 + .35 * (i % 3) / 2, .35 + .5 * ((i * 7) % 5) / 4); m = bpy.data.materials.new("f"); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .7
        sv.append(list(o.data.materials)); o.data.materials.clear(); o.data.materials.append(m)
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
    return sv
def unflat(obs, sv):
    for o, ms in zip(obs, sv):
        o.data.materials.clear(); [o.data.materials.append(x) for x in ms]
EX = {"HelmetShell": (0, .05, .42), "Visor": (0, -.34, .32), "JawGuard": (0, -.30, .16), "EarModule": (.24, 0, .30), "Crest": (0, .10, .66), "NeckSeal": (0, 0, .13), "ShoulderYoke": (0, .02, .25), "ChestPlate": (0, -.46, .06), "BackPlate": (0, .34, .04), "PowerPack": (0, .66, .10), "AbdomenPlates": (0, -.36, -.03), "LumbarPlates": (0, .34, -.06), "SideStraps": (0, 0, 0), "Belt": (0, 0, 0), "BeltBuckle": (0, -.22, 0), "PouchFront": (.10, -.22, 0), "PouchSide": (.20, 0, .02), "PouchRear": (.10, .22, 0), "GroinPlate": (0, -.30, -.07), "SacralPlate": (0, .30, -.05), "ShoulderPad": (.14, 0, .26), "UpperArmPlate": (.17, 0, .17), "ArmStrap": (.02, 0, .02), "ElbowPad": (.05, .22, .05), "ForearmGuard": (.16, -.04, .16), "ForearmStraps": (0, 0, 0), "WristSeal": (.07, 0, -.07), "Glove": (.17, 0, -.17), "ThighPlate": (.05, -.32, 0), "HipGuard": (.26, 0, .02), "KneePad": (.02, -.26, 0), "ShinGuard": (.02, -.30, -.02), "CalfPlate": (.02, .28, 0), "Boot": (.0, 0, -.16), "BootSole": (0, 0, -.30), "BootGuards": (.02, -.16, -.16), "BootStraps": (.16, 0, -.10), "Holster": (.26, .02, 0), "ThighPouch": (.26, .02, 0)}
if "soldier" in _a[2]:
    ob = [o for o in load(ST + "/SK_Player_Soldier_v2.blend", "SP_")]; cr = next(o for o in ob if "Crest" in o.name); cr.hide_render = True; V_ = [(0, 3, FULL, 2.05, .82), (180, 3, FULL, 2.05, .82), (-34, 6, FULL, 2.05, .82)]
    sv = flat(ob); A = [shot(*v) for v in V_]; unflat(ob, sv); cr.hide_render = False
    for o in ob:
        k = re.sub(r"_[LR]$", "", o.name[3:]); d = Vector(EX.get(k, (0, 0, 0))); sx = np.mean([v.co.x for v in o.data.vertices]); o.location = (d.x * (1 if sx > .03 else -1 if sx < -.03 else 0), d.y, d.z)
        if k == "EarModule": pass
    B_ = [shot(-38, 10, (0, -.02, 1.02), 2.75, 1.0), shot(142, 10, (0, .05, 1.02), 2.75, 1.0)]; sv = flat(ob); B_.append(shot(-38, 10, (0, -.02, 1.02), 2.75, 1.0)); grid([A], "soldier_part_colours.png"); grid([B_], "soldier_exploded.png"); result["soldier_pieces"] = len(ob); [bpy.data.objects.remove(o, do_unlink=True) for o in ob]
RX = {"UpperReceiver": (0, 0, .06), "LowerReceiver": (0, 0, -.05), "PistolGrip": (0, .03, -.13), "Handguard": (0, -.12, .05), "BarrelMuzzle": (0, -.34, .05), "StockBody": (0, .20, .05), "BufferTube": (0, .10, .05), "CheekRest": (0, .20, .12), "ButtPad": (0, .28, .05), "BoltCarrier": (.10, 0, .06), "ChargingHandle": (.13, 0, .10), "Trigger": (0, 0, -.115), "TopRail": (0, 0, .13), "HoloSight": (0, 0, .20), "SightGlass": (0, -.10, .20), "AmmoCounter": (0, .06, .15), "Magazine": (0, -.02, -.16)}
if "rifle" in _a[2]:
    ob = load(ST + "/SM_Wpn_AssaultRifle_v2.blend", "AR_"); C = (0, -.13, -.02); sv = flat(ob); A = [shot(90, 0, C, .42, 2.45)]; unflat(ob, sv)
    for o in ob: o.location = Vector(RX.get(o.name[3:], (0, 0, 0)))
    C = (0, -.17, .02); B_ = [shot(66, 12, C, .74, 2.0)]; sv = flat(ob); B_.append(shot(66, 12, C, .74, 2.0)); grid([A + B_], "rifle_part_colours_and_exploded.png"); result["rifle_pieces"] = len(ob)
