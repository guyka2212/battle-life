using BattleLife.Player;
using UnityEngine;

namespace BattleLife.Characters
{
    /// <summary>Pure logic behind <see cref="CharacterAnimator"/> (blend weights, playback rates,
    /// pose targets, skin picks, network packing), kept separate so EditMode tests can cover it.</summary>
    public static class CharacterAnimMath
    {
        /// Below this ground speed (m/s) a character stands in its idle; full walk weight from WalkFullSpeed.
        public const float IdleSpeed = 0.25f, WalkFullSpeed = 1.2f;

        /// 0 = idle clip, 1 = walk clip.
        public static float WalkBlend(float speed)
        {
            float t = Mathf.InverseLerp(IdleSpeed, WalkFullSpeed, speed);
            return t * t * (3f - 2f * t);
        }

        /// Walk clip playback rate for a ground speed: md's clips are in place, so the rate follows the speed
        /// (sprint plays faster), clamped so it never looks frozen or frantic. Negative signedSpeed (walking
        /// backwards) plays the clip in reverse.
        public static float WalkRate(float signedSpeed, float clipSpeed, float min, float max)
        {
            float s = Mathf.Abs(signedSpeed);
            float rate = clipSpeed > 0f ? Mathf.Clamp(s / clipSpeed, min, max) : 1f;
            return signedSpeed < 0f ? -rate : rate;
        }

        /// Ground speed signed by whether the character moves along (+) or against (-) the way it faces.
        /// Pure sideways movement counts as forward.
        public static float SignedSpeed(Vector3 velocity, Vector3 forward)
        {
            velocity.y = 0f; forward.y = 0f;
            float s = velocity.magnitude;
            if (s < 1e-4f || forward.sqrMagnitude < 1e-6f) return 0f;
            return Vector3.Dot(velocity / s, forward.normalized) < -0.35f ? -s : s;
        }

        /// The upper-body fire layer is up while aiming and for a moment after every shot.
        public const float FireHoldSeconds = 0.6f;
        public static float FireTarget(bool aiming, float secondsSinceShot) =>
            aiming || secondsSinceShot < FireHoldSeconds ? 1f : 0f;

        /// Crouch pose for the player's move state: x = crouch (Sneak), y = slide.
        public static Vector2 PoseTarget(MoveState state) => state switch
        {
            MoveState.Sneak => new Vector2(1f, 0f),
            MoveState.Roll => new Vector2(1f, 0f),
            MoveState.Slide => new Vector2(0f, 1f),
            _ => Vector2.zero,
        };

        /// Frame-rate independent approach of `current` to `target` at `perSecond` units per second.
        public static float Approach(float current, float target, float perSecond, float dt) =>
            Mathf.MoveTowards(current, target, perSecond * dt);

        /// Stable pick of a skin for a name (bots): the same on the host and every client, unlike string.GetHashCode.
        public static int PickIndex(string seed, int count)
        {
            if (count <= 0) return -1;
            unchecked
            {
                uint h = 2166136261;
                foreach (char c in seed ?? "") { h ^= c; h *= 16777619; }
                return (int)(h % (uint)count);
            }
        }

        // ---- network: owner -> others, one ushort per player ----
        public const int FlagCrouch = 1, FlagSlide = 2, FlagAim = 4;
        const float PitchStep = 3f;

        /// Packs the pose flags (3 bits) with the camera pitch (degrees, -90..90, 3 degree steps).
        public static ushort PackState(int flags, float pitch)
        {
            int q = Mathf.Clamp(Mathf.RoundToInt((Mathf.Clamp(pitch, -90f, 90f) + 90f) / PitchStep), 0, 60);
            return (ushort)((flags & 7) | (q << 3));
        }

        public static void UnpackState(ushort packed, out int flags, out float pitch)
        {
            flags = packed & 7;
            pitch = (packed >> 3) * PitchStep - 90f;
        }
    }
}
