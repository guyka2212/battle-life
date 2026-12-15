using BattleLife.BattleRoyale;
using Unity.Collections;
using Unity.Netcode;
using UnityEngine;

namespace BattleLife.Network
{
    /// <summary>Match-wide state every client shows (zombies stage, run over...). Written by the host only.</summary>
    public class NetMatchState : NetworkBehaviour
    {
        public static NetMatchState Instance { get; private set; }

        public readonly NetworkVariable<int> Stage = new();
        public readonly NetworkVariable<int> ZombiesLeft = new();
        public readonly NetworkVariable<float> NextStageIn = new();
        public readonly NetworkVariable<bool> RunOver = new();

        // Battle for Life
        public readonly NetworkVariable<Vector2> ZoneCenter = new();
        public readonly NetworkVariable<float> ZoneRadius = new();
        public readonly NetworkVariable<Vector2> NextCenter = new();
        public readonly NetworkVariable<float> NextRadius = new();
        public readonly NetworkVariable<int> Phase = new();
        public readonly NetworkVariable<bool> Shrinking = new();
        public readonly NetworkVariable<float> PhaseTimer = new();
        public readonly NetworkVariable<int> Alive = new();
        public readonly NetworkVariable<int> TeamsAlive = new();
        public readonly NetworkVariable<int> TotalPlayers = new();
        public readonly NetworkVariable<float> GraceLeft = new();
        public readonly NetworkVariable<bool> MatchOver = new();

        [Rpc(SendTo.NotServer)]
        public void KillFeedRpc(FixedString128Bytes text) => BattleMode.Instance?.KillFeed?.Invoke(text.ToString());

        [Rpc(SendTo.NotServer)]
        public void CrateOpenedRpc(int index) => LootCrate.MarkOpened(index);

        public override void OnNetworkSpawn() => Instance = this;
        public override void OnNetworkDespawn() { if (Instance == this) Instance = null; }
    }
}
