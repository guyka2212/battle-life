using BattleLife.Core;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// qa #1: the HUD binds to the local player whether the player spawns before or after the HUD is made.
    public class LocalPlayerSlotTests
    {
        [SetUp] public void SetUp() => LocalPlayerSlot.Reset();
        [TearDown] public void TearDown() => LocalPlayerSlot.Reset();

        [Test]
        public void PlayerFirst_BindsAtOnce()
        {
            var p = new GameObject("p");
            LocalPlayerSlot.Set(p);
            GameObject got = null;
            Assert.IsNull(LocalPlayerSlot.WhenReady(x => got = x));
            Assert.AreSame(p, got);
            Object.DestroyImmediate(p);
        }

        [Test]
        public void HudFirst_BindsWhenThePlayerSpawns_Once()
        {
            int calls = 0; GameObject got = null;
            LocalPlayerSlot.WhenReady(x => { calls++; got = x; });
            Assert.AreEqual(0, calls);
            var p = new GameObject("p");
            LocalPlayerSlot.Set(p);
            LocalPlayerSlot.Set(p);   // a second set does not bind again
            Assert.AreEqual(1, calls);
            Assert.AreSame(p, got);
            Object.DestroyImmediate(p);
        }

        [Test]
        public void Cancelled_NeverBinds_AndClearOnlyClearsItsOwnPlayer()
        {
            int calls = 0;
            var sub = LocalPlayerSlot.WhenReady(_ => calls++);
            LocalPlayerSlot.Cancel(sub);
            var a = new GameObject("a"); var b = new GameObject("b");
            LocalPlayerSlot.Set(a);
            Assert.AreEqual(0, calls);
            LocalPlayerSlot.Clear(b);
            Assert.AreSame(a, LocalPlayerSlot.Current);
            LocalPlayerSlot.Clear(a);
            Assert.IsNull(LocalPlayerSlot.Current);
            Object.DestroyImmediate(a); Object.DestroyImmediate(b);
        }
    }
}
