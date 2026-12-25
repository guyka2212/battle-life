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

        // Host: values for the network variables, written in OnNetworkSpawn (writing them before the spawn
        // logs "NetworkVariable is written to, but doesn't know its NetworkBehaviour yet").
        int _initType = -1; float _initHp = 1f;
        public void Init(int type, float hpScale) { _initType = type; _initHp = hpScale; }

        public override void OnNetworkSpawn()
        {
            if (IsServer && _initType >= 0) { Type.Value = _initType; HpScale.Value = _initHp; }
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
        void AttackRpc()
        {
            if (TryGetComponent<Audio.ZombieAudio>(out var a)) a.Swipe();
            Characters.CharacterAnimator.PlayZombieAttack(gameObject);
        }

        public override void OnNetworkDespawn()
        {
            if (!IsServer && !GetComponent<Health>().IsDead) NetZombieCount.Alive--;
        }
    }

    public static class NetZombieCount { public static int Alive; }
}
