using BattleLife.Weapons;
using NUnit.Framework;

namespace BattleLife.Tests
{
    /// Aimed, the view gun's recoil tilt is cut so the sight stays on the eye (the sniper's scope jumped a quarter of
    /// the screen); at the hip it is unchanged.
    public class AimedKickTests
    {
        [Test] public void Hip_KeepsTheFullTilt() => Assert.AreEqual(0.35f, ViewModelMath.KickTilt(0f, 0.35f), 1e-5f);

        [Test] public void Aimed_KeepsOnlyAFifth()
        {
            Assert.AreEqual(ViewModelMath.AimedKickTilt, ViewModelMath.KickTilt(1f, 1f), 1e-5f);
            Assert.LessOrEqual(ViewModelMath.AimedKickTilt, 0.25f);
        }

        [Test] public void FallsSteadilyWithTheAimBlend()
        {
            float last = 2f;
            for (float k = 0f; k <= 1f; k += 0.1f) { float v = ViewModelMath.KickTilt(k, 1f); Assert.Less(v, last + 1e-6f); last = v; }
        }
    }
}
