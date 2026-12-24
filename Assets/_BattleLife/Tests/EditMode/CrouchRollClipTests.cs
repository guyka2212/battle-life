using System.Collections.Generic;
using System.Linq;
using BattleLife.Characters;
using BattleLife.EditorTools;
using BattleLife.Lobby;
using BattleLife.Player;
using BattleLife.Weapons;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace BattleLife.Tests
{
    /// md's new crouch idle / crouch walk / roll clips (2026-12-24), prepared to work with and without them,
    /// plus the remade rifle import checks.
    public class CrouchRollClipTests
    {
        // ---------------------------------------------------------------- network packing

        [Test] public void PackState_RoundTripsAllFourFlags_AndPitch()
        {
            for (int flags = 0; flags < 16; flags++)
                for (float pitch = -90f; pitch <= 90f; pitch += 3f)
                {
                    var packed = CharacterAnimMath.PackState(flags, pitch);
                    Assert.Less(packed, 1 << 10, "fits in 10 bits: the ushort network variable keeps its size");
                    CharacterAnimMath.UnpackState(packed, out int f, out float p);
                    Assert.AreEqual(flags, f);
                    Assert.AreEqual(pitch, p, 1e-4f);
                }
        }

        [Test] public void RollFlag_IsItsOwnBit_AndARollStartsOnTheRisingEdge()
        {
            Assert.AreEqual(8, CharacterAnimMath.FlagRoll);
            CharacterAnimMath.UnpackState(CharacterAnimMath.PackState(CharacterAnimMath.FlagRoll | CharacterAnimMath.FlagCrouch, 12f), out int f, out _);
            Assert.AreNotEqual(0, f & CharacterAnimMath.FlagRoll);
            Assert.AreNotEqual(0, f & CharacterAnimMath.FlagCrouch);
            Assert.AreEqual(0, f & (CharacterAnimMath.FlagSlide | CharacterAnimMath.FlagAim));
            Assert.IsTrue(CharacterAnimMath.RollStarted(false, true));
            Assert.IsFalse(CharacterAnimMath.RollStarted(true, true));
            Assert.IsFalse(CharacterAnimMath.RollStarted(true, false));
        }

        // ---------------------------------------------------------------- roll timing

        [Test] public void RollClipTime_StretchesTheTravelOverTheMotorsRoll_ThenSettles()
        {
            const float dur = 0.45f, len = 0.75f;
            Assert.AreEqual(0f, CharacterAnimMath.RollClipTime(-0.1f, dur, len));
            Assert.AreEqual(0.225f, CharacterAnimMath.RollClipTime(0.225f, dur, len), 1e-4f);
            Assert.AreEqual(0.45f, CharacterAnimMath.RollClipTime(0.45f, dur, len), 1e-4f);
            Assert.AreEqual(0.6f, CharacterAnimMath.RollClipTime(0.6f, dur, len), 1e-4f);
            Assert.AreEqual(len, CharacterAnimMath.RollClipTime(2f, dur, len), 1e-4f);
            // a slower motor roll stretches the travel part, the settle stays at rate 1
            Assert.AreEqual(0.45f, CharacterAnimMath.RollClipTime(0.6f, 0.6f, len), 1e-4f);
        }

        [Test] public void RollWeight_InFast_OutAtTravelWhenMoving_AfterSettleWhenStanding()
        {
            const float dur = 0.45f, len = 0.75f;
            Assert.AreEqual(0f, CharacterAnimMath.RollWeight(-0.01f, dur, len, false));
            Assert.AreEqual(0.5f, CharacterAnimMath.RollWeight(0.03f, dur, len, false), 1e-3f);
            Assert.AreEqual(1f, CharacterAnimMath.RollWeight(0.3f, dur, len, true));
            // moving: blends out into the walk right after the travel
            Assert.AreEqual(1f, CharacterAnimMath.RollWeight(0.45f, dur, len, true));
            Assert.AreEqual(0.5f, CharacterAnimMath.RollWeight(0.45f + 0.075f, dur, len, true), 1e-3f);
            Assert.AreEqual(0f, CharacterAnimMath.RollWeight(0.61f, dur, len, true));
            // standing: the settle plays to its end (0.75 s), then out into the idle
            Assert.AreEqual(1f, CharacterAnimMath.RollWeight(0.7f, dur, len, false));
            Assert.AreEqual(0f, CharacterAnimMath.RollWeight(0.91f, dur, len, false));
            Assert.AreEqual(-1f, CharacterAnimMath.RollSince(10f, 8f, dur, len), "long after a roll: none under way");
            Assert.AreEqual(0.2f, CharacterAnimMath.RollSince(10f, 9.8f, dur, len), 1e-4f);
        }

        // ---------------------------------------------------------------- blend weights

        [Test] public void Mix_WithoutNewClips_IsTheOldStandingMix()
        {
            foreach (var wb in new[] { 0f, 0.4f, 1f })
                foreach (var rb in new[] { 0f, 0.5f, 1f })
                {
                    var m = CharacterAnimMath.Mix(wb, rb, crouch: 1f, roll: 1f, hasIdle: true, hasRun: true, crouchClips: false, rollClip: false);
                    Assert.AreEqual(wb * (1f - rb), m.walk, 1e-5f);
                    Assert.AreEqual(wb * rb, m.run, 1e-5f);
                    Assert.AreEqual(1f - wb, m.idle, 1e-5f);
                    Assert.AreEqual(0f, m.crouchWalk + m.crouchIdle + m.roll);
                }
            Assert.AreEqual(1f, CharacterAnimMath.CrouchOffsetWeight(1f, crouchClips: false, roll: 0f, rollClip: false), "fallback: CrouchPose offsets");
            Assert.AreEqual(1f, CharacterAnimMath.CrouchOffsetWeight(1f, false, 1f, rollClip: false), "no roll clip: the roll keeps the crouch pose");
        }

        [Test] public void Mix_CrouchClipsReplaceTheStandingOnes_NeverBothWithTheOffsets()
        {
            var idle = CharacterAnimMath.Mix(0f, 0f, 1f, 0f, true, true, crouchClips: true, rollClip: true);
            Assert.AreEqual(1f, idle.crouchIdle, 1e-5f);
            Assert.AreEqual(0f, idle.walk + idle.idle + idle.run + idle.crouchWalk + idle.roll, 1e-5f);
            var walk = CharacterAnimMath.Mix(1f, 0.3f, 1f, 0f, true, true, true, true);
            Assert.AreEqual(1f, walk.crouchWalk, 1e-5f);
            var half = CharacterAnimMath.Mix(0.5f, 0f, 0.5f, 0f, true, true, true, true);
            Assert.AreEqual(1f, half.walk + half.idle + half.run + half.crouchWalk + half.crouchIdle, 1e-5f);
            Assert.AreEqual(0f, CharacterAnimMath.CrouchOffsetWeight(1f, crouchClips: true, roll: 0f, rollClip: true));
        }

        [Test] public void Mix_RollOverridesEverything()
        {
            var m = CharacterAnimMath.Mix(1f, 1f, 1f, 1f, true, true, true, rollClip: true);
            Assert.AreEqual(1f, m.roll);
            Assert.AreEqual(0f, m.walk + m.idle + m.run + m.crouchWalk + m.crouchIdle, 1e-5f);
            var part = CharacterAnimMath.Mix(1f, 0f, 0f, 0.25f, true, true, false, true);
            Assert.AreEqual(1f, part.walk + part.roll, 1e-5f);
            Assert.AreEqual(0.5f, CharacterAnimMath.CrouchOffsetWeight(1f, false, 0.5f, rollClip: true), 1e-5f);
        }

        [Test] public void BackPedal_PlaysTheRunInReverse_AtAPlantedRate()
        {
            float runClip = 5.6f * CharacterAnimator.SoldierScale;   // md's run, 5.04 m/s in game
            Assert.AreEqual(-5f / runClip, CharacterAnimMath.SignedRunRate(-5f, runClip), 1e-4f);
            Assert.AreEqual(5f / runClip, CharacterAnimMath.SignedRunRate(5f, runClip), 1e-4f);
            Assert.AreEqual(1f, CharacterAnimMath.RunBlend(5f), "5 m/s is past the walk -> run band either way");
            // the walk alone would need ~3.7 and is capped at 2.8: the feet would slide
            Assert.Greater(5f / (1.5f * CharacterAnimator.SoldierScale), CharacterAnimator.SoldierMaxRate);
        }

        // ---------------------------------------------------------------- gameplay unchanged

        [Test] public void Gameplay_RollSpeedsAndHeights_AndRollHitboxCrouch_Unchanged()
        {
            var go = new GameObject("MotorTest") { hideFlags = HideFlags.HideAndDontSave };
            try
            {
                var m = go.AddComponent<PlayerMotor>();
                Assert.AreEqual(11f, m.rollSpeed);
                Assert.AreEqual(0.45f, m.rollDuration);
                Assert.AreEqual(0.45f, m.RollDuration);
                Assert.AreEqual(0.6f, m.rollCooldown);
                Assert.AreEqual(5f, m.walkSpeed);
                Assert.AreEqual(8.5f, m.sprintSpeed);
                Assert.AreEqual(2.4f, m.sneakSpeed);
                Assert.AreEqual(1.8f, m.standHeight);
                Assert.AreEqual(1.15f, m.sneakHeight);
                Assert.AreEqual(0.9f, m.slideHeight);
                Assert.Less(m.RollStartedAt, -10f, "no roll yet");
            }
            finally { Object.DestroyImmediate(go); }
            // the roll still counts as crouched (body hitbox height), whatever clip shows it
            Assert.AreEqual(new Vector2(1f, 0f), CharacterAnimMath.PoseTarget(MoveState.Roll));
            Assert.AreEqual(new Vector2(1f, 0f), CharacterAnimMath.PoseTarget(MoveState.Sneak));
            Assert.AreEqual(new Vector2(0f, 1f), CharacterAnimMath.PoseTarget(MoveState.Slide));
        }

        // ---------------------------------------------------------------- clip sets and import

        static AnimationClip Clip(string name) => new() { name = name, hideFlags = HideFlags.HideAndDontSave };

        [Test] public void SoldierSets_FallBackPerClipSet_AndTakeMdsSpeeds()
        {
            var clips = new[] { "RifleIdle", "RifleWalk", "RifleFire", "RifleRun", "RifleCrouchIdle", "RifleCrouchWalk", "RifleRoll", "PistolIdle", "PistolWalk", "SmgWalk", "SmgCrouchWalk" }
                .Select(n => Clip("A_Soldier_" + n)).ToList();
            try
            {
                var speeds = ArtIntegrationBuilder.ClipSpeeds(
                    "{\"clips\":[{\"clip\":\"A_Soldier_RifleWalk\",\"speed\":1.5},{\"clip\":\"A_Soldier_RifleRun\",\"speed\":5.6}," +
                    "{\"clip\":\"A_Soldier_RifleCrouchWalk\",\"speed\":2.0},{\"clip\":\"A_Soldier_RifleRoll\",\"distance_world_m\":4.95},{\"clip\":\"A_Soldier_RifleIdle\"}]}");
                Assert.AreEqual(3, speeds.Count);
                var sets = ArtIntegrationBuilder.SoldierSets(clips, speeds);
                var rifle = sets.First(s => s.set == "Rifle");
                Assert.AreEqual("A_Soldier_RifleIdle", rifle.idle.name, "CrouchIdle is not taken for Idle");
                Assert.AreEqual("A_Soldier_RifleWalk", rifle.walk.name);
                Assert.AreEqual("A_Soldier_RifleCrouchWalk", rifle.crouchWalk.name);
                Assert.AreEqual("A_Soldier_RifleRoll", rifle.roll.name);
                Assert.IsTrue(rifle.HasCrouch);
                Assert.AreEqual(1.5f, rifle.walkSpeed); Assert.AreEqual(5.6f, rifle.runSpeed); Assert.AreEqual(2.0f, rifle.crouchWalkSpeed);
                var pistol = sets.First(s => s.set == "Pistol");
                Assert.IsFalse(pistol.HasCrouch); Assert.IsNull(pistol.roll); Assert.AreEqual(0f, pistol.walkSpeed);
                var smg = sets.First(s => s.set == "Smg");
                Assert.IsFalse(smg.HasCrouch, "a crouch walk without its idle keeps the offsets");
            }
            finally { foreach (var c in clips) Object.DestroyImmediate(c); }
        }

        [Test] public void ClipImport_RollOnceWithoutBakedTravel_SoldierKeepsAuthoredFacing()
        {
            var roll = new ModelImporterClipAnimation { name = "A_Soldier_RifleRoll", loopTime = true, lockRootPositionXZ = true };
            Assert.IsTrue(ArtIntegrationBuilder.SetClipImport(roll, soldier: true));
            Assert.IsFalse(roll.loopTime);
            Assert.IsFalse(roll.lockRootPositionXZ, "the motor moves the player; the clip must not travel too");
            Assert.IsTrue(roll.lockRootRotation && roll.lockRootHeightY);
            Assert.IsTrue(roll.keepOriginalOrientation && roll.keepOriginalPositionXZ);
            Assert.IsFalse(ArtIntegrationBuilder.SetClipImport(roll, true), "second pass: nothing to change");

            var idle = new ModelImporterClipAnimation { name = "A_Soldier_RifleIdle" };
            ArtIntegrationBuilder.SetClipImport(idle, true);
            Assert.IsTrue(idle.loopTime && idle.lockRootPositionXZ && idle.lockRootRotation && idle.lockRootHeightY);
            Assert.IsTrue(idle.keepOriginalOrientation && idle.keepOriginalPositionXZ);
            var y = new ModelImporterClipAnimation { name = "A_Soldier_RifleWalk", keepOriginalPositionY = true };
            ArtIntegrationBuilder.SetClipImport(y, true);
            Assert.IsTrue(y.keepOriginalPositionY, "the height base is left as the file has it");

            var zombie = new ModelImporterClipAnimation { name = "A_Zombie_Death", keepOriginalOrientation = true };
            ArtIntegrationBuilder.SetClipImport(zombie, false);
            Assert.IsFalse(zombie.loopTime);
            Assert.IsTrue(zombie.keepOriginalOrientation, "zombie clips keep what they had");
            Assert.IsFalse(zombie.keepOriginalPositionXZ);
        }

        [Test] public void Soldier_UsesCrouchAndRollClipsPerSet_AndDropsThemAgain()
        {
            var a = LobbyAssets.Load();
            if (a == null || !a.soldier || !a.soldierWalk) Assert.Ignore("md's soldier not built");
            var go = new GameObject("ClipSetTest");
            var made = new[] { Clip("A_Soldier_RifleCrouchIdle"), Clip("A_Soldier_RifleCrouchWalk"), Clip("A_Soldier_RifleRoll") };
            try
            {
                var ca = CharacterAnimator.AttachSoldier(go, "skin_char_recruit", local: false);
                Assert.IsNotNull(ca);
                var rifle = a.SoldierSet("Rifle");
                var withClips = new LobbyAssets.ClipSet { set = "Rifle", walk = rifle.walk, idle = rifle.idle, fire = rifle.fire, run = rifle.run,
                    crouchIdle = made[0], crouchWalk = made[1], roll = made[2] };
                ca.UseSetExtras(withClips);
                Assert.IsTrue(ca.HasCrouchClips); Assert.IsTrue(ca.HasRollClip);
                ca.UseSetExtras(new LobbyAssets.ClipSet { set = "Pistol", walk = rifle.walk });
                Assert.IsFalse(ca.HasCrouchClips); Assert.IsFalse(ca.HasRollClip);
                Assert.AreEqual(0f, ca.RollWeight);
            }
            finally
            {
                if (go.TryGetComponent<CharacterAnimator>(out var c)) c.ReleaseGraph();
                Object.DestroyImmediate(go);
                foreach (var c2 in made) Object.DestroyImmediate(c2);
            }
        }

        [Test] public void GripLeftHand_AtZeroWeight_LeavesTheArmAlone()
        {
            var root = new GameObject("Arm") { hideFlags = HideFlags.HideAndDontSave };
            try
            {
                Transform Bone(string n, Transform p, Vector3 local) { var t = new GameObject(n).transform; t.SetParent(p, false); t.localPosition = local; return t; }
                var clav = Bone("Clav", root.transform, Vector3.zero);
                var upper = Bone("Upper", clav, new Vector3(0.15f, 0f, 0f));
                var lower = Bone("Lower", upper, new Vector3(0.28f, 0f, 0f));
                var hand = Bone("Hand", lower, new Vector3(0.26f, 0f, 0f));
                var grip = Bone("Grip", root.transform, new Vector3(0.3f, -0.2f, 0.4f));
                var before = new[] { clav.rotation, upper.rotation, lower.rotation, hand.rotation };
                Assert.AreEqual(-1f, CharacterRig.GripLeftHand(clav, upper, lower, hand, grip, true, 0f, Vector3.down));
                Assert.AreEqual(before, new[] { clav.rotation, upper.rotation, lower.rotation, hand.rotation });
            }
            finally { Object.DestroyImmediate(root); }
        }

        // ---------------------------------------------------------------- remade rifle (mt-passed import)

        [Test] public void RemadeRifle_IsImportedWithBakedSkins_MagWithoutBody_ThinGlow()
        {
            var views = WeaponViews.Load();
            var prefab = views ? views.ModelFor("wpn_ar_vanguard") : null;
            if (!prefab) Assert.Ignore("weapon views not built");
            Assert.IsTrue(WeaponSkinSet.IsRemadeGun(prefab));
            var filters = prefab.GetComponentsInChildren<MeshFilter>(true);
            var mag = filters.First(f => f.name.EndsWith("_Mag"));
            var magMats = mag.GetComponent<MeshRenderer>().sharedMaterials.Select(m => m.name).ToArray();
            CollectionAssert.DoesNotContain(magMats, "M_Wpn_Body", "the magazine has no body triangles");
            var body = filters.First(f => !f.name.EndsWith("_Mag"));
            var mats = body.GetComponent<MeshRenderer>().sharedMaterials;
            int glow = System.Array.FindIndex(mats, m => m.name == "M_Wpn_Glow");
            Assert.GreaterOrEqual(glow, 0);
            Assert.LessOrEqual(body.sharedMesh.GetSubMesh(glow).indexCount / 3, 16, "only a thin status light");
            Assert.GreaterOrEqual(AmmoDisplay.FindSlot(mats), 0, "live ammo display slot");
            foreach (var s in new[] { "Socket_Grip_L", "Socket_Muzzle", "Socket_ADS", "Socket_Eject" })
                Assert.IsTrue(prefab.GetComponentsInChildren<Transform>(true).Any(t => t.name == s), s);
            var set = WeaponSkinSet.Load();
            var names = new[] { "Gunmetal", "Spartan", "NeonCyan", "CarbonWeave", "TigerStripe", "NeonPulse", "ArcticCamo", "Riftline", "EmberWasp" };
            foreach (var n in names)
                Assert.IsNotNull(set.FindSkin(n, "SM_Wpn_AssaultRifle"), n);
            Assert.AreEqual(9, set.skins.Count(k => k.mesh == "SM_Wpn_AssaultRifle"));
            Assert.IsNotNull(set.MapsFor("SM_Wpn_AssaultRifle")?.normalMap);
        }

        [Test] public void AmmoDisplay_GlowIgnoresExposure_SoItReadsInSunAndDark()
        {
            var shader = Shader.Find("HDRP/Lit");
            if (!shader) Assert.Ignore("HDRP Lit missing");
            var m = new Material(shader);
            var tex = new Texture2D(4, 4);
            try
            {
                AmmoDisplay.SetupMaterial(m, tex);
                Assert.AreEqual(0f, m.GetFloat("_EmissiveExposureWeight"));
                Assert.AreSame(tex, m.GetTexture("_EmissiveColorMap"));
                Assert.IsTrue(m.IsKeywordEnabled("_EMISSIVE_COLOR_MAP"));
                var e = m.GetColor("_EmissiveColor");
                Assert.Greater(e.r, 0.8f, "bright enough on screen");
                Assert.Less(e.r, 3f, "not a bloom blob");
                Assert.Greater(e.r, e.g); Assert.Greater(e.g, e.b);   // orange
            }
            finally { Object.DestroyImmediate(m); Object.DestroyImmediate(tex); }
        }
    }
}
