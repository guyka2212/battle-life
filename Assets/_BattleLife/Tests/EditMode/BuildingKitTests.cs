using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using BattleLife.Core;
using BattleLife.EditorTools;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace BattleLife.Tests
{
    /// md's building kit in the game: his placement rules one to one, mt's import list (LODs, emission,
    /// four looks, colliders, platform), 1.5 m between buildings and a warm light per storey.
    public class BuildingKitTests
    {
        const string Expected = "Assets/_BattleLife/Tests/EditMode/Data/bld_layout_expected.txt";

        static EnvironmentKit Kit()
        {
            EnvironmentKit.ResetCache();
            var kit = EnvironmentKit.Load();
            if (!kit) Assert.Ignore("environment kit not built");
            return kit;
        }

        static string Line(string id, float x, float y, float z, float yaw) =>
            string.Format(CultureInfo.InvariantCulture, "{0} {1:F2} {2:F2} {3:F2} {4:F0}", id, x, y, z, Mathf.Repeat(Mathf.Round(yaw), 360f)).Replace("-0.00", "0.00");

        [Test] public void Layout_MatchesMdsRulesPieceForPiece()
        {
            // bld_layout.layout() for the four Zombies buildings and four battle-royale shapes (hut, 3 storeys,
            // stair along Z, door at the stair foot), exported from md's script: "# key cx cy cz sx sy sz door"
            // then one "piece x y z yaw" line per piece.
            var lines = File.ReadAllLines(Expected);
            int buildings = 0;
            for (int i = 0; i < lines.Length;)
            {
                var h = lines[i++].Split(' ');
                Assert.AreEqual("#", h[0]);
                float F(int k) => float.Parse(h[k], CultureInfo.InvariantCulture);
                var want = new List<string>();
                while (i < lines.Length && !lines[i].StartsWith("#")) { if (lines[i].Length > 0) want.Add(lines[i]); i++; }
                var got = BuildingLayout.Layout(new Vector3(F(2), F(3), F(4)), new Vector3(F(5), F(6), F(7)), int.Parse(h[8]), out _, out _)
                    .Select(p => Line(p.id, p.pos.x, p.pos.y, p.pos.z, p.yaw)).ToList();
                Assert.AreEqual(want.Count, got.Count, h[1]);
                for (int k = 0; k < want.Count; k++) Assert.AreEqual(want[k], got[k], $"{h[1]} piece {k}");
                buildings++;
            }
            Assert.AreEqual(8, buildings);
        }

        [Test] public void Layout_BrokenWallsOnlyOnTheTopStorey_AndNoOldRoofBox()
        {
            var ps = BuildingLayout.Layout(new Vector3(20, 0, 18), new Vector3(12, 10, 14), 1, out var foot, out var st);
            Assert.AreEqual(10.5f, foot.y, 1e-4f);
            Assert.IsTrue(st.HasValue);
            foreach (var p in ps.Where(p => p.id.StartsWith("WallDamaged")))
                Assert.AreEqual(7f, p.pos.y, 1e-3f, "a broken wall below the top storey");
            Assert.IsFalse(ps.Any(p => p.id == "Roof"));
            Assert.AreEqual(2, ps.Count(p => p.id == "Stair_3m5"));
            Assert.AreEqual(1, ps.Count(p => p.id == "WallDoor_4m" || p.id == "WallDoor_2m"));
        }

        [Test] public void Stairs_OnlyInBigEnoughMultiStoreyBuildings()
        {
            Assert.IsNull(BuildingLayout.Stairs(14, 12, 1, 0));   // one storey
            Assert.IsNull(BuildingLayout.Stairs(6, 6, 2, 0));     // too short
            Assert.IsNull(BuildingLayout.Stairs(10, 4, 2, 0));    // too narrow
            var s = BuildingLayout.Stairs(14, 12, 2, 0).Value;
            Assert.AreEqual(0f, s.yaw);
            Assert.AreEqual(2, s.hole.Length);
        }

        [Test] public void Style_IsMdsLookPerCentre()
        {
            Assert.AreEqual(3, BuildingLayout.Style(new Vector3(-20, 0, 15)));
            Assert.AreEqual(2, BuildingLayout.Style(new Vector3(20, 0, 18)));
            Assert.AreEqual(0, BuildingLayout.Style(new Vector3(18, 0, -20)));
            Assert.AreEqual(0, BuildingLayout.Style(new Vector3(-22, 0, -18)));
            Assert.AreEqual(3, BuildingLayout.Style(new Vector3(37, 0, -61)));
            Assert.AreEqual(2, BuildingLayout.Style(new Vector3(-95, 0, 65)));
            Assert.AreEqual(2, BuildingLayout.Style(new Vector3(2.5f, 0, -3.5f)));   // rounds like Python
        }

        [Test] public void FitFootprint_KeepsAtLeast1_5mBetweenBuildings()
        {
            var placed = new[] { new Bounds(new Vector3(-10, 3, 0), new Vector3(14, 6, 12)) };
            float sx = 14, sz = 12;
            Assert.IsTrue(BuildingLayout.FitFootprint(new Vector3(4, 0, 1), ref sx, ref sz, placed));
            float gap = Mathf.Abs(4 - -10) - 7 - sx / 2f;
            Assert.GreaterOrEqual(gap, BuildingLayout.MinGap - 1e-4f);
            Assert.AreEqual(0f, Mathf.Repeat(sx, 2f), 1e-4f, "stays on the 2 m wall grid");
            Assert.AreEqual(12f, sz, "only the axis that needs it shrinks");

            float fx = 10, fz = 10;   // far away: untouched
            Assert.IsTrue(BuildingLayout.FitFootprint(new Vector3(60, 0, 60), ref fx, ref fz, placed));
            Assert.AreEqual(10f, fx); Assert.AreEqual(10f, fz);
        }

        [Test] public void LodRule_SwitchesAtMtsDistances()
        {
            var h = EnvironmentBuilder.DistanceHeights(4f, 3, false);
            Assert.AreEqual(4f / (1.62f * 12f), h[0], 1e-4f);
            Assert.AreEqual(4f / (1.62f * 40f), h[1], 1e-4f);
            Assert.AreEqual(4f / (1.62f * EnvironmentBuilder.CullDistance), h[2], 1e-5f);
            var b = EnvironmentBuilder.DistanceHeights(13f, 3, true);
            Assert.AreEqual(13f / (1.62f * 14f), b[0], 1e-4f);
            Assert.AreEqual(13f / (1.62f * 50f), b[1], 1e-4f);
            Assert.Greater(EnvironmentBuilder.CullDistance, 300f * 1.414f, "never culled inside the battle map");
            var big = EnvironmentBuilder.DistanceHeights(40f, 3, true);   // huge piece: still below 1 and falling
            Assert.Less(big[0], 1f); Assert.Less(big[1], big[0]); Assert.Less(big[2], big[1]);
        }

        [Test] public void KitPieces_HaveNormalLodGroups_FloorPlatesIncluded()
        {
            var kit = Kit();
            foreach (var id in new[] { "Building_FloorPlate_4x4", "Building_FloorPlate_2x2", "Floor_Slab_4x4", "Stair_3m5", "Roof_Deck_4x4", "Room_Desk", "Wall_4m", "Platform_Ramp", "Outpost_TwoStory" })
            {
                Assert.IsTrue(kit.Has(id), id);
                var g = kit.Get(id).GetComponent<LODGroup>();
                Assert.IsNotNull(g, id);
                var lods = g.GetLODs();
                Assert.AreEqual(3, lods.Length, id);
                bool building = id is "Platform_Ramp" or "Outpost_TwoStory";
                Assert.AreEqual(g.size / (1.62f * (building ? 14f : 12f)), lods[0].screenRelativeTransitionHeight, 0.02f, id);
                Assert.Less(lods[2].screenRelativeTransitionHeight, g.size / (1.62f * 300f), $"{id} culls inside the map");
            }
        }

        [Test] public void KitMaterials_GlowAndComeInFourLooks()
        {
            var kit = Kit();
            Assert.AreEqual(4, kit.buildingLooks.Length);
            var a = kit.buildingLooks[0];
            Assert.AreEqual("M_Bld_Kit", a.name);
            Assert.IsNotNull(a.GetTexture("_EmissiveColorMap"), "light strips stay dark without the emission map");
            Assert.Greater(a.GetColor("_EmissiveColor").maxColorComponent, 100f);
            for (int i = 1; i < 4; i++)
            {
                var m = kit.buildingLooks[i];
                Assert.AreNotEqual(a.GetTexture("_BaseColorMap"), m.GetTexture("_BaseColorMap"), m.name);
                Assert.AreEqual(a.GetTexture("_MaskMap"), m.GetTexture("_MaskMap"), m.name);
                Assert.AreEqual(a.GetTexture("_NormalMap"), m.GetTexture("_NormalMap"), m.name);
                Assert.AreEqual(a.GetTexture("_EmissiveColorMap"), m.GetTexture("_EmissiveColorMap"), m.name);
            }
            Assert.IsNull(kit.Look(0));
            Assert.AreEqual(kit.buildingLooks[2], kit.Look(2));
        }

        [Test] public void KitColliders_FromBldColliders_RotatedBoxesIncluded()
        {
            var kit = Kit();
            // The ramp's tilted box and the stair's flight are rotated children.
            foreach (var id in new[] { "Platform_Ramp", "Stair_3m5" })
            {
                var boxes = kit.Get(id).GetComponentsInChildren<BoxCollider>(true);
                Assert.Greater(boxes.Length, 1, id);
                Assert.IsTrue(boxes.Any(b => Quaternion.Angle(b.transform.rotation, Quaternion.identity) > 5f), id + " has no rotated box");
            }
            foreach (var id in new[] { "Building_FloorPlate_4x4", "Floor_Slab_4x4", "Roof_Deck_4x4", "Room_Bunk" })
                Assert.Greater(kit.Get(id).GetComponentsInChildren<BoxCollider>(true).Length, 0, id);
            // The deck of the platform stays where the graybox one was: 10 x 8 m at 4 m.
            var deck = kit.Get("Platform_Ramp").GetComponentsInChildren<BoxCollider>(true).First(b => b.size.x > 9f);
            Assert.AreEqual(4f, deck.transform.TransformPoint(deck.center).y, 0.05f);
        }

        [Test] public void ModularBuilding_PlacesTheKitWithALightPerStorey()
        {
            Kit();
            GrayboxBuilder.Buildings.Clear();
            var root = new GameObject("BuildingKitTest").transform;
            try
            {
                EnvironmentDresser.ModularBuilding(root, new Vector3(-20, 0, 15), new Vector3(14, 7, 12), 0);
                var b = root.GetChild(0);
                Assert.AreEqual(122, b.childCount, "120 pieces and 2 room lights");
                Assert.AreEqual(2, b.GetComponentsInChildren<Light>().Count(l => l.type == LightType.Point && l.shadows == LightShadows.None));
                Assert.IsFalse(b.Cast<Transform>().Any(t => t.name == "Roof"), "the old roof box is gone");
                // Look 3 (_D) on every kit renderer.
                foreach (var r in b.GetComponentsInChildren<MeshRenderer>())
                    Assert.IsFalse(r.sharedMaterials.Any(m => m && m.name == "M_Bld_Kit"), r.name);
                Assert.AreEqual(1, GrayboxBuilder.Buildings.Count);
            }
            finally { Object.DestroyImmediate(root.gameObject); GrayboxBuilder.Buildings.Clear(); }
        }
    }
}
