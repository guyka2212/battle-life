using BattleLife.Weapons;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// md's 2026-12-22 Sniper and LMG models: finer sniper dot, rifle-class right hand moved into view.
    public class ViewModelFixTests
    {
        [Test] public void SniperDot_IsAThirdOfTheOthers()
        {
            Assert.AreEqual(0.0004f, ViewModelMath.RedDotScale("wpn_sniper_longbow"), 1e-7f);
            foreach (var id in new[] { "wpn_lmg_bulwark", "wpn_ar_vanguard", "wpn_smg_wasp", "wpn_pistol_m9" })
                Assert.AreEqual(0.0012f, ViewModelMath.RedDotScale(id), 1e-7f, id);
        }

        [Test] public void RifleHip_IsNudgedUpAndForward_PistolUnchanged()
        {
            Assert.AreEqual(new Vector3(0f, 0.03f, 0.10f), ViewModelMath.HipNudge("Rifle"));
            Assert.AreEqual(new Vector3(0f, 0.055f, -0.03f), ViewModelMath.HipNudge("Pistol"));
            Assert.AreEqual(new Vector3(0f, 0.02f, 0.05f), ViewModelMath.HipNudge("Shotgun"));
            Assert.AreEqual(Vector3.zero, ViewModelMath.HipNudge("Unknown"));
        }
    }
}
