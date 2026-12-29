using System.Linq;
using BattleLife.BattleRoyale;
using BattleLife.Characters;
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
        /// The owner's equipped character skin, so everyone sees it.
        public readonly NetworkVariable<FixedString32Bytes> Skin = new(default, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Owner);
        /// Owner's pose for the others' copy: crouch / slide / aim flags and look pitch (CharacterAnimMath.PackState).
        public readonly NetworkVariable<ushort> AnimState = new(CharacterAnimMath.PackState(0, 0f), NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Owner);

        /// The owner's gun in hand, so the others see the right model and hold.
        public readonly NetworkVariable<FixedString32Bytes> WeaponId = new(default, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Owner);

        /// The owner is rolling (its synced roll flag; read on the host for the giant's shockwave dodge). The flag
        /// counts for a moment after it drops, so the trip from client to host does not cost a well-timed roll.
        public bool IsRolling => RollFlag || Time.time - _rollSeenAt < RollGrace;

        public const float RollGrace = 0.15f;
        float _rollSeenAt = -10f;

        bool RollFlag
        {
            get
            {
                CharacterAnimMath.UnpackState(AnimState.Value, out int flags, out _);
                return (flags & CharacterAnimMath.FlagRoll) != 0;
            }
        }

        CharacterAnimator _avatar;
        bool _wasRolling;
        WeaponHolder _holder;
        LocalPlayerAnimation _localAnim;

        public static NetPlayer Local { get; private set; }
        public Combatant Combatant { get; private set; }

        void Awake()
        {
            gameObject.GetOrAdd<Health>();
            Combatant = gameObject.GetOrAdd<Combatant>();
        }

        int _initTeam = -1; string _initName;
        /// Host: set before Spawn; written into the network variables in OnNetworkSpawn.
        public void Init(int team, string displayName) { _initTeam = team; _initName = displayName; }

        public override void OnNetworkSpawn()
        {
            if (IsServer && _initTeam >= 0) { Team.Value = _initTeam; DisplayName.Value = _initName; }
            Combatant.team = Team.Value;
            Combatant.displayName = DisplayName.Value.ToString();
            name = "NetPlayer_" + Combatant.displayName;

            if (IsOwner)
            {
                Local = this;
                Skin.Value = NetBootstrap.LocalSkin;
                GrayboxBuilder.SetupLocalPlayer(gameObject, Team.Value, Combatant.displayName);
                _localAnim = GetComponent<LocalPlayerAnimation>();
                _holder = GetComponent<WeaponHolder>();
                WeaponFire.Shot += OnLocalShot;
                if (TryGetComponent<BattleLife.Player.BlinkTeleport>(out var blink)) blink.Teleported += OnLocalTeleport;
                // The HUD and the mode may be made before or after this spawn: they bind through the slot.
                ZombiesMode.Instance?.BindLocalPlayer(gameObject);
                LocalPlayerSlot.Set(gameObject);
            }
            else
            {
                _avatar = GrayboxBuilder.SetupRemotePlayer(gameObject, Team.Value == (Local ? Local.Team.Value : 0)
                    ? new Color(0.3f, 0.8f, 0.5f) : BotSoldier.TeamColor(Team.Value), SkinOrDefault(Skin.Value));
                Skin.OnValueChanged += (_, now) => { if (_avatar) _avatar.SetSkin(SkinOrDefault(now)); };
                if (_avatar)
                {
                    _avatar.SetTeam(Team.Value);
                    if (!WeaponId.Value.IsEmpty) _avatar.SetWeapon(WeaponId.Value.ToString());
                }
                WeaponId.OnValueChanged += (_, now) => { if (_avatar && !now.IsEmpty) _avatar.SetWeapon(now.ToString()); };
            }
            if (IsServer)
            {
                BattleMode.Instance?.Register(Combatant);
                if (!IsOwner) DamageRouter.Dealt += OnServerDealt;   // a client's hits, confirmed back to that client
            }
        }

        /// Host: this (remote) player's hit was applied; tell only its owner what it really did.
        void OnServerDealt(GameObject attacker, Health target, float dealt, bool head, bool killed)
        {
            if (attacker != gameObject || !target || target.gameObject == gameObject || !IsSpawned) return;
            var no = target.GetComponentInParent<NetworkObject>();
            if (!no || !no.IsSpawned) return;
            DamageDealtRpc(new NetworkObjectReference(no), dealt, head, killed);
        }

        /// Owner: the host confirmed damage you dealt (after head shot, upgrades, falloff and the overkill cap).
        [Rpc(SendTo.Owner)]
        void DamageDealtRpc(NetworkObjectReference target, float dealt, bool head, bool killed)
        {
            if (target.TryGet(out var no) && no.TryGetComponent<Health>(out var h))
                BattleLife.Fx.DamageNumbers.Confirmed(h, dealt, head, killed);
        }

        static string SkinOrDefault(FixedString32Bytes s) => s.IsEmpty ? "skin_char_recruit" : s.ToString();

        void Update()
        {
            if (!IsSpawned) return;
            if (IsOwner)
            {
                if (_localAnim && AnimState.Value != _localAnim.PackedState) AnimState.Value = _localAnim.PackedState;
                var wid = _holder ? _holder.Active?.Stats.id : null;
                if (wid != null && WeaponId.Value.ToString() != wid) WeaponId.Value = wid;
            }
            else
            {
                if (RollFlag) _rollSeenAt = Time.time;
            }
            if (!IsOwner && _avatar)
            {
                CharacterAnimMath.UnpackState(AnimState.Value, out int flags, out float pitch);
                _avatar.Crouch = (flags & CharacterAnimMath.FlagCrouch) != 0 ? 1f : 0f;
                _avatar.Slide = (flags & CharacterAnimMath.FlagSlide) != 0 ? 1f : 0f;
                _avatar.Aiming = (flags & CharacterAnimMath.FlagAim) != 0;
                // The roll clip starts when the owner's roll flag rises (it stays up for the motor's 0.45 s roll).
                bool roll = (flags & CharacterAnimMath.FlagRoll) != 0;
                if (CharacterAnimMath.RollStarted(_wasRolling, roll)) _avatar.RollStart = Time.time;
                _wasRolling = roll;
                _avatar.Pitch = pitch;
            }
        }

        public override void OnNetworkDespawn()
        {
            DamageRouter.Dealt -= OnServerDealt;
            if (IsOwner)
            {
                WeaponFire.Shot -= OnLocalShot;
                if (TryGetComponent<BattleLife.Player.BlinkTeleport>(out var blink)) blink.Teleported -= OnLocalTeleport;
            }
            if (Local == this) { Local = null; LocalPlayerSlot.Clear(gameObject); }
        }

        void OnLocalShot(GameObject shooter, Vector3 a, Vector3 b)
        {
            if (shooter == gameObject) ShotRpc(a, b);
        }

        [Rpc(SendTo.NotOwner)]
        void ShotRpc(Vector3 a, Vector3 b)
        {
            Tracer.Spawn(a, b, WeaponFire.TracerColor);
            // Sound, muzzle flash and impact for the others' copy: weapon from WeaponId, impact from the end point.
            // First: it advances the dual pistols' shot order, which the body's fire clip then reads.
            BattleLife.Fx.CombatFx.RemoteShot(gameObject, WeaponId.Value.ToString(), a, b);
            if (_avatar) _avatar.NotifyShot();
        }

        void OnLocalTeleport(Vector3 from, Vector3 to) => TeleportRpc(from, to);

        /// Owner -> others: rings, dissolve and whoosh where the blink started and ended (rare, 24 bytes).
        [Rpc(SendTo.NotOwner)]
        void TeleportRpc(Vector3 from, Vector3 to) => BattleLife.Fx.CombatFx.RemoteTeleport(gameObject, from, to);

        /// Host -> owner: money / kill credit for a zombie this player killed.
        [Rpc(SendTo.Owner)]
        public void ZombieRewardRpc(int money) => ZombiesMode.Instance?.AddLocalReward(money);

        /// Host -> owner: the boss reward (every player), with his name for the kill feed.
        [Rpc(SendTo.Owner)]
        public void BossRewardRpc(int money, Unity.Collections.FixedString64Bytes name) => ZombiesMode.Instance?.AddLocalReward(money, name.ToString());

        /// Host -> owner: money with no kill (the debug start money).
        [Rpc(SendTo.Owner)]
        public void GrantMoneyRpc(int money) => ZombiesMode.Instance?.AddMoney(money);

        /// The host's Brood charge threw this player aside: the owner's motor moves them.
        [Rpc(SendTo.Owner)]
        public void ShoveRpc(Vector3 velocity, float seconds)
        {
            if (TryGetComponent<BattleLife.Player.PlayerMotor>(out var m)) m.Shove(velocity, seconds);
        }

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

        /// gp-10: the owner asks for its Zombies starting gun; the host gives it once, if it is a Shop gun.
        [Rpc(SendTo.Server)]
        public void StartingGunRpc(FixedString32Bytes weaponId, RpcParams rpc = default)
        {
            if (rpc.Receive.SenderClientId != OwnerClientId) return;
            var zm = ZombiesMode.Instance;
            if (zm && StartingGun.HostAccepts(weaponId.ToString(), MatchConfig.Mode, OwnerClientId, zm.StartingGunsGiven))
                GiveWeaponRpc(weaponId);
            else Debug.LogWarning($"[Net] starting gun '{weaponId}' refused for client {OwnerClientId}");
        }

        [Rpc(SendTo.Server)]
        public void RequestCrateRpc(int index) => LootCrate.ServerOpen(index, gameObject);
    }
}
