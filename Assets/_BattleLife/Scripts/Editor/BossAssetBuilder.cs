using System.Collections.Generic;
using System.IO;
using System.Linq;
using BattleLife.Zombies;
using Newtonsoft.Json.Linq;
using UnityEditor;
using UnityEngine;

namespace BattleLife.EditorTools
{
    /// <summary>md's bosses -> Resources/Boss_<Name>.asset: model, LODs, material, clips with their worm-layer and
    /// cross-fade rules, attacks (warning, hit times, reach) and hitboxes, all read from md's clip JSON.</summary>
    public static class BossAssetBuilder
    {
        const string Models = "Assets/_BattleLife/Art/Models/Bosses";
        const string Anims = "Assets/_BattleLife/Art/Animations/Bosses";
        const string Out = "Assets/_BattleLife/Resources";

        [MenuItem("Battle Life/Build Boss Assets")]
        public static void BuildAll()
        {
            if (File.Exists($"{Models}/SK_Zombie_Colossus.fbx")) BuildColossus();
        }

        /// md's axes (x its left, y backwards, z up) -> Unity model space (x right, y up, z forward).
        public static Vector3 FromMd(JToken t) => new(-(float)t[0], (float)t[2], -(float)t[1]);

        public static BossProfile BuildColossus()
        {
            const string name = "Colossus";
            string model = $"{Models}/SK_Zombie_{name}.fbx", anims = $"{Anims}/SK_Zombie_{name}_Anims.fbx", json = $"{Anims}/SK_Zombie_{name}_Anims.json";
            SetupModel(model);
            var loops = new HashSet<string> { "Worm_Loop", "Idle", "Walk" };
            ArtIntegrationBuilder.SetupClips(anims, loops.Contains);
            LobbyAssetBuilder.FixTextures($"{Models}/Textures");

            var path = $"{Out}/Boss_{name}.asset";
            var p = AssetDatabase.LoadAssetAtPath<BossProfile>(path);
            if (!p) { p = ScriptableObject.CreateInstance<BossProfile>(); AssetDatabase.CreateAsset(p, path); }
            p.displayName = "THE COLOSSUS";
            p.model = AssetDatabase.LoadAssetAtPath<GameObject>(model);
            string tex(string k) => $"{Models}/Textures/T_Zombie_{name}_{k}.png";
            p.material = LobbyAssetBuilder.Lit($"M_Zombie_{name}", tex("BaseColor"), tex("MaskMap"), tex("Normal"), tex("Emission"), p.emission);

            var root = JObject.Parse(File.ReadAllText(json));
            float fps = (float)root["fps"];
            var clipAssets = AssetDatabase.LoadAllAssetsAtPath(anims).OfType<AnimationClip>().Where(c => !c.name.StartsWith("__")).ToDictionary(c => c.name);
            var clips = new List<BossClip>();
            var attacks = new List<BossAttack>();
            foreach (JObject c in root["clips"])
            {
                string n = (string)c["clip"];
                clipAssets.TryGetValue(n, out var asset);
                string worm = (string)c["worm_layer"] ?? "";
                var bc = new BossClip
                {
                    name = n, clip = asset, loop = (bool?)c["loop"] ?? false,
                    wormsOwn = n == "Worm_Strike" || worm.StartsWith("fade out"),
                    wormFadeIn = n == "Hit" ? 0.08f : 0.35f, wormFadeOut = 0.30f,
                    fade = Fade(n, c),
                };
                clips.Add(bc);
                var a = Attack(n, c, fps);
                if (a != null) attacks.Add(a);
            }
            p.clips = clips.ToArray();
            p.attacks = attacks.ToArray();

            var ent = (JObject)root["clips"].First(c => (string)c["clip"] == "Entrance");
            p.entranceRootFromWall = (float)ent["end_distance_from_inner_face_m"];
            p.entranceSlideFrom = (int)ent["leaves_wall_frame"] / fps;
            p.entranceSlideTo = p.entranceLand = (int)ent["land_frame"] / fps;
            p.entranceLandRadius = (float)ent["player_may_be_hit_by_landing_radius_m"];
            var walk = (JObject)root["clips"].First(c => (string)c["clip"] == "Walk");
            p.walkClipSpeed = (float)walk["speed_mps"];
            p.moveSpeed = 3.8f;   // md: 3.6-4.0 (rate 1.27)
            var turn = (JObject)root["clips"].First(c => (string)c["clip"] == "Turn_R");
            p.turnDegrees = (float)turn["turn_degrees"];
            p.navRadius = (float?)root["spawn_notes"]?["navmesh_radius_m"] ?? 2.2f;

            p.hitboxes = Hitboxes(root, p.model).ToArray();
            EditorUtility.SetDirty(p);
            AssetDatabase.SaveAssets();
            Debug.Log($"[Boss] {name}: {p.clips.Length} clips, {p.attacks.Length} attacks, {p.hitboxes.Length} hitboxes");
            return p;
        }

        static void SetupModel(string path)
        {
            if (AssetImporter.GetAtPath(path) is not ModelImporter mi) return;
            if (mi.animationType == ModelImporterAnimationType.Generic && mi.avatarSetup == ModelImporterAvatarSetup.CreateFromThisModel && !mi.importAnimation) return;
            mi.animationType = ModelImporterAnimationType.Generic;
            mi.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
            mi.importAnimation = false;
            mi.SaveAndReimport();
        }

        /// Body cross-fades: turns 0.15 s, walk 0.28 s, Hit as md asks (0.05 s), the entrance none, the rest 0.25 s.
        static float Fade(string n, JObject c)
        {
            if (c["cross_fade_in"] is { } f) return (float)f;
            return n switch { "Turn_L" or "Turn_R" => 0.15f, "Walk" => 0.28f, "Idle" => 0.3f, "Entrance" => 0.01f, "Death" => 0.2f, _ => 0.25f };
        }

        /// md's attack data; damage is ours (a hit hurts, never kills a full-health player at once: BossRules.CapHit).
        static BossAttack Attack(string n, JObject c, float fps)
        {
            float sec(JToken t) => (int)t / fps;
            float[] hits = c["hit_frames"] is JArray hf ? hf.Select(sec).ToArray() : c["hit_frame"] is { } h ? new[] { sec(h) } : null;
            if (hits == null || c["warning_seconds"] == null) return null;
            var a = new BossAttack
            {
                clip = n, warning = (float)c["warning_seconds"], hits = hits, length = (float)c["seconds"],
                weakOpen = c["weak_spot_open_frames"] is JArray w ? new Vector2(sec(w[0]), sec(w[1])) : Vector2.zero,
            };
            switch (n)
            {
                case "Hand_Slam":
                    a.shape = BossAttackShape.Slam;
                    a.centre = new Vector2(-(float)c["hit_centre_x_forward"][0], (float)c["hit_centre_x_forward"][1]);
                    a.radius = (float)c["hit_radius_m"]; a.fullRadius = a.radius * 0.5f;
                    a.damage = 40f; a.edgeDamage = 15f;
                    break;
                case "Sweep":
                    a.shape = BossAttackShape.Sweep;
                    a.reach = (float)c["reach_forward_m"]; a.left = (float)c["reach_side_m"]["left"]; a.right = (float)c["reach_side_m"]["right"];
                    a.heightMin = (float)c["height_band_m"][0]; a.heightMax = (float)c["height_band_m"][1];
                    a.damage = 30f;
                    break;
                case "Worm_Strike":
                    a.shape = BossAttackShape.Worms;
                    a.reach = (float)c["reach_from_root_m"];
                    a.windowEnd = sec(c["best_damage_window_frames"][1]);
                    a.radius = 0.12f;
                    a.damage = 25f;
                    break;
                case "Body_Drop":
                    a.shape = BossAttackShape.Shockwave;
                    a.radius = (float)c["shockwave_radius_m"];
                    a.damage = 35f;
                    break;
                case "Reach_In":
                    a.shape = BossAttackShape.ReachIn; a.indoor = true;
                    a.reach = (float)c["reach_from_root_m"]; a.minForward = 4.4f;
                    a.left = (float)c["rake_side_m"]["left"]; a.right = (float)c["rake_side_m"]["right"];
                    a.damage = 30f;
                    break;
                default: return null;
            }
            return a;
        }

        static IEnumerable<BossHitbox> Hitboxes(JObject root, GameObject model)
        {
            BossHitbox mask = null;
            foreach (JObject h in root["hitboxes"])
            {
                string n = (string)h["name"];
                float dmg = (float)h["damage"];
                if (n == "Worms") continue;
                var b = new BossHitbox
                {
                    name = n, bone = (string)h["bone"], capsule = (string)h["shape"] == "capsule", radius = (float)h["radius"],
                    multiplier = dmg, weakSpot = n.StartsWith("Boils"),
                };
                if (b.capsule) { b.a = FromMd(h["start"]); b.b = FromMd(h["end"]); }
                else b.a = FromMd(h["centre"]);
                if (n == "Mask") mask = b;
                yield return b;
            }
            // worms: a capsule per bone segment, only the part outside the skull (outside the mask capsule)
            var worm = (JObject)root["hitboxes"].First(h => (string)h["name"] == "Worms");
            float wr = (float)worm["radius"], wm = (float)worm["damage"];
            var chains = BossBody.FindWorms(model.transform, "Worm");
            foreach (var chain in chains)
                for (int i = 0; i < chain.Length - 1; i++)
                {
                    Vector3 a = model.transform.InverseTransformPoint(chain[i].position), b = model.transform.InverseTransformPoint(chain[i + 1].position);
                    if (mask != null && Inside(a, mask) && Inside(b, mask)) continue;
                    yield return new BossHitbox { name = chain[i].name, bone = chain[i].name, capsule = true, a = a, b = b, radius = wr, multiplier = wm };
                }
        }

        static bool Inside(Vector3 p, BossHitbox capsule) =>
            BossRules.SegmentDistance(p, p, capsule.a, capsule.b) < capsule.radius;
    }
}
