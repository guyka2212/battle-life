using BattleLife.Core;
using UnityEngine;

namespace BattleLife.Player
{
    public enum MoveState { Idle, Walk, Sprint, Sneak, Air, Roll }

    /// <summary>WASD movement, Shift sprint, Ctrl sneak, double-Ctrl roll, Space jump.</summary>
    [RequireComponent(typeof(CharacterController))]
    public class PlayerMotor : MonoBehaviour
    {
        [Header("Speeds (m/s)")]
        public float walkSpeed = 5f;
        public float sprintSpeed = 8.5f;
        public float sneakSpeed = 2.4f;
        public float airControl = 0.6f;
        [Header("Jump / gravity")]
        public float jumpHeight = 1.3f;
        public float gravity = -22f;
        [Header("Heights")]
        public float standHeight = 1.8f;
        public float sneakHeight = 1.15f;
        [Header("Roll (double Ctrl)")]
        public float rollSpeed = 11f;
        public float rollDuration = 0.45f;
        public float rollCooldown = 0.6f;

        CharacterController _cc;
        Vector3 _velocity;          // horizontal + vertical
        DoubleTapDetector _ctrlTap = new(0.25f);
        Cooldown _rollCd;
        float _rollEnd;
        Vector3 _rollDir;

        public MoveState State { get; private set; }
        public Vector3 Velocity => _velocity;
        public bool IsGrounded => _cc.isGrounded;
        public float SpeedMultiplier { get; set; } = 1f;

        void Awake()
        {
            _cc = GetComponent<CharacterController>();
            _cc.height = standHeight;
            _cc.center = new Vector3(0, standHeight / 2f, 0);
            _rollCd = new Cooldown(rollCooldown);
        }

        void Update()
        {
            if (DeadCheck.IsDead(gameObject)) return; // downed players can't act
            float dt = Time.deltaTime;
            Vector2 input = GameInput.UiOpen ? Vector2.zero : GameInput.Move.ReadValue<Vector2>();
            bool sprintHeld = !GameInput.UiOpen && GameInput.Sprint.IsPressed();
            bool sneakHeld = !GameInput.UiOpen && GameInput.Sneak.IsPressed();

            // Double Ctrl = roll
            if (!GameInput.UiOpen && GameInput.Sneak.WasPressedThisFrame() && _ctrlTap.Press(Time.time)
                && _rollCd.IsReady(Time.time) && _cc.isGrounded)
            {
                var wish = transform.TransformDirection(new Vector3(input.x, 0, input.y));
                _rollDir = wish.sqrMagnitude > 0.01f ? wish.normalized : transform.forward;
                _rollEnd = Time.time + rollDuration;
                _rollCd.Trigger(Time.time + rollDuration);
            }

            bool rolling = Time.time < _rollEnd;
            SetHeight(rolling || sneakHeld ? sneakHeight : standHeight, dt);

            Vector3 horizontal;
            if (rolling)
            {
                horizontal = _rollDir * rollSpeed;
                State = MoveState.Roll;
            }
            else
            {
                float speed = sneakHeld ? sneakSpeed : (sprintHeld && input.y > 0.1f ? sprintSpeed : walkSpeed);
                var wish = transform.TransformDirection(new Vector3(input.x, 0, input.y));
                if (wish.sqrMagnitude > 1f) wish.Normalize();
                var target = wish * speed * SpeedMultiplier;
                var current = new Vector3(_velocity.x, 0, _velocity.z);
                float accel = _cc.isGrounded ? 14f : 14f * airControl;
                horizontal = Vector3.MoveTowards(current, target, accel * speed * dt);

                if (!_cc.isGrounded) State = MoveState.Air;
                else if (input.sqrMagnitude < 0.01f) State = MoveState.Idle;
                else State = sneakHeld ? MoveState.Sneak : speed >= sprintSpeed ? MoveState.Sprint : MoveState.Walk;
            }

            // Vertical
            if (_cc.isGrounded && _velocity.y < 0f) _velocity.y = -2f;
            if (!GameInput.UiOpen && _cc.isGrounded && !rolling && GameInput.Jump.WasPressedThisFrame())
                _velocity.y = Mathf.Sqrt(jumpHeight * -2f * gravity);
            _velocity.y += gravity * dt;

            _velocity.x = horizontal.x; _velocity.z = horizontal.z;
            _cc.Move(_velocity * dt);
        }

        /// After a blink keep momentum small and cancel falling so air blinks feel controllable.
        public void OnTeleported()
        {
            if (_velocity.y < 0f) _velocity.y = 0f;
        }

        void SetHeight(float target, float dt)
        {
            float h = Mathf.MoveTowards(_cc.height, target, 6f * dt);
            if (h > _cc.height)
            {
                // Don't stand up into a ceiling
                var top = transform.position + Vector3.up * (_cc.height - _cc.radius);
                if (Physics.SphereCast(top, _cc.radius * 0.9f, Vector3.up, out _, h - _cc.height + 0.05f, ~(1 << 2), QueryTriggerInteraction.Ignore))
                    return;
            }
            _cc.height = h;
            _cc.center = new Vector3(0, h / 2f, 0);
        }
    }
}
