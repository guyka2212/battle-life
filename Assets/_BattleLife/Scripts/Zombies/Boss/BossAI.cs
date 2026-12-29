using System.Collections.Generic;
using BattleLife.Core;
using BattleLife.Network;
using BattleLife.Player;
using UnityEngine;
using UnityEngine.AI;

namespace BattleLife.Zombies
{
    /// <summary>A boss's brain, on the host (or offline) only: entrance over the arena wall, chase on its own wide
    /// navmesh, md's attacks with their full warning and damage at the clip's hit times, Roar at half health,
    /// Stagger when its boils break, Hit now and then, Death. Everything it plays goes through BossBody, which
    /// NetBoss mirrors to clients. Profile-driven, so the Brood reuses it.</summary>
    [RequireComponent(typeof(BossBody))]
    public class BossAI : MonoBehaviour
    {
        public static int Alive { get; private set; }
        /// Host: an attack started (clip name) - for sounds; clients see the clip through NetBoss.
        public static event System.Action<BossAI, string> AttackStarted;

        public enum State { Entrance, Notice, Chase, Turn, Attack, React, Dead }

        public State Now { get; private set; }
        public int Stage { get; private set; }
        public string LastAttack { get; private set; }
        public BossBody Body => _body;
        /// Attacks started, by clip (tests and the video probe read it).
        public readonly Dictionary<string, int> AttackCount = new();
        /// Player hits landed, by clip.
        public readonly Dictionary<string, int> HitCount = new();

        BossBody _body;
        BossProfile P;
        NavMeshAgent _agent;
        Health _hp;
        Transform _target;
        float _retarget, _nextAttack, _nextHitReact, _boilDamage;
        bool _roared, _staggerQueued, _counted;
        // entrance
        Entry _entry;
        bool _landed;
        // attack
        BossAttack _atk;
        int _hitIndex;
        readonly HashSet<Health> _struck = new();
        // turn
        Quaternion _turnFrom;
        float _noTurnUntil;
        float _turnDeg;
        // indoor targets
        Vector3? _spot;
        float _nextSpot, _atSpotSince = -1f, _lastAttackAt = -100f, _nearTargetSince = -1f;
        readonly List<Vector3> _badSpots = new();
        // stuck watchdog
        Vector3 _stuckFrom;
        float _stuckSince;

        /// Where the boss climbs in: root at `start` (8 m inside the wall's inner face), facing `forward`,
        /// sliding `extra` metres further in while it drops down.
        public struct Entry
        {
            public Vector3 start, forward;
            public float extra;
            public Vector3 Landing => start + forward * extra;
        }

        public static BossAI Create(GameObject root, BossProfile p, int stage, int players, Entry entry)
        {
            var body = BossBody.Build(root, p);
            var hp = body.Health;
            hp.ResetHealth(BossRules.Health(p.baseHealth, stage, players));
            var ai = root.AddComponent<BossAI>();
            ai._players = Mathf.Max(1, players);
            ai.Begin(stage, entry);
            return ai;
        }

        /// qa #12: a player who joins mid-fight raises his health for the bigger team, as a share of what is left.
        void CountPlayers()
        {
            int n = 0;
            foreach (var p in GameObject.FindGameObjectsWithTag("Player")) n++;
            int more = BossRules.PlayersForHealth(_players, n);
            if (more == _players || !P) return;
            _players = more;
            _hp.RescaleMax(BossRules.Health(P.baseHealth, Stage, _players));
        }

        void Begin(int stage, Entry e)
        {
            _body = GetComponent<BossBody>();
            _hp = GetComponent<Health>();
            P = _body.Profile;
            Stage = stage;
            _entry = e;
            transform.SetPositionAndRotation(e.start, Quaternion.LookRotation(e.forward));
            _hp.Invulnerable = () => !_landed;   // no damage to or from him before he lands
            _hp.Died += OnDied;
            _hp.Damaged += OnDamaged;
            DamageRouter.Dealt += OnDealt;
            Alive++; _counted = true;
            _body.Landed = false;
            Go(State.Entrance, P.entranceClip);
        }

        void OnDestroy()
        {
            DamageRouter.Dealt -= OnDealt;
            if (_counted) { Alive--; _counted = false; }
        }

        void Go(State s, string clip = null)
        {
            Now = s;
            if (clip != null) _body.Play(clip);
        }

        // ------------------------------------------------------------------ update

        int _players = 1;
        float _nextCount;

        void Update()
        {
            if (Now == State.Dead) return;
            if (Time.time >= _nextCount) { _nextCount = Time.time + 1f; CountPlayers(); }
            if (Time.time >= _retarget || !TargetAlive()) { _target = ClosestPlayer(transform.position); _retarget = Time.time + 0.5f; }
            _body.AimAt = _target && Now != State.Entrance ? _target.position + Vector3.up * 1.2f : null;
            switch (Now)
            {
                case State.Entrance: TickEntrance(); break;
                case State.Notice:
                case State.React: if (_body.Finished) Go(State.Chase); break;
                case State.Turn: TickTurn(); break;
                case State.Attack: TickAttack(); break;
                case State.Chase: TickChase(); break;
            }
        }

        bool TargetAlive() => _target && !DeadCheck.IsDead(_target.gameObject);

        void TickEntrance()
        {
            float t = _body.ClipTime;
            transform.position = _entry.start + _entry.forward * BossRules.EntranceSlide(_entry.extra, t, P.entranceSlideFrom, P.entranceSlideTo);
            if (!_landed && t >= P.entranceLand)
            {
                Land();
                foreach (var h in Players())
                {
                    float d = Flat(h.transform.position - transform.position).magnitude;
                    if (d <= P.entranceLandRadius && ZombieAI.Unblocked(transform.position + Vector3.up, h.transform.position + Vector3.up, transform, h.transform))
                        Hurt(h, 30f, "Entrance");
                }
            }
            if (_body.Finished)
            {
                EnableAgent();
                Go(State.Notice, "Notice");
            }
        }

        /// He touches down: from now on he takes and deals damage.
        public void Land() { _landed = true; _body.Landed = true; }
        public bool HasLanded => _landed;

        void EnableAgent()
        {
            if (_agent) return;
            BossNav.Ensure(P);
            _agent = gameObject.AddComponent<NavMeshAgent>();
            _agent.agentTypeID = BossNav.AgentTypeId;
            _agent.radius = P.navRadius;
            _agent.height = P.navHeight;
            _agent.speed = P.moveSpeed;
            _agent.acceleration = 6f;
            _agent.angularSpeed = 0f;
            _agent.updateRotation = false;
            _agent.autoBraking = true;
            _agent.stoppingDistance = 0.3f;
            if (BossNav.Sample(transform.position, 6f, out var on)) _agent.Warp(on);
            _stuckFrom = transform.position; _stuckSince = Time.time;
        }

        void TickChase()
        {
            if (!_roared && _hp.Current <= _hp.max * 0.5f) { _roared = true; Stop(); Go(State.React, "Roar"); return; }
            if (_staggerQueued) { _staggerQueued = false; Stop(); Go(State.React, "Stagger"); return; }
            if (!_target || DebugHold) { Stop(); Idle(); return; }

            bool indoor = !CanWalkUpTo(_target.position, out var near);
            // qa #7: an open platform above his reach on foot: he stands beside it and slams or bites up onto it
            bool platform = indoor && OnOpenPlatform(_target.position);
            Vector3 goal = indoor ? _target.position : near;
            if (indoor)
            {
                if (_spot == null || Time.time >= _nextSpot)
                {
                    _spot = platform ? FindPlatformSpot(_target.position) : FindReachSpot(_target.position);
                    _nextSpot = Time.time + 3f;
                }
                if (_spot is { } s) goal = s;
                else if (BossNav.Sample(_target.position, 12f, out var closest)) goal = closest;   // no spot reaches him: wait as close as he can get
            }
            else _spot = null;

            // attack when one fits from here
            if (Time.time >= _nextAttack)
            {
                var atk = Choose(_target, indoor && !platform, out float off);
                if (atk != null)
                {
                    if (Mathf.Abs(off) <= 20f) { StartAttack(atk); return; }
                    if (Mathf.Abs(off) >= P.minTurn) { StartTurn(off); return; }
                    Stop(); Face(_target.position, 40f); Idle(); return;
                }
            }

            // move
            float stopAt = indoor ? 0.5f : 4.2f;
            float dist = Flat((indoor ? goal : _target.position) - transform.position).magnitude;
            if (!_agent || !_agent.isOnNavMesh) { Idle(); return; }
            if (dist > stopAt)
            {
                _agent.isStopped = false;
                if (Time.frameCount % 10 == 0 || !_agent.hasPath) _agent.SetDestination(goal);
                var want = _agent.desiredVelocity;
                if (want.sqrMagnitude > 0.01f)
                {
                    float a = Vector3.SignedAngle(transform.forward, Flat(want), Vector3.up);
                    if (Mathf.Abs(a) > 75f && _agent.velocity.magnitude < 0.6f && Time.time > _noTurnUntil) { StartTurn(a); return; }
                    Face(transform.position + want, 45f);
                }
                float speed = Flat(_agent.velocity).magnitude;
                if (speed > 0.3f) Walk(speed); else Idle();
                Watchdog(goal);
            }
            else
            {
                Stop();
                Face(_target.position, 40f);
                Idle();
                _stuckFrom = transform.position; _stuckSince = Time.time;
                // at a reach spot that turned out not to work: try another
                if (indoor && _spot is { } here)
                {
                    if (_atSpotSince < 0f) _atSpotSince = Time.time;
                    else if (Time.time - _atSpotSince > 3f) { _badSpots.Add(here); if (_badSpots.Count > 12) _badSpots.RemoveAt(0); _spot = null; _atSpotSince = -1f; }
                }
            }
            if (dist > stopAt) _atSpotSince = -1f;

            // qa #7: never stands near a player for long without an attack: the reach spot he is using is no good
            float flatToTarget = Flat(_target.position - transform.position).magnitude;
            if (indoor && flatToTarget < 11f)
            {
                if (_nearTargetSince < 0f) _nearTargetSince = Time.time;
                if (BossRules.GiveUpSpot(Time.time - Mathf.Max(_nearTargetSince, _lastAttackAt)) && _spot is { } bad)
                {
                    _badSpots.Add(bad); if (_badSpots.Count > 12) _badSpots.RemoveAt(0);
                    _spot = null; _nearTargetSince = Time.time;
                }
            }
            else _nearTargetSince = -1f;
        }

        void Idle() { if (_body.Current == null || _body.Current.name != "Idle") _body.Play("Idle"); }

        void Walk(float speed)
        {
            if (_body.Current == null || _body.Current.name != "Walk") _body.Play("Walk");
            _body.SetRate("Walk", Mathf.Clamp(speed / P.walkClipSpeed, 0.5f, 1.5f));
        }

        void Stop()
        {
            if (_agent && _agent.isOnNavMesh) { _agent.isStopped = true; _agent.velocity = Vector3.zero; }
        }

        void Face(Vector3 at, float degPerSec)
        {
            var d = Flat(at - transform.position);
            if (d.sqrMagnitude < 0.01f) return;
            transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(d), degPerSec * Time.deltaTime);
        }

        /// The player stands where he can walk up to: his wide mesh comes within 4 m of the player's feet at the same
        /// level (a player tucked against cover still counts as outside; one in a building or on a storey does not).
        bool CanWalkUpTo(Vector3 target, out Vector3 near)
        {
            near = target;
            if (!BossNav.Sample(target, 4.5f, out near)) return false;
            if (Flat(near - target).magnitude > 4f || Mathf.Abs(near.y - target.y) > 1.5f) return false;
            return BossNav.Connected(transform.position, near);
        }

        /// Never stuck for good: no progress for 5 s -> a fresh path; 10 s -> back onto the mesh where it stands.
        void Watchdog(Vector3 goal)
        {
            if ((transform.position - _stuckFrom).sqrMagnitude > 0.5f * 0.5f) { _stuckFrom = transform.position; _stuckSince = Time.time; return; }
            float stuck = Time.time - _stuckSince;
            if (stuck > 10f)
            {
                if (BossNav.Sample(transform.position, 8f, out var on)) _agent.Warp(on);
                _stuckFrom = transform.position; _stuckSince = Time.time;
                Unsticks++;
            }
            else if (stuck > 5f && _agent.hasPath && Time.frameCount % 30 == 0)
            {
                _agent.ResetPath();
                _agent.SetDestination(goal);
            }
        }

        public int Unsticks { get; private set; }

        /// Tests and the video probe: he stands still until DebugAttack starts one of his attacks.
        public bool DebugHold { get; set; }
        public bool DebugAttack(string clip)
        {
            var a = P.Attack(clip);
            if (a == null || Now != State.Chase) return false;
            StartAttack(a);
            return true;
        }

        // ------------------------------------------------------------------ turns

        void StartTurn(float degrees)
        {
            Stop();
            _turnDeg = Mathf.Clamp(Mathf.Abs(degrees), P.minTurn, P.turnDegrees) * Mathf.Sign(degrees);
            _turnFrom = transform.rotation;
            Go(State.Turn, degrees < 0 ? "Turn_L" : "Turn_R");
        }

        void TickTurn()
        {
            float t = _body.ClipTime;
            transform.rotation = _turnFrom * Quaternion.Euler(0f, BossRules.TurnYaw(_turnDeg, t, P.turnStart, P.turnDuration), 0f);
            if (t >= P.turnStart + P.turnDuration) { _noTurnUntil = Time.time + 1.5f; Go(State.Chase); }
        }

        // ------------------------------------------------------------------ attacks

        /// The attack that fits the target now (null = none). off = degrees the target is off the facing.
        BossAttack Choose(Transform target, bool indoor, out float off)
        {
            var to = Flat(target.position - transform.position);
            off = Vector3.SignedAngle(transform.forward, to, Vector3.up);
            var local = Local(target.position);
            var fits = new List<BossAttack>();
            foreach (var a in P.attacks)
            {
                if (a.indoor != indoor && !(indoor && a.shape == BossAttackShape.Worms)) continue;
                if (Fits(a, local, target, ignoreAngle: true)) fits.Add(a);
            }
            if (fits.Count == 0) return null;
            if (fits.Count > 1) fits.RemoveAll(a => a.clip == LastAttack);
            return fits[Random.Range(0, fits.Count)];
        }

        /// Is the target where this attack can reach it (boss-local x right, z forward)?
        bool Fits(BossAttack a, Vector2 local, Transform target, bool ignoreAngle)
        {
            // a target off to the side is first turned to: test as if facing it
            if (ignoreAngle) local = new Vector2(0f, local.magnitude);
            // hands and worms reach about 2.5 m up: a player on an upper storey behind a window is out of reach
            float up = target.position.y - transform.position.y;
            bool open = up > MaxReachUp && OpenAbove(target.position);
            if (a.shape != BossAttackShape.Shockwave && up > BossRules.ReachUp(open)) return false;
            if (open && up > MaxReachUp && a.shape != BossAttackShape.Slam && a.shape != BossAttackShape.Worms) return false;
            switch (a.shape)
            {
                case BossAttackShape.Slam: return (local - a.centre).magnitude <= a.fullRadius + 0.8f;
                case BossAttackShape.Sweep: return BossRules.InBand(local, 1.5f, a.reach - 0.8f, a.left * 0.6f, a.right * 0.6f);
                case BossAttackShape.Worms: return local.y >= 3.2f && local.y <= a.reach - 0.4f && (open ? ProbeClearFromAbove(target) : ProbeClear(target, 3.6f));
                case BossAttackShape.Shockwave: return local.magnitude <= a.radius - 1.2f;
                case BossAttackShape.ReachIn: return local.y >= a.minForward + 0.5f && local.y <= a.reach - BossRules.ReachInMargin && ProbeClear(target, 4.4f);
            }
            return false;
        }

        /// How far above his feet a player can stand and still be reached (upper floors are safe from him;
        /// the half wave of normal zombies climbs the stairs).
        public const float MaxReachUp = 2.5f;

        /// qa #7: nothing over the player's head (no roof or upper floor within 10 m): an open platform. He towers
        /// over it, so the hand slam and the worms reach up to BossRules.OpenReachUp there.
        public static bool OpenAbove(Vector3 feet)
        {
            var from = feet + Vector3.up * 2.0f;
            int n = Physics.RaycastNonAlloc(from, Vector3.up, UpHits, 10f, ~(1 << 2), QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++)
                if (!UpHits[i].collider.GetComponentInParent<Health>()) return false;   // characters don't count
            return true;
        }
        static readonly RaycastHit[] UpHits = new RaycastHit[8];

        /// Above his reach on foot, within OpenReachUp, nothing overhead.
        bool OnOpenPlatform(Vector3 target)
        {
            float up = target.y - transform.position.y;
            return up > MaxReachUp && up <= BossRules.OpenReachUp && OpenAbove(target);
        }

        /// Ground beside an open platform from where the slam or the worms reach the player on it.
        Vector3? FindPlatformSpot(Vector3 target)
        {
            Vector3? best = null; float bestD = float.MaxValue;
            float groundY = transform.position.y;
            foreach (float r in new[] { 4.6f, 5.2f, 5.8f, 6.4f, 7.0f })
                for (int k = 0; k < 24; k++)
                {
                    float ang = k * 15f * Mathf.Deg2Rad;
                    var c = new Vector3(target.x, groundY, target.z) + new Vector3(Mathf.Sin(ang), 0f, Mathf.Cos(ang)) * r;
                    if (!BossNav.Sample(c, 1.2f, out var on) || Mathf.Abs(on.y - groundY) > 1.5f) continue;
                    if (!BossRules.PlatformSpotReaches(Flat(target - on).magnitude)) continue;
                    if (_badSpots.Exists(b => (b - on).sqrMagnitude < 2f * 2f)) continue;
                    if (!BossNav.Connected(transform.position, on)) continue;
                    float d = (on - transform.position).sqrMagnitude;
                    if (d < bestD) { bestD = d; best = on; }
                }
            return best;
        }

        /// Hands and worms reach through an opening: a clear line from just short of the wall to the target.
        bool ProbeClear(Transform target, float ahead)
        {
            var dir = Flat(target.position - transform.position).normalized;
            var probe = transform.position + dir * ahead + Vector3.up * 1.3f;
            return ZombieAI.Unblocked(probe, target.position + Vector3.up * 1.1f, transform, target);
        }

        /// Onto an open platform: from his head height, a clear line down to the player.
        bool ProbeClearFromAbove(Transform target)
        {
            var dir = Flat(target.position - transform.position).normalized;
            var probe = transform.position + dir * 2.5f + Vector3.up * (target.position.y - transform.position.y + 2.2f);
            return ZombieAI.Unblocked(probe, target.position + Vector3.up * 1.1f, transform, target);
        }

        void StartAttack(BossAttack a)
        {
            Stop();
            _atk = a; _hitIndex = 0; _struck.Clear();
            _lastAttackAt = Time.time;
            LastAttack = a.clip;
            AttackCount[a.clip] = AttackCount.TryGetValue(a.clip, out var n) ? n + 1 : 1;
            Go(State.Attack, a.clip);
            AttackStarted?.Invoke(this, a.clip);
        }

        void TickAttack()
        {
            float t = _body.ClipTime;
            if (_atk.shape == BossAttackShape.Worms)
            {
                if (t >= _atk.FirstHit && t <= _atk.windowEnd) WormHits();
            }
            else
                while (_hitIndex < _atk.hits.Length && t >= _atk.hits[_hitIndex]) { ApplyHit(_atk); _hitIndex++; }
            if (_body.Finished || t >= _atk.length)
            {
                _nextAttack = Time.time + Random.Range(1.2f, 2.2f);
                Go(State.Chase);
            }
        }

        /// The attack lands now (at md's hit time) on every player it reaches with nothing solid in between.
        void ApplyHit(BossAttack a)
        {
            foreach (var h in Players())
            {
                if (_struck.Contains(h) && a.shape != BossAttackShape.ReachIn) continue;
                var p = h.transform.position;
                var local = Local(p);
                float rel = p.y - transform.position.y;
                float dmg = 0f; Vector3 from;
                switch (a.shape)
                {
                    case BossAttackShape.Slam:
                        bool onTop = rel > MaxReachUp && OpenAbove(p);
                        if (rel > BossRules.ReachUp(onTop)) continue;
                        dmg = BossRules.SlamDamage(a, (local - a.centre).magnitude);
                        from = World(a.centre) + Vector3.up * (onTop ? rel + 2f : 0.6f);   // onto a platform: the hand comes down from above
                        break;
                    case BossAttackShape.Sweep:
                        if (rel > a.heightMax || !BossRules.InBand(local, 0f, a.reach, a.left, a.right)) continue;
                        dmg = a.damage; from = transform.position + Vector3.up * 1f + transform.forward * 1.5f;
                        break;
                    case BossAttackShape.Shockwave:
                        if (local.magnitude > a.radius || Airborne(h)) continue;
                        dmg = a.damage; from = transform.position + Vector3.up * 0.5f;
                        break;
                    case BossAttackShape.ReachIn:
                        if (!BossRules.InBand(local, a.minForward, a.reach, a.left, a.right) || rel > 3f) continue;
                        dmg = a.damage; from = World(new Vector2(0f, 4.4f)) + Vector3.up * 1.3f;
                        break;
                    default: continue;
                }
                if (dmg <= 0f) continue;
                if (!ZombieAI.Unblocked(from, p + Vector3.up * 1.0f, transform, h.transform)) continue;   // never through walls
                _struck.Add(h);
                Hurt(h, dmg, a.clip);
            }
        }

        /// Worm_Strike: a short sphere sweep along each worm chain against the players' standing capsules.
        void WormHits()
        {
            foreach (var h in Players())
            {
                if (_struck.Contains(h)) continue;
                Capsule(h, out var a, out var b, out float r);
                bool hit = false; Vector3 at = default;
                foreach (var chain in _body.Worms)
                {
                    for (int i = 4; i < chain.Length - 1 && !hit; i++)
                        if (BossRules.SegmentDistance(chain[i].position, chain[i + 1].position, a, b) <= r + _atk.radius)
                        { hit = true; at = chain[i + 1].position; }
                    if (hit) break;
                }
                if (!hit || !_body.Head) continue;
                if (!ZombieAI.Unblocked(_body.Head.position, at, transform, h.transform)) continue;
                _struck.Add(h);
                Hurt(h, _atk.damage, _atk.clip);
            }
        }

        static void Capsule(Health h, out Vector3 a, out Vector3 b, out float r)
        {
            var p = h.transform.position;
            float height = 1.8f; r = 0.35f;
            if (h.TryGetComponent<CharacterController>(out var cc)) { height = cc.height; r = cc.radius; p += Vector3.up * (cc.center.y - cc.height * 0.5f); }
            a = p + Vector3.up * r; b = p + Vector3.up * Mathf.Max(r, height - r);
        }

        /// Jumped or rolled over the shockwave. The host's own player reads its motor; a client's player is a copy
        /// on the host with no motor running, so its roll comes from the flag its owner sends (NetPlayer.AnimState).
        static bool Airborne(Health h)
        {
            bool localRoll = h.TryGetComponent<PlayerMotor>(out var m) && m.enabled && m.State == MoveState.Roll;
            bool remoteRoll = h.TryGetComponent<NetPlayer>(out var np) && np.IsSpawned && !np.IsOwner && np.IsRolling;
            var p = h.transform.position + Vector3.up * 0.2f;
            bool grounded = Physics.Raycast(p, Vector3.down, 0.6f, ~(1 << 2), QueryTriggerInteraction.Ignore);
            return BossRules.DodgesShockwave(localRoll, remoteRoll, grounded);
        }

        void Hurt(Health h, float dmg, string what)
        {
            dmg = BossRules.CapHit(dmg, h.max);
            HitCount[what] = HitCount.TryGetValue(what, out var n) ? n + 1 : 1;
            h.GetComponent<IDamageable>()?.TakeDamage(dmg, gameObject);
        }

        // ------------------------------------------------------------------ indoor

        /// A spot on the boss's mesh, facing the target, from where hands or worms reach it through an opening.
        Vector3? FindReachSpot(Vector3 target)
        {
            Vector3? best = null; float bestD = float.MaxValue;
            foreach (float r in new[] { 5.4f, 6.0f, 6.6f, 7.1f, 7.6f })
                for (int k = 0; k < 24; k++)
                {
                    float ang = k * 15f * Mathf.Deg2Rad;
                    var c = target + new Vector3(Mathf.Sin(ang), 0f, Mathf.Cos(ang)) * r;
                    if (!BossNav.Sample(c - Vector3.up * 1.5f, 3f, out var on)) continue;
                    if (target.y - on.y > MaxReachUp + 0.5f) continue;   // an upper storey: no spot reaches it
                    float fd = Flat(target - on).magnitude;
                    if (!BossRules.SpotReaches(fd)) continue;           // where Reach_In / the worms actually reach, with room to stop short
                    if (_badSpots.Exists(b => (b - on).sqrMagnitude < 2f * 2f)) continue;
                    var dir = Flat(target - on).normalized;
                    var probe = on + dir * 4.4f + Vector3.up * 1.3f;
                    if (Physics.CheckSphere(probe, 0.25f, ~(1 << 2), QueryTriggerInteraction.Ignore)) continue;
                    if (!ZombieAI.Unblocked(probe, target + Vector3.up * 1.1f, transform, null)) continue;
                    if (!BossNav.Connected(transform.position, on)) continue;
                    float d = (on - transform.position).sqrMagnitude;
                    if (d < bestD) { bestD = d; best = on; }
                }
            return best;
        }

        // ------------------------------------------------------------------ damage taken

        void OnDamaged(float amount)
        {
            if (Now != State.Chase || Time.time < _nextHitReact || _hp.IsDead) return;
            _nextHitReact = Time.time + P.hitReactEvery;
            Stop();
            Go(State.React, "Hit");
        }

        void OnDealt(GameObject attacker, Health target, float dealt, bool crit, bool killed)
        {
            if (target != _hp || !crit || _hp.IsDead) return;
            _boilDamage += dealt;
            if (_boilDamage < P.stagger * _hp.max) return;
            _boilDamage = 0f;
            if (Now == State.Chase) { Stop(); Go(State.React, "Stagger"); }
            else _staggerQueued = true;
        }

        void OnDied(GameObject killer)
        {
            Now = State.Dead;
            _atk = null;
            if (_agent && _agent.isOnNavMesh) _agent.isStopped = true;
            if (_agent) _agent.enabled = false;
            _body.AimAt = null;
            _body.Play("Death");
            if (_counted) { Alive--; _counted = false; }
            ZombiesMode.Instance?.OnBossKilled(this, killer);
            if (Application.isPlaying) Destroy(gameObject, 12f);   // holds its last frame a while; on a network boss this despawns it for everyone
        }

        // ------------------------------------------------------------------ helpers

        Vector2 Local(Vector3 world)
        {
            var l = transform.InverseTransformPoint(world);
            return new Vector2(l.x, l.z);
        }

        Vector3 World(Vector2 local) => transform.TransformPoint(new Vector3(local.x, 0f, local.y));

        static Vector3 Flat(Vector3 v) => new(v.x, 0f, v.z);

        static readonly List<Health> PlayerList = new();

        static List<Health> Players()
        {
            PlayerList.Clear();
            foreach (var p in GameObject.FindGameObjectsWithTag("Player"))
                if (p.TryGetComponent<Health>(out var h) && !h.IsDead) PlayerList.Add(h);
            return PlayerList;
        }

        static Transform ClosestPlayer(Vector3 from)
        {
            Transform best = null; float bestD = float.MaxValue;
            foreach (var h in Players())
            {
                float d = (h.transform.position - from).sqrMagnitude;
                if (d < bestD) { bestD = d; best = h.transform; }
            }
            return best;
        }

        // ------------------------------------------------------------------ entrance choice

        /// Where to climb in: one of 12 places along the four walls whose landing (slid in up to maxExtra) is on the
        /// boss's mesh and joined to the arena, preferring 15-30 m from the nearest player and the longest slide.
        /// A player for the entrance choice: where they stand and where they look.
        public struct Viewer { public Vector3 position, forward; }

        /// Positions only (no view): the old choice by distance.
        public static Entry PickEntry(BossProfile p, float wallInnerHalf, IReadOnlyList<Vector3> players)
        {
            var v = new List<Viewer>();
            foreach (var q in players) v.Add(new Viewer { position = q, forward = Vector3.zero });
            return PickEntry(p, wallInnerHalf, v);
        }

        /// qa #5: prefer a spot the players really see him come over: the wall top and the landing point in a clear
        /// line from their eyes, and inside their view. Distance 15-30 m still counts, and never on top of anyone.
        public static Entry PickEntry(BossProfile p, float wallInnerHalf, IReadOnlyList<Viewer> players)
        {
            var dirs = new[] { Vector3.forward, Vector3.back, Vector3.right, Vector3.left };
            Entry best = default; float bestScore = float.MinValue; bool found = false;
            foreach (var n in dirs)
            {
                var along = Vector3.Cross(Vector3.up, n);
                foreach (float t in new[] { -14f, 0f, 14f })
                {
                    var start = n * (wallInnerHalf - p.entranceRootFromWall) + along * t;
                    for (float extra = Mathf.Min(6f, p.entranceMaxExtra); extra >= 0f; extra -= 3f)
                    {
                        var land = start - n * extra;
                        if (BossNav.Built && (!BossNav.Sample(land, 0.7f, out var on) || !BossNav.Connected(on, Vector3.zero))) continue;
                        float near = float.MaxValue; int sees = 0, inView = 0;
                        var top = start + n * p.entranceRootFromWall * 0.6f + Vector3.up * 9f;   // where he shows over the wall
                        var body = land + Vector3.up * 3f;
                        foreach (var q in players)
                        {
                            near = Mathf.Min(near, Vector3.Distance(Flat(q.position), Flat(land)));
                            var eye = q.position + Vector3.up * 1.6f;
                            bool clear = ZombieAI.Unblocked(eye, body, null, null) || ZombieAI.Unblocked(eye, top, null, null);
                            if (!clear) continue;
                            sees++;
                            if (q.forward.sqrMagnitude > 0.01f && BossRules.InView(q.forward, body - eye, 55f)) inView++;
                        }
                        if (players.Count == 0) near = 20f;
                        float score = BossRules.EntryScore(near, extra, sees, inView, p.entranceLandRadius) + Random.value;
                        if (score > bestScore) { bestScore = score; best = new Entry { start = start, forward = -n, extra = extra }; found = true; }
                        break;
                    }
                }
            }
            if (!found) best = new Entry { start = Vector3.forward * (wallInnerHalf - p.entranceRootFromWall), forward = Vector3.back, extra = 0f };
            return best;
        }
    }
}
