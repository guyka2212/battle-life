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
            agent.angularSpeed = 540f;
            agent.acceleration = 20f;

            var z = root.AddComponent<ZombieAI>();
            z.type = type;
            agent.speed = MoveSpeed(type);
            switch (type)
            {
                case ZombieType.Walker: z.moneyReward = 60; break;
                case ZombieType.Runner: z.moneyReward = 90; z.attackDamage = 9; break;
                case ZombieType.Tank:   z.moneyReward = 250; z.attackDamage = 30; z.attackRange = 2.2f; break;
            }
            return z;
        }

        /// Move speed (m/s) per type: about 2.2-2.4x each type's natural walk speed (md: Walker 0.85, Runner 2.4,
        /// Tank 0.7 m/s), inside CharacterAnimator.ZombieMaxRate, so the walk clip runs exactly in step and the feet never skate.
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

        void OnEnable() => Alive++;
        void OnDisable() => Alive--;

        void Update()
        {
            if (_health.IsDead) return;
            if (!_target || Time.time > _nextRepath)
            {
                _target = FindClosestPlayer(transform.position);
                _nextRepath = Time.time + 0.3f;
                if (_target && _agent.isOnNavMesh) _agent.SetDestination(_target.position);
            }
            if (!_target) return;

            float dist = Vector3.Distance(transform.position, _target.position);
            if (dist <= attackRange && Time.time >= _nextAttack)
            {
                _nextAttack = Time.time + attackInterval;
                Attacked?.Invoke(this);
                _target.GetComponent<IDamageable>()?.TakeDamage(attackDamage, gameObject);
            }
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

        void OnDied(GameObject killer)
        {
            _agent.isStopped = true;
            ZombiesMode.Instance?.OnZombieKilled(this, killer);
            PlayDeath(gameObject);
            Destroy(gameObject, 2f);   // on a network zombie this despawns it for everyone
        }
    }
}
