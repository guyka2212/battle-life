# md: review render of the open weapon sights - top row: from behind through Socket_ADS (as the player aims),
# bottom row: 3/4 close-up. Needs the four wpn_*.py builds in this Blender session.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
GUNS = ["SM_Wpn_AssaultRifle", "SM_Wpn_SMG", "SM_Wpn_Shotgun", "SM_Wpn_Pistol"]
top, bot, info = [], [], {}
for g in GUNS:
    body = bpy.data.objects[g]
    mag = bpy.data.objects[g + "_Mag"]
    ads = [c for c in body.children if c.name.startswith("Socket_ADS")][0]
    coll = body.users_collection[0]
    p = ads.matrix_world.translation.copy()
    info[g] = {"ads": [round(x, 4) for x in p], "materials": [m.name for m in body.data.materials]}
    st = Stage(g + "_sight", coll, [body, mag])
    top.append(st.shoot(LOG_BLENDER + "/_s_%s_a.png" % g, yaw_deg=180, pitch_deg=0, res=(480, 360), dist=0.32, target=p, lens=45))
    bot.append(st.shoot(LOG_BLENDER + "/_s_%s_b.png" % g, yaw_deg=145, pitch_deg=16, res=(480, 360), dist=0.2, target=p, lens=50))
    st.cleanup()
sheet = stitch(top + bot, LOG_BLENDER + "/weapons_sights.png", cols=4)
for f in top + bot:
    os.remove(f)
result = {"sheet": rel(sheet), "guns": info}
