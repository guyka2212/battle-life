using System.Linq;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using BattleLife.EditorTools;
using BattleLife.Player;
using BattleLife.Weapons;

namespace BattleLife.Tests
{
    /// md's second first-person arms (2026-12-24): 22 clips at 60 fps, the pistol pair's own shots, draw and aimed clips,
    /// the left gun socket and magazine bone, the aim curve shared by camera and clips, and the near plane.
    public class FpArmsTests
    {
        const string Anims = "Assets/_BattleLife/Art/Animations/SK_FP_Arms_Anims.fbx";
        const string Arms = "Assets/_BattleLife/Art/Models/Characters/SK_FP_Arms.fbx";

        [Test] public void ArmsAnims_Has22ClipsAt60Fps_IncludingThePairsClips()
        {
            var clips = AssetDatabase.LoadAllAssetsAtPath(Anims).OfType<AnimationClip>().Where(c => !c.name.StartsWith("__preview")).ToList();
            Assert.AreEqual(24, clips.Count, "22 + md's own LMG and energy rifle reloads (2026-12-25)");
            foreach (var c in clips) Assert.AreEqual(60f, c.frameRate, 0.01f, c.name);
            foreach (var n in new[] { "Fire_R", "Fire_L", "Equip", "ADS", "ADSFire_R", "ADSFire_L" })
                Assert.IsTrue(clips.Exists(c => c.name == "A_FP_Pistol_" + n), n);
        }

        [Test] public void Arms_LeftSocketOnLeftHand_AndLeftMagBone()
        {
            var arms = AssetDatabase.LoadAssetAtPath<GameObject>(Arms);
            var all = arms.GetComponentsInChildren<Transform>(true);
            var sock = all.FirstOrDefault(t => t.name == DualPistol.FpSocketL);
            Assert.IsNotNull(sock); Assert.AreEqual("LeftHand", sock.parent.name);
            Assert.IsNotNull(all.FirstOrDefault(t => t.name == DualPistol.FpMagL));
        }

        [Test] public void WeaponViews_PistolSet_UsesThePairsClips_AndViewGoesDual()
        {
            var v = WeaponViews.Load();
            var s = v.ArmsFor(DualPistol.WeaponId);
            Assert.AreEqual("Pistol", s.set);
            Assert.AreEqual("A_FP_Pistol_Fire_R", s.fireR.name);
            Assert.AreEqual("A_FP_Pistol_Fire_L", s.fireL.name);
            Assert.AreEqual("A_FP_Pistol_ADSFire_R", s.adsFire.name);
            Assert.AreEqual("A_FP_Pistol_ADSFire_L", s.adsFireL.name);
            Assert.AreEqual("A_FP_Pistol_Equip", s.equip.name);
            Assert.AreEqual("A_FP_Pistol_ADS", s.ads.name);
            Assert.IsTrue(s.ads.isLooping, "the aimed hold loops");
            Assert.IsTrue(DualPistol.ArmsHaveLeftSocket(v), "first-person half delivered");
        }

        [Test] public void ArmsClipLoops_IdleWalkAndAimedHoldOnly()
        {
            Assert.IsTrue(ArtIntegrationBuilder.ArmsClipLoops("A_FP_Pistol_ADS"));
            Assert.IsTrue(ArtIntegrationBuilder.ArmsClipLoops("A_FP_Rifle_Idle"));
            Assert.IsFalse(ArtIntegrationBuilder.ArmsClipLoops("A_FP_Pistol_ADSFire_R"));
            Assert.IsFalse(ArtIntegrationBuilder.ArmsClipLoops("A_FP_Pistol_Equip"));
        }

        [Test] public void AdsBlend_IsTheCamerasSmoothCurve()
        {
            Assert.AreEqual(0f, ViewModelMath.AdsBlend(0f)); Assert.AreEqual(1f, ViewModelMath.AdsBlend(1f));
            for (float a = 0f; a <= 1f; a += 0.1f) Assert.AreEqual(Mathf.SmoothStep(0f, 1f, a), ViewModelMath.AdsBlend(a), 1e-5f);
            Assert.AreEqual(1f, ViewModelMath.AdsBlend(2f), "clamped");
        }

        [Test] public void EquipWeight_FullWhilePlaying_ThenFades()
        {
            Assert.AreEqual(1f, ViewModelMath.EquipWeight(0f, 0.4f));
            Assert.AreEqual(1f, ViewModelMath.EquipWeight(0.39f, 0.4f));
            Assert.AreEqual(0.5f, ViewModelMath.EquipWeight(0.45f, 0.4f), 1e-4f);
            Assert.AreEqual(0f, ViewModelMath.EquipWeight(0.6f, 0.4f));
            Assert.AreEqual(0f, ViewModelMath.EquipWeight(0f, 0f), "no clip, no weight");
        }

        [Test] public void NearPlane_InsideTheNearestReloadPoint()
        {
            // measured in play: energy rifle reload at FOV 100, 21:9 comes to 2.8 cm of the eye, the rifle to 3.6 cm
            Assert.Less(PlayerCameraRig.NearClip, 0.028f);
            Assert.Greater(PlayerCameraRig.NearClip, 0f);
        }
    }
}
