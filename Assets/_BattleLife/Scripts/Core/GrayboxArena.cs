using BattleLife.Player;
using BattleLife.UI;
using BattleLife.Zombies;
using Unity.AI.Navigation;
using UnityEngine;

namespace BattleLife.Core
{
    /// <summary>Zombies graybox level: builds the arena, bakes the NavMesh, spawns the player, starts the mode.</summary>
    public class GrayboxArena : MonoBehaviour
    {
        public float size = 90f;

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
            // Two-level platform with a ramp
            GrayboxBuilder.Box(level, "Platform", new Vector3(0, 4, 22), new Vector3(10, 0.6f, 8), GrayboxBuilder.BuildingColor);
            GrayboxBuilder.Box(level, "PlatformLegA", new Vector3(-4.5f, 2, 22), new Vector3(1, 4, 1), GrayboxBuilder.WallColor);
            GrayboxBuilder.Box(level, "PlatformLegB", new Vector3(4.5f, 2, 22), new Vector3(1, 4, 1), GrayboxBuilder.WallColor);
            var ramp = GrayboxBuilder.Box(level, "Ramp", new Vector3(0, 2, 13.6f), new Vector3(4, 0.5f, 9.5f), GrayboxBuilder.BuildingColor);
            ramp.transform.rotation = Quaternion.Euler(-25f, 0, 0);
            var rng = new System.Random(7);
            GrayboxBuilder.Cover(level, rng, h, 26, 8f);
            GrayboxBuilder.Grass(level, rng, h, 12);

            var surface = level.gameObject.AddComponent<NavMeshSurface>();
            surface.collectObjects = CollectObjects.Children;
            surface.useGeometry = UnityEngine.AI.NavMeshCollectGeometry.PhysicsColliders;
            surface.BuildNavMesh();

            BlinkTeleport.MapBounds = new Bounds(new Vector3(0, 20, 0), new Vector3(size - 2, 44, size - 2));

            var player = GrayboxBuilder.CreatePlayer(new Vector3(0, 0.1f, -6));
            var mode = new GameObject("ZombiesMode").AddComponent<ZombiesMode>();
            float s = h - 5f;
            mode.spawnPoints.AddRange(new[] { new Vector3(-s, 0, -s), new Vector3(s, 0, -s), new Vector3(-s, 0, s), new Vector3(s, 0, s), new Vector3(0, 0, s) });
            mode.Begin(player);

            var ui = new GameObject("UI");
            ui.AddComponent<GameHud>().player = player;
            ui.AddComponent<DebugTools.DebugTools>();
            ui.AddComponent<UpdateChecker>();
            _ = Backend.BackendService.InitAsync();
        }
    }
}
