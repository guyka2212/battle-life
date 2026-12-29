# md remake: Shop portraits of the remade soldier with the remade rifle, 512 x 512, transparent, same names and framing as the shipped skin_char_*.png. args: <out folder> [samples 48]
O_ = SCRIPT_ARGS[0]; assert "Assets" not in O_; R_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; SCRIPT_ARGS = [O_, R_ + "final", "none", "512", SCRIPT_ARGS[1] if len(SCRIPT_ARGS) > 1 else "48"]
_s = open(R_ + "sheet.py", encoding="utf-8").read(); exec(_s[:_s.index("FULL = (")])
_imp = imp
def imp(p): return _imp(R_ + "final/next_wrists/SK_Player_Soldier.fbx" if p.endswith("SK_Player_Soldier.fbx") else p)      # the one in the game
A, crig = clips(); sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; sc.view_settings.exposure = -.1
for sid in ("Recruit", "Arctic", "DesertOps", "CrimsonVanguard", "NeonCyan", "ApexWarden"):
    r = soldier(1, sid); hold(r, 1); play(r["rig"], A["A_Soldier_RifleIdle"], 1); result[sid] = grip_ik(r)["left_mm"]; a = shot(-28, 3, (0, -.10, 1.42), 1.0, 1.0, dist=1.9); im = bpy.data.images.new("i", 512, 512, alpha=True); im.pixels.foreach_set(a.ravel()); im.filepath_raw = O_ + "/skin_char_%s.png" % sid.lower(); im.file_format = 'PNG'; im.save(); [bpy.data.objects.remove(o, do_unlink=True) for o in r["all"]]
