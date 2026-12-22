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
                _current.OnValueChanged += (_, _) => Apply();
                _dead.OnValueChanged += (_, _) => Apply();
            }
        }

        void Update()
        {
            // Regen happens on the host; keep the copy current.
            if (IsServer && IsSpawned && Mathf.Abs(_current.Value - Health.Current) > 0.5f) Push();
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
            target.TakeDamage(amount, attacker);
            float dealt = before - target.Current;
            if (dealt > 0f) Dealt?.Invoke(attacker, target, dealt, head, target.IsDead);
            var c = attacker ? attacker.GetComponent<Combatant>() : null;
            if (c && dealt > 0f)
            {
                c.damageDealt += dealt;
                if (target.IsDead) c.kills++;
            }
        }
    }
}
