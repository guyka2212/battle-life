using BattleLife.BattleRoyale;
using BattleLife.Core;
using BattleLife.Weapons;
using Unity.Collections;
using Unity.Netcode;
using UnityEngine;

namespace BattleLife.Network
{
    /// <summary>Battle for Life bot in a party match: the host runs BotSoldier, clients see a hittable copy.</summary>
    public class NetBot : NetworkBehaviour
    {
        public readonly NetworkVariable<int> Team = new();
        public readonly NetworkVariable<FixedString32Bytes> BotName = new();

        void Awake() => gameObject.GetOrAdd<Health>();

        public override void OnNetworkSpawn()
        {
            BotSoldier.Build(gameObject, Team.Value, BotName.Value.ToString(), WeaponCatalog.Get("wpn_pistol_m9"), IsServer);
            if (IsServer) BattleMode.Instance?.Register(GetComponent<Combatant>());
            else GetComponent<Health>().Died += _ =>
            {
                foreach (var c in GetComponentsInChildren<Collider>()) c.enabled = false;
                transform.Rotate(80f, 0, 0);
            };
        }
    }
}
