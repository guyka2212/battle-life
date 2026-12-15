# md: SK_Zombie_Runner v4 - original fresh-stage infected (see log/blender/zombie_refs.md).
# Lean and long-limbed, sprinter crouch baked into the rest pose, split hanging jaw, exposed rib wounds,
# torn red hoodie (sleeves ripped off) and trousers ripped above one knee, bone breaking out of the right elbow,
# small grey-white fungal cluster on the left of the neck with teal glowing nodules. Humanoid rig, 21 bones.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_zombie.py", encoding="utf-8").read())

cfg = {
    "name": "SK_Zombie_Runner", "seed": 23, "K": 1.03, "W": 0.9, "A": 1.12, "HS": 0.97, "budget": 16500, "head_budget": 5500, "gape": 30, "mouth_w": 0.026, "lip_tear": 0.4, "lid_droop": 0.0, "neck_r": 0.82,
    "scalp_wound": ((0.035, -0.005, 0.15), 0.026), "tex": 2048,
    "head_w": 0.86, "cranium_back": 0.035, "jaw_drop": 0.026, "brow": 0.8, "ears": (1.0, 0.7), "missing_teeth": 0.3,
    "hand_s": (1.0, 1.0), "finger_len": 1.18, "claw_len": 0.026, "curl": 1.25, "muscle": 0.8, "calf": 0.9,
    "torso_r": 0.85, "arm_r": (0.82, 0.85), "leg_r": 0.85, "belly_r": (0.13, 0.095), "upc_r": 1.0,
    "ribs": 1.8, "wound_t": 0.3, "wound_f": 3.6, "jaw": (0, -0.085, -0.04), "claw": 1.25,
    "growths": [((0.07, -0.01, 1.55), 0.065, 0.03, 4), ((-0.08, 0.09, 1.4), 0.05, 0.02, 2)],
    "spurs": [((-0.43, 0.06, 1.21), (-0.3, 0.8, 0.5), 0.09, 0.013)],
    "cloth": [{"kind": KIND_CLOTH2, "bones": ["Spine", "Chest", "Shoulder", "Hips"], "hem": 0.95, "top": 1.53,
               "hole_t": 0.32, "hole_f": 5.5, "seed": 7.0, "thick": 0.008},
              {"kind": KIND_CLOTH, "bones": ["Hips", "UpperLeg", "LowerLeg"], "hem": 0.3, "hem_tilt": -0.9,
               "top": 0.99, "hole_t": 0.42, "hole_f": 6.5, "seed": 2.0},
              {"kind": KIND_LEATHER, "bones": ["RightFoot", "RightToes"], "hem": -0.1, "top": 0.13, "hem_jag": 0.02,
               "hole_t": 0.55, "hole_f": 14.0, "seed": 5.0, "thick": 0.009, "cut_y": -0.118}],
    "colors": {"skin_a": (0.25, 0.22, 0.2), "skin_b": (0.15, 0.13, 0.12), "bruise": (0.17, 0.08, 0.11),
               "flesh": (0.32, 0.035, 0.03), "fungus": (0.33, 0.34, 0.3), "glow": (0.05, 1.0, 0.8),
               "cloth": (0.07, 0.07, 0.065), "cloth2": (0.26, 0.04, 0.035), "bone": (0.55, 0.5, 0.36),
               "vein": (0.12, 0.05, 0.12), "bruise2": (0.24, 0.16, 0.08), "dirt": (0.05, 0.04, 0.035), "leather": (0.36, 0.34, 0.3)},
    "hunch": {"Spine": (16, 0, 0), "Chest": (18, 0, -4), "Neck": (-14, 0, 0), "Head": (-16, 0, -6),
              "LeftShoulder": (0, 0, -8), "RightShoulder": (0, 0, 8), "LeftUpperArm": (14, 26, 0), "RightUpperArm": (8, -26, 0),
              "LeftLowerArm": (-32, 0, 0), "RightLowerArm": (-28, 0, 0), "LeftUpperLeg": (-18, 0, 0), "RightUpperLeg": (-12, 0, 0),
              "LeftLowerLeg": (28, 0, 0), "RightLowerLeg": (22, 0, 0), "LeftFoot": (-10, 0, 0), "RightFoot": (-10, 0, 0)},
    "attack": {"Spine": (10, 0, 0), "Head": (-12, 0, 8), "LeftUpperArm": (-80, 0, 0), "RightUpperArm": (-70, 0, 0),
               "LeftLowerArm": (-10, 0, 0), "RightLowerArm": (-20, 0, 0), "LeftUpperLeg": (-25, 0, 0), "RightLowerLeg": (30, 0, 0)},
}
result = build_zombie(cfg)
