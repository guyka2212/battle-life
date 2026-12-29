using System.Collections.Generic;
using BattleLife.Characters;
using BattleLife.Core;
using UnityEngine;
using UnityEngine.AI;

namespace BattleLife.Zombies
{
    public enum ZombieType { Walker, Runner, Tank }

    [RequireComponent(typeof(NavMeshAgent), typeof(Health))]
    public class ZombieAI : MonoBehaviour
    {
        public ZombieType type;
        public float attackRange = 1.7f;
        public float attackDamage = 12f;
        public float attackInterval = 1.1f;
        public int moneyReward = 60;
        /// Seconds from the start of the swing to the claw landing (md's attack clip hit_second); 0 = at once (types
        /// without an attack clip). Same damage and interval: only when it lands moves.
        public float hitDelay;
        /// How far past the attack range a target can step during the wind-up and still be hit (per type).
        public float swingReachGrace = SwingReachGrace;
        /// A full-body strike (the Tank): the agent stands still this long from the start of the swing.
        public float holdDuringSwing;
        float _holdUntil;
        Swing _swing;
        Transform _swingTarget;

        NavMeshAgent _agent;
        Health _health;
        Transform _target;
        float _nextAttack, _nextRepath;

        public static int Alive { get; private set; }
        /// A zombie swung at its target (host / offline): swipe sound here, forwarded to clients by NetZombie.
        public static event System.Action<ZombieAI> Attacked;

        public static ZombieAI Create(ZombieType type, Vector3 position, float hpScale)
        {
            var root = new GameObject($"Zombie_{type}");
            root.transform.position = position;
            return Build(root, type, hpScale, true);
        }

        /// Builds the zombie body on any GameObject. withBrain = false gives a visual-only copy (network clients).
        /// variant: md's look (0 base, 1.. variants), -1 = random (single player); networked zombies pass a pick
        /// seeded by their NetworkObjectId so every client shows the same one.
        public static ZombieAI Build(GameObject root, ZombieType type, float hpScale, bool withBrain, int variant = -1)
        {
            root.name = $"Zombie_{type}";
            float scale = type == ZombieType.Tank ? 1.35f : 1f;
            var color = type switch
            {
                ZombieType.Runner => new Color(0.55f, 0.7f, 0.2f),
                ZombieType.Tank => new Color(0.35f, 0.4f, 0.15f),
                _ => new Color(0.4f, 0.55f, 0.3f)
            };

            // md's SK_Zombie_* (animated, "Body"/"Head" hit colliders); graybox capsule + sphere when missing.
            if (!CharacterAnimator.AttachZombie(root, type, variant))
            {
                var body = GameObject.CreatePrimitive(PrimitiveType.Capsule);
                body.name = "Body";
                body.transform.SetParent(root.transform, false);
                body.transform.localPosition = new Vector3(0, 0.85f * scale, 0);
                body.transform.localScale = new Vector3(0.8f, 0.85f, 0.8f) * scale;
                body.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.LitColor(color);

                var head = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                head.name = "Head";
                head.transform.SetParent(root.transform, false);
                head.transform.localPosition = new Vector3(0, 1.85f * scale, 0.05f);
                head.transform.localScale = Vector3.one * 0.42f * scale;
                head.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.LitColor(color * 0.8f);
            }

            var hp = root.GetOrAdd<Health>();
            float baseHp = type switch { ZombieType.Runner => 55f, ZombieType.Tank => 450f, _ => 80f };
            hp.ResetHealth(baseHp * hpScale);
            root.GetOrAdd<Audio.ZombieAudio>().type = type;   // groans, steps, pain, death on every peer
            if (!withBrain) return null;

            var agent = root.AddComponent<NavMeshAgent>();
            agent.radius = 0.4f * scale;
            agent.height = 2f * scale;
            agent.agentTypeID = ZombieNav.AgentTypeId;   // the climbing navmesh when the arena built one
            agent.angularSpeed = 540f;
            agent.acceleration = 20f;

            var z = root.AddComponent<ZombieAI>();
            z.type = type;
            z.hitDelay = root.TryGetComponent<CharacterAnimator>(out var ca) ? ca.AttackHitSeconds : 0f;
            if (ca && ca.FullBodyAttack) z.holdDuringSwing = ca.AttackLength;
            agent.speed = MoveSpeed(type);
            switch (type)
            {
                case ZombieType.Walker: z.moneyReward = 60; break;
                case ZombieType.Runner: z.moneyReward = 90; z.attackDamage = 9; break;
                case ZombieType.Tank:
                    z.moneyReward = 250; z.attackDamage = 30; z.attackRange = 2.2f;
                    z.attackInterval = TankAttackInterval; z.swingReachGrace = TankSwingReachGrace;   // md's heavy 1.8 s strike
                    break;
            }
            agent.stoppingDistance = StopDistance(z.attackRange, agent.radius);   // qa #4: stop short, swing from there
            return z;
        }

        /// Move speed (m/s) per type, inside CharacterAnimator.ZombieMinRate..ZombieMaxRate of each type's natural walk speed
        /// (md: Walker 2.0 since the 2026-12-25 remake, so it plays at rate 1; Runner 2.4, Tank 0.7 m/s): the walk clip runs
        /// exactly in step and the feet never skate.
        public static float MoveSpeed(ZombieType type) => type switch
        {
            ZombieType.Runner => 5.2f,
            ZombieType.Tank => 1.6f,
            _ => 2.0f,
        };

        /// Shared death look (server and clients).
        public static void PlayDeath(GameObject root) => CharacterAnimator.PlayDeath(root);

        void Awake()
        {
            _agent = GetComponent<NavMeshAgent>();
            _health = GetComponent<Health>();
            _health.Died += OnDied;
        }

        void OnEnable() { Alive++; s_All.Add(this); }
        void OnDisable() { Alive--; s_All.Remove(this); }

        void Update()
        {
            if (_health.IsDead) return;
            if (_swing.Due(Time.time)) Land(_swingTarget);
            if (!_target || Time.time > _nextRepath)
            {
                _target = FindClosestPlayer(transform.position);
                _nextRepath = Time.time + 0.3f;
                if (_target && _agent.isOnNavMesh) _agent.SetDestination(_target.position);
            }
            if (!_target) return;
            // a full-body strike plants the feet: no walking until the swing is over
            bool holding = Time.time < _holdUntil;
            if (_agent.isOnNavMesh && _agent.isStopped != holding) { _agent.isStopped = holding; if (holding) _agent.velocity = Vector3.zero; }
            if (holding) { Face(_target.position); return; }
            KeepApart();
            KeepOffPlayers();

            float dist = AttackDistance(transform.position, _target.position);
            if (dist <= attackRange && Time.time >= _nextAttack && ClearLine(transform.position, _target.position, transform, _target))
            {
                _nextAttack = Time.time + attackInterval;
                if (holdDuringSwing > 0f) _holdUntil = Time.time + holdDuringSwing;
                Attacked?.Invoke(this);
                CharacterAnimator.PlayZombieAttack(gameObject);
                // The target picked at the start of the swing takes it when the claw lands (a zombie killed during the
                // wind-up deals nothing); without an attack clip it lands at once, as before.
                if (hitDelay <= 0f) Land(_target);
                else { _swingTarget = _target; _swing.Start(Time.time, hitDelay); }
            }
        }

        // ------------------------------------------------------------------ qa #4: no shoving
        /// The player's capsule radius (GrayboxBuilder) and the gap a zombie keeps from it.
        public const float PlayerRadius = 0.35f, PersonalSpace = 0.15f;

        /// Where the agent stops: well inside the attack range (so it still swings and hits), never closer than
        /// touching distance (so its body never walks into the player's controller, which would push the player).
        public static float StopDistance(float attackRange, float agentRadius) =>
            Mathf.Max(agentRadius + PlayerRadius + PersonalSpace, attackRange - 0.6f);

        /// The velocity with the part that walks into a player removed, once closer than touching distance.
        /// Sideways stays, so a crowd still flows around the player.
        public static Vector3 WithoutPush(Vector3 velocity, Vector3 self, Vector3 player, float agentRadius)
        {
            var to = player - self; to.y = 0f;
            float d = to.magnitude, minGap = agentRadius + PlayerRadius + PersonalSpace;
            if (d >= minGap || d < 1e-4f) return velocity;
            var dir = to / d;
            float inward = Vector3.Dot(velocity, dir);
            if (inward > 0f) velocity -= dir * inward;
            // already overlapping: step back out a little instead of standing in the player
            velocity -= dir * Mathf.Clamp01((minGap - d) / minGap) * 1.5f;
            return velocity;
        }

        // ------------------------------------------------------------------ room between zombies at the player
        static readonly List<ZombieAI> s_All = new();
        static readonly List<(Vector3 pos, float radius)> s_Near = new();
        /// Only the crowd round a player is sorted out (further out the agents' own avoidance is enough).
        public const float ApartRange = 6f, ApartRate = 6f;

        /// How far to step so this zombie no longer stands inside others (flat, by agent radius), without any part of
        /// the step going towards the player: a crowd spreads round him and never shoves him. A zombie that plants
        /// its feet for a strike does not move, so the walking one gives way.
        public static Vector3 Apart(Vector3 self, float radius, IReadOnlyList<(Vector3 pos, float radius)> others, Vector3 player)
        {
            var step = Vector3.zero;
            foreach (var (pos, r) in others)
            {
                var d = self - pos; d.y = 0f;
                float dist = d.magnitude, min = radius + r;
                if (dist >= min) continue;
                // exactly on top of each other: split sideways to the player
                var dir = dist > 1e-4f ? d / dist : Vector3.Cross(Vector3.up, (player - self).normalized);
                step += dir * (min - dist);
            }
            var to = player - self; to.y = 0f;
            if (to.sqrMagnitude > 1e-6f)
            {
                to.Normalize();
                float inward = Vector3.Dot(step, to);
                if (inward > 0f) step -= to * inward;
            }
            return step;
        }

        void KeepApart()
        {
            if (!_agent.isOnNavMesh || (transform.position - _target.position).sqrMagnitude > ApartRange * ApartRange) return;
            s_Near.Clear();
            foreach (var z in s_All)
            {
                if (z == this || !z || z._health.IsDead || !z._agent) continue;
                if ((z.transform.position - transform.position).sqrMagnitude > 4f) continue;
                s_Near.Add((z.transform.position, z._agent.radius));   // one planted for a strike stays put: the other steps out
            }
            if (s_Near.Count == 0) return;
            var step = Apart(transform.position, _agent.radius, s_Near, _target.position);
            if (step.sqrMagnitude > 1e-6f) _agent.Move(step * Mathf.Clamp01(Time.deltaTime * ApartRate));
        }

        static readonly List<Transform> s_Players = new();
        static int s_PlayersFrame = -1;

        void KeepOffPlayers()
        {
            if (!_agent.isOnNavMesh) return;
            if (s_PlayersFrame != Time.frameCount)
            {
                s_PlayersFrame = Time.frameCount;
                s_Players.Clear();
                foreach (var p in GameObject.FindGameObjectsWithTag("Player")) s_Players.Add(p.transform);
            }
            var v = _agent.velocity;
            var before = v;
            foreach (var p in s_Players) if (p) v = WithoutPush(v, transform.position, p.position, _agent.radius);
            if (v != before) _agent.velocity = v;
        }

        /// A player who gets this far out of reach (or behind cover) during the wind-up dodges the claw.
        public const float SwingReachGrace = 0.6f;
        /// md's remade Tank: one strike every 1.9 s (clip 1.8 s, hit at 0.75 s), and a tighter dodge window (0.3 m).
        public const float TankAttackInterval = 1.9f, TankSwingReachGrace = 0.3f;

        /// Damage per second of steady swings.
        public static float DamagePerSecond(float damage, float interval) => interval > 0f ? damage / interval : 0f;

        void Land(Transform target)
        {
            if (!LandsOn(target, transform.position, attackRange, swingReachGrace)) return;
            if (!ClearLine(transform.position, target.position, transform, target)) return;
            target.GetComponent<IDamageable>()?.TakeDamage(attackDamage, gameObject);
        }

        /// The claw still reaches: target alive and within the attack range plus SwingReachGrace.
        public static bool LandsOn(Transform target, Vector3 self, float range, float grace = SwingReachGrace) =>
            target && !DeadCheck.IsDead(target.gameObject) && AttackDistance(self, target.position) <= range + grace;

        /// One swing in the air: starts now, lands `delay` later, once.
        public struct Swing
        {
            public float landAt;
            public bool pending;
            public void Start(float now, float delay) { landAt = now + delay; pending = true; }
            public void Cancel() => pending = false;
            /// True once, on the first call at or after the landing time.
            public bool Due(float now)
            {
                if (!pending || now < landAt) return false;
                pending = false;
                return true;
            }
        }

        /// How far a swing must reach. Zombies reach up with their arms, so the first metre of height
        /// above them doesn't count (a player on a crate next to them can be hit). Level ground: plain distance.
        public const float ReachUp = 1.0f;
        public static float AttackDistance(Vector3 self, Vector3 target)
        {
            var d = target - self;
            float up = d.y > 0f ? Mathf.Max(0f, d.y - ReachUp) : d.y;
            return new Vector3(d.x, up, d.z).magnitude;
        }

        static readonly RaycastHit[] LineHits = new RaycastHit[12];

        /// gp-3: a swing needs a clear line to the target. Checked chest-to-chest and head-to-head, so a step
        /// or slope between them (which cuts one line) doesn't stop the hit, but a wall (which cuts both) does.
        /// Characters in between (other zombies, players) never block.
        public static bool ClearLine(Vector3 fromFeet, Vector3 toFeet, Transform self, Transform target)
        {
            return Unblocked(fromFeet + Vector3.up * 1.2f, toFeet + Vector3.up * 1.1f, self, target)
                || Unblocked(fromFeet + Vector3.up * 1.6f, toFeet + Vector3.up * 1.55f, self, target);
        }

        /// A straight line from a to b crosses nothing solid (characters and the two ends don't count).
        public static bool Unblocked(Vector3 a, Vector3 b, Transform self, Transform target)
        {
            var d = b - a; float len = d.magnitude;
            if (len < 1e-3f) return true;
            int n = Physics.RaycastNonAlloc(a, d / len, LineHits, len, ~(1 << 2), QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++)
            {
                var t = LineHits[i].collider.transform;
                if (self && t.IsChildOf(self)) continue;
                if (target && t.IsChildOf(target)) continue;
                if (t.GetComponentInParent<Health>()) continue;
                return false;
            }
            return true;
        }

        static Transform FindClosestPlayer(Vector3 from)
        {
            Transform best = null; float bestD = float.MaxValue;
            foreach (var p in GameObject.FindGameObjectsWithTag("Player"))
            {
                var h = p.GetComponent<Health>();
                if (h && h.IsDead) continue;
                float d = (p.transform.position - from).sqrMagnitude;
                if (d < bestD) { bestD = d; best = p.transform; }
            }
            return best;
        }

        void Face(Vector3 at)
        {
            var d = at - transform.position; d.y = 0f;
            if (d.sqrMagnitude < 1e-4f) return;
            transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(d), 60f * Time.deltaTime);
        }

        void OnDied(GameObject killer)
        {
            _swing.Cancel();
            _agent.isStopped = true;
            ZombiesMode.Instance?.OnZombieKilled(this, killer);
            PlayDeath(gameObject);
            Destroy(gameObject, 2f);   // on a network zombie this despawns it for everyone
        }
    }

    /// <summary>gp-4: zombies walk on their own navmesh that climbs as high as a player can jump
    /// (1.3 m jump + 0.4 m step), so no low prop (car, crate, barrier) is out of their reach.</summary>
    public static class ZombieNav
    {
        public const float Climb = 1.75f;   // must stay below the agent height (2 m)

        /// The agent type zombies use. The climbing mesh is baked for the project's own Humanoid type (climb
        /// is only a bake setting), so agents bind to it as soon as they are created.
        public static int AgentTypeId { get; private set; }

        public static NavMeshBuildSettings Settings()
        {
            var s = NavMesh.GetSettingsByIndex(0);
            s.agentClimb = Climb;
            return s;
        }

        public static void Use(int agentTypeId) => AgentTypeId = agentTypeId;

        /// The level and bounds the zombie mesh was baked from (the boss bakes its own wide mesh from them).
        public static Transform Level { get; private set; }
        public static Bounds LevelBounds { get; private set; }

        /// Bakes the climbing navmesh from the colliders under <paramref name="level"/> and makes zombies use it.
        public static NavMeshDataInstance Build(Transform level, Bounds bounds)
        {
            Level = level; LevelBounds = bounds;
            var settings = Settings();
            var sources = new System.Collections.Generic.List<NavMeshBuildSource>();
            NavMeshBuilder.CollectSources(level, ~(1 << 2), NavMeshCollectGeometry.PhysicsColliders, 0,
                new System.Collections.Generic.List<NavMeshBuildMarkup>(), sources);
            var data = NavMeshBuilder.BuildNavMeshData(settings, sources, bounds, Vector3.zero, Quaternion.identity);
            var inst = NavMesh.AddNavMeshData(data);
            foreach (var link in level.GetComponentsInChildren<Unity.AI.Navigation.NavMeshLink>())
                link.agentTypeID = settings.agentTypeID;
            Use(settings.agentTypeID);
            return inst;
        }

        public static NavMeshQueryFilter Filter => new() { agentTypeID = AgentTypeId, areaMask = NavMesh.AllAreas };
    }
}
