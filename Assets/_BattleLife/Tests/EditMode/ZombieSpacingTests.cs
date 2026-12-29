using System.Collections.Generic;
using BattleLife.Zombies;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// Zombies round a player give each other room (the Tank clip had Tanks standing inside each other),
    /// without any of it pushing towards the player (qa #4, no shoving).
    public class ZombieSpacingTests
    {
        static readonly Vector3 Player = new(0, 0, 0);

        [Test] public void Apart_StepsOutOfAnOverlap()
        {
            var others = new List<(Vector3, float)> { (new Vector3(0.6f, 0, 1.6f), 0.54f) };
            var step = ZombieAI.Apart(new Vector3(0f, 0, 1.6f), 0.54f, others, Player);
            Assert.Less(step.x, -0.4f, "moves away from the other Tank");
            Assert.AreEqual(0f, step.y);
            var after = new Vector3(0f, 0, 1.6f) + step;
            Assert.GreaterOrEqual(Vector3.Distance(after, new Vector3(0.6f, 0, 1.6f)), 1.08f - 1e-3f);
        }

        [Test] public void Apart_NothingWhenThereIsRoom()
        {
            var others = new List<(Vector3, float)> { (new Vector3(2f, 0, 1.6f), 0.4f) };
            Assert.AreEqual(Vector3.zero, ZombieAI.Apart(new Vector3(0, 0, 1.6f), 0.4f, others, Player));
        }

        [Test] public void Apart_NeverPushesTowardsThePlayer()
        {
            // The other one stands further out: the overlap would push straight at the player; that part is dropped.
            var others = new List<(Vector3, float)> { (new Vector3(0, 0, 2.2f), 0.54f) };
            var step = ZombieAI.Apart(new Vector3(0, 0, 1.6f), 0.54f, others, Player);
            Assert.LessOrEqual(Vector3.Dot(step, Vector3.back), 1e-5f, "no step towards the player");
        }

        [Test] public void Apart_OnTopOfEachOther_SplitsSideways()
        {
            var others = new List<(Vector3, float)> { (new Vector3(0, 0, 1.6f), 0.4f) };
            var step = ZombieAI.Apart(new Vector3(0, 0, 1.6f), 0.4f, others, Player);
            Assert.Greater(Mathf.Abs(step.x), 0.7f);
            Assert.AreEqual(0f, step.z, 1e-4f);
        }
    }
}
