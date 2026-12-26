using System;
using UnityEngine;

namespace BattleLife.Zombies
{
    /// <summary>Everything one boss needs, built from md's model, clips and clip JSON by BossAssetBuilder
    /// (Resources/Boss_<name>.asset). The boss code only reads this, so the Brood reuses it with its own profile.</summary>
    public class BossProfile : ScriptableObject
    {
        public string displayName = "THE COLOSSUS";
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

        [Header("Entrance")]
        public string entranceClip = "Entrance";
        public float entranceRootFromWall = 8f;     // root (landing point) to the wall's inner face
        public float entranceSlideFrom = 4.05f, entranceSlideTo = 4.917f;   // seconds; extra distance slides in here
        public float entranceLand = 4.917f;
        public float entranceLandRadius = 4f;
        public float entranceMaxExtra = 10f;

        [Header("Health and reward")]
        public float baseHealth = 11000f;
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

    public enum BossAttackShape { Slam, Sweep, Worms, Shockwave, ReachIn }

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
        public float FirstHit => hits.Length > 0 ? hits[0] : 0f;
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
