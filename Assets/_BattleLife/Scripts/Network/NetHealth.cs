using BattleLife.Core;
using Unity.Netcode;
using UnityEngine;

namespace BattleLife.Network
{
    /// <summary>Host-authoritative health for any networked thing that can be hurt (players, zombies, bots).
    /// The host's <see cref="Health"/> is the truth; clients mirror it. Clients ask the host to apply their hits.</summary>
    public class NetHealth : NetworkBehaviour
    {
        readonly NetworkVariable<float> _current = new(100f);
        readonly NetworkVariable<float> _max = new(100f);
        readonly NetworkVariable<bool> _dead = new(false);

        Health _health;
        bool _dirty;

        public Health Health => _health ? _health : _health = GetComponent<Health>();

        public override void OnNetworkSpawn()
        {
            if (IsServer)
            {
                Push();
                Health.Damaged += _ => Push();
                Health.Died += _ => Push();
            }
            else
            {
                Health.IsReplica = true;
                Apply();
                // NGO calls OnValueChanged while it is still reading the message, so the other two values can be
                // stale at that moment (a new max read after the new health). Apply once the whole message is in.
                _current.OnValueChanged += (_, _) => _dirty = true;
                _max.OnValueChanged += (_, _) => _dirty = true;
                _dead.OnValueChanged += (_, _) => _dirty = true;
            }
        }

        void Update()
        {
            // Regen happens on the host; keep the copy current.
            if (IsServer && IsSpawned && Mathf.Abs(_current.Value - Health.Current) > 0.5f) Push();
            else if (_dirty && !IsServer) { _dirty = false; Apply(); }
        }

        void Push()
        {
            if (!IsServer || !IsSpawned) return;
            _current.Value = Health.Current;
            _max.Value = Health.max;
            _dead.Value = Health.IsDead;
        }

        void Apply() => Health.ApplyNetworkState(_current.Value, _max.Value, _dead.Value);

        /// A client hit this target: the host applies the damage, crediting the attacker.
        [Rpc(SendTo.Server)]
        public void RequestDamageRpc(float amount, NetworkObjectReference attacker, bool head)
        {
            GameObject src = attacker.TryGet(out var no) ? no.gameObject : null;
            DamageRouter.ApplyLocal(Health, Mathf.Min(amount, 500f), src, head);
        }
    }

    /// <summary>Routes a hit: applied directly on the host, sent as a request from clients.</summary>
    public static class DamageRouter
    {
        /// Damage actually applied, raised where the hit is decided (host / offline): attacker, target,
        /// amount after the overkill cap, head shot, killing hit. Damage numbers and kill feeds listen here;
        /// a remote client's player hears about its own hits through NetPlayer.DamageDealtRpc.
        public static event System.Action<GameObject, Health, float, bool, bool> Dealt;

        public static void Apply(Health target, float amount, GameObject attacker, bool head = false)
        {
            var nh = target ? target.GetComponent<NetHealth>() : null;
            if (nh && nh.IsSpawned && !nh.IsServer)
            {
                var attackerNo = attacker ? attacker.GetComponent<NetworkObject>() : null;
                nh.RequestDamageRpc(amount, attackerNo ? new NetworkObjectReference(attackerNo) : default, head);
                return;
            }
            ApplyLocal(target, amount, attacker, head);
        }

        /// Applies damage and credits damage/kills to the attacker's Combatant.
        public static void ApplyLocal(Health target, float amount, GameObject attacker, bool head = false)
        {
            if (!target || target.IsDead) return;
            float before = target.Current;
            // qa #9: credit the attacker when the hit lands, before Died runs: a killing hit can end the match inside
            // TakeDamage (Battle for Life's last kill), and the end screen and reward call read the kills right there.
            var c = attacker ? attacker.GetComponent<Combatant>() : null;
            System.Action<float, GameObject> credit = null;
            if (c) target.DamagedBy += credit = (dealtNow, _) => Credit(c, dealtNow, target.Current <= 0f);
            try { target.TakeDamage(amount, attacker); }
            finally { if (credit != null) target.DamagedBy -= credit; }
            float dealt = before - target.Current;
            if (dealt > 0f) Dealt?.Invoke(attacker, target, dealt, head, target.IsDead);
        }

        /// Adds a landed hit to the attacker's tally.
        public static void Credit(Combatant c, float dealt, bool killed)
        {
            if (!c || dealt <= 0f) return;
            c.damageDealt += dealt;
            if (killed) c.kills++;
        }
    }
}
