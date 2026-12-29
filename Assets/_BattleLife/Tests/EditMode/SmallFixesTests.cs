using BattleLife.Core;
using BattleLife.Zombies;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// qa #12 small things: the boss's name in the kill feed, his health when a player joins.
    public class SmallFixesTests
    {
        [Test]
        public void KillFeed_ShowsTheBossName()
        {
            Assert.AreEqual("ZOMBIE DOWN", ZombiesMode.FeedTitle(null));
            Assert.AreEqual("ZOMBIE DOWN", ZombiesMode.FeedTitle("ZOMBIE"));
            Assert.AreEqual("THE COLOSSUS DOWN", ZombiesMode.FeedTitle("The Colossus"));
        }

        [Test]
        public void BossHealth_OnJoin_RaisesOnlyTheShareLeft()
        {
            float one = BossRules.Health(5000f, 10, 1), two = BossRules.Health(5000f, 10, 2);
            Assert.Greater(two, one);
            Assert.AreEqual(0.4f * two, Health.KeepShare(0.4f * one, one, two), 1e-2f, "40 % left stays 40 % left");
            Assert.AreEqual(two, Health.KeepShare(one, one, two), 1e-2f, "untouched: full for two");
            Assert.AreEqual(2, BossRules.PlayersForHealth(1, 2));
            Assert.AreEqual(2, BossRules.PlayersForHealth(2, 1), "a leaver does not make him weaker mid-fight");
            Assert.AreEqual(1, BossRules.PlayersForHealth(1, 0));

            var go = new GameObject("h");
            try
            {
                var h = go.AddComponent<Health>(); h.ResetHealth(one);
                h.TakeDamage(one * 0.75f, null);
                h.RescaleMax(two);
                Assert.AreEqual(two, h.max); Assert.AreEqual(two * 0.25f, h.Current, 1e-2f);
            }
            finally { Object.DestroyImmediate(go); }
        }
    
        [Test]
        public void LanLobby_ClientSeesTheParty_AndConnectedOnlyWhenItIs()
        {
            Assert.AreEqual("READY", BattleLife.Network.NetBootstrap.FooterState(false, true, false));
            Assert.AreEqual("HOSTING", BattleLife.Network.NetBootstrap.FooterState(true, true, false));
            Assert.AreEqual("CONNECTING...", BattleLife.Network.NetBootstrap.FooterState(true, false, false), "still connecting");
            Assert.AreEqual("CONNECTED", BattleLife.Network.NetBootstrap.FooterState(true, false, true));

            Assert.AreEqual(3, BattleLife.Network.NetBootstrap.PartyCountFor(true, 3, null, false, 0), "host counts");
            Assert.AreEqual(2, BattleLife.Network.NetBootstrap.PartyCountFor(false, 0, null, true, 2), "LAN client: itself and the host, not only P1");
            Assert.AreEqual(3, BattleLife.Network.NetBootstrap.PartyCountFor(false, 0, null, true, 3));
            Assert.AreEqual(1, BattleLife.Network.NetBootstrap.PartyCountFor(false, 0, null, false, 3), "not connected yet");
            Assert.AreEqual(4, BattleLife.Network.NetBootstrap.PartyCountFor(false, 0, 4, true, 2), "Relay: the session knows");
            StringAssert.DoesNotContain("connecting", BattleLife.Network.NetBootstrap.JoinedStatus("127.0.0.1"));
        }
    }
}
