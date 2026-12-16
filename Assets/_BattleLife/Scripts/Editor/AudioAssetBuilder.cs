using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using BattleLife.Audio;
using UnityEditor;
using UnityEngine;
using UnityEngine.Audio;

namespace BattleLife.EditorTools
{
    /// <summary>Turns the synthesised WAVs (tools/audio/synth.py -> Assets/_BattleLife/Audio) into game data:
    /// import settings, the AudioMixer (Master > SFX, Music, UI, Ambience with exposed volumes) and
    /// Resources/Audio/SoundBank. Run "Battle Life/Audio/Build Sound Bank" after regenerating the sounds.</summary>
    public static class AudioAssetBuilder
    {
        public const string AudioDir = "Assets/_BattleLife/Audio";
        public const string MixerPath = AudioDir + "/BattleLife.mixer";
        public const string BankPath = "Assets/_BattleLife/Resources/Audio/SoundBank.asset";
        static readonly string[] Buses = { "SFX", "Music", "UI", "Ambience" };

        [MenuItem("Battle Life/Audio/Build Sound Bank")]
        public static void Build()
        {
            AssetDatabase.Refresh();
            var mixer = EnsureMixer();
            var manifestPath = Path.Combine(AudioDir, "manifest.json");
            if (!File.Exists(manifestPath)) { Debug.LogError("[Audio] No manifest: run python tools/audio/synth.py"); return; }
            var keys = ManifestKeys(File.ReadAllText(manifestPath));

            Directory.CreateDirectory(Path.GetDirectoryName(BankPath));
            var bank = AssetDatabase.LoadAssetAtPath<SoundBank>(BankPath);
            if (!bank) { bank = ScriptableObject.CreateInstance<SoundBank>(); AssetDatabase.CreateAsset(bank, BankPath); }
            bank.mixer = mixer;
            bank.entries.Clear();
            int clips = 0;
            foreach (var (key, files) in keys)
            {
                var list = files.Select(f => AssetDatabase.LoadAssetAtPath<AudioClip>($"{AudioDir}/{f}")).Where(c => c).ToArray();
                if (list.Length == 0) { Debug.LogWarning("[Audio] no clips imported for " + key); continue; }
                bank.entries.Add(new SoundBank.Entry { key = key, clips = list, spec = SoundSpec.For(key) });
                clips += list.Length;
            }
            EditorUtility.SetDirty(bank);
            AssetDatabase.SaveAssets();
            Debug.Log($"[Audio] SoundBank: {bank.entries.Count} sounds, {clips} clips, mixer {(mixer ? "ok" : "MISSING")}");
        }

        /// key -> files ("Group/name.wav"), from the synth manifest (tiny hand parser: no JSON package needed).
        public static List<(string key, List<string> files)> ManifestKeys(string json)
        {
            var result = new List<(string, List<string>)>();
            int i = json.IndexOf("\"sounds\"", StringComparison.Ordinal);
            if (i < 0) return result;
            var keyRx = new System.Text.RegularExpressions.Regex("\"([a-z0-9_]+)\": \\{\\s*\"files\": \\[(.*?)\\]", System.Text.RegularExpressions.RegexOptions.Singleline);
            var fileRx = new System.Text.RegularExpressions.Regex("\"file\": \"([^\"]+)\"");
            foreach (System.Text.RegularExpressions.Match m in keyRx.Matches(json, i))
            {
                var files = fileRx.Matches(m.Groups[2].Value).Cast<System.Text.RegularExpressions.Match>().Select(x => x.Groups[1].Value).ToList();
                result.Add((m.Groups[1].Value, files));
            }
            return result;
        }

        // ------------------------------------------------------------ mixer (UnityEditor.Audio internals)

        public static AudioMixer EnsureMixer()
        {
            var existing = AssetDatabase.LoadAssetAtPath<AudioMixer>(MixerPath);
            if (existing && Buses.All(b => existing.FindMatchingGroups(b).Length > 0)) return existing;
            try { return CreateMixer(); }
            catch (Exception e) { Debug.LogError("[Audio] Could not create the mixer: " + e); return existing; }
        }

        static AudioMixer CreateMixer()
        {
            var asm = typeof(Editor).Assembly;
            var ctrlT = asm.GetType("UnityEditor.Audio.AudioMixerController");
            var groupT = asm.GetType("UnityEditor.Audio.AudioMixerGroupController");
            var pathT = asm.GetType("UnityEditor.Audio.AudioGroupParameterPath");
            var exposedT = asm.GetType("UnityEditor.Audio.ExposedAudioParameter");
            const BindingFlags all = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static;

            if (File.Exists(MixerPath)) AssetDatabase.DeleteAsset(MixerPath);
            var ctrl = ctrlT.GetMethod("CreateMixerControllerAtPath", all).Invoke(null, new object[] { MixerPath });
            var master = ctrlT.GetProperty("masterGroup", all).GetValue(ctrl);
            var create = ctrlT.GetMethod("CreateNewGroup", all);
            var addChild = ctrlT.GetMethod("AddChildToParent", all);
            var addExposed = ctrlT.GetMethod("AddExposedParameter", all);
            var volGuid = groupT.GetMethod("GetGUIDForVolume", all);
            var addView = ctrlT.GetMethod("AddGroupToCurrentView", all);

            var exposedNames = new List<(GUID guid, string name)>();
            void Expose(object group, string name)
            {
                var guid = (GUID)volGuid.Invoke(group, null);
                var path = Activator.CreateInstance(pathT, group, guid);
                addExposed.Invoke(ctrl, new[] { path });
                exposedNames.Add((guid, name));
            }
            Expose(master, AudioManager.MasterParam);
            string[] param = { "SfxVol", "MusicVol", "UIVol", "AmbienceVol" };
            for (int i = 0; i < Buses.Length; i++)
            {
                var g = create.Invoke(ctrl, new object[] { Buses[i], false });
                addChild.Invoke(ctrl, new[] { g, master });
                addView?.Invoke(ctrl, new[] { g });
                Expose(g, param[i]);
            }

            // rename the exposed parameters (they are created as "MyExposedParam N")
            var prop = ctrlT.GetProperty("exposedParameters", all);
            var arr = (Array)prop.GetValue(ctrl);
            var nameField = exposedT.GetField("name", all);
            var guidField = exposedT.GetField("guid", all);
            for (int i = 0; i < arr.Length; i++)
            {
                var item = arr.GetValue(i);
                var g = (GUID)guidField.GetValue(item);
                var n = exposedNames.FirstOrDefault(x => x.guid == g).name;
                if (n != null) { nameField.SetValue(item, n); arr.SetValue(item, i); }
            }
            prop.SetValue(ctrl, arr);
            ctrlT.GetMethod("OnSubAssetChanged", all)?.Invoke(ctrl, null);
            EditorUtility.SetDirty((UnityEngine.Object)ctrl);
            AssetDatabase.SaveAssets();
            AssetDatabase.ImportAsset(MixerPath);
            var mixer = AssetDatabase.LoadAssetAtPath<AudioMixer>(MixerPath);
            Debug.Log("[Audio] Mixer created: " + MixerPath);
            return mixer;
        }
    }

    /// <summary>Import settings for the synthesised sounds: mono, Vorbis; one-shots decompressed on load
    /// (no decode cost when a gun fires 15 times a second), loops compressed in memory.</summary>
    public class AudioImportRules : AssetPostprocessor
    {
        void OnPreprocessAudio()
        {
            if (!assetPath.StartsWith(AudioAssetBuilder.AudioDir + "/")) return;
            var imp = (AudioImporter)assetImporter;
            bool loop = assetPath.Contains("_loop_");
            bool music = assetPath.Contains("/Music/");
            imp.forceToMono = true;
            imp.loadInBackground = music;
            var s = imp.defaultSampleSettings;
            s.loadType = loop ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad;
            s.compressionFormat = AudioCompressionFormat.Vorbis;
            s.quality = music ? 0.55f : 0.7f;
            s.sampleRateSetting = AudioSampleRateSetting.PreserveSampleRate;
            s.preloadAudioData = true;
            imp.defaultSampleSettings = s;
        }
    }
}
