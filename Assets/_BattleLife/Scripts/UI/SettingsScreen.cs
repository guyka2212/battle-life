using System;
using BattleLife.Core;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace BattleLife.UI
{
    /// <summary>SETTINGS screen (UI Toolkit), opened from the main menu and the pause menu. Changes
    /// apply live; SAVE &amp; BACK or Esc stores them in PlayerPrefs.</summary>
    public class SettingsScreen : MonoBehaviour
    {
        static SettingsScreen _instance;
        public static bool IsOpen => _instance && _instance._open;
        /// Frame the screen closed on, so the Esc that closed it doesn't also close the menu below.
        public static int ClosedFrame { get; private set; } = -1;

        UIDocument _doc;
        VisualElement _root;
        Action _onClosed;
        bool _open;
        Slider _sens, _fov, _volume, _ui, _music, _sfx;
        Label _sensV, _fovV, _volumeV, _uiV, _qualityV, _musicV, _sfxV;
        Toggle _vsync, _full, _dmgNumbers;

        public static void Open(Action onClosed = null)
        {
            if (!_instance)
            {
                var lib = UiKit.Library;
                if (!lib || !lib.settings) { Debug.LogError("[UI] Settings UXML missing from UiLibrary"); return; }
                var doc = UiKit.Spawn("SettingsScreen", lib.settings, UiKit.SettingsOrder);
                _instance = doc.gameObject.AddComponent<SettingsScreen>();
                _instance.Build(doc);
            }
            _instance._onClosed = onClosed;
            _instance.Refresh();
            _instance._open = true;
            UiKit.Show(_instance._root, true);
        }

        public static void Close() { if (_instance) _instance.CloseInternal(); }

        void Build(UIDocument doc)
        {
            _doc = doc;
            var r = doc.rootVisualElement;
            _root = r.Q("settings-root");
            _sens = r.Q<Slider>("sens"); _sensV = r.Q<Label>("sens-value");
            _fov = r.Q<Slider>("fov"); _fovV = r.Q<Label>("fov-value");
            _volume = r.Q<Slider>("volume"); _volumeV = r.Q<Label>("volume-value");
            _ui = r.Q<Slider>("uiscale"); _uiV = r.Q<Label>("uiscale-value");
            _music = r.Q<Slider>("music"); _musicV = r.Q<Label>("music-value");
            _sfx = r.Q<Slider>("sfx"); _sfxV = r.Q<Label>("sfx-value");
            _qualityV = r.Q<Label>("quality-value");
            _vsync = r.Q<Toggle>("vsync"); _full = r.Q<Toggle>("fullscreen");
            _dmgNumbers = r.Q<Toggle>("damage-numbers");

            _sens.RegisterValueChangedCallback(e => { GameSettings.Sensitivity = e.newValue; Labels(); });
            _fov.RegisterValueChangedCallback(e => { GameSettings.FieldOfView = Mathf.Round(e.newValue); Labels(); });
            _volume.RegisterValueChangedCallback(e => { GameSettings.MasterVolume = e.newValue; Labels(); });
            _music?.RegisterValueChangedCallback(e => { GameSettings.MusicVolume = e.newValue; Labels(); });
            _sfx?.RegisterValueChangedCallback(e => { GameSettings.SfxVolume = e.newValue; Labels(); });
            // UI scale applies on release so the slider doesn't move under the cursor while dragging.
            _ui.RegisterValueChangedCallback(e => { _uiV.text = Mathf.RoundToInt(e.newValue * 100) + "%"; });
            _ui.RegisterCallback<PointerCaptureOutEvent>(_ => { GameSettings.UiScale = _ui.value; Labels(); });
            _vsync.RegisterValueChangedCallback(e => GameSettings.VSync = e.newValue);
            _full.RegisterValueChangedCallback(e => GameSettings.Fullscreen = e.newValue);
            _dmgNumbers?.RegisterValueChangedCallback(e => GameSettings.DamageNumbers = e.newValue);
            r.Q<Button>("quality-prev").clicked += () => StepQuality(-1);
            r.Q<Button>("quality-next").clicked += () => StepQuality(1);
            r.Q<Button>("reset").clicked += () => { GameSettings.ResetToDefaults(); GameSettings.Quality = QualitySettings.names.Length - 1; Refresh(); };
            r.Q<Button>("back").clicked += CloseInternal;
        }

        void StepQuality(int d)
        {
            int n = QualitySettings.names.Length;
            if (n == 0) return;
            GameSettings.Quality = (GameSettings.Quality + d + n) % n;
            Labels();
        }

        void Refresh()
        {
            _sens.SetValueWithoutNotify(GameSettings.Sensitivity);
            _fov.SetValueWithoutNotify(GameSettings.FieldOfView);
            _volume.SetValueWithoutNotify(GameSettings.MasterVolume);
            _music?.SetValueWithoutNotify(GameSettings.MusicVolume);
            _sfx?.SetValueWithoutNotify(GameSettings.SfxVolume);
            _ui.SetValueWithoutNotify(GameSettings.UiScale);
            _vsync.SetValueWithoutNotify(GameSettings.VSync);
            _full.SetValueWithoutNotify(GameSettings.Fullscreen);
            _dmgNumbers?.SetValueWithoutNotify(GameSettings.DamageNumbers);
            Labels();
        }

        void Labels()
        {
            _sensV.text = GameSettings.Sensitivity.ToString("0.00");
            _fovV.text = GameSettings.FieldOfView.ToString("0");
            _volumeV.text = Mathf.RoundToInt(GameSettings.MasterVolume * 100) + "%";
            if (_musicV != null) _musicV.text = Mathf.RoundToInt(GameSettings.MusicVolume * 100) + "%";
            if (_sfxV != null) _sfxV.text = Mathf.RoundToInt(GameSettings.SfxVolume * 100) + "%";
            _uiV.text = Mathf.RoundToInt(GameSettings.UiScale * 100) + "%";
            var names = QualitySettings.names;
            int q = GameSettings.Quality;
            _qualityV.text = q >= 0 && q < names.Length ? names[q].ToUpperInvariant() : "DEFAULT";
        }

        void Update()
        {
            if (_open && Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame) CloseInternal();
        }

        void CloseInternal()
        {
            if (!_open) return;
            _open = false;
            ClosedFrame = Time.frameCount;
            GameSettings.Save();
            UiKit.Show(_root, false);
            var cb = _onClosed; _onClosed = null;
            cb?.Invoke();
        }

        void OnDestroy() { if (_instance == this) _instance = null; }
    }
}
