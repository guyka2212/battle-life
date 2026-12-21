using System.Linq;
using BattleLife.BattleRoyale;
using BattleLife.Characters;
using BattleLife.Lobby;
using BattleLife.Player;
using BattleLife.Zombies;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    public class CharacterAnimMathTests
    {
        [Test] public void WalkBlend_IdleWhenStill_WalkWhenMoving()
        {
            Assert.AreEqual(0f, CharacterAnimMath.WalkBlend(0f));
            Assert.AreEqual(0f, CharacterAnimMath.WalkBlend(CharacterAnimMath.IdleSpeed));
            Assert.AreEqual(1f, CharacterAnimMath.WalkBlend(5f));
            float prev = 0f;
            for (float s = 0f; s < 2f; s += 0.05f)
            {
                float w = CharacterAnimMath.WalkBlend(s);
                Assert.GreaterOrEqual(w, prev);
                prev = w;
            }
        }

        [Test] public void WalkRate_SprintPlaysFaster_AndIsClamped()
        {
            float walk = CharacterAnimMath.WalkRate(5f, 3f, 0.7f, 2.4f);
            float sprint = CharacterAnimMath.WalkRate(8.5f, 3f, 0.7f, 2.4f);
            Assert.Greater(sprint, walk);
            Assert.AreEqual(2.4f, CharacterAnimMath.WalkRate(50f, 3f, 0.7f, 2.4f), 1e-5f);
            Assert.AreEqual(0.7f, CharacterAnimMath.WalkRate(0.1f, 3f, 0.7f, 2.4f), 1e-5f);
        }

        [Test] public void WalkRate_Backwards_PlaysInReverse()
        {
            Assert.Less(CharacterAnimMath.WalkRate(-5f, 3f, 0.7f, 2.4f), 0f);
            Assert.AreEqual(-CharacterAnimMath.WalkRate(5f, 3f, 0.7f, 2.4f), CharacterAnimMath.WalkRate(-5f, 3f, 0.7f, 2.4f), 1e-5f);
        }

        [Test] public void SignedSpeed_SignFollowsFacing()
        {
            Assert.AreEqual(4f, CharacterAnimMath.SignedSpeed(new Vector3(0, -3, 4), Vector3.forward), 1e-5f);   // ignores falling
            Assert.AreEqual(-4f, CharacterAnimMath.SignedSpeed(Vector3.back * 4f, Vector3.forward), 1e-5f);
            Assert.AreEqual(2f, CharacterAnimMath.SignedSpeed(Vector3.right * 2f, Vector3.forward), 1e-5f);   // strafe = forward
            Assert.AreEqual(0f, CharacterAnimMath.SignedSpeed(Vector3.zero, Vector3.forward));
        }

        [Test] public void FireLayer_UpWhileAimingOrJustShot()
        {
            Assert.AreEqual(1f, CharacterAnimMath.FireTarget(true, 99f));
            Assert.AreEqual(1f, CharacterAnimMath.FireTarget(false, 0.1f));
            Assert.AreEqual(0f, CharacterAnimMath.FireTarget(false, CharacterAnimMath.FireHoldSeconds + 0.01f));
        }

        [Test] public void PoseTarget_CrouchForSneak_SlideForSlide()
        {
            Assert.AreEqual(new Vector2(1, 0), CharacterAnimMath.PoseTarget(MoveState.Sneak));
            Assert.AreEqual(new Vector2(0, 1), CharacterAnimMath.PoseTarget(MoveState.Slide));
            foreach (var s in new[] { MoveState.Idle, MoveState.Walk, MoveState.Sprint, MoveState.Air })
                Assert.AreEqual(Vector2.zero, CharacterAnimMath.PoseTarget(s), s.ToString());
        }

        [Test] public void PickIndex_StableInRangeAndVaried()
        {
            Assert.AreEqual(-1, CharacterAnimMath.PickIndex("Bot", 0));
            Assert.AreEqual(CharacterAnimMath.PickIndex("Viper", 6), CharacterAnimMath.PickIndex("Viper", 6));
            var picks = new[] { "Viper", "Ghost", "Ranger", "Nova", "Blaze", "Echo", "Rook", "Atlas", "Kodiak", "Sable" }
                .Select(n => CharacterAnimMath.PickIndex(n, 6)).ToArray();
            Assert.IsTrue(picks.All(i => i >= 0 && i < 6));
            Assert.Greater(picks.Distinct().Count(), 2, "bots should not all wear the same skin");
        }

        [Test] public void PackState_RoundTrips()
        {
            foreach (int flags in new[] { 0, 1, 2, 4, 5, 7 })
                foreach (float pitch in new[] { -90f, -33f, 0f, 12f, 90f })
                {
                    CharacterAnimMath.UnpackState(CharacterAnimMath.PackState(flags, pitch), out int f, out float p);
                    Assert.AreEqual(flags, f);
                    Assert.AreEqual(pitch, p, 1.6f);
                }
            CharacterAnimMath.UnpackState(CharacterAnimMath.PackState(0, 200f), out _, out float clamped);
            Assert.AreEqual(90f, clamped, 1e-4f);
        }

        [Test] public void Approach_MovesAtRate()
        {
            Assert.AreEqual(0.5f, CharacterAnimMath.Approach(0f, 1f, 5f, 0.1f), 1e-5f);
            Assert.AreEqual(1f, CharacterAnimMath.Approach(0.9f, 1f, 5f, 0.1f), 1e-5f);
        }
    }

    /// Builds md's characters in edit mode: the parts the game relies on (hit colliders, skin, rifle mount, graph).
    public class CharacterAnimatorBuildTests
    {
        static LobbyAssets Assets()
        {
            var a = LobbyAssets.Load();
            Assume.That(a != null && a.soldier && a.soldierWalk && a.zombies.Length > 0, "md's character assets not built");
            return a;
        }

        static void Cleanup(GameObject go)
        {
            if (go.TryGetComponent<CharacterAnimator>(out var ca)) ca.ReleaseGraph();
            Object.DestroyImmediate(go);
        }

        [Test] public void RemoteSoldier_HasSkinRifleAndHitColliders()
        {
            var a = Assets();
            var skin = a.skins.Last();
            var go = new GameObject("RemoteTest");
            try
            {
                var ca = CharacterAnimator.AttachSoldier(go, skin.itemId, local: false);
                Assert.IsNotNull(ca);
                Assert.AreEqual(CharacterKind.Soldier, ca.Kind);
                Assert.IsNotNull(ca.Animator);
                Assert.IsTrue(ca.Animator.avatar && ca.Animator.avatar.isHuman);
                Assert.IsNotNull(ca.Rifle, "rifle");
                Assert.IsTrue(ca.Rifle.parent.name.StartsWith("Socket_Weapon_R"), ca.Rifle.parent.name);
                Assert.AreEqual("Head", ca.HeadHitbox.name);
                Assert.AreEqual("Body", ca.BodyHitbox.name);
                Assert.IsTrue(ca.HeadHitbox.transform.IsChildOf(ca.Model), "head collider rides the head bone");
                Assert.Greater(ca.HeadHitbox.transform.position.y, 1.3f);
                Assert.Less(ca.HeadHitbox.transform.position.y, 2.0f);
                Assert.Greater(ca.BodyHitbox.height, 1.2f);
                var lod0 = ca.Renderers.First(r => r.name.EndsWith("LOD0"));
                Assert.AreEqual(skin.material, lod0.sharedMaterial);
                Assert.IsNotNull(ca.Model.GetComponent<LODGroup>());
                Assert.AreEqual(AnimatorCullingMode.CullUpdateTransforms, ca.Animator.cullingMode);
                // Only one collider of each, and none left over from the imported models.
                Assert.AreEqual(2, go.GetComponentsInChildren<Collider>().Length);
            }
            finally { Cleanup(go); }
        }

        [Test] public void LocalSoldier_NoHitCollidersOnlyLod0_IgnoreRaycastLayer()
        {
            Assets();
            var go = new GameObject("LocalTest");
            try
            {
                var ca = CharacterAnimator.AttachSoldier(go, "skin_char_recruit", local: true);
                Assert.IsNull(ca.HeadHitbox);
                Assert.AreEqual(0, go.GetComponentsInChildren<Collider>().Length);
                Assert.IsTrue(ca.Renderers.Where(r => r.gameObject.activeSelf).All(r => !r.name.Contains("_LOD") || r.name.EndsWith("LOD0")));
                Assert.IsTrue(go.GetComponentsInChildren<Renderer>(true).All(r => r.gameObject.layer == 2));
                Assert.AreEqual(AnimatorCullingMode.AlwaysAnimate, ca.Animator.cullingMode);
                Assert.IsTrue(ca.FirstPersonHidden().Length > ca.Renderers.Length - 1, "body and rifle hide in first person");
            }
            finally { Cleanup(go); }
        }

        [Test] public void SetSkin_SwapsMaterial()
        {
            var a = Assets();
            var go = new GameObject("SkinTest");
            try
            {
                var ca = CharacterAnimator.AttachSoldier(go, a.skins[0].itemId, local: false);
                ca.SetSkin(a.skins[1].itemId);
                Assert.AreEqual(a.skins[1].itemId, ca.Skin);
                Assert.AreEqual(a.skins[1].material, ca.Renderers.First(r => r.name.EndsWith("LOD0")).sharedMaterial);
            }
            finally { Cleanup(go); }
        }

        [Test] public void Zombies_UseTheirModelMaterialAndHeadCollider()
        {
            var a = Assets();
            foreach (ZombieType t in System.Enum.GetValues(typeof(ZombieType)))
            {
                var go = new GameObject("ZombieTest");
                try
                {
                    var ca = CharacterAnimator.AttachZombie(go, t, 0);   // base look (-1 = random variant)
                    Assert.IsNotNull(ca, t.ToString());
                    Assert.AreEqual(CharacterKind.Zombie, ca.Kind);
                    int i = System.Array.FindIndex(a.zombies, z => z.name.EndsWith(t.ToString()));
                    Assert.GreaterOrEqual(i, 0, "SK_Zombie_" + t);
                    Assert.AreEqual(a.zombieMaterials[i], ca.Renderers[0].sharedMaterial);
                    Assert.AreEqual("Head", ca.HeadHitbox.name);
                    Assert.Greater(ca.HeadHitbox.transform.position.y, 1.2f, t.ToString());
                }
                finally { Cleanup(go); }
            }
        }

        [Test] public void ZombieAIBuild_KeepsHealthAndHitboxes()
        {
            Assets();
            var go = new GameObject("ZombieBuild");
            try
            {
                ZombieAI.Build(go, ZombieType.Tank, 1f, withBrain: false);
                Assert.AreEqual(450f, go.GetComponent<Core.Health>().max);
                var names = go.GetComponentsInChildren<Collider>().Select(c => c.name).ToArray();
                CollectionAssert.Contains(names, "Head");
                CollectionAssert.Contains(names, "Body");
            }
            finally { Cleanup(go); }
        }

        [Test] public void BotSkins_AreRealSkins()
        {
            var a = Assets();
            foreach (var n in new[] { "Viper", "Ghost", "Nova" })
                Assert.IsTrue(a.skins.Any(s => s.itemId == BotSoldier.RandomSkin(n)));
        }
    }
}
