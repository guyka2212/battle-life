using BattleLife.Core;
using BattleLife.Network;
using Unity.Netcode;
using BattleLife.Player;
using BattleLife.UI;
using BattleLife.Weapons;
using Unity.AI.Navigation;
using UnityEngine;

namespace BattleLife.BattleRoyale
{
    /// <summary>Battle for Life graybox: big map with building clusters, loot, the local player and bots.</summary>
    public class BattleArena : MonoBehaviour
    {
        public float size = 300f;
        [Tooltip("Players per team (1 = solo, 2 = duos, 4 = squads)")] public int teamSize = 1;
        public int totalPlayers = 16;
        public int seed = 42;

        static readonly string[] BotNames =
        {
            "Viper", "Nova", "Rook", "Echo", "Ghost", "Blaze", "Talon", "Frost", "Onyx", "Raven", "Bolt", "Sable",
            "Drift", "Hex", "Jinx", "Kilo", "Lynx", "Mako", "Nyx", "Orca", "Pike", "Quill", "Rift", "Shade",
        };

        void Awake()
        {
            GameInput.Enable();
            GrayboxBuilder.Buildings.Clear();
            LootCrate.All.Clear();
            // Offline: a new map every match. Networked: the host picked the seed and sent it before the load.
            if (!NetBootstrap.IsRunning) MatchConfig.Seed = MatchConfig.NewSeed();
            else MatchConfig.TeamSize = NetBootstrap.PartyTeamSize();   // the party is one squad (gp-9)
            teamSize = MatchConfig.TeamSize; totalPlayers = MatchConfig.TotalPlayers; seed = MatchConfig.Seed;
            foreach (var cam in FindObjectsByType<Camera>()) cam.gameObject.SetActive(false);

            var rng = new System.Random(seed);
            var level = new GameObject("Level").transform;
            float h = size / 2f;
            GrayboxBuilder.Perimeter(level, size, 12f);

            // Building clusters ("towns") + scattered huts
            Vector2[] towns = { new(-85, 75), new(80, 85), new(0, 0), new(-90, -80), new(85, -85), new(0, 110), new(0, -110) };
            foreach (var t in towns)
                for (int i = 0; i < 4; i++)
                {
                    var c = new Vector3(t.x + (i % 2 == 0 ? -10 : 10) + rng.Next(-3, 4), 0, t.y + (i < 2 ? -10 : 10) + rng.Next(-3, 4));
                    var sz = new Vector3(rng.Next(8, 15), rng.Next(5, 11), rng.Next(8, 14));
                    GrayboxBuilder.HollowBuilding(level, c, sz, rng.Next(0, 4));
                }
            for (int i = 0; i < 10; i++)
            {
                var c = new Vector3(rng.Next(-(int)h + 15, (int)h - 15), 0, rng.Next(-(int)h + 15, (int)h - 15));
                if (GrayboxBuilder.InsideBuilding(c, 8f)) continue;
                GrayboxBuilder.HollowBuilding(level, c, new Vector3(7, 4, 7), rng.Next(0, 4));
            }
            EnvironmentDresser.BattleStructures(level, size, towns, seed);   // watch towers + outposts (no-op without the kit)
            GrayboxBuilder.Cover(level, rng, h, 140, 0f);
            GrayboxBuilder.Grass(level, rng, h, 40);

            var loot = new GameObject("Loot").transform;
            foreach (var b in GrayboxBuilder.Buildings)
                LootCrate.Create(loot, new Vector3(b.center.x, 0, b.center.z), rng);
            for (int i = 0; i < 25; i++)
            {
                var p = new Vector3(rng.Next(-(int)h + 10, (int)h - 10), 0, rng.Next(-(int)h + 10, (int)h - 10));
                if (!GrayboxBuilder.InsideBuilding(p, 1f)) LootCrate.Create(loot, p, rng);
            }
            var deckRng = new System.Random(seed + 101);
            foreach (var deck in EnvironmentDresser.TowerDecks(level)) LootCrate.Create(loot, deck, deckRng);
            EnvironmentDresser.DressBattle(level, size, towns, seed);
            EnvironmentLighting.Apply(level, bigMap: true);

            var surface = level.gameObject.AddComponent<NavMeshSurface>();
            surface.collectObjects = CollectObjects.Children;
            surface.useGeometry = UnityEngine.AI.NavMeshCollectGeometry.PhysicsColliders;
            surface.BuildNavMesh();

            BlinkTeleport.MapBounds = new Bounds(new Vector3(0, 25, 0), new Vector3(size - 2, 54, size - 2));

            var mode = new GameObject("BattleMode").AddComponent<BattleMode>();

            // Spawn teams far apart: random spots at least minSpacing from every other team.
            int teams = Mathf.Max(2, totalPlayers / Mathf.Max(1, teamSize));
            var pistol = WeaponCatalog.Get("wpn_pistol_m9");
            var spots = new System.Collections.Generic.List<Vector3>();
            float minSpacing = 60f;
            for (int t = 0; t < teams; t++)
            {
                Vector3 best = Vector3.zero; float bestD = -1f;
                for (int tries = 0; tries < 60; tries++)
                {
                    var cand = new Vector3(rng.Next(-(int)h + 12, (int)h - 12), 0, rng.Next(-(int)h + 12, (int)h - 12));
                    float d = float.MaxValue;
                    foreach (var sp in spots) d = Mathf.Min(d, Vector3.Distance(sp, cand));
                    if (d >= minSpacing) { best = cand; bestD = d; break; }
                    if (d > bestD) { best = cand; bestD = d; }
                }
                spots.Add(best);
            }
            GameObject player = null;
            if (!NetBootstrap.IsRunning)
            {
                int nameIdx = 0;
                for (int t = 0; t < teams; t++)
                    for (int m = 0; m < teamSize; m++)
                    {
                        var pos = FindSpawn(spots[t] + new Vector3(m * 2f, 0, 0));
                        Combatant c;
                        if (t == 0 && m == 0)
                        {
                            player = GrayboxBuilder.CreatePlayer(pos + Vector3.up * 0.1f, 0, "You");
                            player.GetComponent<PlayerCameraRig>().SetYaw(Quaternion.LookRotation(-spots[t].normalized).eulerAngles.y);
                            c = player.GetComponent<Combatant>();
                        }
                        else c = BotSoldier.Create(pos, t, BotNames[nameIdx++ % BotNames.Length], pistol).GetComponent<Combatant>();
                        mode.Register(c);
                    }
                mode.Begin(Vector2.zero, h * 1.45f, seed);
            }
            else if (NetworkManager.Singleton.IsServer)
            {
                // Party: all humans are one squad (team 0); bots fill the other teams.
                NetSpawner.WhenSceneLoaded(gameObject.scene.name, () =>
                {
                    int humans = NetworkManager.Singleton.ConnectedClientsIds.Count;
                    int squad = Mathf.Max(teamSize, humans);
                    int teamCount = Mathf.Max(2, Mathf.Min(spots.Count, Mathf.CeilToInt(totalPlayers / (float)squad)));
                    NetSpawner.SpawnPlayers(i => FindSpawn(spots[0] + new Vector3(i * 2f, 0, 0)) + Vector3.up * 0.1f, _ => 0);
                    int nameIdx = 0;
                    for (int t = 0; t < teamCount; t++)
                        for (int m = t == 0 ? humans : 0; m < squad; m++)
                        {
                            var go = Instantiate(NetBootstrap.Prefab("NetBot"), FindSpawn(spots[t] + new Vector3(m * 2f, 0, 0)), Quaternion.identity);
                            var nb = go.GetComponent<NetBot>();
                            nb.Init(t, BotNames[nameIdx++ % BotNames.Length]);
                            nb.NetworkObject.Spawn(true);
                        }
                    mode.Begin(Vector2.zero, h * 1.45f, seed);
                });
            }
            else mode.BeginReplica();

            var ui = new GameObject("UI");
            ui.AddComponent<GameHud>().player = player;
            ui.AddComponent<DebugTools.DebugTools>();
            ui.AddComponent<UpdateChecker>();
            _ = Backend.BackendService.BeginMatch(Backend.BackendService.BattleForLifeMode);
        }

        static Vector3 FindSpawn(Vector3 near)
        {
            for (int i = 0; i < 20; i++)
            {
                var p = near + new Vector3(Random.Range(-6f, 6f), 0, Random.Range(-6f, 6f));
                if (UnityEngine.AI.NavMesh.SamplePosition(p, out var hit, 4f, UnityEngine.AI.NavMesh.AllAreas)) return hit.position;
            }
            return near;
        }
    }
}
