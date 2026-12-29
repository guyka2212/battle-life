using System;
using System.Collections.Generic;
using UnityEngine;
using Object = UnityEngine.Object;

namespace BattleLife.Core
{
    /// <summary>Dresses the code-built graybox arenas with md's environment kit. The layout (buildings,
    /// cover, spawns, loot, the ring) stays generated in code from the same seeds, so every co-op client
    /// still builds the identical map; this only decides which art goes where. All randomness is seeded
    /// (from the map seed or a piece's position), never UnityEngine.Random.</summary>
    public static class EnvironmentDresser
    {
        public const float Storey = 3.5f;
        public const float Tile = 4f;
        /// Two-story outpost (md's remade kit), model space: the stair foot (its bottom step runs out at x 2.5, between
        /// the rail posts and the window wall) and the ground floor beside it.
        public static readonly Vector3 TwoStoryStairFoot = new(3.2f, 0f, -1f), TwoStoryGround = new(3.2f, 0f, -3f);

        /// The kit when md's art has been built, else null (pure graybox).
        public static EnvironmentKit Kit => EnvironmentKit.Load();

        // Spots already taken by dressing (xz centre, radius in w) and keep-out boxes (spawn pads, ramps).
        static readonly List<Vector3> Taken = new();
        static readonly List<Bounds> KeepOut = new();

        public static void Reset() { Taken.Clear(); KeepOut.Clear(); }

        public static void Reserve(Vector3 p, float radius) => Taken.Add(new Vector3(p.x, radius, p.z));
        public static void ReserveBox(Bounds b) => KeepOut.Add(b);

        /// Free for a prop of this radius: outside buildings (+margin), keep-out boxes and other props.
        public static bool IsFree(Vector3 p, float radius, float buildingMargin = 0.5f)
        {
            if (GrayboxBuilder.InsideBuilding(p, buildingMargin + radius)) return false;
            foreach (var b in KeepOut)
            {
                var e = b; e.Expand(radius * 2f);
                if (e.Contains(new Vector3(p.x, e.center.y, p.z))) return false;
            }
            foreach (var t in Taken)
            {
                float dx = t.x - p.x, dz = t.z - p.z, r = t.y + radius;
                if (dx * dx + dz * dz < r * r) return false;
            }
            return true;
        }

        // ------------------------------------------------------------------ pure helpers (tested)

        /// Building footprints snap down to the 2 m wall grid (min 4 m) so the modular walls close exactly.
        public static float SnapFootprint(float v) => Mathf.Max(4f, Mathf.Floor(v / 2f + 1e-4f) * 2f);

        /// Graybox heights become whole 3.5 m storeys (at least one).
        public static int Storeys(float height) => Mathf.Max(1, Mathf.RoundToInt(height / Storey));

        /// Splits a wall run (multiple of 2 m) into 4 m pieces with at most one 2 m piece in the middle.
        public static List<float> SplitWall(float length)
        {
            var list = new List<float>();
            int units = Mathf.Max(1, Mathf.RoundToInt(length / 2f));   // 2 m units
            int fours = units / 2;
            bool two = units % 2 == 1;
            for (int i = 0; i < fours; i++) list.Add(4f);
            if (two) list.Insert(fours / 2, 2f);
            return list;
        }

        /// Stable per-position seed so dressing a piece never consumes the layout's random stream.
        public static int SeedFor(Vector3 p, int salt = 0)
        {
            unchecked
            {
                int h = 17;
                h = h * 31 + Mathf.RoundToInt(p.x * 10f);
                h = h * 31 + Mathf.RoundToInt(p.y * 10f);
                h = h * 31 + Mathf.RoundToInt(p.z * 10f);
                return h * 31 + salt;
            }
        }

        /// Axis-aligned bounds of a footprint (centred on pos) after a yaw in 90 degree steps.
        public static Bounds RotatedBounds(Vector3 pos, Vector3 size, float yaw)
        {
            bool swap = Mathf.Abs(Mathf.DeltaAngle(yaw, 90f)) < 1f || Mathf.Abs(Mathf.DeltaAngle(yaw, -90f)) < 1f;
            var s = swap ? new Vector3(size.z, size.y, size.x) : size;
            return new Bounds(pos + Vector3.up * size.y / 2f, s);
        }

        /// Zombies ground: nothing in buildings (they bring their own floor), hazard spawn pad, concrete streets and plaza, then
        /// patches of grass-dirt in the gravel.
        public static string ZombiesGroundAt(Vector3 c)
        {
            if (GrayboxBuilder.InsideBuilding(c, -0.5f)) return null;   // the buildings bring their own floor plates
            if (Mathf.Abs(c.x) <= 6f && Mathf.Abs(c.z + 6f) <= 2f) return "FloorPlate_4x4_Hazard";
            bool plaza = Mathf.Abs(c.x) <= 14f && c.z >= -16f && c.z <= 6f;
            bool road = Mathf.Abs(c.x) <= 6f || (c.z >= -10f && c.z <= 2f);
            if (plaza || road) return "Ground_Concrete_4x4";
            return Mathf.PerlinNoise(c.x * 0.07f + 3.1f, c.z * 0.07f + 7.7f) > 0.55f ? "Ground_GrassDirt_4x4" : "Ground_DirtGravel_4x4";
        }

        // ------------------------------------------------------------------ placement

        public static GameObject Place(Transform parent, string id, Vector3 pos, float yaw, float scale = 1f)
        {
            var kit = Kit;
            var prefab = kit ? kit.Get(id) : null;
            if (!prefab) return null;
            var go = Object.Instantiate(prefab, pos, Quaternion.Euler(0, yaw, 0), parent);
            if (!Mathf.Approximately(scale, 1f)) go.transform.localScale = Vector3.one * scale;
            return go;
        }

        /// Warm room light: one unshadowed point light per storey, faded out with distance so only the
        /// buildings near the camera pay for it.
        public const float RoomLumen = 150000f, RoomLightFade = 45f;   // strong enough to read against the daylight exposure (EV 11.6-13.6)
        public static readonly Color RoomLightColor = new(1f, 0.74f, 0.46f);

        /// md's building kit (BuildingLayout, his placement rules one to one): walls with doors, windows and
        /// breaches, corner pillars, floor plates, upper floors with stairs, roof deck and edge, room props,
        /// roof props and ivy, in one of four colour sets; a warm light on every storey. Keeps 1.5 m from
        /// the buildings already placed. Registers its bounds like GrayboxBuilder.HollowBuilding.
        public static void ModularBuilding(Transform parent, Vector3 center, Vector3 size, int doorSide)
        {
            var kit = Kit;
            float sx = SnapFootprint(size.x), sz = SnapFootprint(size.z);
            BuildingLayout.FitFootprint(center, ref sx, ref sz, GrayboxBuilder.Buildings);
            int storeys = Storeys(size.y);
            var pieces = BuildingLayout.Layout(center, sx, sz, storeys, doorSide, out var foot, out _);
            float h = foot.y;
            GrayboxBuilder.Buildings.Add(new Bounds(center + Vector3.up * h / 2f, new Vector3(sx, h, sz)));
            var root = new GameObject("Building").transform;
            root.SetParent(parent, false);
            root.position = center;
            var look = kit ? kit.Look(BuildingLayout.Style(center)) : null;
            foreach (var p in pieces)
            {
                var go = Place(root, p.id, p.pos, p.yaw);
                if (go && look) Restyle(go, look);
            }
            for (int s = 0; s < storeys; s++) RoomLight(root, center + Vector3.up * (s * Storey + 2.9f), Mathf.Max(sx, sz));
        }

        /// Swaps M_Bld_Kit for another colour set on every renderer of a placed piece.
        static void Restyle(GameObject go, Material look)
        {
            foreach (var r in go.GetComponentsInChildren<Renderer>())
            {
                var m = r.sharedMaterials;
                bool changed = false;
                for (int i = 0; i < m.Length; i++)
                    if (m[i] && m[i].name == "M_Bld_Kit") { m[i] = look; changed = true; }
                if (changed) r.sharedMaterials = m;
            }
        }

        static void RoomLight(Transform root, Vector3 pos, float span)
        {
            var go = new GameObject("RoomLight");
            go.transform.SetParent(root, false);
            go.transform.position = pos;
            var l = go.AddComponent<Light>();
            var hd = go.AddComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>();
            l.type = LightType.Point;
            l.lightUnit = UnityEngine.Rendering.LightUnit.Lumen;
            l.intensity = RoomLumen;
            l.range = Mathf.Clamp(span * 0.75f, 6f, 11f);
            l.color = RoomLightColor;
            l.shadows = LightShadows.None;
            hd.fadeDistance = RoomLightFade;
            hd.volumetricDimmer = 0f;
        }

        /// md's cover in place of a graybox cover box: ruined walls, jersey barriers and sandbags for the
        /// long walls; crate stacks and barrels for the crates. Same footprint and roughly the same height.
        public static void Cover(Transform parent, Vector3 pos, float yaw, bool longWall, int index)
        {
            var root = new GameObject(longWall ? "CoverLine" : "CoverStack").transform;
            root.SetParent(parent, false);
            root.SetPositionAndRotation(pos, Quaternion.Euler(0, yaw, 0));
            var rng = new System.Random(SeedFor(pos, index));
            Reserve(pos, longWall ? 2.3f : 1.2f);
            if (longWall)
            {
                switch (index / 3 % 3)
                {
                    case 0:
                        Local(root, "RuinedWallLow_4m", Vector3.zero, 0);
                        break;
                    case 1:   // jersey barriers are modelled along Z
                        Local(root, rng.NextDouble() < 0.3 ? "JerseyBarrier_Damaged_2m" : "JerseyBarrier_2m", new Vector3(-1f, 0, 0), 90);
                        Local(root, "JerseyBarrier_2m", new Vector3(1f, 0, 0), 90);
                        break;
                    default:  // sandbag nest: two straight runs stacked + one curve
                        Local(root, "Sandbags_2m", new Vector3(-1f, 0, 0), 0);
                        Local(root, "Sandbags_2m", new Vector3(1f, 0, 0), 0);
                        Local(root, "Sandbags_2m", new Vector3(-1f, 0.4f, 0), 0);
                        Local(root, "Sandbags_2m", new Vector3(1f, 0.4f, 0), 0);
                        Local(root, "Sandbags_2m", new Vector3(-1f, 0.8f, 0), 0);
                        Local(root, "Sandbags_2m", new Vector3(1f, 0.8f, 0), 0);
                        break;
                }
                return;
            }
            switch (index % 4)
            {
                case 0:
                    Local(root, "Crate_SciFi", Vector3.zero, 0);
                    Local(root, "Crate_SciFi", new Vector3(0.05f, 0.82f, 0), (float)rng.NextDouble() * 20f - 10f);
                    break;
                case 1:
                    Local(root, "Crate_Wood", new Vector3(-0.3f, 0, 0), 0);
                    Local(root, "Crate_Wood", new Vector3(0.75f, 0, 0.1f), 12f);
                    Local(root, "Crate_Wood", new Vector3(-0.2f, 1f, 0.05f), -8f);
                    break;
                case 2:
                    Local(root, "Barrel_Rusted", new Vector3(-0.35f, 0, 0.2f), 0);
                    Local(root, "Barrel_Painted", new Vector3(0.35f, 0, 0.2f), 40);
                    Local(root, "Barrel_Rusted", new Vector3(0, 0, -0.4f), 80);
                    Local(root, "Crate_Wood", new Vector3(0.9f, 0, -0.6f), 25);
                    break;
                default:
                    Local(root, "Crate_Wood", Vector3.zero, 0);
                    Local(root, "Crate_SciFi", new Vector3(0, 1f, 0), 90);
                    Local(root, "Barrel_Painted", new Vector3(0.95f, 0, 0.3f), 0);
                    break;
            }
        }

        static GameObject Local(Transform root, string id, Vector3 local, float yaw)
        {
            var go = Place(root, id, root.TransformPoint(local), root.eulerAngles.y + yaw);
            return go;
        }

        /// A grass patch: a dense clump of md's grass cards with a bush or two, about 6 m across.
        public static void GrassPatch(Transform parent, Vector3 pos)
        {
            var root = new GameObject("GrassPatch").transform;
            root.SetParent(parent, false);
            root.position = pos;
            var rng = new System.Random(SeedFor(pos, 3));
            int n = 14 + rng.Next(8);
            for (int i = 0; i < n; i++)
            {
                var p = pos + Scatter(rng, 3f);
                if (GrayboxBuilder.InsideBuilding(p, 0.3f)) continue;
                double r = rng.NextDouble();
                Place(root, r < 0.45 ? "Grass_Tall" : r < 0.8 ? "Grass_Short" : "Grass_Dry", p, (float)rng.NextDouble() * 360f, 0.8f + (float)rng.NextDouble() * 0.5f);
            }
            for (int i = 0, b = 1 + rng.Next(2); i < b; i++)
            {
                var p = pos + Scatter(rng, 2.5f);
                if (!GrayboxBuilder.InsideBuilding(p, 1f)) Place(root, rng.NextDouble() < 0.6 ? "Bush_Green" : "Bush_Dry", p, (float)rng.NextDouble() * 360f);
            }
        }

        static Vector3 Scatter(System.Random rng, float radius)
        {
            float a = (float)rng.NextDouble() * Mathf.PI * 2f, d = Mathf.Sqrt((float)rng.NextDouble()) * radius;
            return new Vector3(Mathf.Cos(a) * d, 0, Mathf.Sin(a) * d);
        }

        /// The graybox perimeter keeps its colliders; the floor's renderer gives way to md's ground (tiles
        /// or a world-mapped dirt plane just below them) and the walls get world-mapped concrete.
        public static void SkinPerimeter(Transform level, float size)
        {
            var kit = Kit;
            foreach (Transform t in level)
            {
                if (t.name == "Floor") t.GetComponent<Renderer>().enabled = false;
                else if (t.name.StartsWith("Wall_") && kit.wallSkin) t.GetComponent<Renderer>().sharedMaterial = kit.wallSkin;
            }
            var ground = GameObject.CreatePrimitive(PrimitiveType.Quad);
            ground.name = "GroundVisual";
            Object.Destroy(ground.GetComponent<Collider>());
            ground.transform.SetParent(level, false);
            ground.transform.SetPositionAndRotation(new Vector3(0, -0.03f, 0), Quaternion.Euler(90, 0, 0));
            ground.transform.localScale = new Vector3(size, size, 1);
            var r = ground.GetComponent<Renderer>();
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            if (kit.groundSkin) r.sharedMaterial = kit.groundSkin;
        }

        /// World-mapped concrete on graybox structures that stay (platform, ramp, legs).
        public static void SkinBoxes(Transform level, params string[] names)
        {
            var kit = Kit;
            if (!kit || !kit.wallSkin) return;
            foreach (Transform t in level)
                if (Array.IndexOf(names, t.name) >= 0) t.GetComponent<Renderer>().sharedMaterial = kit.wallSkin;
        }

        /// One md ground tile per 4 m cell over [-half, half]^2; ground tiles get a random quarter turn.
        public static void GroundTiles(Transform parent, Vector3 centre, float half, Func<Vector3, string> pick, System.Random rng)
        {
            var root = new GameObject("GroundTiles").transform;
            root.SetParent(parent, false);
            int n = Mathf.CeilToInt(half * 2f / Tile);
            float start = -(n - 1) * Tile / 2f;
            for (int i = 0; i < n; i++)
                for (int j = 0; j < n; j++)
                {
                    var c = centre + new Vector3(start + i * Tile, 0, start + j * Tile);
                    string id = pick(c);
                    if (id == null) continue;
                    float yaw = id.StartsWith("Ground_") ? rng.Next(4) * 90f : 0f;
                    Place(root, id, c, yaw);
                }
        }

        // ------------------------------------------------------------------ zombies map

        /// The enterable outposts, placed before the cover so nothing spawns inside them.
        public static void ZombiesStructures(Transform level)
        {
            if (!Kit) return;
            Reset();
            // Spawn pad, zombie spawns and the ramp/platform stay clear.
            ReserveBox(new Bounds(new Vector3(0, 0, -6), new Vector3(10, 4, 6)));
            ReserveBox(new Bounds(new Vector3(0, 2, 17), new Vector3(11, 8, 20)));
            foreach (var s in new[] { new Vector3(-40, 0, -40), new Vector3(40, 0, -40), new Vector3(-40, 0, 40), new Vector3(40, 0, 40), new Vector3(0, 0, 40) })
                Reserve(s, 4.5f);

            AddStructure(level, "Outpost_TwoStory", new Vector3(-35f, 0, -2f), 90f, new Vector3(8.4f, 7.2f, 8.4f));
            AddStructure(level, "Outpost_Wide", new Vector3(34.5f, 0, 0f), -90f, new Vector3(12.4f, 3.8f, 8.4f));
        }

        static GameObject AddStructure(Transform level, string id, Vector3 pos, float yaw, Vector3 footprint)
        {
            var go = Place(level, id, pos, yaw);
            if (!go) return null;
            GrayboxBuilder.Buildings.Add(RotatedBounds(pos, footprint, yaw));
            if (id == "Outpost_TwoStory")
            {
                // The stair foot is reached through a 1.2 m gap between the rail posts and the window wall, which the
                // NavMesh closes once eroded by the agent radius: a short level link lets zombies and bots follow
                // players upstairs (the stair and the whole upper floor are one piece on the mesh).
                var link = go.AddComponent<Unity.AI.Navigation.NavMeshLink>();
                link.startPoint = TwoStoryStairFoot;
                link.endPoint = TwoStoryGround;
                link.width = 1f;
                link.bidirectional = true;
            }
            return go;
        }

        public static void DressZombies(Transform level, float size, int seed)
        {
            var kit = Kit;
            if (!kit) return;
            float half = size / 2f;
            var rng = new System.Random(seed * 7919 + 1);
            SkinPerimeter(level, size);
            SkinBoxes(level, "Platform", "PlatformLegA", "PlatformLegB", "Ramp");
            var dress = new GameObject("Dressing").transform;
            dress.SetParent(level, false);

            GroundTiles(dress, Vector3.zero, half, ZombiesGroundAt, rng);

            // Grass on the grass-dirt patches, kept off the cover and out of doorways.
            var grass = new GameObject("Grass").transform;
            grass.SetParent(dress, false);
            int n = Mathf.CeilToInt(size / Tile);
            float start = -(n - 1) * Tile / 2f;
            for (int i = 0; i < n; i++)
                for (int j = 0; j < n; j++)
                {
                    var c = new Vector3(start + i * Tile, 0, start + j * Tile);
                    if (ZombiesGroundAt(c) != "Ground_GrassDirt_4x4") continue;
                    for (int k = 0; k < 4; k++)
                    {
                        var p = c + new Vector3((float)rng.NextDouble() * 4f - 2f, 0, (float)rng.NextDouble() * 4f - 2f);
                        if (Mathf.Abs(p.x) > half - 1.5f || Mathf.Abs(p.z) > half - 1.5f || !IsFree(p, 0.4f, 1f)) continue;
                        double r = rng.NextDouble();
                        Place(grass, r < 0.5 ? "Grass_Short" : r < 0.85 ? "Grass_Tall" : "Grass_Dry", p, (float)rng.NextDouble() * 360f, 0.8f + (float)rng.NextDouble() * 0.5f);
                    }
                    if (rng.NextDouble() < 0.18 && IsFree(c, 1f, 1f)) { Place(grass, rng.NextDouble() < 0.6 ? "Bush_Green" : "Bush_Dry", c, rng.Next(360)); Reserve(c, 1f); }
                }

            // Street lights along the streets, arms over the road (the arm is the model's -Z). The one at the south end of
            // zA's east alley stands 1.3 m further east so the giant fits past it (GrayboxArena.GiantLanes).
            var lights = new (Vector3 p, float yaw)[]
            {
                (new(7.5f, 0, -30), 90), (new(-7.5f, 0, -22), -90), (new(7.5f, 0, -16), 90), (new(-6.2f, 0, 8), -90),
                (new(7.5f, 0, 30), 90), (new(-7.5f, 0, 34), -90), (new(-20, 0, 3.5f), 0), (new(22, 0, 3.5f), 0),
                (new(-30, 0, -11.5f), 180), (new(30, 0, -11.5f), 180),
            };
            int li = 0;
            foreach (var (p, yaw) in lights)
            {
                if (!IsFree(p, 0.6f, 0.8f)) continue;
                Place(dress, li++ % 5 == 3 ? "StreetLight_Broken" : "StreetLight", p, yaw);
                Reserve(p, 1f);
            }

            ScatterProps(dress, rng, half - 3f, new (string, int, float)[]
            {
                ("CarWreck_Burned", 3, 3f), ("DebrisPile_Large", 4, 2.2f), ("DebrisPile_Small", 8, 1.3f),
                ("Tree_Dead_Snag", 4, 1.5f), ("Tree_Dead_Wide", 3, 2.5f), ("Tree_Living", 2, 2.5f),
                ("Rock_Large", 3, 2.8f), ("Rock_Medium", 6, 1.2f), ("Rock_Small", 10, 0.6f),
                ("Barrel_Rusted", 6, 0.5f), ("Barrel_Painted", 4, 0.5f), ("Crate_Wood", 5, 0.8f),
            }, 9f);

            // Rocks and dead brush against the perimeter wall break up its foot.
            for (int i = 0; i < 24; i++)
            {
                float t = (float)rng.NextDouble() * 2f - 1f, inset = half - 1.6f - (float)rng.NextDouble();
                var p = (i % 4) switch { 0 => new Vector3(t * (half - 3), 0, inset), 1 => new Vector3(t * (half - 3), 0, -inset), 2 => new Vector3(inset, 0, t * (half - 3)), _ => new Vector3(-inset, 0, t * (half - 3)) };
                if (!IsFree(p, 1f, 1f)) continue;
                string id = rng.NextDouble() < 0.6 ? (rng.NextDouble() < 0.5 ? "Rock_Medium" : "Rock_Small") : (rng.NextDouble() < 0.5 ? "Bush_Dry" : "Grass_Dry");
                Place(dress, id, p, rng.Next(360));
                Reserve(p, 1f);
            }
        }

        /// Random free spots for each (id, count, radius); never inside buildings or the keep-clear radius
        /// around the map centre.
        static void ScatterProps(Transform parent, System.Random rng, float half, (string id, int count, float radius)[] items, float clearCentre)
        {
            foreach (var (id, count, radius) in items)
                for (int i = 0, placed = 0; i < count * 12 && placed < count; i++)
                {
                    var p = new Vector3(((float)rng.NextDouble() * 2f - 1f) * half, 0, ((float)rng.NextDouble() * 2f - 1f) * half);
                    if (p.magnitude < clearCentre || !IsFree(p, radius, 1f)) continue;
                    Place(parent, id, p, (float)rng.NextDouble() * 360f);
                    Reserve(p, radius);
                    placed++;
                }
        }

        // ------------------------------------------------------------------ battle royale map

        /// Watch towers at the towns and enterable outposts between them; registered as buildings (so they
        /// get loot, show on the map and the cover avoids them).
        public static void BattleStructures(Transform level, float size, Vector2[] towns, int seed)
        {
            if (!Kit) return;
            Reset();
            var rng = new System.Random(seed * 31 + 5);
            float half = size / 2f;
            var tower = new Vector3(5.4f, 9.6f, 5.4f);
            foreach (var t in towns)
            {
                var c = new Vector3(t.x, 0, t.y);
                foreach (var off in new[] { new Vector3(24, 0, 0), new Vector3(-24, 0, 0), new Vector3(0, 0, 24), new Vector3(0, 0, -24), new Vector3(22, 0, 22), new Vector3(-22, 0, -22) })
                {
                    var p = c + off;
                    if (Mathf.Abs(p.x) > half - 10 || Mathf.Abs(p.z) > half - 10 || !IsFree(p, 4.5f, 1f)) continue;
                    float yaw = rng.Next(4) * 90f;
                    AddStructure(level, "WatchTower", p, yaw, tower);
                    Reserve(p, 6f);
                    break;
                }
            }
            int placed = 0;
            for (int i = 0; i < 200 && placed < 10; i++)
            {
                var p = new Vector3(rng.Next(-(int)half + 20, (int)half - 20), 0, rng.Next(-(int)half + 20, (int)half - 20));
                if (!IsFree(p, 8f, 4f)) continue;
                bool two = placed % 2 == 0;
                float yaw = rng.Next(4) * 90f;
                AddStructure(level, two ? "Outpost_TwoStory" : "Outpost_Wide", p, yaw, two ? new Vector3(8.4f, 7.2f, 8.4f) : new Vector3(12.4f, 3.8f, 8.4f));
                Reserve(p, 9f);
                placed++;
            }
        }

        /// Watch tower platforms (to put loot up top): world position of each tower's deck.
        public static IEnumerable<Vector3> TowerDecks(Transform level)
        {
            foreach (Transform t in level)
                if (t.name.StartsWith("SM_Env_WatchTower")) yield return t.position + Vector3.up * 6.0f;
        }

        public static void DressBattle(Transform level, float size, Vector2[] towns, int seed)
        {
            var kit = Kit;
            if (!kit) return;
            float half = size / 2f;
            var rng = new System.Random(seed * 7919 + 2);
            SkinPerimeter(level, size);
            var dress = new GameObject("Dressing").transform;
            dress.SetParent(level, false);

            foreach (var t in towns)
            {
                var c = new Vector3(t.x, 0, t.y);
                // Concrete pad under each town; the buildings bring their own floor plates.
                GroundTiles(dress, c, 22f, p => GrayboxBuilder.InsideBuilding(p, -0.5f) ? null : "Ground_Concrete_4x4", rng);
                foreach (var corner in new[] { new Vector3(21, 0, 21), new Vector3(-21, 0, 21), new Vector3(21, 0, -21), new Vector3(-21, 0, -21) })
                {
                    var p = c + corner;
                    if (!IsFree(p, 0.6f, 0.8f)) continue;
                    // Arm (model -Z) towards the town centre.
                    float yaw = Quaternion.LookRotation(-(c - p).normalized).eulerAngles.y;
                    Place(dress, rng.NextDouble() < 0.2 ? "StreetLight_Broken" : "StreetLight", p, yaw);
                    Reserve(p, 1f);
                }
                CoverLine(dress, c + new Vector3(0, 0, -27), 0f, rng);
                CoverLine(dress, c + new Vector3(27, 0, 0), 90f, rng);
                var car = c + new Vector3(-14 + rng.Next(28), 0, rng.NextDouble() < 0.5 ? -24 : 24);
                if (IsFree(car, 3f, 1f)) { Place(dress, "CarWreck_Burned", car, rng.Next(360)); Reserve(car, 3f); }
            }

            ScatterProps(dress, rng, half - 6f, new (string, int, float)[]
            {
                ("Tree_Living", 30, 2.5f), ("Tree_Dead_Wide", 20, 2.5f), ("Tree_Dead_Snag", 20, 1.5f),
                ("Rock_Large", 24, 2.8f), ("Rock_Medium", 36, 1.2f), ("Rock_Small", 40, 0.6f),
                ("CarWreck_Burned", 12, 3f), ("StreetLight_Broken", 6, 1f),
                ("DebrisPile_Large", 18, 2.2f), ("DebrisPile_Small", 30, 1.3f),
                ("Bush_Green", 60, 1f), ("Bush_Dry", 40, 1f),
                ("Barrel_Rusted", 20, 0.5f), ("Barrel_Painted", 12, 0.5f), ("Crate_Wood", 16, 0.8f), ("Crate_SciFi", 12, 0.8f),
            }, 0f);

            // Meadows: grass clumps across the open ground.
            var grass = new GameObject("Grass").transform;
            grass.SetParent(dress, false);
            for (int i = 0, placed = 0; i < 2000 && placed < 260; i++)
            {
                var p = new Vector3(((float)rng.NextDouble() * 2f - 1f) * (half - 4f), 0, ((float)rng.NextDouble() * 2f - 1f) * (half - 4f));
                if (!IsFree(p, 2f, 1f)) continue;
                bool town = false;
                foreach (var t in towns) if (Mathf.Abs(p.x - t.x) < 23f && Mathf.Abs(p.z - t.y) < 23f) { town = true; break; }
                if (town) continue;
                GrassPatch(grass, p);
                placed++;
            }
        }

        /// A line of cover at a town edge: sandbags or jersey barriers, 3-4 pieces with a gap.
        static void CoverLine(Transform parent, Vector3 centre, float yaw, System.Random rng)
        {
            if (!IsFree(centre, 4f, 1f)) return;
            var root = new GameObject("CoverLine").transform;
            root.SetParent(parent, false);
            root.SetPositionAndRotation(centre, Quaternion.Euler(0, yaw, 0));
            bool sandbags = rng.NextDouble() < 0.5;
            for (int i = -2; i <= 2; i++)
            {
                if (i == 0) continue;   // gap to run through
                var local = new Vector3(i * 2.1f, 0, 0);
                if (sandbags)
                {
                    Local(root, "Sandbags_2m", local, 0);
                    Local(root, "Sandbags_2m", local + Vector3.up * 0.4f, 180);
                    Local(root, "Sandbags_2m", local + Vector3.up * 0.8f, 0);
                }
                else Local(root, rng.NextDouble() < 0.25 ? "JerseyBarrier_Damaged_2m" : "JerseyBarrier_2m", local, 90);
            }
            if (sandbags) Local(root, "Sandbags_Curve90", new Vector3(5.2f, 0, 0), 0);
            Reserve(centre, 5.5f);
        }
    }
}
