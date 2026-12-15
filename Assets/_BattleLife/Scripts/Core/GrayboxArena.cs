using System.Collections.Generic;
using BattleLife.Player;
using BattleLife.UI;
using BattleLife.Weapons;
using BattleLife.Zombies;
using Unity.AI.Navigation;
using UnityEngine;

namespace BattleLife.Core
{
    /// <summary>Builds the zombies graybox level at runtime (floor, walls, buildings, cover), bakes the NavMesh,
    /// spawns the player and starts the mode. md's real models replace these primitives later.</summary>
    public class GrayboxArena : MonoBehaviour
    {
        public float size = 90f;
        public static readonly List<Bounds> Buildings = new();

        static readonly Color Floor = new(0.32f, 0.34f, 0.36f);
        static readonly Color Wall = new(0.55f, 0.57f, 0.6f);
        static readonly Color Building = new(0.68f, 0.68f, 0.7f);
        static readonly Color Cover = new(0.85f, 0.55f, 0.2f);
        static readonly Color Grass = new(0.25f, 0.45f, 0.2f);

        Transform _level;

        void Awake()
        {
            GameInput.Enable();
            Buildings.Clear();
            foreach (var cam in FindObjectsByType<Camera>()) cam.gameObject.SetActive(false);

            _level = new GameObject("Level").transform;
            BuildLevel();
            var surface = _level.gameObject.AddComponent<NavMeshSurface>();
            surface.collectObjects = CollectObjects.Children;
            surface.useGeometry = UnityEngine.AI.NavMeshCollectGeometry.PhysicsColliders;
            surface.BuildNavMesh();

            float half = size / 2f - 1f;
            BlinkTeleport.MapBounds = new Bounds(new Vector3(0, 20, 0), new Vector3(half * 2, 44, half * 2));

            var player = CreatePlayer(new Vector3(0, 0.1f, -6));
            var mode = new GameObject("ZombiesMode").AddComponent<ZombiesMode>();
            float s = half - 4f;
            mode.spawnPoints.AddRange(new[] { new Vector3(-s, 0, -s), new Vector3(s, 0, -s), new Vector3(-s, 0, s), new Vector3(s, 0, s), new Vector3(0, 0, s) });
            mode.Begin(player);

            var ui = new GameObject("UI");
            ui.AddComponent<GameHud>().player = player;
            ui.AddComponent<DebugTools.DebugTools>();
            ui.AddComponent<UpdateChecker>();
            _ = Backend.BackendService.InitAsync();
        }

        public static GameObject CreatePlayer(Vector3 position)
        {
            var p = new GameObject("Player") { tag = "Player", layer = 2 };
            p.transform.position = position;
            var cc = p.AddComponent<CharacterController>();
            cc.radius = 0.35f; cc.stepOffset = 0.4f; cc.slopeLimit = 50f; cc.skinWidth = 0.04f;

            var body = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            body.name = "Body"; body.layer = 2;
            Destroy(body.GetComponent<Collider>());
            body.transform.SetParent(p.transform, false);
            body.transform.localPosition = new Vector3(0, 0.9f, 0);
            body.transform.localScale = new Vector3(0.7f, 0.9f, 0.7f);
            body.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.LitColor(new Color(0.15f, 0.35f, 0.6f));

            p.AddComponent<PlayerMotor>();
            var rig = p.AddComponent<PlayerCameraRig>();
            rig.hideInFirstPerson = new[] { body.GetComponent<Renderer>() };
            var hp = p.AddComponent<Health>();
            hp.regenPerSecond = 8f;
            p.AddComponent<BlinkTeleport>();
            p.AddComponent<WeaponHolder>();
            return p;
        }

        void BuildLevel()
        {
            float h = size / 2f;
            Box("Floor", new Vector3(0, -0.5f, 0), new Vector3(size, 1, size), Floor);
            Box("Wall_N", new Vector3(0, 4, h), new Vector3(size, 8, 1), Wall);
            Box("Wall_S", new Vector3(0, 4, -h), new Vector3(size, 8, 1), Wall);
            Box("Wall_E", new Vector3(h, 4, 0), new Vector3(1, 8, size), Wall);
            Box("Wall_W", new Vector3(-h, 4, 0), new Vector3(1, 8, size), Wall);

            // Buildings: hollow boxes with a doorway, good for testing teleport through walls.
            HollowBuilding(new Vector3(-20, 0, 15), new Vector3(14, 7, 12), doorSide: 0);
            HollowBuilding(new Vector3(20, 0, 18), new Vector3(12, 10, 14), doorSide: 1);
            HollowBuilding(new Vector3(18, 0, -20), new Vector3(16, 6, 10), doorSide: 2);
            HollowBuilding(new Vector3(-22, 0, -18), new Vector3(10, 6, 10), doorSide: 3);

            // Two-level platform with a ramp (air teleport / verticality)
            Box("Platform", new Vector3(0, 4, 22), new Vector3(10, 0.6f, 8), Building);
            Box("PlatformLegA", new Vector3(-4.5f, 2, 22), new Vector3(1, 4, 1), Wall);
            Box("PlatformLegB", new Vector3(4.5f, 2, 22), new Vector3(1, 4, 1), Wall);
            var ramp = Box("Ramp", new Vector3(0, 2, 13.6f), new Vector3(4, 0.5f, 9.5f), Building);
            ramp.transform.rotation = Quaternion.Euler(-25f, 0, 0);

            // Cover crates and walls
            var rng = new System.Random(7);
            for (int i = 0; i < 26; i++)
            {
                var pos = new Vector3((float)(rng.NextDouble() * 2 - 1) * (h - 8), 0, (float)(rng.NextDouble() * 2 - 1) * (h - 8));
                if (pos.magnitude < 8f) continue;
                bool longWall = i % 3 == 0;
                var sz = longWall ? new Vector3(4f, 1.3f, 0.5f) : new Vector3(1.4f, 1.4f, 1.4f);
                var c = Box(longWall ? "CoverWall" : "Crate", pos + Vector3.up * sz.y / 2f, sz, Cover);
                c.transform.rotation = Quaternion.Euler(0, (float)rng.NextDouble() * 180f, 0);
            }
            // Grass patches (placeholders for md's animated grass)
            for (int i = 0; i < 12; i++)
            {
                var pos = new Vector3((float)(rng.NextDouble() * 2 - 1) * (h - 6), 0.01f, (float)(rng.NextDouble() * 2 - 1) * (h - 6));
                var g = GameObject.CreatePrimitive(PrimitiveType.Quad);
                g.name = "GrassPatch";
                Destroy(g.GetComponent<Collider>());
                g.transform.SetParent(_level, false);
                g.transform.SetPositionAndRotation(pos, Quaternion.Euler(90, 0, 0));
                g.transform.localScale = new Vector3(6, 6, 1);
                g.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.LitColor(Grass);
            }
        }

        void HollowBuilding(Vector3 center, Vector3 sz, int doorSide)
        {
            float t = 0.5f, door = 2.4f, doorH = 3f;
            Buildings.Add(new Bounds(center + Vector3.up * sz.y / 2f, sz));
            Box("Roof", center + Vector3.up * (sz.y + t / 2f), new Vector3(sz.x, t, sz.z), Building);
            for (int side = 0; side < 4; side++)
            {
                bool alongX = side < 2;
                float len = alongX ? sz.x : sz.z;
                var normal = side switch { 0 => Vector3.forward, 1 => Vector3.back, 2 => Vector3.right, _ => Vector3.left };
                var wallCenter = center + Vector3.Scale(normal, sz / 2f) + Vector3.up * sz.y / 2f;
                var along = alongX ? Vector3.right : Vector3.forward;
                if (side != doorSide)
                {
                    Box("BWall", wallCenter, alongX ? new Vector3(len, sz.y, t) : new Vector3(t, sz.y, len), Building);
                    continue;
                }
                float seg = (len - door) / 2f;
                var segSize = alongX ? new Vector3(seg, sz.y, t) : new Vector3(t, sz.y, seg);
                Box("BWall", wallCenter - along * (door / 2f + seg / 2f), segSize, Building);
                Box("BWall", wallCenter + along * (door / 2f + seg / 2f), segSize, Building);
                var lintel = alongX ? new Vector3(door, sz.y - doorH, t) : new Vector3(t, sz.y - doorH, door);
                Box("Lintel", wallCenter + Vector3.up * (doorH / 2f), lintel, Building);
            }
        }

        GameObject Box(string name, Vector3 pos, Vector3 scale, Color color)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            go.name = name;
            go.isStatic = true;
            go.transform.SetParent(_level, false);
            go.transform.position = pos;
            go.transform.localScale = scale;
            go.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.LitColor(color);
            return go;
        }
    }
}
