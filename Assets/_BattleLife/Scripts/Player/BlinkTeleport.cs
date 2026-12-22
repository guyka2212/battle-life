using BattleLife.Core;
using UnityEngine;

namespace BattleLife.Player
{
    /// <summary>Double-Shift blink. Goes where the player aims (works in the air), passes through walls
    /// but only lands in free space, distance clamped to [min, max], 0.7 s cooldown, blue ring at both ends.</summary>
    [RequireComponent(typeof(CharacterController))]
    public class BlinkTeleport : MonoBehaviour
    {
        public TeleportSettings settings = new();
        [Tooltip("Layers the landing capsule must not overlap.")]
        public LayerMask blockingLayers = ~(1 << 2); // everything except Ignore Raycast (player layer)

        /// Optional play-area limit; set by the level. Teleports outside are rejected.
        public static Bounds? MapBounds;

        /// Optional landing rule set by the mode (Zombies: only where zombies can walk to, gp-4).
        public static System.Func<Vector3, bool> LandingAllowed;

        CharacterController _cc;
        PlayerCameraRig _rig;
        DoubleTapDetector _tap;
        Cooldown _cooldown;

        public float CooldownRemaining => _cooldown?.Remaining(Time.time) ?? 0f;
        public int TeleportCount { get; private set; }
        public Vector3 LastFrom { get; private set; }
        public Vector3 LastTo { get; private set; }
        /// (from, to) after every successful blink: sound, dissolve, network.
        public event System.Action<Vector3, Vector3> Teleported;

        void Awake()
        {
            _cc = GetComponent<CharacterController>();
            _rig = GetComponent<PlayerCameraRig>();
            _tap = new DoubleTapDetector(settings.doubleTapWindow);
            _cooldown = new Cooldown(settings.cooldown);
        }

        void Update()
        {
            if (DeadCheck.IsDead(gameObject)) return; // downed players can't act
            if (GameInput.UiOpen) return;
            if (GameInput.Sprint.WasPressedThisFrame() && _tap.Press(Time.time))
                TryTeleport();
        }

        public bool TryTeleport()
        {
            if (!_cooldown.IsReady(Time.time)) return false;

            var dir = _rig ? _rig.AimRay.direction : transform.forward;
            // On the ground, looking down would aim into the floor: keep the blink horizontal instead.
            if (_cc.isGrounded && dir.y < 0f) { dir.y = 0f; }
            if (dir.sqrMagnitude < 1e-4f) dir = transform.forward;

            var origin = transform.position;
            if (!TeleportMath.TryFindDestination(origin, dir, settings, IsFree, out var dest))
                return false; // nowhere to land: cooldown not spent

            TeleportRingFx.Spawn(origin);
            _cc.enabled = false;
            transform.position = dest;
            _cc.enabled = true;
            TeleportRingFx.Spawn(dest);

            LastFrom = origin; LastTo = dest; TeleportCount++;
            _cooldown.Trigger(Time.time);
            GetComponent<PlayerMotor>()?.OnTeleported();
            Teleported?.Invoke(origin, dest);
            return true;
        }

        /// Is a player-sized capsule at <paramref name="feet"/> empty and inside the map?
        bool IsFree(Vector3 feet)
        {
            float r = _cc.radius;
            float h = Mathf.Max(_cc.height, r * 2f);
            var bottom = feet + Vector3.up * (r + 0.05f);
            var top = feet + Vector3.up * (h - r);
            if (MapBounds.HasValue && !MapBounds.Value.Contains(feet)) return false;
            if (Physics.CheckCapsule(bottom, top, r, blockingLayers, QueryTriggerInteraction.Ignore)) return false;
            return LandingAllowed == null || LandingAllowed(feet);
        }
    }
}
