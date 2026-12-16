using BattleLife.Core;
using BattleLife.Player;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    public class CameraCollisionTests
    {
        GameObject _player, _wall, _zombie;

        [TearDown]
        public void TearDown()
        {
            foreach (var g in new[] { _player, _wall, _zombie }) if (g) Object.DestroyImmediate(g);
        }

        GameObject Player()
        {
            _player = new GameObject("Player");
            _player.AddComponent<CapsuleCollider>().height = 1.8f;   // the local body: must be ignored
            return _player;
        }

        [Test] public void OpenSpace_GivesTheFullBoom()
        {
            var p = Player();
            Physics.SyncTransforms();
            Assert.AreEqual(3.2f, CameraCollision.FreeDistance(new Vector3(0, 1.6f, 0), Vector3.back, 3.2f, 0.28f, p.transform), 1e-4f);
        }

        [Test] public void IgnoresTheLocalPlayer_ButNotOthers()
        {
            var p = Player();
            p.transform.position = new Vector3(0, 0.9f, -1f);          // own body right behind the pivot
            Physics.SyncTransforms();
            Assert.AreEqual(3.2f, CameraCollision.FreeDistance(new Vector3(0, 1.6f, 0), Vector3.back, 3.2f, 0.28f, p.transform), 1e-4f);

            _zombie = GameObject.CreatePrimitive(PrimitiveType.Capsule);  // a zombie behind the player
            _zombie.transform.position = new Vector3(0, 1f, -2f);
            Physics.SyncTransforms();
            float d = CameraCollision.FreeDistance(new Vector3(0, 1.6f, 0), Vector3.back, 3.2f, 0.28f, p.transform);
            Assert.Less(d, 1.5f - 0.28f + 0.01f, "stops in front of the zombie's capsule (radius 0.5)");
            Assert.Greater(d, 1f);
        }

        [Test] public void Wall_PullsTheCameraIn_WithoutTouchingIt()
        {
            var p = Player();
            _wall = GameObject.CreatePrimitive(PrimitiveType.Cube);
            _wall.transform.position = new Vector3(0, 1.6f, -2.5f);      // wall face at z = -2
            Physics.SyncTransforms();
            float d = CameraCollision.FreeDistance(new Vector3(0, 1.6f, 0), Vector3.back, 3.2f, 0.28f, p.transform);
            Assert.AreEqual(2f - 0.28f - CameraCollision.Skin, d, 0.02f);
        }

        [Test] public void StartingInsideACharacter_Blocks()
        {
            var p = Player();
            _zombie = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            _zombie.transform.position = new Vector3(0, 1.6f, 0f);
            Physics.SyncTransforms();
            Assert.AreEqual(0f, CameraCollision.FreeDistance(new Vector3(0, 1.6f, 0), Vector3.back, 3.2f, 0.28f, p.transform), 1e-4f);
        }

        [Test] public void PullsInInstantly_EasesOut()
        {
            Assert.AreEqual(0.5f, CameraCollision.Smooth(3f, 0.5f, 0.016f));
            float d = CameraCollision.Smooth(0.5f, 3f, 0.1f);
            Assert.Greater(d, 0.5f); Assert.Less(d, 1f);
        }

        [Test] public void NearBody_HidesTheBody()
        {
            Assert.IsTrue(CameraCollision.HideBody(0.3f));
            Assert.IsFalse(CameraCollision.HideBody(3f));
        }

        [Test] public void GameplayLight_IsGoldenHour_WithClampedExposure()
        {
            Assert.That(EnvironmentLighting.SunElevation, Is.InRange(18f, 25f));
            Assert.Greater(EnvironmentLighting.ExposureMin, 10f, "auto exposure can't open into night murk");
            Assert.Less(EnvironmentLighting.ExposureMax - EnvironmentLighting.ExposureMin, 3f, "and can't swing enough to crush shadows");
            Assert.Greater(EnvironmentLighting.SkyFill, 1f);
            Assert.That(EnvironmentLighting.LampScale, Is.InRange(0.1f, 1f), "street lights stay on, dimmer");
        }
    }
}
