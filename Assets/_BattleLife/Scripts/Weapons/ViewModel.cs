using BattleLife.Core;
using BattleLife.Player;
using UnityEngine;

namespace BattleLife.Weapons
{
    /// <summary>The gun you see in first person. Right mouse = aim down sights: the gun's sight
    /// (its Socket_ADS) slides onto the centre of the screen, the view zooms in and a red dot lights up.
    /// In third person, aiming switches to the sight view while the button is held.</summary>
    [RequireComponent(typeof(PlayerCameraRig), typeof(WeaponHolder))]
    public class ViewModel : MonoBehaviour
    {
        public const float HipFov = 78f;
        public Vector3 hipOffset = new(0.15f, -0.16f, 0.30f);
        public float eyeRelief = 0.13f;     // sight window distance in front of the eye when aiming
        public float adsTime = 0.14f;       // seconds to raise the sight
        public float adsSensitivity = 0.6f; // mouse speed while aiming

        /// 0 = hip, 1 = fully aimed.
        public float Ads { get; private set; }
        public bool Aiming => Ads > 0.5f;
        public Vector3 MuzzlePosition => _muzzle ? _muzzle.position : _rig.Cam.transform.position + _rig.Cam.transform.forward * 0.4f;

        PlayerCameraRig _rig;
        WeaponHolder _holder;
        PlayerMotor _motor;
        Transform _gun, _ads, _muzzle, _dot;
        Vector3 _sight;   // gun space: centre of the holo window, the point that lines up with the eye
        string _shownId;
        float _kick, _bob;

        void Awake()
        {
            _rig = GetComponent<PlayerCameraRig>();
            _holder = GetComponent<WeaponHolder>();
            _motor = GetComponent<PlayerMotor>();
        }

        public void Kick() => _kick = 1f;

        void Update()
        {
            bool wants = !GameInput.UiOpen && !DeadCheck.IsDead(gameObject) && GameInput.Aim.IsPressed()
                         && !_holder.IsReloading && _rig.Mode != ViewMode.SecondPerson && (_motor == null || !_motor.IsSliding);
            Ads = Mathf.MoveTowards(Ads, wants ? 1f : 0f, Time.deltaTime / adsTime);
            _rig.ForceFirstPerson = Ads > 0.5f && _rig.Mode == ViewMode.ThirdPerson;
            _rig.SensitivityScale = Mathf.Lerp(1f, adsSensitivity, Ads);
            string id = _holder.Active?.Stats.id;
            _rig.Cam.fieldOfView = Mathf.Lerp(GameSettings.FieldOfView, WeaponViews.AdsFov(id), Mathf.SmoothStep(0, 1, Ads));
        }

        void LateUpdate()
        {
            string id = _holder.Active?.Stats.id;
            if (id != _shownId) Rebuild(id);
            if (!_gun) return;
            bool firstPerson = _rig.EffectiveMode == ViewMode.FirstPerson;
            _gun.gameObject.SetActive(firstPerson);
            if (!firstPerson) return;

            float dt = Time.deltaTime;
            _kick = Mathf.MoveTowards(_kick, 0f, dt * 9f);
            float speed = _motor ? new Vector2(_motor.Velocity.x, _motor.Velocity.z).magnitude : 0f;
            if (_motor && _motor.IsGrounded) _bob += dt * speed * 1.6f;
            float bobAmt = Mathf.Lerp(1f, 0.08f, Ads) * Mathf.Clamp01(speed / 6f);
            var bob = new Vector3(Mathf.Sin(_bob) * 0.012f, -Mathf.Abs(Mathf.Cos(_bob)) * 0.010f, 0f) * bobAmt;

            // Aimed: put the sight point on the camera axis, eyeRelief in front of the eye.
            var adsPos = new Vector3(0, 0, eyeRelief) - _sight;
            float k = Mathf.SmoothStep(0, 1, Ads);
            var pos = Vector3.Lerp(hipOffset, adsPos, k) + bob + new Vector3(0, 0, -0.04f * _kick);
            var rot = Quaternion.Slerp(Quaternion.Euler(1.5f, -3f, 0f), Quaternion.identity, k) * Quaternion.Euler(-4f * _kick, 0, 0);
            _gun.localPosition = pos;
            _gun.localRotation = rot;
            if (_dot) _dot.gameObject.SetActive(Ads > 0.85f);
        }

        void Rebuild(string id)
        {
            _shownId = id;
            if (_gun) Destroy(_gun.gameObject);
            _gun = null; _ads = _muzzle = _dot = null;
            var views = WeaponViews.Load();
            var prefab = views ? views.ModelFor(id) : null;
            if (!prefab || id == null) return;

            var go = Instantiate(prefab, _rig.Cam.transform, false);
            go.name = "ViewModel_" + id;
            _gun = go.transform;
            foreach (var t in go.GetComponentsInChildren<Transform>(true))
            {
                t.gameObject.layer = 2;   // Ignore Raycast: never blocks our own shots or interaction rays
                if (t.name.StartsWith("Socket_ADS")) _ads = t;
                else if (t.name.StartsWith("Socket_Muzzle") || (t.name == "Muzzle" && !_muzzle)) _muzzle = t;
            }
            foreach (var c in go.GetComponentsInChildren<Collider>(true)) Destroy(c);
            foreach (var r in go.GetComponentsInChildren<Renderer>(true))
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;

            float adsZ = _ads ? _ads.localPosition.z : 0.05f;
            // A model with a real open sight (md gives its lens a material named "Glass") is aimed through
            // its own Socket_ADS. Older solid optics get an open holo frame mounted on top instead.
            bool realSight = _ads && System.Array.Exists(go.GetComponentsInChildren<Renderer>(true),
                r => System.Array.Exists(r.sharedMaterials, m => m && m.name.Contains("Glass")));
            if (realSight) _sight = _ads.localPosition;
            else BuildHoloFrame(views.ClearFor(prefab), adsZ);
            AddRedDot();
        }

        void BuildHoloFrame(float clear, float adsZ)
        {
            const float w = 0.036f, h = 0.028f, bar = 0.0018f, depth = 0.005f;
            float z = adsZ + 0.03f;
            _sight = new Vector3(0, clear + 0.002f + bar + h / 2f, z);
            var frameMat = GrayboxMaterials.LitColor(new Color(0.07f, 0.075f, 0.08f));
            void Box(string n, Vector3 c, Vector3 size, Material m)
            {
                var b = GameObject.CreatePrimitive(PrimitiveType.Cube);
                Destroy(b.GetComponent<Collider>());
                b.name = n; b.layer = 2;
                b.transform.SetParent(_gun, false);
                b.transform.localPosition = c;
                b.transform.localScale = size;
                var r = b.GetComponent<MeshRenderer>();
                r.sharedMaterial = m;
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
            Box("Holo_Base", new Vector3(0, clear + 0.001f, z - 0.01f), new Vector3(w + 2 * bar, 0.004f, 0.03f), frameMat);
            Box("Holo_Bottom", new Vector3(0, _sight.y - h / 2f - bar / 2f, z), new Vector3(w + 2 * bar, bar, depth), frameMat);
            Box("Holo_Top", new Vector3(0, _sight.y + h / 2f + bar / 2f, z), new Vector3(w + 2 * bar, bar, depth * 2f), frameMat);
            Box("Holo_Left", new Vector3(-w / 2f - bar / 2f, _sight.y, z), new Vector3(bar, h, depth), frameMat);
            Box("Holo_Right", new Vector3(w / 2f + bar / 2f, _sight.y, z), new Vector3(bar, h, depth), frameMat);
        }

        void AddRedDot()
        {
            // The red dot sits in the window, on the sight line.
            var dot = GameObject.CreatePrimitive(PrimitiveType.Quad);
            Destroy(dot.GetComponent<Collider>());
            dot.name = "RedDot";
            dot.layer = 2;
            dot.transform.SetParent(_gun, false);
            dot.transform.localPosition = _sight + new Vector3(0, 0, -0.003f);   // just behind the glass, no z-fighting
            dot.transform.localScale = Vector3.one * 0.0012f;
            var mr = dot.GetComponent<MeshRenderer>();
            mr.sharedMaterial = GrayboxMaterials.Glow(new Color(1f, 0.12f, 0.08f), 14f);
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            _dot = dot.transform;
            _dot.gameObject.SetActive(false);
        }
    }
}
