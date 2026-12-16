using BattleLife.DebugTools;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    public class TrailerMathTests
    {
        [Test] public void Ease_StartsAndEndsStill()
        {
            Assert.AreEqual(0f, TrailerMath.Ease(0f), 1e-5f);
            Assert.AreEqual(1f, TrailerMath.Ease(1f), 1e-5f);
            Assert.AreEqual(0.5f, TrailerMath.Ease(0.5f), 1e-5f);
            // Velocity near the ends is far below the linear rate.
            Assert.Less(TrailerMath.Ease(0.02f) / 0.02f, 0.05f);
            Assert.Less((1f - TrailerMath.Ease(0.98f)) / 0.02f, 0.05f);
            Assert.AreEqual(0f, TrailerMath.Ease(-1f)); Assert.AreEqual(1f, TrailerMath.Ease(2f));
        }

        [Test] public void Ease_IsMonotonic()
        {
            float prev = 0f;
            for (int i = 1; i <= 100; i++) { float e = TrailerMath.Ease(i / 100f); Assert.GreaterOrEqual(e, prev); prev = e; }
        }

        [Test] public void Orbit_KeepsRadiusAndHeight()
        {
            var c = new Vector3(10, 0, -5);
            foreach (var deg in new[] { 0f, 90f, 200f, 359f })
            {
                var p = TrailerMath.Orbit(c, 12f, deg, 4f);
                Assert.AreEqual(4f, p.y, 1e-4f);
                Assert.AreEqual(12f, Vector2.Distance(new Vector2(p.x, p.z), new Vector2(c.x, c.z)), 1e-3f);
            }
            var north = TrailerMath.Orbit(c, 12f, 0f, 0f);
            Assert.AreEqual(c.z + 12f, north.z, 1e-4f);
        }

        [Test] public void Shots_PlayBackToBack()
        {
            var d = new[] { 5f, 6f, 4f };
            CollectionAssert.AreEqual(new[] { 0f, 5f, 11f }, TrailerMath.Starts(d));
            Assert.AreEqual(0, TrailerMath.ShotAt(d, 0f));
            Assert.AreEqual(0, TrailerMath.ShotAt(d, 4.99f));
            Assert.AreEqual(1, TrailerMath.ShotAt(d, 5f));
            Assert.AreEqual(2, TrailerMath.ShotAt(d, 14.9f));
            Assert.AreEqual(2, TrailerMath.ShotAt(d, 99f));
        }

        [Test] public void Window_EasesInsideTheRangeOnly()
        {
            Assert.AreEqual(0f, TrailerMath.Window(0.3f, 0.6f, 1f));
            Assert.AreEqual(1f, TrailerMath.Window(1f, 0.6f, 1f), 1e-5f);
            Assert.AreEqual(0.5f, TrailerMath.Window(0.8f, 0.6f, 1f), 1e-4f);
        }
    }
}
