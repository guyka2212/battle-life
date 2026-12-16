# md: headless runner for build scripts when the Blender MCP / bridge is not used.
#   "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 \
#       --python tools/blender_scripts/_headless.py -- tools/blender_scripts/<asset>.py [args...]
# Clears the factory scene, runs the script (which sets `result = {...}`) and prints it as one JSON line.
import bpy, sys, json, traceback

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
script = argv[0]
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
g = {"__name__": "__main__", "SCRIPT_ARGS": argv[1:]}
try:
    exec(compile(open(script, encoding="utf-8").read(), script, "exec"), g)
    print("RESULT_JSON " + json.dumps(g.get("result", {}), default=str))
except Exception:
    traceback.print_exc()
    sys.exit(1)
