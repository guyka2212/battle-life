using System.Linq;
using BattleLife.Core;
using BattleLife.Zombies;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// md's Brood (2026-12-29, draft 611e8b0): not a boss. Import from his JSON, wave rule, health and reward, the
    /// charge's curves and box, the stab through openings, his own sounds, the hit rule depth, and that the
    /// Colossus keeps all his numbers.
    public class BroodTests
    {
        static BossProfile Brood => Resources.Load<BossProfile>("Boss_Brood");
        static BossProfile Colossus => Resources.Load<BossProfile>("Boss_Colossus");

        [Test] public void Imported_NotABoss_NoEntranceNoWorms_HisOwnNumbers()
        {
            var p = Brood;
            Assert.IsNotNull(p, "Resources/Boss_Brood");
            Assert.IsFalse(p.isBoss);
            Assert.AreEqual("", p.entranceClip);
            Assert.AreEqual("", p.wormLoop);
            foreach (var c in new[] { "Idle", "Walk", "Club_Smash", "Blade_Stab", "Charge_Start", "Charge_Loop", "Charge_Stop", "Charge_Wall",
                                      "Turn_L", "Turn_R", "Notice", "Hit", "Stagger", "Sac_Burst", "Death" })
                Assert.IsNotNull(p.Clip(c)?.clip, c);
            Assert.IsTrue(p.Clip("Charge_Loop").loop);
            Assert.AreEqual(0.12f, p.Clip("Charge_Stop").fade, 1e-4f);
            Assert.AreEqual(0.05f, p.Clip("Charge_Wall").fade, 1e-4f);
            Assert.AreEqual(1.5f, p.navRadius);
            Assert.AreEqual(2.8f, p.turnClearance);
            Assert.AreEqual(0.08f, p.turnStart, 1e-4f);
            Assert.AreEqual(1.52f, p.turnDuration, 1e-4f);
            Assert.AreEqual(1.7f, p.walkClipSpeed, 1e-4f);
            Assert.AreEqual(0.5f, p.shotDepth);
            CollectionAssert.AreEqual(new[] { 0.38f, 0.147f, 0.012f }, p.lodHeights);
            Assert.AreEqual(3.6f, p.lodReferenceSize);
            Assert.IsFalse(p.reachesPlatforms);
            Assert.IsTrue(p.aimWindup, "the blade comes in with its tip at the player");
            // hitboxes: the sac x2 and a weak spot, no worms
            var sac = p.hitboxes.Where(h => h.name.StartsWith("Boils")).ToArray();
            Assert.AreEqual(2, sac.Length);
            Assert.IsTrue(sac.All(h => h.weakSpot && Mathf.Approximately(h.multiplier, 2f)));
            Assert.IsFalse(p.hitboxes.Any(h => h.name.StartsWith("Worm")));
        }

        [Test] public void Attacks_ClubIsTheSlam_StabReachesInOncePerPlayer_Charge()
        {
            var p = Brood;
            Assert.AreEqual(3, p.attacks.Length);
            var club = p.Attack("Club_Smash");
            Assert.AreEqual(BossAttackShape.Slam, club.shape);
            Assert.IsFalse(club.indoor);
            Assert.AreEqual(62f / 60f, club.FirstHit, 1e-4f);
            Assert.AreEqual(new Vector2(0.37f, 2.0f), club.centre);
            Assert.AreEqual(1.6f, club.radius); Assert.AreEqual(0.8f, club.fullRadius);

            var stab = p.Attack("Blade_Stab");
            Assert.AreEqual(BossAttackShape.ReachIn, stab.shape);
            Assert.IsTrue(stab.indoor && stab.oncePerPlayer);
            Assert.AreEqual(62f / 60f, stab.FirstHit, 1e-4f);
            Assert.AreEqual(78f / 60f, stab.windowEnd, 1e-4f);
            Assert.AreEqual(2.5f, stab.fitMin, 1e-4f, "root 2.1 m from the wall's outside + the 0.4 m wall");
            Assert.AreEqual(3.36f + 0.35f - BossRules.ReachInMargin, stab.fitMax, 1e-4f);
            Assert.AreEqual(1.9f, p.wallFront);
            Assert.Greater(p.openingLeft, 0.96f / 2f, "a 2 m wall's 0.96 m window is too narrow for the blade");
            Assert.Less(p.openingLeft, 1.5f / 2f, "a 1.5 m door is wide enough");
            Assert.That(p.reachRing.All(r => r >= p.spotMin && r <= p.spotMax));
            Assert.GreaterOrEqual(p.spotMin - p.indoorStop, stab.fitMin - 1e-4f, "stopped short of his spot he still reaches");
            Assert.LessOrEqual(p.spotMax + p.indoorStop, stab.fitMax + 1e-4f);

            var ch = p.Attack("Charge_Start");
            Assert.AreEqual(BossAttackShape.Charge, ch.shape);
            Assert.LessOrEqual(ch.speed, 6.5f);
            Assert.AreEqual(60f, ch.turnRate);
            Assert.AreEqual(2.5f, ch.longest);
            Assert.GreaterOrEqual(ch.minDistance, 6f);
            Assert.AreEqual(0.96f, ch.moveAt, 1e-4f);
            Assert.AreEqual(1.45f, ch.wallDistance, 1e-4f);
            Assert.AreEqual(1.13f, ch.left, 1e-4f);
            Assert.Greater(ch.cooldown, 0f);
        }

        [Test] public void Waves_From7_NotOnBossWaves_AtMostTwoAtOnce()
        {
            Assert.AreEqual(0, BossRules.BroodsInWave(6));
            Assert.AreEqual(1, BossRules.BroodsInWave(7));
            Assert.AreEqual(0, BossRules.BroodsInWave(10));
            Assert.AreEqual(1, BossRules.BroodsInWave(14));
            Assert.AreEqual(2, BossRules.BroodsInWave(15));
            Assert.AreEqual(0, BossRules.BroodsInWave(20));
            Assert.AreEqual(0, BossRules.BroodsInWave(30));
            // one Brood: halfway through the wave's zombies
            Assert.IsFalse(BossRules.BroodDue(7, 0, 0, 20, 27));
            Assert.IsTrue(BossRules.BroodDue(7, 0, 0, 13, 27));
            Assert.IsFalse(BossRules.BroodDue(7, 1, 0, 1, 27), "only one in wave 7");
            // two: at a third and two thirds, never a third alive
            Assert.IsTrue(BossRules.BroodDue(15, 0, 0, 34, 51));
            Assert.IsTrue(BossRules.BroodDue(15, 1, 1, 17, 51));
            Assert.IsFalse(BossRules.BroodDue(15, 1, BossRules.BroodMaxAtOnce, 0, 51));
            Assert.IsFalse(BossRules.BroodDue(10, 0, 0, 0, 51), "boss wave");
        }

        [Test] public void Health_And_Reward()
        {
            var p = Brood;
            Assert.AreEqual(3000f, BossRules.HealthFor(p, 7, 1), 1e-2f);
            Assert.AreEqual(3000f * ZombiesRules.HealthScale(15) / ZombiesRules.HealthScale(7), BossRules.HealthFor(p, 15, 1), 1e-2f);
            Assert.AreEqual(3000f * 1.7f, BossRules.HealthFor(p, 7, 2), 1e-2f);
            Assert.AreEqual(500, BossRules.RewardFor(p, 7));
            Assert.AreEqual(600, BossRules.RewardFor(p, 11));
            // the Colossus keeps his
            Assert.AreEqual(BossRules.Health(Colossus.baseHealth, 10, 1), BossRules.HealthFor(Colossus, 10, 1));
            Assert.AreEqual(BossRules.Reward(20), BossRules.RewardFor(Colossus, 20));
        }

        [Test] public void Charge_MdsSpeedCurves_Steering_Range_Box()
        {
            Assert.AreEqual(0f, BossRules.ChargeStartSpeed(0.5f, 6.5f, 0.96f, 0.5f));
            Assert.AreEqual(3.25f, BossRules.ChargeStartSpeed(1.21f, 6.5f, 0.96f, 0.5f), 1e-3f);
            Assert.AreEqual(6.5f, BossRules.ChargeStartSpeed(1.46f, 6.5f, 0.96f, 0.5f), 1e-3f);
            Assert.AreEqual(6.5f, BossRules.ChargeStopSpeed(0f, 6.5f, 0.8f), 1e-3f);
            Assert.AreEqual(0f, BossRules.ChargeStopSpeed(0.8f, 6.5f, 0.8f), 1e-3f);
            Assert.AreEqual(3.25f, BossRules.ChargeStopSpeed(0.4f, 6.5f, 0.8f), 1e-3f);
            Assert.AreEqual(6f, BossRules.Steer(0f, 90f, 60f, 0.1f), 1e-3f, "60 degrees a second");
            Assert.AreEqual(-6f, BossRules.Steer(0f, -45f, 60f, 0.1f), 1e-3f);
            Assert.IsFalse(BossRules.ChargeFits(5f, 0f, 6f, 15f), "not from close by");
            Assert.IsTrue(BossRules.ChargeFits(6f, 0f, 6f, 15f));
            Assert.IsFalse(BossRules.ChargeFits(10f, 2.5f, 6f, 15f), "not up onto a storey");
            Assert.AreEqual(0.3f, BossRules.WallCloseIn(1.75f, 1.45f, 0.6f), 1e-4f, "his mesh stops him 1.75 m off: closes to md's 1.45 m");
            Assert.AreEqual(0f, BossRules.WallCloseIn(1.2f, 1.45f, 0.6f));
            Assert.AreEqual(0.6f, BossRules.WallCloseIn(3f, 1.45f, 0.6f), 1e-4f);
            Assert.IsTrue(BossRules.LineReaches(9f, 10f, 2.5f), "a player by a wall is off his mesh: still a charge");
            Assert.IsFalse(BossRules.LineReaches(5f, 10f, 2.5f), "a car halfway: no charge");
            Assert.IsTrue(BossRules.InChargeBox(new Vector2(1.3f, 1f), 0f, 0.2f, 1.67f, 1.13f, 2f));
            Assert.IsFalse(BossRules.InChargeBox(new Vector2(1.6f, 1f), 0f, 0.2f, 1.67f, 1.13f, 2f));
            Assert.IsFalse(BossRules.InChargeBox(new Vector2(0f, 2.2f), 0f, 0.2f, 1.67f, 1.13f, 2f));
            Assert.IsFalse(BossRules.InChargeBox(new Vector2(0f, 1f), 2.5f, 0.2f, 1.67f, 1.13f, 2f));
        }

        [Test] public void Charge_ThrowsThePlayerToTheirSide_AndThePushFades()
        {
            var v = BossRules.ThrowVelocity(-0.3f, Vector3.right, Vector3.forward);
            Assert.Less(v.x, 0f, "a player on his left goes left");
            Assert.Greater(v.z, 0f);
            Assert.Greater(BossRules.ThrowVelocity(0f, Vector3.right, Vector3.forward).x, 0f);
            var s = new Vector3(7f, 0f, 3f);
            Assert.AreEqual(s, BattleLife.Player.PlayerMotor.ShoveAt(s, 0f, 0.45f));
            Assert.AreEqual(s * 0.5f, BattleLife.Player.PlayerMotor.ShoveAt(s, 0.225f, 0.45f));
            Assert.AreEqual(Vector3.zero, BattleLife.Player.PlayerMotor.ShoveAt(s, 0.5f, 0.45f));
        }

        [Test] public void Sounds_EveryAttack_AndLoopsEveryRound()
        {
            var p = Brood;
            foreach (var a in new[] { "Club_Smash", "Blade_Stab", "Charge_Start", "Charge_Loop", "Charge_Stop", "Charge_Wall", "Death" })
                Assert.IsTrue(p.sounds.Any(s => s.clip == a), a);
            Assert.IsTrue(p.sounds.All(s => !string.IsNullOrEmpty(s.key)));
            Assert.IsTrue(BossSounds.Crossed(0.9f, 1.1f, 1.0f, 0f));
            Assert.IsFalse(BossSounds.Crossed(1.1f, 1.3f, 1.0f, 0f));
            Assert.IsTrue(BossSounds.Crossed(0.44f, 0.46f, 0f, 0.45f), "a loop plays it every round");
            Assert.IsTrue(BossSounds.Crossed(1.30f, 1.36f, 0f, 0.45f));
            Assert.IsFalse(BossSounds.Crossed(1.36f, 1.40f, 0f, 0.45f));
        }

        [Test] public void Spawned_OnTheGroundAtOnce_NoBossBar_DiesAndEndsTheWave()
        {
            var go = new GameObject("BroodTest");
            UnityEngine.TestTools.LogAssert.ignoreFailingMessages = true;   // the agent finds no navmesh in edit mode
            try
            {
                int alive = BossAI.Alive, minor = BossAI.AliveMinor;
                var ai = BossAI.Create(go, Brood, 7, 1, new BossAI.Entry { start = Vector3.zero, forward = Vector3.forward });
                var hp = go.GetComponent<Health>();
                Assert.AreEqual(3000f, hp.max, 1e-2f);
                Assert.IsTrue(ai.HasLanded, "no entrance: takes damage at once");
                Assert.AreEqual(BossAI.State.Chase, ai.Now);
                Assert.AreEqual(alive + 1, BossAI.Alive);
                Assert.AreEqual(minor + 1, BossAI.AliveMinor);
                Assert.AreNotEqual(ai.Body, BossBody.Active, "not a boss: no boss bar");
                Assert.IsNotNull(go.GetComponent<BossSounds>());
                Assert.AreEqual(3, go.GetComponentInChildren<LODGroup>().lodCount);
                Assert.Greater(go.GetComponentsInChildren<HitZone>().Length, 20);
                Assert.AreEqual(0.5f, BattleLife.Weapons.WeaponFire.ShotDepthOf(hp));
                hp.TakeDamage(hp.max, null);
                Assert.AreEqual(BossAI.State.Dead, ai.Now);
                Assert.AreEqual("Death", ai.Body.Current.name);
                Assert.AreEqual(alive, BossAI.Alive);
                Assert.AreEqual(minor, BossAI.AliveMinor);
            }
            finally { Object.DestroyImmediate(go); UnityEngine.TestTools.LogAssert.ignoreFailingMessages = false; }
        }

        [Test] public void Colossus_KeepsAllHisNumbers()
        {
            var c = Colossus;
            Assert.IsTrue(c.isBoss);
            CollectionAssert.AreEqual(new[] { 5.4f, 6.0f, 6.6f, 7.1f, 7.6f }, c.reachRing);
            Assert.AreEqual(5.4f, c.spotMin); Assert.AreEqual(7.4f, c.spotMax);
            Assert.AreEqual(4.4f, c.reachProbe);
            Assert.AreEqual(4.2f, c.meleeStop); Assert.AreEqual(0.5f, c.indoorStop);
            Assert.IsTrue(c.reachesPlatforms);
            Assert.IsFalse(c.aimWindup);
            Assert.AreEqual(0f, c.turnClearance);
            Assert.AreEqual(0.6f, c.shotDepth);
            Assert.AreEqual(0f, c.openingLeft); Assert.AreEqual(0f, c.wallFront);
            Assert.IsFalse(c.attacks.Any(a => a.oncePerPlayer || a.cooldown > 0f));
            Assert.AreEqual(BossRules.ShotDepth, 0.6f);
        }
    }
}
