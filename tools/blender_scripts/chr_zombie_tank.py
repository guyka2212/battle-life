# md: SK_Zombie_Tank - original late-stage infected brute (see log/blender/zombie_refs.md).
# About 2.2 m tall, huge upper body with a small head sunk between the traps, massive right arm, back armoured with
# fungal chitin plates and growths, scavenged scrap-metal plates bolted on (chest, right pauldron, left bracer, thigh),
# rebar stuck through the back, orange glowing pustules as weak-point cues, torn shorts. Humanoid rig, 21 bones.
D = r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/"
exec(open(D + "_bl_common.py", encoding="utf-8").read())
exec(open(D + "_bl_zombie.py", encoding="utf-8").read())

cfg = {
    "name": "SK_Zombie_Tank", "seed": 37, "K": 1.22, "W": 1.5, "A": 1.18, "HS": 1.0, "neck_drop": 0.03, "subd": 3, "decimate": 0.62,
    "torso_r": 1.75, "upc_r": 1.6, "belly_r": (0.2, 0.18), "arm_r": (2.1, 2.6), "forearm": 1.3, "leg_r": 2.2,
    "neck_r": 1.8, "claw": 0.55, "ribs": 0.0, "wound_t": 0.42, "nodule": 1.6, "tex": 2048, "emit_strength": 6.0,
    "muscles": [((0.1, 0.05, 1.5), 0.13, 0.045), ((-0.1, 0.05, 1.5), 0.13, 0.045),
                ((0.08, -0.1, 1.35), 0.1, 0.03), ((-0.08, -0.1, 1.35), 0.1, 0.03)],
    "growths": [((0.0, 0.14, 1.3), 0.2, 0.07, 6), ((0.25, 0.05, 1.47), 0.12, 0.05, 4), ((-0.05, -0.15, 1.05), 0.15, 0.06, 4),
                ((-0.55, 0.04, 1.1), 0.1, 0.04, 3)],
    "plates": [((0.08, 0.16, 1.4), (0.3, 0.24, 0.05), KIND_CHITIN, 10), ((-0.1, 0.16, 1.24), (0.28, 0.22, 0.05), KIND_CHITIN, -15),
               ((0.02, 0.15, 1.08), (0.26, 0.2, 0.045), KIND_CHITIN, 5), ((0.27, 0.06, 1.52), (0.22, 0.2, 0.045), KIND_CHITIN, 30),
               ((-0.12, 0.14, 1.45), (0.22, 0.2, 0.045), KIND_CHITIN, 40), ((0.16, 0.14, 1.18), (0.2, 0.18, 0.04), KIND_CHITIN, -30),
               ((-0.06, -0.13, 1.33), (0.26, 0.2, 0.03), KIND_METAL, 8), ((-0.3, 0.0, 1.5), (0.18, 0.16, 0.03), KIND_METAL, -20),
               ((0.5, 0.0, 1.1), (0.12, 0.2, 0.03), KIND_METAL, 75), ((0.13, -0.08, 0.72), (0.13, 0.2, 0.025), KIND_METAL, 0)],
    "rebar": [((0.05, 0.16, 1.4), (0.3, 1, 0.6), 0.35, 0.008), ((-0.08, 0.15, 1.3), (-0.4, 1, 0.3), 0.3, 0.008)],
    "spurs": [((0.12, 0.08, 1.5), (0.3, 0.6, 1), 0.12, 0.02), ((-0.14, 0.08, 1.48), (-0.3, 0.6, 1), 0.14, 0.022)],
    "cloth": [{"kind": KIND_CLOTH, "bones": ["Hips", "UpperLeg"], "hem": 0.58, "hem_tilt": 0.2, "top": 1.02,
               "hole_t": 0.55, "hole_f": 5.0, "seed": 3.0, "thick": 0.014}],
    "colors": {"skin_a": (0.18, 0.13, 0.12), "skin_b": (0.1, 0.08, 0.08), "bruise": (0.2, 0.06, 0.07),
               "flesh": (0.3, 0.04, 0.03), "fungus": (0.36, 0.3, 0.2), "glow": (1.0, 0.42, 0.04),
               "cloth": (0.11, 0.09, 0.06), "cloth2": (0.1, 0.1, 0.1), "bone": (0.5, 0.44, 0.32),
               "metal": (0.3, 0.31, 0.33), "rust": (0.26, 0.1, 0.04)},
    "hunch": {"Spine": (8, 0, 0), "Chest": (14, 0, 0), "Neck": (16, 0, 0), "Head": (-30, 0, 0),
              "LeftShoulder": (0, 0, -12), "RightShoulder": (0, 0, 12), "LeftUpperArm": (-10, 10, 0), "RightUpperArm": (-12, -6, 0),
              "LeftLowerArm": (-20, 0, 0), "RightLowerArm": (-15, 0, 0), "LeftUpperLeg": (-8, 0, -6), "RightUpperLeg": (-8, 0, 6),
              "LeftLowerLeg": (14, 0, 0), "RightLowerLeg": (14, 0, 0), "LeftFoot": (-6, 0, 0), "RightFoot": (-6, 0, 0)},
    "attack": {"Spine": (-8, 0, 0), "Chest": (-6, 0, 0), "Head": (-10, 0, 0), "LeftUpperArm": (-120, 0, 0), "RightUpperArm": (-130, 0, 0),
               "LeftLowerArm": (-30, 0, 0), "RightLowerArm": (-30, 0, 0)},
}
result = build_zombie(cfg)
