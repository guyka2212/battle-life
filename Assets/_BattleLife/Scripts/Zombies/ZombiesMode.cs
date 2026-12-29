using System.Collections;
using System.Collections.Generic;
using BattleLife.Core;
using BattleLife.Network;
using Unity.Netcode;
using BattleLife.Weapons;
using UnityEngine;
using UnityEngine.AI;

namespace BattleLife.Zombies
{
    /// <summary>Zombies mode rules: stages (waves), money per kill, upgrades, STOP to cash out.</summary>
    public class ZombiesMode : MonoBehaviour
    {
        public static ZombiesMode Instance { get; private set; }

        public List<Vector3> spawnPoints = new();
        public float breakBetweenStages = 8f;
        public int maxAliveAtOnce = 24;
        /// Distance from the arena centre to the perimeter wall's inner face (the boss climbs in over it).
        public float wallInnerHalf = 44.5f;

#if UNITY_EDITOR || DEVELOPMENT_BUILD
        /// Debug only (F3 + B, the editor menu, tests): the run starts at this stage (10 = straight into the first boss).
        public static int DebugStartStage;
#endif

        public int Stage { get; private set; }
        public int Money { get; private set; } = 500;     // this player's money (each player has their own)
        public int Kills { get; private set; }            // this player's kills
        public int RemainingToSpawn { get; private set; }
        public float NextStageIn { get; private set; }
        public bool RunOver => _localStop || _runOver;
        /// Zombies still to kill this stage (spawned + waiting), valid on every peer.
        public int ZombiesLeft => IsHostOrOffline ? ZombieAI.Alive + BossAI.Alive + RemainingToSpawn : NetMatchState.Instance ? NetMatchState.Instance.ZombiesLeft.Value : 0;

        static bool Networked => NetBootstrap.IsRunning;
        static bool IsHostOrOffline => !Networked || NetworkManager.Singleton.IsServer;

        bool _runOver, _localStop;
        Health _playerHealth;
        NetMatchState _state;

        void Awake()
        {
            Instance = this;
            // gp-4: no blinking onto places the zombies can't walk to (roofs, tops of walls).
            BattleLife.Player.BlinkTeleport.LandingAllowed = feet => ZombieReach.Reachable(feet, spawnPoints);
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
            BattleLife.Player.BlinkTeleport.LandingAllowed = null;
        }

        /// Offline solo run.
        public void Begin(GameObject player)
        {
            BindLocalPlayer(player);
            StartCoroutine(StageLoop());
        }

        /// Co-op host: runs the stages for everyone. Clients never call this.
        public void BeginNetworkHost()
        {
            _state = Object.Instantiate(NetBootstrap.Prefab("NetMatchState")).GetComponent<NetMatchState>();
            _state.NetworkObject.Spawn(true);
            StartCoroutine(StageLoop());
        }

        /// Co-op host: players already given their starting gun this match (one each).
        public readonly HashSet<ulong> StartingGunsGiven = new();

        public void BindLocalPlayer(GameObject player)
        {
            _playerHealth = player.GetComponent<Health>();
            // gp-10: start with the pistol plus the Shop gun this player chose, holding the Shop gun.
            var gun = StartingGun.ForMode(GameMode.Zombies);
            if (gun != null)
            {
                if (!Networked) player.GetComponent<WeaponHolder>()?.Give(WeaponCatalog.Get(gun));
                else player.GetComponent<NetPlayer>()?.StartingGunRpc(gun);   // the host checks, then gives it
            }
            if (!Networked) _playerHealth.Died += _ => EndRun();   // co-op: you're only down until the next stage
        }

        void Update()
        {
            if (!Networked) return;
            if (NetworkManager.Singleton.IsServer)
            {
                if (!_state) return;
                if (DebugBonus > 0 && Time.frameCount % 60 == 0) GrantDebugBonus();   // players who join later
                _state.Stage.Value = Stage;
                _state.ZombiesLeft.Value = ZombieAI.Alive + BossAI.Alive + RemainingToSpawn;
                if (Mathf.Abs(_state.NextStageIn.Value - NextStageIn) > 0.2f || NextStageIn == 0) _state.NextStageIn.Value = NextStageIn;
                _state.RunOver.Value = _runOver;
                // Everyone down = run over
                if (!_runOver && Stage > 0)
                {
                    bool anyAlive = false;
                    foreach (var p in FindObjectsByType<NetPlayer>())
                        if (!p.GetComponent<Health>().IsDead) { anyAlive = true; break; }
                    if (!anyAlive) EndRun();
                }
            }
            else if (NetMatchState.Instance)
            {
                var st = NetMatchState.Instance;
                Stage = st.Stage.Value;
                NextStageIn = st.NextStageIn.Value;
                _runOver = st.RunOver.Value;
            }
        }

        public const string DebugStartPref = "BattleLife.DebugStartStage";

        /// F3 + B (debug builds): the next wave is a boss wave.
        public void DebugNextWaveBoss()
        {
            int next = ((Stage / BossRules.Every) + 1) * BossRules.Every;
            Stage = next - 1;
            Debug.Log($"[Zombies] debug: next wave is {next} (boss)");
        }

        /// The boss for a boss wave (the Colossus; md's Brood will take turns with him once it is in).
        public static BossProfile BossFor(int stage) => Resources.Load<BossProfile>("Boss_Colossus");

        /// Host / offline: the boss climbs in over the wall at the start of a boss wave.
        public BossAI SpawnBoss()
        {
            var profile = BossFor(Stage);
            if (!profile) { Debug.LogWarning("[Zombies] no boss profile (Resources/Boss_Colossus)"); return null; }
            BossNav.Ensure(profile);
            var players = new List<BossAI.Viewer>();
            foreach (var p in GameObject.FindGameObjectsWithTag("Player"))
            {
                // the local player's camera looks where they look; others face where they look (yaw is synced)
                var look = p.TryGetComponent<BattleLife.Player.PlayerCameraRig>(out var rig) && rig.enabled && rig.Cam
                    ? rig.Cam.transform.forward : p.transform.forward;
                players.Add(new BossAI.Viewer { position = p.transform.position, forward = look });
            }
            var entry = BossAI.PickEntry(profile, wallInnerHalf, players);
            int count = Networked ? Mathf.Max(1, NetworkManager.Singleton.ConnectedClientsIds.Count) : 1;
            var prefab = Networked ? NetBootstrap.Prefab("NetBoss") : null;
            if (prefab)
            {
                var go = Object.Instantiate(prefab, entry.start, Quaternion.LookRotation(entry.forward));
                var nb = go.GetComponent<NetBoss>();
                nb.Init(profile.name, Stage, count, entry);
                nb.NetworkObject.Spawn(true);
                return go.GetComponent<BossAI>();
            }
            var root = new GameObject("Boss_" + profile.name);
            return BossAI.Create(root, profile, Stage, count, entry);
        }

        /// Host / offline: a Brood walks in at the arena's edge (waves 7+, not boss waves; BossRules.BroodDue).
        public BossAI SpawnBrood()
        {
            var profile = Resources.Load<BossProfile>("Boss_Brood");
            if (!profile) { Debug.LogWarning("[Zombies] no Brood profile (Resources/Boss_Brood)"); return null; }
            var players = new List<BossAI.Viewer>();
            foreach (var p in GameObject.FindGameObjectsWithTag("Player"))
            {
                var look = p.TryGetComponent<BattleLife.Player.PlayerCameraRig>(out var rig) && rig.enabled && rig.Cam
                    ? rig.Cam.transform.forward : p.transform.forward;
                players.Add(new BossAI.Viewer { position = p.transform.position, forward = look });
            }
            var entry = BossAI.PickEdge(profile, wallInnerHalf, players);
            int count = Networked ? Mathf.Max(1, NetworkManager.Singleton.ConnectedClientsIds.Count) : 1;
            var prefab = Networked ? NetBootstrap.Prefab("NetBoss") : null;
            if (prefab)
            {
                var go = Object.Instantiate(prefab, entry.start, Quaternion.LookRotation(entry.forward));
                var nb = go.GetComponent<NetBoss>();
                nb.Init(profile.name, Stage, count, entry);
                nb.NetworkObject.Spawn(true);
                return go.GetComponent<BossAI>();
            }
            var root = new GameObject("Brood");
            return BossAI.Create(root, profile, Stage, count, entry);
        }

        /// Runs where the boss's AI runs. Every player gets the boss reward (a team kill); the Brood's too.
        public void OnBossKilled(BossAI boss, GameObject killer)
        {
            int money = BossRules.RewardFor(boss.Body.Profile, boss.Stage);
            if (!Networked) { AddLocalReward(money, boss.Body.Profile.displayName); return; }
            foreach (var np in FindObjectsByType<NetPlayer>())
            {
                if (np.IsOwner) AddLocalReward(money, boss.Body.Profile.displayName);
                else np.BossRewardRpc(money, boss.Body.Profile.displayName);
            }
        }

        public void AddLocalReward(int money, string what = null)
        {
            Kills++;
            Money += money;
            LastKill = string.IsNullOrEmpty(what) ? "ZOMBIE" : what;
        }

        /// What the last kill was ("ZOMBIE", or a boss's name): the kill feed shows "<name> DOWN".
        public string LastKill { get; private set; } = "ZOMBIE";
        public static string FeedTitle(string what) => (string.IsNullOrEmpty(what) ? "ZOMBIE" : what.ToUpperInvariant()) + " DOWN";

        /// Debug start: money every player gets on top of the $500 (host and clients, joiners included).
        public int DebugBonus { get; private set; }
        readonly HashSet<ulong> _bonusGiven = new();

        /// Host: hands the debug start money to every client player that has not had it yet.
        void GrantDebugBonus()
        {
            if (!Networked || DebugBonus <= 0) return;
            foreach (var np in FindObjectsByType<NetPlayer>())
                if (!np.IsOwner && np.IsSpawned && _bonusGiven.Add(np.OwnerClientId)) np.GrantMoneyRpc(DebugBonus);
        }

        public void AddMoney(int amount) { if (amount > 0) Money += amount; }

        void ReviveDownedPlayers()
        {
            if (!Networked) return;
            int i = 0;
            foreach (var p in FindObjectsByType<NetPlayer>())
            {
                var h = p.GetComponent<Health>();
                if (!h.IsDead) continue;
                h.ResetHealth(h.max);
                p.RespawnRpc(new Vector3(-3f + 2f * i++, 0.2f, -6f));
            }
        }

        IEnumerator StageLoop()
        {
#if UNITY_EDITOR || DEVELOPMENT_BUILD
            int start = DebugStartStage;
#if UNITY_EDITOR
            if (start <= 0) start = UnityEditor.EditorPrefs.GetInt(DebugStartPref, 0);
#endif
            if (start > 1) { Stage = start - 1; DebugBonus = 300 * Stage; Money += DebugBonus; GrantDebugBonus(); Debug.Log($"[Zombies] debug start at stage {start}"); }
#endif
            while (!RunOver)
            {
                Stage++;
                ReviveDownedPlayers();
                RemainingToSpawn = BossRules.ZombiesInStage(Stage);   // about half on a boss wave
                if (BossRules.IsBossWave(Stage)) SpawnBoss();
                float hpScale = ZombiesRules.HealthScale(Stage);
                int total = RemainingToSpawn, broods = 0;
                while (RemainingToSpawn > 0 && !RunOver)
                {
                    if (BossRules.BroodDue(Stage, broods, BossAI.AliveMinor, RemainingToSpawn, total)) { SpawnBrood(); broods++; }
                    if (ZombieAI.Alive < maxAliveAtOnce)
                    {
                        var p = spawnPoints[Random.Range(0, spawnPoints.Count)] + Random.insideUnitSphere.WithY(0) * 2f;
                        var type = ZombiesRules.PickType(Stage, Random.value);
                        if (Networked)
                        {
                            var go = Object.Instantiate(NetBootstrap.Prefab("NetZombie"), p, Quaternion.identity);
                            var nz = go.GetComponent<NetZombie>();
                            nz.Init((int)type, hpScale);
                            nz.NetworkObject.Spawn(true);
                        }
                        else ZombieAI.Create(type, p, hpScale);
                        RemainingToSpawn--;
                    }
                    yield return new WaitForSeconds(Mathf.Max(0.25f, 1.2f - Stage * 0.05f));
                }
                while (!BossRules.WaveCleared(ZombieAI.Alive, BossAI.Alive) && !RunOver) yield return null;   // a boss wave ends with him
                for (NextStageIn = breakBetweenStages; NextStageIn > 0 && !RunOver; NextStageIn -= Time.deltaTime) yield return null;
                NextStageIn = 0;
            }
        }

        /// Runs where the zombie's AI runs (offline, or on the co-op host). Pays whoever killed it.
        public void OnZombieKilled(ZombieAI z, GameObject killer)
        {
            var np = killer ? killer.GetComponent<NetPlayer>() : null;
            if (Networked && np && !np.IsOwner) np.ZombieRewardRpc(z.moneyReward);
            else if (!Networked || np) AddLocalReward(z.moneyReward);
        }

        public bool TrySpend(int amount)
        {
            if (amount < 0 || Money < amount) return false;
            Money -= amount;
            return true;
        }

        public bool TryUpgrade(WeaponInstance w)
        {
            if (w == null || w.Level >= 5) return false;
            if (!TrySpend(WeaponCatalog.UpgradeCost(w.Level))) return false;
            w.Level++;
            w.Ammo = w.MagazineSize;
            return true;
        }

        /// STOP button or death: end the run. Reward is decided by the server (Cloud Code) from stage + kills.
        public void EndRun()
        {
            if (RunOver) return;
            if (IsHostOrOffline) { _runOver = true; StopAllCoroutines(); }
            else _localStop = true;   // a client pressing STOP cashes out alone; the others keep playing
        }
    }

    /// <summary>Pure rules, mirrored on the server in Rewards.cs. Unit tested.</summary>
    public static class ZombiesRules
    {
        /// G armory purchase: refused for a gun already carried (gp-5), otherwise charged then given.
        public static bool TryBuyGun(BattleLife.Weapons.WeaponHolder holder, BattleLife.Weapons.WeaponStats stats, System.Func<int, bool> spend)
        {
            if (!holder || stats == null || holder.Owns(stats.id)) return false;
            if (!spend(stats.matchPrice)) return false;
            holder.Give(stats);
            return true;
        }

        public static int ZombiesInStage(int stage) => 6 + stage * 3;
        public static float HealthScale(int stage) => 1f + 0.15f * (stage - 1);

        public static ZombieType PickType(int stage, float roll)
        {
            if (stage >= 5 && roll < 0.05f + stage * 0.005f) return ZombieType.Tank;
            if (stage >= 3 && roll < 0.35f) return ZombieType.Runner;
            return ZombieType.Walker;
        }

        /// Same formula as the server (backend/cloudcode/.../Rewards.cs): preview only, server is the authority.
        public static long PayoutPreview(int stage, int kills)
        {
            stage = Mathf.Clamp(stage, 0, 200);
            kills = Mathf.Clamp(kills, 0, 500);
            return 50L * stage + 10L * stage * stage + 5L * kills;
        }
    }

    static class VecExt
    {
        public static Vector3 WithY(this Vector3 v, float y) => new(v.x, y, v.z);
    }

    /// <summary>gp-4: can the zombies walk to where a player would stand? The ground under the spot must be
    /// on the walkable mesh and connected to where zombies spawn.</summary>
    public static class ZombieReach
    {
        static readonly NavMeshPath Path = new();

        public static bool Reachable(Vector3 feet, IReadOnlyList<Vector3> spawns)
        {
            if (spawns == null || spawns.Count == 0) return true;   // nothing to compare with: don't block
            // where the player ends up standing (a blink in the air falls onto what's below)
            if (!Physics.Raycast(feet + Vector3.up * 0.3f, Vector3.down, out var ground, 60f, ~(1 << 2), QueryTriggerInteraction.Ignore))
                return false;
            var filter = ZombieNav.Filter;
            if (!NavMesh.SamplePosition(ground.point, out var onMesh, 1.2f, filter)) return false;
            if (Mathf.Abs(onMesh.position.y - ground.point.y) > 1.0f) return false;   // only a mesh far below/above
            foreach (var s in spawns)
            {
                if (!NavMesh.SamplePosition(s, out var from, 3f, filter)) continue;
                if (NavMesh.CalculatePath(from.position, onMesh.position, filter, Path) && Path.status == NavMeshPathStatus.PathComplete)
                    return true;
            }
            return false;
        }
    }
}
