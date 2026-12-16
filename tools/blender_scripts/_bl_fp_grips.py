# md: hand placements on every weapon, shared by the first-person arms (chr_fp_arms.py) and the weapon builds
# (Socket_Grip_R / Socket_Grip_L empties). Weapon space = final (scaled) SM_Wpn_* space: origin at the top of the pistol
# grip, barrel along -Y, up +Z, +X = the gun's left side.
# A hand frame = the FP hand bone (wrist pivot): Y along the hand toward the knuckles, Z = back of the hand,
# X = Y x Z. frame(palm, y, z) places the hand so its palm surface centre (PALM, hand space) sits on `palm`.
from mathutils import Vector, Matrix

PALM = Vector((0.0, 0.05, -0.02))


def hand_frame(palm, y, z):
    Y = Vector(y).normalized()
    Z = Vector(z); Z = (Z - Y * Z.dot(Y)).normalized()
    X = Y.cross(Z)
    M = Matrix((X, Y, Z)).transposed().to_4x4()
    M.translation = Vector(palm) - M.to_3x3() @ PALM
    return M


# right hand: palm on the right side of the pistol grip, knuckles at the front strap, index finger at trigger height
GRIP_R = hand_frame((-0.021, 0.026, -0.064), (0.0, -0.97, -0.25), (-1.0, 0.0, 0.05))

# left hand per weapon (support)
GRIP_L = {
    # palm up under the handguard, forward of the magazine; fingers wrap the right side, thumb on the left
    "SM_Wpn_AssaultRifle": hand_frame((0.0, -0.36, -0.031), (-0.42, -0.88, 0.12), (0.0, 0.0, -1.0)),
    # wraps the vertical fore-grip from the left like a pistol grip, thumb on top
    "SM_Wpn_SMG": hand_frame((0.02, -0.14, -0.088), (0.0, -0.97, -0.2), (1.0, 0.0, 0.0)),
    # palm up on the ribbed pump
    "SM_Wpn_Shotgun": hand_frame((0.0, -0.37, -0.02), (-0.42, -0.88, 0.12), (0.0, 0.0, -1.0)),
    # support hand cups the firing hand on the left side of the grip
    "SM_Wpn_Pistol": hand_frame((0.034, 0.004, -0.07), (0.15, -0.8, -0.58), (1.0, 0.1, 0.25)),
    "SM_Wpn_Sniper": hand_frame((0.0, -0.36, -0.028), (-0.42, -0.88, 0.12), (0.0, 0.0, -1.0)),
    "SM_Wpn_LMG": hand_frame((0.0, -0.33, 0.0), (-0.42, -0.88, 0.12), (0.0, 0.0, -1.0)),
    "SM_Wpn_EnergyRifle": hand_frame((0.0, -0.19, -0.058), (-0.42, -0.88, 0.12), (0.0, 0.0, -1.0)),
}
