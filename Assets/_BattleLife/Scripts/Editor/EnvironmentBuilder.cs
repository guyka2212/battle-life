using System.Collections.Generic;
using System.IO;
using System.Linq;
using BattleLife.Core;
using BattleLife.Lobby;
using Newtonsoft.Json.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

namespace BattleLife.EditorTools
{
    /// <summary>Battle Life/Build Environment: turns md's environment exports into game-ready prefabs.
    /// Normal / linear mask imports, HDRP Lit materials per texture set (foliage alpha-clipped and
    /// double-sided, lamps and light strips emissive), one prefab per model with its LODGroup tuned and
    /// the box colliders from EnvColliders.json, a spot light in each working street light, then
    /// Resources/EnvironmentKit.asset for the arenas and the lobby diorama's floor and props.
    /// Safe to re-run after md re-exports.</summary>
    public static class EnvironmentBuilder
    {
        const string EnvDir = "Assets/_BattleLife/Art/Models/Environment";
        const string MatDir = "Assets/_BattleLife/Art/Materials/Environment";
        const string PrefabDir = "Assets/_BattleLife/Prefabs/Environment";
        const string KitPath = "Assets/_BattleLife/Resources/EnvironmentKit.asset";
        const string LobbyPath = "Assets/_BattleLife/Resources/LobbyAssets.asset";
        static readonly string[] ModelDirs = { "Walls", "Cover", "Buildings", "Ground", "Foliage", "Rocks", "Props" };
        static readonly string[] Prefixes = { "SM_Env_", "SM_Fol_", "SM_Prop_" };
        static readonly string[] OldKit = { "SM_Prop_Barrier_2m", "SM_Prop_Crate_Cover" };   // pre-kit models, not part of md's env set
        // Models whose LOD1/LOD2 are broken get LOD0 only until md re-exports them. (SM_Prop_Crate_Wood was here until
        // md's hand-built LODs in 4b3bb40.)
        static readonly string[] BrokenLods = { };

        // Emission in nits, tuned for the arenas' dusk exposure (EV ~10-12).
        public const float LampNits = 9000f, StripNits = 1400f, KitNits = 1400f;
        // Street light: warm sodium-white spot under the lamp head.
        public const float LampLumen = 90000f, LampRange = 24f, LampAngle = 115f, LampFade = 70f;
        public static readonly Color LampColor = new(1f, 0.78f, 0.52f);

        [MenuItem("Battle Life/Build Environment")]
        public static void Build()
        {
            FixTextures(EnvDir + "/Textures");
            FixTextures(EnvDir + "/Ground/Textures");
            Directory.CreateDirectory(MatDir);
            Directory.CreateDirectory(PrefabDir);

            var colliders = JObject.Parse(File.ReadAllText(EnvDir + "/EnvColliders.json"))["models"] as JObject;
            // md's building kit brings its own boxes (rotated ones included); they replace the older entries.
            if (colliders != null && File.Exists(EnvDir + "/BldColliders.json"))
                foreach (var e in (JObject)JObject.Parse(File.ReadAllText(EnvDir + "/BldColliders.json"))["models"])
                    colliders[e.Key] = e.Value;
            var mats = new Dictionary<string, Material>();
            var kit = AssetDatabase.LoadAssetAtPath<EnvironmentKit>(KitPath);
            if (!kit)
            {
                kit = ScriptableObject.CreateInstance<EnvironmentKit>();
                AssetDatabase.CreateAsset(kit, KitPath);
            }
            kit.pieces.Clear();

            foreach (var dir in ModelDirs)
                foreach (var file in Directory.GetFiles($"{EnvDir}/{dir}", "*.fbx").OrderBy(f => f))
                {
                    var path = file.Replace('\\', '/');
                    var name = Path.GetFileNameWithoutExtension(path);
                    if (!Prefixes.Any(name.StartsWith) || OldKit.Contains(name)) continue;
                    var prefab = BuildPrefab(path, name, colliders?[name] as JArray, mats);
                    if (prefab) kit.pieces.Add(new EnvironmentKit.Piece { id = EnvironmentKit.IdFor(name), prefab = prefab });
                }

            kit.buildingLooks = BuildingLooks(mats);
            kit.wallSkin = WorldMaterial("M_Env_ConcreteWall_World", "Env_ConcreteWall", 0.25f, triplanar: true);
            kit.roofSkin = WorldMaterial("M_Env_Roof_World", "Env_ConcreteWall", 0.5f, triplanar: true);
            kit.groundSkin = WorldMaterial("M_Ground_DirtGravel_World", "Ground_DirtGravel", 0.25f, triplanar: false);
            EditorUtility.SetDirty(kit);
            EnvironmentKit.ResetCache();

            var lobby = AssetDatabase.LoadAssetAtPath<LobbyAssets>(LobbyPath);
            if (lobby) { AssignLobby(lobby); EditorUtility.SetDirty(lobby); }
            AssetDatabase.SaveAssets();
            Debug.Log($"[Env] {kit.pieces.Count} prefabs in {PrefabDir}, {mats.Count} materials in {MatDir}");
        }

        /// The lobby diorama's treadmill: md's floor plate (+ hazard rows) and env props at the sides.
        public static void AssignLobby(LobbyAssets a)
        {
            GameObject P(string model) => AssetDatabase.LoadAssetAtPath<GameObject>($"{PrefabDir}/{model}.prefab");
            if (!P("SM_Env_FloorPlate_4x4")) return;   // environment not built yet: keep what's there
            a.floorTile = P("SM_Env_FloorPlate_4x4");
            a.floorTileAlt = P("SM_Env_FloorPlate_4x4_Hazard");
            a.props = new[]
            {
                "SM_Env_JerseyBarrier_2m", "SM_Env_JerseyBarrier_Damaged_2m", "SM_Prop_Crate_SciFi", "SM_Prop_Crate_Wood",
                "SM_Prop_DebrisPile_Small", "SM_Prop_DebrisPile_Large", "SM_Prop_Barrel_Rusted", "SM_Env_Sandbags_2m",
            }.Select(P).Where(g => g).ToArray();
            a.lamps = new[] { "SM_Prop_StreetLight", "SM_Prop_StreetLight_Broken" }.Select(P).Where(g => g).ToArray();
        }

        // ------------------------------------------------------------------ prefabs

        enum Kind { Building, Kit, Wall, Cover, Ground, Grass, Foliage, Tree, Rock, Prop, Lamp }

        // md's building kit (walls aside): floors, slabs, stairs, roof pieces, room props, rubble and ivy.
        static readonly string[] KitPrefixes = { "SM_Env_Building_", "SM_Env_Floor_", "SM_Env_Stair", "SM_Env_Roof_", "SM_Env_Room_", "SM_Env_Rubble", "SM_Env_Ivy" };

        static Kind KindOf(string name)
        {
            if (name.Contains("Outpost") || name.Contains("WatchTower") || name.Contains("Platform_Ramp")) return Kind.Building;
            if (name.StartsWith("SM_Env_Wall")) return Kind.Wall;
            if (KitPrefixes.Any(name.StartsWith)) return Kind.Kit;   // before Ground: Building_FloorPlate_* is not a ground tile
            if (name.Contains("Ground_") || name.Contains("FloorPlate")) return Kind.Ground;
            if (name.Contains("Grass")) return Kind.Grass;
            if (name.Contains("Bush")) return Kind.Foliage;
            if (name.Contains("Tree")) return Kind.Tree;
            if (name.Contains("Rock")) return Kind.Rock;
            if (name == "SM_Prop_StreetLight") return Kind.Lamp;
            if (name.StartsWith("SM_Env_")) return Kind.Cover;
            return Kind.Prop;
        }

        /// mt's rule for the building kit: a piece switches LOD where its longest side covers
        /// size / (1.62 x distance) of the screen. Kit pieces and walls at 12 m and 40 m, the outposts,
        /// tower and platform at 14 m and 50 m, and nothing is culled inside the map (450 m covers the
        /// 300 m battle map's diagonal).
        public const float LodScreen = 1.62f, CullDistance = 450f;
        public static float LodHeightAt(float size, float distance) => size / (LodScreen * distance);
        public static float[] LodDistances(bool building) => building ? new[] { 14f, 50f } : new[] { 12f, 40f };

        static bool ByDistance(Kind k) => k is Kind.Building or Kind.Kit or Kind.Wall;

        /// Transition heights for an object of this size: one per LOD switch, then the cull height, always
        /// falling and below 1.
        public static float[] DistanceHeights(float size, int lods, bool building)
        {
            var d = LodDistances(building);
            var h = new float[lods];
            for (int i = 0; i < lods; i++)
                h[i] = LodHeightAt(size, i == lods - 1 ? CullDistance : d[Mathf.Min(i, d.Length - 1)]);
            for (int i = 0; i < lods; i++)
            {
                h[i] = Mathf.Min(h[i], 0.95f - 0.05f * i);
                if (i > 0) h[i] = Mathf.Min(h[i], h[i - 1] * 0.9f);
            }
            return h;
        }

        /// Screen-relative transition heights per LOD (last = cull).
        static float[] LodHeights(Kind k, int lods) => k switch
        {
            Kind.Building => new[] { 0.2f, 0.07f, 0.004f },
            Kind.Wall => new[] { 0.25f, 0.08f, 0.006f },
            Kind.Tree => new[] { 0.3f, 0.1f, 0.008f },
            Kind.Grass => new[] { 0.035f },
            Kind.Foliage => lods > 2 ? new[] { 0.2f, 0.06f, 0.02f } : new[] { 0.15f, 0.02f },
            Kind.Rock => new[] { 0.2f, 0.06f, 0.008f },
            Kind.Lamp => new[] { 0.15f, 0.05f, 0.006f },
            _ => new[] { 0.2f, 0.06f, 0.012f },
        };

        static GameObject BuildPrefab(string modelPath, string name, JArray colliders, Dictionary<string, Material> mats)
        {
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(modelPath);
            if (!model) return null;
            var kind = KindOf(name);
            var go = (GameObject)PrefabUtility.InstantiatePrefab(model);
            try
            {
                // Materials: md's embedded ones -> our HDRP Lit set, matched by name.
                foreach (var r in go.GetComponentsInChildren<MeshRenderer>())
                {
                    var shared = r.sharedMaterials;
                    for (int i = 0; i < shared.Length; i++)
                        if (shared[i]) shared[i] = MaterialFor(shared[i], mats) ?? shared[i];
                    r.sharedMaterials = shared;
                    bool castsNone = kind is Kind.Ground or Kind.Grass;
                    r.shadowCastingMode = castsNone ? ShadowCastingMode.Off : ShadowCastingMode.On;
                    r.receiveShadows = true;
                }

                if (BrokenLods.Contains(name))
                    foreach (var r in go.GetComponentsInChildren<MeshRenderer>().Where(r => !r.name.EndsWith("_LOD0")).ToArray())
                        r.gameObject.SetActive(false);   // part of the model prefab: disable, cannot delete
                SetupLods(go, kind);

                // Colliders from md's EnvColliders.json.
                var old = go.transform.Find("Colliders");
                if (old) Object.DestroyImmediate(old.gameObject);
                if (colliders != null && colliders.Count > 0)
                {
                    var holder = new GameObject("Colliders").transform;
                    holder.SetParent(go.transform, false);
                    int i = 0;
                    foreach (var e in colliders)
                    {
                        var c = V3(e["center"]); var s = V3(e["size"]);
                        Quaternion? rot = null;
                        if (e["rotation"] is JArray q) rot = new Quaternion((float)q[0], (float)q[1], (float)q[2], (float)q[3]);
                        else if (e["rotY"] != null) rot = Quaternion.Euler(0, (float)e["rotY"], 0);
                        if (rot.HasValue && rot.Value != Quaternion.identity)
                        {
                            var child = new GameObject($"Box_{i}").transform;
                            child.SetParent(holder, false);
                            child.localPosition = c;
                            child.localRotation = rot.Value;
                            child.gameObject.AddComponent<BoxCollider>().size = s;
                        }
                        else
                        {
                            var b = holder.gameObject.AddComponent<BoxCollider>();
                            b.center = c; b.size = s;
                        }
                        i++;
                    }
                }

                // Working street lights light the ground under the lamp head.
                var lampOld = go.transform.Find("LampLight");
                if (lampOld) Object.DestroyImmediate(lampOld.gameObject);
                if (kind == Kind.Lamp) AddLampLight(go);

                foreach (var t in go.GetComponentsInChildren<Transform>(true))
                    GameObjectUtility.SetStaticEditorFlags(t.gameObject,
                        kind is Kind.Grass or Kind.Foliage ? StaticEditorFlags.BatchingStatic : StaticEditorFlags.BatchingStatic | StaticEditorFlags.OccluderStatic | StaticEditorFlags.OccludeeStatic);

                var path = $"{PrefabDir}/{name}.prefab";
                return PrefabUtility.SaveAsPrefabAsset(go, path);
            }
            finally { Object.DestroyImmediate(go); }
        }

        static void SetupLods(GameObject go, Kind kind)
        {
            var renderers = go.GetComponentsInChildren<MeshRenderer>();
            var byLevel = new SortedDictionary<int, List<Renderer>>();
            foreach (var r in renderers)
            {
                int lod = 0;
                int idx = r.name.LastIndexOf("_LOD", System.StringComparison.Ordinal);
                if (idx >= 0 && int.TryParse(r.name.Substring(idx + 4), out var n)) lod = n;
                if (!byLevel.TryGetValue(lod, out var list)) byLevel[lod] = list = new List<Renderer>();
                list.Add(r);
            }
            var group = go.GetComponent<LODGroup>();
            // Ground tiles are always near the camera's feet or hidden by fog; no LOD needed.
            if (kind == Kind.Ground) { if (group) Object.DestroyImmediate(group); return; }
            if (!group) group = go.AddComponent<LODGroup>();
            var levels = byLevel.Values.ToList();
            var h = LodHeights(kind, levels.Count);
            if (ByDistance(kind))
            {
                // The rule needs the group's size: set up once, measure, then set the real heights.
                group.SetLODs(levels.Select((l, i) => new LOD(0.5f / (i + 1), l.ToArray())).ToArray());
                group.RecalculateBounds();
                h = DistanceHeights(group.size, levels.Count, kind == Kind.Building);
                var lodsD = new LOD[levels.Count];
                for (int i = 0; i < levels.Count; i++) lodsD[i] = new LOD(h[i], levels[i].ToArray());
                group.SetLODs(lodsD);
                group.fadeMode = LODFadeMode.None;
                group.RecalculateBounds();
                return;
            }
            var lods = new LOD[levels.Count];
            for (int i = 0; i < levels.Count; i++)
            {
                // Last LOD always culls at the table's last height; earlier ones step down the table.
                float t = i == levels.Count - 1 ? h[^1] : h[Mathf.Min(i, h.Length - 2)];
                lods[i] = new LOD(t, levels[i].ToArray());
            }
            group.SetLODs(lods);
            group.fadeMode = LODFadeMode.None;
            group.RecalculateBounds();
        }

        static void AddLampLight(GameObject go)
        {
            // Lamp head: the M_Prop_LampEmissive sub-mesh of LOD0.
            Vector3 head = new(0, 6.15f, -1.02f);
            var mf = go.GetComponentsInChildren<MeshFilter>().FirstOrDefault(m => m.name.EndsWith("_LOD0")) ?? go.GetComponentInChildren<MeshFilter>();
            var mr = mf ? mf.GetComponent<MeshRenderer>() : null;
            if (mr)
                for (int i = 0; i < mf.sharedMesh.subMeshCount && i < mr.sharedMaterials.Length; i++)
                    if (mr.sharedMaterials[i] && mr.sharedMaterials[i].name.StartsWith("M_Prop_LampEmissive"))
                        head = mf.transform.TransformPoint(mf.sharedMesh.GetSubMesh(i).bounds.center);
            var lgo = new GameObject("LampLight");
            lgo.transform.SetParent(go.transform, false);
            lgo.transform.localPosition = head + Vector3.down * 0.12f;
            lgo.transform.localRotation = Quaternion.Euler(90, 0, 0);
            var l = lgo.AddComponent<Light>();
            var hd = lgo.AddComponent<HDAdditionalLightData>();
            l.type = LightType.Spot;
            l.lightUnit = LightUnit.Lumen;
            l.intensity = LampLumen;
            l.range = LampRange;
            l.spotAngle = LampAngle;
            l.innerSpotAngle = 55f;
            l.color = LampColor;
            l.shadows = LightShadows.None;          // dozens of these: unshadowed keeps the frame rate sane
            hd.fadeDistance = LampFade;
            hd.volumetricDimmer = 0.6f;
            hd.volumetricFadeDistance = 50f;
        }

        static Vector3 V3(JToken t) => new((float)t[0], (float)t[1], (float)t[2]);

        // ------------------------------------------------------------------ materials

        static Material MaterialFor(Material embedded, Dictionary<string, Material> mats)
        {
            var name = embedded.name.Replace(" (Instance)", "");
            if (name.StartsWith("M_Kit_") || name.StartsWith("M_Wall_")) return null;   // pre-kit colours: keep
            if (mats.TryGetValue(name, out var m)) return m;
            var set = name.Substring(2);                       // M_Env_ConcreteWall -> Env_ConcreteWall
            var baseTex = FindTexture(set, "BaseColor");
            if (baseTex)
            {
                bool foliage = name.Contains("GrassAtlas") || name.Contains("LeafAtlas");
                m = Lit(name, baseTex, FindTexture(set, "MaskMap"), FindTexture(set, "Normal"), foliage, FindTexture(set, "Emission"));
            }
            else
            {
                // Untextured accents: md's colour; lamps and light strips glow.
                var col = embedded.HasProperty("_BaseColor") ? embedded.GetColor("_BaseColor") : embedded.color;
                float nits = name == "M_Prop_LampEmissive" ? LampNits : name.EndsWith("_Light") ? StripNits : 0f;
                m = Flat(name, col, nits, embedded.HasProperty("_Smoothness") ? embedded.GetFloat("_Smoothness") : 0.5f);
            }
            mats[name] = m;
            return m;
        }

        static Texture2D FindTexture(string set, string map)
        {
            foreach (var dir in new[] { EnvDir + "/Textures", EnvDir + "/Ground/Textures" })
            {
                var t = AssetDatabase.LoadAssetAtPath<Texture2D>($"{dir}/T_{set}_{map}.png");
                if (t) return t;
            }
            return null;
        }

        static Material LoadOrCreate(string name)
        {
            var path = $"{MatDir}/{name}.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (!m) { m = new Material(Shader.Find("HDRP/Lit")); AssetDatabase.CreateAsset(m, path); }
            m.shader = Shader.Find("HDRP/Lit");
            return m;
        }

        /// The building kit's other three colour sets: same mask, normal and emission maps as M_Bld_Kit,
        /// their own base colour. Index = EnvironmentDresser.Style (0 = M_Bld_Kit itself).
        static Material[] BuildingLooks(Dictionary<string, Material> mats)
        {
            if (!mats.TryGetValue("M_Bld_Kit", out var a)) return new Material[0];
            var looks = new List<Material> { a };
            foreach (var x in new[] { "B", "C", "D" })
            {
                var baseTex = FindTexture($"Bld_Kit_{x}", "BaseColor");
                if (!baseTex) break;
                looks.Add(Lit($"M_Bld_Kit_{x}", baseTex, FindTexture("Bld_Kit", "MaskMap"), FindTexture("Bld_Kit", "Normal"), false, FindTexture("Bld_Kit", "Emission")));
            }
            return looks.ToArray();
        }

        static Material Lit(string name, Texture2D baseTex, Texture2D mask, Texture2D normal, bool foliage, Texture2D emission = null)
        {
            var m = LoadOrCreate(name);
            m.SetColor("_BaseColor", Color.white);
            m.SetTexture("_BaseColorMap", baseTex);
            m.SetTexture("_MaskMap", mask);
            m.SetFloat("_MetallicRemapMin", 0f); m.SetFloat("_MetallicRemapMax", 1f);
            m.SetFloat("_SmoothnessRemapMin", 0f); m.SetFloat("_SmoothnessRemapMax", 1f);
            m.SetFloat("_AORemapMin", 0f); m.SetFloat("_AORemapMax", 1f);
            if (!mask) { m.SetFloat("_Metallic", 0f); m.SetFloat("_Smoothness", 0.35f); }
            m.SetTexture("_NormalMap", normal);
            m.SetFloat("_NormalScale", 1f);
            m.SetFloat("_AlphaCutoffEnable", foliage ? 1f : 0f);
            m.SetFloat("_AlphaCutoff", 0.45f);
            m.SetFloat("_AlphaCutoffShadow", 0.45f);
            m.SetFloat("_DoubleSidedEnable", foliage ? 1f : 0f);
            m.SetFloat("_DoubleSidedNormalMode", 1f);   // mirror: both faces of a card light like its front
            m.SetFloat("_CullMode", foliage ? 0f : 2f);
            m.SetFloat("_UVBase", 0f);
            // Light strips, lamps and window plates: the emission map in md's colours (blue outside, warm inside).
            m.SetTexture("_EmissiveColorMap", emission);
            m.SetColor("_EmissiveColor", Color.black);
            if (emission)
            {
                m.SetFloat("_UseEmissiveIntensity", 1f);
                m.SetFloat("_EmissiveIntensityUnit", 0f);   // nits
                m.SetFloat("_EmissiveIntensity", KitNits);
                m.SetColor("_EmissiveColorLDR", Color.white);
                m.SetColor("_EmissiveColor", Color.white * KitNits);
                m.SetFloat("_EmissiveExposureWeight", 1f);
            }
            m.enableInstancing = true;
            HDMaterial.ValidateMaterial(m);
            EditorUtility.SetDirty(m);
            return m;
        }

        static Material Flat(string name, Color col, float nits, float smoothness)
        {
            var m = LoadOrCreate(name);
            m.SetColor("_BaseColor", col);
            m.SetTexture("_BaseColorMap", null);
            m.SetTexture("_MaskMap", null);
            m.SetTexture("_NormalMap", null);
            m.SetFloat("_Metallic", 0f);
            m.SetFloat("_Smoothness", smoothness);
            m.SetFloat("_UseEmissiveIntensity", nits > 0 ? 1f : 0f);
            m.SetFloat("_EmissiveIntensityUnit", 0f);   // nits
            m.SetFloat("_EmissiveIntensity", nits);
            m.SetColor("_EmissiveColorLDR", nits > 0 ? col : Color.black);
            m.SetColor("_EmissiveColor", nits > 0 ? col.linear * nits : Color.black);
            m.SetFloat("_EmissiveExposureWeight", 1f);
            m.enableInstancing = true;
            HDMaterial.ValidateMaterial(m);
            EditorUtility.SetDirty(m);
            return m;
        }

        /// World-space (tri)planar version of a texture set, for big graybox boxes with no usable UVs.
        static Material WorldMaterial(string name, string set, float worldScale, bool triplanar)
        {
            var m = LoadOrCreate(name);
            m.SetColor("_BaseColor", Color.white);
            m.SetTexture("_BaseColorMap", FindTexture(set, "BaseColor"));
            m.SetTexture("_MaskMap", FindTexture(set, "MaskMap"));
            m.SetFloat("_MetallicRemapMax", 1f); m.SetFloat("_SmoothnessRemapMax", 1f); m.SetFloat("_AORemapMax", 1f);
            m.SetTexture("_NormalMap", FindTexture(set, "Normal"));
            m.SetFloat("_UVBase", triplanar ? 5f : 4f);      // UVBaseMapping: 4 planar, 5 triplanar
            m.SetFloat("_ObjectSpaceUVMapping", 0f);
            m.SetFloat("_TexWorldScale", worldScale);
            m.SetVector("_UVMappingMask", new Vector4(1, 0, 0, 0));
            m.SetColor("_EmissiveColor", Color.black);
            HDMaterial.ValidateMaterial(m);
            EditorUtility.SetDirty(m);
            return m;
        }

        static void FixTextures(string dir)
        {
            if (!Directory.Exists(dir)) return;
            foreach (var f in Directory.GetFiles(dir, "*.png"))
            {
                if (AssetImporter.GetAtPath(f.Replace('\\', '/')) is not TextureImporter ti) continue;
                bool normal = f.EndsWith("_Normal.png"), mask = f.EndsWith("_MaskMap.png"), baseCol = f.EndsWith("_BaseColor.png");
                bool changed = false;
                if (normal && ti.textureType != TextureImporterType.NormalMap) { ti.textureType = TextureImporterType.NormalMap; changed = true; }
                if (mask && ti.sRGBTexture) { ti.sRGBTexture = false; changed = true; }
                // Cards and leaves are cut out by the base colour's alpha.
                if (baseCol && (f.Contains("GrassAtlas") || f.Contains("LeafAtlas")) && !ti.alphaIsTransparency) { ti.alphaIsTransparency = true; changed = true; }
                if (changed) ti.SaveAndReimport();
            }
        }
    }
}
