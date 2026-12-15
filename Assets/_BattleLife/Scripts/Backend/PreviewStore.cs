using System;
using System.Collections.Generic;
using System.Linq;

namespace BattleLife.Backend
{
    /// <summary>In-memory stand-in for the Cloud Code module, used only when <see cref="BackendService.Preview"/>
    /// is on. Follows the same rules as the server (GameLogic.cs) so the screens behave the same, but
    /// nothing is saved and the starting money and XP are made up. The catalog mirrors
    /// backend/turso/seed.sql; an EditMode test fails if the two drift apart.</summary>
    public static class PreviewStore
    {
        public const long StartMoney = 4000, StartXp = 4200;

        public sealed class Item
        {
            public string Id, Kind, Name, Rarity, WeaponId;
            public long? Price;
            public bool InShop;
        }

        static Item I(string id, string kind, string name, string rarity, long? price, bool inShop, string weapon = null) =>
            new() { Id = id, Kind = kind, Name = name, Rarity = rarity, Price = price, InShop = inShop, WeaponId = weapon };

        public static readonly List<Item> Catalog = new()
        {
            I("wpn_pistol_m9", "weapon", "M9 Sidearm", "common", 0, false),
            I("wpn_smg_wasp", "weapon", "Wasp SMG", "common", 1200, true),
            I("wpn_ar_vanguard", "weapon", "Vanguard AR", "rare", 2500, true),
            I("wpn_shotgun_breach", "weapon", "Breach Shotgun", "rare", 2200, true),
            I("wpn_sniper_longbow", "weapon", "Longbow Sniper", "epic", 4000, true),
            I("wpn_lmg_bulwark", "weapon", "Bulwark LMG", "epic", 4500, true),
            I("wpn_energy_arc", "weapon", "Arc Energy Rifle", "legendary", 7000, true),
            I("skin_char_recruit", "character_skin", "Recruit", "common", 0, false),
            I("skin_char_arctic", "character_skin", "Arctic", "common", 800, true),
            I("skin_char_desertops", "character_skin", "Desert Ops", "rare", 1500, true),
            I("skin_char_crimsonvanguard", "character_skin", "Crimson Vanguard", "epic", 3000, true),
            I("wskin_ar_carbon", "weapon_skin", "Carbon Weave", "rare", 900, true, "wpn_ar_vanguard"),
            I("wskin_ar_tiger", "weapon_skin", "Tiger Stripe", "epic", 1600, true, "wpn_ar_vanguard"),
            I("wskin_smg_neon", "weapon_skin", "Neon Pulse", "rare", 900, true, "wpn_smg_wasp"),
            I("wskin_sniper_arctic", "weapon_skin", "Arctic Camo", "rare", 900, true, "wpn_sniper_longbow"),
            I("skin_char_neoncyan", "character_skin", "Neon Cyan", "epic", null, false),
            I("fp_s1_ar_riftline", "weapon_skin", "Riftline", "epic", null, false, "wpn_ar_vanguard"),
            I("fp_s1_tp_azure", "teleport_effect", "Azure Ripple", "rare", null, false),
            I("fp_s1_banner_survivor", "banner", "Survivor Banner", "common", null, false),
            I("fp_s1_smg_ember", "weapon_skin", "Ember Wasp", "epic", null, false, "wpn_smg_wasp"),
            I("skin_char_apexwarden", "character_skin", "Apex Warden", "legendary", null, false),
        };

        public const string SeasonName = "Season 1: Blue Shift", SeasonEnds = "2027-03-15";
        public static readonly (int tier, long xp, string item)[] Tiers =
        {
            (1, 500, "fp_s1_banner_survivor"), (2, 1500, "fp_s1_tp_azure"), (3, 3500, "fp_s1_smg_ember"),
            (4, 6500, "fp_s1_ar_riftline"), (5, 10500, "skin_char_neoncyan"), (6, 16000, "skin_char_apexwarden"),
        };

        static long _money = StartMoney, _xp = StartXp;
        static string _equipped = "skin_char_recruit";
        static readonly SortedSet<string> _owned = new() { "wpn_pistol_m9", "skin_char_recruit" };
        static readonly SortedSet<int> _claimed = new();

        public static void Reset()
        {
            _money = StartMoney; _xp = StartXp; _equipped = "skin_char_recruit";
            _owned.Clear(); _owned.Add("wpn_pistol_m9"); _owned.Add("skin_char_recruit");
            _claimed.Clear();
        }

        static Item Find(string id) => Catalog.FirstOrDefault(i => i.Id == id);
        static string Arg(Dictionary<string, object> a, string k) => a != null && a.TryGetValue(k, out var v) ? Convert.ToString(v) : null;

        public static T Call<T>(string fn, Dictionary<string, object> args)
        {
            object r = fn switch
            {
                "GetProfile" => new Profile { Name = "Preview", Money = _money, FightPassXp = _xp, OwnedItemIds = _owned.ToList(), ClaimedTiers = _claimed.ToList(), EquippedSkin = _equipped },
                "GetShop" => Catalog.Where(i => i.InShop && i.Price != null).OrderBy(i => i.Kind, StringComparer.Ordinal).ThenBy(i => i.Price).ThenBy(i => i.Id, StringComparer.Ordinal)
                    .Select(i => new ShopItem { Id = i.Id, Kind = i.Kind, Name = i.Name, Rarity = i.Rarity, Price = i.Price.Value, WeaponId = i.WeaponId }).ToList(),
                "BuyItem" => Buy(Arg(args, "itemId")),
                "EquipSkin" => Equip(Arg(args, "itemId")),
                "GetFightPass" => Pass(),
                "ClaimFightPassTier" => Claim(int.Parse(Arg(args, "tier") ?? "0")),
                "StartMatch" => new MatchTicket { RunId = "preview", Mode = Arg(args, "mode") },
                "EndZombiesRun" or "EndBattleMatch" => new RewardResult { Success = false, Message = "Preview mode - rewards are not saved", Money = _money, FightPassXp = _xp },
                _ => throw new InvalidOperationException("Unknown function " + fn),
            };
            return (T)r;
        }

        static BuyResult Result(string fail, string ok) => new() { Success = fail == null, Message = fail ?? ok, Money = _money };

        static BuyResult Buy(string id)
        {
            var item = Find(id);
            if (item == null || !item.InShop || item.Price == null) return Result("Item not for sale", null);
            if (_owned.Contains(id)) return Result("Already owned", null);
            if (_money < item.Price) return Result("Not enough money", null);
            _money -= item.Price.Value;
            _owned.Add(id);
            return Result(null, "Purchased");
        }

        static BuyResult Equip(string id)
        {
            if (!_owned.Contains(id) || Find(id)?.Kind != "character_skin") return Result("You don't own that skin", null);
            _equipped = id;
            return Result(null, "Equipped");
        }

        static FightPass Pass() => new()
        {
            SeasonId = 1, SeasonName = SeasonName, Ends = SeasonEnds, Xp = _xp,
            Tiers = Tiers.Select(t =>
            {
                var it = Find(t.item);
                return new FightPassTier { Tier = t.tier, XpRequired = t.xp, ItemId = t.item, ItemName = it.Name, Kind = it.Kind, Rarity = it.Rarity, Claimed = _claimed.Contains(t.tier), Unlocked = _xp >= t.xp };
            }).ToList(),
        };

        static BuyResult Claim(int tier)
        {
            var t = Tiers.FirstOrDefault(x => x.tier == tier);
            if (t.item == null || _xp < t.xp) return Result("Tier locked", null);
            if (!_claimed.Add(tier)) return Result("Already claimed", null);
            _owned.Add(t.item);
            return Result(null, "Claimed");
        }

        /// Preview only: pretend a match was played so locked tiers can be tried.
        public static void AddXp(long xp) => _xp += xp;
    }
}
