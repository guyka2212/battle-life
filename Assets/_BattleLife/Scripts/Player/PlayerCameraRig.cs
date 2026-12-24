using BattleLife.Core;
using UnityEngine;

namespace BattleLife.Player
{
    public enum ViewMode { FirstPerson, SecondPerson, ThirdPerson }

    /// <summary>Mouse look and F5 view cycling: first person -> second person (camera in front, facing you) -> third person.</summary>
    public class PlayerCameraRig : MonoBehaviour
    {
        /// Near plane of the player camera. 5 cm cut the rifle and sniper stocks and the forearm in md's reloads at
        /// wide FOVs (mt, 2026-12-24): measured in play, the nearest in-view point is 2.8 cm (energy rifle reload,
        /// FOV 100, 21:9) and 3.6 cm (rifle). HDRP's reversed depth keeps distant surfaces, shadows and fog unchanged.
        public const float NearClip = 0.01f;
        public float sensitivity = 0.08f;
        public float eyeHeightRatio = 0.92f;
        public Vector3 thirdPersonOffset = new(0.6f, 0.25f, -3.2f);
        public float secondPersonDistance = 2.8f;
        public Renderer[] hideInFirstPerson;
        /// When set, asked every frame instead of hideInFirstPerson (the body's gun changes with the weapon).
        public System.Func<Renderer[]> hiddenSource;
        /// Told when the body switches between drawn and shadow-only (the local soldier casts its shadow from LOD1 then).
        public System.Action<bool> bodyHiddenChanged;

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
            Cam.nearClipPlane = NearClip;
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
                    // Shoulder pivot first (so the side offset can't poke through a wall), then the boom back from it.
                    var side = Eye.rotation * new Vector3(thirdPersonOffset.x, thirdPersonOffset.y, 0f);
                    float sideLen = side.magnitude;
                    float sideFree = sideLen > 0.01f
                        ? CameraCollision.FreeDistance(Eye.position, side / sideLen, sideLen, CameraCollision.Radius, transform)
                        : 0f;
                    var pivot = Eye.position + (sideLen > 0.01f ? side / sideLen * sideFree : Vector3.zero);
                    var back = Eye.rotation * new Vector3(0f, 0f, thirdPersonOffset.z);
                    float boom = back.magnitude;
                    float free = boom > 0.01f
                        ? CameraCollision.FreeDistance(pivot, back / boom, boom, CameraCollision.Radius, transform)
                        : 0f;
                    _boom = CameraCollision.Smooth(_boom < 0f ? free : _boom, free, Time.deltaTime);
                    var pos = pivot + (boom > 0.01f ? back / boom * _boom : Vector3.zero);
                    ct.SetPositionAndRotation(pos, Eye.rotation);
                    break;
                }
                case ViewMode.SecondPerson:
                {
                    float free = CameraCollision.FreeDistance(Eye.position, Eye.forward, secondPersonDistance, CameraCollision.Radius, transform);
                    _boom = CameraCollision.Smooth(_boom < 0f ? free : _boom, free, Time.deltaTime);
                    var pos = Eye.position + Eye.forward * Mathf.Max(0.05f, _boom);
                    ct.SetPositionAndRotation(pos, Quaternion.LookRotation(Eye.position - pos, Vector3.up));
                    break;
                }
            }
            if (EffectiveMode == ViewMode.FirstPerson) _boom = -1f;

            // Near-body fade: once the boom is pulled in close the body would fill the lens (or the camera sits inside
            // it), so it drops out of view like in first person and only its shadow stays.
            bool hideBody = EffectiveMode == ViewMode.FirstPerson
                || CameraCollision.HideBody(Vector3.Distance(ct.position, Eye.position));
            foreach (var r in hiddenSource != null ? hiddenSource() : hideInFirstPerson ?? System.Array.Empty<Renderer>())
                if (r) r.shadowCastingMode = hideBody
                    ? UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly
                    : UnityEngine.Rendering.ShadowCastingMode.On;
            if (hideBody != BodyHidden || !_hiddenSent) { _hiddenSent = true; bodyHiddenChanged?.Invoke(hideBody); }
            BodyHidden = hideBody;
        }
        bool _hiddenSent;

        /// Current boom length (third / second person), -1 when it should snap to the free length.
        float _boom = -1f;
        /// True while the local body is hidden (first person or the camera pulled in against it).
        public bool BodyHidden { get; private set; }
    }
}
