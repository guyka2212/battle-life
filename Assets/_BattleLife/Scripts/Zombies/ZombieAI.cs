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

        public static ZombieAI Create(ZombieType type, Vector3 position, float hpScale)
        {
            var root = new GameObject($"Zombie_{type}");
            root.transform.position = position;

            float scale = type == ZombieType.Tank ? 1.35f : 1f;
            var color = type switch
            {
                ZombieType.Runner => new Color(0.55f, 0.7f, 0.2f),
                ZombieType.Tank => new Color(0.35f, 0.4f, 0.15f),
                _ => new Color(0.4f, 0.55f, 0.3f)
            };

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

            var agent = root.AddComponent<NavMeshAgent>();
            agent.radius = 0.4f * scale;
            agent.height = 2f * scale;
            agent.angularSpeed = 540f;
            agent.acceleration = 20f;

            var hp = root.AddComponent<Health>();
            var z = root.AddComponent<ZombieAI>();
            z.type = type;
            switch (type)
            {
                case ZombieType.Walker: agent.speed = 2.6f; hp.ResetHealth(80 * hpScale); z.moneyReward = 60; break;
                case ZombieType.Runner: agent.speed = 5.8f; hp.ResetHealth(55 * hpScale); z.moneyReward = 90; z.attackDamage = 9; break;
                case ZombieType.Tank:   agent.speed = 1.9f; hp.ResetHealth(450 * hpScale); z.moneyReward = 250; z.attackDamage = 30; z.attackRange = 2.2f; break;
            }
            return z;
        }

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
            foreach (var c in GetComponentsInChildren<Collider>()) c.enabled = false;
            transform.Rotate(80f, 0, 0);
            Destroy(gameObject, 2f);
        }
    }
}
