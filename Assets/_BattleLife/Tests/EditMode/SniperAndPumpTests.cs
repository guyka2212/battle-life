using System.Linq;
using NUnit.Framework;
using UnityEngine;
using BattleLife.Characters;
using BattleLife.Weapons;

namespace BattleLife.Tests
{
    /// md's remade sniper (2026-12-25: separate bolt and magazine, glass scope, authored grip, 9 baked skins, LODs) and
    /// the shotgun pump driven by md's per-frame pump_mm from SK_FP_Arms_Anims.json.
    public class SniperAndPumpTests
    {
        static Transform Find(GameObject g, string n) => g.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == n);

        // ---------------------------------------------------------------- sniper

        [Test] public void Sniper_SocketsBoltMagAndGlassScope()
        {
            var g = WeaponViews.Load().sniper;
            Assert.AreEqual("SM_Wpn_Sniper", g.name);
            foreach (var s in new[] { "Socket_Muzzle", "Socket_ADS", "Socket_Eject", "Socket_Grip_R", "Socket_Grip_L" }) Assert.IsNotNull(Find(g, s), s);
            foreach (var part in new[] { "SM_Wpn_Sniper_Bolt", "SM_Wpn_Sniper_Mag" })
            {
                var t = Find(g, part);
                Assert.IsNotNull(t, part); Assert.AreEqual(g.transform, t.parent, part); Assert.IsNotNull(t.GetComponent<Renderer>(), part);
            }
            Assert.IsTrue(g.GetComponentsInChildren<Renderer>(true).Any(r => r.sharedMaterials.Any(m => m && m.name.Contains("Glass"))), "glass scope");
            // the scope, eye relief, red dot and hip nudge stay as they were
            Assert.AreEqual(22f, WeaponViews.AdsFov("wpn_sniper_longbow"));
            Assert.AreEqual(0.0004f, ViewModelMath.RedDotScale("wpn_sniper_longbow"));
            Assert.AreEqual(new Vector3(0f, 0.03f, 0.10f), ViewModelMath.HipNudge(WeaponViews.Load().ArmsFor("wpn_sniper_longbow").set));
            Assert.AreEqual("Rifle", WeaponViews.BodySetName("wpn_sniper_longbow"));
        }

        [Test] public void Sniper_GripRotationOn_ForItsAuthoredGrip()
        {
            var g = WeaponViews.Load().sniper;
            // CharacterAnimator: _gripRot = grip && (IsRemadeGun || GripRotationAuthored)
            Assert.IsTrue(WeaponSkinSet.IsRemadeGun(g), "remade: Socket_Grip_L's rotation is authored for the hand");
            var grip = Find(g, "Socket_Grip_L");
            Assert.AreNotEqual(Quaternion.identity, grip.localRotation);
            Assert.Greater(grip.localPosition.z, 0.15f, "on the fore-end, ahead of the magazine");
        }

        [Test] public void Sniper_NineBakedSkins_OnBoltAndMag_AndLodsKeepTheBolt()
        {
            var set = WeaponSkinSet.Load();
            CollectionAssert.AreEquivalent(new[] { "Gunmetal", "Spartan", "TigerStripe", "ArcticCamo", "CarbonWeave", "EmberWasp", "NeonCyan", "NeonPulse", "Riftline" },
                set.skins.Where(s => s.mesh == "SM_Wpn_Sniper").Select(s => s.name).ToList());
            var views = WeaponViews.Load();
            var gun = Object.Instantiate(views.sniper);
            try
            {
                set.Apply(gun, "ArcticCamo", "SM_Wpn_Sniper");
                foreach (var part in new[] { "SM_Wpn_Sniper_Bolt", "SM_Wpn_Sniper_Mag" })
                    foreach (var m in Find(gun, part).GetComponent<Renderer>().sharedMaterials) StringAssert.EndsWith("ArcticCamo", m.name, part);
                var lods = views.LodsFor(views.sniper);
                Assert.AreEqual(2, lods.Length);
                var g = CharacterAnimator.AddGunLods(gun, views.sniper, "ArcticCamo");
                Assert.AreEqual(3, g.GetLODs().Length);
                Assert.IsTrue(g.GetLODs()[2].renderers.Any(r => r.name == "SM_Wpn_Sniper_Bolt"), "LOD2 keeps its bolt");
            }
            finally { Object.DestroyImmediate(gun); }
        }

        // ---------------------------------------------------------------- pump

        [Test] public void Pump_TravelComesFromMdsJson()
        {
            var views = WeaponViews.Load();
            Assert.IsNotNull(views.armsAnimsJson, "SK_FP_Arms_Anims.json referenced by WeaponViews");
            var c = views.PumpFor(views.ArmsFor("wpn_shotgun_breach").fire.name);
            Assert.IsNotNull(c);
            Assert.AreEqual(60f, c.fps);
            Assert.AreEqual(c.Frames, c.mm.Length);
            Assert.AreEqual((c.Frames - 1) / c.fps, c.seconds, 1e-3f, "frames, fps and length agree");
            int peak = System.Array.IndexOf(c.mm, c.mm.Max());
            Assert.AreEqual(c.mm[peak], c.MmAt(peak / c.fps), 1e-4f);
            Assert.AreEqual((c.mm[3] + c.mm[4]) * 0.5f, c.MmAt(3.5f / c.fps), 1e-4f, "linear between frames");
            Assert.AreEqual(c.mm[c.Frames - 1], c.MmAt(10f), 1e-4f, "after the clip: its last value");
            Assert.IsNull(views.PumpFor("A_FP_Rifle_Fire"), "a clip without pump_mm");
        }

        [Test] public void Pump_LongerClip_NeedsNoCodeChange()
        {
            // md is lengthening the clip to 0.5 s: 31 frames at 60 fps, clip-level fps, extra fields, nested objects
            var vals = Enumerable.Range(0, 31).Select(i => (i == 15 ? 50f : i * 1.5f).ToString(System.Globalization.CultureInfo.InvariantCulture));
            string json = "{\"note\":\"x\",\"fps\":30,\"clips\":{\"A_FP_Rifle_Fire\":{\"seconds\":0.2,\"pump_mm\":[9,9]},"
                        + "\"A_FP_Shotgun_Fire\":{\"contacts\":{\"left\":[0,1]},\"fps\":60,\"seconds\":0.5,\"frames\":31,\"pump_mm\":[" + string.Join(",", vals) + "]}}}";
            var c = ViewModelMath.ParsePump(json, "A_FP_Shotgun_Fire");
            Assert.AreEqual(31, c.Frames); Assert.AreEqual(60f, c.fps); Assert.AreEqual(0.5f, c.seconds, 1e-4f);
            Assert.AreEqual(50f, c.MmAt(0.25f), 1e-4f, "the peak at 0.25 s, past the old 0.2 s end");
            Assert.AreEqual(45f, c.MmAt(0.5f), 1e-4f);
            Assert.AreEqual(30f, ViewModelMath.ParsePump("{\"fps\":30,\"clips\":{\"A\":{\"pump_mm\":[0,1]}}}", "A").fps, "the file's fps when the clip has none");
            // the fire layer stays up for the clip's own length, so nothing stops a 0.5 s clip at 0.2 s
            Assert.AreEqual(1f, ViewModelMath.Weights(0f, true, 0f, false, 0.45f, 0.5f, 0f, 0f, 0.016f).fire);
        }

        [Test] public void Pump_BackAtRest_AfterReloadAndWeaponChange_AndOutsideTheShot()
        {
            var c = new ViewModelMath.PumpCurve { fps = 60f, mm = new[] { 0f, 20f, 45f, 20f, 0f }, seconds = 4f / 60f };
            var rest = new Vector3(0f, -0.02f, 0.30f);
            Assert.AreEqual(rest + Vector3.back * 0.045f, ViewModelMath.PumpPosition(rest, c, 2f / 60f, 1f, 0f), "45 mm toward the stock");
            Assert.AreEqual(rest + Vector3.back * 0.0225f, ViewModelMath.PumpPosition(rest, c, 2f / 60f, 0.5f, 0f), "times the fire layer");
            Assert.AreEqual(rest, ViewModelMath.PumpPosition(rest, c, 2f / 60f, 1f, 1f), "reloading: at rest");
            Assert.AreEqual(rest + Vector3.back * 0.0225f, ViewModelMath.PumpPosition(rest, c, 2f / 60f, 1f, 0.5f), "reload fading in");
            Assert.AreEqual(rest, ViewModelMath.PumpPosition(rest, null, 0f, 1f, 0f), "no curve");
            // weapon change: the view model sets the time since the shot to 99 s, so the fire layer is down
            float fireW = ViewModelMath.Weights(0f, true, 0f, false, 99f, 0.2f, 0f, 0f, 0.016f).fire;
            Assert.AreEqual(0f, fireW);
            Assert.AreEqual(rest, ViewModelMath.PumpPosition(rest, c, 0.2f, fireW, 0f));
        }
    }
}
