# md remake: first-person arm bones from the hand (exec'd). The hands, fingers, gun and magazine move exactly as in the shipped clips; only UpperArm and
# LowerArm are re-solved: the forearm leaves the hand nearly straight (soft limit on the wrist) and leans to a natural elbow, it rolls with the hand (no twist
# in the cuff), and the upper arm follows without twist. The shoulder is always behind the camera, so it may float (UpperArm location is keyed).
E0 = {"Left": Vector((.34, .06, -.46)), "Right": Vector((-.34, .22, -.46))}; S0 = {"Left": Vector((.20, .30, -.24)), "Right": Vector((-.24, .46, -.26))}
A_L1, A_L2 = .32, .30; WM = {"Left": 46., "Right": 32.}                                 # softest limit of the wrist bend: the bellows cuff on the left takes more, which keeps the elbow below the view
def sq(Y, X, p):
    Y = Y.normalized(); X = (X - Y * X.dot(Y)).normalized(); M = Matrix((X, Y, X.cross(Y))).transposed().to_4x4(); M.translation = p; return M
def solve_arm(sd, Mh):
    W = Mh.translation; hy = Mh.to_3x3().col[1].normalized(); hx = Mh.to_3x3().col[0]; b = -hy; d = (E0[sd] - W).normalized(); th = math.degrees(b.angle(d)); WMAX = WM[sd]; lim = WMAX * math.tanh(th / WMAX) if th > 1e-3 else 0; ax = b.cross(d)
    e = Matrix.Rotation(math.radians(lim), 3, ax.normalized()) @ b if ax.length > 1e-6 else b; E = W + e * A_L2; f = -e; R = hy.rotation_difference(f).to_matrix(); Fm = sq(f, R @ hx, E); u = (S0[sd] - E).normalized(); H = E + u * A_L1; R2 = f.rotation_difference(-u).to_matrix(); Um = sq(-u, R2 @ Fm.to_3x3().col[0], H)
    return Um, Fm, lim, math.degrees((-u).angle(f))
