# md remake: frames of a gun's own first-person reload as ViewModel.cs shows it: magazine on Prop_Mag between detach and attach, the LMG's feed cover turned by cover_deg from the JSON.
#   args: <out png> <folder with SK_FP_Arms.fbx> <SK_FP_Arms_Anims.fbx> <json with "reloads"> <gun> <clip> <frame,frame,...> [columns=4] [tile height=300] [samples=12] [eye | side]      side = from the player's left, near the gun. BL_GUN_DIR as in fp_view.py
import json
AR = list(SCRIPT_ARGS); FP_LIB = 1; RD_ = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; OP = AR[0]; GUNN, CLIPN, FRS = AR[4], AR[5], [int(v) for v in AR[6].split(",")]; NC = int(AR[7]) if len(AR) > 7 else 4; VW = AR[10] if len(AR) > 10 else "eye"
SCRIPT_ARGS = [OP, AR[1], AR[2], GUNN, "x", AR[8] if len(AR) > 8 else "300", AR[9] if len(AR) > 9 else "12", "1"]; exec(open(RD_ + "fp_view.py", encoding="utf-8").read())
J_ = json.load(open(AR[3])); J_ = J_.get("reloads", J_)[CLIPN]; A_ = FP(AR[1], AR[2]); a_ = A_.acts[CLIPN]; f0 = int(a_.frame_range[0]); k_ = (a_.frame_range[1] - f0) / J_["frames"]; A_.gun(GUNN); rel, sc_ = A_.rest[GUNN]; GO = A_.guns[GUNN]; nd = lambda e: next((o for o in GO if o.name.split(".")[0].endswith(e)), None); MGO, CVO = nd("_Mag"), nd("_Cover")
def at(f): play(A_.rig, a_, f0 + int(round(f * k_))); bpy.context.view_layer.update(); l, q, _ = A_.sw.matrix_world.decompose(); return Matrix.Translation(l) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((*sc_, 1)), (A_.rig.matrix_world @ A_.rig.pose.bones["Prop_Mag"].matrix).normalized()
RELR = {o.name: r for o, r in rel}; Md, Pd = at(J_["detach_frame"]); RELM = Pd.inverted() @ Md @ RELR[MGO.name]
def put(f):
    M, P = at(f)
    for o, r in rel:
        if o.parent is None or o.type == 'MESH': o.matrix_world = M @ r
    if J_["detach_frame"] <= f < J_["attach_frame"]: MGO.matrix_world = P @ RELM
    if CVO and "cover_deg" in J_:
        W = (M @ RELR[CVO.name]); G = M.normalized(); x = (nd("_Mag").matrix_world.to_3x3() * 0 + (M @ RELR[CVO.name]).to_3x3()); ax = (G.to_3x3() @ Vector((1, 0, 0))).normalized(); T = W.translation; CVO.matrix_world = Matrix.Translation(T) @ Matrix.Rotation(-math.radians(J_["cover_deg"][f]) * AXS, 4, ax) @ Matrix.Translation(-T) @ W
    bpy.context.view_layer.update(); return M
AXS = 1
if CVO and "cover_deg" in J_:      # which way round is "open": the free edge must rise
    M = put(int(np.argmax(J_["cover_deg"]))); up = (M.normalized().to_3x3() @ LOCAL_UP[GUNN]).normalized(); top = lambda: max((CVO.matrix_world @ v.co).dot(up) for v in CVO.data.vertices); a = top(); AXS = -1; put(int(np.argmax(J_["cover_deg"]))); AXS = -1 if top() > a else 1
if __name__ == "__main__" and not globals().get("RL_LIB"):
    im = []
    for f in FRS:
        M = put(f); A_.hip(GUNN)
        if VW == "side": G = M.normalized(); up = (G.to_3x3() @ LOCAL_UP[GUNN]); fw = (G.to_3x3() @ LOCAL_FWD[GUNN]); lf = up.cross(fw); c = G.translation + fw * .15 - up * .02; p = c + lf * .62 + up * .10 + fw * .12; cam.matrix_world = Matrix.Translation(p) @ (c - p).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.angle_y = math.radians(50)
        im.append(render(TH))
    while len(im) % NC: im.append(im[-1] * 0 + .0)
    grid([im[i:i + NC] for i in range(0, len(im), NC)], OP.rsplit("/", 1)[1])
