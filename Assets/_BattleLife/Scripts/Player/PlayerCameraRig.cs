using BattleLife.Core;
using UnityEngine;

namespace BattleLife.Player
{
    public enum ViewMode { FirstPerson, SecondPerson, ThirdPerson }

    /// <summary>Mouse look and F5 view cycling: first person -> second person (camera in front, facing you) -> third person.</summary>
    public class PlayerCameraRig : MonoBehaviour
    {
        public float sensitivity = 0.08f;
        public float eyeHeightRatio = 0.92f;
        public Vector3 thirdPersonOffset = new(0.6f, 0.25f, -3.2f);
        public float secondPersonDistance = 2.8f;
        public Renderer[] hideInFirstPerson;
        /// When set, asked every frame instead of hideInFirstPerson (the body's gun changes with the weapon).
        public System.Func<Renderer[]> hiddenSource;

        public Camera Cam { get; private set; }
        public ViewMode Mode { get; private set; } = ViewMode.FirstPerson;
        public Transform Eye { get; private set; }
        public float Pitch => _pitch;
        /// Aiming down sights in third person borrows the first-person view while the button is held.
        public bool ForceFirstPerson { get; set; }
        public ViewMode EffectiveMode => ForceFirstPerson ? ViewMode.FirstPerson : Mode;
        /// Lower while aiming so the zoomed view isn't twitchy.
        public float SensitivityScale { get; set; } = 1f;

        /// Ray used for shooting and teleport: always from the eyes, in the look direction,
        /// so second-person view (camera facing you) still aims where the character looks.
        public Ray AimRay => new(Eye.position, Eye.forward);

        float _pitch, _yaw;
        float _recoilPitch;
        CharacterController _cc;

        void Awake()
        {
            _cc = GetComponent<CharacterController>();
            Eye = new GameObject("Eye").transform;
            Eye.SetParent(transform, false);

            var camGo = new GameObject("PlayerCamera");
            camGo.tag = "MainCamera";
            Cam = camGo.AddComponent<Camera>();
            Cam.nearClipPlane = 0.05f;
            Cam.fieldOfView = GameSettings.FieldOfView;
            camGo.AddComponent<AudioListener>();
            _yaw = transform.eulerAngles.y;
        }

        void Start() => GameInput.SetCursorLocked(true);

        public void AddRecoil(float degrees) => _recoilPitch += degrees;

        /// Face a direction (spawns, respawns). Setting transform.rotation directly is overwritten by mouse look.
        public void SetYaw(float yawDegrees) { _yaw = yawDegrees; transform.rotation = Quaternion.Euler(0, _yaw, 0); }

        void Update()
        {
            if (!GameInput.UiOpen)
            {
                var d = GameInput.Look.ReadValue<Vector2>() * sensitivity * GameSettings.Sensitivity * SensitivityScale;
                _yaw += d.x;
                _pitch = Mathf.Clamp(_pitch - d.y, -85f, 85f);
                if (GameInput.CameraView.WasPressedThisFrame())
                    Mode = (ViewMode)(((int)Mode + 1) % 3);
            }
            // recoil kicks up then recovers
            float kick = _recoilPitch * Mathf.Min(1f, Time.deltaTime * 18f);
            _pitch = Mathf.Clamp(_pitch - kick, -85f, 85f);
            _recoilPitch -= kick;

            transform.rotation = Quaternion.Euler(0, _yaw, 0);
        }

        void LateUpdate()
        {
            float eyeY = (_cc ? _cc.height : 1.8f) * eyeHeightRatio;
            Eye.localPosition = new Vector3(0, eyeY, 0);
            Eye.localRotation = Quaternion.Euler(_pitch, 0, 0);

            var ct = Cam.transform;
            switch (EffectiveMode)
            {
                case ViewMode.FirstPerson:
                    ct.SetPositionAndRotation(Eye.position, Eye.rotation);
                    break;
                case ViewMode.ThirdPerson:
                {
                    var desired = Eye.position + Eye.rotation * thirdPersonOffset;
                    ct.SetPositionAndRotation(Unclip(Eye.position, desired), Eye.rotation);
                    break;
                }
                case ViewMode.SecondPerson:
                {
                    var desired = Eye.position + Eye.forward * secondPersonDistance;
                    var pos = Unclip(Eye.position, desired);
                    ct.SetPositionAndRotation(pos, Quaternion.LookRotation(Eye.position - pos, Vector3.up));
                    break;
                }
            }
            foreach (var r in hiddenSource != null ? hiddenSource() : hideInFirstPerson ?? System.Array.Empty<Renderer>())
                if (r) r.shadowCastingMode = EffectiveMode == ViewMode.FirstPerson
                    ? UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly
                    : UnityEngine.Rendering.ShadowCastingMode.On;
        }

        static Vector3 Unclip(Vector3 from, Vector3 to)
        {
            var dir = to - from;
            float dist = dir.magnitude;
            if (dist < 0.01f) return to;
            if (Physics.SphereCast(from, 0.2f, dir / dist, out var hit, dist, ~(1 << 2), QueryTriggerInteraction.Ignore))
                return from + dir / dist * Mathf.Max(0.2f, hit.distance);
            return to;
        }
    }
}
