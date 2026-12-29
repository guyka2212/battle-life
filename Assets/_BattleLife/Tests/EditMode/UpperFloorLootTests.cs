using BattleLife.BattleRoyale;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// Battle royale: a crate on each upper floor a stair reaches; none on the roof, none without a stair.
    public class UpperFloorLootTests
    {
        GameObject _root;

        [TearDown] public void Clean() { if (_root) Object.DestroyImmediate(_root); }

        Bounds Building(bool stair)
        {
            _root = new GameObject("bld");
            Box("Ground", new Vector3(0, -0.1f, 0), new Vector3(12, 0.2f, 10), Quaternion.identity);
            Box("Slab", new Vector3(0, 3.4f, 0), new Vector3(12, 0.2f, 10), Quaternion.identity);
            Box("Roof", new Vector3(0, 6.9f, 0), new Vector3(12, 0.2f, 10), Quaternion.identity);
            if (stair) Box("Stair", new Vector3(3f, 1.75f, -3.5f), new Vector3(5.8f, 0.24f, 1.7f), Quaternion.Euler(0, 0, 37f));
            Physics.SyncTransforms();
            return new Bounds(new Vector3(0, 3.5f, 0), new Vector3(12, 7, 10));
        }

        void Box(string n, Vector3 c, Vector3 s, Quaternion r)
        {
            var g = GameObject.CreatePrimitive(PrimitiveType.Cube); g.name = n; g.transform.SetParent(_root.transform, false);
            g.transform.SetPositionAndRotation(c, r); g.transform.localScale = s;
        }

        [Test] public void TwoStoreysWithAStair_OneCrateUpstairs_NotOnTheRoof()
        {
            var spots = BattleArena.UpperFloorSpots(Building(true), new System.Random(3));
            Assert.AreEqual(1, spots.Count);
            Assert.AreEqual(3.5f, spots[0].y, 0.05f);
        }

        [Test] public void NoStair_NoCrateUpstairs() =>
            Assert.AreEqual(0, BattleArena.UpperFloorSpots(Building(false), new System.Random(3)).Count);

        [Test] public void StairFoot_IsTheLowEnd_AndRailsAreNotStairs()
        {
            Building(true);
            var stair = GameObject.Find("Stair").GetComponent<BoxCollider>();
            Assert.IsTrue(StairLinks.IsStairBox(stair));
            StairLinks.Foot(stair, out var foot, out var up);
            Assert.Less(foot.y, 0.5f, "low end");
            Assert.Greater(Vector3.Dot(up, Vector3.right), 0.99f, "up the stair runs towards +x (box tilted +37 about z)");
            var rail = GameObject.CreatePrimitive(PrimitiveType.Cube); rail.transform.SetParent(_root.transform, false);
            rail.transform.rotation = Quaternion.Euler(0, 0, 37f); rail.transform.localScale = new Vector3(5f, 1f, 0.06f);
            Assert.IsFalse(StairLinks.IsStairBox(rail.GetComponent<BoxCollider>()));
        }

        [Test] public void OneStorey_None() =>
            Assert.AreEqual(0, BattleArena.UpperFloorSpots(new Bounds(new Vector3(500, 2, 500), new Vector3(7, 4, 7)), new System.Random(3)).Count);
    }
}
