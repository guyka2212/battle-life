using System;
using UnityEngine;

namespace BattleLife.Core
{
    public interface IDamageable
    {
        void TakeDamage(float amount, GameObject source);
    }

    public class Health : MonoBehaviour, IDamageable
    {
        public float max = 100f;
        public float regenPerSecond = 0f;
        public float regenDelay = 4f;

        public float Current { get; private set; }
        public bool IsDead { get; private set; }
        public event Action<GameObject> Died;
        /// When this returns true no damage is taken (e.g. Battle for Life grace period).
        public Func<bool> Invulnerable;
        public event Action<float> Damaged;
        /// amount, attacker (may be null)
        public event Action<float, GameObject> DamagedBy;
        /// Any Health anywhere took damage / died (host and replicas alike): sound and VFX hooks.
        public static event Action<Health, float> AnyDamaged;
        public static event Action<Health> AnyDied;

        float _lastHit;

        /// On network clients health is a copy of the host's value: local damage and regen are ignored.
        public bool IsReplica { get; set; }

        /// Clients: apply the host's health state.
        public void ApplyNetworkState(float current, float newMax, bool dead)
        {
            max = newMax;
            float before = Current;
            Current = current;
            if (current < before) { _lastHit = Time.time; Damaged?.Invoke(before - current); DamagedBy?.Invoke(before - current, null); AnyDamaged?.Invoke(this, before - current); }
            if (dead && !IsDead) { IsDead = true; Died?.Invoke(null); AnyDied?.Invoke(this); }
            else if (!dead && IsDead) IsDead = false;
        }

        void Awake() => Current = max;

        /// A new maximum that keeps the share left: 40 % left stays 40 % left (never a surprise heal).
        public void RescaleMax(float newMax)
        {
            if (newMax <= 0f || IsDead) return;
            Current = KeepShare(Current, max, newMax);
            max = newMax;
        }

        public static float KeepShare(float current, float oldMax, float newMax) =>
            oldMax > 0f ? Mathf.Clamp(current / oldMax, 0f, 1f) * newMax : newMax;

        public void ResetHealth(float newMax)
        {
            max = newMax; Current = newMax; IsDead = false;
        }

        public void TakeDamage(float amount, GameObject source)
        {
            if (IsReplica || IsDead || amount <= 0f || (Invulnerable != null && Invulnerable())) return;
            // No friendly fire between team mates.
            if (source && source != gameObject && TryGetComponent<Combatant>(out var me)
                && source.TryGetComponent<Combatant>(out var them) && me.team == them.team) return;
            amount = Mathf.Min(amount, Current);
            Current = Mathf.Max(0f, Current - amount);
            _lastHit = Time.time;
            Damaged?.Invoke(amount);
            DamagedBy?.Invoke(amount, source);
            AnyDamaged?.Invoke(this, amount);
            if (Current <= 0f) { IsDead = true; Died?.Invoke(source); AnyDied?.Invoke(this); }
        }

        void Update()
        {
            if (!IsReplica && !IsDead && regenPerSecond > 0f && Current < max && Time.time - _lastHit > regenDelay)
                Current = Mathf.Min(max, Current + regenPerSecond * Time.deltaTime);
        }
    }

    public static class DeadCheck
    {
        public static bool IsDead(GameObject go) => go.TryGetComponent<Health>(out var h) && h.IsDead;
    }
}
