# md: rebuild single weapon icons from the committed weapon scripts into a STAGING folder (nothing goes to Assets).
#   needs BL_ART_OUT / BL_LOG_OUT; args: <out folder> <wpn script,...> <item id,...>
import os, shutil
P_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/"; T_ = P_ + "tools/blender_scripts/"; O_, SC_, ID_ = SCRIPT_ARGS[0], SCRIPT_ARGS[1].split(","), SCRIPT_ARGS[2].split(",")
assert "Assets" not in os.environ.get("BL_ART_OUT", "Assets"); os.makedirs(O_, exist_ok=True)
for s_ in SC_: exec(open(T_ + s_, encoding="utf-8").read(), {"__name__": "__main__", "SCRIPT_ARGS": []})
AW = os.environ["BL_ART_OUT"] + "/Weapons"; os.makedirs(AW, exist_ok=True); shutil.copytree(P_ + "Assets/_BattleLife/Art/Models/Weapons", AW, dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.meta", "*.fbx"))
src = open(T_ + "icons_render.py", encoding="utf-8").read(); a = 'ICONS = PROJECT + "/Assets/_BattleLife/Art/Icons"'; assert a in src; src = src.replace(a, "ICONS = %r" % O_)
try: exec(src, {"__name__": "__main__", "ONLY": set(ID_), "SCRIPT_ARGS": []})
except RuntimeError as e:
    if "ONLY_DONE" not in str(e): raise
result = {f: os.path.getsize(O_ + "/" + f) for f in os.listdir(O_)}
