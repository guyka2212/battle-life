using BattleLife.BattleRoyale;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    public class BattleRulesTests
    {
        [Test] public void NextZone_AlwaysInsideCurrent()
        {
            var rng = new System.Random(5);
            var c = Vector2.zero; float r = 170f;
            foreach (var ph in BattleRules.Phases)
            {
                for (int i = 0; i < 200; i++)
                {
                    var n = BattleRules.NextCenter(c, r, ph.radius, rng);
                    Assert.LessOrEqual(Vector2.Distance(n, c) + ph.radius, r + 1e-3f);
                }
                c = BattleRules.NextCenter(c, r, ph.radius, rng); r = ph.radius;
            }
        }

        [Test] public void Phases_ShrinkAndHurtMore()
        {
            for (int i = 1; i < BattleRules.Phases.Length; i++)
            {
                Assert.Less(BattleRules.Phases[i].radius, BattleRules.Phases[i - 1].radius);
                Assert.Greater(BattleRules.Phases[i].damagePerSecond, BattleRules.Phases[i - 1].damagePerSecond);
            }
        }

        [Test] public void Placement_LastTeamOutIsSecond()
        {
            Assert.AreEqual(2, BattleRules.PlacementOnElimination(1));
            Assert.AreEqual(16, BattleRules.PlacementOnElimination(15));
        }

        [Test] public void Points_KillWorthMoreThanCrate()
        {
            Assert.Greater(BattleRules.PointsPerKill, BattleRules.PointsPerLootCrate);
            Assert.AreEqual(300, BattleRules.DamagePoints(100f));
        }
    }
}
