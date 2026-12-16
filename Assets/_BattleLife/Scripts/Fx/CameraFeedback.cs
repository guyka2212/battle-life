using BattleLife.Core;
using BattleLife.Player;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

namespace BattleLife.Fx
{
    /// <summary>Local camera juice on top of <see cref="PlayerCameraRig"/>: a small shake per shot (trauma,
    /// squared, Perlin), a kick when hit or on a hard landing, and a low-health desaturation (HDRP Volume,
    /// colour adjustments). The red damage vignette stays in the HUD.</summary>
    [DefaultExecutionOrder(200)]   // after the rig and the view model placed the camera this frame
    public class CameraFeedback : MonoBehaviour
    {
        public float maxShakeDegrees = 1.1f;
        public float shakeDecay = 3.2f;

        PlayerCameraRig _rig;
        Health _health;
        float _trauma, _kick, _kickYaw, _seed;
        Volume _volume;
        float _desat;

        public float Trauma => _trauma;
        public float Desaturation => _desat;

        void Start()
        {
            _rig = GetComponent<PlayerCameraRig>();
            _health = GetComponent<Health>();
            _seed = Random.value * 100f;
            var go = new GameObject("LowHealthVolume");
            go.transform.SetParent(transform, false);
            _volume = go.AddComponent<Volume>();
            _volume.isGlobal = true;
            _volume.priority = 50f;
            _volume.weight = 0f;
            var profile = ScriptableObject.CreateInstance<VolumeProfile>();
            var ca = profile.Add<ColorAdjustments>(true);
            ca.saturation.Override(-85f);
            ca.contrast.Override(14f);
            ca.colorFilter.Override(new Color(1f, 0.9f, 0.9f));
            _volume.sharedProfile = profile;
        }

        void OnDestroy() { if (_volume && _volume.sharedProfile) Destroy(_volume.sharedProfile); }

        public void AddShake(float amount) => _trauma = Mathf.Clamp01(_trauma + amount);

        /// degrees: positive = the view snaps up (and a little sideways), negative = down (landing).
        public void Kick(float degrees)
        {
            _kick += degrees;
            _kickYaw += Random.Range(-0.5f, 0.5f) * Mathf.Abs(degrees);
        }

        void LateUpdate()
        {
            float dt = Time.deltaTime;
            if (_health)
            {
                float hp = _health.max > 0 ? _health.Current / _health.max : 1f;
                float target = _health.IsDead ? 1f : FxMath.LowHealthWeight(hp);
                _desat = Mathf.MoveTowards(_desat, target, dt * 1.5f);
                if (_volume) _volume.weight = _desat;
            }
            if (!_rig || !_rig.Cam) return;
            _trauma = Mathf.MoveTowards(_trauma, 0f, dt * shakeDecay);
            _kick = Mathf.Lerp(_kick, 0f, 1f - Mathf.Exp(-14f * dt));
            _kickYaw = Mathf.Lerp(_kickYaw, 0f, 1f - Mathf.Exp(-14f * dt));
            float s = _trauma * _trauma * maxShakeDegrees;
            float t = Time.time * 28f;
            float pitch = -_kick + s * (Mathf.PerlinNoise(_seed, t) * 2f - 1f);
            float yaw = _kickYaw + s * (Mathf.PerlinNoise(_seed + 7f, t) * 2f - 1f);
            float roll = s * 0.6f * (Mathf.PerlinNoise(_seed + 13f, t) * 2f - 1f);
            if (Mathf.Abs(pitch) + Mathf.Abs(yaw) + Mathf.Abs(roll) < 1e-4f) return;
            var ct = _rig.Cam.transform;
            ct.rotation *= Quaternion.Euler(pitch, yaw, roll);
        }
    }

    /// <summary>The HUD hit marker's state: set by the local player's hits (CombatFx), drawn by GameHud.</summary>
    public static class HitFeedback
    {
        public static float LastHitTime { get; private set; } = -99f;
        public static float LastKillTime { get; private set; } = -99f;
        public static bool LastHead { get; private set; }
        public const float Show = 0.28f;

        public static void Register(bool head, bool kill)
        {
            LastHitTime = Time.unscaledTime;
            LastHead = head;
            if (kill) LastKillTime = Time.unscaledTime;
        }

        public static bool KillRecent => Time.unscaledTime - LastKillTime < 0.6f;

        /// 0..1 how visible the marker is now (1 just after the hit).
        public static float Alpha(float now) => Mathf.Clamp01(1f - (now - LastHitTime) / Show);
    }
}
