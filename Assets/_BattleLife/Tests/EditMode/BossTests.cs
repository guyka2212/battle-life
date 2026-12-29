using System.IO;
using System.Linq;
using BattleLife.Core;
using BattleLife.Zombies;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// The Colossus (2026-12-26): wave rule, health, hit rule, attack timing from md's JSON, death and wave end.
    public class BossTests
    {
        const string Json = "Assets/_BattleLife/Art/Animations/Bosses/SK_Zombie_Colossus_Anims.json";
        static BossProfile Profile => Resources.Load<BossProfile>("Boss_Colossus");

        [Test] public void BossEveryTenthWave_WithHalfTheZombies()
        {
            Assert.IsFalse(BossRules.IsBossWave(0)); Assert.IsFalse(BossRules.IsBossWave(9)); Assert.IsFalse(BossRules.IsBossWave(15));
            Assert.IsTrue(BossRules.IsBossWave(10)); Assert.IsTrue(BossRules.IsBossWave(20)); Assert.IsTrue(BossRules.IsBossWave(30));
            Assert.AreEqual(ZombiesRules.ZombiesInStage(9), BossRules.ZombiesInStage(9));
            Assert.AreEqual(18, BossRules.ZombiesInStage(10));   // 36 normally
            Assert.AreEqual(Mathf.CeilToInt(ZombiesRules.ZombiesInStage(20) / 2f), BossRules.ZombiesInStage(20));
        }

        [Test] public void Health_ScalesWithWaveAndPlayers_RewardWithWave()
        {
            Assert.AreEqual(11000f, BossRules.Health(11000f, 10, 1), 0.01f);
            Assert.AreEqual(17600f, BossRules.Health(11000f, 20, 1), 0.01f);
            Assert.AreEqual(11000f * 1.7f, BossRules.Health(11000f, 10, 2), 0.01f);
            Assert.Greater(BossRules.Health(11000f, 30, 4), BossRules.Health(11000f, 20, 4));
            Assert.AreEqual(1500, BossRules.Reward(10)); Assert.AreEqual(3000, BossRules.Reward(20));
        }

        [Test] public void NoHitKillsAFullHealthPlayer()
        {
            foreach (var a in Profile.attacks)
                Assert.Less(BossRules.CapHit(Mathf.Max(a.damage, 999f), 100f), 100f, a.clip);
            Assert.AreEqual(30f, BossRules.CapHit(30f, 100f));
        }

        [Test] public void HitRule_HighestWithin06mBehindTheFirstBox()
        {
            // body (x1) first, boil (x2) 0.3 m behind, worm (x1.5) 0.9 m behind: the boil counts
            Assert.AreEqual(2f, BossRules.PickMultiplier(new[] { 1f, 1.3f, 1.9f }, new[] { 1f, 2f, 1.5f }, 3));
            Assert.AreEqual(1f, BossRules.PickMultiplier(new[] { 1f, 1.7f }, new[] { 1f, 2f }, 2));   // too deep
            Assert.AreEqual(0.5f, BossRules.PickMultiplier(new[] { 2f }, new[] { 0.5f }, 1));
            Assert.AreEqual(1f, BossRules.PickMultiplier(new float[0], new float[0], 0));
        }

        [Test] public void Hitboxes_FromTheJson_WithTheirMultipliers()
        {
            var p = Profile;
            Assert.AreEqual(2f, p.hitboxes.Where(h => h.name.StartsWith("Boils")).Select(h => h.multiplier).Distinct().Single());
            Assert.IsTrue(p.hitboxes.Where(h => h.name.StartsWith("Boils")).All(h => h.weakSpot));
            Assert.AreEqual(0.5f, p.hitboxes.First(h => h.name == "Mask").multiplier);
            Assert.AreEqual(0.6f, p.hitboxes.First(h => h.name == "Hand_L").multiplier);
            Assert.AreEqual(0.6f, p.hitboxes.First(h => h.name == "Foot_R").multiplier);
            var worms = p.hitboxes.Where(h => h.bone.StartsWith("Worm")).ToArray();
            Assert.Greater(worms.Length, 20);
            Assert.IsTrue(worms.All(w => w.multiplier == 1.5f && w.capsule));
            // rest-pose boxes sit on their bones (md's axes converted)
            var hand = p.hitboxes.First(h => h.name == "Hand_L");
            var bone = p.model.GetComponentsInChildren<Transform>(true).First(t => t.name == "Hand_L");
            Assert.Less(Vector3.Distance(hand.a, p.model.transform.InverseTransformPoint(bone.position)), 0.05f);
        }

        [Test] public void Attacks_KeepTheirWarning_AndHitAtMdsFrames()
        {
            // md's SK_Zombie_Colossus_Anims.json (60 fps): warning seconds and hit frames
            var md = new System.Collections.Generic.Dictionary<string, (float warn, int[] frames)>
            {
                ["Hand_Slam"] = (1.1f, new[] { 66 }), ["Sweep"] = (0.9f, new[] { 55, 76 }), ["Worm_Strike"] = (1.3f, new[] { 86, 113 }),
                ["Body_Drop"] = (1.6f, new[] { 97 }), ["Reach_In"] = (1.0f, new[] { 74, 119 }),
            };
            Assert.IsTrue(System.Text.RegularExpressions.Regex.IsMatch(File.ReadAllText(Json), "\"hit_frames\":\\s*\\[\\s*86,\\s*113"), "the JSON still has these frames");
            foreach (var a in Profile.attacks)
            {
                Assert.AreEqual(md[a.clip].warn, a.warning, 1e-4f, a.clip);
                Assert.GreaterOrEqual(a.FirstHit + 1e-4f, a.warning, a.clip + ": no hit before the warning is over");
                CollectionAssert.AreEqual(md[a.clip].frames.Select(x => x / 60f).ToArray(), a.hits, a.clip);
            }
            CollectionAssert.AreEquivalent(new[] { "Hand_Slam", "Sweep", "Worm_Strike", "Body_Drop", "Reach_In" }, Profile.attacks.Select(a => a.clip).ToArray());
            Assert.AreEqual(0.12f, Profile.Attack("Worm_Strike").radius);
        }

        [Test] public void WormLayer_SoftHandover_And_OffAfterDeath()
        {
            var p = Profile;
            var strike = p.Clip("Worm_Strike"); var walk = p.Clip("Walk"); var hit = p.Clip("Hit"); var death = p.Clip("Death");
            Assert.IsTrue(strike.wormsOwn); Assert.IsFalse(walk.wormsOwn); Assert.IsTrue(death.wormsOwn);
            Assert.AreEqual(1f, BossRules.WormWeight(walk, 1f, false));
            Assert.AreEqual(1f, BossRules.WormWeight(strike, 0f, false), 1e-4f);
            Assert.AreEqual(0.5f, BossRules.WormWeight(strike, 0.175f, false), 1e-3f);   // soft curve midpoint
            Assert.AreEqual(0f, BossRules.WormWeight(strike, 1.5f, false), 1e-4f);
            Assert.AreEqual(1f, BossRules.WormWeight(strike, strike.Length, false), 1e-4f);
            Assert.AreEqual(0.08f, hit.wormFadeIn);
            Assert.AreEqual(0f, BossRules.WormWeight(death, death.Length, true), 1e-4f);
            Assert.AreEqual(0.15f, p.Clip("Turn_L").fade); Assert.AreEqual(0.28f, walk.fade);
            Assert.IsTrue(p.Clip("Worm_Loop").loop);
        }

        [Test] public void WormMask_HasTheFiftyWormBones()
        {
            var m = Object.Instantiate(Profile.model);
            try
            {
                var mask = BossBody.WormMask(m.transform, "Worm");
                int on = 0; for (int i = 0; i < mask.transformCount; i++) if (mask.GetTransformActive(i)) on++;
                Assert.AreEqual(50, on);
                Assert.AreEqual(5, BossBody.FindWorms(m.transform, "Worm").Length);
            }
            finally { Object.DestroyImmediate(m); }
        }

        [Test] public void TurnCurve_And_EntranceSlide()
        {
            Assert.AreEqual(0f, BossRules.TurnYaw(90f, 0.1f, 0.1f, 2.2f), 1e-4f);
            Assert.AreEqual(45f, BossRules.TurnYaw(90f, 1.2f, 0.1f, 2.2f), 1e-3f);
            Assert.AreEqual(-90f, BossRules.TurnYaw(-90f, 2.4f, 0.1f, 2.2f), 1e-4f);
            Assert.AreEqual(0f, BossRules.EntranceSlide(6f, 4f, 4.05f, 4.917f));
            Assert.AreEqual(6f, BossRules.EntranceSlide(6f, 5f, 4.05f, 4.917f));
            Assert.AreEqual(8f, Profile.entranceRootFromWall);
            Assert.AreEqual(295 / 60f, Profile.entranceLand, 1e-4f);
        }

        [Test] public void SlamFallsOff_AndSegmentDistance()
        {
            var a = Profile.Attack("Hand_Slam");
            Assert.AreEqual(a.damage, BossRules.SlamDamage(a, 0.5f));
            Assert.AreEqual(a.edgeDamage, BossRules.SlamDamage(a, a.radius), 1e-3f);
            Assert.AreEqual(0f, BossRules.SlamDamage(a, a.radius + 0.1f));
            Assert.AreEqual(1f, BossRules.SegmentDistance(new Vector3(0, 1, 1), new Vector3(0, 1, 2), Vector3.zero, Vector3.up * 2), 1e-4f);
        }

        [Test] public void Invulnerable_UntilLanded_Then_DiesAndEndsTheWave()
        {
            var go = new GameObject("BossTest");
            try
            {
                int before = BossAI.Alive;
                var ai = BossAI.Create(go, Profile, 10, 1, new BossAI.Entry { start = Vector3.zero, forward = Vector3.forward });
                var hp = go.GetComponent<Health>();
                Assert.AreEqual(11000f, hp.max);
                Assert.AreEqual(before + 1, BossAI.Alive);
                Assert.IsFalse(BossRules.WaveCleared(0, BossAI.Alive));
                hp.TakeDamage(500f, null);
                Assert.AreEqual(hp.max, hp.Current, "no damage before he lands");
                Assert.AreEqual("Entrance", ai.Body.Current.name);
                ai.Land();
                hp.TakeDamage(500f, null);
                Assert.AreEqual(hp.max - 500f, hp.Current);
                hp.TakeDamage(hp.max, null);
                Assert.IsTrue(hp.IsDead);
                Assert.AreEqual(BossAI.State.Dead, ai.Now);
                Assert.AreEqual("Death", ai.Body.Current.name);
                Assert.AreEqual(before, BossAI.Alive);
                Assert.IsTrue(BossRules.WaveCleared(0, BossAI.Alive));
                Assert.Greater(go.GetComponentsInChildren<HitZone>().Length, 50);
                Assert.AreEqual(3, go.GetComponentInChildren<LODGroup>().lodCount);
            }
            finally { Object.DestroyImmediate(go); }
        }
    
        [Test]
        public void Shockwave_RollDodges_ForTheHostAndForAClient()
        {
            Assert.IsTrue(BossRules.DodgesShockwave(localRolling: true, remoteRollFlag: false, grounded: true));    // host's own roll
            Assert.IsTrue(BossRules.DodgesShockwave(localRolling: false, remoteRollFlag: true, grounded: true));    // client's synced roll (qa #3)
            Assert.IsTrue(BossRules.DodgesShockwave(false, false, grounded: false));                               // jump
            Assert.IsFalse(BossRules.DodgesShockwave(false, false, grounded: true));                               // standing: hit
            // the roll flag survives the pack that NetPlayer sends
            var packed = BattleLife.Characters.CharacterAnimMath.PackState(BattleLife.Characters.CharacterAnimMath.FlagRoll, 10f);
            BattleLife.Characters.CharacterAnimMath.UnpackState(packed, out int flags, out _);
            Assert.AreNotEqual(0, flags & BattleLife.Characters.CharacterAnimMath.FlagRoll);
        }
    
        [Test]
        public void Entrance_PrefersASpotThePlayerSees()
        {
            // same distance: seen and in view beats seen, beats hidden; landing on a player never wins
            float hidden = BossRules.EntryScore(25f, 3f, 0, 0, 4f);
            float seen = BossRules.EntryScore(25f, 3f, 1, 0, 4f);
            float looking = BossRules.EntryScore(25f, 3f, 1, 1, 4f);
            Assert.Greater(seen, hidden + 2f);
            Assert.Greater(looking, seen + 2f);
            Assert.Greater(BossRules.EntryScore(35f, 0f, 1, 1, 4f), BossRules.EntryScore(22f, 6f, 0, 0, 4f), "a seen spot beats a better distance");
            Assert.Less(BossRules.EntryScore(3f, 6f, 1, 1, 4f), hidden, "never on top of anyone");
            Assert.IsTrue(BossRules.InView(Vector3.forward, new Vector3(1f, 5f, 2f), 55f));
            Assert.IsFalse(BossRules.InView(Vector3.forward, Vector3.back, 55f));
        }

        [Test]
        public void Entrance_SoundComesFromHisDirection_AndShakeFadesWithDistance()
        {
            var listener = Vector3.zero; var boss = new Vector3(0f, 0f, 40f);
            var at = BossEntranceFx.SoundPointFrom(listener, boss);
            Assert.AreEqual(BossEntranceFx.SoundDistance, at.magnitude, 1e-3f);
            Assert.Greater(Vector3.Dot(at.normalized, boss.normalized), 0.999f);
            Assert.AreEqual(new Vector3(3f, 0f, 4f), BossEntranceFx.SoundPointFrom(listener, new Vector3(3f, 0f, 4f)));
            Assert.Greater(BossEntranceFx.ShakeFor(8f), BossEntranceFx.ShakeFor(30f));
            Assert.Greater(BossEntranceFx.ShakeFor(60f), 0.2f);
        }
    
        [Test]
        public void SafeSpots_OpenPlatformInReach_SpotsFitReachIn_AndNoLongWait()
        {
            Assert.AreEqual(2.5f, BossRules.ReachUp(false));
            Assert.GreaterOrEqual(BossRules.ReachUp(true), 4.3f + 0.3f, "the ramp platform (4.3 m) is in reach when open above");
            var reachIn = new BossAttack { minForward = 4.4f, reach = 8.2f };
            for (float fd = 5f; fd <= 8f; fd += 0.1f)
            {
                if (!BossRules.SpotReaches(fd)) continue;
                foreach (float off in new[] { -0.5f, 0f, 0.5f })   // he stops up to 0.5 m from the spot
                {
                    float d = fd + off;
                    Assert.IsTrue(d >= reachIn.minForward + 0.5f && d <= reachIn.reach - BossRules.ReachInMargin, $"spot {fd:F1} m, stopped {off} m off");
                }
            }
            Assert.IsFalse(BossRules.SpotReaches(7.7f), "a spot he would wait at out of reach (qa: 8 m at (-16, 16))");
            Assert.IsTrue(BossRules.PlatformSpotReaches(5.2f) && !BossRules.PlatformSpotReaches(7.5f));
            Assert.IsFalse(BossRules.GiveUpSpot(5f));
            Assert.IsTrue(BossRules.GiveUpSpot(6.5f));
        }
    }
}
