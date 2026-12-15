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
            SavePrefab("NetMatchState", go =>
            {
                go.AddComponent<Unity.Netcode.NetworkObject>();
                go.AddComponent<BattleLife.Network.NetMatchState>();
            });
            AssetDatabase.SaveAssets();
            Debug.Log("[BattleLife] Network prefabs saved to " + NetPrefabDir);
        }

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
        public static void RecordClip()
        {
            if (!EditorApplication.isPlaying) { Debug.LogWarning("[BattleLife] Enter Play Mode first."); return; }
            var settings = ScriptableObject.CreateInstance<RecorderControllerSettings>();
            var movie = ScriptableObject.CreateInstance<MovieRecorderSettings>();
            movie.name = "BattleLifeClip";
            movie.Enabled = true;
            movie.EncoderSettings = new CoreEncoderSettings
            {
                Codec = CoreEncoderSettings.OutputCodec.MP4,
                EncodingQuality = CoreEncoderSettings.VideoEncodingQuality.Low
            };
            movie.ImageInputSettings = new GameViewInputSettings { OutputWidth = 1280, OutputHeight = 720 };
            movie.CaptureAudio = false;
            movie.OutputFile = Path.Combine(LogFolder(), "game", $"clip_{DateTime.Now:HHmmss}").Replace('\\', '/');
            settings.AddRecorderSettings(movie);
            settings.SetRecordModeToManual();
            settings.FrameRate = 30f;
            _recorder = new RecorderController(settings);
            _recorder.PrepareRecording();
            _recorder.StartRecording();
            double stopAt = EditorApplication.timeSinceStartup + 10.0;
            void Tick()
            {
                if (EditorApplication.isPlaying && EditorApplication.timeSinceStartup < stopAt) return;
                EditorApplication.update -= Tick;
                if (_recorder != null && _recorder.IsRecording()) _recorder.StopRecording();
                Debug.Log("[BattleLife] Clip finished.");
            }
            EditorApplication.update += Tick;
            Debug.Log("[BattleLife] Recording 10s clip -> " + movie.OutputFile + ".mp4");
        }
    }
}
