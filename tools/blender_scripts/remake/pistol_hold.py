# md remake: how the soldier's gloves hold the guns (exec'd). K = hand bone in gun space (barrel -Y, up +Z, origin at the top of the grip), any SM_Wpn_Pistol
# with a grip about 33 x 50 mm. Right: the closed glove's hollow is exactly that size. Left: the rifle's open C-grip, turned so the fingers wrap the front strap.
import bpy, math
from mathutils import Matrix, Vector
RX90 = Matrix.Rotation(math.pi / 2, 4, 'X')                            # imported gun node -> Blender axes
def _k(m): M = Matrix([*m, (0, 0, 0, 1)]); q = M.to_quaternion().normalized(); r = q.to_matrix().to_4x4(); r.translation = M.translation; return r
KRPC = _k(((.68622, 0, -.72739, -.035), (.12306, -.98558, .1161, .09935), (-.71691, -.16918, -.67633, -.02908)))   # the hold the pistol clips were solved for
# the hold sockets (KRP, KLC): the pistol sits 12 mm higher and 9 mm further forward in the same closed glove: the skin between thumb and index finger stays under the slide and the index finger stays behind the front of the trigger guard. The clips (hands) do not change.
KRP = Matrix.Translation((0, .009, -.012)) @ KRPC
# KRO: the old sockets (all three sets), about 6 cm beside the hand. The shipped clips were posed for it, so anim_export.py re-solves the right arm of the ones still carried.
KRO = _k(((.498168, .574988, -.649012, -.143693), (.768928, -.638877, .024203, .092375), (-.400722, -.511101, -.760393, .028899)))
# long guns: the same closed glove 14 mm lower, so the index finger lies inside the trigger guard under the receiver (checked on all six guns)
KRG = _k(((.68622, 0, -.72739, -.035), (.12306, -.98558, .1161, .0975), (-.71691, -.16918, -.67633, -.043)))
KRS = _k(((.68622, 0, -.72739, -.034), (.12306, -.98558, .1161, .0975), (-.71691, -.16918, -.67633, -.043)))
KLP = _k(((.73895, -.21714, .63781, .05946), (-.25873, -.96552, -.02894, .09692), (.6221, -.14363, -.76965, -.03392)))
# closed left glove (SK_Player_Soldier_GloveL_Closed_*): the exact mirror of the right pistol hold; both hand bones are mirror images at rest
KLC = Matrix.Diagonal((-1, 1, 1, 1)) @ KRP @ Matrix.Diagonal((-1, 1, 1, 1))
KLCC = Matrix.Diagonal((-1, 1, 1, 1)) @ KRPC @ Matrix.Diagonal((-1, 1, 1, 1))
# SMG: the open left glove around the vertical foregrip (KLP moved onto it, then turned about the round grip so the wrist stays straighter)
def smg_left(turn, x=0., y=-.143, z=-.075): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Translation((0, -.030, .06)) @ KLP
KLS = smg_left(-38)
