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

        /// A shot left the active gun (view model fire clip, third-person fire layer).
        public event System.Action Fired;
        /// A reload began on the active gun.
        public event System.Action ReloadStarted;
        /// The gun in hand changed (switch, pick-up, buy).
        public event System.Action WeaponChanged;
        /// Trigger pulled on an empty magazine (the click before the auto reload).
        public event System.Action DryFired;

        PlayerCameraRig _rig;
        ViewModel _view;
        float _nextShot, _reloadEnd;

        void Awake()
        {
            _rig = GetComponent<PlayerCameraRig>();
            _view = GetComponent<ViewModel>();
            if (Slots.Count == 0) Give(WeaponCatalog.Get("wpn_pistol_m9"));
        }

        /// Continuous fire: the next shot is due one interval after the previous one was due, so frame
        /// timing doesn't stretch the interval. After a pause (or the first shot) it counts from now.
        public static float NextShotTime(float previousDue, float now, float interval) =>
            now - previousDue < interval ? previousDue + interval : now + interval;

        public bool Owns(string weaponId) => Slots.Exists(w => w.Stats.id == weaponId);

        public void Give(WeaponStats stats)
        {
            var existing = Slots.FindIndex(w => w.Stats.id == stats.id);
            if (existing >= 0) { Slots[existing].Ammo = Slots[existing].MagazineSize; ActiveIndex = existing; WeaponChanged?.Invoke(); return; }
            var inst = new WeaponInstance(stats);
            if (Slots.Count < MaxSlots) { Slots.Add(inst); ActiveIndex = Slots.Count - 1; }
            else Slots[ActiveIndex] = inst; // replace the weapon in hand
            _reloadEnd = 0;
            WeaponChanged?.Invoke();
        }

        void Update()
        {
            if (DeadCheck.IsDead(gameObject)) return; // downed players can't act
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
                if (Active.Ammo <= 0) { if (!IsReloading) DryFired?.Invoke(); StartReload(); return; }
                // Automatic fire keeps its rate at low frame rates: every shot that came due this frame
                // (a few at most), each timed from the previous one rather than from the frame.
                int shots = 0;
                do { Shoot(); shots++; }
                while (Active.Stats.automatic && Active.Ammo > 0 && Time.time >= _nextShot && shots < 4);
            }
        }

        void Switch(int index)
        {
            if (index < 0 || index >= Slots.Count || index == ActiveIndex) return;
            ActiveIndex = index;
            _reloadEnd = 0f;
            _nextShot = Time.time + 0.25f; // draw time
            WeaponChanged?.Invoke();
        }

        public void StartReload()
        {
            if (IsReloading || Active.Ammo >= Active.MagazineSize) return;
            _reloadEnd = Time.time + Active.ReloadSeconds;
            ReloadStarted?.Invoke();
        }

        void Shoot()
        {
            var w = Active;
            w.Ammo--;
            _nextShot = NextShotTime(_nextShot, Time.time, w.FireInterval);
            if (!_view) _view = GetComponent<ViewModel>();
            bool aiming = _view ? _view.Aiming : GameInput.Aim.IsPressed();
            var cam = _rig.Cam.transform;
            var hand = DualPistol.Peek(gameObject, w.Stats.id, Time.time);   // WeaponFire.Fire advances to this hand
            var tracerStart = _view ? _view.MuzzlePositionFor(DualPistol.ViewHand(hand, _view.GunL)) : cam.position + cam.forward * 0.4f + Vector3.down * 0.12f;
            if (_view) _view.Kick(hand);
            Fired?.Invoke();
            int k = WeaponFire.Fire(w, _rig.AimRay, gameObject, aiming ? 0.4f : 1f, tracerStart);
            Kills += k;
            _rig.AddRecoil(w.Stats.recoil * (aiming ? 0.6f : 1f));
        }
    }

    /// <summary>Bullet tracer: a pooled streak that flies from the muzzle to the hit (BattleLife.Fx.Tracers).</summary>
    public static class Tracer
    {
        public static void Spawn(Vector3 a, Vector3 b, Color c) => BattleLife.Fx.Tracers.Spawn(a, b, c);
    }
}
