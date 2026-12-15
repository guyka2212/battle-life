# md: SK_Zombie_Tank v4 - original late-stage infected brute (see log/blender/zombie_refs.md).
# About 2.2 m tall, huge upper body with a small wide skull sunk between the traps and a heavy brow, massive right arm,
# back armoured with fungal chitin scales, scavenged bent scrap-metal plates (layered, riveted, dented, rust on edges)
# strapped on with leather belts, chains slung across the chest, bent ribbed rebar driven through the back,
# heavy cracked boots with rubber soles, orange glowing pustules as weak-point cues, torn shorts. Humanoid rig, 21 bones.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_zombie.py", encoding="utf-8").read())

M, C_ = KIND_METAL, KIND_CHITIN
cfg = {
    "name": "SK_Zombie_Tank", "seed": 37, "K": 1.22, "W": 1.5, "A": 1.18, "HS": 0.92, "neck_drop": 0.03, "subd": 3,
    "budget": 24000, "head_budget": 5000, "gape": 9, "mouth_w": 0.03, "lip_tear": 0.2, "lid_droop": 0.3, "tendon": 1.4, "profile_pitch": 24, "tex": 2048, "emit_strength": 6.0,
    "head_w": 1.25, "cranium_back": -0.01, "jaw_drop": 0.004, "brow": 1.7, "ears": (1.0, 0.8), "missing_teeth": 0.15,
    "hand_s": (1.25, 1.45), "finger_len": 0.95, "finger_r": 1.45, "claw_len": 0.018, "curl": 1.35, "foot_s": 1.2, "toes": False, "boots": True,
    "torso_r": 1.75, "upc_r": 1.6, "belly_r": (0.2, 0.18), "arm_r": (2.1, 2.6), "forearm": 1.3, "leg_r": 2.2, "calf": 1.05,
    "neck_r": 1.8, "ribs": 0.0, "wound_t": 0.42, "nodule": 1.6, "muscle": 1.6, "bicep": 1.1,
    "muscles": [((0.1, 0.05, 1.5), 0.13, 0.045), ((-0.1, 0.05, 1.5), 0.13, 0.045),
                ((0.08, -0.1, 1.35), 0.1, 0.03), ((-0.08, -0.1, 1.35), 0.1, 0.03)],
    "growths": [((0.0, 0.14, 1.3), 0.2, 0.07, 6), ((0.25, 0.05, 1.47), 0.12, 0.05, 4), ((-0.05, -0.15, 1.05), 0.15, 0.06, 4),
                ((-0.55, 0.04, 1.1), 0.1, 0.04, 3)],
    # (pos, w, h, thick, spin, kind, nu, nv, gap, dent, rivets)
    "plates": [((0.08, 0.16, 1.4), 0.3, 0.24, 0.022, 10, C_, 7, 6, 0.003, 0.004, False),
               ((-0.1, 0.16, 1.24), 0.28, 0.22, 0.022, -15, C_, 7, 6, 0.003, 0.004, False),
               ((0.02, 0.15, 1.08), 0.26, 0.2, 0.02, 5, C_, 7, 6, 0.003, 0.004, False),
               ((0.27, 0.06, 1.52), 0.22, 0.2, 0.02, 30, C_, 6, 6, 0.003, 0.004, False),
               ((-0.12, 0.14, 1.45), 0.22, 0.2, 0.02, 40, C_, 6, 6, 0.003, 0.004, False),
               ((0.16, 0.14, 1.18), 0.2, 0.18, 0.018, -30, C_, 6, 6, 0.003, 0.004, False),
               # scrap armour: chest plate in two layers, right pauldron in three bent layers, left bracer, thigh plate
               ((-0.04, -0.13, 1.36), 0.27, 0.2, 0.008, 8, M, 9, 7, 0.006, 0.008, True),
               ((0.05, -0.13, 1.27), 0.2, 0.13, 0.008, -6, M, 8, 6, 0.016, 0.006, True),
               ((-0.33, 0.0, 1.55), 0.2, 0.17, 0.008, -20, M, 8, 7, 0.006, 0.007, True),
               ((-0.36, 0.0, 1.47), 0.19, 0.12, 0.008, -24, M, 8, 6, 0.016, 0.006, True),
               ((-0.4, 0.0, 1.4), 0.17, 0.1, 0.008, -28, M, 7, 5, 0.026, 0.006, True),
               ((0.5, 0.0, 1.1), 0.12, 0.2, 0.007, 75, M, 6, 8, 0.006, 0.006, True),
               ((0.13, -0.08, 0.72), 0.13, 0.2, 0.007, 0, M, 6, 8, 0.008, 0.007, True)],
    # (bone, t, width, thickness)
    "straps": [("Chest", 0.45, 0.04, 0.006), ("RightUpperArm", 0.25, 0.035, 0.006), ("LeftLowerArm", 0.55, 0.03, 0.005),
               ("LeftUpperLeg", 0.55, 0.035, 0.005), ("LeftLowerLeg", 0.62, 0.03, 0.005), ("RightLowerLeg", 0.62, 0.03, 0.005)],
    # (from, to, link length, wire radius, sag)
    "chains": [((0.2, -0.1, 1.56), (-0.24, -0.15, 1.02), 0.046, 0.0065, 0.0),
               ((-0.18, 0.12, 1.56), (0.22, 0.15, 1.0), 0.046, 0.0065, 0.0)],
    # (pos, dir1, len1, dir2, len2, radius) bent ribbed bars
    "rebar": [((0.05, 0.16, 1.4), (0.5, 1, 0.3), 0.28, (1, 0.3, -0.4), 0.12, 0.008),
              ((-0.08, 0.15, 1.3), (-0.4, 1, 0.3), 0.26, (-1, 0.5, 0.2), 0.12, 0.008),
              ((0.0, 0.16, 1.18), (0.05, 1, -0.2), 0.2, (0.1, 0.4, -1), 0.1, 0.007)],
    "spurs": [((0.12, 0.08, 1.5), (0.3, 0.6, 1), 0.12, 0.02), ((-0.14, 0.08, 1.48), (-0.3, 0.6, 1), 0.14, 0.022)],
    "cloth": [{"kind": KIND_CLOTH, "bones": ["Hips", "UpperLeg"], "hem": 0.58, "hem_tilt": 0.2, "top": 1.02,
               "hole_t": 0.55, "hole_f": 5.0, "seed": 3.0, "thick": 0.014},
              {"kind": KIND_LEATHER, "bones": ["LowerLeg", "Foot", "Toes"], "hem": -0.2, "top": 0.34, "hem_jag": 0.03,
               "hole_t": 0.62, "hole_f": 11.0, "seed": 9.0, "thick": 0.012}],
    "colors": {"skin_a": (0.18, 0.13, 0.12), "skin_b": (0.1, 0.08, 0.08), "bruise": (0.2, 0.06, 0.07),
               "flesh": (0.3, 0.04, 0.03), "fungus": (0.36, 0.3, 0.2), "glow": (1.0, 0.42, 0.04),
               "cloth": (0.11, 0.09, 0.06), "cloth2": (0.1, 0.1, 0.1), "bone": (0.5, 0.44, 0.32),
               "metal": (0.32, 0.33, 0.35), "rust": (0.28, 0.1, 0.035), "leather": (0.075, 0.05, 0.035),
               "vein": (0.1, 0.04, 0.06), "bruise2": (0.22, 0.15, 0.06), "dirt": (0.05, 0.04, 0.03)},
    "hunch": {"Spine": (8, 0, 0), "Chest": (14, 0, 0), "Neck": (-4, 0, 0), "Head": (-10, 0, 0),
              "LeftShoulder": (0, 0, -12), "RightShoulder": (0, 0, 12), "LeftUpperArm": (-10, 10, 0), "RightUpperArm": (-12, -6, 0),
              "LeftLowerArm": (-20, 0, 0), "RightLowerArm": (-15, 0, 0), "LeftUpperLeg": (-8, 0, -6), "RightUpperLeg": (-8, 0, 6),
              "LeftLowerLeg": (14, 0, 0), "RightLowerLeg": (14, 0, 0), "LeftFoot": (-6, 0, 0), "RightFoot": (-6, 0, 0)},
    "attack": {"Spine": (-8, 0, 0), "Chest": (-6, 0, 0), "Head": (-10, 0, 0), "LeftUpperArm": (-120, 0, 0), "RightUpperArm": (-130, 0, 0),
               "LeftLowerArm": (-30, 0, 0), "RightLowerArm": (-30, 0, 0)},
}
result = build_zombie(cfg)
