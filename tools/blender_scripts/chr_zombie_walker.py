# md: SK_Zombie_Walker v4 - original infected walker (see log/blender/zombie_refs.md).
# Mid-stage infection: hunched, lopsided (swollen right arm), sunken face with cheekbones / slack jaw / broken teeth,
# fungal split on the left of the skull, blended belly and back growths with yellow-green glowing nodules,
# bone spurs from the shoulder blades, shirt rags + torn trousers. Humanoid rig, 21 bones, hunch baked into rest pose.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_zombie.py", encoding="utf-8").read())

cfg = {
    "name": "SK_Zombie_Walker", "seed": 11, "K": 1.0, "W": 1.0, "A": 1.08, "HS": 1.0,
    "budget": 17000, "head_budget": 5500, "gape": 12, "lip_tear": 0.35, "lid_droop": 0.15, "neck_r": 0.85, "adams_apple": True, "tex": 2048, "head_w": 1.0, "jaw_drop": 0.022, "cranium_back": 0.0, "brow": 1.15,
    "ears": (0.55, 1.0), "missing_teeth": 0.25, "hand_s": (1.0, 1.12), "claw_len": 0.016, "curl": 1.0, "muscle": 1.3,
    "arm_r": (1.0, 1.4), "forearm": 1.15, "belly_r": (0.15, 0.13), "ribs": 1.0, "wound_t": 0.38,
    "growths": [((0.05, -0.12, 1.06), 0.14, 0.05, 4), ((0.05, 0.1, 1.36), 0.1, 0.04, 4), ((-0.06, 0.1, 1.27), 0.08, 0.03, 3),
                ((-0.17, 0.04, 1.47), 0.08, 0.04, 3), ((-0.05, 0.05, 1.72), 0.04, 0.018, 2), ((-0.5, 0.03, 1.13), 0.06, 0.025, 2)],
    "spurs": [((0.09, 0.07, 1.42), (0.35, 1, 0.55), 0.12, 0.016), ((-0.09, 0.07, 1.42), (-0.35, 1, 0.55), 0.13, 0.017),
              ((0.1, 0.07, 1.34), (0.4, 1, 0.4), 0.08, 0.013), ((-0.1, 0.07, 1.34), (-0.4, 1, 0.4), 0.09, 0.013)],
    "cloth": [{"kind": KIND_CLOTH, "bones": ["Hips", "UpperLeg", "LowerLeg"], "hem": 0.42, "hem_tilt": 0.3, "top": 1.0,
               "hole_t": 0.48, "hole_f": 6.0, "seed": 1.0},
              {"kind": KIND_CLOTH2, "bones": ["Spine", "Chest", "Shoulder", "UpperArm"], "hem": 0.97, "top": 1.52,
               "hole_t": 0.08, "hole_f": 5.0, "seed": 4.0, "thick": 0.007}],
    "colors": {"skin_a": (0.2, 0.215, 0.16), "skin_b": (0.12, 0.13, 0.095), "bruise": (0.15, 0.085, 0.12),
               "flesh": (0.3, 0.04, 0.035), "fungus": (0.42, 0.37, 0.13), "glow": (0.75, 1.0, 0.1),
               "cloth": (0.06, 0.075, 0.1), "cloth2": (0.2, 0.18, 0.13), "bone": (0.52, 0.46, 0.31),
               "vein": (0.07, 0.05, 0.11), "bruise2": (0.22, 0.2, 0.06), "dirt": (0.05, 0.04, 0.03), "leather": (0.1, 0.065, 0.04)},
    "straps": [("Hips", 0.3, 0.035, 0.005)],
    "hunch": {"Spine": (18, 0, 0), "Chest": (22, 0, 4), "Neck": (-14, 0, 0), "Head": (-16, 0, 8),
              "LeftShoulder": (0, 0, -14), "RightShoulder": (0, 0, 18), "LeftUpperArm": (-14, 24, 0), "RightUpperArm": (-10, -16, 0),
              "LeftLowerArm": (-22, 0, 0), "RightLowerArm": (-14, 0, 0), "LeftUpperLeg": (-8, 0, 0), "RightUpperLeg": (-11, 0, 0),
              "LeftLowerLeg": (14, 0, 0), "RightLowerLeg": (17, 0, 0), "LeftFoot": (-6, 0, 0), "RightFoot": (-6, 0, 0)},
    "attack": {"Spine": (6, 0, 0), "Head": (-8, 0, -10), "LeftUpperArm": (-60, 0, 0), "RightUpperArm": (-45, 0, 0),
               "LeftLowerArm": (-15, 0, 0), "RightLowerArm": (-25, 0, 0)},
}
result = build_zombie(cfg)
