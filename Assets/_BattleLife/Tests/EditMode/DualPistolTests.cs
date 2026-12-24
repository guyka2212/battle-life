using System.Linq;
using BattleLife.Characters;
using BattleLife.EditorTools;
using BattleLife.Lobby;
using BattleLife.Player;
using BattleLife.Weapons;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// The M9 as a pair (2026-12-24) and the standing crouch (Ctrl held while still).
    public class DualPistolTests
    {
        DualPistol.Mode _keep;
        [SetUp] public void Keep() => _keep = DualPistol.Switch;
        [TearDown] public void Restore() => DualPistol.Switch = _keep;

        const string Pistol = DualPistol.WeaponId;

        // ---------------------------------------------------------------- standing crouch

        [Test] public void CtrlHeldStandingStill_Crouches_OtherStatesUnchanged()
        {
            Assert.AreEqual(new Vector2(1f, 0f), CharacterAnimMath.PoseTarget(MoveState.Idle, sneakHeld: true));
            Assert.AreEqual(Vector2.zero, CharacterAnimMath.PoseTarget(MoveState.Idle, sneakHeld: false));
            Assert.AreEqual(new Vector2(1f, 0f), CharacterAnimMath.PoseTarget(MoveState.Sneak, true));
            Assert.AreEqual(new Vector2(0f, 1f), CharacterAnimMath.PoseTarget(MoveState.Slide, true), "a slide stays a slide");
            Assert.AreEqual(new Vector2(1f, 0f), CharacterAnimMath.PoseTarget(MoveState.Roll, true));
            Assert.AreEqual(Vector2.zero, CharacterAnimMath.PoseTarget(MoveState.Air, true), "in the air: no crouch (capsule rule unchanged)");
            Assert.AreEqual(Vector2.zero, CharacterAnimMath.PoseTarget(MoveState.Walk, false));
            // goes online as the crouch flag, like a sneaking player's
            var pose = CharacterAnimMath.PoseTarget(MoveState.Idle, true);
            int flags = pose.x > 0.5f ? CharacterAnimMath.FlagCrouch : 0;
            CharacterAnimMath.UnpackState(CharacterAnimMath.PackState(flags, 0f), out int f, out _);
            Assert.AreNotEqual(0, f & CharacterAnimMath.FlagCrouch);
        }

        [Test] public void StandingCrouch_LowersTheBodyHitbox_LikeASneak()
        {
            var a = LobbyAssets.Load();
            if (a == null || !a.soldier || !a.soldierWalk) Assert.Ignore("md's soldier not built");
            var go = new GameObject("CrouchHitbox");
            try
            {
                var ca = CharacterAnimator.AttachSoldier(go, "skin_char_recruit", local: false);
                float stand = ca.BodyHitbox.height;
                ca.Crouch = CharacterAnimMath.PoseTarget(MoveState.Idle, true).x;
                for (int i = 0; i < 4; i++) ca.Tick(0.5f);
                Assert.Less(ca.BodyHitbox.height, stand * 0.75f);
            }
            finally
            {
                if (go.TryGetComponent<CharacterAnimator>(out var c)) c.ReleaseGraph();
                Object.DestroyImmediate(go);
            }
        }

        // ---------------------------------------------------------------- balance

        [Test] public void Balance_IsTheSingleM9s()
        {
            var w = WeaponCatalog.Get(Pistol);
            Assert.AreEqual(22f, w.damage); Assert.AreEqual(380f, w.roundsPerMinute); Assert.AreEqual(12, w.magazine);
            Assert.AreEqual(1.3f, w.reloadSeconds); Assert.AreEqual(0.6f, w.spreadDegrees); Assert.AreEqual(1, w.pellets);
            Assert.AreEqual(1.2f, w.recoil); Assert.AreEqual(0, w.matchPrice); Assert.IsFalse(w.automatic);
            Assert.AreEqual("M9 Sidearm", w.name, "the catalogue (and backend) keep the name; only the client shows Dual M9");
        }

        // ---------------------------------------------------------------- shot order

        [Test] public void Shots_AlternateRightLeft_AndRestartAfterAPauseOrSwitch()
        {
            var s = default(DualPistol.OrderState);
            float t = 0f, iv = 60f / 380f;
            var hands = Enumerable.Range(0, 5).Select(i => DualPistol.Step(ref s, Pistol, t += iv)).ToArray();
            CollectionAssert.AreEqual(new[] { GunHand.Right, GunHand.Left, GunHand.Right, GunHand.Left, GunHand.Right }, hands);
            Assert.AreEqual(GunHand.Right, DualPistol.Step(ref s, Pistol, t += DualPistol.ResetGap), "a reload-long pause starts right");
            Assert.AreEqual(GunHand.Left, DualPistol.Step(ref s, Pistol, t += iv));
            DualPistol.Step(ref s, "wpn_ar_vanguard", t += iv);
            Assert.AreEqual(GunHand.Right, DualPistol.Step(ref s, Pistol, t += iv), "back from another gun: right first");
            Assert.AreEqual(1.3f, DualPistol.ResetGap, WeaponCatalog.Get(Pistol).reloadSeconds.ToString(), "the reload time");
        }

        [Test] public void OwnerAndOthers_AgreeOnTheHand_DespiteNetworkJitter()
        {
            var rng = new System.Random(7);
            var owner = default(DualPistol.OrderState); var other = default(DualPistol.OrderState);
            float t = 0f;
            for (int i = 0; i < 400; i++)
            {
                // fire-rate spacing, sometimes a pause (reload, aiming) well away from the reset gap
                t += rng.NextDouble() < 0.1 ? 2.5f : 60f / 380f + (float)rng.NextDouble() * 0.4f;
                float jitter = (float)(rng.NextDouble() * 0.06 - 0.03);
                Assert.AreEqual(DualPistol.Step(ref owner, Pistol, t), DualPistol.Step(ref other, Pistol, t + 0.1f + jitter), i.ToString());
            }
        }

        [Test] public void PeekMatchesAdvance_AndTheSwitchGatesEverything()
        {
            var shooter = new GameObject("Shooter") { hideFlags = HideFlags.HideAndDontSave };
            try
            {
                DualPistol.Switch = DualPistol.Mode.On;
                Assert.IsTrue(DualPistol.IsDual(Pistol));
                Assert.IsFalse(DualPistol.IsDual("wpn_ar_vanguard"));
                Assert.AreEqual("Dual M9", DualPistol.DisplayName(Pistol, "M9 Sidearm"));
                for (int i = 0; i < 4; i++)
                {
                    float now = 100f + i * 0.2f;
                    var peek = DualPistol.Peek(shooter, Pistol, now);
                    Assert.AreEqual(peek, DualPistol.Advance(shooter, Pistol, now));
                    Assert.AreEqual(peek, DualPistol.Last(shooter));
                    Assert.AreEqual(i % 2 == 0 ? GunHand.Right : GunHand.Left, peek);
                }
                Assert.AreEqual(-1f, DualPistol.EjectSide(GunHand.Left)); Assert.AreEqual(1f, DualPistol.EjectSide(GunHand.Right));

                DualPistol.Switch = DualPistol.Mode.Off;
                Assert.IsFalse(DualPistol.IsDual(Pistol));
                Assert.AreEqual("M9 Sidearm", DualPistol.DisplayName(Pistol, "M9 Sidearm"));
                Assert.AreEqual(GunHand.Right, DualPistol.Advance(shooter, Pistol, 200f));
                Assert.AreEqual(GunHand.Right, DualPistol.Advance(shooter, Pistol, 200.2f), "one pistol: always the right hand");
            }
            finally { DualPistol.Forget(shooter); Object.DestroyImmediate(shooter); }
        }

        [Test] public void Auto_StaysSingleUntilMdsLeftHandClipIsIn()
        {
            DualPistol.Switch = DualPistol.Mode.Auto;
            var keep = DualPistol.ClipsDelivered;
            try
            {
                DualPistol.ClipsDelivered = () => false;
                Assert.IsFalse(DualPistol.IsDual(Pistol));
                DualPistol.ClipsDelivered = () => true;
                Assert.IsTrue(DualPistol.IsDual(Pistol));
                DualPistol.ClipsDelivered = null;   // the real check: today's build has no A_Soldier_PistolFire_L
                var a = LobbyAssets.Load();
                if (a != null && a.soldierSets.All(s => !s.fireL)) Assert.IsFalse(DualPistol.Enabled);
            }
            finally { DualPistol.ClipsDelivered = keep; }
        }

        // ---------------------------------------------------------------- stop-gap pose

        [Test] public void MirrorX_IsAReflectionAcrossTheBodysCentrePlane()
        {
            var q = Quaternion.Euler(12f, 35f, -20f);
            var p = new Vector3(0.2f, 1.3f, 0.4f);
            DualPistol.MirrorX(p, q, out var mp, out var mq);
            Assert.AreEqual(new Vector3(-0.2f, 1.3f, 0.4f), mp);
            Vector3 M(Vector3 v) => new(-v.x, v.y, v.z);
            foreach (var v in new[] { Vector3.forward, Vector3.up, Vector3.right })
                Assert.Less((mq * v - M(q * M(v))).magnitude, 1e-4f, v.ToString());
        }

        [Test] public void MirrorRightArm_CopiesArmsAndHandsOnly()
        {
            var pairs = CharacterRig.ArmMirrorPairs();
            Assert.Greater(pairs.Length, 8);
            var names = HumanTrait.MuscleName;
            for (int k = 0; k < pairs.Length; k += 2)
            {
                StringAssert.StartsWith("Left", names[pairs[k]]);
                StringAssert.StartsWith("Right", names[pairs[k + 1]]);
                StringAssert.DoesNotContain("Leg", names[pairs[k]]);
            }
            var m = Enumerable.Range(0, HumanTrait.MuscleCount).Select(i => i * 0.001f).ToArray();
            var before = (float[])m.Clone();
            CharacterRig.MirrorRightArm(m);
            for (int k = 0; k < pairs.Length; k += 2) Assert.AreEqual(before[pairs[k + 1]], m[pairs[k]]);
            int legL = System.Array.IndexOf(names, "Left Upper Leg Front-Back");
            Assert.AreEqual(before[legL], m[legL]);
        }

        // ---------------------------------------------------------------- the body

        [Test] public void Soldier_HoldsTwoPistols_OnlyWhenSwitchedOn_AndDropsTheLeftOnSwitch()
        {
            var a = LobbyAssets.Load();
            if (a == null || !a.soldier || !a.soldierWalk) Assert.Ignore("md's soldier not built");
            var go = new GameObject("DualBody");
            try
            {
                DualPistol.Switch = DualPistol.Mode.On;
                var ca = CharacterAnimator.AttachSoldier(go, "skin_char_recruit", local: false);
                ca.SetWeapon(Pistol, "Gunmetal", force: true);
                Assert.IsNotNull(ca.WeaponL, "left gun");
                Assert.AreSame(ca.WeaponL, ca.WeaponFor(GunHand.Left));
                Assert.AreSame(ca.Weapon, ca.WeaponFor(GunHand.Right));
                var hand = ca.Animator.GetBoneTransform(HumanBodyBones.LeftHand);
                var socket = CharacterRig.FindDeep(ca.Model, DualPistol.HoldSocketL) ?? CharacterRig.FindDeep(ca.Model, DualPistol.HoldSocketLFallback);
                Assert.AreSame(socket ? socket : hand, ca.WeaponL.parent, "rides the left hand: follows rolls, slides and death");
                Assert.AreEqual(0, ca.WeaponL.GetComponentsInChildren<Collider>().Length);
                var hidden = ca.FirstPersonHidden();
                Assert.IsTrue(ca.WeaponL.GetComponentsInChildren<Renderer>().All(r => hidden.Contains(r)), "hidden with the body in first person");
                var matsR = ca.Weapon.GetComponentsInChildren<Renderer>().SelectMany(r => r.sharedMaterials).Select(m => m ? m.name : "").ToArray();
                var matsL = ca.WeaponL.GetComponentsInChildren<Renderer>().SelectMany(r => r.sharedMaterials).Select(m => m ? m.name : "").ToArray();
                CollectionAssert.AreEqual(matsR, matsL, "the skin covers both guns");

                ca.SetWeapon("wpn_ar_vanguard");
                Assert.IsNull(ca.WeaponL, "another gun: the left pistol goes");
                Assert.AreSame(ca.Weapon, ca.WeaponFor(GunHand.Left));

                DualPistol.Switch = DualPistol.Mode.Off;
                ca.SetWeapon(Pistol);
                Assert.IsNull(ca.WeaponL, "switched off: one pistol");
            }
            finally
            {
                if (go.TryGetComponent<CharacterAnimator>(out var c)) c.ReleaseGraph();
                Object.DestroyImmediate(go);
            }
        }

        [Test] public void SoldierSets_TakeMdsPerHandFireClips_WithTheOldOneAsFallback()
        {
            AnimationClip Clip(string n) => new() { name = n, hideFlags = HideFlags.HideAndDontSave };
            var withPair = new[] { Clip("A_Soldier_PistolIdle"), Clip("A_Soldier_PistolWalk"), Clip(DualPistol.TpFireR), Clip(DualPistol.TpFireL) };
            var single = new[] { Clip("A_Soldier_PistolIdle"), Clip("A_Soldier_PistolWalk"), Clip("A_Soldier_PistolFire") };
            try
            {
                var p = ArtIntegrationBuilder.SoldierSets(withPair).First(s => s.set == "Pistol");
                Assert.AreEqual(DualPistol.TpFireR, p.fire.name);
                Assert.AreEqual(DualPistol.TpFireL, p.fireL.name);
                var q = ArtIntegrationBuilder.SoldierSets(single).First(s => s.set == "Pistol");
                Assert.AreEqual("A_Soldier_PistolFire", q.fire.name);
                Assert.IsNull(q.fireL);
            }
            finally { foreach (var c in withPair.Concat(single)) Object.DestroyImmediate(c); }
            StringAssert.StartsWith("A_FP_Pistol_Fire", DualPistol.FpFireL);
        }
    }
}
