using BattleLife.Audio;
using BattleLife.Fx;
using UnityEngine;

namespace BattleLife.Zombies
{
    /// <summary>qa #5: the giant's entrance is felt from wherever the player is looking: a deep roar from his
    /// direction when he grabs the wall, a thud and a camera shake when he lands. Runs on every peer from the clip
    /// the body plays (so clients and late joiners get it too). Never moves or turns the player's camera.</summary>
    public class BossEntranceFx : MonoBehaviour
    {
        BossBody _body;
        bool _roared, _landed;
        public const float RoarAt = 0.35f;
        /// The sound is placed this far from the listener at most, in his direction, so it is heard across the arena.
        public const float SoundDistance = 18f;

        void Awake() => _body = GetComponent<BossBody>();

        void Update()
        {
            if (!_body || _body.Profile == null) return;
            var clip = _body.Current;
            if (clip == null || clip.name != _body.Profile.entranceClip) { _roared = _landed = false; return; }
            float t = _body.ClipTime;
            if (!_roared && t >= RoarAt && t < RoarAt + 1f) { _roared = true; Roar(); }
            if (!_landed && t >= _body.Profile.entranceLand && t < _body.Profile.entranceLand + 1f) { _landed = true; Land(); }
        }

        void Roar()
        {
            var at = SoundPoint(transform.position + Vector3.up * 8f);
            Sfx.At("zmb_tank_idle", at, 1f, 0.55f);
            Shake(0.18f);
        }

        void Land()
        {
            var at = SoundPoint(transform.position);
            Sfx.At("imp_concrete", at, 1f, 0.45f);
            Sfx.At("zmb_tank_death", at, 0.9f, 0.6f);
            float d = Listener() is { } l ? Vector3.Distance(l, transform.position) : 20f;
            Shake(ShakeFor(d));
        }

        /// Camera shake for the landing, stronger close by.
        public static float ShakeFor(float distance) => Mathf.Lerp(0.75f, 0.3f, Mathf.InverseLerp(5f, 40f, distance));

        /// In his direction from the listener, at most SoundDistance away (the voices fade out past ~30 m).
        public static Vector3 SoundPointFrom(Vector3 listener, Vector3 source)
        {
            var d = source - listener;
            return d.magnitude <= SoundDistance ? source : listener + d.normalized * SoundDistance;
        }

        Vector3 SoundPoint(Vector3 source) => Listener() is { } l ? SoundPointFrom(l, source) : source;

        static Vector3? Listener()
        {
            var cam = Camera.main;
            return cam ? cam.transform.position : null;
        }

        static void Shake(float amount)
        {
            foreach (var cf in FindObjectsByType<CameraFeedback>())
                if (cf.isActiveAndEnabled) cf.AddShake(amount);
        }
    }
}
