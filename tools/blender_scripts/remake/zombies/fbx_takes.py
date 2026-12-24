# md remake: take lengths and frame rate straight from binary FBX files (re-importing into Blender hides a wrong rate). args: <fbx> ...
import re, struct, sys, zlib
T = 46186158000
for p in sys.argv[1:]:
    d = open(p, "rb").read(); print(p.split("/")[-1])
    def after(key, n=1):
        out = []
        for m in re.finditer(re.escape(key), d):
            w = d[m.end():m.end() + 80]; k = re.search(rb"S....(?:KTime|Time)S....(?:Time)?S\x00{4}|S\x00{4}L", w, re.S); i = w.find(b"L", k.end() - 1) if k else -1
            if i >= 0: out.append(struct.unpack("<q", w[i + 1:i + 9])[0])
        return out
    names = [n.decode() for n in re.findall(rb"S....([^\x00]{1,80})\x00\x01AnimStack", d, re.S)]; m = re.search(rb"TimeMode.{0,30}?I(....)", d, re.S); print("  TimeMode", struct.unpack("<i", m[1])[0] if m else None, "| takes", names or "none", "| LocalStart s", [round(x / T, 4) for x in after(b"LocalStart")], "| LocalStop s", [round(x / T, 4) for x in after(b"LocalStop")])
