using System.Collections.Generic;
using BattleLife.Network;
using BattleLife.Weapons;
using BattleLife.Zombies;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// gp-10 (owner's decision): an owned Shop gun is the Zombies starting gun; Battle stays pistol-only.
    public class StartingGunTests
    {
        const string Player = "edit_mode_test_player";

        [SetUp] public void Start() => StartingGun.Remember(null, Player);
        [TearDown] public void End() { StartingGun.SetChoice(null); StartingGun.Remember(null, "local"); }

        [Test] public void NothingOwned_StartsWithThePistolOnly()
        {
            StartingGun.Remember(new[] { "wpn_pistol_m9", "skin_char_recruit", "wskin_sniper_arctic" }, Player);
            Assert.IsEmpty(StartingGun.Owned, "the pistol and skins are not Shop guns");
            Assert.IsNull(StartingGun.Current);
            Assert.IsNull(StartingGun.ForMode(GameMode.Zombies));
        }

        [Test] public void OwnedChoice_IsUsed_NotOwnedChoiceIsRefused()
        {
            StartingGun.Remember(new[] { "wpn_pistol_m9", "wpn_smg_wasp", "wpn_lmg_bulwark" }, Player);
            Assert.IsTrue(StartingGun.SetChoice("wpn_smg_wasp"));
            Assert.AreEqual("wpn_smg_wasp", StartingGun.Current);
            Assert.IsFalse(StartingGun.SetChoice("wpn_energy_arc"), "not owned");
            Assert.AreEqual("wpn_smg_wasp", StartingGun.Current);
        }

        [Test] public void NoChoice_PicksTheMostValuableOwnedGun()
        {
            StartingGun.Remember(new[] { "wpn_smg_wasp", "wpn_lmg_bulwark", "wpn_shotgun_breach" }, Player);
            Assert.IsNull(StartingGun.Choice);
            Assert.AreEqual("wpn_lmg_bulwark", StartingGun.Current);
        }

        [Test] public void ChoiceOfAGunNoLongerOwned_FallsBackToTheAutomaticPick()
        {
            Assert.AreEqual("wpn_ar_vanguard", StartingGun.Resolve(new[] { "wpn_ar_vanguard" }, "wpn_sniper_longbow"));
            Assert.IsNull(StartingGun.Resolve(null, "wpn_sniper_longbow"));
        }

        [Test] public void BattleForLife_IsPistolOnly()
        {
            StartingGun.Remember(new[] { "wpn_smg_wasp" }, Player);
            Assert.AreEqual("wpn_smg_wasp", StartingGun.ForMode(GameMode.Zombies));
            Assert.IsNull(StartingGun.ForMode(GameMode.BattleForLife));
        }

        [Test] public void Host_AcceptsOnlyAShopGun_OncePerPlayer_InZombies()
        {
            var given = new HashSet<ulong>();
            Assert.IsFalse(StartingGun.HostAccepts("wpn_fake_railgun", GameMode.Zombies, 1, given), "unknown id");
            Assert.IsFalse(StartingGun.HostAccepts("wpn_pistol_m9", GameMode.Zombies, 1, given), "not a Shop gun");
            Assert.IsFalse(StartingGun.HostAccepts("wpn_smg_wasp", GameMode.BattleForLife, 1, given), "Battle");
            Assert.IsTrue(StartingGun.HostAccepts("wpn_smg_wasp", GameMode.Zombies, 1, given));
            Assert.IsFalse(StartingGun.HostAccepts("wpn_energy_arc", GameMode.Zombies, 1, given), "second request");
            Assert.IsTrue(StartingGun.HostAccepts("wpn_lmg_bulwark", GameMode.Zombies, 2, given), "another player");
            Assert.IsTrue(StartingGun.HostAccepts("wpn_smg_wasp", GameMode.Zombies, 1, new HashSet<ulong>()), "Play Again: a new match");
        }

        [Test] public void ChoiceIsSavedPerPlayer_AndSurvivesPlayAgain()
        {
            StartingGun.Remember(new[] { "wpn_smg_wasp", "wpn_ar_vanguard" }, Player);
            StartingGun.SetChoice("wpn_smg_wasp");
            StartingGun.Remember(new[] { "wpn_smg_wasp", "wpn_ar_vanguard" }, "someone_else");
            Assert.AreEqual("wpn_ar_vanguard", StartingGun.Current, "another player's choice doesn't apply");
            StartingGun.Remember(new[] { "wpn_smg_wasp", "wpn_ar_vanguard" }, Player);   // profile reloaded on Play Again
            Assert.AreEqual("wpn_smg_wasp", StartingGun.Current);
        }

        [Test] public void StartingGun_ShowsAsOwnedInTheArmory_AndCantBeBoughtAgain()
        {
            var go = new GameObject("Holder");
            try
            {
                var h = go.AddComponent<WeaponHolder>();
                h.Give(WeaponCatalog.Get("wpn_pistol_m9"));
                h.Give(WeaponCatalog.Get("wpn_smg_wasp"));                  // what BindLocalPlayer does
                Assert.AreEqual("wpn_smg_wasp", h.Active.Stats.id, "starts holding the Shop gun");
                int money = 5000;
                Assert.IsFalse(ZombiesRules.TryBuyGun(h, WeaponCatalog.Get("wpn_smg_wasp"), a => { money -= a; return true; }));
                Assert.AreEqual(5000, money);
            }
            finally { Object.DestroyImmediate(go); }
        }
    }
}
