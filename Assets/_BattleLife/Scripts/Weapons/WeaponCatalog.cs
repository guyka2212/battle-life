using System;
using System.Collections.Generic;
using System.Linq;

namespace BattleLife.Weapons
{
    [Serializable]
    public class WeaponStats
    {
        public string id;          // matches Turso items.id
        public string name;
        public int tier;           // 1 (weak) .. 5 (best) - used for Battle for Life upgrade offers
        public int matchPrice;     // in-match cost (zombies money / battle points)
        public float damage;
        public float roundsPerMinute;
        public int magazine;
        public float reloadSeconds;
        public float spreadDegrees;
        public int pellets = 1;
        public float range = 150f;
        public float recoil = 0.8f;
        public bool automatic;
    }

    public static class WeaponCatalog
    {
        public static readonly IReadOnlyList<WeaponStats> All = new List<WeaponStats>
        {
            new() { id = "wpn_pistol_m9",      name = "M9 Sidearm",       tier = 1, matchPrice = 0,    damage = 22, roundsPerMinute = 380, magazine = 12, reloadSeconds = 1.3f, spreadDegrees = 0.6f, recoil = 1.2f },
            new() { id = "wpn_smg_wasp",       name = "Wasp SMG",         tier = 2, matchPrice = 1000, damage = 16, roundsPerMinute = 900, magazine = 32, reloadSeconds = 1.8f, spreadDegrees = 1.6f, recoil = 0.5f, automatic = true },
            new() { id = "wpn_shotgun_breach", name = "Breach Shotgun",   tier = 2, matchPrice = 1200, damage = 12, roundsPerMinute = 80,  magazine = 6,  reloadSeconds = 2.6f, spreadDegrees = 5f, pellets = 9, range = 35f, recoil = 4f },
            new() { id = "wpn_ar_vanguard",    name = "Vanguard AR",      tier = 3, matchPrice = 2000, damage = 26, roundsPerMinute = 650, magazine = 30, reloadSeconds = 2.1f, spreadDegrees = 0.9f, recoil = 0.8f, automatic = true },
            new() { id = "wpn_lmg_bulwark",    name = "Bulwark LMG",      tier = 4, matchPrice = 3200, damage = 30, roundsPerMinute = 700, magazine = 80, reloadSeconds = 4.2f, spreadDegrees = 1.8f, recoil = 0.9f, automatic = true },
            new() { id = "wpn_sniper_longbow", name = "Longbow Sniper",   tier = 4, matchPrice = 3000, damage = 120, roundsPerMinute = 45, magazine = 5,  reloadSeconds = 3.0f, spreadDegrees = 0.05f, range = 400f, recoil = 6f },
            new() { id = "wpn_energy_arc",     name = "Arc Energy Rifle", tier = 5, matchPrice = 4500, damage = 42, roundsPerMinute = 520, magazine = 36, reloadSeconds = 2.4f, spreadDegrees = 0.5f, recoil = 0.6f, automatic = true },
        };

        public static WeaponStats Get(string id) => All.First(w => w.id == id);

        /// Upgrade cost in zombies mode for going from <paramref name="level"/> to level+1.
        public static int UpgradeCost(int level) => 500 * (level + 1) * (level + 1);

        /// Battle for Life "G" menu: up to 3 guns better than the current tier that the points can pay for.
        public static List<WeaponStats> BattleOffers(int points, int currentTier, Random rng)
        {
            var affordable = All.Where(w => w.tier > currentTier && w.matchPrice <= points).ToList();
            if (affordable.Count == 0) // nothing better affordable: show best affordable sidegrades
                affordable = All.Where(w => w.tier >= currentTier && w.matchPrice <= points && w.matchPrice > 0).ToList();
            return affordable.OrderBy(_ => rng.Next()).Take(3).OrderBy(w => w.tier).ToList();
        }
    }

    /// A weapon the player is carrying: stats + upgrade level + ammo.
    public class WeaponInstance
    {
        public readonly WeaponStats Stats;
        public int Level;
        public int Ammo;

        public WeaponInstance(WeaponStats stats) { Stats = stats; Ammo = MagazineSize; }

        public float Damage => Stats.damage * (1f + 0.3f * Level);
        public int MagazineSize => Stats.magazine + (int)(Stats.magazine * 0.2f * Level);
        public float FireInterval => 60f / Stats.roundsPerMinute;
        public float ReloadSeconds => Stats.reloadSeconds * (1f - 0.08f * Level);
    }
}
