using System;
using System.IO;
using BattleLife.DebugTools;
using UnityEditor;
using UnityEditor.Recorder;
using UnityEditor.Recorder.Encoder;
using UnityEditor.Recorder.Input;
using UnityEngine;

namespace BattleLife.EditorTools
{
    /// <summary>Battle Life/Record Trailer: in Play Mode, hands the camera to <see cref="TrailerDirector"/>
    /// (no HUD, eased cinematic shots of the current arena) and records it with Unity Recorder at
    /// 1920x1080, 30 fps, high quality, to log/trailer/trailer_&lt;scene&gt;.mp4, plus a shot list with
    /// timecodes next to it. One clip per scene: run it once in Zombies_Graybox and once in BattleForLife_Graybox.</summary>
    public static class TrailerRecorder
    {
        public const int Width = 1920, Height = 1080;
        public const float Fps = 30f;
        /// Frames of lead-in before the first shot (TAA and auto exposure settle).
        const float LeadIn = 0.5f;

        static RecorderController _recorder;
        public static bool Busy { get; private set; }
        public static string LastClip { get; private set; }

        [MenuItem("Battle Life/Record Trailer")]
        public static void Record()
        {
            if (!EditorApplication.isPlaying) { Debug.LogWarning("[Trailer] Enter Play Mode in a match scene first."); return; }
            if (Busy) { Debug.LogWarning("[Trailer] Already recording."); return; }

            int prevQuality = QualitySettings.GetQualityLevel();
            QualitySettings.SetQualityLevel(0, true);   // High Fidelity
            Time.timeScale = 1f;

            var director = TrailerDirector.Create();
            if (director.Shots.Count == 0) { Debug.LogWarning("[Trailer] No shots found in this scene."); UnityEngine.Object.Destroy(director.gameObject); return; }

            string scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene().name.Replace("_Graybox", "").ToLowerInvariant();
            string dir = Path.Combine(Directory.GetParent(Application.dataPath)!.FullName, "log", "trailer");
            Directory.CreateDirectory(dir);
            string file = Path.Combine(dir, "trailer_" + scene).Replace('\\', '/');

            var settings = ScriptableObject.CreateInstance<RecorderControllerSettings>();
            var movie = ScriptableObject.CreateInstance<MovieRecorderSettings>();
            movie.name = "BattleLifeTrailer";
            movie.Enabled = true;
            movie.EncoderSettings = new CoreEncoderSettings
            {
                Codec = CoreEncoderSettings.OutputCodec.MP4,
                EncodingQuality = CoreEncoderSettings.VideoEncodingQuality.High
            };
            // The trailer camera itself (tagged MainCamera), not the Game view: no IMGUI or overlay can leak in.
            movie.ImageInputSettings = new CameraInputSettings
            {
                Source = ImageSource.TaggedCamera, CameraTag = "MainCamera",
                OutputWidth = Width, OutputHeight = Height, CaptureUI = false, FlipFinalOutput = false
            };
            movie.CaptureAudio = false;
            movie.OutputFile = file;
            settings.AddRecorderSettings(movie);
            settings.SetRecordModeToManual();
            settings.FrameRate = Fps;
            settings.FrameRatePlayback = FrameRatePlayback.Constant;
            settings.CapFrameRate = true;

            _recorder = new RecorderController(settings);
            _recorder.PrepareRecording();
            _recorder.StartRecording();
            Busy = true;
            LastClip = file + ".mp4";
            File.Delete(file + "_shots.txt");

            double playAt = Time.time + LeadIn;
            void Tick()
            {
                bool playing = EditorApplication.isPlaying && director;
                if (playing && !director.Started && Time.time >= playAt) director.Play();
                if (playing && !director.Done) return;
                EditorApplication.update -= Tick;
                if (_recorder != null && _recorder.IsRecording()) _recorder.StopRecording();
                QualitySettings.SetQualityLevel(prevQuality, true);
                bool complete = director && director.Done;
                string log = director ? director.Log : "";
                File.WriteAllText(file + "_shots.txt", (complete ? "status=complete\n" : "status=INTERRUPTED (Play Mode ended early)\n") + log);
                Busy = false;
                Debug.Log((complete ? "[Trailer] Finished " : "[Trailer] Interrupted ") + LastClip);
            }
            EditorApplication.update += Tick;
            Debug.Log($"[Trailer] Recording {director.Shots.Count} shots ({director.Length:F0}s) -> {LastClip}");
        }
    }
}
