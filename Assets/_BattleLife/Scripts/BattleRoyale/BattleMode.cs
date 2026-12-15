using System.Collections;
using System.Collections.Generic;
using System.Linq;
using BattleLife.Core;
using BattleLife.Network;
using BattleLife.Weapons;
using Unity.Netcode;
using UnityEngine;

namespace BattleLife.BattleRoyale
{
    /// <summary>Battle for Life rules at runtime: teams, shared team points, shrinking zone, placements.</summary>
    public class BattleMode : MonoBehaviour
    {
        public static BattleMode Instance { get; private set; }

        public readonly List<Combatant> Combatants = new();
        readonly Dictionary<int, int> _teamPoints = new();
        readonly Dictionary<int, int> _teamPlacement = new();

        public Vector2 ZoneCenter { get; private set; }
        public float ZoneRadius { get; private set; }
        public Vector2 NextZoneCenter { get; private set; }
        public float NextZoneRadius { get; private set; }
        public int Phase { get; private set; }
        public bool Shrinking { get; private set; }
        public float PhaseTimer { get; private set; }
        public float ZoneDps => BattleRules.Phases[Mathf.Clamp(Phase, 0, BattleRules.Phases.Length - 1)].damagePerSecond;
        public bool MatchOver { get; private set; }
        /// First seconds of the match: nobody can be damaged, so everyone can loot and spread out.
        public float gracePeriod = 20f;
        float _startTime;
        public bool InGracePeriod => Replica ? St.GraceLeft.Value > 0f : _started && Time.time - _startTime < gracePeriod;
        public float GraceRemaining => Replica ? St.GraceLeft.Value : Mathf.Max(0f, gracePeriod - (Time.time - _startTime));
        public int TotalPlayers { get; private set; }
        public int WinningTeam { get; private set; } = -1;

        public int AliveCount => Replica ? St.Alive.Value : Combatants.Count(c => c && !c.Health.IsDead);
        public int TeamsAlive => Replica ? St.TeamsAlive.Value : Combatants.Where(c => c && !c.Health.IsDead).Select(c => c.team).Distinct().Count();

        /// Network client: shows the host's match, runs no rules of its own.
        public bool Replica { get; private set; }
        static NetMatchState St => NetMatchState.Instance;
        bool _started;
        NetMatchState _hostState;

        public System.Action<Combatant, int, int> LocalPlayerOut; // (player, placement, playersLeft)
        public System.Action<string> KillFeed;

        System.Random _rng;
        LineRenderer[] _rings;

        void Awake() => Instance = this;

        public void Begin(Vector2 mapCenter, float startRadius, int seed)
        {
            _rng = new System.Random(seed);
            ZoneCenter = mapCenter; ZoneRadius = startRadius;
            NextZoneRadius = BattleRules.Phases[0].radius;
            NextZoneCenter = BattleRules.NextCenter(ZoneCenter, ZoneRadius, NextZoneRadius, _rng);
            TotalPlayers = Combatants.Count;
            _startTime = Time.time;
            _started = true;
            BuildZoneVisual();
            StartCoroutine(ZoneLoop());
            if (NetBootstrap.IsRunning)
            {
                _hostState = Object.Instantiate(NetBootstrap.Prefab("NetMatchState")).GetComponent<NetMatchState>();
                _hostState.NetworkObject.Spawn(true);
            }
        }

        /// Network clients: zone visuals only, everything else comes from the host.
        public void BeginReplica()
        {
            Replica = true;
            BuildZoneVisual();
        }

        public void Register(Combatant c)
        {
            Combatants.Add(c);
            _teamPoints.TryAdd(c.team, 0);
            c.Health.Invulnerable = () => InGracePeriod;
            c.Health.DamagedBy += (amount, src) => OnDamaged(c, amount, src);
            c.Health.Died += killer => OnDied(c, killer);
        }

        public int TeamPoints(int team)
        {
            if (Replica) return NetPlayer.Local ? NetPlayer.Local.TeamPoints.Value : 0;
            return _teamPoints.TryGetValue(team, out var p) ? p : 0;
        }
        public void AddPoints(int team, int points) { if (!MatchOver) _teamPoints[team] = TeamPoints(team) + points; }

        public bool TrySpend(int team, int points)
        {
            if (points < 0 || TeamPoints(team) < points) return false;
            _teamPoints[team] -= points;
            return true;
        }

        public bool InsideZone(Vector3 p) => (new Vector2(p.x, p.z) - ZoneCenter).sqrMagnitude <= ZoneRadius * ZoneRadius;

        void OnDamaged(Combatant victim, float amount, GameObject source)
        {
            if (!source) return;
            var attacker = source.GetComponent<Combatant>();
            if (attacker && attacker.team != victim.team) AddPoints(attacker.team, BattleRules.DamagePoints(amount));
        }

        void OnDied(Combatant victim, GameObject killer)
        {
            var k = killer ? killer.GetComponent<Combatant>() : null;
            if (k && k.team != victim.team) AddPoints(k.team, BattleRules.PointsPerKill);
            Debug.Log($"[BattleLife] {victim.displayName} died t={Time.time - _startTime:0}s killer={(k ? k.displayName : killer ? killer.name : "zone")} " +
                      $"dist={(killer ? Vector3.Distance(killer.transform.position, victim.transform.position) : -1):0}m inZone={InsideZone(victim.transform.position)}");
            string feed = k ? $"{k.displayName}  >  {victim.displayName}" : $"{victim.displayName} was lost to the zone";
            KillFeed?.Invoke(feed);
            if (_hostState) _hostState.KillFeedRpc(feed);

            int playersLeft = AliveCount;
            bool teamWiped = Combatants.Where(c => c.team == victim.team).All(c => c.Health.IsDead);
            if (teamWiped && !_teamPlacement.ContainsKey(victim.team))
                _teamPlacement[victim.team] = BattleRules.PlacementOnElimination(TeamsAlive);

            int placement = _teamPlacement.TryGetValue(victim.team, out var pl) ? pl : TeamsAlive;
            if (victim.isLocalPlayer) LocalPlayerOut?.Invoke(victim, placement, playersLeft);
            else if (victim.TryGetComponent<NetPlayer>(out var np)) np.EliminatedRpc(placement, playersLeft);

            if (TeamsAlive <= 1 && !MatchOver)
            {
                MatchOver = true;
                var winner = Combatants.FirstOrDefault(c => !c.Health.IsDead);
                WinningTeam = winner ? winner.team : -1;
                if (winner) _teamPlacement[winner.team] = 1;
                foreach (var alive in Combatants.Where(c => c && !c.Health.IsDead))
                {
                    if (alive.isLocalPlayer) LocalPlayerOut?.Invoke(alive, 1, AliveCount);
                    else if (alive.TryGetComponent<NetPlayer>(out var wnp)) wnp.EliminatedRpc(1, AliveCount);
                }
            }
        }

        public int PlacementOf(int team) => _teamPlacement.TryGetValue(team, out var p) ? p : TeamsAlive;

        IEnumerator ZoneLoop()
        {
            for (Phase = 0; Phase < BattleRules.Phases.Length && !MatchOver; Phase++)
            {
                var ph = BattleRules.Phases[Phase];
                Shrinking = false;
                for (PhaseTimer = ph.waitSeconds; PhaseTimer > 0; PhaseTimer -= Time.deltaTime) yield return null;

                Shrinking = true;
                Vector2 fromC = ZoneCenter; float fromR = ZoneRadius;
                for (float t = 0; t < ph.shrinkSeconds; t += Time.deltaTime)
                {
                    PhaseTimer = ph.shrinkSeconds - t;
                    float k = t / ph.shrinkSeconds;
                    ZoneCenter = Vector2.Lerp(fromC, NextZoneCenter, k);
                    ZoneRadius = Mathf.Lerp(fromR, NextZoneRadius, k);
                    yield return null;
                }
                ZoneCenter = NextZoneCenter; ZoneRadius = NextZoneRadius;

                foreach (var team in Combatants.Where(c => !c.Health.IsDead).Select(c => c.team).Distinct().ToList())
                    AddPoints(team, BattleRules.PointsPerPhaseSurvived);

                if (Phase + 1 < BattleRules.Phases.Length)
                {
                    NextZoneRadius = BattleRules.Phases[Phase + 1].radius;
                    NextZoneCenter = BattleRules.NextCenter(ZoneCenter, ZoneRadius, NextZoneRadius, _rng);
                }
            }
            Shrinking = false;
        }

        void Update()
        {
            if (Replica)
            {
                if (St)
                {
                    ZoneCenter = St.ZoneCenter.Value; ZoneRadius = St.ZoneRadius.Value;
                    NextZoneCenter = St.NextCenter.Value; NextZoneRadius = St.NextRadius.Value;
                    Phase = St.Phase.Value; Shrinking = St.Shrinking.Value; PhaseTimer = St.PhaseTimer.Value;
                    TotalPlayers = St.TotalPlayers.Value; MatchOver = St.MatchOver.Value;
                }
                UpdateZoneVisual();
                return;
            }
            if (_hostState) PushState();
            UpdateZoneVisual();
            if (MatchOver || !_started) return; // the winner never dies to the zone after the match is decided
            // Zone damage (attributed to nobody)
            float dps = ZoneDps;
            foreach (var c in Combatants)
                if (c && !c.Health.IsDead && !InsideZone(c.transform.position))
                    c.Health.TakeDamage(dps * Time.deltaTime, null);
        }

        void PushState()
        {
            var st = _hostState;
            st.ZoneCenter.Value = ZoneCenter; st.ZoneRadius.Value = ZoneRadius;
            st.NextCenter.Value = NextZoneCenter; st.NextRadius.Value = NextZoneRadius;
            st.Phase.Value = Phase; st.Shrinking.Value = Shrinking;
            if (Mathf.Abs(st.PhaseTimer.Value - PhaseTimer) > 0.25f) st.PhaseTimer.Value = PhaseTimer;
            st.Alive.Value = AliveCount; st.TeamsAlive.Value = TeamsAlive; st.TotalPlayers.Value = TotalPlayers;
            float grace = GraceRemaining;
            if (Mathf.Abs(st.GraceLeft.Value - grace) > 0.25f || grace == 0f) st.GraceLeft.Value = grace;
            st.MatchOver.Value = MatchOver;
            foreach (var c in Combatants)
                if (c && c.TryGetComponent<NetPlayer>(out var np)) np.TeamPoints.Value = TeamPoints(c.team);
        }

        void BuildZoneVisual()
        {
            float[] heights = { 0.3f, 4f, 10f, 18f, 30f };
            _rings = new LineRenderer[heights.Length];
            for (int i = 0; i < heights.Length; i++)
            {
                var go = new GameObject("ZoneRing");
                go.transform.SetParent(transform, false);
                go.transform.position = Vector3.up * heights[i];
                var lr = go.AddComponent<LineRenderer>();
                lr.loop = true; lr.positionCount = 96; lr.useWorldSpace = false;
                lr.widthMultiplier = i == 0 ? 0.5f : 0.25f;
                lr.sharedMaterial = GrayboxMaterials.Glow(new Color(0.2f, 0.55f, 1f), 5f);
                lr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                _rings[i] = lr;
            }
        }

        void UpdateZoneVisual()
        {
            if (_rings == null) return;
            foreach (var lr in _rings)
            {
                lr.transform.position = new Vector3(ZoneCenter.x, lr.transform.position.y, ZoneCenter.y);
                for (int i = 0; i < lr.positionCount; i++)
                {
                    float a = i / (float)lr.positionCount * Mathf.PI * 2f;
                    lr.SetPosition(i, new Vector3(Mathf.Cos(a) * ZoneRadius, 0, Mathf.Sin(a) * ZoneRadius));
                }
            }
        }

        /// Battle "G" menu: buy one of the offered guns with team points.
        public bool TryBuyOffer(Combatant buyer, WeaponStats stats)
        {
            if (Replica)
            {
                // Ask the host; it spends the team points and sends the gun back.
                if (TeamPoints(buyer.team) < stats.matchPrice || !NetPlayer.Local) return false;
                NetPlayer.Local.BuyOfferRpc(stats.id);
                return true;
            }
            if (!TrySpend(buyer.team, stats.matchPrice)) return false;
            if (buyer.TryGetComponent<NetPlayer>(out var np) && !np.IsOwner) np.GiveWeaponRpc(stats.id);
            else if (buyer.TryGetComponent<WeaponHolder>(out var holder)) holder.Give(stats);
            if (buyer.TryGetComponent<BotSoldier>(out var bot)) bot.SetWeapon(stats);
            return true;
        }
    }
}
