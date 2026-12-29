using System.Linq;
using BattleLife.Core;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// The alley east of zA stays open for the giant (2.2 m radius): no cover in it, and the rest of the cover
    /// lands exactly where it did before (the skipped piece still takes its yaw draw).
    public class GiantLaneTests
    {
        [Test] public void Lane_HoldsTheOldCrateStack_AndIsWideEnoughForTheGiant()
        {
            Assert.IsTrue(GrayboxBuilder.InLane(new Vector3(-7.1f, 0, 22.6f), GrayboxArena.GiantLanes));
            Assert.IsFalse(GrayboxBuilder.InLane(new Vector3(10f, 0, 22.6f), GrayboxArena.GiantLanes));
            Assert.IsFalse(GrayboxBuilder.InLane(Vector3.zero, null));
            Assert.GreaterOrEqual(GrayboxArena.GiantLanes[0].width, 2f * 2.2f + 1f);
        }

        [Test] public void Cover_OutsideTheLane_DoesNotMove()
        {
            var saved = GrayboxBuilder.Buildings.ToList();
            GrayboxBuilder.Buildings.Clear();
            var a = new GameObject("a").transform; var b = new GameObject("b").transform;
            try
            {
                GrayboxBuilder.Cover(a, new System.Random(7), 45f, 26, 8f);
                GrayboxBuilder.Cover(b, new System.Random(7), 45f, 26, 8f, GrayboxArena.GiantLanes);
                var before = Roots(a); var after = Roots(b);
                Assert.Greater(before.Length, after.Length - 1);
                var kept = before.Where(p => !GrayboxBuilder.InLane(p.pos, GrayboxArena.GiantLanes)).ToArray();
                Assert.AreEqual(kept.Length, after.Length);
                for (int i = 0; i < kept.Length; i++)
                {
                    Assert.Less(Vector3.Distance(kept[i].pos, after[i].pos), 1e-4f);
                    Assert.Less(Quaternion.Angle(kept[i].rot, after[i].rot), 1e-3f);
                }
                Assert.IsFalse(after.Any(p => GrayboxBuilder.InLane(p.pos, GrayboxArena.GiantLanes)));
            }
            finally
            {
                Object.DestroyImmediate(a.gameObject); Object.DestroyImmediate(b.gameObject);
                GrayboxBuilder.Buildings.Clear(); GrayboxBuilder.Buildings.AddRange(saved);
            }
        }

        static (Vector3 pos, Quaternion rot)[] Roots(Transform t) =>
            Enumerable.Range(0, t.childCount).Select(i => t.GetChild(i)).Select(c => (new Vector3(c.position.x, 0, c.position.z), c.rotation)).ToArray();
    }
}
