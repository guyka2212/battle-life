using System.Linq;
using NUnit.Framework;
using UnityEngine;
using BattleLife.Characters;
using BattleLife.Fx;
using BattleLife.Lobby;
using BattleLife.Weapons;
using BattleLife.Zombies;

namespace BattleLife.Tests
{
    /// md's last three remade guns (LMG, energy rifle, SMG) with their own first-person reloads and the LMG feed cover,
    /// and md's remade Walker (dragging 2 m/s walk, idle, attack swing with a delayed claw, hit flinch, 3 LODs).
    public class RemadeGunsAndWalkerTests
    {
        static Transform Find(GameObject g, string n) => g.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == n);

        // ---------------------------------------------------------------- guns

        [Test] public void RemadeGuns_SocketsMagSkinsAndLods([Values("LMG", "EnergyRifle", "SMG")] string key)
        {
            var views = WeaponViews.Load();
            var g = key == "LMG" ? views.lmg : key == "SMG" ? views.smg : views.energy;
            Assert.AreEqual("SM_Wpn_" + key, g.name);
            Assert.IsTrue(WeaponSkinSet.IsRemadeGun(g), "remade: grip rotation follows its authored Socket_Grip_L");
            foreach (var s in new[] { "Socket_Muzzle", "Socket_ADS", "Socket_Grip_R", "Socket_Grip_L" }) Assert.IsNotNull(Find(g, s), s);
            var mag = g.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name.EndsWith("_Mag") && t.parent == g.transform);
            Assert.IsNotNull(mag, "the view model's _Mag lookup finds the magazine / box / cell");
            var lods = views.LodsFor(g);
            Assert.AreEqual(2, lods.Length);
            Assert.AreEqual(g.name + "_LOD1", lods[0].name);
            Assert.AreEqual(9, WeaponSkinSet.Load().skins.Count(s => s.mesh == g.name), "md's nine baked skins");
        }

        [Test] public void EnergyCell_PivotMoved_StillTheMag()
        {
            var g = WeaponViews.Load().energy;
            var cell = g.GetComponentsInChildren<Transform>(true).First(t => t.name.EndsWith("_Mag") && t.parent == g.transform);
            // md's (0,-113,-30) mm in Blender (-Y forward, Z up) is (0, -0.030, 0.113) m in Unity
            Assert.AreEqual(new Vector3(0f, -0.030f, 0.113f).ToString("F3"), cell.localPosition.ToString("F3"), "md's new pivot");
        }

        [Test] public void PerWeaponReloads_OwnClipAndFrames_HoldStaysRifle()
        {
            var v = WeaponViews.Load();
            void Check(string id, string set, string clip, int detach, int attach, int frames, float seconds)
            {
                var s = v.ArmsFor(id);
                Assert.AreEqual(set, s.set, id);
                Assert.AreEqual(clip, s.reload.name, id);
                Assert.AreEqual((detach, attach, frames), (s.detach, s.attach, s.frames), id);
                Assert.AreEqual(seconds, s.reload.length, 0.02f, id + " clip length");
            }
            Check("wpn_lmg_bulwark", "Rifle", "A_FP_LMG_Reload", 93, 172, 252, 4.2f);
            Check("wpn_energy_arc", "Rifle", "A_FP_EnergyRifle_Reload", 28, 98, 144, 2.4f);
            Check("wpn_smg_wasp", "SMG", "A_FP_SMG_Reload", 21, 73, 108, 1.8f);
            var rifle = v.ArmsFor("wpn_ar_vanguard");
            Assert.AreEqual("A_FP_Rifle_Reload", rifle.reload.name);
            Assert.AreEqual((13, 46, 60), (rifle.detach, rifle.attach, rifle.frames), "the rifle keeps its set's frames");
            Assert.AreSame(rifle, v.ArmsFor("wpn_sniper_longbow"), "same set, no copy");
            Assert.AreEqual("lmg", WeaponViews.ReloadKey("wpn_lmg_bulwark")); Assert.AreEqual("energy", WeaponViews.ReloadKey("wpn_energy_arc"));
            Assert.AreEqual("ar", WeaponViews.ReloadKey("wpn_ar_vanguard")); Assert.AreEqual("smg", WeaponViews.ReloadKey("wpn_smg_wasp"));
            // the hold (and HipNudge, keyed by the set's name) stays the rifle's
            Assert.AreEqual(ViewModelMath.HipNudge("Rifle"), ViewModelMath.HipNudge(v.ArmsFor("wpn_lmg_bulwark").set));
            Assert.AreEqual(new Vector3(0f, 0.03f, 0.10f), ViewModelMath.HipNudge("Rifle"));
            // the reloads match the guns' real reload times, so clip and gameplay end together
            Assert.AreEqual(4.2f, WeaponCatalog.Get("wpn_lmg_bulwark").reloadSeconds);
            Assert.AreEqual(2.4f, WeaponCatalog.Get("wpn_energy_arc").reloadSeconds);
            Assert.AreEqual(1.8f, WeaponCatalog.Get("wpn_smg_wasp").reloadSeconds);
        }

        [Test] public void ReloadSounds_FollowTheWeaponsOwnFrames()
        {
            var s = WeaponViews.Load().ArmsFor("wpn_lmg_bulwark");
            var cues = ReloadCues.For("lmg", s.detach, s.attach, s.frames);
            Assert.AreEqual((93 - 2) / 252f, cues.First(c => c.part == "magout").at, 1e-4f);
            Assert.AreEqual(172 / 252f, cues.First(c => c.part == "magin").at, 1e-4f);
        }

        [Test] public void LmgCover_FromMdsJson_ClosedOutsideAReload()
        {
            var v = WeaponViews.Load();
            Assert.IsNotNull(Find(v.lmg, "SM_Wpn_LMG_Cover"), "the cover is its own part");
            Assert.AreEqual(v.lmg.transform, Find(v.lmg, "SM_Wpn_LMG_Cover").parent);
            var c = v.CoverFor("A_FP_LMG_Reload");
            Assert.IsNotNull(c);
            Assert.AreEqual(253, c.Frames);
            Assert.AreEqual(0f, c.mm[0]); Assert.AreEqual(0f, c.mm[c.Frames - 1], "closed at the end");
            Assert.That(c.mm.Max(), Is.InRange(70f, 75f));
            Assert.That(c.mm.Min(), Is.GreaterThanOrEqualTo(0f));
            Assert.IsNull(v.CoverFor("A_FP_Rifle_Reload"));
            var rest = Quaternion.Euler(0f, 0f, 0f);
            Assert.AreEqual(rest, ViewModelMath.CoverRotation(rest, c, -1f), "no reload: closed");
            Assert.AreEqual(rest, ViewModelMath.CoverRotation(rest, null, 0.5f));
            int peak = System.Array.IndexOf(c.mm, c.mm.Max());
            float p = peak / (float)(c.Frames - 1);
            Assert.AreEqual(c.mm[peak], Quaternion.Angle(rest, ViewModelMath.CoverRotation(rest, c, p)), 0.01f, "at the reload's progress");
            // rear edge up: a point behind the hinge rises
            var rear = ViewModelMath.CoverRotation(rest, c, p) * new Vector3(0f, 0f, -0.1f);
            Assert.Greater(rear.y, 0.05f);
        }

        [Test] public void ParseSeries_SkipsTheClipNamedAsAValue()
        {
            string json = "{\"fps\":60,\"map\":{\"wpn\":\"A_R\"},\"reloads\":{\"A_R\":{\"frames\":2,\"cover_deg\":[0,10,0]}}}";
            var c = ViewModelMath.ParseSeries(json, "A_R", "cover_deg");
            Assert.AreEqual(3, c.Frames);
            Assert.AreEqual(5f, c.AtFraction(0.25f), 1e-4f);
            Assert.AreEqual(10f, c.AtFraction(0.5f), 1e-4f);
            Assert.AreEqual(0f, c.AtFraction(2f), 1e-4f);
        }

        // ---------------------------------------------------------------- Walker

        [Test] public void Walker_ClipSpeedTwo_PlaysAtRateOne()
        {
            Assert.AreEqual(2.0f, CharacterAnimMath.ZombieNaturalSpeed((int)ZombieType.Walker));
            Assert.AreEqual(2.0f, ZombieAI.MoveSpeed(ZombieType.Walker), "the AI speed stays 2 m/s");
            Assert.AreEqual(1f, ZombieAI.MoveSpeed(ZombieType.Walker) / CharacterAnimMath.ZombieNaturalSpeed((int)ZombieType.Walker), 1e-4f);
        }

        [Test] public void AllThreeZombies_HaveOwnIdleAttackHit()
        {
            var a = LobbyAssets.Load();
            int w = System.Array.FindIndex(a.zombies, z => z && z.name == "SK_Zombie_Walker");
            int r = System.Array.FindIndex(a.zombies, z => z && z.name == "SK_Zombie_Runner");
            int t = System.Array.FindIndex(a.zombies, z => z && z.name == "SK_Zombie_Tank");
            Assert.GreaterOrEqual(w, 0); Assert.GreaterOrEqual(r, 0); Assert.GreaterOrEqual(t, 0);
            foreach (int k in new[] { w, r, t })
            {
                Assert.AreEqual("A_Zombie_Idle", a.ZombieIdle(k).name);
                Assert.AreEqual("A_Zombie_Attack", a.ZombieAttack(k).name);
                Assert.AreEqual("A_Zombie_Hit", a.ZombieHit(k).name);
                Assert.IsFalse(a.ZombieAttack(k).isLooping); Assert.IsFalse(a.ZombieHit(k).isLooping); Assert.IsTrue(a.ZombieIdle(k).isLooping);
            }
            Assert.AreEqual(0.35f, a.ZombieAttackHit(w), 1e-4f, "md's hit_second");
            Assert.AreEqual(1.6f, a.ZombieDeath(w).length, 0.02f);
            Assert.AreEqual(0.40f, a.ZombieAttackHit(r), 1e-4f, "Runner: md's hit_second");
            Assert.AreEqual(1.0f, a.ZombieAttack(r).length, 0.02f);
            Assert.AreEqual(1.5f, a.ZombieDeath(r).length, 0.02f);
            Assert.AreEqual(5.2f, a.ZombieWalkSpeed(r), 1e-3f, "Runner: md's run speed from his JSON");
            Assert.AreEqual(0.75f, a.ZombieAttackHit(t), 1e-4f, "Tank: md's hit_second");
            Assert.AreEqual(1.8f, a.ZombieAttack(t).length, 0.02f);
            Assert.AreEqual(2.2f, a.ZombieDeath(t).length, 0.02f);
            Assert.AreNotSame(a.ZombieAttack(w), a.ZombieAttack(t), "each its own swing");
            Assert.AreNotSame(a.ZombieAttack(w), a.ZombieAttack(r), "each its own swing");
        }

        [Test] public void Walker_ThreeLods_ActionsWired_OthersAsBefore()
        {
            foreach (ZombieType t in System.Enum.GetValues(typeof(ZombieType)))
            {
                var go = new GameObject("z");
                try
                {
                    var ca = CharacterAnimator.AttachZombie(go, t, 0);
                    Assert.IsNotNull(ca, t.ToString());
                    var lods = ca.Model.GetComponent<LODGroup>().GetLODs();
                    bool walker = CharacterAnimMath.RemadeZombie((int)t);   // md's remade ones: all three since the Runner (25b7bf8)
                    Assert.IsTrue(walker, t + " remade"); 
                    if (walker)
                    {
                        Assert.AreEqual(3, lods.Length);
                        for (int i = 0; i < 3; i++)
                            Assert.IsTrue(lods[i].renderers.Length > 0 && lods[i].renderers.All(r => CharacterRig.LodLevel(r.name) == i), "LOD" + i + " by name");
                        Assert.AreEqual(t == ZombieType.Tank ? 0.75f : t == ZombieType.Runner ? 0.40f : 0.35f, ca.AttackHitSeconds, 1e-4f);
                        if (t == ZombieType.Runner)
                        {
                            // Bent-over run: the body capsule stops at 1.30 m so head shots from behind reach the skull.
                            Assert.AreEqual(1.30f, ca.BodyHitbox.height, 1e-3f);
                            Assert.AreEqual(1f, ZombieAI.MoveSpeed(t) / CharacterAnimMath.ZombieNaturalSpeed((int)t), 1e-4f, "run at rate 1");
                        }
                        Assert.AreEqual(t == ZombieType.Tank, ca.FullBodyAttack, "the Tank strikes with the whole body");
                        var fit = LobbyAssets.Load().ZombieHead(System.Array.FindIndex(LobbyAssets.Load().zombies, m => m.name == "SK_Zombie_" + t));
                        Assert.Greater(fit.w, 0f, t + " skull measured");
                        Assert.AreEqual(((Vector3)fit).ToString("F3"), ca.HeadHitbox.transform.localPosition.ToString("F3"), "sphere on the skull");
                        float r = ca.HeadHitbox.radius * ca.HeadHitbox.transform.lossyScale.x;
                        Assert.That(r, Is.InRange(0.09f, 0.2f), "world radius of a head");
                    }
                    Assert.AreEqual(walker, ca.HasIdleClip, t + " idle");
                    Assert.AreEqual(walker, ca.HasAttackClip, t + " attack");
                    Assert.AreEqual(walker, ca.HasHitClip, t + " hit");
                    Assert.IsNotNull(ca.HeadHitbox, t + " head hitbox");
                    ca.ReleaseGraph();
                }
                finally { Object.DestroyImmediate(go); }
            }
        }

        [Test] public void Swing_LandsOnceAtTheHitSecond()
        {
            var s = new ZombieAI.Swing();
            Assert.IsFalse(s.Due(5f), "no swing");
            s.Start(10f, 0.35f);
            Assert.IsFalse(s.Due(10.2f));
            Assert.IsTrue(s.Due(10.35f));
            Assert.IsFalse(s.Due(10.5f), "once");
            s.Start(11f, 0.35f); s.Cancel();
            Assert.IsFalse(s.Due(12f), "a dead zombie's swing never lands");
        }

        [Test] public void Swing_DodgedOutOfReach_LandsInReach()
        {
            var p = new GameObject("player").transform;
            try
            {
                p.position = new Vector3(0, 0, 1.7f);
                Assert.IsTrue(ZombieAI.LandsOn(p, Vector3.zero, 1.7f));
                p.position = new Vector3(0, 0, 1.7f + ZombieAI.SwingReachGrace - 0.01f);
                Assert.IsTrue(ZombieAI.LandsOn(p, Vector3.zero, 1.7f), "a step back still gets clawed");
                p.position = new Vector3(0, 0, 3f);
                Assert.IsFalse(ZombieAI.LandsOn(p, Vector3.zero, 1.7f), "a roll / teleport away dodges");
                Assert.IsFalse(ZombieAI.LandsOn(null, Vector3.zero, 1.7f));
            }
            finally { Object.DestroyImmediate(p.gameObject); }
        }

        [Test] public void LobbyWalker_DragsSlowly_FeetStick_OthersAsBefore()
        {
            float r = LobbyDiorama.DioramaWalkRate(0, 2.0f);
            Assert.AreEqual(0.5f, r, 1e-4f);
            Assert.AreEqual(LobbyDiorama.DioramaWalkerSpeed, 2.0f * r, 1e-4f, "ground speed = natural speed x rate");
            Assert.AreEqual(1f, LobbyDiorama.DioramaWalkRate(1, 2.4f), "Runner unchanged");
            Assert.AreEqual(1f, LobbyDiorama.DioramaWalkRate(2, 1.6f), "Tank at its own pace");
            Assert.AreEqual(1f, LobbyDiorama.DioramaWalkRate(0, 0.85f), "never sped up");
        }

        [Test] public void ActionWeight_FadesInAndOut()
        {
            Assert.AreEqual(0f, CharacterAnimMath.ActionWeight(-0.1f, 1.1f));
            Assert.AreEqual(0.5f, CharacterAnimMath.ActionWeight(0.04f, 1.1f), 1e-4f);
            Assert.AreEqual(1f, CharacterAnimMath.ActionWeight(0.5f, 1.1f));
            Assert.AreEqual(0.5f, CharacterAnimMath.ActionWeight(1.0f, 1.1f), 1e-4f);
            Assert.AreEqual(0f, CharacterAnimMath.ActionWeight(1.1f, 1.1f));
            Assert.AreEqual(0f, CharacterAnimMath.ActionWeight(0.2f, 0f));
        }

        [Test] public void WalkerEmission_LikeMdsRenders_OthersUnchanged()
        {
            Assert.AreEqual(4f, BattleLife.EditorTools.ArtIntegrationBuilder.ZombieEmission("Walker"));
            Assert.AreEqual(4f, BattleLife.EditorTools.ArtIntegrationBuilder.ZombieEmission("Runner"), "remade Runner glows at 4 too");
            Assert.AreEqual(4f, BattleLife.EditorTools.ArtIntegrationBuilder.ZombieEmission("Tank"), "remade Tank glows at 4 too");
        }

        // ---------------------------------------------------------------- remade Tank

        [Test] public void Tank_WalksAtRateOne_StrikesEvery19s_DamageNumberKept()
        {
            Assert.AreEqual(1f, ZombieAI.MoveSpeed(ZombieType.Tank) / CharacterAnimMath.ZombieNaturalSpeed((int)ZombieType.Tank), 1e-4f);
            var go = new GameObject("tank");
            try
            {
                var z = ZombieAI.Build(go, ZombieType.Tank, 1f, withBrain: true, variant: 0);
                Assert.AreEqual(30f, z.attackDamage, "damage number unchanged");
                Assert.AreEqual(1.9f, z.attackInterval, 1e-4f);
                Assert.AreEqual(0.75f, z.hitDelay, 1e-4f);
                Assert.AreEqual(0.3f, z.swingReachGrace, 1e-4f);
                Assert.AreEqual(1.8f, z.holdDuringSwing, 0.02f, "stands still for the whole strike");
                Assert.AreEqual(30f / 1.9f, ZombieAI.DamagePerSecond(z.attackDamage, z.attackInterval), 1e-3f);
                Assert.Less(z.hitDelay, z.attackInterval);
                go.GetComponent<CharacterAnimator>().ReleaseGraph();
            }
            finally { Object.DestroyImmediate(go); }
            var w = new GameObject("walker");
            try
            {
                var z = ZombieAI.Build(w, ZombieType.Walker, 1f, withBrain: true, variant: 0);
                Assert.AreEqual(1.1f, z.attackInterval, 1e-4f, "Walker as before");
                Assert.AreEqual(ZombieAI.SwingReachGrace, z.swingReachGrace);
                Assert.AreEqual(0f, z.holdDuringSwing, "the Walker claws on the move");
                w.GetComponent<CharacterAnimator>().ReleaseGraph();
            }
            finally { Object.DestroyImmediate(w); }
        }

        [Test] public void Tank_DodgeWindow_IsTighter()
        {
            var p = new GameObject("player").transform;
            try
            {
                p.position = new Vector3(0, 0, 2.2f + 0.45f);
                Assert.IsTrue(ZombieAI.LandsOn(p, Vector3.zero, 2.2f), "a Walker's 0.6 m grace would still hit");
                Assert.IsFalse(ZombieAI.LandsOn(p, Vector3.zero, 2.2f, ZombieAI.TankSwingReachGrace), "the Tank's 0.3 m does not");
            }
            finally { Object.DestroyImmediate(p.gameObject); }
        }
    }
}
