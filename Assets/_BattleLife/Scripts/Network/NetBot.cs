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
        /// The bot's gun (host-written) so clients see the right model and hold.
        public readonly NetworkVariable<FixedString32Bytes> WeaponId = new();
        BotSoldier _bot;

        void Awake() => gameObject.GetOrAdd<Health>();

        int _initTeam = -1; string _initName;
        /// Host: set before Spawn; written into the network variables in OnNetworkSpawn.
        public void Init(int team, string botName) { _initTeam = team; _initName = botName; }

        public override void OnNetworkSpawn()
        {
            if (IsServer && _initTeam >= 0) { Team.Value = _initTeam; BotName.Value = _initName; }
            _bot = BotSoldier.Build(gameObject, Team.Value, BotName.Value.ToString(), WeaponCatalog.Get("wpn_pistol_m9"), IsServer);
            if (IsServer)
            {
                BattleMode.Instance?.Register(GetComponent<Combatant>());
                WeaponFire.Shot += OnShot;
            }
            else
            {
                GetComponent<Health>().Died += _ => Characters.CharacterAnimator.PlayDeath(gameObject);
                ShowWeapon(WeaponId.Value);
                WeaponId.OnValueChanged += (_, now) => ShowWeapon(now);
            }
        }

        public override void OnNetworkDespawn() => WeaponFire.Shot -= OnShot;

        void OnShot(GameObject shooter, Vector3 a, Vector3 b)
        {
            if (shooter == gameObject && IsSpawned) ShotRpc(a, b);
        }

        /// Host -> clients: the bot's shot (tracer, sound, flash, impact).
        [Rpc(SendTo.NotServer)]
        void ShotRpc(Vector3 a, Vector3 b)
        {
            Tracer.Spawn(a, b, WeaponFire.TracerColor);
            BattleLife.Fx.CombatFx.RemoteShot(gameObject, WeaponId.Value.ToString(), a, b);   // first: dual shot order
            if (TryGetComponent<Characters.CharacterAnimator>(out var ca)) ca.NotifyShot();
        }

        void ShowWeapon(FixedString32Bytes id)
        {
            if (!id.IsEmpty && TryGetComponent<Characters.CharacterAnimator>(out var ca)) ca.SetWeapon(id.ToString());
        }

        void Update()
        {
            if (!IsSpawned || !IsServer || !_bot || _bot.Weapon == null) return;
            var id = _bot.Weapon.Stats.id;
            if (WeaponId.Value.ToString() != id) WeaponId.Value = id;
        }
    }
}
