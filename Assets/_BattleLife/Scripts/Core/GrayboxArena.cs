using BattleLife.Network;
using BattleLife.Player;
using Unity.Netcode;
using BattleLife.UI;
using BattleLife.Zombies;
using Unity.AI.Navigation;
using UnityEngine;

namespace BattleLife.Core
{
    /// <summary>Zombies graybox level: builds the arena, bakes the NavMesh, spawns the player, starts the mode.</summary>
    public class GrayboxArena : MonoBehaviour
    {
        UnityEngine.AI.NavMeshDataInstance _nav;
        void OnDestroy() { _nav.Remove(); Zombies.ZombieNav.Use(0); Zombies.BossNav.Clear(); }

        public float size = 90f;

        /// Kept open for the giant (2.2 m radius) and the Brood: the alley between zA's east wall (x -13) and the
        /// platform (x -5), so they can reach its windows (qa: the window at (-16, 16) was out of reach), and on past
        /// the platform's north-west corner, so the ground north of the deck (his slam spots for a player on it) and
        /// the north of the map join the rest. x, z, width, depth.
        public static readonly Rect[] GiantLanes = { new Rect(-12.6f, 6f, 6.2f, 25f) };

        void Awake()
        {
            GameInput.Enable();
            GrayboxBuilder.Buildings.Clear();
            foreach (var cam in FindObjectsByType<Camera>()) cam.gameObject.SetActive(false);

            var level = new GameObject("Level").transform;
            float h = size / 2f;
            GrayboxBuilder.Perimeter(level, size);
            GrayboxBuilder.HollowBuilding(level, new Vector3(-20, 0, 15), new Vector3(14, 7, 12), 0);
            GrayboxBuilder.HollowBuilding(level, new Vector3(20, 0, 18), new Vector3(12, 10, 14), 1);
            GrayboxBuilder.HollowBuilding(level, new Vector3(18, 0, -20), new Vector3(16, 6, 10), 2);
            GrayboxBuilder.HollowBuilding(level, new Vector3(-22, 0, -18), new Vector3(10, 6, 10), 3);
            EnvironmentDresser.ZombiesStructures(level);   // md's enterable outposts (no-op without the kit)
            // Two-level platform with a ramp: md's Platform_Ramp when the kit has it (same deck, legs and ramp
            // as the boxes), else the graybox boxes.
            if (EnvironmentDresser.Kit && EnvironmentDresser.Kit.Has("Platform_Ramp")) EnvironmentDresser.Place(level, "Platform_Ramp", new Vector3(0, 0, 22), 0);
            else
            {
                GrayboxBuilder.Box(level, "Platform", new Vector3(0, 4, 22), new Vector3(10, 0.6f, 8), GrayboxBuilder.BuildingColor);
                GrayboxBuilder.Box(level, "PlatformLegA", new Vector3(-4.5f, 2, 22), new Vector3(1, 4, 1), GrayboxBuilder.WallColor);
                GrayboxBuilder.Box(level, "PlatformLegB", new Vector3(4.5f, 2, 22), new Vector3(1, 4, 1), GrayboxBuilder.WallColor);
                var ramp = GrayboxBuilder.Box(level, "Ramp", new Vector3(0, 2, 13.6f), new Vector3(4, 0.5f, 9.5f), GrayboxBuilder.BuildingColor);
                ramp.transform.rotation = Quaternion.Euler(-25f, 0, 0);
            }
            var rng = new System.Random(7);
            GrayboxBuilder.Cover(level, rng, h, 26, 8f, GiantLanes);
            GrayboxBuilder.Grass(level, rng, h, 12);
            EnvironmentDresser.DressZombies(level, size, 7);
            EnvironmentLighting.Apply(level, bigMap: false);

            // gp-4: the zombies' navmesh climbs as high as a player can get by jumping (cars, crates,
            // barriers), so there is no low perch out of their reach. Built here with its own settings;
            // NavMeshSurface can only use the project's agent types.
            _nav = Zombies.ZombieNav.Build(level, new Bounds(Vector3.zero, new Vector3(size + 10f, 80f, size + 10f)));

            BlinkTeleport.MapBounds = new Bounds(new Vector3(0, 20, 0), new Vector3(size - 2, 44, size - 2));

            var mode = new GameObject("ZombiesMode").AddComponent<ZombiesMode>();
            mode.wallInnerHalf = h - 0.5f;   // the 8 m perimeter wall's inner face (the boss climbs over it)
            float s = h - 5f;
            mode.spawnPoints.AddRange(new[] { new Vector3(-s, 0, -s), new Vector3(s, 0, -s), new Vector3(-s, 0, s), new Vector3(s, 0, s), new Vector3(0, 0, s) });

            GameObject player = null;
            if (NetBootstrap.IsRunning)
            {
                // Co-op: the host spawns a NetPlayer for everyone once all clients have loaded this scene.
                if (NetworkManager.Singleton.IsServer)
                    NetSpawner.WhenSceneLoaded(gameObject.scene.name, () =>
                    {
                        NetSpawner.SpawnPlayers(i => new Vector3(-3f + 2f * i, 0.1f, -6f), _ => 0);
                        mode.BeginNetworkHost();
                    });
            }
            else
            {
                player = GrayboxBuilder.CreatePlayer(new Vector3(0, 0.1f, -6));
                mode.Begin(player);
            }

            var ui = new GameObject("UI");
            ui.AddComponent<GameHud>().player = player;
            ui.AddComponent<DebugTools.DebugTools>();
            ui.AddComponent<UpdateChecker>();
            _ = Backend.BackendService.BeginMatch(Backend.BackendService.ZombiesMode);
        }
    }
}
