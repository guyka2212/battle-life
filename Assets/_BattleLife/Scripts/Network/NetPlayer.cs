using System.Linq;
using BattleLife.BattleRoyale;
using BattleLife.Core;
using BattleLife.UI;
using BattleLife.Weapons;
using BattleLife.Zombies;
using Unity.Collections;
using Unity.Netcode;
using UnityEngine;

namespace BattleLife.Network
{
    /// <summary>A human player in a networked match. The owner gets the full controllable player
    /// (motor, camera, guns, teleport); everyone else sees a hittable avatar. Position is owner-authoritative,
    /// health is host-authoritative (NetHealth).</summary>
    public class NetPlayer : NetworkBehaviour
    {
        public readonly NetworkVariable<int> Team = new();
        public readonly NetworkVariable<FixedString32Bytes> DisplayName = new();
        /// Battle for Life: this player's team points, written by the host.
        public readonly NetworkVariable<int> TeamPoints = new();

        public static NetPlayer Local { get; private set; }
        public Combatant Combatant { get; private set; }

        void Awake()
        {
            gameObject.GetOrAdd<Health>();
            Combatant = gameObject.GetOrAdd<Combatant>();
        }

        public override void OnNetworkSpawn()
        {
            Combatant.team = Team.Value;
            Combatant.displayName = DisplayName.Value.ToString();
            name = "NetPlayer_" + Combatant.displayName;

            if (IsOwner)
            {
                Local = this;
                GrayboxBuilder.SetupLocalPlayer(gameObject, Team.Value, Combatant.displayName);
                WeaponFire.Shot += OnLocalShot;
                foreach (var hud in FindObjectsByType<GameHud>()) hud.Bind(gameObject);
                ZombiesMode.Instance?.BindLocalPlayer(gameObject);
            }
            else
            {
                GrayboxBuilder.SetupRemotePlayer(gameObject, Team.Value == (Local ? Local.Team.Value : 0)
                    ? new Color(0.3f, 0.8f, 0.5f) : BotSoldier.TeamColor(Team.Value));
            }
            if (IsServer) BattleMode.Instance?.Register(Combatant);
        }

        public override void OnNetworkDespawn()
        {
            if (IsOwner) WeaponFire.Shot -= OnLocalShot;
            if (Local == this) Local = null;
        }

        void OnLocalShot(GameObject shooter, Vector3 a, Vector3 b)
        {
            if (shooter == gameObject) ShotRpc(a, b);
        }

        [Rpc(SendTo.NotOwner)]
        void ShotRpc(Vector3 a, Vector3 b) => Tracer.Spawn(a, b, WeaponFire.TracerColor);

        /// Host -> owner: money / kill credit for a zombie this player killed.
        [Rpc(SendTo.Owner)]
        public void ZombieRewardRpc(int money) => ZombiesMode.Instance?.AddLocalReward(money);

        /// Host -> owner: teleport (respawn at the start of a stage).
        [Rpc(SendTo.Owner)]
        public void RespawnRpc(Vector3 at)
        {
            var cc = GetComponent<CharacterController>();
            if (cc) cc.enabled = false;
            transform.position = at;
            if (cc) cc.enabled = true;
        }
    
        // ---------------- Battle for Life ----------------

        [Rpc(SendTo.Owner)]
        public void EliminatedRpc(int placement, int playersLeft)
            => BattleMode.Instance?.LocalPlayerOut?.Invoke(Combatant, placement, playersLeft);

        [Rpc(SendTo.Server)]
        public void BuyOfferRpc(FixedString32Bytes weaponId)
        {
            var stats = WeaponCatalog.All.FirstOrDefault(w => w.id == weaponId.ToString());
            if (stats != null) BattleMode.Instance?.TryBuyOffer(Combatant, stats);
        }

        [Rpc(SendTo.Owner)]
        public void GiveWeaponRpc(FixedString32Bytes weaponId)
        {
            var stats = WeaponCatalog.All.FirstOrDefault(w => w.id == weaponId.ToString());
            if (stats != null && TryGetComponent<WeaponHolder>(out var holder)) holder.Give(stats);
        }

        [Rpc(SendTo.Server)]
        public void RequestCrateRpc(int index) => LootCrate.ServerOpen(index, gameObject);
    }
}
