using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using BattleLife.Backend;
using BattleLife.Weapons;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    public class StoreTests
    {
        static string Seed => File.ReadAllText(Path.Combine(Application.dataPath, "..", "backend", "turso", "seed.sql"));

        /// (id, kind, name, rarity, price-or-null, in_shop) rows of the items INSERT in seed.sql.
        static List<(string id, string kind, string name, string rarity, string price, string inShop)> SeedItems() =>
            Regex.Matches(Seed, @"\(\s*'([^']+)',\s*'([^']+)',\s*'([^']+)',\s*'([^']+)',\s*(NULL|\d+),\s*([01]),")
                .Cast<Match>().Select(m => (m.Groups[1].Value, m.Groups[2].Value, m.Groups[3].Value, m.Groups[4].Value, m.Groups[5].Value, m.Groups[6].Value)).ToList();

        [SetUp] public void Reset() => PreviewStore.Reset();

        [Test] public void PreviewCatalog_MatchesSeed()
        {
            var seed = SeedItems();
            Assert.Greater(seed.Count, 15);
            CollectionAssert.AreEquivalent(seed.Select(s => s.id), PreviewStore.Catalog.Select(i => i.Id));
            foreach (var s in seed)
            {
                var p = PreviewStore.Catalog.Single(i => i.Id == s.id);
                Assert.AreEqual(s.kind, p.Kind, s.id);
                Assert.AreEqual(s.name, p.Name, s.id);
                Assert.AreEqual(s.rarity, p.Rarity, s.id);
                Assert.AreEqual(s.price == "NULL" ? null : long.Parse(s.price), p.Price, s.id);
                Assert.AreEqual(s.inShop == "1", p.InShop, s.id);
            }
            var tiers = Regex.Matches(Seed, @"\(1,\s*(\d+),\s*(\d+),\s*'([^']+)'\)").Cast<Match>()
                .Select(m => (int.Parse(m.Groups[1].Value), long.Parse(m.Groups[2].Value), m.Groups[3].Value)).ToArray();
            CollectionAssert.AreEqual(tiers, PreviewStore.Tiers);
        }

        [Test] public void EverySeedWeapon_IsAGameWeapon()
        {
            foreach (var s in SeedItems().Where(s => s.kind == "weapon"))
                Assert.IsNotNull(WeaponCatalog.All.FirstOrDefault(w => w.id == s.id), s.id);
        }

        [Test] public void EveryCharacterSkin_HasAShopPortrait()
        {
            foreach (var s in SeedItems().Where(s => s.kind == "character_skin"))
                Assert.IsNotNull(BattleLife.UI.ShopIconSet.For(s.id), s.id);
        }

        /// md's icons (Art/Icons, icons.json) cover every catalogue item: weapons, skins, effects, banners.
        [Test] public void EverySeedItem_HasAnIcon()
        {
            Assume.That(BattleLife.UI.ShopIconSet.Load() != null, "Build Lobby Assets not run");
            foreach (var s in SeedItems())
                Assert.IsNotNull(BattleLife.UI.ShopIconSet.For(s.id), s.id);
        }

        static T Call<T>(string fn, string key = null, object value = null) =>
            PreviewStore.Call<T>(fn, key == null ? null : new Dictionary<string, object> { [key] = value });

        [Test] public void Preview_FollowsServerRules()
        {
            var p = Call<Profile>("GetProfile");
            Assert.AreEqual("skin_char_recruit", p.EquippedSkin);
            CollectionAssert.AreEquivalent(new[] { "wpn_pistol_m9", "skin_char_recruit" }, p.OwnedItemIds);

            var shop = Call<List<ShopItem>>("GetShop");
            Assert.IsFalse(shop.Any(i => PreviewStore.Tiers.Any(t => t.item == i.Id)), "pass items are never sold");

            Assert.AreEqual("You don't own that skin", Call<BuyResult>("EquipSkin", "itemId", "skin_char_arctic").Message);
            var buy = Call<BuyResult>("BuyItem", "itemId", "skin_char_arctic");
            Assert.IsTrue(buy.Success);
            Assert.AreEqual(PreviewStore.StartMoney - 800, buy.Money);
            Assert.AreEqual("Already owned", Call<BuyResult>("BuyItem", "itemId", "skin_char_arctic").Message);
            Assert.AreEqual("Not enough money", Call<BuyResult>("BuyItem", "itemId", "wpn_energy_arc").Message);
            Assert.AreEqual("Item not for sale", Call<BuyResult>("BuyItem", "itemId", "skin_char_apexwarden").Message);
            Assert.IsTrue(Call<BuyResult>("EquipSkin", "itemId", "skin_char_arctic").Success);
            Assert.AreEqual("You don't own that skin", Call<BuyResult>("EquipSkin", "itemId", "wpn_pistol_m9").Message);

            var pass = Call<FightPass>("GetFightPass");
            Assert.AreEqual(6, pass.Tiers.Count);
            Assert.IsTrue(Call<BuyResult>("ClaimFightPassTier", "tier", 1).Success);
            Assert.AreEqual("Already claimed", Call<BuyResult>("ClaimFightPassTier", "tier", 1).Message);
            Assert.AreEqual("Tier locked", Call<BuyResult>("ClaimFightPassTier", "tier", 6).Message);
            PreviewStore.AddXp(20000);
            Assert.IsTrue(Call<BuyResult>("ClaimFightPassTier", "tier", 6).Success);
            Assert.IsTrue(Call<BuyResult>("EquipSkin", "itemId", "skin_char_apexwarden").Success);
            Assert.IsFalse(Call<RewardResult>("EndZombiesRun").Success, "preview never pays rewards");
        }
    }
}
