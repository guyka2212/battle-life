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
            if (File.Exists($"{Models}/SK_Zombie_Brood.fbx")) BuildBrood();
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
            // worms: a capsule per bone segment, only the part outside the skull (outside the mask capsule); the Brood has none
            var worm = (JObject)root["hitboxes"].FirstOrDefault(h => (string)h["name"] == "Worms");
            if (worm == null) yield break;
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

        /// md's Brood (draft 611e8b0): not a boss. No entrance and no worms; Club_Smash is the slam, Blade_Stab reaches in
        /// through doors and 4 m walls' windows (one hit per player), and the charge (Start, Loop, Stop / Wall).
        public static BossProfile BuildBrood()
        {
            const string name = "Brood";
            string model = $"{Models}/SK_Zombie_{name}.fbx", anims = $"{Anims}/SK_Zombie_{name}_Anims.fbx", json = $"{Anims}/SK_Zombie_{name}_Anims.json";
            SetupModel(model);
            var root = JObject.Parse(File.ReadAllText(json));
            var loops = new HashSet<string>(root["clips"].Where(c => (bool?)c["loop"] == true).Select(c => (string)c["clip"]));
            ArtIntegrationBuilder.SetupClips(anims, loops.Contains);
            LobbyAssetBuilder.FixTextures($"{Models}/Textures");

            var path = $"{Out}/Boss_{name}.asset";
            var p = AssetDatabase.LoadAssetAtPath<BossProfile>(path);
            if (!p) { p = ScriptableObject.CreateInstance<BossProfile>(); AssetDatabase.CreateAsset(p, path); }
            p.displayName = "THE BROOD";
            p.isBoss = false;
            p.model = AssetDatabase.LoadAssetAtPath<GameObject>(model);
            p.emission = 4f;
            string tex(string k) => $"{Models}/Textures/T_Zombie_{name}_{k}.png";
            p.material = LobbyAssetBuilder.Lit($"M_Zombie_{name}", tex("BaseColor"), tex("MaskMap"), tex("Normal"), tex("Emission"), p.emission);

            float fps = (float)root["fps"];
            float sec(JToken t) => (int)t / fps;
            JObject clip(string n) => (JObject)root["clips"].FirstOrDefault(c => (string)c["clip"] == n);
            var clipAssets = AssetDatabase.LoadAllAssetsAtPath(anims).OfType<AnimationClip>().Where(c => !c.name.StartsWith("__")).ToDictionary(c => c.name);
            var clips = new List<BossClip>();
            foreach (JObject c in root["clips"])
            {
                string n = (string)c["clip"];
                clipAssets.TryGetValue(n, out var asset);
                clips.Add(new BossClip { name = n, clip = asset, loop = (bool?)c["loop"] ?? false, fade = BroodFade(n, c) });
            }
            p.clips = clips.ToArray();
            p.wormLoop = "";
            p.entranceClip = "";

            var attacks = new List<BossAttack>();
            var club = clip("Club_Smash");
            attacks.Add(new BossAttack
            {
                clip = "Club_Smash", shape = BossAttackShape.Slam, warning = (float)club["warning_seconds"], length = (float)club["seconds"],
                hits = new[] { sec(club["hit_frame"]) }, weakOpen = Open(club, fps),
                centre = new Vector2(-(float)club["hit_centre_x_forward"][0], (float)club["hit_centre_x_forward"][1]),
                radius = (float)club["hit_radius_m"], fullRadius = 0.8f,   // md: full inside 0.8 m, less out to 1.6 m
                damage = 30f, edgeDamage = 12f,
            });
            var stab = clip("Blade_Stab");
            float wallFront = (float)stab["wall_front_face_distance_from_root_m"]["best"];   // 2.1 m: his root from the wall's outside
            float reach = (float)stab["reach_from_root_m"];
            attacks.Add(new BossAttack
            {
                clip = "Blade_Stab", shape = BossAttackShape.ReachIn, indoor = true, oncePerPlayer = true,
                warning = (float)stab["warning_seconds"], length = (float)stab["seconds"],
                hits = new[] { sec(stab["hit_frames"][0]) }, windowEnd = sec(stab["hit_frames"][1]), weakOpen = Open(stab, fps),
                minForward = 1.2f, reach = reach, radius = 0.35f,   // md's damage test: capsule 1.2..3.36 m ahead at 1.3 m, radius 0.35
                left = (float)stab["rake_side_m"]["left"], right = (float)stab["rake_side_m"]["right"],
                heightMin = -0.6f, heightMax = 1.0f,               // a player on his own floor: the blade band is 1.15..1.57 m
                fitMin = wallFront + 0.4f, fitMax = reach + 0.35f - BossRules.ReachInMargin,   // inside the 0.4 m wall, in reach
                damage = 25f,
            });
            var start = clip("Charge_Start"); var loop = clip("Charge_Loop"); var stop = clip("Charge_Stop"); var wall = clip("Charge_Wall");
            var box = loop["hit_shape"];
            attacks.Add(new BossAttack
            {
                clip = "Charge_Start", shape = BossAttackShape.Charge, warning = (float)start["warning_seconds"], length = (float)start["seconds"],
                hits = new[] { (float)start["warning_seconds"] }, weakOpen = Open(stop, fps),
                speed = Mathf.Min(6.5f, (float)loop["speed_mps"]), turnRate = 60f, longest = (float)loop["longest_seconds"],
                minDistance = 6f, maxDistance = 15f, cooldown = 6f,
                moveAt = 0.96f, startRamp = 0.5f, turnUntil = 48f / fps, stopRamp = 0.8f,   // md's speed curves
                wallDistance = (float)wall["wall_contact_distance_m"], recoverAt = 87f / fps,   // md: dazed until frame 87
                minForward = (float)box["forward_m"][0], reach = (float)box["forward_m"][1],
                left = (float)box["half_width_m"], right = (float)box["half_width_m"], heightMax = (float)box["height_m"][1],
                damage = 35f,
            });
            p.attacks = attacks.ToArray();

            var walk = clip("Walk");
            p.walkClipSpeed = (float)walk["speed_mps"];   // 1.7
            p.moveSpeed = 2.2f;                           // md: 1.7-2.6 (rate 1.29); he closes in with the charge
            var turn = clip("Turn_R");
            p.turnDegrees = (float)turn["turn_degrees"];
            p.turnStart = (float)turn["yaw_start_s"];     // 0.08
            p.turnDuration = (float)turn["yaw_duration_s"];   // 1.52
            p.minTurn = 35f;                              // md: good down to about 35 degrees
            p.turnClearance = 2.8f;
            p.navRadius = 1.5f;                           // too wide for the 1.5 m doors: he stays outside
            p.navHeight = (float)root["spawn_notes"]["standing_height_m"] + 0.2f;
            p.meleeStop = 2.4f;                           // the club lands 2.0 m ahead, 1.6 m around
            p.indoorStop = 0.3f;
            p.reachesPlatforms = false;                   // highest point 3.72 m: never a platform or the first floor
            p.aimWindup = true; p.aimDegPerSec = 60f;
            // wherever he stops (within indoorStop of the spot) the stab still fits (fitMin 2.5 .. fitMax 3.41)
            p.reachRing = new[] { 2.85f, 2.95f, 3.05f };
            p.spotMin = 2.8f; p.spotMax = 3.1f;
            p.reachProbe = 1.2f;
            p.openingLeft = 0.55f; p.openingRight = 0.45f;   // a door (1.5 m) or a 4 m wall's window; not a 2 m wall's 0.96 m window
            p.wallFront = 1.9f; p.wallFrontSide = 1.0f;      // closer than 1.9 m he pushes into the wall
            p.shotDepth = 0.5f;
            p.headYawLimit = 30f; p.headPitchLimit = 20f;

            p.baseHealth = 3000f; p.firstWave = BossRules.BroodFirstWave;
            p.rewardBase = 500; p.rewardPerWave = 25;
            p.stagger = 0.12f; p.hitReactEvery = 2f;   // md: Hit at most every 2 s

            var lods = root["lods"];
            p.lodHeights = lods["screen_height"].Select(x => (float)x).ToArray();   // 0.38 / 0.147 / 0.012
            p.lodReferenceSize = 3.6f;
            p.lodCrossFade = 0.2f;

            p.hitboxes = Hitboxes(root, p.model).ToArray();
            p.sounds = BroodSounds(fps);
            EditorUtility.SetDirty(p);
            AssetDatabase.SaveAssets();
            Debug.Log($"[Boss] {name}: {p.clips.Length} clips, {p.attacks.Length} attacks, {p.hitboxes.Length} hitboxes, {p.sounds.Length} sounds");
            return p;
        }

        static Vector2 Open(JObject c, float fps) =>
            c["weak_spot_open_frames"] is JArray w ? new Vector2((int)w[0] / fps, (int)w[1] / fps) : Vector2.zero;

        /// md: Charge_Start -> Charge_Loop with no cross-fade, Charge_Stop 0.12 s, Charge_Wall 0.05 s, Hit 0.05 s.
        static float BroodFade(string n, JObject c)
        {
            if (c["cross_fade_in"] is { } f) return (float)f;
            return n switch
            {
                "Charge_Loop" => 0.01f, "Charge_Stop" => 0.12f, "Charge_Wall" => 0.05f,
                "Turn_L" or "Turn_R" => 0.15f, "Walk" => 0.25f, "Idle" => 0.3f, "Death" => 0.2f, _ => 0.25f,
            };
        }

        /// His own sounds, from the clips' frames in md's notes (the bank has no Brood voice yet: pitched-down
        /// tank and runner voices, impacts and swipes).
        static BossSound[] BroodSounds(float fps)
        {
            BossSound S(string clip, float t, string key, float vol, float pitch, float shake = 0f) =>
                new() { clip = clip, time = t, key = key, volume = vol, pitch = pitch, shake = shake };
            return new[]
            {
                S("Notice", 28 / fps, "zmb_tank_idle", 1f, 0.72f),
                S("Notice", 33 / fps, "zmb_tank_step", 1f, 0.7f, 0.12f),
                S("Walk", 0.05f, "zmb_tank_step", 0.55f, 0.85f),
                S("Walk", 0.5f, "zmb_tank_step", 0.55f, 0.9f),
                S("Club_Smash", 0.15f, "zmb_tank_pain", 0.9f, 0.68f),           // stands tall, club up
                S("Club_Smash", 0.85f, "zmb_swipe", 1f, 0.55f),
                S("Club_Smash", 62 / fps, "imp_concrete", 1f, 0.6f, 0.35f),    // the club hits the ground
                S("Blade_Stab", 0.3f, "zmb_runner_idle", 0.9f, 0.62f),         // sinks low, hisses
                S("Blade_Stab", 58 / fps, "zmb_swipe", 1f, 1.25f),             // the blade goes in
                S("Charge_Start", 0.35f, "zmb_tank_idle", 1f, 0.6f, 0.15f),    // rears up and roars
                S("Charge_Start", 58 / fps, "zmb_tank_step", 1f, 0.75f),
                S("Charge_Loop", 0f, "zmb_tank_step", 0.9f, 1.05f, 0.06f),
                S("Charge_Loop", 0.225f, "zmb_tank_step", 0.9f, 1.1f, 0.06f),
                S("Charge_Stop", 0.05f, "imp_dirt", 1f, 0.6f, 0.1f),
                S("Charge_Wall", 5 / fps, "imp_concrete", 1f, 0.5f, 0.5f),
                S("Charge_Wall", 5 / fps, "imp_metal", 0.8f, 0.55f),
                S("Charge_Wall", 0.6f, "zmb_tank_pain", 0.9f, 0.6f),
                S("Hit", 0f, "zmb_tank_pain", 0.8f, 0.8f),
                S("Stagger", 0.05f, "zmb_tank_pain", 1f, 0.66f),
                S("Sac_Burst", 5 / fps, "hit_flesh", 1f, 0.5f, 0.2f),
                S("Sac_Burst", 0.1f, "zmb_walker_death", 1f, 0.6f),
                S("Death", 0f, "zmb_tank_death", 1f, 0.7f),
                S("Death", 59 / fps, "imp_dirt", 1f, 0.55f, 0.3f),
            };
        }

        static bool Inside(Vector3 p, BossHitbox capsule) =>
            BossRules.SegmentDistance(p, p, capsule.a, capsule.b) < capsule.radius;
    }
}
