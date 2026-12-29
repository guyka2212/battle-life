# md: Brood hitbox suggestion (exec'd after brood_motion.py). Written in the modelled pose, stored in the rest pose of the file (= the stance): x its left, y backwards (front is negative), z up
RST = {n: RN[n] @ np.linalg.inv(RM[n]) for n in NB}; _r = lambda bone, p: [round(float(x), 2) for x in ap(RST[bone], p)]
def _cap(name, bone, a, b, r, dmg, **k): return dict(name=name, bone=bone, shape="capsule", start=_r(bone, a), end=_r(bone, b), radius=r, damage=dmg, **k)
def _sph(name, bone, c, r, dmg, **k): return dict(name=name, bone=bone, shape="sphere", centre=_r(bone, c), radius=r, damage=dmg, **k)
HITB = [_cap("Boils sac front", "Sac_1", (0, 1.02, 1.17), (0, 1.25, 1.18), .54, 2.0), _cap("Boils sac back", "Sac_2", (0, 1.38, 1.17), (0, 1.58, 1.13), .52, 2.0),
        _cap("Skull", "Head", (0, -.42, 2.12), (0, -.44, 2.36), .22, 1.5), _cap("Jaw", "Jaw", (0, -.46, 2.08), (0, -.58, 1.95), .12, 1.5),
        _cap("Chest", "Chest", (-.30, .02, 1.86), (.30, .02, 1.84), .40, 1.0), _cap("Belly", "Spine", (0, -.10, 1.36), (0, -.14, 1.55), .54, 1.0), _cap("Hips", "Hips", (0, -.08, 1.14), (0, .60, 1.12), .43, 1.0)]
for _x in "RL":
    _a, _b, _c = SHO[_x], ELB[_x], WRI[_x]; _p = np.mean([d[1] for d in DG[_x]], 0); _f = _x == "R"
    HITB += [_cap("UpperArm_" + _x, "UpperArm_" + _x, _a, _b, .23 if _f else .14, .7), _cap("LowerArm_" + _x, "LowerArm_" + _x, _b, _c, .23 if _f else .10, .7), _cap("Hand_" + _x, "Hand_" + _x, _c, _p, .20 if _f else .10, .7)]
_m = len(BLD) // 2; HITB += [_cap("Blade lower", "Blade_L", BLD[0], BLD[_m], .13, .5, note="bone, mostly to stop shots; may be left out"), _cap("Blade upper", "Blade_L", BLD[_m], BLD[-1], .13, .5, note="as above")]
for _n, (_a, _b, _c, _e) in LEGS.items(): HITB += [_cap("Leg_%s upper" % _n, "Leg_%s_1" % _n, _a, _b, .13, .7), _cap("Leg_%s lower" % _n, "Leg_%s_2" % _n, _b, _c, .09, .7), _cap("Leg_%s spike" % _n, "Leg_%s_3" % _n, _c, np.array(_e) + (0, 0, .05), .06, .7)]
HIT_RULE = "a shot goes through all hitboxes on its line until 0.5 m behind the first one it touches, and counts once, with the highest damage among them. The hind legs stand in front of the sac from the side, so taking only the first box would swallow many good shots"
