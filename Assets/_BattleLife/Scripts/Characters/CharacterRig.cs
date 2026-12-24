using System.Collections.Generic;
using BattleLife.Lobby;
using UnityEngine;

namespace BattleLife.Characters
{
    /// <summary>Helpers shared by the in-match <see cref="CharacterAnimator"/> and the main-menu diorama:
    /// bone lookup, the upper-body mask the fire layer uses, skins on md's soldier and the crouch posed
    /// over the clips through the humanoid muscles.</summary>
    public static class CharacterRig
    {
        public static Transform FindDeep(Transform t, string name)
        {
            if (t.name == name) return t;
            foreach (Transform c in t) { var f = FindDeep(c, name); if (f) return f; }
            return null;
        }

        /// md's rifle mount: the exact placement the clips were solved with.
        public static Transform RifleSocket(Transform model) => WeaponSocket(model, "Rifle");

        /// md's hold socket for a clip set (Socket_Weapon_R_Rifle / _Pistol / _Smg), else the plain right-hand socket.
        public static Transform WeaponSocket(Transform model, string set) =>
            FindDeep(model, "Socket_Weapon_R_" + set) ?? FindDeep(model, "Socket_Weapon_R_Rifle") ?? FindDeep(model, "Socket_Weapon_R");

        static AvatarMask _upper;
        /// Everything above the hips: the fire layer moves arms, spine and head while the legs keep walking.
        public static AvatarMask UpperBodyMask()
        {
            if (_upper) return _upper;
            _upper = new AvatarMask();
            for (var p = AvatarMaskBodyPart.Root; p < AvatarMaskBodyPart.LastBodyPart; p++)
                _upper.SetHumanoidBodyPartActive(p, p is not (AvatarMaskBodyPart.Root or AvatarMaskBodyPart.LeftLeg or AvatarMaskBodyPart.RightLeg
                    or AvatarMaskBodyPart.LeftFootIK or AvatarMaskBodyPart.RightFootIK));
            return _upper;
        }

        /// LODGroup screen heights for md's soldier LOD0, LOD1, LOD2 (a single-mesh character uses the last).
        public static readonly float[] LodHeights = { 0.25f, 0.08f, 0.012f };

        /// Which LOD a soldier renderer belongs to from md's names ("..._LOD0".."..._LOD2"; the crest rides with
        /// LOD0), or -1 when it is not part of a LOD chain. Holds for the one-piece soldier and for the remade one
        /// split into parts ("SP_<part>_LOD1").
        public static int LodLevel(string rendererName)
        {
            if (string.IsNullOrEmpty(rendererName)) return -1;
            if (rendererName.EndsWith("Crest")) return 0;
            for (int i = 0; i < LodHeights.Length; i++)
                if (rendererName.EndsWith("LOD" + i)) return i;
            return -1;
        }

        /// Puts a character skin on md's soldier. lodsOnly0: just LOD0 (+ crest) active, as in the lobby
        /// close-up; otherwise every LOD keeps its renderer for a LODGroup to pick from.
        /// Left hand onto the gun's Socket_Grip_L after everything else posed the arm (in-match bodies and the lobby):
        /// clavicle reach, two-bone IK, then the socket's rotation on remade guns. Returns the distance left.
        public static float GripLeftHand(Animator anim, Transform grip, bool rotate, float weight, Vector3 hint)
        {
            if (!anim || !grip || weight <= 0f) return -1f;
            var clav = anim.GetBoneTransform(HumanBodyBones.LeftShoulder);
            var upper = anim.GetBoneTransform(HumanBodyBones.LeftUpperArm);
            var lower = anim.GetBoneTransform(HumanBodyBones.LeftLowerArm);
            var hand = anim.GetBoneTransform(HumanBodyBones.LeftHand);
            return GripLeftHand(clav, upper, lower, hand, grip, rotate, weight, hint);
        }

        public static float GripLeftHand(Transform clav, Transform upper, Transform lower, Transform hand, Transform grip, bool rotate, float weight, Vector3 hint)
        {
            if (!upper || !lower || !hand || !grip || weight <= 0f) return -1f;
            CharacterAnimMath.ReachWithClavicle(clav, upper, lower, hand, grip.position, 30f * Mathf.Clamp01(weight));   // eases in and out with the IK (roll)
            float left = CharacterAnimMath.SolveTwoBone(upper, lower, hand, grip.position, weight, hint);
            if (rotate) hand.rotation = CharacterAnimMath.GripHandRotation(hand.rotation, grip.rotation, true, weight);
            return left;
        }

        /// LOD0 draws `shadow` while hidden (shadow-only), `full` otherwise. Needs both meshes; same skeleton assumed.
        public static void SetShadowBody(SkinnedMeshRenderer lod0, Mesh full, Mesh shadow, bool hidden)
        {
            if (!lod0 || !full || !shadow) return;
            var want = hidden ? shadow : full;
            if (lod0.sharedMesh != want) lod0.sharedMesh = want;
        }

        /// Each "X_LOD0" renderer with the mesh of its own "X_LOD1" (body, open glove, closed glove).
        public static List<(SkinnedMeshRenderer lod0, Mesh full, Mesh shadow)> ShadowPairs(SkinnedMeshRenderer[] renderers)
        {
            var list = new List<(SkinnedMeshRenderer, Mesh, Mesh)>();
            foreach (var r in renderers)
            {
                if (!r || !r.name.EndsWith("_LOD0")) continue;
                string stem = r.name.Substring(0, r.name.Length - 5);
                var lod1 = System.Array.Find(renderers, x => x && x.name == stem + "_LOD1");
                if (lod1 && r.sharedMesh && lod1.sharedMesh) list.Add((r, r.sharedMesh, lod1.sharedMesh));
            }
            return list;
        }

        public static void ApplySoldierSkin(GameObject model, LobbyAssets.Skin skin, bool lod0Only, Material overrideMaterial = null)
        {
            var mat = overrideMaterial ? overrideMaterial : skin?.material;
            foreach (var r in model.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                bool crest = r.name.EndsWith("Crest");
                bool lod = r.name.Contains("_LOD");
                bool on = crest ? skin != null && skin.showCrest : !lod0Only || !lod || r.name.EndsWith("LOD0");
                r.gameObject.SetActive(on);
                if (mat && !crest) r.sharedMaterial = mat;
                else if (skin?.material) r.sharedMaterial = skin.material;
            }
        }

        static Dictionary<string, int> _muscles;
        public static int Muscle(string name)
        {
            if (_muscles == null)
            {
                _muscles = new Dictionary<string, int>();
                for (int i = 0; i < HumanTrait.MuscleCount; i++) _muscles[HumanTrait.MuscleName[i]] = i;
            }
            return _muscles.TryGetValue(name, out var m) ? m : -1;
        }

        /// Muscle offsets layered over a clip, and how far the hips drop.
        public struct PoseOffset
        {
            public float thigh, knee, foot, lean, drop;
            public static PoseOffset Lerp(PoseOffset a, PoseOffset b, float t) => new()
            {
                thigh = Mathf.Lerp(a.thigh, b.thigh, t), knee = Mathf.Lerp(a.knee, b.knee, t), foot = Mathf.Lerp(a.foot, b.foot, t),
                lean = Mathf.Lerp(a.lean, b.lean, t), drop = Mathf.Lerp(a.drop, b.drop, t),
            };
            public static PoseOffset operator *(PoseOffset a, float w) => Lerp(default, a, w);
        }

        /// Adds `o` to the pose the clips produced this frame. Call from LateUpdate.
        /// Get/SetHumanPose disagree about the animator transform's own rotation (the yaw got applied
        /// twice), so the pose is read and written with that transform briefly unrotated.
        public static void ApplyPoseOffset(HumanPoseHandler h, ref HumanPose hp, Transform animatorTransform, in PoseOffset o, bool mirrorRightArm = false)
        {
            var keep = animatorTransform.rotation;
            animatorTransform.rotation = Quaternion.identity;
            h.GetHumanPose(ref hp);
            var m = hp.muscles;
            void Add(string n, float v) { int i = Muscle(n); if (i >= 0 && i < m.Length) m[i] = Mathf.Clamp(m[i] + v, -1f, 1f); }
            foreach (var side in new[] { "Left ", "Right " })
            {
                Add(side + "Upper Leg Front-Back", o.thigh);
                Add(side + "Lower Leg Stretch", o.knee);
                Add(side + "Foot Up-Down", o.foot);
            }
            Add("Spine Front-Back", o.lean);
            Add("Head Nod Down-Up", -o.lean * 0.8f);   // eyes stay level
            hp.bodyPosition += Vector3.down * o.drop;
            if (mirrorRightArm) MirrorRightArm(m);
            h.SetHumanPose(ref hp);
            animatorTransform.rotation = keep;
        }

        static int[] _armPairs;
        /// (left, right) muscle index pairs of the arms and hands: shoulder, upper arm, forearm, hand, fingers.
        public static int[] ArmMirrorPairs()
        {
            if (_armPairs != null) return _armPairs;
            var names = HumanTrait.MuscleName;
            var list = new System.Collections.Generic.List<int>();
            for (int i = 0; i < names.Length; i++)
            {
                string n = names[i], r = null;
                if (n.StartsWith("Left ") && (n.Contains("Shoulder") || n.Contains("Arm") || n.Contains("Hand"))) r = "Right " + n.Substring(5);
                else if (n.StartsWith("LeftHand.")) r = "RightHand." + n.Substring(9);
                int j = r == null ? -1 : System.Array.IndexOf(names, r);
                if (j >= 0) { list.Add(i); list.Add(j); }
            }
            return _armPairs = list.ToArray();
        }

        /// The left arm takes the right arm's pose, mirrored (humanoid muscles are defined symmetrically): the stop-gap
        /// two-pistol hold until md's dual clips arrive (DualPistol). Legs, spine and head are left alone.
        public static void MirrorRightArm(float[] muscles)
        {
            var p = ArmMirrorPairs();
            for (int k = 0; k + 1 < p.Length; k += 2)
                if (p[k] < muscles.Length && p[k + 1] < muscles.Length) muscles[p[k]] = muscles[p[k + 1]];
        }

        /// Turns spine and chest (arms and rifle follow) and a little of the head about `axis`.
        public static void TurnUpperBody(Animator anim, Vector3 axis, float degrees)
        {
            if (!anim || Mathf.Abs(degrees) < 0.1f) return;
            var spine = anim.GetBoneTransform(HumanBodyBones.Spine);
            var chest = anim.GetBoneTransform(HumanBodyBones.Chest);
            var head = anim.GetBoneTransform(HumanBodyBones.Head);
            if (spine) spine.rotation = Quaternion.AngleAxis(degrees * 0.5f, axis) * spine.rotation;
            if (chest) chest.rotation = Quaternion.AngleAxis(degrees * 0.5f, axis) * chest.rotation;
            if (head) head.rotation = Quaternion.AngleAxis(degrees * 0.15f, axis) * head.rotation;
        }

        /// The world rotation that turns the gun's barrel (muzzle forward) toward the aim direction, by `weight`
        /// and at most `maxDegrees`. Applied to a bone above the gun hand it turns the barrel by exactly that much:
        /// the walk and run sway the hips and spine, so a moving shooter's rifle otherwise points off the shot line.
        public static Quaternion AimCorrection(Vector3 muzzleForward, Vector3 aim, float weight, float maxDegrees)
        {
            if (weight <= 0f || muzzleForward.sqrMagnitude < 1e-6f || aim.sqrMagnitude < 1e-6f) return Quaternion.identity;
            var full = Quaternion.FromToRotation(muzzleForward, aim);
            full.ToAngleAxis(out float angle, out var axis);
            if (angle > 180f) angle -= 360f;
            angle = Mathf.Clamp(angle, -maxDegrees, maxDegrees) * Mathf.Clamp01(weight);
            return Mathf.Abs(angle) < 0.01f ? Quaternion.identity : Quaternion.AngleAxis(angle, axis);
        }

        /// The aim direction a character's Pitch describes (positive pitch looks down, like <see cref="TurnUpperBody"/>).
        public static Vector3 AimDirection(Vector3 forward, Vector3 right, float pitchDegrees) =>
            Quaternion.AngleAxis(pitchDegrees, right) * forward;

        /// md's left glove variants on the soldier: the open one (rifle handguard, SMG) and the closed one around the
        /// second pistol (md, d7646d7; each with _LOD0.._LOD2). The body meshes have no left hand, so exactly one set
        /// is always shown. Models without both sets (the current soldier) are left untouched.
        public static string[] GloveOpenLNames = { "SK_Player_Soldier_GloveL_Open" }, GloveClosedLNames = { "SK_Player_Soldier_GloveL_Closed" };

        /// Shows the closed left glove (dual pistols) or the open one (everything else). Returns whether the model has
        /// both variants (false = untouched). Switches Renderer.enabled, not the GameObject: <see cref="ApplySoldierSkin"/>
        /// owns SetActive (which LODs exist on this body) and runs again on every skin / team tint change.
        public static bool SetLeftGlove(Transform model, bool closed)
        {
            if (!model) return false;
            Transform open = null, shut = null;
            foreach (var t in model.GetComponentsInChildren<Transform>(true))
            {
                string n = StripLod(t.name);
                if (System.Array.IndexOf(GloveOpenLNames, n) >= 0) open ??= t;
                else if (System.Array.IndexOf(GloveClosedLNames, n) >= 0) shut ??= t;
            }
            if (!open || !shut) return false;
            foreach (var t in model.GetComponentsInChildren<Transform>(true))
            {
                string n = StripLod(t.name);
                bool isOpen = System.Array.IndexOf(GloveOpenLNames, n) >= 0;
                if (!isOpen && System.Array.IndexOf(GloveClosedLNames, n) < 0) continue;
                if (t.TryGetComponent<Renderer>(out var r)) r.enabled = isOpen ? !closed : closed;
            }
            return true;
        }

        /// "Glove_L_Open_LOD1" -> "Glove_L_Open": every LOD of a variant switches with it.
        static string StripLod(string n)
        {
            int i = n.LastIndexOf("_LOD", System.StringComparison.Ordinal);
            return i > 0 && i + 4 < n.Length && char.IsDigit(n[i + 4]) ? n.Substring(0, i) : n;
        }

        /// Destroy that also works when called outside Play Mode (EditMode tests, editor tools).
        public static void SafeDestroy(Object o)
        {
            if (!o) return;
            if (Application.isPlaying) Object.Destroy(o); else Object.DestroyImmediate(o);
        }
    }
}
