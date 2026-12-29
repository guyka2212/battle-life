using BattleLife.Network;
using NUnit.Framework;
using Unity.Collections;
using Unity.Netcode;

namespace BattleLife.Tests
{
    /// The boss clip and its start time travel as one value, so a client never plays a new clip with the old start.
    public class NetBossTests
    {
        [Test]
        public void ClipState_RoundTripsThroughTheWire()
        {
            var sent = new BossClipState(7, 12, 1234.5678);
            using var writer = new FastBufferWriter(64, Allocator.Temp);
            writer.WriteNetworkSerializable(sent);
            using var reader = new FastBufferReader(writer, Allocator.Temp);
            reader.ReadNetworkSerializable(out BossClipState got);
            Assert.AreEqual(sent, got);
            Assert.AreEqual(7, got.Serial);
            Assert.AreEqual(12, got.Index);
            Assert.AreEqual(1234.5678, got.Start, 1e-9);
        }

        [Test]
        public void ClipState_SameClipAgainIsAChange()
        {
            var a = new BossClipState(1, 3, 10.0);
            var b = new BossClipState(2, 3, 10.0);   // same clip restarted: a new serial
            Assert.AreNotEqual(a, b);
            Assert.IsTrue(a.Equals(new BossClipState(1, 3, 10.0)));
            Assert.AreNotEqual(a, new BossClipState(1, 3, 10.5));
        }

        [Test]
        public void ClipState_LateIsMeasuredFromItsOwnStart()
        {
            var s = new BossClipState(4, 2, 100.0);
            Assert.AreEqual(0.25f, s.LateAt(100.25), 1e-4f);    // a normal client: a quarter second behind
            Assert.AreEqual(6f, s.LateAt(106.0), 1e-4f);        // a late joiner: six seconds into the clip
            Assert.AreEqual(0f, s.LateAt(99.9), 1e-4f);         // clock jitter never plays from before the start
        }

        [Test]
        public void ClipState_NoneIsNotPlayed()
        {
            Assert.IsFalse(BossClipState.None.Valid);
            Assert.IsFalse(default(BossClipState).Valid);
            Assert.IsTrue(new BossClipState(1, 0, 0).Valid);
        }
    }
}
