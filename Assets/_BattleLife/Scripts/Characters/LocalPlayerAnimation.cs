using BattleLife.Player;
using BattleLife.Weapons;
using UnityEngine;

namespace BattleLife.Characters
{
    /// <summary>Feeds the local player's <see cref="CharacterAnimator"/> from the motor (speed, Sneak / Slide),
    /// the camera (pitch) and the gun (aiming). <see cref="PackedState"/> is what the network sends to others.</summary>
    public class LocalPlayerAnimation : MonoBehaviour
    {
        CharacterAnimator _ca;
        PlayerMotor _motor;
        PlayerCameraRig _rig;
        ViewModel _view;
        WeaponHolder _holder;

        public ushort PackedState { get; private set; } = CharacterAnimMath.PackState(0, 0f);

        void Start()
        {
            _ca = GetComponent<CharacterAnimator>();
            _motor = GetComponent<PlayerMotor>();
            _rig = GetComponent<PlayerCameraRig>();
            _view = GetComponent<ViewModel>();
            _holder = GetComponent<WeaponHolder>();
            if (!_ca) { enabled = false; return; }
            WeaponSkinLoadout.Changed += OnSkinsChanged;
            if (_motor) _ca.VelocitySource = () => _motor.Velocity;
            _ca.AimingSource = () => _view && _view.Aiming;
        }

        void OnDestroy() => WeaponSkinLoadout.Changed -= OnSkinsChanged;
        string _skinFor;
        void OnSkinsChanged() => _skinFor = null;

        void Update()
        {
            // Third-person body holds the gun in hand, in the equipped weapon skin.
            string id = _holder ? _holder.Active?.Stats.id : null;
            if (id != null && (id != _ca.WeaponId || _skinFor != id))
            {
                _ca.SetWeapon(id, WeaponSkinLoadout.LocalSkinFor(id), force: true);
                _skinFor = id;
            }
            var pose = _motor ? CharacterAnimMath.PoseTarget(_motor.State, _motor.SneakHeld) : Vector2.zero;
            _ca.Crouch = pose.x;
            _ca.Slide = pose.y;
            if (_rig) _ca.Pitch = _rig.Pitch;
            bool rolling = _motor && _motor.State == MoveState.Roll;
            if (_motor) { _ca.RollStart = _motor.RollStartedAt; _ca.RollDuration = _motor.RollDuration; }
            int flags = (pose.x > 0.5f ? CharacterAnimMath.FlagCrouch : 0) | (pose.y > 0.5f ? CharacterAnimMath.FlagSlide : 0)
                        | (_view && _view.Aiming ? CharacterAnimMath.FlagAim : 0) | (rolling ? CharacterAnimMath.FlagRoll : 0);
            PackedState = CharacterAnimMath.PackState(flags, _ca.Pitch);
        }
    }
}
