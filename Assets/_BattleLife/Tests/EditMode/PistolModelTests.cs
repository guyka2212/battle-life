using System.Linq;
using NUnit.Framework;
using UnityEngine;
using BattleLife.Characters;
using BattleLife.Weapons;

namespace BattleLife.Tests
{
    /// md's remade pistol (2026-12-24): separate magazine, glass sight, brass from the top port, 9 baked skins in
    /// the rifle's format, LOD1/LOD2 on other players' guns - for both guns of the pair.
    public class PistolModelTests
    {
        static Transform Find(GameObject g, string n) => g.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == n);

        [Test] public void Pistol_SocketsMagAndGlassSight()
        {
            var p = WeaponViews.Load().pistol;
            Assert.AreEqual("SM_Wpn_Pistol", p.name);
            foreach (var s in new[] { "Socket_Muzzle", "Socket_ADS", "Socket_Eject", "Socket_Grip_R", "Socket_Grip_L" }) Assert.IsNotNull(Find(p, s), s);
            Assert.IsNotNull(Find(p, "SM_Wpn_Pistol_Mag"), "separate magazine for the reload");
            Assert.IsTrue(p.GetComponentsInChildren<Renderer>(true).Any(r => r.sharedMaterials.Any(m => m && m.name.Contains("Glass"))),
                "a real glass sight: aimed through Socket_ADS, no holo frame");
        }

        [Test] public void Pistol_BrassLeavesFromTheTopPort()
        {
            var p = WeaponViews.Load().pistol;
            var eject = Find(p, "Socket_Eject").localPosition; var muzzle = Find(p, "Socket_Muzzle").localPosition;
            Assert.Greater(eject.y, muzzle.y, "port above the bore line, on the slide's top");
            Assert.AreEqual(0f, eject.x, 0.005f, "centred on the slide");
        }

        [Test] public void Pistol_NineBakedSkins_SharedNormalAndMask()
        {
            var set = WeaponSkinSet.Load();
            var baked = set.skins.Where(s => s.mesh == "SM_Wpn_Pistol").Select(s => s.name).ToList();
            CollectionAssert.AreEquivalent(new[] { "Gunmetal", "Spartan", "TigerStripe", "ArcticCamo", "CarbonWeave", "EmberWasp", "NeonCyan", "NeonPulse", "Riftline" }, baked);
            var maps = set.meshMaps.FirstOrDefault(m => m.mesh == "SM_Wpn_Pistol");
            Assert.IsNotNull(maps); Assert.IsNotNull(maps.normalMap); Assert.IsNotNull(maps.maskMap);
        }

        [Test] public void Pistol_OtherPlayersGetMdsLods_SkinnedAndWithoutExtraSockets()
        {
            var views = WeaponViews.Load();
            var lods = views.LodsFor(views.pistol);
            Assert.AreEqual(2, lods.Length);
            Assert.AreEqual("SM_Wpn_Pistol_LOD1", lods[0].name); Assert.AreEqual("SM_Wpn_Pistol_LOD2", lods[1].name);
            var gun = Object.Instantiate(views.pistol);
            try
            {
                var g = CharacterAnimator.AddGunLods(gun, views.pistol, "NeonPulse");
                Assert.IsNotNull(g);
                var levels = g.GetLODs();
                Assert.AreEqual(3, levels.Length);
                var body1 = levels[1].renderers.SelectMany(r => r.sharedMaterials).First(m => m && m.name.StartsWith("M_Wpn_Body"));
                StringAssert.EndsWith("NeonPulse", body1.name);
                Assert.AreEqual(1, gun.GetComponentsInChildren<Transform>(true).Count(t => t.name == "Socket_Eject"), "one port: the full gun's");
            }
            finally { Object.DestroyImmediate(gun); }
        }
    }
}
