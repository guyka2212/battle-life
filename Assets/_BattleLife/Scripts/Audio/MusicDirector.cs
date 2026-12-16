using System.Collections.Generic;
using BattleLife.BattleRoyale;
using BattleLife.Zombies;
using UnityEngine;

namespace BattleLife.Audio
{
    /// <summary>Music, ambience and match stingers. Menu/lobby: the quiet synth loop. In a match the same loop
    /// runs low as a bed, and the combat layer (same tempo, key and length, started on the same DSP tick so
    /// they stay locked) fades in with the number of zombies near you. Ambience: wind and distant rumble beds,
    /// and a mains hum on the nearest street lights. Wave start / clear and zone warnings come from polling the
    /// mode state, so no game code has to call in.</summary>
    public class MusicDirector : MonoBehaviour
    {
        AudioManager.LoopVoice _bed, _combat, _wind, _rumble;
        readonly List<(Transform lamp, AudioManager.LoopVoice voice)> _hums = new();
        bool _inMatch;
        float _combatLevel, _nextScan, _nextLampScan, _lastAction = -99f;
        int _lastStage = -1, _lastPhase = -1;
        bool _waveClearPlayed = true;
        Transform _player;

        public float CombatLevel => _combatLevel;
        public static MusicDirector Instance { get; private set; }

        void Awake() => Instance = this;

        void Start() => Weapons.WeaponFire.Discharged += OnShot;
        void OnDestroy() => Weapons.WeaponFire.Discharged -= OnShot;
        void OnShot(GameObject shooter, Weapons.WeaponStats w, Vector3 a, Vector3 d) { if (shooter && shooter.transform == _player) _lastAction = Time.time; }

        void Update()
        {
            var am = AudioManager.Instance;
            if (!am || !am.HasBank) return;
            if (Time.unscaledTime >= _nextScan)
            {
                _nextScan = Time.unscaledTime + 1f;
                bool match = ZombiesMode.Instance || BattleMode.Instance || FindFirstObjectByType<UI.GameHud>();
                if (match != _inMatch || _bed == null || !_bed.Alive) SwitchScene(am, match);
                var p = GameObject.FindGameObjectWithTag("Player");
                _player = p && p.GetComponent<Weapons.WeaponHolder>() ? p.transform : FindLocalPlayer();
            }
            if (!_inMatch) return;

            // ---- combat layer ----
            int near = _player ? CountNearZombies(_player.position, 25f) : 0;
            bool fighting = Time.time - _lastAction < 6f;
            float target = MusicMath.CombatTarget(near, fighting);
            _combatLevel = MusicMath.Approach(_combatLevel, target, Time.unscaledDeltaTime, target > _combatLevel ? 0.6f : 0.12f);
            if (_combat != null) _combat.Volume = _combatLevel;
            if (_bed != null) _bed.Volume = Mathf.Lerp(0.45f, 0.3f, _combatLevel);

            Stingers();
            if (Time.unscaledTime >= _nextLampScan) { _nextLampScan = Time.unscaledTime + 0.75f; UpdateLampHums(am); }
        }

        static Transform FindLocalPlayer()
        {
            var nl = Network.NetPlayer.Local;
            if (nl) return nl.transform;
            var h = FindFirstObjectByType<Weapons.WeaponHolder>();
            return h ? h.transform : null;
        }

        void SwitchScene(AudioManager am, bool match)
        {
            _inMatch = match;
            _bed?.Stop(1.5f); _combat?.Stop(1.5f); _wind?.Stop(1f); _rumble?.Stop(1f);
            foreach (var h in _hums) h.voice?.Stop(0.3f);
            _hums.Clear();
            _combat = _wind = _rumble = null;
            double start = AudioSettings.dspTime + 0.15;
            _bed = am.StartLoop("mus_menu_loop", null, match ? 0.45f : 0.8f, true, 2.5f, start);
            if (match)
            {
                _combat = am.StartLoop("mus_combat_loop", null, 0f, true, 0.5f, start);   // locked to the bed
                _wind = am.StartLoop("amb_wind_loop", null, 0.8f, true, 2f);
                _rumble = am.StartLoop("amb_rumble_loop", null, 0.6f, true, 2f);
            }
            _combatLevel = 0f;
            _lastStage = -1; _lastPhase = -1; _waveClearPlayed = true;
        }

        public static int CountNearZombies(Vector3 p, float radius)
        {
            int n = 0;
            float r2 = radius * radius;
            foreach (var z in ZombieAudio.All)
                if (z && !z.Dead && (z.transform.position - p).sqrMagnitude < r2) n++;
            return n;
        }

        void Stingers()
        {
            var zm = ZombiesMode.Instance;
            if (zm)
            {
                if (_lastStage >= 0 && zm.Stage > _lastStage) { Sfx.UI("ui_wave_start"); _waveClearPlayed = false; }
                if (!_waveClearPlayed && zm.Stage > 0 && zm.NextStageIn > 0.5f) { Sfx.UI("ui_wave_clear"); _waveClearPlayed = true; }
                _lastStage = zm.Stage;
            }
            var bm = BattleMode.Instance;
            if (bm)
            {
                if (_lastPhase >= 0 && bm.Phase != _lastPhase) Sfx.UI("ui_zone_warning");
                _lastPhase = bm.Phase;
            }
        }

        // ---- street light hum: the 3 nearest lit lamps within 12 m get a looping 3D hum ----
        static readonly List<Transform> Lamps = new();
        static float _lampsScannedAt = -99f;

        void UpdateLampHums(AudioManager am)
        {
            if (!_player) return;
            if (Time.unscaledTime - _lampsScannedAt > 10f)
            {
                _lampsScannedAt = Time.unscaledTime;
                Lamps.Clear();
                foreach (var l in FindObjectsByType<Light>())
                {
                    var t = l.transform;
                    for (int up = 0; up < 3 && t; up++, t = t.parent)
                        if (t.name.Contains("StreetLight") && !t.name.Contains("Broken")) { Lamps.Add(l.transform); break; }
                }
            }
            var pos = _player.position;
            Lamps.Sort((a, b) => (a ? (a.position - pos).sqrMagnitude : 1e9f).CompareTo(b ? (b.position - pos).sqrMagnitude : 1e9f));
            var want = new List<Transform>();
            foreach (var l in Lamps) if (l && (l.position - pos).sqrMagnitude < 144f && want.Count < 3) want.Add(l);
            for (int i = _hums.Count - 1; i >= 0; i--)
                if (!want.Contains(_hums[i].lamp)) { _hums[i].voice?.Stop(0.5f); _hums.RemoveAt(i); }
            foreach (var l in want)
                if (!_hums.Exists(h => h.lamp == l)) _hums.Add((l, am.StartLoop("amb_lamp_hum_loop", l, 1f, false, 0.5f)));
        }
    }

    /// <summary>Music rules (EditMode tested).</summary>
    public static class MusicMath
    {
        /// Combat layer level: nothing with 0-1 zombies near, full at 7+, at least 0.45 while you're shooting.
        public static float CombatTarget(int nearZombies, bool fighting)
        {
            float z = Mathf.Clamp01((nearZombies - 1) / 6f);
            return Mathf.Max(z, fighting ? 0.45f : 0f);
        }

        /// Moves toward target at rate per second.
        public static float Approach(float current, float target, float dt, float rate) => Mathf.MoveTowards(current, target, dt * rate);
    }
}
