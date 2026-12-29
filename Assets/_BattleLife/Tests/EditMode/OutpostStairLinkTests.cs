using System.Linq;
using BattleLife.Core;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// md's remade Outpost_TwoStory: its stair runs along model X and its foot is reached through a 1.2 m gap the
    /// eroded NavMesh closes. The level link joins the stair foot to the ground floor beside it (not the old
    /// landing-to-upper-floor link at 3.5 m, which no longer joined anything).
    public class OutpostStairLinkTests
    {
        [Test] public void Link_JoinsTheStairFoot_ToTheGroundFloor()
        {
            var foot = EnvironmentDresser.TwoStoryStairFoot; var ground = EnvironmentDresser.TwoStoryGround;
            Assert.AreEqual(0f, foot.y, 0.05f); Assert.AreEqual(0f, ground.y, 0.05f);
            Assert.Less(Mathf.Abs(foot.x), 3.8f); Assert.Less(Mathf.Abs(foot.z), 3.8f);
            Assert.Less(Mathf.Abs(ground.x), 3.8f); Assert.Less(Mathf.Abs(ground.z), 3.8f);
            Assert.That(Vector3.Distance(foot, ground), Is.InRange(1.5f, 2.5f));
        }

        [Test] public void StairFoot_IsAtTheLowEndOfTheStairBox()
        {
            var kit = EnvironmentKit.Load();
            if (!kit || !kit.Has("Outpost_TwoStory")) Assert.Ignore("no kit");
            var go = Object.Instantiate(kit.Get("Outpost_TwoStory"));
            try
            {
                // the long sloped box (the stair): its lowest end, in model space
                var stair = go.GetComponentsInChildren<BoxCollider>().Where(b => Mathf.Abs(Vector3.Dot(b.transform.up, Vector3.up)) < 0.95f)
                    .OrderByDescending(b => Vector3.Scale(b.size, b.transform.lossyScale).x).FirstOrDefault();
                Assert.IsNotNull(stair, "stair box");
                var half = stair.size.x / 2f;
                var a = go.transform.InverseTransformPoint(stair.transform.TransformPoint(stair.center + Vector3.right * half));
                var b2 = go.transform.InverseTransformPoint(stair.transform.TransformPoint(stair.center - Vector3.right * half));
                var low = a.y < b2.y ? a : b2;
                var foot = EnvironmentDresser.TwoStoryStairFoot;
                Assert.Less(new Vector2(low.x - foot.x, low.z - foot.z).magnitude, 1.2f, $"stair low end {low}");
            }
            finally { Object.DestroyImmediate(go); }
        }
    }
}
