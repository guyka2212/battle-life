# md remake: forward combat roll over the right shoulder (exec'd by chr_soldier_anims_v3.py).
# PlayerMotor: 11 m/s for 0.45 s = 4.95 m, i.e. 5.5 m at model scale 1 (the game shows the soldier at 0.9). 27 frames of travel at 12.22 m/s, then an 18-frame settle
# into the idle's first frame that plays on the spot and may be cut by a crossfade. Beats: push off 0-3, dive 3-9, shoulder-back-hip on the floor 9-19, feet under 20-27, settle 27-45.
RN, RM, RV = 45, 27, 11 / .9 / 60                                     # frames, end of travel, floor metres per frame
_I = idle_pose(0, True); _I = idle_pose(0); S.solve(_I); QH0 = (S.Cw.to_3x3().transposed() @ (Rz(_I["head"][2]) @ Rx(_I["head"][0]) @ Ry(_I["head"][1]))).to_quaternion(); GI = _I["gun"]
R_phi = Mono([(0, 20), (3, 50), (6, 95), (9, 140), (12, 192), (15, 245), (18, 303), (20, 338), (22, 364), (24, 380), (27, 386), (34, 373), (45, 364)])
R_psi = Mono([(0, -4), (5, 24), (9, 36), (14, 26), (20, 2), (27, -8), (45, -12)]); R_rho = Mono([(0, -1), (5, 18), (9, 34), (13, 26), (18, 4), (27, -2), (45, -2.2)])
R_sp = Mono([(0, 16), (5, 30), (9, 42), (14, 38), (18, 26), (22, 22), (27, 18), (36, 9), (45, 7)]); R_sy = Mono([(0, -16), (6, 2), (17, 2), (27, -18), (45, -20)]); R_hd = Mono([(0, 0), (5, .7), (8, 1), (17, 1), (24, .15), (27, 0), (45, 0)])
R_gw = Mono([(0, .35), (5, 1), (23, 1), (29, .3), (36, 0), (45, 0)]); R_y = Spline([(0, -.02), (5, -.14), (9, -.20), (14, -.02), (19, .14), (24, .02), (30, .0), (45, .020)]); R_x = Mono([(0, 0), (9, .03), (19, .0), (45, -.024)])
R_ka = Mono([(0, -.17), (2, -.24), (4, -.25)]); R_kb = Mono([(20, -.66), (22, -.55), (24, -.43), (27, -.28), (34, -.10), (45, -.043)]); QT = (Rx(44) @ Ry(26)).to_quaternion()
def rgun(w, f_):
    L = Matrix(); R = Rz(70) @ Rx(4) @ Ry(0); L = mat(R, Vector((-.210, -.220, 1.45)) - R @ Vector((0, .345, 0)))
    def f(Cw): a, b = GI(Cw), Cw @ L; return mat(a.to_quaternion().slerp(b.to_quaternion(), w).to_matrix(), a.translation.lerp(b.translation, w) + Cw.to_3x3() @ (Vector((.05, -.09, 0)) * math.exp(-((f_ - 3.8) / 1.8) ** 2)))
    return f
# feet: on the floor (world, sliding back at RV while the player travels) or tucked (body frame), blended
def body_foot(H, p, pitch, yaw): R = H.to_3x3() @ Rz(yaw) @ Rx(-pitch); return H @ Vector(p), R, max(0, -pitch) * .3
TL = Mono([(0, (.13, .10, .22, -30)), (4, (.13, .34, .30, -50)), (8, (.15, .06, .44, -45)), (12, (.17, -.16, .44, -30)), (17, (.18, -.26, .40, -8)), (21, (.16, -.28, .40, 5))])
TR = Mono([(0, (-.13, .40, .22, -50)), (4, (-.13, .48, .36, -60)), (8, (-.14, .20, .48, -50)), (12, (-.15, -.06, .48, -34)), (17, (-.16, -.20, .46, -20)), (21, (-.15, -.28, .48, -10)), (24, (-.15, -.38, .38, 5))])
RL_sw = Spline([(23, (.158, .26, .16, -42)), (28, (.165, -.02, .19, -18)), (33, (.155, -.20, S.h["LeftFoot"].z, 0))], v0=np.array([0, RV * .8, .01, -3]))
def rfeet(f, H):
    o = {}
    a = S.foot("Left", .13, -.18 + RV * f, 0 if f < 1 else -min(55, 26 * (f - 1)), 4, pivot="flat" if f < 1 else "ball"); b = body_foot(H, *(lambda q: (q[:3], q[3], 4))(TL(f))); w = smooth((f - 2) / 2.5)
    if f < 19: A, B, w = a, b, w
    elif f < 23: A, B, w = b, S.foot("Left", .158, -.36 + RV * (f - 20), 0 if f > 20.5 else 6 * (20.5 - f), 6, pivot="heel" if f <= 20.5 else "flat"), smooth((f - 18.4) / 1.6)
    elif f < 33: x, y, z, p = RL_sw(f); A = B = (Vector((x, y, z)), Rz(7) @ Rx(-p), max(0, -p) * .6)
    else: A = B = S.foot("Left", .155, -.20, 0, 8)
    o["Left"] = tuple(A) if A is B else (A[0].lerp(B[0], w), A[1].to_quaternion().slerp(B[1].to_quaternion(), w).to_matrix(), A[2] + (B[2] - A[2]) * w)
    a = S.foot("Right", -.14, .22 + RV * f, -40 - 14 * min(f, 2), -8, pivot="ball"); b = body_foot(H, *(lambda q: (q[:3], q[3], -8))(TR(f))); w = smooth((f - .3) / 2.7); yr = .20 - RV * max(0, RM - f)
    if f >= 22: a, b, w = b, S.foot("Right", -.165, yr, 0, -12 - 22 * smooth((f - 24) / 10)), smooth((f - 22) / 2)
    o["Right"] = (a[0].lerp(b[0], w), a[1].to_quaternion().slerp(b[1].to_quaternion(), w).to_matrix(), a[2] + (b[2] - a[2]) * w); return {k: S.floor(k, *v) if f < 33 else v for k, v in o.items()}
def roll_pose(f, z):
    hw = Matrix.Translation(hipc + Vector((R_x(f), R_y(f), z))) @ (Rx(R_phi(f)) @ Rz(R_psi(f)) @ Ry(R_rho(f))).to_4x4() @ Matrix.Translation(-hipc); kb = smooth((f - 1) / 4) * (1 - smooth((f - 19) / 4)); BR = hw.to_3x3()
    k = {"Left": Vector((.10, -1, 0)).lerp(BR @ Vector((.25, -1, .25)), kb), "Right": Vector((-.10 - .32 * smooth((f - 24) / 12), -1, 0)).lerp(BR @ Vector((-.25, -1, .25)), kb)}; h = R_hd(f)
    e = smooth((f - 30) / 15); hw = mat(hw.to_quaternion().slerp(_I["hips"].to_quaternion(), e).to_matrix(), hw.translation.lerp(_I["hips"].translation, e)); sp = [a + (b - a) * e for a, b in zip((R_sp(f), 2.0 * smooth((f - 27) / 18), R_sy(f)), _I["spine"])]
    return dict(hips=hw, spine=sp, headq=QH0.slerp(QT, h), gun=rgun(R_gw(f), f), clavL=(15 + 6 * smooth((f - 24) / 14), 1 + 8 * h), clavR=(-3 + 14 * h, 1 + 8 * h), feet=rfeet(f, hw), knee=k, elbow={"Right": Vector(EL["Right"]).lerp(Vector((-1, .1, .1)), smooth(f / 2) * (1 - .35 * smooth((f - 5) / 2.5)) * (1 - smooth((f - 22) / 8))), "Left": EL["Left"]}, sw={"Right": (round(10 + 14 * smooth((f - 24) / 12)), 1 - .5 * smooth((f - 24) / 12))})
_z = None
def roll_height(pose=None):
    """hips height: keyed on the feet, solved on the floor in between (lowest point of body and gun just touches), an arc for the dive"""
    k = [(f, R_ka(f)) for f in (0, 1, 2, 3)]
    for f in range(9, 19): M = S.solve((pose or roll_pose)(f, 0.)); k.append((f, -min(skin(M)[:, 2].min(), gun_low()) - .006))
    result["roll hips height solved"] = [round(v, 3) for f, v in k[4:]]; return Spline(k + [(f, R_kb(f)) for f in (20, 22, 24, 27, 30, 34, 38, 45)])
@clip("Roll", RN, loop=False, travel_frames=RM, travel_seconds=.45, distance_world_m=4.95, speed_world_mps=11, contacts=dict(push_off=[0, 3], right_shoulder=9, back=13, hips=17, left=[20, 23], right=[24, 45]))
def _(t):
    global _z
    if _z is None: _z = roll_height()
    return roll_pose(t * RN, _z(t * RN))
