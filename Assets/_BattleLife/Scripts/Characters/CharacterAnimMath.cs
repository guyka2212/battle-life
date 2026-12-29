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

        /// Where md's walk and run cycles plant each foot (normalized phase): left, right.
        public static readonly float[] FootPlantPhase = { 0.02f, 0.52f };

        /// Which foot planted while the cycle moved from <paramref name="before"/> to <paramref name="after"/>
        /// (both 0..1, after may have wrapped past 1), or -1.
        public static int FootPlantCrossed(float before, float after, float[] plants)
        {
            if (after < before) after += 1f;   // wrapped
            for (int i = 0; i < plants.Length; i++)
            {
                float p = plants[i];
                if (p <= before) p += 1f;
                if (p > before && p <= after) return i;
            }
            return -1;
        }
        /// md's soldier run (A_Soldier_*Run): natural speed (m/s, scale 1) and the walk -> run crossfade band (m/s, world).
        public const float SoldierRunSpeed = 5.0f, RunBlendStart = 2.0f, RunBlendEnd = 3.0f;

        /// 0 below RunBlendStart, 1 above RunBlendEnd (smooth): above ~2.5 m/s the run plays.
        public static float RunBlend(float forwardSpeed)
        {
            float t = Mathf.InverseLerp(RunBlendStart, RunBlendEnd, forwardSpeed);
            return t * t * (3f - 2f * t);
        }

        /// Run clip rate for a ground speed: feet planted at speed / clipSpeed, kept to a sane range.
        public static float RunRate(float speed, float clipSpeed) => Mathf.Clamp(speed / Mathf.Max(0.1f, clipSpeed), 0.5f, 2.4f);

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

        /// md's walk v2 natural ground speeds (m/s, model at scale 1): the speed at which the planted foot stays
        /// still at playback rate 1. Used when the builder could not measure the clip.
        public const float SoldierWalkV2Speed = 1.35f;
        /// md's A_Soldier_RifleCrouchWalk natural speed (m/s, scale 1; SK_Player_Soldier_Anims.json).
        public const float SoldierCrouchWalkSpeed = 2.0f;
        /// Walker 2.0: md's remade dragging walk (SK_Zombie_Walker_Anims.json speed 2.0, 2026-12-24), played at rate 1 by the
        /// 2 m/s AI. Tank 1.6: md's remade Tank (SK_Zombie_Tank_Anims.json speed 1.6, 2026-12-29), rate 1 at the AI's 1.6 m/s.
        /// Runner 5.2: md's remade Runner (SK_Zombie_Runner_Anims.json speed 5.2, 2026-12-29), a full run at rate 1 at the
        /// AI's 5.2 m/s.
        public static readonly float[] ZombieNaturalSpeeds = { 2.0f, 5.2f, 1.6f };   // Walker, Runner, Tank

        /// md's remade zombies (all three now): own idle / attack / hit, the head sphere on the measured skull.
        public static bool RemadeZombie(int zombieType) => zombieType >= 0 && zombieType <= 2;

        /// Body hit capsule height (m) when the neck bone's bind height is wrong for the moving pose: the Runner runs
        /// bent forward, his head about 1.3 m up, so a 1.55 m capsule would swallow head shots from behind. 0 = neck height.
        public static float ZombieBodyHeight(int zombieType) => zombieType == 1 ? 1.30f : 0f;

        /// The Tank's strike swings the whole body (his feet plant); the others claw with the upper body over the walk.
        public static bool FullBodyAttack(int zombieType) => zombieType == 2;

        /// Weight of a one-shot zombie action (md's attack swing, hit flinch) t seconds in: up over ActionIn, down over the
        /// last ActionOut, 0 before it starts and after it ends.
        public const float ActionIn = 0.08f, ActionOut = 0.2f;
        public static float ActionWeight(float t, float length)
        {
            if (length <= 0f || t < 0f || t >= length) return 0f;
            return Mathf.Clamp01(Mathf.Min(t / ActionIn, (length - t) / ActionOut));
        }

        /// A new hit restarts the flinch only once the last one is this far in (SMG fire would otherwise freeze it on frame 0).
        public const float HitRestartSeconds = 0.25f;

        public static float ZombieNaturalSpeed(int zombieType) =>
            zombieType >= 0 && zombieType < ZombieNaturalSpeeds.Length ? ZombieNaturalSpeeds[zombieType] : ZombieNaturalSpeeds[0];

        /// A measured clip speed when it is believable, else the fallback.
        public static float ClipSpeedOr(float measured, float fallback) => measured is > 0.2f and < 8f ? measured : fallback;

        /// Forward lean (spine muscle, 0..maxLean) once the walk clip is capped at maxRate and the body moves
        /// faster than its feet: hides the skate as a push into a run.
        public static float OverspeedLean(float speed, float clipSpeed, float maxRate, float maxLean = 0.18f)
        {
            if (clipSpeed <= 0f || maxRate <= 0f) return 0f;
            float over = speed / (clipSpeed * maxRate) - 1f;
            return Mathf.Clamp(over * 0.45f, 0f, maxLean);
        }

        /// Analytic two-bone IK (upper arm a, forearm b, hand c): bends the elbow and swings the shoulder so the hand
        /// reaches `target` (blended by weight); the hand keeps its world rotation. Returns the remaining distance.
        public static float SolveTwoBone(Transform a, Transform b, Transform c, Vector3 target, float weight, Vector3 hint)
        {
            if (!a || !b || !c || weight <= 0f) return c ? (c.position - target).magnitude : 0f;
            var handRot = c.rotation;
            Vector3 ap = a.position, bp = b.position, cp = c.position;
            var t = Vector3.Lerp(cp, target, Mathf.Clamp01(weight));
            float lab = (bp - ap).magnitude, lcb = (cp - bp).magnitude;
            float lat = Mathf.Clamp((t - ap).magnitude, 1e-4f, lab + lcb - 1e-4f);

            float acab0 = Vector3.Angle(cp - ap, bp - ap) * Mathf.Deg2Rad;
            float babc0 = Vector3.Angle(ap - bp, cp - bp) * Mathf.Deg2Rad;
            float acab1 = Mathf.Acos(Mathf.Clamp((lcb * lcb - lab * lab - lat * lat) / (-2f * lab * lat), -1f, 1f));
            float babc1 = Mathf.Acos(Mathf.Clamp((lat * lat - lab * lab - lcb * lcb) / (-2f * lab * lcb), -1f, 1f));

            var axis = Vector3.Cross(cp - ap, bp - ap);
            if (axis.sqrMagnitude < 1e-8f) axis = Vector3.Cross(cp - ap, hint);
            if (axis.sqrMagnitude < 1e-8f) axis = Vector3.up;
            axis.Normalize();
            // Elbow first (moves the hand only), then the shoulder bend, then swing the chain onto the target.
            b.rotation = Quaternion.AngleAxis((babc1 - babc0) * Mathf.Rad2Deg, axis) * b.rotation;
            a.rotation = Quaternion.AngleAxis((acab1 - acab0) * Mathf.Rad2Deg, axis) * a.rotation;
            a.rotation = Quaternion.FromToRotation(c.position - ap, t - ap) * a.rotation;
            c.rotation = handRot;
            return (c.position - target).magnitude;
        }

        /// md's Socket_Grip_L convention (2026-12-23): LeftHand.rotation = Socket_Grip_L.rotation * HandFromGrip, the socket
        /// origin being the LeftHand bone position. Computed by md from the FBX for the remade rifle: palm under the handguard,
        /// thumb on the gun's left, fingers up the right. Only used on remade guns (WeaponSkinSet.IsRemadeGun).
        public static Quaternion HandFromGrip = new(-0.657152f, 0.261059f, -0.261059f, 0.657151f);

        /// Left hand rotation on the grip: blends toward the socket's authored rotation; a gun whose socket rotation
        /// was not authored for the hand (today's guns) keeps the clip's hand rotation exactly.
        public static Quaternion GripHandRotation(Quaternion hand, Quaternion socket, bool authored, float weight) =>
            authored && weight > 0f ? Quaternion.Slerp(hand, socket * HandFromGrip, Mathf.Clamp01(weight)) : hand;

        /// When `target` is out of the arm's reach, swings the clavicle (up to maxDegrees) so the shoulder comes
        /// forward far enough for <see cref="SolveTwoBone"/> to reach it. md's rifle clips rely on a chest twist
        /// the humanoid import drops, which leaves the left hand ~6 cm short of the handguard.
        public static void ReachWithClavicle(Transform clavicle, Transform upper, Transform lower, Transform hand, Vector3 target, float maxDegrees = 30f)
        {
            if (!clavicle || !upper || !lower || !hand) return;
            float reach = ((lower.position - upper.position).magnitude + (hand.position - lower.position).magnitude) * 0.985f;
            var cp = clavicle.position;
            var from = upper.position - cp;
            float len = from.magnitude;
            if (len < 1e-4f || (target - upper.position).magnitude <= reach) return;
            // Upper arm on the clavicle sphere, as close to the target as the clavicle allows, then back off to reach.
            var toT = target - cp;
            var to = Vector3.RotateTowards(from, toT, maxDegrees * Mathf.Deg2Rad, 0f);
            float lo = 0f, hi = 1f;
            for (int i = 0; i < 12; i++)   // smallest swing that brings the target into reach
            {
                float mid = (lo + hi) * 0.5f;
                var p = cp + Vector3.Slerp(from, to, mid).normalized * len;
                if ((target - p).magnitude <= reach) hi = mid; else lo = mid;
            }
            var dir = Vector3.Slerp(from, to, hi);
            clavicle.rotation = Quaternion.FromToRotation(from, dir) * clavicle.rotation;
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

        /// How fast the fire layer moves (per second). A shot fired from the relaxed pose raises it at once (30/s, a
        /// frame or two): at the old 8/s the barrel pointed up to 13 deg (pistol) / 27 deg (rifle) off the aim line for
        /// the first ~0.1 s of the shot (measured). Raising for aim alone and lowering keep the slower 8/s.
        public const float FireRaiseOnShotPerSecond = 30f, FireBlendPerSecond = 8f;
        public static float FireWeightRate(float current, float target, float secondsSinceShot) =>
            target > current && secondsSinceShot < FireHoldSeconds ? FireRaiseOnShotPerSecond : FireBlendPerSecond;

        /// One recoil kick of a set's fire clip (md's looping takes): A_Soldier_RifleFire is 0.6 s with a kick every
        /// 0.2 s (mt), A_Soldier_SmgFire 0.4 s with 6 (shot_frames 0,4,..,20), the pistol takes 0.4 s with one.
        /// A shot plays one kick and stops, so a slow gun (shotgun, sniper, energy rifle) no longer kicks 3 times.
        public static float FireKickSeconds(string set, float clipLength) => set switch
        {
            "Smg" => clipLength / 6f,
            "Pistol" => clipLength,
            _ => clipLength / 3f,
        };

        /// Fire clip speed: runs for one kick after each shot (back-to-back shots keep it running), else holds still.
        public static bool FireClipRuns(float secondsSinceShot, float kick) => secondsSinceShot < kick;

        /// Crouch pose for the player's move state: x = crouch (Sneak), y = slide.
        /// sneakHeld: Ctrl held while standing still (State Idle) crouches like a sneaking player: the capsule is
        /// already at sneak height, so the body, its hitboxes and the network crouch flag follow it.
        public static Vector2 PoseTarget(MoveState state, bool sneakHeld) =>
            state == MoveState.Idle && sneakHeld ? new Vector2(1f, 0f) : PoseTarget(state);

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
        /// Roll: the others start the roll clip when they see it rise (the owner sets it for the motor's 0.45 s roll).
        public const int FlagCrouch = 1, FlagSlide = 2, FlagAim = 4, FlagRoll = 8;
        const int FlagBits = 4, FlagMask = (1 << FlagBits) - 1;
        const float PitchStep = 3f;

        /// Packs the pose flags (4 bits) with the camera pitch (degrees, -90..90, 3 degree steps): 10 of the ushort's 16 bits.
        public static ushort PackState(int flags, float pitch)
        {
            int q = Mathf.Clamp(Mathf.RoundToInt((Mathf.Clamp(pitch, -90f, 90f) + 90f) / PitchStep), 0, 60);
            return (ushort)((flags & FlagMask) | (q << FlagBits));
        }

        public static void UnpackState(ushort packed, out int flags, out float pitch)
        {
            flags = packed & FlagMask;
            pitch = (packed >> FlagBits) * PitchStep - 90f;
        }

        // ---- md's crouch and roll clips (A_Soldier_<Set>CrouchIdle / CrouchWalk / Roll), per clip set ----

        /// The travel part of md's roll clip (s): it covers the motor's roll; the rest settles into the idle.
        public const float RollClipTravel = 0.45f;
        /// Blend into the roll and back out (s).
        public const float RollBlendIn = 0.06f, RollBlendOut = 0.15f;

        /// Roll clip time for `since` seconds after the roll started: the travel part is stretched to the motor's roll
        /// (rollDuration) so the tumble ends where the movement does, then the settle plays at rate 1.
        public static float RollClipTime(float since, float rollDuration, float clipLength, float travel = RollClipTravel)
        {
            if (since <= 0f) return 0f;
            travel = Mathf.Min(travel, clipLength);
            float t = since < rollDuration ? since / Mathf.Max(1e-3f, rollDuration) * travel : travel + (since - rollDuration);
            return Mathf.Min(t, clipLength);
        }

        /// Roll clip weight: in quickly, full through the travel; still moving afterwards = blend out into the walk right
        /// away, standing = let the settle play to its end, then blend out into the idle. 0 before / long after a roll.
        public static float RollWeight(float since, float rollDuration, float clipLength, bool moving, float travel = RollClipTravel)
        {
            if (since < 0f || clipLength <= 0f) return 0f;
            float end = moving ? rollDuration : rollDuration + Mathf.Max(0f, clipLength - Mathf.Min(travel, clipLength));
            float wIn = Mathf.Clamp01(since / RollBlendIn);
            float wOut = since <= end ? 1f : 1f - Mathf.Clamp01((since - end) / RollBlendOut);
            return wIn * wOut;
        }

        /// A remote roll starts on the rising edge of the roll flag.
        public static bool RollStarted(bool wasRolling, bool rolling) => rolling && !wasRolling;

        /// Seconds since the roll started (time - start), or -1 when no roll is under way.
        public static float RollSince(float now, float rollStart, float rollDuration, float clipLength)
        {
            float since = now - rollStart;
            return since >= 0f && since < rollDuration + Mathf.Max(clipLength, RollClipTravel) + RollBlendOut ? since : -1f;
        }

        /// Locomotion mixer weights: standing walk / idle / run, crouch walk / idle, roll (sum 1).
        public struct LocoMix { public float walk, idle, run, crouchWalk, crouchIdle, roll; }

        /// walkBlend 0 idle .. 1 walk, runBlend 0 walk .. 1 run, crouch 0..1. Crouch clips (both idle and walk) replace the
        /// standing ones by the crouch weight; without them the standing mix plays and the CrouchPose offsets bend it
        /// (<see cref="CrouchOffsetWeight"/>), never both. The roll clip (when there is one) overrides everything.
        public static LocoMix Mix(float walkBlend, float runBlend, float crouch, float roll, bool hasIdle, bool hasRun, bool crouchClips, bool rollClip)
        {
            walkBlend = hasIdle ? Mathf.Clamp01(walkBlend) : 1f;
            runBlend = hasRun ? Mathf.Clamp01(runBlend) : 0f;
            float c = crouchClips ? Mathf.Clamp01(crouch) : 0f;
            float r = rollClip ? Mathf.Clamp01(roll) : 0f;
            float stand = (1f - c) * (1f - r), low = c * (1f - r);
            return new LocoMix
            {
                walk = stand * walkBlend * (1f - runBlend),
                run = stand * walkBlend * runBlend,
                idle = stand * (1f - walkBlend),
                crouchWalk = low * walkBlend,
                crouchIdle = low * (1f - walkBlend),
                roll = r,
            };
        }

        /// How much of the CrouchPose muscle offset to apply: none when crouch clips carry the pose, and none under the roll clip.
        public static float CrouchOffsetWeight(float crouch, bool crouchClips, float roll, bool rollClip) =>
            (crouchClips ? 0f : crouch) * (rollClip ? 1f - Mathf.Clamp01(roll) : 1f);

        /// Run clip rate with direction: walking backwards faster than the walk clip can follow plays the run in reverse
        /// (md's walk at 1.35 m/s would need rate ~3.7 for the 5 m/s back-pedal; the run's feet stay planted at ~1).
        public static float SignedRunRate(float signedSpeed, float clipSpeed) =>
            signedSpeed < 0f ? -RunRate(-signedSpeed, clipSpeed) : RunRate(signedSpeed, clipSpeed);
    }
}
