# md: Colossus hitbox suggestion (exec'd after colossus_motion.py). Rest pose, metres: x its left, y backwards (front is negative), z up. Tested by colossus_shots.py
def _cap(name, bone, a, b, r, dmg, **k): return dict(name=name, bone=bone, shape="capsule", start=np.round(np.array(a, float), 2).tolist(), end=np.round(np.array(b, float), 2).tolist(), radius=r, damage=dmg, **k)
def _sph(name, bone, c, r, dmg, **k): return dict(name=name, bone=bone, shape="sphere", centre=[round(float(x), 2) for x in c], radius=r, damage=dmg, **k)
HITB = [_sph("Boils side", "Shoulder_R", (-.73, .36, 3.64), .42, 2.0), _sph("Boils hip", "Hip_L", (.56, .96, 2.93), .28, 2.0), _sph("Boils belly", "Spine", (.01, .53, 2.36), .30, 2.0),
        dict(name="Worms", bone="Worm1_01..Worm5_10", shape="capsule per 2 bones", radius=.10, damage=1.5, note="only the part outside the skull"),
        _cap("Mask", "Head", HW(0, 0, .15), HW(0, 0, 1.30), .38, .5), _cap("Jaw left", "Jaw", JC[0], JC[2], .11, .5), _cap("Jaw right", "Jaw", JC[6], JC[4], .11, .5), _cap("Chin", "Jaw", JC[2], JC[4], .12, .5),
        _cap("Body", "Chest", (0, -.70, 3.35), (0, .1, 3.45), .88, 1.0), _cap("Hump", "Spine", (.12, -.1, 3.95), (.12, .6, 3.75), .52, 1.0), _cap("Hips", "Pelvis", (0, .7, 3.0), (0, 1.5, 2.95), .48, 1.0)]
for _s in (1, -1):
    _x = LR[_s]
    HITB += [_cap("FrontUpper_" + _x, "FrontUpper_" + _x, SH[_s], EL[_s], .26, .7), _cap("FrontLower_" + _x, "FrontLower_" + _x, EL[_s], WR[_s], .20, .7), _cap("HindUpper_" + _x, "HindUpper_" + _x, HP[_s], KN[_s], .23, .7), _cap("HindLower_" + _x, "HindLower_" + _x, KN[_s], AN[_s], .15, .7)]
    for _h, _w, _r, _f in (("Hand_", WR, .17, .085), ("Foot_", AN, .14, .075)):
        HITB.append(_cap(_h + _x, _h + _x, _w[_s], PALM[_h + _x], _r, .6))
        for _i, _c in enumerate(DIG[_h + _x]): HITB += [_cap("%s%s finger %d %s" % (_h, _x, _i + 1, w), "%s%s_Digit%d_%d" % (_h, _x, _i + 1, k), p, q, _f, .6) for w, k, p, q in (("upper", 1, _c[0], _c[1]), ("lower", 2, _c[1], _c[3]))]
HIT_RULE = "a shot goes through all hitboxes on its line until 0.6 m behind the first one it touches, and counts once, with the highest damage among them. The boils sit half inside the body and thigh boxes, so taking only the first box would swallow most weak-spot hits"
