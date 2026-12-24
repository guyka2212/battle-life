using System.Collections.Generic;
using UnityEngine;

namespace BattleLife.Weapons
{
    public enum GunHand { Right, Left }

    /// The M9 carried as a pair (owner, 2026-12-24): one gun per hand, shots alternate right, left. Balance is the
    /// single M9's (same id, damage, fire rate, 12 shared rounds counted 6 + 6, reload, spread, price): only the
    /// visuals and which gun a shot leaves from change. Every socket and clip name md delivers lives here.
    public static class DualPistol
    {
        public const string WeaponId = "wpn_pistol_m9";
        public const string HudName = "Dual M9";

        // ---- md's names (working names agreed with md; change here only) ----
        /// First-person arms: the left gun's socket and the left magazine bone.
        public const string FpSocketL = "Socket_Weapon_L", FpMagL = "Prop_Mag_L";
        /// Soldier: the left hand's pistol hold socket, then the generic left weapon socket.
        public const string HoldSocketL = "Socket_Weapon_L_Pistol", HoldSocketLFallback = "Socket_Weapon_L";
        /// Per-hand fire clips; without them today's single A_Soldier_PistolFire / A_FP_Pistol_Fire play for both.
        public const string TpFireR = "A_Soldier_PistolFire_R", TpFireL = "A_Soldier_PistolFire_L";
        public const string FpFireR = "A_FP_Pistol_Fire_R", FpFireL = "A_FP_Pistol_Fire_L";

        // ---- the switch ----
        public enum Mode { Auto, On, Off }
        /// Two halves, switched on separately in Auto (coordinator, 2026-12-24):
        /// - third person (<see cref="Enabled"/>, <see cref="IsDual"/>): bodies, shot order, remote fx, closed glove. On as
        ///   soon as the soldier's pistol set has md's left-hand fire clip: md's pistol clips are two-gun poses, so a single
        ///   pistol on them would leave an empty left fist.
        /// - first person (<see cref="ViewEnabled"/>, <see cref="IsDualView"/>): the view model, HUD / store names and the
        ///   Shop / Locker preview (text and picture agree). On when the arms also have Socket_Weapon_L.
        /// On: force both (captures, tests, QA preview). Off: always one pistol.
        public static Mode Switch = Mode.Auto;
        /// Third-person half delivered (default: the soldier's pistol set has A_Soldier_PistolFire_L).
        public static System.Func<bool> ClipsDelivered;
        /// First-person half delivered (default: the arms have Socket_Weapon_L).
        public static System.Func<bool> ArmsDelivered;

        public static bool Enabled => Switch switch
        {
            Mode.On => true,
            Mode.Off => false,
            _ => ClipsDelivered != null ? ClipsDelivered() : SoldierDelivered(Lobby.LobbyAssets.Load()),
        };

        public static bool ViewEnabled => Switch switch
        {
            Mode.On => true,
            Mode.Off => false,
            _ => Enabled && (ArmsDelivered != null ? ArmsDelivered() : ArmsHaveLeftSocket(WeaponViews.Load())),
        };

        /// The soldier's half: the pistol set has md's left-hand fire clip.
        public static bool SoldierDelivered(Lobby.LobbyAssets a)
        {
            if (!a || a.soldierSets == null) return false;
            var s = System.Array.Find(a.soldierSets, x => x.set == "Pistol");
            return s != null && s.fireL;
        }

        /// Both deliveries present: third person (left fire clip) and first person (left socket on the arms).
        public static bool Delivered(Lobby.LobbyAssets a, WeaponViews v) => SoldierDelivered(a) && ArmsHaveLeftSocket(v);

        static GameObject _armsChecked; static bool _armsLeft;
        public static bool ArmsHaveLeftSocket(WeaponViews v)
        {
            if (!v || !v.arms) return false;
            if (_armsChecked != v.arms)
            {
                _armsChecked = v.arms;
                _armsLeft = System.Array.Exists(v.arms.GetComponentsInChildren<Transform>(true), t => t.name == FpSocketL);
            }
            return _armsLeft;
        }

        /// Third person: the body holds the pair and shots alternate right, left.
        public static bool IsDual(string weaponId) => weaponId == WeaponId && Enabled;
        /// First person, HUD, store and previews: the pair is shown and named.
        public static bool IsDualView(string weaponId) => weaponId == WeaponId && ViewEnabled;

        /// Client-side name: "Dual M9" when the pair is shown in first person, the catalogue / backend name otherwise.
        public static string DisplayName(string weaponId, string name) => IsDualView(weaponId) ? HudName : name;

        /// The hand a first-person shot's flash, tracer and brass use: a view showing one pistol uses that gun for
        /// left-hand shots too (the body alternates, the view model can't).
        public static GunHand ViewHand(GunHand hand, bool viewHasLeftGun) => viewHasLeftGun ? hand : GunHand.Right;

        // ---- which gun fires: derived from the shot order, the same rule on every machine ----

        /// A pause this long (the reload time) starts the pair again from the right gun. The owner and the others
        /// see the same shots with the same gaps, so they agree without any extra network data.
        public const float ResetGap = 1.3f;

        public struct OrderState { public string weapon; public float last; public int count; }

        /// The hand of the next shot and the state after it. Pure: tests and every machine share it.
        public static GunHand Step(ref OrderState s, string weaponId, float now)
        {
            if (s.weapon != weaponId || now - s.last >= ResetGap || s.count < 0) s.count = 0;
            var hand = s.count % 2 == 0 ? GunHand.Right : GunHand.Left;
            s.weapon = weaponId; s.last = now; s.count++;
            return hand;
        }

        static readonly Dictionary<GameObject, OrderState> Orders = new();
        static readonly Dictionary<GameObject, GunHand> LastHands = new();

        /// What the shooter's next shot would use (no state change): pick the muzzle before firing.
        public static GunHand Peek(GameObject shooter, string weaponId, float now)
        {
            if (!shooter || !IsDual(weaponId)) return GunHand.Right;
            var s = Orders.TryGetValue(shooter, out var o) ? o : default;
            return Step(ref s, weaponId, now);
        }

        /// One shot happened: advances the order (once per trigger pull, on the machine that shows it).
        public static GunHand Advance(GameObject shooter, string weaponId, float now)
        {
            if (!shooter || !IsDual(weaponId)) { if (shooter) LastHands[shooter] = GunHand.Right; return GunHand.Right; }
            if (Orders.Count > 512) { Orders.Clear(); LastHands.Clear(); }
            var s = Orders.TryGetValue(shooter, out var o) ? o : default;
            var hand = Step(ref s, weaponId, now);
            Orders[shooter] = s;
            LastHands[shooter] = hand;
            return hand;
        }

        /// The hand of the shooter's latest shot (Right when unknown or single).
        public static GunHand Last(GameObject shooter) =>
            shooter && LastHands.TryGetValue(shooter, out var h) ? h : GunHand.Right;

        public static void Forget(GameObject shooter)
        {
            if (!shooter) return;
            Orders.Remove(shooter); LastHands.Remove(shooter);
        }

        /// Shop / Locker preview: where the left gun of the pair sits relative to the right one (gun space, metres).
        public static readonly Vector3 PreviewOffset = new(-0.06f, -0.07f, -0.05f);

        /// Pistol brass goes outward: the right gun's to the right, the left gun's to the left.
        public static float EjectSide(GunHand hand) => hand == GunHand.Left ? -1f : 1f;

        // ---- stop-gap left hold (before md's sockets): the right socket mirrored onto the left hand ----

        /// Mirrors a pose across the body's YZ plane (x flips): position and rotation of the right socket in the
        /// right hand's frame become the left socket in the left hand's frame for a mirrored skeleton.
        public static void MirrorX(Vector3 pos, Quaternion rot, out Vector3 mPos, out Quaternion mRot)
        {
            mPos = new Vector3(-pos.x, pos.y, pos.z);
            mRot = new Quaternion(rot.x, -rot.y, -rot.z, rot.w);
        }
    }
}
