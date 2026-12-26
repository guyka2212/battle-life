using System;
using System.IO;
using System.Linq;
using BattleLife.Core;
using UnityEditor;
using UnityEditor.Recorder;
using UnityEditor.Recorder.Encoder;
using UnityEditor.Recorder.Input;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace BattleLife.EditorTools
{
    public static class BattleLifeMenu
    {
        const string ScenesDir = "Assets/_BattleLife/Scenes";
        const string ZombiesScene = ScenesDir + "/Zombies_Graybox.unity";
        const string BattleScene = ScenesDir + "/BattleForLife_Graybox.unity";
        const string MenuScene = ScenesDir + "/MainMenu.unity";
        const string NetPrefabDir = "Assets/_BattleLife/Resources/Net";

        [MenuItem("Battle Life/Create Network Prefabs")]
        public static void CreateNetworkPrefabs()
        {
            Directory.CreateDirectory(NetPrefabDir);
            SavePrefab("NetPlayer", go =>
            {
                go.AddComponent<Unity.Netcode.NetworkObject>();
                AddTransform(go, Unity.Netcode.Components.NetworkTransform.AuthorityModes.Owner);
                go.AddComponent<BattleLife.Network.NetHealth>();
                go.AddComponent<BattleLife.Network.NetPlayer>();
            });
            SavePrefab("NetZombie", go =>
            {
                go.AddComponent<Unity.Netcode.NetworkObject>();
                AddTransform(go, Unity.Netcode.Components.NetworkTransform.AuthorityModes.Server);
                go.AddComponent<BattleLife.Network.NetHealth>();
                go.AddComponent<BattleLife.Network.NetZombie>();
            });
            SavePrefab("NetBot", go =>
            {
                go.AddComponent<Unity.Netcode.NetworkObject>();
                AddTransform(go, Unity.Netcode.Components.NetworkTransform.AuthorityModes.Server);
                go.AddComponent<BattleLife.Network.NetHealth>();
                go.AddComponent<BattleLife.Network.NetBot>();
            });
            CreateBossNetworkPrefab();
            SavePrefab("NetMatchState", go =>
            {
                go.AddComponent<Unity.Netcode.NetworkObject>();
                go.AddComponent<BattleLife.Network.NetMatchState>();
            });
            AssetDatabase.SaveAssets();
            Debug.Log("[BattleLife] Network prefabs saved to " + NetPrefabDir);
        }

        /// The boss's network prefab on its own (making it does not touch the other prefabs' ids).
        public static void CreateBossNetworkPrefab()
        {
            Directory.CreateDirectory(NetPrefabDir);
            SavePrefab("NetBoss", go =>
            {
                go.AddComponent<Unity.Netcode.NetworkObject>();
                AddTransform(go, Unity.Netcode.Components.NetworkTransform.AuthorityModes.Server);
                go.AddComponent<BattleLife.Network.NetHealth>();
                go.AddComponent<BattleLife.Network.NetBoss>();
            });
        }

        // ---------------- Debug: boss waves without playing ten waves (editor only) ----------------
        [MenuItem("Battle Life/Debug/Zombies Start At Wave 10 (Boss)")]
        static void DebugStartBoss() { EditorPrefs.SetInt(BattleLife.Zombies.ZombiesMode.DebugStartPref, 10); Debug.Log("[BattleLife] zombies runs start at wave 10 (boss) in the editor"); }

        [MenuItem("Battle Life/Debug/Zombies Start At Wave 1")]
        static void DebugStartNormal() { EditorPrefs.DeleteKey(BattleLife.Zombies.ZombiesMode.DebugStartPref); Debug.Log("[BattleLife] zombies runs start at wave 1"); }

        static void AddTransform(GameObject go, Unity.Netcode.Components.NetworkTransform.AuthorityModes authority)
        {
            var nt = go.AddComponent<Unity.Netcode.Components.NetworkTransform>();
            nt.AuthorityMode = authority;
            nt.SyncRotAngleX = false; nt.SyncRotAngleZ = false;
            nt.SyncScaleX = nt.SyncScaleY = nt.SyncScaleZ = false;
            nt.Interpolate = true;
        }

        static void SavePrefab(string name, Action<GameObject> build)
        {
            var go = new GameObject(name);
            build(go);
            PrefabUtility.SaveAsPrefabAsset(go, $"{NetPrefabDir}/{name}.prefab");
            UnityEngine.Object.DestroyImmediate(go);
        }

        [MenuItem("Battle Life/Create Main Menu Scene")]
        public static void CreateMainMenuScene()
        {
            Directory.CreateDirectory(ScenesDir);
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var ui = new GameObject("MainMenu");
            ui.AddComponent<BattleLife.UI.MainMenu>();
            ui.AddComponent<UpdateChecker>();
            EditorSceneManager.SaveScene(scene, MenuScene);
            var list = EditorBuildSettings.scenes.Where(s => s.path != MenuScene).ToList();
            list.Insert(0, new EditorBuildSettingsScene(MenuScene, true));   // first scene = what the game opens with
            EditorBuildSettings.scenes = list.ToArray();
            Debug.Log("[BattleLife] Created " + MenuScene);
        }

        [MenuItem("Battle Life/Create Graybox Scenes")]
        public static void CreateGrayboxScenes()
        {
            Directory.CreateDirectory(ScenesDir);
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            var scene = EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);
            new GameObject("GrayboxArena").AddComponent<GrayboxArena>();
            EditorSceneManager.SaveScene(scene, ZombiesScene);

            scene = EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);
            new GameObject("BattleArena").AddComponent<BattleLife.BattleRoyale.BattleArena>();
            EditorSceneManager.SaveScene(scene, BattleScene);

            var list = EditorBuildSettings.scenes.ToList();
            foreach (var path in new[] { BattleScene, ZombiesScene })
                if (list.All(s => s.path != path)) list.Insert(0, new EditorBuildSettingsScene(path, true));
            EditorBuildSettings.scenes = list.ToArray();
            Debug.Log("[BattleLife] Created " + ZombiesScene + " and " + BattleScene);
        }

        // ---------------- Logger helpers ----------------
        static string LogFolder()
        {
            var root = Path.GetFullPath(Path.Combine(Application.dataPath, "..", "log"));
            var latest = Directory.Exists(root)
                ? Directory.GetDirectories(root).Where(d => char.IsDigit(Path.GetFileName(d)[0])).OrderBy(d => d).LastOrDefault()
                : null;
            var dir = latest ?? Path.Combine(root, DateTime.Now.ToString("yyyy-MM-dd_HHmm"));
            Directory.CreateDirectory(Path.Combine(dir, "game"));
            return dir;
        }

        [MenuItem("Battle Life/Log/Capture Game Screenshot")]
        public static void CaptureScreenshot()
        {
            var file = Path.Combine(LogFolder(), "game", $"game_{DateTime.Now:HHmmss}.png");
            ScreenCapture.CaptureScreenshot(file);
            Debug.Log("[BattleLife] Screenshot -> " + file);
        }

        static RecorderController _recorder;

        [MenuItem("Battle Life/Log/Record 10s Clip (Play Mode)")]
        public static void RecordClip() => RecordClip(10f, null);

        /// Last clip path (without .mp4) and whether it is still recording, for scripted captures.
        public static string LastClip { get; private set; }
        public static bool ClipRecording => _recorder != null && _recorder.IsRecording();

        /// Records the Game view with the game's audio (Recorder audio input = the AudioListener mix).
        /// folder: absolute output folder (default: the latest log/&lt;date&gt;/game).
        public static void RecordClip(float seconds, string folder, string fileName = null, bool highQuality = false,
            int width = 1280, int height = 720, float bitrateMbps = 24f)
        {
            if (!EditorApplication.isPlaying) { Debug.LogWarning("[BattleLife] Enter Play Mode first."); return; }
            var settings = ScriptableObject.CreateInstance<RecorderControllerSettings>();
            var movie = ScriptableObject.CreateInstance<MovieRecorderSettings>();
            movie.name = "BattleLifeClip";
            movie.Enabled = true;
            var enc = new CoreEncoderSettings
            {
                Codec = CoreEncoderSettings.OutputCodec.MP4,
                EncodingQuality = highQuality ? CoreEncoderSettings.VideoEncodingQuality.Custom : CoreEncoderSettings.VideoEncodingQuality.Low
            };
            if (highQuality) { enc.TargetBitRate = bitrateMbps; enc.KeyframeDistance = 15; }   // Mbps: particles + flashes need it
            movie.EncoderSettings = enc;
            movie.ImageInputSettings = new GameViewInputSettings { OutputWidth = width, OutputHeight = height };
            movie.CaptureAudio = true;
            if (folder != null) Directory.CreateDirectory(folder);
            movie.OutputFile = Path.Combine(folder ?? Path.Combine(LogFolder(), "game"), fileName ?? $"clip_{DateTime.Now:HHmmss}").Replace('\\', '/');
            LastClip = movie.OutputFile;
            settings.AddRecorderSettings(movie);
            settings.SetRecordModeToManual();
            settings.FrameRate = 30f;
            _recorder = new RecorderController(settings);
            _recorder.PrepareRecording();
            _recorder.StartRecording();
            // The recorder captures at a fixed 30 fps and slows game time to match when the editor is slower,
            // so stop after seconds x 30 recorded frames (game time), not after wall-clock seconds.
            int stopFrame = Time.frameCount + Mathf.CeilToInt(seconds * settings.FrameRate) + 1;
            void Tick()
            {
                if (EditorApplication.isPlaying && Time.frameCount < stopFrame) return;
                EditorApplication.update -= Tick;
                if (_recorder != null && _recorder.IsRecording()) _recorder.StopRecording();
                Debug.Log("[BattleLife] Clip finished.");
            }
            EditorApplication.update += Tick;
            Debug.Log($"[BattleLife] Recording {seconds:0}s clip (with audio) -> " + movie.OutputFile + ".mp4");
        }
    }
}
