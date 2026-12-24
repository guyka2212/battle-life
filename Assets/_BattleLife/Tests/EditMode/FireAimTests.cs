using NUnit.Framework;
using UnityEngine;
using BattleLife.Characters;

namespace BattleLife.Tests
{
    /// Firing on the move: the spine turns the barrel back onto the aim line (md's walk / run sway the rifle off it).
    public class FireAimTests
    {
        static float Angle(Vector3 a, Vector3 b) => Vector3.Angle(a, b);

        [Test]
        public void FullWeight_TurnsBarrelOntoAim()
        {
            var muzzle = Quaternion.Euler(14f, -11f, 0f) * Vector3.forward;   // low and to the left, like the run peak
            var aim = Vector3.forward;
            var r = CharacterRig.AimCorrection(muzzle, aim, 1f, CharacterAnimator.FireAimMaxDegrees);
            Assert.Less(Angle(r * muzzle, aim), 0.05f);
        }

        [Test]
        public void LeftPistolCap_CoversTheMeasuredError()
        {
            var muzzle = Quaternion.Euler(-9.2f, 4.5f, 0f) * Vector3.forward;   // left gun, running: high and to the side
            var r = CharacterRig.AimCorrection(muzzle, Vector3.forward, 1f, CharacterAnimator.FireAimLeftMaxDegrees);
            Assert.Less(Angle(r * muzzle, Vector3.forward), 0.05f);
        }

        [Test]
        public void HalfWeight_TurnsHalfWay()
        {
            var muzzle = Quaternion.Euler(0f, 10f, 0f) * Vector3.forward;
            var r = CharacterRig.AimCorrection(muzzle, Vector3.forward, 0.5f, 25f);
            Assert.AreEqual(5f, Angle(r * muzzle, Vector3.forward), 0.05f);
        }

        [Test]
        public void LargeError_IsCappedAtMax()
        {
            var muzzle = Quaternion.Euler(0f, 60f, 0f) * Vector3.forward;
            var r = CharacterRig.AimCorrection(muzzle, Vector3.forward, 1f, 25f);
            Assert.AreEqual(35f, Angle(r * muzzle, Vector3.forward), 0.05f);
        }

        [Test]
        public void ZeroWeight_OrDegenerate_IsIdentity()
        {
            var muzzle = Quaternion.Euler(0f, 10f, 0f) * Vector3.forward;
            Assert.AreEqual(Quaternion.identity, CharacterRig.AimCorrection(muzzle, Vector3.forward, 0f, 25f));
            Assert.AreEqual(Quaternion.identity, CharacterRig.AimCorrection(Vector3.zero, Vector3.forward, 1f, 25f));
        }

        [Test]
        public void AimDirection_PositivePitchLooksDown()
        {
            var d = CharacterRig.AimDirection(Vector3.forward, Vector3.right, 20f);
            Assert.Less(d.y, 0f);
            Assert.AreEqual(20f, Angle(d, Vector3.forward), 0.01f);
        }
    }
}
