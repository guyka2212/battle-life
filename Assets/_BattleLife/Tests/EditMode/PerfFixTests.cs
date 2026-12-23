using BattleLife.UI;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// QA 2026-12-22 group E: the HUD makes no garbage on a frame where nothing it shows has changed.
    public class PerfFixTests
    {
        [Test] public void TextCache_RebuildsOnlyWhenTheValueChanges()
        {
            var c = new TextCache();
            string a = c.Get(12, n => "AMMO " + n);
            Assert.AreSame(a, c.Get(12, n => "AMMO " + n));
            Assert.AreEqual("AMMO 11", c.Get(11, n => "AMMO " + n));
            string name = "Vanguard AR";
            string up = c.Get(name, s => s.ToUpper());
            Assert.AreEqual("VANGUARD AR", up);
            Assert.AreSame(up, c.Get(name, s => s.ToUpper()));
        }

        [Test] public void TextCache_SameValue_AllocatesNothing()
        {
            var c = new TextCache();
            c.Get(250, n => "$ " + n);
            long before = System.GC.GetAllocatedBytesForCurrentThread();
            for (int i = 0; i < 1000; i++) c.Get(250, n => "$ " + n);
            Assert.AreEqual(0, System.GC.GetAllocatedBytesForCurrentThread() - before);
        }

        [Test] public void DerivedStyles_AreMadeOnce()
        {
            var src = new GUIStyle { fontSize = 12, alignment = TextAnchor.UpperLeft };
            var a = HudStyles.Derive(src, TextAnchor.MiddleRight);
            Assert.AreSame(a, HudStyles.Derive(src, TextAnchor.MiddleRight));
            Assert.AreEqual(TextAnchor.MiddleRight, a.alignment);
            Assert.AreEqual(12, a.fontSize);
            var b = HudStyles.Derive(src, TextAnchor.MiddleCenter, 26);
            Assert.AreNotSame(a, b);
            Assert.AreEqual(26, b.fontSize);
            Assert.AreEqual(12, src.fontSize, "the source style is untouched");
        }
    
        // Battle for Life 2026-12-23: one-time garbage spikes on the first fight (~1.6 MB) and first kill (~3.5 MB).
        [Test] public void HudGlyphs_WarmEveryPrintableAscii_IncludingTheKillFeedArrow()
        {
            Assert.AreEqual(95, HudGlyphs.Warm.Length);
            for (char c = ' '; c <= '~'; c++) StringAssert.Contains(c.ToString(), HudGlyphs.Warm);
            StringAssert.Contains(">", HudGlyphs.Warm);
        }

        [Test] public void FxPrewarm_RunsForMatchScenesOnly()
        {
            Assert.IsFalse(BattleLife.Fx.FxPrewarm.ShouldPrewarm("MainMenu"));
            Assert.IsFalse(BattleLife.Fx.FxPrewarm.ShouldPrewarm(""));
            Assert.IsFalse(BattleLife.Fx.FxPrewarm.ShouldPrewarm(null));
            Assert.IsTrue(BattleLife.Fx.FxPrewarm.ShouldPrewarm("BattleForLife_Graybox"));
            Assert.IsTrue(BattleLife.Fx.FxPrewarm.ShouldPrewarm("Zombies_Graybox"));
        }

        [Test] public void DecalPrewarm_CoversEveryTextureAHitCanPlace()
        {
            var names = new System.Collections.Generic.List<string>(BattleLife.Fx.Decals.TextureNames);
            foreach (BattleLife.Fx.SurfaceKind k in System.Enum.GetValues(typeof(BattleLife.Fx.SurfaceKind)))
                CollectionAssert.Contains(names, BattleLife.Fx.Decals.HoleTexture(k), k.ToString());
            CollectionAssert.Contains(names, "blood_splat");
        }
    }
}
