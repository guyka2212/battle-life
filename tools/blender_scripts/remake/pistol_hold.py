# md remake: how the soldier's two gloves hold a pistol (exec'd). K = hand bone in gun space (barrel -Y, up +Z, origin at the top of the grip), any SM_Wpn_Pistol
# with a grip about 33 x 50 mm. Right: the closed glove's hollow is exactly that size. Left: the rifle's open C-grip, turned so the fingers wrap the front strap.
import bpy, math
from mathutils import Matrix, Vector
RX90 = Matrix.Rotation(math.pi / 2, 4, 'X')                            # imported gun node -> Blender axes
def _k(m): M = Matrix([*m, (0, 0, 0, 1)]); q = M.to_quaternion().normalized(); r = q.to_matrix().to_4x4(); r.translation = M.translation; return r
KRP = _k(((.68622, 0, -.72739, -.035), (.12306, -.98558, .1161, .09935), (-.71691, -.16918, -.67633, -.02908)))
KLP = _k(((.73895, -.21714, .63781, .05946), (-.25873, -.96552, -.02894, .09692), (.6221, -.14363, -.76965, -.03392)))
