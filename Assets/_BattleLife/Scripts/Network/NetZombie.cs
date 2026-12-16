using BattleLife.Core;
using BattleLife.Zombies;
using Unity.Netcode;
using UnityEngine;

namespace BattleLife.Network
{
    /// <summary>Zombie in a co-op match: the host runs the AI (NavMesh), clients get a visual copy
    /// that can be shot (hits go to the host through NetHealth).</summary>
    public class NetZombie : NetworkBehaviour
    {
        public readonly NetworkVariable<int> Type = new();
        public readonly NetworkVariable<float> HpScale = new(1f);

        void Awake() => gameObject.GetOrAdd<Health>();

        public override void OnNetworkSpawn()
        {
            ZombieAI.Build(gameObject, (ZombieType)Type.Value, HpScale.Value, IsServer, VariantFor((ZombieType)Type.Value, NetworkObjectId));
            if (!IsServer)
            {
                NetZombieCount.Alive++;
                GetComponent<Health>().Died += _ => { NetZombieCount.Alive--; ZombieAI.PlayDeath(gameObject); };
            }
        }

        /// Same look on every client: picked from the zombie's NetworkObjectId.
        public static int VariantFor(ZombieType type, ulong networkObjectId)
        {
            var a = BattleLife.Lobby.LobbyAssets.Load();
            if (a == null) return 0;
            int i = System.Array.FindIndex(a.zombies, z => z && z.name.EndsWith(type.ToString()));
            return BattleLife.Lobby.LobbyAssets.PickVariant(networkObjectId, a.ZombieVariantCount(i));
        }

        void OnEnable() => ZombieAI.Attacked += OnAttacked;
        void OnDisable() => ZombieAI.Attacked -= OnAttacked;

        void OnAttacked(ZombieAI z)
        {
            if (IsServer && IsSpawned && z && z.gameObject == gameObject) AttackRpc();
        }

        /// Host -> clients: the swipe (no payload; everything else about a zombie is already synced).
        [Rpc(SendTo.NotServer)]
        void AttackRpc() { if (TryGetComponent<Audio.ZombieAudio>(out var a)) a.Swipe(); }

        public override void OnNetworkDespawn()
        {
            if (!IsServer && !GetComponent<Health>().IsDead) NetZombieCount.Alive--;
        }
    }

    public static class NetZombieCount { public static int Alive; }
}
