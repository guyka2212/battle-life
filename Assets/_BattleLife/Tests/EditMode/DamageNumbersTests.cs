using System.IO;
using BattleLife.Core;
using BattleLife.Fx;
using BattleLife.Network;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    public class DamageNumbersTests
    {
        [Test] public void Applied_IsCappedByHealthLeft()
        {
            Assert.AreEqual(30f, DamageNumberPool.Applied(30f, 52f));
            Assert.AreEqual(26f, DamageNumberPool.Applied(100f, 26f));
            Assert.AreEqual(0f, DamageNumberPool.Applied(0f, 10f));
            Assert.AreEqual("1", DamageNumberPool.Format(0.3f), "a scratch still shows 1");
            Assert.AreEqual("52", DamageNumberPool.Format(52.4f));
        }

        [Test] public void Router_ReportsAppliedDamage_HeadAndKill_WithOverkillCap()
        {
            var target = new GameObject("T"); var me = new GameObject("Me");
            try
            {
                var h = target.AddComponent<Health>(); h.ResetHealth(40f);
                me.AddComponent<Combatant>().team = 1;
                float got = -1; bool head = false, kill = false; GameObject who = null;
                void On(GameObject a, Health t, float d, bool hd, bool k) { who = a; got = d; head = hd; kill = k; }
                DamageRouter.Dealt += On;
                try
                {
                    DamageRouter.ApplyLocal(h, 25f, me, false);
                    Assert.AreEqual(25f, got); Assert.IsFalse(kill); Assert.AreSame(me, who);
                    DamageRouter.ApplyLocal(h, 100f, me, true);
                    Assert.AreEqual(15f, got, "only the 15 hp that were left");
                    Assert.IsTrue(head); Assert.IsTrue(kill);
                    got = -1;
                    DamageRouter.ApplyLocal(h, 50f, me, false);
                    Assert.AreEqual(-1f, got, "a dead target reports nothing");
                }
                finally { DamageRouter.Dealt -= On; }
            }
            finally { Object.DestroyImmediate(target); Object.DestroyImmediate(me); }
        }

        [Test] public void Router_TeamMateHit_ReportsNothing()
        {
            var mate = new GameObject("Mate"); var me = new GameObject("Me");
            try
            {
                var h = mate.AddComponent<Health>(); h.ResetHealth(100f);
                mate.AddComponent<Combatant>().team = 2;
                me.AddComponent<Combatant>().team = 2;
                int calls = 0;
                void On(GameObject a, Health t, float d, bool hd, bool k) => calls++;
                DamageRouter.Dealt += On;
                try { DamageRouter.ApplyLocal(h, 30f, me, false); }
                finally { DamageRouter.Dealt -= On; }
                Assert.AreEqual(0, calls);
                Assert.AreEqual(100f, h.Current);
            }
            finally { Object.DestroyImmediate(mate); Object.DestroyImmediate(me); }
        }

        [Test] public void QuickHits_OnOneTarget_MergeIntoOneGrowingNumber()
        {
            var pool = new DamageNumberPool();
            object zombie = new object(), other = new object();
            int a = pool.Add(zombie, 12f, false, false, 0f);
            for (int p = 1; p < 9; p++) Assert.AreEqual(a, pool.Add(zombie, 12f, false, false, 0.001f * p), "shotgun pellets merge");
            Assert.AreEqual(108f, pool.Items[a].amount, 1e-4f);
            Assert.AreEqual(9, pool.Items[a].hits);
            Assert.AreEqual(a, pool.Add(zombie, 26f, true, false, 0.3f), "auto fire within the window keeps merging");
            Assert.IsTrue(pool.Items[a].head, "a head shot upgrades the style");
            Assert.AreNotEqual(a, pool.Add(other, 5f, false, false, 0.31f), "another target gets its own number");
            int b = pool.Add(zombie, 26f, false, false, 0.3f + DamageNumberPool.MergeWindow + 0.05f);
            Assert.AreNotEqual(a, b, "after a pause a new number starts");
            Assert.AreEqual(b, pool.Add(zombie, 10f, false, true, 0.75f));
            Assert.IsTrue(pool.Items[b].kill);
            Assert.AreNotEqual(b, pool.Add(zombie, 4f, false, false, 0.8f), "nothing merges into a kill number");
        }

        [Test] public void Pool_IsCapped_AndNumbersExpire()
        {
            var pool = new DamageNumberPool();
            for (int i = 0; i < 100; i++) pool.Add(new object(), 10f, false, false, i * 0.01f);
            Assert.AreEqual(DamageNumberPool.DefaultCapacity, pool.ActiveCount(1f));
            Assert.AreEqual(0, pool.ActiveCount(1f + DamageNumberPool.Life + 0.01f));
            Assert.AreEqual(-1, pool.Add(new object(), 0f, false, false, 3f), "zero damage shows nothing");
        }

        [Test] public void Animation_PopsDriftsAndFadesUnderASecond()
        {
            Assert.Greater(DamageNumberPool.Pop(0f), 1.3f);
            Assert.AreEqual(1f, DamageNumberPool.Pop(0.2f), 1e-4f);
            Assert.AreEqual(1f, DamageNumberPool.Alpha(0.1f));
            Assert.AreEqual(0f, DamageNumberPool.Alpha(DamageNumberPool.Life));
            Assert.LessOrEqual(DamageNumberPool.Life, 1f);
            Assert.Greater(DamageNumberPool.Height(0.5f), DamageNumberPool.Height(0.1f));
        }

        [Test] public void NumbersStayOnScreen_BelowTheTopHud()
        {
            var p = DamageNumberPool.KeepOnScreen(new Vector2(960f, 20f), 1920f, 1080f);
            Assert.GreaterOrEqual(p.y - 30f, 1080f * 0.17f, "a target right in front pushes the number up onto the stage banner");
            Assert.AreEqual(960f, p.x, 0.01f);
            var q = DamageNumberPool.KeepOnScreen(new Vector2(-50f, 2000f), 1920f, 1080f);
            Assert.That(q.x, Is.InRange(0f, 1920f)); Assert.That(q.y, Is.InRange(0f, 1080f));
            Assert.LessOrEqual(DamageNumberPool.KeepOnScreen(new Vector2(1900f, 250f), 1920f, 1080f).x + 80f, 1920f * 0.86f, "clear of the kill feed");
            Assert.GreaterOrEqual(DamageNumberPool.KeepOnScreen(new Vector2(20f, 250f), 1920f, 1080f).x - 80f, 1920f * 0.165f, "clear of the minimap");
            var mid = new Vector2(700f, 500f);
            Assert.AreEqual(mid, DamageNumberPool.KeepOnScreen(mid, 1920f, 1080f), "ordinary positions are untouched");
        }

        [Test] public void Bloom_ScatterStaysTight_SoTheLowSunCannotWashTheFrame()
        {
            Assert.LessOrEqual(BattleLife.Core.EnvironmentLighting.BloomScatter, 0.4f);
        }

        [Test] public void Settings_HaveTheToggle_OnByDefault()
        {
            // default on: a missing pref reads as 1 (checked in source so the test doesn't touch real settings)
            var src = File.ReadAllText(Path.Combine(Application.dataPath, "_BattleLife/Scripts/Core/GameSettings.cs"));
            StringAssert.Contains("PlayerPrefs.GetInt(\"bl.dmgnumbers\", 1) == 1", src);
            var uxml = File.ReadAllText(Path.Combine(Application.dataPath, "_BattleLife/UI/Settings/Settings.uxml"));
            StringAssert.Contains("name=\"damage-numbers\"", uxml);
        }
    }

    public class HurtOverlayTests
    {
        [Test] public void ManyHits_NeverStackPastTheCap()
        {
            var o = new HurtOverlay();
            for (int i = 0; i < 50; i++) { o.Hit(30f, 100f); o.Tick(0.01f); }
            Assert.LessOrEqual(o.Alpha(0.9f, false, 1f), HurtOverlay.HitCap + 1e-5f);
            Assert.Greater(o.Alpha(0.9f, false, 1f), 0.2f, "a hit still reads");
            o.Tick(1f);
            Assert.AreEqual(0f, o.Alpha(0.9f, false, 1f), "fades out within a second");
        }

        [Test] public void CentreStaysClear_EdgesCarryTheColour()
        {
            Assert.AreEqual(0f, HurtOverlay.EdgeAlpha(0f, 0f));
            Assert.AreEqual(0f, HurtOverlay.EdgeAlpha(0.4f, 0.3f));
            Assert.Greater(HurtOverlay.EdgeAlpha(1f, 1f), 0.9f);
            Assert.Greater(HurtOverlay.EdgeAlpha(1f, 0f), 0.4f);
        }

        [Test] public void LowHealth_IsObvious_ButCapped()
        {
            var o = new HurtOverlay();
            Assert.AreEqual(0f, o.Alpha(1f, false, 0f));
            float low = o.Alpha(0.08f, false, 0f);
            Assert.Greater(low, HurtOverlay.HitCap * 0.75f, "low health is at least as strong as a hit");
            Assert.LessOrEqual(o.Alpha(0.01f, false, 1f), HurtOverlay.LowCap + 1e-5f);
            for (int i = 0; i < 20; i++) o.Hit(50f, 100f);
            Assert.LessOrEqual(o.Alpha(0.01f, false, 1f), HurtOverlay.LowCap + 1e-5f, "hits on top of low health don't stack");
            Assert.AreEqual(0f, new HurtOverlay().Alpha(0.01f, true, 1f), "no pulse when dead");
        }
    }
}
