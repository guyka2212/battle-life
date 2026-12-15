using System;
using System.Linq;
using BattleLife.Core;
using BattleLife.Player;
using BattleLife.Weapons;
using BattleLife.Zombies;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    public class TeleportTests
    {
        static readonly TeleportSettings S = new();

        [Test] public void Defaults_MatchDesign()
        {
            Assert.AreEqual(4f, S.minDistance);
            Assert.AreEqual(10f, S.maxDistance);
            Assert.AreEqual(0.7f, S.cooldown, 1e-5f);
        }

        [Test] public void OpenSpace_GoesFullDistance()
        {
            Assert.IsTrue(TeleportMath.TryFindDestination(Vector3.zero, Vector3.forward, S, _ => true, out var d));
            Assert.AreEqual(10f, d.z, 1e-4f);
        }

        [Test] public void BlockedFarSide_BacksOffButNeverBelowMin()
        {
            // Everything beyond 6.5 m is solid: should land at <= 6.5 and >= 4.
            Assert.IsTrue(TeleportMath.TryFindDestination(Vector3.zero, Vector3.forward, S, p => p.z <= 6.5f, out var d));
            Assert.LessOrEqual(d.z, 6.5f);
            Assert.GreaterOrEqual(d.z, 4f);
        }

        [Test] public void ThroughWall_LandsBehindIt()
        {
            // A wall occupies z in [2, 3]; space behind is free -> teleport passes the wall.
            Assert.IsTrue(TeleportMath.TryFindDestination(Vector3.zero, Vector3.forward, S, p => p.z < 2f || p.z > 3f, out var d));
            Assert.Greater(d.z, 3f);
        }

        [Test] public void NoFreeSpot_Fails()
        {
            Assert.IsFalse(TeleportMath.TryFindDestination(Vector3.zero, Vector3.forward, S, _ => false, out _));
        }

        [Test] public void OnlyCloserThanMinFree_Fails()
        {
            Assert.IsFalse(TeleportMath.TryFindDestination(Vector3.zero, Vector3.forward, S, p => p.z < 3.9f, out _));
        }

        [Test] public void DistanceAlwaysWithinRange_RandomWorlds()
        {
            var rng = new System.Random(1);
            for (int i = 0; i < 500; i++)
            {
                float a = (float)rng.NextDouble() * 12f, b = a + (float)rng.NextDouble() * 3f;
                var dir = new Vector3((float)rng.NextDouble() - .5f, (float)rng.NextDouble() - .5f, (float)rng.NextDouble() - .5f);
                if (TeleportMath.TryFindDestination(Vector3.one, dir, S, p => { var dd = Vector3.Distance(p, Vector3.one); return dd < a || dd > b; }, out var d))
                {
                    float dist = Vector3.Distance(d, Vector3.one);
                    Assert.GreaterOrEqual(dist, 4f - 1e-3f);
                    Assert.LessOrEqual(dist, 10f + 1e-3f);
                }
            }
        }
    }

    public class InputTimingTests
    {
        [Test] public void DoubleTap_WithinWindow()
        {
            var t = new DoubleTapDetector(0.25f);
            Assert.IsFalse(t.Press(1f));
            Assert.IsTrue(t.Press(1.2f));
        }

        [Test] public void DoubleTap_TooSlow()
        {
            var t = new DoubleTapDetector(0.25f);
            t.Press(1f);
            Assert.IsFalse(t.Press(1.3f));
        }

        [Test] public void TripleTap_TriggersOnce()
        {
            var t = new DoubleTapDetector(0.25f);
            t.Press(1f);
            Assert.IsTrue(t.Press(1.1f));
            Assert.IsFalse(t.Press(1.2f));
        }

        [Test] public void Cooldown_Blocks_Then_Ready()
        {
            var c = new Cooldown(0.7f);
            Assert.IsTrue(c.IsReady(0f));
            c.Trigger(0f);
            Assert.IsFalse(c.IsReady(0.69f));
            Assert.IsTrue(c.IsReady(0.7f));
        }
    }

    public class VersionTests
    {
        [TestCase("v1.0.1", "1.0.0", true)]
        [TestCase("1.2", "1.1.9", true)]
        [TestCase("v1.0.0", "1.0.0", false)]
        [TestCase("0.9.9", "1.0.0", false)]
        [TestCase("v2.0.0-beta", "1.9.0", true)]
        [TestCase("1.10.0", "1.9.0", true)]
        public void IsNewer(string remote, string local, bool expected) =>
            Assert.AreEqual(expected, VersionUtil.IsNewer(remote, local));
    }

    public class EconomyTests
    {
        [Test] public void Payout_GrowsWithStage()
        {
            Assert.AreEqual(0, ZombiesRules.PayoutPreview(0, 0));
            Assert.Less(ZombiesRules.PayoutPreview(5, 20), ZombiesRules.PayoutPreview(10, 20));
            Assert.AreEqual(ZombiesRules.PayoutPreview(200, 0), ZombiesRules.PayoutPreview(9999, 0)); // capped
        }

        [Test] public void BattleOffers_AtMostThree_Affordable_Better()
        {
            var offers = WeaponCatalog.BattleOffers(3500, 1, new System.Random(3));
            Assert.LessOrEqual(offers.Count, 3);
            Assert.IsTrue(offers.All(o => o.matchPrice <= 3500 && o.tier > 1));
        }

        [Test] public void BattleOffers_NoPoints_Empty()
        {
            Assert.AreEqual(0, WeaponCatalog.BattleOffers(0, 1, new System.Random(3)).Count);
        }

        [Test] public void UpgradeLevel_ImprovesWeapon()
        {
            var w = new WeaponInstance(WeaponCatalog.Get("wpn_ar_vanguard"));
            float d0 = w.Damage; int m0 = w.MagazineSize;
            w.Level = 2;
            Assert.Greater(w.Damage, d0);
            Assert.GreaterOrEqual(w.MagazineSize, m0);
        }
    }
}
