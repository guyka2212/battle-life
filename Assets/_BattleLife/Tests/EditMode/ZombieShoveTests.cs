using BattleLife.Zombies;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// qa #4: zombies stop before they touch the player and never walk into them, but still reach and hit.
    public class ZombieShoveTests
    {
        [Test]
        public void StopDistance_IsInsideTheAttackRange_AndOutsideTouching()
        {
            foreach (var (range, radius) in new[] { (1.7f, 0.4f), (2.2f, 0.54f) })   // Walker / Runner, Tank
            {
                float stop = ZombieAI.StopDistance(range, radius);
                Assert.Less(stop, range, "stops where it can still swing");
                Assert.Less(stop + 0.2f, range + ZombieAI.SwingReachGrace, "a still player is hit when the claw lands");
                Assert.GreaterOrEqual(stop, radius + ZombieAI.PlayerRadius + ZombieAI.PersonalSpace, "never inside the player");
            }
        }

        [Test]
        public void WithoutPush_RemovesOnlyTheInwardPart_WhenClose()
        {
            var self = Vector3.zero; var player = new Vector3(0f, 0f, 0.8f);   // closer than 0.4 + 0.35 + 0.15
            var v = ZombieAI.WithoutPush(new Vector3(1f, 0f, 2f), self, player, 0.4f);
            Assert.LessOrEqual(v.z, 0f, "no speed into the player");
            Assert.AreEqual(1f, v.x, 1e-4f, "sideways is kept");

            var far = ZombieAI.WithoutPush(new Vector3(0f, 0f, 2f), self, new Vector3(0f, 0f, 3f), 0.4f);
            Assert.AreEqual(new Vector3(0f, 0f, 2f), far, "far away: untouched");

            var away = ZombieAI.WithoutPush(new Vector3(0f, 0f, -1f), self, player, 0.4f);
            Assert.Less(away.z, -1f + 1e-4f, "walking away stays (and backs off more)");
        }
    }
}
