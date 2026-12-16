using System.Linq;
using BattleLife.Characters;
using BattleLife.Core;
using BattleLife.Lobby;
using BattleLife.Weapons;
using UnityEngine;
using UnityEngine.AI;

namespace BattleLife.BattleRoyale
{
    /// <summary>Graybox Battle for Life bot: roams inside the zone, fights enemies it can see,
    /// and spends its team's points on better guns like a player would.</summary>
    [RequireComponent(typeof(NavMeshAgent))]
    public class BotSoldier : MonoBehaviour
    {
        public float sightRange = 26f;
        public float roamRadius = 14f;
        float _lingerUntil;
        public float reactionTime = 0.8f;
        [Tooltip("Bots deal less damage than players with the same gun.")] public float damageScale = 0.4f;
        public float accuracyMultiplier = 5f; // spread x this: bots are worse shots than players

        NavMeshAgent _agent;
        Health _health;
        Combatant _me;
        WeaponInstance _weapon;
        Combatant _target;
        float _seenAt = -1f, _nextShot, _reloadEnd, _nextThink, _nextShop;
        Transform _eye;

        public static Color TeamColor(int team) => Color.HSVToRGB((team * 0.137f) % 1f, 0.65f, 0.85f);

        public static BotSoldier Create(Vector3 pos, int team, string name, WeaponStats weapon)
        {
            var root = new GameObject("Bot_" + name);
            root.transform.position = pos;
            return Build(root, team, name, weapon, true);
        }

        /// Builds a bot on any GameObject. withBrain = false: visual + hittable copy only (network clients).
        public static BotSoldier Build(GameObject root, int team, string name, WeaponStats weapon, bool withBrain)
        {
            root.name = "Bot_" + name;
            var hp = root.GetOrAdd<Health>();
            hp.ResetHealth(100f);
            hp.regenPerSecond = 5f;
            var c = root.GetOrAdd<Combatant>();
            c.team = team; c.displayName = name; c.isBot = true;
            // md's soldier in a skin picked from the name (same on host and clients); graybox when missing.
            var model = CharacterAnimator.AttachSoldier(root, RandomSkin(name), local: false);
            if (!model) BuildGraybox(root, team);
            else
            {
                model.SetTeam(team);
                model.SetWeapon(weapon.id);
            }
            if (!withBrain) return null;

            var agent = root.AddComponent<NavMeshAgent>();
            agent.radius = 0.35f; agent.height = 2f; agent.speed = 5.5f; agent.angularSpeed = 720f; agent.acceleration = 25f;
            var bot = root.AddComponent<BotSoldier>();
            bot.SetWeapon(weapon);
            if (model) model.AimingSource = () => bot && bot._target;
            return bot;
        }

        public static string RandomSkin(string botName)
        {
            var skins = LobbyAssets.Load()?.skins;
            int i = CharacterAnimMath.PickIndex(botName, skins?.Count ?? 0);
            return i >= 0 ? skins[i].itemId : "skin_char_recruit";
        }

        static void BuildGraybox(GameObject root, int team)
        {
            var body = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            body.name = "Body";
            body.transform.SetParent(root.transform, false);
            body.transform.localPosition = new Vector3(0, 0.9f, 0);
            body.transform.localScale = new Vector3(0.7f, 0.9f, 0.7f);
            body.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.LitColor(TeamColor(team));
            var head = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            head.name = "Head";
            head.transform.SetParent(root.transform, false);
            head.transform.localPosition = new Vector3(0, 1.95f, 0);
            head.transform.localScale = Vector3.one * 0.38f;
            head.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.LitColor(TeamColor(team) * 0.7f);
            var visor = GameObject.CreatePrimitive(PrimitiveType.Cube);
            visor.name = "Visor";
            Object.Destroy(visor.GetComponent<Collider>());
            visor.transform.SetParent(head.transform, false);
            visor.transform.localPosition = new Vector3(0, 0.05f, 0.42f);
            visor.transform.localScale = new Vector3(0.7f, 0.25f, 0.2f);
            visor.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.Glow(new Color(1f, 0.6f, 0.1f), 3f);
        }

        public void SetWeapon(WeaponStats stats)
        {
            _weapon = new WeaponInstance(stats);
            if (TryGetComponent<CharacterAnimator>(out var ca)) ca.SetWeapon(stats.id);
        }
        public WeaponInstance Weapon => _weapon;

        void Awake()
        {
            _agent = GetComponent<NavMeshAgent>();
            _health = GetComponent<Health>();
            _me = GetComponent<Combatant>();
            _eye = new GameObject("Eye").transform;
            _eye.SetParent(transform, false);
            _eye.localPosition = new Vector3(0, 1.65f, 0);
            _health.Died += _ => Die();
            _health.DamagedBy += (_, src) =>
            {
                // Turn to face whoever shot us.
                var c = src ? src.GetComponent<Combatant>() : null;
                if (c && c.team != _me.team && !_target) { _target = c; _seenAt = Time.time; }
            };
        }

        void Update()
        {
            var mode = BattleMode.Instance;
            if (_health.IsDead || !mode || mode.MatchOver || !_agent.isOnNavMesh) return;

            if (Time.time >= _nextThink)
            {
                _nextThink = Time.time + 0.25f;
                Think(mode);
            }
            if (Time.time >= _nextShop) { _nextShop = Time.time + 5f; Shop(mode); }

            if (mode.InGracePeriod) _target = null;
            if (_target && !_target.Health.IsDead)
            {
                var look = _target.transform.position - transform.position; look.y = 0;
                if (look.sqrMagnitude > 0.01f)
                    transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(look), 540f * Time.deltaTime);
                if (Time.time - _seenAt >= reactionTime && CanSee(_target)) TryShoot();
            }
        }

        void Think(BattleMode mode)
        {
            // Pick the closest visible enemy
            if (!mode.InGracePeriod && (!_target || _target.Health.IsDead || !CanSee(_target)))
            {
                var next = mode.Combatants
                    .Where(c => c && c.team != _me.team && !c.Health.IsDead)
                    .OrderBy(c => (c.transform.position - transform.position).sqrMagnitude)
                    .FirstOrDefault(c => (c.transform.position - transform.position).sqrMagnitude < sightRange * sightRange && CanSee(c));
                if (next != _target) { _target = next; _seenAt = Time.time; }
            }

            bool outside = !mode.InsideZone(transform.position);
            var nc = mode.NextZoneRadius > 1f ? mode.NextZoneCenter : mode.ZoneCenter;
            float nr = mode.NextZoneRadius > 1f ? mode.NextZoneRadius : mode.ZoneRadius;
            bool outsideNext = (new Vector2(transform.position.x, transform.position.z) - nc).magnitude > nr;
            bool mustRotate = outside || (outsideNext && mode.Shrinking);
            bool arrived = !_agent.pathPending && (!_agent.hasPath || _agent.remainingDistance < 2f);
            if (!mustRotate && !_target && arrived && _lingerUntil <= 0f)
                _lingerUntil = Time.time + Random.Range(2f, 7f);   // stop and "loot" for a moment
            bool lingering = Time.time < _lingerUntil;
            if (mustRotate || (!_target && arrived && !lingering))
            {
                _lingerUntil = 0f;
                Vector2 p2;
                if (mustRotate) p2 = nc + Random.insideUnitCircle * Mathf.Max(2f, nr * 0.7f);   // run into the zone
                else
                {
                    // Roam and loot near where we are; stay inside the next circle if we already are.
                    var here = new Vector2(transform.position.x, transform.position.z);
                    p2 = here + Random.insideUnitCircle * roamRadius;
                    if (!outsideNext && (p2 - nc).magnitude > nr) p2 = nc + (p2 - nc).normalized * nr * 0.9f;
                }
                if (NavMesh.SamplePosition(new Vector3(p2.x, 0, p2.y), out var hit, 8f, NavMesh.AllAreas))
                    _agent.SetDestination(hit.position);
            }
            else if (_target)
            {
                // Strafe a bit while fighting instead of standing still
                var away = (transform.position - _target.transform.position).normalized;
                var side = Vector3.Cross(Vector3.up, away) * (Random.value < 0.5f ? -1 : 1);
                float dist = Vector3.Distance(transform.position, _target.transform.position);
                var wish = transform.position + side * 3f + (dist < 8f ? away * 3f : -away * 2f);
                if (NavMesh.SamplePosition(wish, out var hit, 3f, NavMesh.AllAreas)) _agent.SetDestination(hit.position);
            }
        }

        bool CanSee(Combatant c)
        {
            var targetPoint = c.transform.position + Vector3.up * 1.4f;
            var dir = targetPoint - _eye.position;
            float dist = dir.magnitude;
            if (dist > sightRange) return false;
            var hits = Physics.RaycastAll(_eye.position, dir / dist, dist, ~0, QueryTriggerInteraction.Ignore);
            float best = float.MaxValue; Transform first = null;
            foreach (var h in hits)
            {
                if (h.collider.transform.IsChildOf(transform)) continue;
                if (h.distance < best) { best = h.distance; first = h.collider.transform; }
            }
            return first == null || first.IsChildOf(c.transform);
        }

        void TryShoot()
        {
            if (_weapon == null || Time.time < _nextShot) return;
            if (Time.time < _reloadEnd) return;
            if (_weapon.Ammo <= 0)
            {
                _reloadEnd = Time.time + _weapon.ReloadSeconds;
                _weapon.Ammo = _weapon.MagazineSize;
                return;
            }
            _weapon.Ammo--;
            _nextShot = Time.time + _weapon.FireInterval * (_weapon.Stats.automatic ? 1.8f : 2.2f);
            var aim = (_target.transform.position + Vector3.up * 1.3f) - _eye.position;
            WeaponFire.Fire(_weapon, new Ray(_eye.position, aim.normalized), gameObject, accuracyMultiplier, _eye.position + transform.forward * 0.5f, damageScale);
        }

        void Shop(BattleMode mode)
        {
            int tier = _weapon?.Stats.tier ?? 0;
            var offers = WeaponCatalog.BattleOffers(mode.TeamPoints(_me.team), tier, new System.Random(_me.displayName.GetHashCode() ^ (int)Time.time));
            var best = offers.LastOrDefault(o => o.tier > tier);
            if (best != null) mode.TryBuyOffer(_me, best);
        }

        void Die()
        {
            _agent.isStopped = true;
            CharacterAnimator.PlayDeath(gameObject);
            Destroy(gameObject, 4f);
        }
    }
}
