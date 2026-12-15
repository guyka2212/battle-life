using System.Collections.Generic;
using BattleLife.Core;
using BattleLife.Player;
using UnityEngine;

namespace BattleLife.Weapons
{
    /// <summary>Carries up to 3 weapons: fire (LMB), aim (RMB), reload (R), switch (1-3 / wheel). Hitscan with tracers.</summary>
    public class WeaponHolder : MonoBehaviour
    {
        public const int MaxSlots = 3;
        public readonly List<WeaponInstance> Slots = new();
        public int ActiveIndex { get; private set; }
        public WeaponInstance Active => Slots.Count > 0 ? Slots[ActiveIndex] : null;
        public bool IsReloading => Time.time < _reloadEnd;
        public float ReloadProgress => IsReloading ? 1f - (_reloadEnd - Time.time) / Active.ReloadSeconds : 1f;
        public int Kills { get; set; }
        public System.Action<GameObject> OnKill;

        PlayerCameraRig _rig;
        float _nextShot, _reloadEnd;
        static readonly Color TracerColor = new(1f, 0.85f, 0.4f);

        void Awake()
        {
            _rig = GetComponent<PlayerCameraRig>();
            if (Slots.Count == 0) Give(WeaponCatalog.Get("wpn_pistol_m9"));
        }

        public void Give(WeaponStats stats)
        {
            var existing = Slots.FindIndex(w => w.Stats.id == stats.id);
            if (existing >= 0) { Slots[existing].Ammo = Slots[existing].MagazineSize; ActiveIndex = existing; return; }
            var inst = new WeaponInstance(stats);
            if (Slots.Count < MaxSlots) { Slots.Add(inst); ActiveIndex = Slots.Count - 1; }
            else Slots[ActiveIndex] = inst; // replace the weapon in hand
            _reloadEnd = 0;
        }

        void Update()
        {
            if (GameInput.UiOpen || Active == null) return;

            if (GameInput.Weapon1.WasPressedThisFrame()) Switch(0);
            if (GameInput.Weapon2.WasPressedThisFrame()) Switch(1);
            if (GameInput.Weapon3.WasPressedThisFrame()) Switch(2);
            float scroll = GameInput.Scroll.ReadValue<float>();
            if (Mathf.Abs(scroll) > 0.1f && Slots.Count > 1)
                Switch((ActiveIndex + (scroll > 0 ? 1 : Slots.Count - 1)) % Slots.Count);

            if (GameInput.Reload.WasPressedThisFrame()) StartReload();

            if (IsReloading) return;
            if (_reloadEnd > 0f) { Active.Ammo = Active.MagazineSize; _reloadEnd = 0f; }

            bool wantsFire = Active.Stats.automatic ? GameInput.Fire.IsPressed() : GameInput.Fire.WasPressedThisFrame();
            if (wantsFire && Time.time >= _nextShot)
            {
                if (Active.Ammo <= 0) { StartReload(); return; }
                Shoot();
            }
        }

        void Switch(int index)
        {
            if (index < 0 || index >= Slots.Count || index == ActiveIndex) return;
            ActiveIndex = index;
            _reloadEnd = 0f;
            _nextShot = Time.time + 0.25f; // draw time
        }

        public void StartReload()
        {
            if (IsReloading || Active.Ammo >= Active.MagazineSize) return;
            _reloadEnd = Time.time + Active.ReloadSeconds;
        }

        void Shoot()
        {
            var w = Active;
            w.Ammo--;
            _nextShot = Time.time + w.FireInterval;
            bool aiming = GameInput.Aim.IsPressed();
            float spread = w.Stats.spreadDegrees * (aiming ? 0.4f : 1f);
            var ray = _rig.AimRay;

            for (int p = 0; p < w.Stats.pellets; p++)
            {
                var dir = Quaternion.Euler(Random.Range(-spread, spread), Random.Range(-spread, spread), 0) * Vector3.forward;
                dir = Quaternion.LookRotation(ray.direction) * dir;
                var end = ray.origin + dir * w.Stats.range;
                if (Physics.Raycast(ray.origin, dir, out var hit, w.Stats.range, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore))
                {
                    end = hit.point;
                    var target = hit.collider.GetComponentInParent<IDamageable>();
                    if (target != null)
                    {
                        float dmg = w.Damage * (hit.collider.name == "Head" ? 2f : 1f);
                        var health = target as Health;
                        bool wasAlive = health && !health.IsDead;
                        target.TakeDamage(dmg, gameObject);
                        if (wasAlive && health.IsDead) { Kills++; OnKill?.Invoke(health.gameObject); }
                    }
                }
                Tracer.Spawn(_rig.Cam.transform.position + _rig.Cam.transform.forward * 0.4f + Vector3.down * 0.12f, end, TracerColor);
            }
            _rig.AddRecoil(w.Stats.recoil * (aiming ? 0.6f : 1f));
        }
    }

    public class Tracer : MonoBehaviour
    {
        LineRenderer _lr; float _t;
        public static void Spawn(Vector3 a, Vector3 b, Color c)
        {
            var go = new GameObject("Tracer");
            var t = go.AddComponent<Tracer>();
            t._lr = go.AddComponent<LineRenderer>();
            t._lr.positionCount = 2;
            t._lr.SetPosition(0, a); t._lr.SetPosition(1, b);
            t._lr.widthMultiplier = 0.02f;
            t._lr.sharedMaterial = GrayboxMaterials.Glow(c, 6f);
            t._lr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }
        void Update()
        {
            _t += Time.deltaTime;
            _lr.widthMultiplier = Mathf.Lerp(0.02f, 0f, _t / 0.06f);
            if (_t > 0.06f) Destroy(gameObject);
        }
    }
}
