using System.Collections.Generic;
using BattleLife.Core;
using UnityEngine;
using UnityEngine.Audio;

namespace BattleLife.Audio
{
    /// <summary>Plays every game sound from the <see cref="SoundBank"/>: a fixed pool of AudioSources (no
    /// allocation per sound) gated by a <see cref="VoicePool"/>, random variation with pitch/volume jitter,
    /// 3D rolloff per family, and the mixer buses (Master, Music, SFX, UI, Ambience) driven by the
    /// SETTINGS volumes. Created automatically on the first scene and kept across scenes.</summary>
    [DefaultExecutionOrder(-500)]
    public class AudioManager : MonoBehaviour
    {
        public const int PoolSize = 40;
        public static AudioManager Instance { get; private set; }

        public static readonly string[] BusParams = { "SfxVol", "MusicVol", "UIVol", "AmbienceVol" };
        public const string MasterParam = "MasterVol";

        SoundBank _bank;
        readonly Dictionary<string, SoundBank.Entry> _map = new();
        AudioSource[] _sources;
        Transform[] _follow;
        Vector3[] _followOffset;
        VoicePool _pool;
        readonly VariationPicker _pick = new(1234);
        readonly AudioMixerGroup[] _groups = new AudioMixerGroup[4];
        readonly Dictionary<(float, float), AnimationCurve> _curves = new();
        readonly List<LoopVoice> _loops = new();
        float[] _busScale = { 1, 1, 1, 1 };

        /// For the debug overlay / tests.
        public int ActiveVoices => _pool?.ActiveCount(Time.unscaledTime) ?? 0;
        public bool HasBank => _bank;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot() => Ensure();

        public static AudioManager Ensure()
        {
            if (Instance) return Instance;
            var go = new GameObject("AudioManager");
            DontDestroyOnLoad(go);
            Instance = go.AddComponent<AudioManager>();
            go.AddComponent<MusicDirector>();
            return Instance;
        }

        void Awake()
        {
            if (Instance && Instance != this) { Destroy(gameObject); return; }
            Instance = this;
            _bank = SoundBank.Load();
            if (_bank)
            {
                foreach (var e in _bank.entries) if (e.clips.Length > 0) _map[e.key] = e;
                if (_bank.mixer)
                {
                    string[] names = { "SFX", "Music", "UI", "Ambience" };
                    for (int i = 0; i < 4; i++)
                    {
                        var found = _bank.mixer.FindMatchingGroups(names[i]);
                        _groups[i] = found.Length > 0 ? found[0] : null;
                    }
                }
            }
            else Debug.LogWarning("[Audio] Resources/Audio/SoundBank missing: run Battle Life/Audio/Build Sound Bank");

            _pool = new VoicePool(PoolSize);
            _sources = new AudioSource[PoolSize];
            _follow = new Transform[PoolSize];
            _followOffset = new Vector3[PoolSize];
            for (int i = 0; i < PoolSize; i++)
            {
                var child = new GameObject("Voice" + i);
                child.transform.SetParent(transform, false);
                _sources[i] = NewSource(child);
            }
            GameSettings.AudioHook = ApplyVolumes;
            ApplyVolumes();
        }

        // AudioMixer.SetFloat is ignored until the mixer is running: Awake is too early, so apply again here
        // and once more a moment later (first frame of a freshly loaded mixer).
        System.Collections.IEnumerator Start()
        {
            ApplyVolumes();
            yield return null;
            ApplyVolumes();
        }

        void OnDestroy()
        {
            if (Instance == this) { Instance = null; GameSettings.AudioHook = null; }
        }

        AudioSource NewSource(GameObject go)
        {
            var s = go.AddComponent<AudioSource>();
            s.playOnAwake = false;
            s.dopplerLevel = 0f;
            s.spread = 0f;
            s.reverbZoneMix = 1f;
            return s;
        }

        /// SETTINGS -> mixer (dB) or, without a mixer, a per-bus scale on the sources.
        public void ApplyVolumes()
        {
            float master = GameSettings.MasterVolume, music = GameSettings.MusicVolume, sfx = GameSettings.SfxVolume;
            var mixer = _bank ? _bank.mixer : null;
            AudioListener.volume = 1f;
            float[] levels = { sfx, music, sfx, sfx };   // UI and ambience follow EFFECTS (QA: ambience ignored the sliders)
            if (mixer)
            {
                mixer.SetFloat(MasterParam, ToDecibels(master));
                for (int i = 0; i < 4; i++) mixer.SetFloat(BusParams[i], Mathf.Max(-80f, ToDecibels(levels[i]) + BusHeadroomDb[i]));
                _busScale = new float[] { 1, 1, 1, 1 };
            }
            else
            {
                for (int i = 0; i < 4; i++) _busScale[i] = levels[i] * master * Mathf.Pow(10f, BusHeadroomDb[i] / 20f);
            }
            foreach (var l in _loops) l.Refresh();
        }

        /// Fixed trim per bus (SFX, Music, UI, Ambience) so a firefight with a horde stays under full scale.
        public static readonly float[] BusHeadroomDb = { -5f, 0f, -2f, 0f };

        /// 0..1 slider -> mixer attenuation (-80 dB = off).
        public static float ToDecibels(float linear) => linear <= 0.0001f ? -80f : Mathf.Max(-80f, 20f * Mathf.Log10(linear));

        public bool Has(string key) => key != null && _map.ContainsKey(key);

        /// One-shot at a world position. follow: keep it on a moving thing. twoD: not spatial (your own gun, UI).
        public AudioSource Play(string key, Vector3 position, float volume = 1f, float pitch = 1f, Transform follow = null, bool twoD = false)
        {
            if (key == null || !_map.TryGetValue(key, out var e)) return null;
            var spec = e.spec;
            var clip = e.clips[_pick.Next(key, e.clips.Length)];
            float p = pitch * (1f + spec.pitchJitter * _pick.Signed());
            float len = clip.length / Mathf.Max(0.05f, Mathf.Abs(p));
            bool spatial = spec.spatial && !twoD;
            if (spatial && !Audible(position, spec.maxDistance)) return null;   // out of earshot: no voice used
            int i = _pool.Acquire(spec.group, spec.priority, Time.unscaledTime, len + 0.05f);
            if (i < 0) return null;
            var s = _sources[i];
            s.Stop();
            Configure(s, spec, spatial);
            s.clip = clip;
            s.pitch = p;
            s.volume = Mathf.Clamp01(spec.volume * volume * (1f + spec.volumeJitter * _pick.Signed()) * _busScale[(int)spec.bus]);
            s.loop = false;
            _follow[i] = follow;
            _followOffset[i] = follow ? position - follow.position : Vector3.zero;
            s.transform.position = position;
            s.Play();
            return s;
        }

        public AudioSource Play2D(string key, float volume = 1f, float pitch = 1f) => Play(key, Vector3.zero, volume, pitch, null, true);

        bool Audible(Vector3 pos, float maxDistance)
        {
            var l = Listener();
            return !l || (l.position - pos).sqrMagnitude < maxDistance * maxDistance;
        }

        Transform _listener; float _nextListenerCheck;
        public Transform Listener()
        {
            if ((!_listener || !_listener.gameObject.activeInHierarchy) && Time.unscaledTime >= _nextListenerCheck)
            {
                _nextListenerCheck = Time.unscaledTime + 0.5f;
                var al = FindAnyObjectByType<AudioListener>();
                _listener = al ? al.transform : null;
            }
            return _listener;
        }

        void Configure(AudioSource s, SoundSpec spec, bool spatial)
        {
            s.outputAudioMixerGroup = _groups[(int)spec.bus];
            s.spatialBlend = spatial ? 1f : 0f;
            s.priority = 128 - spec.priority * 10;
            if (spatial)
            {
                s.rolloffMode = AudioRolloffMode.Custom;
                s.minDistance = spec.minDistance;
                s.maxDistance = spec.maxDistance;
                s.SetCustomCurve(AudioSourceCurveType.CustomRolloff, Curve(spec.minDistance, spec.maxDistance));
            }
        }

        /// Inverse-distance from min, eased to exactly silent at max (Unity's log rolloff never reaches 0).
        AnimationCurve Curve(float min, float max)
        {
            if (_curves.TryGetValue((min, max), out var c)) return c;
            c = new AnimationCurve(RolloffKeys(min, max));
            _curves[(min, max)] = c;
            return c;
        }

        public static Keyframe[] RolloffKeys(float min, float max, int samples = 12)
        {
            var keys = new Keyframe[samples + 1];
            for (int k = 0; k <= samples; k++)
            {
                float x = k / (float)samples;
                keys[k] = new Keyframe(x, RolloffGain(x * max, min, max));
            }
            return keys;
        }

        public static float RolloffGain(float d, float min, float max)
        {
            if (d <= min) return 1f;
            float inv = min / d;
            float edge = 1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(max * 0.6f, max, d));
            return Mathf.Clamp01(Mathf.Pow(inv, 0.85f) * edge);
        }

        // ------------------------------------------------------------ loops

        /// A looping sound (slide scrape, heartbeat, ambience, music): fades in/out, can follow a transform.
        public sealed class LoopVoice
        {
            internal AudioSource source;
            internal SoundSpec spec;
            internal Transform follow;
            internal float target, current, fadeSpeed = 4f;
            internal bool stopping;
            internal AudioManager owner;
            public float Volume { get => target; set => target = Mathf.Max(0f, value); }
            public bool Alive => source;
            public AudioSource Source => source;
            public void Stop(float fadeSeconds = 0.15f) { stopping = true; target = 0f; fadeSpeed = 1f / Mathf.Max(0.01f, fadeSeconds); }
            internal void Refresh() { if (source) source.volume = Mathf.Clamp01(current * spec.volume * owner._busScale[(int)spec.bus]); }
        }

        public LoopVoice StartLoop(string key, Transform follow = null, float volume = 1f, bool twoD = false, float fadeIn = 0.15f, double dspStart = 0)
        {
            if (key == null || !_map.TryGetValue(key, out var e)) return null;
            var go = new GameObject("Loop_" + key);
            go.transform.SetParent(transform, false);
            var s = NewSource(go);
            Configure(s, e.spec, e.spec.spatial && !twoD);
            s.clip = e.clips[0];
            s.loop = true;
            if (follow) go.transform.position = follow.position;
            var lv = new LoopVoice { source = s, spec = e.spec, follow = follow, target = volume, owner = this, fadeSpeed = 1f / Mathf.Max(0.01f, fadeIn) };
            lv.Refresh();
            if (dspStart > 0) s.PlayScheduled(dspStart);
            else { s.time = Random.Range(0f, s.clip.length * 0.9f) * (e.spec.bus == AudioBus.Music ? 0f : 1f); s.Play(); }
            _loops.Add(lv);
            return lv;
        }

        bool _imguiClicked;
        float _nextListenerGuard;
        AudioListener _fallback;

        /// gp-2: exactly one enabled AudioListener at all times (the lobby had none, so it was silent).
        /// Prefers the main camera's; with no camera listener a fallback on this object takes over.
        void GuardListener()
        {
            var all = FindObjectsByType<AudioListener>(FindObjectsInactive.Exclude);
            var cam = Camera.main;
            if (cam && !cam.GetComponent<AudioListener>() && !System.Array.Exists(all, l => l != _fallback && l.enabled))
            {
                cam.gameObject.AddComponent<AudioListener>();   // a camera without one (the lobby): give it one
                all = FindObjectsByType<AudioListener>(FindObjectsInactive.Exclude);
            }
            int keep = ListenerToKeep(all, cam ? cam.GetComponent<AudioListener>() : null, _fallback);
            if (keep < 0)
            {
                if (!_fallback) _fallback = gameObject.AddComponent<AudioListener>();
                _fallback.enabled = true;
                return;
            }
            for (int i = 0; i < all.Length; i++) if (all[i].enabled != (i == keep)) all[i].enabled = i == keep;
            if (_fallback && _fallback != all[keep]) _fallback.enabled = false;
        }

        /// Which listener stays on: the main camera's, else the first enabled non-fallback one, else the
        /// fallback; -1 when there is none at all.
        public static int ListenerToKeep(AudioListener[] all, AudioListener mainCam, AudioListener fallback)
        {
            int idx = System.Array.IndexOf(all, mainCam);
            if (mainCam && idx >= 0) return idx;
            for (int i = 0; i < all.Length; i++) if (all[i] != fallback && all[i].enabled) return i;
            for (int i = 0; i < all.Length; i++) if (all[i] != fallback) return i;
            return System.Array.IndexOf(all, fallback) is var f && fallback && f >= 0 ? f : -1;
        }

        void Update()
        {
            if (Time.unscaledTime >= _nextListenerGuard) { _nextListenerGuard = Time.unscaledTime + 0.25f; GuardListener(); }
            // IMGUI menus (HUD panels, shop, lobby): a pressed button holds GUIUtility.hotControl.
            var mouse = UnityEngine.InputSystem.Mouse.current;
            bool down = mouse != null && mouse.leftButton.isPressed;
            if (down && !_imguiClicked && GUIUtility.hotControl != 0) { _imguiClicked = true; Play2D("ui_click", 0.8f); }
            if (!down) _imguiClicked = false;
        }

        void LateUpdate()
        {
            float dt = Time.unscaledDeltaTime;
            for (int i = 0; i < PoolSize; i++)
            {
                var f = _follow[i];
                if (!f) continue;
                if (!_sources[i].isPlaying) { _follow[i] = null; continue; }
                _sources[i].transform.position = f.position + _followOffset[i];
            }
            for (int i = _loops.Count - 1; i >= 0; i--)
            {
                var l = _loops[i];
                if (!l.source) { _loops.RemoveAt(i); continue; }
                if (l.follow) l.source.transform.position = l.follow.position;
                else if (!l.stopping && l.follow is not null) l.Stop();   // the thing it followed was destroyed
                l.current = Mathf.MoveTowards(l.current, l.target, dt * l.fadeSpeed);
                l.Refresh();
                if (l.stopping && l.current <= 0.0001f)
                {
                    Destroy(l.source.gameObject);
                    _loops.RemoveAt(i);
                }
            }
        }
    }

    /// <summary>Short static entry points: Sfx.At("imp_metal", hit.point). Safe when no AudioManager exists.</summary>
    public static class Sfx
    {
        public static AudioSource At(string key, Vector3 pos, float volume = 1f, float pitch = 1f) =>
            AudioManager.Instance ? AudioManager.Instance.Play(key, pos, volume, pitch) : null;

        public static AudioSource On(string key, Transform t, float volume = 1f, float pitch = 1f) =>
            AudioManager.Instance && t ? AudioManager.Instance.Play(key, t.position, volume, pitch, t) : null;

        public static AudioSource UI(string key, float volume = 1f) =>
            AudioManager.Instance ? AudioManager.Instance.Play2D(key, volume) : null;

        public static AudioManager.LoopVoice Loop(string key, Transform follow = null, float volume = 1f, bool twoD = false) =>
            AudioManager.Instance ? AudioManager.Instance.StartLoop(key, follow, volume, twoD) : null;
    }
}
