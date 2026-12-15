using System.Collections;
using System.Collections.Generic;
using System.Linq;
using BattleLife.Core;
using BattleLife.Weapons;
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
        public bool InGracePeriod => Time.time - _startTime < gracePeriod;
        public float GraceRemaining => Mathf.Max(0f, gracePeriod - (Time.time - _startTime));
        public int TotalPlayers { get; private set; }
        public int WinningTeam { get; private set; } = -1;

        public int AliveCount => Combatants.Count(c => c && !c.Health.IsDead);
        public int TeamsAlive => Combatants.Where(c => c && !c.Health.IsDead).Select(c => c.team).Distinct().Count();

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
            foreach (var c in Combatants) c.Health.Invulnerable = () => InGracePeriod;
            BuildZoneVisual();
            StartCoroutine(ZoneLoop());
        }

        public void Register(Combatant c)
        {
            Combatants.Add(c);
            _teamPoints.TryAdd(c.team, 0);
            c.Health.DamagedBy += (amount, src) => OnDamaged(c, amount, src);
            c.Health.Died += killer => OnDied(c, killer);
        }

        public int TeamPoints(int team) => _teamPoints.TryGetValue(team, out var p) ? p : 0;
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
            KillFeed?.Invoke(k ? $"{k.displayName}  ⟶  {victim.displayName}" : $"{victim.displayName} was lost to the zone");

            int playersLeft = AliveCount;
            bool teamWiped = Combatants.Where(c => c.team == victim.team).All(c => c.Health.IsDead);
            if (teamWiped && !_teamPlacement.ContainsKey(victim.team))
                _teamPlacement[victim.team] = BattleRules.PlacementOnElimination(TeamsAlive);

            if (victim.isLocalPlayer)
                LocalPlayerOut?.Invoke(victim, _teamPlacement.TryGetValue(victim.team, out var pl) ? pl : TeamsAlive, playersLeft);

            if (TeamsAlive <= 1 && !MatchOver)
            {
                MatchOver = true;
                var winner = Combatants.FirstOrDefault(c => !c.Health.IsDead);
                WinningTeam = winner ? winner.team : -1;
                if (winner) _teamPlacement[winner.team] = 1;
                var local = Combatants.FirstOrDefault(c => c.isLocalPlayer && !c.Health.IsDead);
                if (local) LocalPlayerOut?.Invoke(local, 1, 1);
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
            UpdateZoneVisual();
            if (MatchOver) return; // the winner never dies to the zone after the match is decided
            // Zone damage (attributed to nobody)
            float dps = ZoneDps;
            foreach (var c in Combatants)
                if (c && !c.Health.IsDead && !InsideZone(c.transform.position))
                    c.Health.TakeDamage(dps * Time.deltaTime, null);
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
            if (!TrySpend(buyer.team, stats.matchPrice)) return false;
            buyer.GetComponent<WeaponHolder>()?.Give(stats);
            buyer.GetComponent<BotSoldier>()?.SetWeapon(stats);
            return true;
        }
    }
}
