using System;
using System.Collections.Generic;
using System.Linq;
using BattleLife.Network;
using UnityEngine;

namespace BattleLife.Weapons
{
    /// <summary>gp-10 (owner's decision 2026-12-22): a gun bought in the Shop is carried into Zombies, next to the
    /// pistol, as the player's starting gun. Battle for Life stays pistol-only. Ownership comes from the last
    /// profile the server sent; the choice is saved locally per player, so the backend needs no change.
    /// Offline, or before the profile loads, nothing is owned and the match starts with the pistol.</summary>
    public static class StartingGun
    {
        const string KeyPrefix = "bl.startgun.";
        static readonly List<string> _owned = new();
        static string _player = "local";

        /// Raised when the owned list or the choice changes (the Locker redraws).
        public static event Action Changed;

        /// Shop guns this player owns, from the last loaded profile; empty offline.
        public static IReadOnlyList<string> Owned => _owned;

        /// A gun the Shop sells (not the free pistol, not a skin).
        public static bool IsShopGun(string id)
        {
            var w = string.IsNullOrEmpty(id) ? null : WeaponCatalog.All.FirstOrDefault(s => s.id == id);
            return w != null && w.matchPrice > 0;
        }

        /// Call with every profile from the server: remembers which Shop guns this player owns.
        public static void Remember(IEnumerable<string> ownedItemIds, string playerKey)
        {
            _player = string.IsNullOrEmpty(playerKey) ? "local" : playerKey;
            _owned.Clear();
            if (ownedItemIds != null) _owned.AddRange(ownedItemIds.Where(IsShopGun).Distinct());
            Changed?.Invoke();
        }

        /// Forget ownership (sign-out, tests).
        public static void Clear() { _owned.Clear(); Changed?.Invoke(); }

        /// The saved choice for this player (may name a gun no longer owned; <see cref="Current"/> checks).
        public static string Choice => PlayerPrefs.GetString(KeyPrefix + _player, "") is { Length: > 0 } s ? s : null;

        /// Choose the starting gun; null goes back to the automatic pick. Refuses guns the player doesn't own.
        public static bool SetChoice(string weaponId)
        {
            if (weaponId != null && !_owned.Contains(weaponId)) return false;
            if (weaponId == null) PlayerPrefs.DeleteKey(KeyPrefix + _player); else PlayerPrefs.SetString(KeyPrefix + _player, weaponId);
            PlayerPrefs.Save();
            Changed?.Invoke();
            return true;
        }

        /// The gun this player starts Zombies with, or null for the pistol alone.
        public static string Current => Resolve(_owned, Choice);

        /// The starting gun for a mode: Zombies only. Battle for Life is pistol-only for fairness.
        public static string ForMode(GameMode mode) => mode == GameMode.Zombies ? Current : null;

        /// The chosen gun if it is owned; otherwise the most valuable owned Shop gun (the profile carries no
        /// purchase dates, so "most recently bought" can't be known); null when none is owned.
        public static string Resolve(IEnumerable<string> owned, string choice)
        {
            var guns = (owned ?? Enumerable.Empty<string>()).Where(IsShopGun).ToList();
            if (choice != null && guns.Contains(choice)) return choice;
            return guns.OrderByDescending(id => WeaponCatalog.Get(id).matchPrice).ThenBy(id => id).FirstOrDefault();
        }

        /// Co-op host: may this client be given this starting gun? Only a real Shop gun, only in Zombies, and
        /// only once per player per match. The host cannot see another player's profile, so it cannot prove
        /// ownership: it trusts the client's claim within these limits.
        public static bool HostAccepts(string weaponId, GameMode mode, ulong clientId, HashSet<ulong> alreadyGiven)
        {
            if (mode != GameMode.Zombies || !IsShopGun(weaponId) || alreadyGiven == null) return false;
            return alreadyGiven.Add(clientId);
        }
    }
}
