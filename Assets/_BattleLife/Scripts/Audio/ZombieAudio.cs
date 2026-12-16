using System.Collections.Generic;
using BattleLife.Characters;
using BattleLife.Core;
using BattleLife.Zombies;
using UnityEngine;

namespace BattleLife.Audio
{
    /// <summary>A zombie's voice and feet, on every peer (each client animates its own copy, so nothing is sent
    /// except the attack swipe). Walkers moan, Runners shriek, Tanks bellow; pain on hits, a death cry; steps
    /// are a dragged scuff (Tank: heavy thuds) at md's foot plants.</summary>
    public class ZombieAudio : MonoBehaviour
    {
        public static readonly List<ZombieAudio> All = new();
        public ZombieType type;
        public bool Dead { get; private set; }

        Health _health;
        float _nextGroan, _nextPain, _stepDist;
        Vector3 _lastPos;

        string Prefix => type switch { ZombieType.Runner => "zmb_runner", ZombieType.Tank => "zmb_tank", _ => "zmb_walker" };

        void OnEnable()
        {
            All.Add(this);
            _health = GetComponent<Health>();
            if (_health) { _health.Damaged += OnDamaged; _health.Died += OnDied; }
            _nextGroan = Time.time + Random.Range(0.3f, 3.5f);
            _lastPos = transform.position;
        }

        void OnDisable()
        {
            All.Remove(this);
            if (_health) { _health.Damaged -= OnDamaged; _health.Died -= OnDied; }
        }

        void Update()
        {
            if (Dead) return;
            if (Time.time >= _nextGroan)
            {
                Sfx.On(Prefix + "_idle", transform);
                _nextGroan = Time.time + GroanInterval(type, Random.value);
            }
            // Graybox zombies (no md model, so no foot plants): step by distance.
            if (!TryGetComponent<CharacterAnimator>(out _))
            {
                _stepDist += Vector3.Distance(transform.position, _lastPos);
                if (_stepDist > (type == ZombieType.Tank ? 1.4f : 0.9f)) { _stepDist = 0; Step(); }
            }
            _lastPos = transform.position;
        }

        /// Seconds to the next idle sound; t in 0..1. Runners call more often, Tanks less.
        public static float GroanInterval(ZombieType type, float t) => type switch
        {
            ZombieType.Runner => Mathf.Lerp(2.2f, 5f, t),
            ZombieType.Tank => Mathf.Lerp(4f, 8f, t),
            _ => Mathf.Lerp(3f, 7f, t),
        };

        public void Step() => Sfx.At(type == ZombieType.Tank ? "zmb_tank_step" : "zmb_step", transform.position);

        public void Swipe()
        {
            if (Dead) return;
            Sfx.At("zmb_swipe", transform.position + Vector3.up * 1.2f);
            if (Random.value < 0.5f) { Sfx.On(Prefix + "_pain", transform, 0.7f); _nextGroan = Time.time + 2f; }
        }

        void OnDamaged(float amount)
        {
            if (Dead || Time.time < _nextPain) return;
            _nextPain = Time.time + 0.7f;
            Sfx.On(Prefix + "_pain", transform);
            _nextGroan = Mathf.Max(_nextGroan, Time.time + 1.5f);
        }

        void OnDied(GameObject killer)
        {
            if (Dead) return;
            Dead = true;
            Sfx.At(Prefix + "_death", transform.position + Vector3.up);
        }
    }
}
