using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Audio;

namespace BattleLife.Audio
{
    public enum AudioBus { Sfx, Music, UI, Ambience }

    /// <summary>Every game sound: key -> variations + how it plays. Built from the synthesised WAVs in
    /// Assets/_BattleLife/Audio by "Battle Life/Audio/Build Sound Bank" (tools/audio/synth.py makes the WAVs).
    /// Loaded from Resources/Audio/SoundBank.</summary>
    public class SoundBank : ScriptableObject
    {
        [Serializable]
        public class Entry
        {
            public string key;
            public AudioClip[] clips = Array.Empty<AudioClip>();
            public SoundSpec spec;
        }

        public AudioMixer mixer;
        public List<Entry> entries = new();

        static SoundBank _loaded;
        public static SoundBank Load() => _loaded ? _loaded : _loaded = Resources.Load<SoundBank>("Audio/SoundBank");

        public Entry Find(string key) => entries.Find(e => e.key == key);
    }

    /// <summary>How one sound family plays: bus, 3D rolloff, level, jitter and its voice group (for caps).</summary>
    [Serializable]
    public struct SoundSpec
    {
        public AudioBus bus;
        public bool spatial;
        public bool loop;
        public float volume;
        public float minDistance, maxDistance;
        public float pitchJitter, volumeJitter;
        public string group;      // voice limiter group
        public int priority;      // higher steals lower

        /// Defaults from the key's prefix. Pure (tests check the families are routed and limited sensibly).
        public static SoundSpec For(string key)
        {
            var s = new SoundSpec { bus = AudioBus.Sfx, spatial = true, volume = 0.8f, minDistance = 1.5f, maxDistance = 30f,
                                    pitchJitter = 0.05f, volumeJitter = 0.1f, group = "misc", priority = 1 };
            if (key == null) return s;
            s.loop = key.EndsWith("_loop");
            if (key.StartsWith("mus_")) { s.bus = AudioBus.Music; s.spatial = false; s.volume = 0.5f; s.pitchJitter = s.volumeJitter = 0; s.group = "music"; s.priority = 9; }
            else if (key.StartsWith("amb_"))
            {
                s.bus = AudioBus.Ambience; s.group = "ambience"; s.priority = 8; s.pitchJitter = 0; s.volumeJitter = 0;
                s.spatial = key.StartsWith("amb_lamp"); s.volume = s.spatial ? 0.35f : 0.4f; s.minDistance = 1f; s.maxDistance = 9f;
            }
            else if (key.StartsWith("ui_")) { s.bus = AudioBus.UI; s.spatial = false; s.volume = 0.7f; s.pitchJitter = 0.02f; s.volumeJitter = 0.04f; s.group = "ui"; s.priority = 6; }
            else if (key.StartsWith("wpn_") && key.EndsWith("_fire")) { s.volume = 1f; s.minDistance = 4f; s.maxDistance = 90f; s.pitchJitter = 0.04f; s.group = "gunfire"; s.priority = 5; }
            else if (key.StartsWith("wpn_") && key.EndsWith("_tail")) { s.volume = 0.55f; s.minDistance = 22f; s.maxDistance = 320f; s.pitchJitter = 0.06f; s.group = "guntail"; s.priority = 3; }
            else if (key.StartsWith("wpn_")) { s.volume = 0.7f; s.minDistance = 1f; s.maxDistance = 14f; s.pitchJitter = 0.03f; s.group = "foley"; s.priority = 4; }
            else if (key.StartsWith("imp_")) { s.volume = 0.55f; s.minDistance = 1.5f; s.maxDistance = 35f; s.pitchJitter = 0.1f; s.group = "impact"; s.priority = 2; }
            else if (key.StartsWith("hit_")) { s.volume = 0.85f; s.minDistance = 2f; s.maxDistance = 30f; s.pitchJitter = 0.08f; s.group = "impact"; s.priority = 3; }
            else if (key.StartsWith("step_")) { s.volume = 0.45f; s.minDistance = 1f; s.maxDistance = 22f; s.pitchJitter = 0.08f; s.volumeJitter = 0.15f; s.group = "steps"; s.priority = 1; }
            else if (key.StartsWith("ply_"))
            {
                s.volume = 0.8f; s.minDistance = 1.5f; s.maxDistance = 30f; s.group = "player"; s.priority = 4;
                if (key.StartsWith("ply_heartbeat")) { s.spatial = false; s.volume = 0.7f; s.pitchJitter = 0; }
                if (key.StartsWith("ply_tp")) { s.maxDistance = 45f; s.pitchJitter = 0.04f; }
            }
            else if (key.StartsWith("zmb_"))
            {
                bool voice = key.EndsWith("_idle") || key.EndsWith("_pain") || key.EndsWith("_death");
                s.group = voice ? "zombievoice" : key.Contains("step") ? "steps" : "zombie";
                s.volume = voice ? 0.75f : 0.6f; s.minDistance = 2f; s.maxDistance = 32f; s.pitchJitter = 0.1f; s.priority = voice ? 2 : 2;
                if (key.Contains("tank")) { s.minDistance = 4f; s.maxDistance = 45f; s.volume = 0.9f; }
                if (key.EndsWith("_death")) s.priority = 4;
            }
            return s;
        }
    }
}
