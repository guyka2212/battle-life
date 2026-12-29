using BattleLife.Core;
using UnityEngine;

namespace BattleLife.Player
{
    public enum MoveState { Idle, Walk, Sprint, Sneak, Air, Roll, Slide }

    /// <summary>WASD movement, Shift sprint, Ctrl sneak (Ctrl while walking/sprinting = slide), double-Ctrl roll, Space jump.</summary>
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
        [Header("Slide (Ctrl while moving)")]
        public float slideBoost = 1.25f;      // entry speed = current speed x boost (at least sprint speed)
        public float slideFriction = 7f;      // m/s lost per second
        public float slideMaxTime = 1.1f;
        public float slideCooldown = 0.5f;
        public float slideHeight = 0.9f;

        CharacterController _cc;
        Vector3 _velocity;          // horizontal + vertical
        DoubleTapDetector _ctrlTap = new(0.25f);
        Cooldown _rollCd;
        float _rollEnd;
        /// Time.time when the last roll started (-99 = none yet): the body's roll clip is timed from it.
        public float RollStartedAt { get; private set; } = -99f;
        public float RollDuration => rollDuration;
        Vector3 _rollDir;
        bool _sliding;
        Vector3 _slideVel;
        float _slideEnd, _nextSlide;

        public MoveState State { get; private set; }
        /// Ctrl held (sneak): the capsule is at sneak height even when standing still (State Idle), so the body crouches too.
        public bool SneakHeld { get; private set; }
        public Vector3 Velocity => _velocity;
        public bool IsGrounded => _cc.isGrounded;
        public bool IsSliding => _sliding;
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
            SneakHeld = sneakHeld;

            var flat = new Vector3(_velocity.x, 0, _velocity.z);
            bool ctrlDown = !GameInput.UiOpen && GameInput.Sneak.WasPressedThisFrame();
            bool doubleTap = ctrlDown && _ctrlTap.Press(Time.time);

            // Ctrl while walking or sprinting = slide (keeps sliding while Ctrl is held, ends into a sneak)
            if (ctrlDown && !doubleTap && !_sliding && _cc.isGrounded && Time.time >= _nextSlide
                && input.sqrMagnitude > 0.01f && flat.magnitude > walkSpeed * 0.7f)
            {
                _sliding = true;
                _slideVel = flat.normalized * Mathf.Max(flat.magnitude * slideBoost, sprintSpeed);
                _slideEnd = Time.time + slideMaxTime;
            }
            if (_sliding)
            {
                _slideVel = Vector3.MoveTowards(_slideVel, Vector3.zero, slideFriction * dt);
                bool jumped = GameInput.Jump.WasPressedThisFrame() && !GameInput.UiOpen;
                if (!sneakHeld || jumped || Time.time > _slideEnd || _slideVel.magnitude < sneakSpeed || !_cc.isGrounded)
                {
                    _sliding = false;
                    _nextSlide = Time.time + slideCooldown;
                }
            }

            // Double Ctrl = roll (wins over a slide that the first tap started)
            if (doubleTap) _sliding = false;
            if (doubleTap && _rollCd.IsReady(Time.time) && _cc.isGrounded)
            {
                var wish = transform.TransformDirection(new Vector3(input.x, 0, input.y));
                _rollDir = wish.sqrMagnitude > 0.01f ? wish.normalized : transform.forward;
                _rollEnd = Time.time + rollDuration;
                RollStartedAt = Time.time;
                _rollCd.Trigger(Time.time + rollDuration);
            }

            bool rolling = Time.time < _rollEnd;
            SetHeight(_sliding ? slideHeight : rolling || sneakHeld ? sneakHeight : standHeight, dt * (_sliding ? 2.5f : 1f));

            Vector3 horizontal;
            if (rolling)
            {
                horizontal = _rollDir * rollSpeed;
                State = MoveState.Roll;
            }
            else if (_sliding)
            {
                // a little steering, no extra speed
                var wish = transform.TransformDirection(new Vector3(input.x, 0, input.y));
                if (wish.sqrMagnitude > 0.01f)
                    _slideVel = Vector3.RotateTowards(_slideVel, wish.normalized * _slideVel.magnitude, 0.6f * dt, 0f);
                horizontal = _slideVel;
                State = MoveState.Slide;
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
            float dy = VerticalStep(ref _velocity.y, gravity, dt);

            _velocity.x = horizontal.x; _velocity.z = horizontal.z;
            // a hit that throws the player (the Brood's charge) adds a push that fades out; it moves them but is not
            // kept in their own velocity (else it would feed itself every frame)
            var push = Time.time < _shoveEnd ? ShoveAt(_shove, Time.time - _shoveStart, _shoveEnd - _shoveStart) : Vector3.zero;
            _cc.Move(new Vector3((_velocity.x + push.x) * dt, dy, (_velocity.z + push.z) * dt));
        }

        Vector3 _shove;
        float _shoveStart, _shoveEnd;

        /// Thrown aside: `velocity` (m/s, flat) on top of the player's own movement, fading to nothing over `seconds`.
        public void Shove(Vector3 velocity, float seconds = 0.45f)
        {
            velocity.y = 0f;
            _shove = velocity; _shoveStart = Time.time; _shoveEnd = Time.time + Mathf.Max(0.05f, seconds);
        }

        /// The push left `elapsed` seconds into a shove of `duration` (falls off linearly).
        public static Vector3 ShoveAt(Vector3 v, float elapsed, float duration) => v * Mathf.Clamp01(1f - elapsed / Mathf.Max(0.01f, duration));

        /// Exact step under constant gravity (average of the start and end velocity), so jump height
        /// doesn't depend on the frame rate. Returns the vertical displacement and advances the velocity.
        public static float VerticalStep(ref float vy, float gravity, float dt)
        {
            float v0 = vy;
            vy += gravity * dt;
            return (v0 + vy) * 0.5f * dt;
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
