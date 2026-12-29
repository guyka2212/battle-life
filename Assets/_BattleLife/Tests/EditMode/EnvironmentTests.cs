using System.Linq;
using BattleLife.Core;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    public class EnvironmentDresserTests
    {
        [Test] public void SplitWall_UsesFourMetrePiecesWithOneTwoInTheMiddle()
        {
            CollectionAssert.AreEqual(new[] { 4f, 4f, 4f }, EnvironmentDresser.SplitWall(12f));
            CollectionAssert.AreEqual(new[] { 4f, 2f, 4f, 4f }, EnvironmentDresser.SplitWall(14f));
            CollectionAssert.AreEqual(new[] { 2f }, EnvironmentDresser.SplitWall(2f));
            foreach (var len in new[] { 4f, 6f, 8f, 10f, 16f, 22f })
                Assert.AreEqual(len, EnvironmentDresser.SplitWall(len).Sum(), 1e-4f, $"length {len}");
        }

        [Test] public void Footprint_SnapsDownToTheTwoMetreGrid()
        {
            Assert.AreEqual(14f, EnvironmentDresser.SnapFootprint(15f));
            Assert.AreEqual(8f, EnvironmentDresser.SnapFootprint(9f));
            Assert.AreEqual(12f, EnvironmentDresser.SnapFootprint(12f));
            Assert.AreEqual(4f, EnvironmentDresser.SnapFootprint(3f));
        }

        [Test] public void Height_BecomesWholeStoreys()
        {
            Assert.AreEqual(1, EnvironmentDresser.Storeys(4f));
            Assert.AreEqual(2, EnvironmentDresser.Storeys(6f));
            Assert.AreEqual(2, EnvironmentDresser.Storeys(7f));
            Assert.AreEqual(3, EnvironmentDresser.Storeys(10f));
            Assert.AreEqual(1, EnvironmentDresser.Storeys(0.5f));
        }

        [Test] public void RotatedBounds_SwapsExtentsOnQuarterTurns()
        {
            var b = EnvironmentDresser.RotatedBounds(Vector3.zero, new Vector3(12, 4, 8), 90f);
            Assert.AreEqual(8f, b.size.x, 1e-4f);
            Assert.AreEqual(12f, b.size.z, 1e-4f);
            Assert.AreEqual(2f, b.center.y, 1e-4f);
            Assert.AreEqual(12f, EnvironmentDresser.RotatedBounds(Vector3.zero, new Vector3(12, 4, 8), 180f).size.x, 1e-4f);
        }

        [Test] public void SeedFor_IsStableAndPositionDependent()
        {
            Assert.AreEqual(EnvironmentDresser.SeedFor(new Vector3(1, 0, 2)), EnvironmentDresser.SeedFor(new Vector3(1, 0, 2)));
            Assert.AreNotEqual(EnvironmentDresser.SeedFor(new Vector3(1, 0, 2)), EnvironmentDresser.SeedFor(new Vector3(2, 0, 1)));
        }

        [Test] public void ZombiesGround_SpawnPadStreetsAndBuildingFloors()
        {
            GrayboxBuilder.Buildings.Clear();
            GrayboxBuilder.Buildings.Add(new Bounds(new Vector3(-20, 3.5f, 15), new Vector3(14, 7, 12)));
            try
            {
                Assert.AreEqual("FloorPlate_4x4_Hazard", EnvironmentDresser.ZombiesGroundAt(new Vector3(0, 0, -4)));
                Assert.AreEqual("Ground_Concrete_4x4", EnvironmentDresser.ZombiesGroundAt(new Vector3(0, 0, 30)));
                Assert.IsNull(EnvironmentDresser.ZombiesGroundAt(new Vector3(-20, 0, 16)), "buildings bring their own floor plates");
                StringAssert.StartsWith("Ground_", EnvironmentDresser.ZombiesGroundAt(new Vector3(-36, 0, 36)));
            }
            finally { GrayboxBuilder.Buildings.Clear(); }
        }

        [Test] public void IsFree_RespectsBuildingsReservationsAndKeepOut()
        {
            GrayboxBuilder.Buildings.Clear();
            EnvironmentDresser.Reset();
            GrayboxBuilder.Buildings.Add(new Bounds(new Vector3(0, 2, 0), new Vector3(8, 4, 8)));
            EnvironmentDresser.Reserve(new Vector3(20, 0, 0), 2f);
            EnvironmentDresser.ReserveBox(new Bounds(new Vector3(-20, 0, 0), new Vector3(4, 4, 4)));
            try
            {
                Assert.IsFalse(EnvironmentDresser.IsFree(new Vector3(0, 0, 0), 1f));
                Assert.IsFalse(EnvironmentDresser.IsFree(new Vector3(21, 0, 0), 1f));
                Assert.IsFalse(EnvironmentDresser.IsFree(new Vector3(-20, 0, 1), 0.5f));
                Assert.IsTrue(EnvironmentDresser.IsFree(new Vector3(10, 0, 10), 1f));
            }
            finally { GrayboxBuilder.Buildings.Clear(); EnvironmentDresser.Reset(); }
        }

        [Test] public void KitIds_StripModelPrefixes()
        {
            Assert.AreEqual("Wall_4m", EnvironmentKit.IdFor("SM_Env_Wall_4m"));
            Assert.AreEqual("Grass_Tall", EnvironmentKit.IdFor("SM_Fol_Grass_Tall"));
            Assert.AreEqual("StreetLight", EnvironmentKit.IdFor("SM_Prop_StreetLight"));
        }
    }

    /// Checks the built kit (Battle Life/Build Environment) the arenas load at runtime.
    public class EnvironmentKitTests
    {
        static EnvironmentKit Kit()
        {
            EnvironmentKit.ResetCache();
            var kit = EnvironmentKit.Load();
            if (!kit) Assert.Ignore("EnvironmentKit not built yet (Battle Life/Build Environment)");
            return kit;
        }

        static readonly string[] Used =
        {
            "Wall_2m", "Wall_4m", "WallWindow_2m", "WallWindow_4m", "WallDoor_2m", "WallDoor_4m", "WallDamaged_2m", "WallDamaged_4m",
            "Wall_CornerPillar", "Outpost_TwoStory", "Outpost_Wide", "WatchTower", "JerseyBarrier_2m", "JerseyBarrier_Damaged_2m",
            "Sandbags_2m", "Sandbags_Curve90", "RuinedWallLow_4m", "Ground_Concrete_4x4", "Ground_DirtGravel_4x4", "Ground_GrassDirt_4x4",
            "FloorPlate_4x4", "FloorPlate_4x4_Hazard", "Grass_Short", "Grass_Tall", "Grass_Dry", "Bush_Green", "Bush_Dry",
            "Tree_Dead_Snag", "Tree_Dead_Wide", "Tree_Living", "Rock_Small", "Rock_Medium", "Rock_Large", "Crate_SciFi", "Crate_Wood",
            "Barrel_Painted", "Barrel_Rusted", "CarWreck_Burned", "StreetLight", "StreetLight_Broken", "DebrisPile_Small", "DebrisPile_Large",
        };

        [Test] public void Kit_HasEveryPieceTheDresserPlaces()
        {
            var kit = Kit();
            foreach (var id in Used) Assert.IsTrue(kit.Has(id), $"missing {id}");
            Assert.IsNotNull(kit.wallSkin); Assert.IsNotNull(kit.roofSkin); Assert.IsNotNull(kit.groundSkin);
        }

        [Test] public void SolidPieces_HaveColliders_FoliageAndGroundDoNot()
        {
            var kit = Kit();
            foreach (var id in new[] { "Wall_4m", "WallWindow_4m", "Outpost_TwoStory", "Outpost_Wide", "WatchTower", "JerseyBarrier_2m", "Sandbags_Curve90", "Rock_Large", "CarWreck_Burned", "Tree_Living", "StreetLight" })
                Assert.Greater(kit.Get(id).GetComponentsInChildren<BoxCollider>(true).Length, 0, id);
            foreach (var id in new[] { "Grass_Tall", "Bush_Green", "Ground_Concrete_4x4", "FloorPlate_4x4" })
                Assert.AreEqual(0, kit.Get(id).GetComponentsInChildren<Collider>(true).Length, id);
        }

        [Test] public void Models_HaveLodGroupsThatCull()
        {
            var kit = Kit();
            foreach (var id in new[] { "Wall_4m", "Outpost_TwoStory", "WatchTower", "Rock_Large", "Tree_Living", "Grass_Tall", "StreetLight" })
            {
                var g = kit.Get(id).GetComponent<LODGroup>();
                Assert.IsNotNull(g, id);
                var lods = g.GetLODs();
                Assert.Greater(lods[^1].screenRelativeTransitionHeight, 0f, $"{id} never culls");
                foreach (var l in lods) Assert.Greater(l.renderers.Length, 0, id);
            }
        }

        [Test] public void Stairs_AreWalkableByThePlayerAndNavMesh()
        {
            // Stair ramps are the rotated collider boxes that tilt up (not the flat ones, not the collapsed roof slab).
            var kit = Kit();
            // md's building kit: the flight runs along the box's X (Stair_3m5, the two-storey outpost) or Z (the
            // tower); railings are the thin boxes beside it.
            foreach (var id in new[] { "Outpost_TwoStory", "WatchTower", "Stair_3m5" })
            {
                var ramps = kit.Get(id).GetComponentsInChildren<BoxCollider>(true)
                    .Where(b => b.transform.name.StartsWith("Box_") && Mathf.Max(b.size.x, b.size.z) > 5f && Mathf.Min(b.size.x, b.size.z) > 1f)
                    .Select(b => Vector3.Angle(b.transform.rotation * Vector3.up, Vector3.up)).ToArray();
                Assert.Greater(ramps.Length, 0, $"{id}: no stair ramp");
                foreach (var a in ramps)
                {
                    Assert.Less(a, 45f, $"{id}: ramp {a:F1} deg is steeper than the NavMesh agent slope");
                    Assert.Greater(a, 15f, $"{id}: ramp {a:F1} deg looks like a floor, not stairs");
                }
            }
        }

        [Test] public void FoliageMaterials_AreAlphaClippedAndDoubleSided()
        {
            var kit = Kit();
            foreach (var id in new[] { "Grass_Tall", "Bush_Green", "Tree_Living" })
            {
                var leaf = kit.Get(id).GetComponentsInChildren<Renderer>(true).SelectMany(r => r.sharedMaterials)
                    .FirstOrDefault(m => m && (m.name.Contains("GrassAtlas") || m.name.Contains("LeafAtlas")));
                Assert.IsNotNull(leaf, id);
                Assert.AreEqual(1f, leaf.GetFloat("_AlphaCutoffEnable"), id);
                Assert.AreEqual(1f, leaf.GetFloat("_DoubleSidedEnable"), id);
            }
        }

        [Test] public void StreetLight_HasAnUnshadowedSpotUnderTheHead()
        {
            var kit = Kit();
            var l = kit.Get("StreetLight").GetComponentInChildren<Light>(true);
            Assert.IsNotNull(l);
            Assert.AreEqual(LightType.Spot, l.type);
            Assert.AreEqual(LightShadows.None, l.shadows);
            Assert.Greater(l.transform.localPosition.y, 5f);
            Assert.IsNull(kit.Get("StreetLight_Broken").GetComponentInChildren<Light>(true), "the broken light stays dark");
        }
    }
}
