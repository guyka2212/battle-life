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

        public ushort PackedState { get; private set; } = CharacterAnimMath.PackState(0, 0f);

        void Start()
        {
            _ca = GetComponent<CharacterAnimator>();
            _motor = GetComponent<PlayerMotor>();
            _rig = GetComponent<PlayerCameraRig>();
            _view = GetComponent<ViewModel>();
            if (!_ca) { enabled = false; return; }
            if (_motor) _ca.VelocitySource = () => _motor.Velocity;
            _ca.AimingSource = () => _view && _view.Aiming;
        }

        void Update()
        {
            var pose = _motor ? CharacterAnimMath.PoseTarget(_motor.State) : Vector2.zero;
            _ca.Crouch = pose.x;
            _ca.Slide = pose.y;
            if (_rig) _ca.Pitch = _rig.Pitch;
            int flags = (pose.x > 0.5f ? CharacterAnimMath.FlagCrouch : 0) | (pose.y > 0.5f ? CharacterAnimMath.FlagSlide : 0)
                        | (_view && _view.Aiming ? CharacterAnimMath.FlagAim : 0);
            PackedState = CharacterAnimMath.PackState(flags, _ca.Pitch);
        }
    }
}
