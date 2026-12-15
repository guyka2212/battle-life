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
        public event Action<float> Damaged;

        float _lastHit;

        void Awake() => Current = max;

        public void ResetHealth(float newMax)
        {
            max = newMax; Current = newMax; IsDead = false;
        }

        public void TakeDamage(float amount, GameObject source)
        {
            if (IsDead || amount <= 0f) return;
            Current = Mathf.Max(0f, Current - amount);
            _lastHit = Time.time;
            Damaged?.Invoke(amount);
            if (Current <= 0f) { IsDead = true; Died?.Invoke(source); }
        }

        void Update()
        {
            if (!IsDead && regenPerSecond > 0f && Current < max && Time.time - _lastHit > regenDelay)
                Current = Mathf.Min(max, Current + regenPerSecond * Time.deltaTime);
        }
    }
}
