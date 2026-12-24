# md remake: clip lengths as they really stand in an exported FBX (exec'd). Reads the file itself: re-importing into Blender adopts the file's own frame rate and hides a wrong one.
# IMPORTANT: bpy.ops.import_scene.fbx changes scene.render.fps to the imported file's rate. Call fps_for_export() right before every animation export.
def fps_for_export(fps): sc_ = bpy.context.scene; sc_.render.fps = int(fps); sc_.render.fps_base = 1.; return sc_.render.fps
def fbx_times(path):
    """-> ({take: seconds}, header: TimeMode, CustomFrameRate, fps of the custom rate)"""
    from io_scene_fbx import parse_fbx
    root, ver = parse_fbx.parse(path); T = 46186158000; out = {}; head = {}
    def kids(e, n): return [c for c in e.elems if c is not None and c.id == n]
    for gs in kids(root, b'GlobalSettings'):
        for p in kids(gs, b'Properties70'):
            for q in p.elems:
                if q is not None and q.props and q.props[0] in (b'TimeMode', b'CustomFrameRate'): head[q.props[0].decode()] = q.props[4]
    for ob in kids(root, b'Objects'):
        for st in kids(ob, b'AnimationStack'):
            a = b = 0
            for p in kids(st, b'Properties70'):
                for q in p.elems:
                    if q is not None and q.props[0] == b'LocalStart': a = q.props[4]
                    if q is not None and q.props[0] == b'LocalStop': b = q.props[4]
            out[st.props[1].split(b'\x00')[0].decode().split("|")[-1]] = (b - a) / T
    return out, head
def check_takes(path, want, tol=.001):
    """want: {take: seconds}. Deletes the file and raises when a take is missing, extra or off by more than tol."""
    import os
    got, head = fbx_times(path); bad = {n: (got.get(n), want.get(n)) for n in set(got) | set(want) if n not in got or n not in want or abs(got[n] - want[n]) > tol}
    if bad: os.remove(path); raise RuntimeError("FBX clip lengths wrong, export removed: %s %s" % (head, bad))
    return {"takes checked in the file": len(got), "header": head, "worst ms": round(max(abs(got[n] - want[n]) for n in got) * 1000, 3)}
