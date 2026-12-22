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

        public int Stage { get; private set; }
        public int Money { get; private set; } = 500;     // this player's money (each player has their own)
        public int Kills { get; private set; }            // this player's kills
        public int RemainingToSpawn { get; private set; }
        public float NextStageIn { get; private set; }
        public bool RunOver => _localStop || _runOver;
        /// Zombies still to kill this stage (spawned + waiting), valid on every peer.
        public int ZombiesLeft => IsHostOrOffline ? ZombieAI.Alive + RemainingToSpawn : NetMatchState.Instance ? NetMatchState.Instance.ZombiesLeft.Value : 0;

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
                _state.Stage.Value = Stage;
                _state.ZombiesLeft.Value = ZombieAI.Alive + RemainingToSpawn;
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

        public void AddLocalReward(int money)
        {
            Kills++;
            Money += money;
        }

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
            while (!RunOver)
            {
                Stage++;
                ReviveDownedPlayers();
                RemainingToSpawn = ZombiesRules.ZombiesInStage(Stage);
                float hpScale = ZombiesRules.HealthScale(Stage);
                while (RemainingToSpawn > 0 && !RunOver)
                {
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
                while (ZombieAI.Alive > 0 && !RunOver) yield return null;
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
