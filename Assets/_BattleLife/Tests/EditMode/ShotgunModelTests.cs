using System.Linq;
using NUnit.Framework;
using UnityEngine;
using BattleLife.Characters;
using BattleLife.Weapons;

namespace BattleLife.Tests
{
    /// md's remade shotgun (2026-12-25): separate pump and magazine, glass sight, authored pump grip, 9 baked skins in the
    /// rifle's format on every part, LOD1/LOD2 on other players' guns.
    public class ShotgunModelTests
    {
        static Transform Find(GameObject g, string n) => g.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == n);

        [Test] public void Shotgun_SocketsPumpAndGlassSight()
        {
            var g = WeaponViews.Load().shotgun;
            Assert.AreEqual("SM_Wpn_Shotgun", g.name);
            Assert.IsTrue(WeaponSkinSet.IsRemadeGun(g));
            foreach (var s in new[] { "Socket_Muzzle", "Socket_ADS", "Socket_Eject", "Socket_Grip_R", "Socket_Grip_L" }) Assert.IsNotNull(Find(g, s), s);
            var pump = Find(g, "SM_Wpn_Shotgun_Pump");
            Assert.IsNotNull(pump, "the pump is its own part");
            Assert.AreEqual(g.transform, pump.parent);
            Assert.IsNotNull(pump.GetComponent<Renderer>());
            Assert.IsTrue(g.GetComponentsInChildren<Renderer>(true).Any(r => r.sharedMaterials.Any(m => m && m.name.Contains("Glass"))),
                "a real glass sight: aimed through Socket_ADS, no holo frame");
        }

        [Test] public void Shotgun_GripOnThePump()
        {
            var g = WeaponViews.Load().shotgun;
            var grip = Find(g, "Socket_Grip_L"); var pump = Find(g, "SM_Wpn_Shotgun_Pump");
            var b = pump.GetComponent<Renderer>().bounds;
            Assert.LessOrEqual(Mathf.Abs(grip.position.z - b.center.z), b.extents.z + 0.01f, "left hand along the pump");
            Assert.AreNotEqual(Quaternion.identity, grip.localRotation, "md authored the hand turn");
        }

        [Test] public void Shotgun_NineBakedSkins_OnEveryPart()
        {
            var set = WeaponSkinSet.Load();
            var baked = set.skins.Where(s => s.mesh == "SM_Wpn_Shotgun").Select(s => s.name).ToList();
            CollectionAssert.AreEquivalent(new[] { "Gunmetal", "Spartan", "TigerStripe", "ArcticCamo", "CarbonWeave", "EmberWasp", "NeonCyan", "NeonPulse", "Riftline" }, baked);
            var maps = set.meshMaps.FirstOrDefault(m => m.mesh == "SM_Wpn_Shotgun");
            Assert.IsNotNull(maps); Assert.IsNotNull(maps.normalMap); Assert.IsNotNull(maps.maskMap);
            var gun = Object.Instantiate(WeaponViews.Load().shotgun);
            try
            {
                set.Apply(gun, "TigerStripe", "SM_Wpn_Shotgun");
                foreach (var part in new[] { "SM_Wpn_Shotgun_Pump", "SM_Wpn_Shotgun_Mag" })
                    foreach (var m in Find(gun, part).GetComponent<Renderer>().sharedMaterials)
                        StringAssert.EndsWith("TigerStripe", m.name, part);
            }
            finally { Object.DestroyImmediate(gun); }
        }

        [Test] public void Shotgun_OtherPlayersGetMdsLods_WithPump()
        {
            var views = WeaponViews.Load();
            var lods = views.LodsFor(views.shotgun);
            Assert.AreEqual(2, lods.Length);
            Assert.AreEqual("SM_Wpn_Shotgun_LOD1", lods[0].name); Assert.AreEqual("SM_Wpn_Shotgun_LOD2", lods[1].name);
            var gun = Object.Instantiate(views.shotgun);
            try
            {
                var g = CharacterAnimator.AddGunLods(gun, views.shotgun, "NeonPulse");
                Assert.IsNotNull(g);
                var levels = g.GetLODs();
                Assert.AreEqual(3, levels.Length);
                Assert.IsTrue(levels[1].renderers.Any(r => r.name == "SM_Wpn_Shotgun_Pump"), "LOD1 keeps its pump");
                var body1 = levels[1].renderers.SelectMany(r => r.sharedMaterials).First(m => m && m.name.StartsWith("M_Wpn_Body"));
                StringAssert.EndsWith("NeonPulse", body1.name);
            }
            finally { Object.DestroyImmediate(gun); }
        }
    }
}
