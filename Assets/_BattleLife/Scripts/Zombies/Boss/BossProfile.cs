using System;
using UnityEngine;

namespace BattleLife.Zombies
{
    /// <summary>Everything one boss needs, built from md's model, clips and clip JSON by BossAssetBuilder
    /// (Resources/Boss_<name>.asset). The boss code only reads this, so the Brood reuses it with its own profile.</summary>
    public class BossProfile : ScriptableObject
    {
        public string displayName = "THE COLOSSUS";
        /// false: a big zombie of the normal waves (the Brood): no boss bar, no entrance, its own spawn rules,
        /// health and reward (BossRules.HealthFor / RewardFor).
        public bool isBoss = true;
        public GameObject model;
        public Material material;
        public float emission = 8f;

        [Header("Clips")]
        public BossClip[] clips = Array.Empty<BossClip>();
        /// The clip that loops on its own layer over the worm bones (empty = no such layer).
        public string wormLoop = "Worm_Loop";
        /// Bones on the worm layer: every bone whose name starts with this.
        public string wormBonePrefix = "Worm";
        /// Bones the aim may bend after the animation (1-based index inside each worm, e.g. 6..10).
        public int wormAimFirst = 6, wormAimLast = 10;
        public float wormAimDegPerBone = 6f;
        /// Head turn limits for the aim (degrees off the body's facing).
        public float headYawLimit = 25f, headPitchLimit = 15f;

        [Header("Movement")]
        public float walkClipSpeed = 3f;   // m/s the Walk clip covers at rate 1
        public float moveSpeed = 3.8f;
        public float navRadius = 2.2f;
        public float navHeight = 5.5f;
        public float navClimb = 0.45f;
        public float turnDegrees = 90f;    // Turn_L / Turn_R at full length
        public float turnStart = 0.10f, turnDuration = 2.20f;   // yaw = turn * s((t - start) / duration)
        public float minTurn = 45f;
        /// Free space (radius, m) he needs around him to turn on the spot with Turn_L / Turn_R (0 = always);
        /// without it he turns slowly while he stands.
        public float turnClearance = 0f;
        /// Outdoors he walks up to this far from the player, then attacks.
        public float meleeStop = 4.2f;
        /// Indoors he stops this close to his reach spot.
        public float indoorStop = 0.5f;
        /// qa #7: the slam and the worms reach up onto an open platform (the Colossus; the Brood is too short).
        public bool reachesPlatforms = true;
        /// He keeps turning to the player through the stab's wind-up (md: the Brood's blade "draws back with the
        /// tip at the player"), and while his agent does not move him. The Colossus does not.
        public bool aimWindup;
        public float aimDegPerSec = 60f;

        [Header("Reach in through an opening")]
        /// Distances (flat, root to player) tried for a reach spot, and the band that still fits the reach attack.
        public float[] reachRing = { 5.4f, 6.0f, 6.6f, 7.1f, 7.6f };
        public float spotMin = 5.4f, spotMax = 7.4f;
        /// The hands / blade go through the opening from this far ahead of the root.
        public float reachProbe = 4.4f;
        /// Lines this far left / right of the reach line must be clear too (the opening is wide enough; 0 = not checked).
        public float openingLeft, openingRight;
        /// Nothing solid this close ahead of the root, this far to each side (his skirt and head stay off the wall; 0 = not checked).
        public float wallFront, wallFrontSide;

        [Header("Hit rule")]
        /// A shot counts once, with the highest multiplier of the boxes up to this far behind the first one it touches.
        public float shotDepth = 0.6f;

        [Header("Sounds (every peer, from the clip that plays)")]
        public BossSound[] sounds = Array.Empty<BossSound>();
        [Header("Entrance")]
        public string entranceClip = "Entrance";
        public float entranceRootFromWall = 8f;     // root (landing point) to the wall's inner face
        public float entranceSlideFrom = 4.05f, entranceSlideTo = 4.917f;   // seconds; extra distance slides in here
        public float entranceLand = 4.917f;
        public float entranceLandRadius = 4f;
        public float entranceMaxExtra = 10f;

        [Header("Health and reward")]
        public float baseHealth = 11000f;
        /// Not a boss: the first wave he comes in (his health is baseHealth there) and his reward for every player.
        public int firstWave = 10;
        public int rewardBase, rewardPerWave;
        public float stagger = 0.10f;          // boil damage (share of max health) that breaks a cluster -> Stagger
        public float hitReactEvery = 3f;       // Hit at most this often, never during an attack

        [Header("Attacks")]
        public BossAttack[] attacks = Array.Empty<BossAttack>();

        [Header("Hitboxes (model space at rest, Unity axes: x right, y up, z forward)")]
        public BossHitbox[] hitboxes = Array.Empty<BossHitbox>();

        [Header("LOD (screen height at lodReferenceSize metres; scaled by real size / reference)")]
        public float[] lodHeights = { 0.40f, 0.18f, 0.012f };
        public float lodReferenceSize = 6.7f;
        public float lodCrossFade = 0.2f;

        public BossClip Clip(string name) => Array.Find(clips, c => c.name == name);
        public int ClipIndex(string name) => Array.FindIndex(clips, c => c.name == name);
        public BossAttack Attack(string clip) => Array.Find(attacks, a => a.clip == clip);
    }

    [Serializable]
    public class BossClip
    {
        public string name;
        public AnimationClip clip;
        public bool loop;
        /// The clip moves the worms itself: the worm layer fades out (soft) while it plays.
        public bool wormsOwn;
        public float wormFadeIn = 0.35f, wormFadeOut = 0.30f;
        /// Body cross-fade into this clip (seconds).
        public float fade = 0.25f;
        public float Length => clip ? clip.length : 0f;
    }

    public enum BossAttackShape { Slam, Sweep, Worms, Shockwave, ReachIn, Charge }

    [Serializable]
    public class BossAttack
    {
        public string clip;
        public BossAttackShape shape;
        public float warning;          // seconds of wind-up before the first hit (never shortened)
        public float[] hits = Array.Empty<float>();   // seconds from the clip start
        public float windowEnd;        // Worms: damage checked every frame from hits[0] to here
        public float length;
        public Vector2 centre;         // Slam: impact centre (x right, z forward of the root)
        public float radius;           // Slam outer, Shockwave, Worms sweep radius
        public float fullRadius;       // Slam: full damage inside
        public float reach;            // forward reach (Sweep, ReachIn, Worms)
        public float minForward;       // ReachIn: hands start this far ahead
        public float left, right;      // Sweep / ReachIn side reach (left = -x)
        public float heightMin, heightMax;   // band above the boss's ground the hit covers
        public float damage, edgeDamage;
        public Vector2 weakOpen;       // seconds the boils are open
        public bool indoor;            // for targets inside a building
        public bool oncePerPlayer;     // hits[0]..windowEnd is one hit per player (checked every frame)
        public float fitMin, fitMax;   // ReachIn: the player's distance ahead that starts it (0 = from minForward / reach)
        public float cooldown;         // seconds before this attack may start again
        [Header("Charge")]
        public float speed;            // m/s at full run
        public float turnRate;         // degrees per second of steering while he runs
        public float longest;          // seconds of Charge_Loop at most
        public float minDistance, maxDistance;   // only from this far
        public float moveAt, startRamp, turnUntil;   // Charge_Start: still until moveAt, full speed startRamp later; faces the player until turnUntil
        public float stopRamp;         // Charge_Stop: speed falls to 0 over this
        public float wallDistance;     // root to the wall face when he hits it (Charge_Wall)
        public float recoverAt;        // Charge_Wall: dazed until here, then he steps back onto his mesh
        public float FirstHit => hits.Length > 0 ? hits[0] : 0f;
    }

    /// <summary>A sound at a time of a clip (seconds; a looping clip plays it every round).</summary>
    [Serializable]
    public class BossSound
    {
        public string clip;
        public float time;
        public string key;
        public float volume = 1f, pitch = 1f;
        public float shake;            // camera shake for players close by (scaled by distance)
    }

    [Serializable]
    public class BossHitbox
    {
        public string name;
        public string bone;
        public bool capsule;
        public Vector3 a, b;           // sphere centre = a
        public float radius;
        public float multiplier = 1f;
        public bool weakSpot;          // boils: count toward the Stagger
    }
}
