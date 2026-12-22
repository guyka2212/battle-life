using System;
using UnityEngine;

namespace BattleLife.Core
{
    /// <summary>Player options from the SETTINGS screen, saved in PlayerPrefs. Gameplay reads the few
    /// values it needs (mouse sensitivity, field of view); the rest are applied to Unity here.</summary>
    public static class GameSettings
    {
        public const float MinSensitivity = 0.2f, MaxSensitivity = 3f;
        public const float MinFov = 65f, MaxFov = 100f, DefaultFov = 78f;
        public const float MinUiScale = 0.8f, MaxUiScale = 1.25f;

        static bool _loaded;
        static float _sensitivity = 1f, _fov = DefaultFov, _volume = 0.8f, _uiScale = 1f, _music = 0.6f, _sfx = 1f;
        static bool _vsync = true, _fullscreen = true, _damageNumbers = true;
        static int _quality = -1;

        public static event Action Changed;

        /// Multiplier on the base mouse look speed.
        public static float Sensitivity { get { Load(); return _sensitivity; } set { _sensitivity = Mathf.Clamp(value, MinSensitivity, MaxSensitivity); } }
        /// Hip-fire vertical field of view in degrees.
        public static float FieldOfView { get { Load(); return _fov; } set { _fov = Mathf.Clamp(value, MinFov, MaxFov); } }
        public static float MasterVolume { get { Load(); return _volume; } set { _volume = Mathf.Clamp01(value); ApplyAudio(); } }
        public static float MusicVolume { get { Load(); return _music; } set { _music = Mathf.Clamp01(value); ApplyAudio(); } }
        public static float SfxVolume { get { Load(); return _sfx; } set { _sfx = Mathf.Clamp01(value); ApplyAudio(); } }
        /// Set by the AudioManager: it turns the volumes into mixer levels. Without it master goes to the listener.
        public static Action AudioHook;

        /// Push the volume settings to the audio system now (sliders call this live).
        public static void ApplyAudio()
        {
            if (!_loaded) return;
            if (AudioHook != null) AudioHook();
            else AudioListener.volume = _volume;
        }
        /// Extra scale for every menu and the HUD, on top of the resolution scale.
        public static float UiScale { get { Load(); return _uiScale; } set { _uiScale = Mathf.Clamp(value, MinUiScale, MaxUiScale); } }
        public static bool VSync { get { Load(); return _vsync; } set => _vsync = value; }
        /// Floating damage numbers above what you hit (on by default).
        public static bool DamageNumbers { get { Load(); return _damageNumbers; } set => _damageNumbers = value; }
        public static bool Fullscreen { get { Load(); return _fullscreen; } set => _fullscreen = value; }
        public static int Quality { get { Load(); return _quality; } set => _quality = Mathf.Clamp(value, 0, Mathf.Max(0, QualitySettings.names.Length - 1)); }

        static void Load()
        {
            if (_loaded) return;
            _loaded = true;
            _sensitivity = Mathf.Clamp(PlayerPrefs.GetFloat("bl.sens", 1f), MinSensitivity, MaxSensitivity);
            _fov = Mathf.Clamp(PlayerPrefs.GetFloat("bl.fov", DefaultFov), MinFov, MaxFov);
            _volume = Mathf.Clamp01(PlayerPrefs.GetFloat("bl.volume", 0.8f));
            _music = Mathf.Clamp01(PlayerPrefs.GetFloat("bl.music", 0.6f));
            _sfx = Mathf.Clamp01(PlayerPrefs.GetFloat("bl.sfx", 1f));
            _uiScale = Mathf.Clamp(PlayerPrefs.GetFloat("bl.uiscale", 1f), MinUiScale, MaxUiScale);
            _vsync = PlayerPrefs.GetInt("bl.vsync", 1) == 1;
            _damageNumbers = PlayerPrefs.GetInt("bl.dmgnumbers", 1) == 1;
            _fullscreen = PlayerPrefs.GetInt("bl.fullscreen", Screen.fullScreen ? 1 : 0) == 1;
            _quality = PlayerPrefs.GetInt("bl.quality", QualitySettings.GetQualityLevel());
            ApplyAudio();
        }

        /// Saves and applies everything. Display mode is left alone in the Editor.
        public static void Save()
        {
            Load();
            PlayerPrefs.SetFloat("bl.sens", _sensitivity);
            PlayerPrefs.SetFloat("bl.fov", _fov);
            PlayerPrefs.SetFloat("bl.volume", _volume);
            PlayerPrefs.SetFloat("bl.music", _music);
            PlayerPrefs.SetFloat("bl.sfx", _sfx);
            PlayerPrefs.SetFloat("bl.uiscale", _uiScale);
            PlayerPrefs.SetInt("bl.vsync", _vsync ? 1 : 0);
            PlayerPrefs.SetInt("bl.dmgnumbers", _damageNumbers ? 1 : 0);
            PlayerPrefs.SetInt("bl.fullscreen", _fullscreen ? 1 : 0);
            PlayerPrefs.SetInt("bl.quality", _quality);
            PlayerPrefs.Save();
            Apply();
        }

        public static void Apply()
        {
            Load();
            ApplyAudio();
            QualitySettings.vSyncCount = _vsync ? 1 : 0;
            if (_quality >= 0 && _quality < QualitySettings.names.Length && _quality != QualitySettings.GetQualityLevel())
                QualitySettings.SetQualityLevel(_quality, true);
            if (!Application.isEditor)
                Screen.fullScreenMode = _fullscreen ? FullScreenMode.FullScreenWindow : FullScreenMode.Windowed;
            Changed?.Invoke();
        }

        public static void ResetToDefaults()
        {
            Load();
            _sensitivity = 1f; _fov = DefaultFov; _volume = 0.8f; _music = 0.6f; _sfx = 1f; _uiScale = 1f; _vsync = true; _damageNumbers = true;
            // gp-8: graphics suited to this PC, and the display mode stays as it is now (a reset is not a
            // reason to switch the window to fullscreen).
            _quality = RecommendedQuality(QualitySettings.names, SystemInfo.graphicsMemorySize);
            _fullscreen = Application.isEditor ? _fullscreen : Screen.fullScreen;
            ApplyAudio();
        }

        /// Quality level for a GPU with this much memory (MB): High Fidelity from 6 GB, Balanced from 3 GB,
        /// else Performant. Looked up by name; falls back to the middle level.
        public static int RecommendedQuality(string[] names, int graphicsMemoryMb)
        {
            if (names == null || names.Length == 0) return 0;
            string want = graphicsMemoryMb >= 6000 ? "High Fidelity" : graphicsMemoryMb >= 3000 ? "Balanced" : "Performant";
            int i = System.Array.IndexOf(names, want);
            return i >= 0 ? i : names.Length / 2;
        }

        /// Pixel scale for UI designed at 1080p: follows the screen height, never below 0.8 so text
        /// stays readable at 720p, times the player's UI scale.
        public static float UiPixelScale(int screenHeight, float userScale) =>
            Mathf.Max(0.8f, screenHeight / 1080f) * Mathf.Clamp(userScale, MinUiScale, MaxUiScale);
    }
}
