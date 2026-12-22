using System.Collections.Generic;
using BattleLife.BattleRoyale;
using BattleLife.Player;
using BattleLife.Weapons;
using BattleLife.Zombies;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.AI;

namespace BattleLife.Tests
{
    /// QA 2026-12-22 group C: gp-3 line of attack, gp-4 no safe perch, gp-5 no double purchase,
    /// frame-rate independent fire rate and jump, no starter pistol in crates.
    public class GameplayFixTests
    {
        readonly List<Object> _made = new();
        T Track<T>(T o) where T : Object { _made.Add(o); return o; }

        [TearDown] public void Clean()
        {
            foreach (var o in _made) if (o) Object.DestroyImmediate(o is Component c ? c.gameObject : o);
            _made.Clear();
            Physics.SyncTransforms();
        }

        GameObject Box(Vector3 centre, Vector3 size)
        {
            var b = Track(GameObject.CreatePrimitive(PrimitiveType.Cube));
            b.transform.position = centre; b.transform.localScale = size;
            return b;
        }

        // ---- gp-3
        [Test] public void Attack_IsBlockedByAWall_ButNotByOpenAir()
        {
            var at = new Vector3(500, 0, 500);
            var player = Track(new GameObject("P")).transform; player.position = at + new Vector3(1.4f, 0, 0);
            Physics.SyncTransforms();
            Assert.IsTrue(ZombieAI.ClearLine(at, player.position, null, player), "nothing in between");
            Box(at + new Vector3(0.7f, 1.5f, 0), new Vector3(0.2f, 3f, 4f));
            Physics.SyncTransforms();
            Assert.IsFalse(ZombieAI.ClearLine(at, player.position, null, player), "QA's 0.2 m wall");
        }

        [Test] public void Attack_StillHitsOverALowStep_AndThroughOtherZombies()
        {
            var at = new Vector3(520, 0, 500);
            var player = Track(new GameObject("P")).transform; player.position = at + new Vector3(1.4f, 0.3f, 0);
            Box(at + new Vector3(1f, 0.15f, 0), new Vector3(1.2f, 0.3f, 3f));      // a stair step under the player
            var other = Box(at + new Vector3(0.7f, 1f, 0), new Vector3(0.6f, 2f, 0.6f));
            other.AddComponent<BattleLife.Core.Health>();                          // another zombie in between
            Physics.SyncTransforms();
            Assert.IsTrue(ZombieAI.ClearLine(at, player.position, null, player));
        }

        [Test] public void AttackDistance_LevelGroundIsPlain_ReachesUpOneMetre()
        {
            Assert.AreEqual(1.5f, ZombieAI.AttackDistance(Vector3.zero, new Vector3(1.5f, 0, 0)), 1e-4f);
            Assert.AreEqual(1.2f, ZombieAI.AttackDistance(Vector3.zero, new Vector3(1.2f, 1.0f, 0)), 1e-4f, "on a 1 m crate");
            Assert.Greater(ZombieAI.AttackDistance(Vector3.zero, new Vector3(1.2f, 7.3f, 0)), 6f, "a roof stays out of reach");
            Assert.AreEqual(1.3f, ZombieAI.AttackDistance(Vector3.zero, new Vector3(0, -1.3f, 0)), 1e-4f, "below: no bonus");
        }

        // ---- gp-4
        [Test] public void ZombieNav_ClimbsWhatAPlayerCanJumpOnto_NotRoofs()
        {
            var at = new Vector3(0, -300, 0);
            var level = Track(new GameObject("TestLevel")).transform; level.position = at;
            void Child(Vector3 c, Vector3 s) => Box(at + c, s).transform.SetParent(level, true);
            Child(new Vector3(0, -0.5f, 0), new Vector3(40, 1, 40));      // ground
            Child(new Vector3(8, 0.66f, 0), new Vector3(5.6f, 1.32f, 5.5f)); // car-sized block (QA-safe before)
            Child(new Vector3(-8, 3.65f, 0), new Vector3(8, 7.3f, 8));     // building with a 7.3 m roof
            Physics.SyncTransforms();
            var inst = ZombieNav.Build(level, new Bounds(at, new Vector3(50, 30, 50)));
            try
            {
                var spawns = new List<Vector3> { at + new Vector3(0, 0, 15) };
                Assert.IsTrue(ZombieReach.Reachable(at + new Vector3(3, 0.05f, 5), spawns), "normal ground");
                Assert.IsTrue(ZombieReach.Reachable(at + new Vector3(8, 1.4f, 0), spawns), "car top");
                Assert.IsFalse(ZombieReach.Reachable(at + new Vector3(-8, 7.4f, 0), spawns), "roof");
                Assert.IsTrue(ZombieReach.Reachable(at + new Vector3(0, 0.05f, 0), new List<Vector3>()), "no spawns: never blocks");
            }
            finally { inst.Remove(); ZombieNav.Use(0); }
        }

        [Test] public void Blink_FallsBackToANearerSpot_WhenTheFarOneIsRefused()
        {
            var s = new TeleportSettings();
            Assert.IsTrue(TeleportMath.TryFindDestination(Vector3.zero, Vector3.forward, s, p => p.z <= 6f, out var d));
            Assert.LessOrEqual(d.z, 6f);
            Assert.GreaterOrEqual(d.z, s.minDistance);
        }

        // ---- gp-5
        [Test] public void Armory_RefusesAGunYouAlreadyCarry()
        {
            var h = Track(new GameObject("Holder")).AddComponent<WeaponHolder>();
            var shotgun = WeaponCatalog.Get("wpn_shotgun_breach");
            int money = 17300;
            bool Spend(int amount) { if (money < amount) return false; money -= amount; return true; }
            Assert.IsTrue(ZombiesRules.TryBuyGun(h, shotgun, Spend));
            Assert.AreEqual(16100, money);
            Assert.IsTrue(h.Owns(shotgun.id));
            Assert.IsFalse(ZombiesRules.TryBuyGun(h, shotgun, Spend), "second click");
            Assert.AreEqual(16100, money, "not charged again");
        }

        // ---- minors
        [Test] public void FireRate_DoesNotDependOnFrameRate()
        {
            float interval = 60f / 900f;
            foreach (var fps in new[] { 15f, 20f, 30f, 67f, 144f })
            {
                float dt = 1f / fps, due = float.NegativeInfinity; int shots = 0;
                for (float t = 0; t < 10f; t += dt)
                    for (int n = 0; t >= due && n < 4; n++) { shots++; due = WeaponHolder.NextShotTime(due, t, interval); }
                Assert.AreEqual(150, shots, 2, $"900 rpm for 10 s at {fps} fps");
            }
        }

        [Test] public void JumpHeight_DoesNotDependOnFrameRate()
        {
            const float g = -20f, jump = 1.3f;
            foreach (var fps in new[] { 15f, 42f, 144f })
            {
                float vy = Mathf.Sqrt(jump * -2f * g), y = 0, top = 0;
                for (int i = 0; i < 600 && (i == 0 || y > 0); i++) { y += PlayerMotor.VerticalStep(ref vy, g, 1f / fps); top = Mathf.Max(top, y); }
                Assert.AreEqual(jump, top, 0.05f, $"{fps} fps");
            }
        }

        [Test] public void Crates_NeverHoldTheStarterPistol()
        {
            Assert.IsFalse(LootCrate.IsLoot(WeaponCatalog.Get("wpn_pistol_m9")));
            Assert.IsTrue(LootCrate.IsLoot(WeaponCatalog.Get("wpn_smg_wasp")));
            Assert.IsFalse(LootCrate.IsLoot(WeaponCatalog.Get("wpn_energy_arc")), "tier 5 stays out, as before");
        }
    }
}
