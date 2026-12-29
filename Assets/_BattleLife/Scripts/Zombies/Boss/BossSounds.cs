using BattleLife.Audio;
using BattleLife.Fx;
using UnityEngine;

namespace BattleLife.Zombies
{
    /// <summary>A big zombie's own sounds (BossProfile.sounds): each at its time in the clip the body plays, so the
    /// host, the clients and a late joiner hear the same thing (the clip comes from NetBoss's BossClipState).
    /// A looping clip plays its sounds every round; a clip joined late does not replay what was before.</summary>
    public class BossSounds : MonoBehaviour
    {
        BossBody _body;
        int _clip = -1;
        float _last;
        /// Sounds played (tests and the video probe).
        public int Played { get; private set; }

        void Awake()
        {
            _body = GetComponent<BossBody>();
            _body.ClipStarted += _ => { _clip = _body.CurrentClip; _last = _body.ClipTime - 1e-4f; };
        }

        void Update()
        {
            var c = _body ? _body.Current : null;
            if (c == null || _body.Profile == null) return;
            if (_body.CurrentClip != _clip) { _clip = _body.CurrentClip; _last = _body.ClipTime - 1e-4f; }
            float t = _body.ClipTime;
            float len = c.Length;
            foreach (var s in _body.Profile.sounds)
            {
                if (s.clip != c.name) continue;
                if (Crossed(_last, t, s.time, c.loop ? len : 0f)) Play(s);
            }
            _last = t;
        }

        /// Did the clip time pass `at` between `from` and `to`? A loop of length `loop` (0 = not a loop) counts every round.
        public static bool Crossed(float from, float to, float at, float loop)
        {
            if (to < from) return false;
            if (loop <= 0f) return from < at && to >= at;
            float k = Mathf.Ceil((from - at) / loop);
            return at + k * loop <= to && at + k * loop > from;
        }

        void Play(BossSound s)
        {
            Played++;
            var at = transform.position + Vector3.up * 1.5f;
            var cam = Camera.main;
            var listener = cam ? cam.transform.position : at;
            Sfx.At(s.key, BossEntranceFx.SoundPointFrom(listener, at), s.volume, s.pitch);
            if (s.shake <= 0f || !cam) return;
            float d = Vector3.Distance(listener, transform.position);
            float k = Mathf.Clamp01(1f - (d - 4f) / 20f);
            if (k <= 0f) return;
            foreach (var cf in FindObjectsByType<CameraFeedback>())
                if (cf.isActiveAndEnabled) cf.AddShake(s.shake * k);
        }
    }
}
