using BattleLife.Characters;
using BattleLife.Network;
using NUnit.Framework;

namespace BattleLife.Tests
{
    /// gp-6, gp-7, gp-9, gp-11, gp-12: party flow rules that don't need a live connection.
    public class PartyFlowTests
    {
        [Test] public void Offline_MayPauseTime_AndIsNotAPartyHost()
        {
            Assert.IsTrue(NetBootstrap.CanPauseTime, "solo (offline) Zombies may pause");
            Assert.IsFalse(NetBootstrap.IsPartyHost);
        }

        [Test] public void Offline_SquadIsOnePlayer_SoNoTeamColours()
        {
            Assert.AreEqual(1, NetBootstrap.PartyTeamSize());
            Assert.IsFalse(TeamColors.IsTeamMode(GameMode.BattleForLife, 1));
            Assert.IsTrue(TeamColors.IsTeamMode(GameMode.BattleForLife, 2), "a party of two is a squad");
            Assert.IsFalse(TeamColors.IsTeamMode(GameMode.Zombies, 2));
        }

        [Test] public void TeamTints_FriendBlue_EnemyRed()
        {
            Assert.AreEqual(TeamColors.Friendly, TeamColors.For(true, 0, 0));
            Assert.AreEqual(TeamColors.Enemy, TeamColors.For(true, 3, 0), "bots are enemies");
        }

        [Test] public void Seeds_ChangeEachMatch_UnlessForced()
        {
            int old = MatchConfig.ForcedSeed;
            try
            {
                MatchConfig.ForcedSeed = -1;
                var seen = new System.Collections.Generic.HashSet<int>();
                for (int i = 0; i < 20; i++) seen.Add(MatchConfig.NewSeed());
                Assert.Greater(seen.Count, 15, "the map should differ between Battles");
                MatchConfig.ForcedSeed = 42;
                Assert.AreEqual(42, MatchConfig.NewSeed());
                Assert.AreEqual(42, MatchConfig.NewSeed());
            }
            finally { MatchConfig.ForcedSeed = old; }
        }

        [Test] public void HostLeft_GivesAClearMessage()
        {
            StringAssert.Contains("HOST", NetBootstrap.DisconnectNotice(null));
            StringAssert.Contains("HOST", NetBootstrap.DisconnectNotice(""));
            StringAssert.Contains("TIMED OUT", NetBootstrap.DisconnectNotice("timed out"));
        }

        [Test] public void HostCrash_HidesNgoInternalReason()
        {
            // What NGO reports when the host process is killed (seen in the hard-drop retest).
            string n = NetBootstrap.DisconnectNotice("[Disconnect Event][Client-1][TransportClientId-0][TransportShutdown] NetworkConnectionManager was shutdown. The transport was shutdown.");
            Assert.AreEqual("THE HOST LEFT OR THE CONNECTION WAS LOST", n);
        }
    }
}
