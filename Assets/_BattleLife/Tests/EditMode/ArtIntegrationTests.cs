using System.Linq;
using BattleLife.Characters;
using BattleLife.Lobby;
using BattleLife.Network;
using BattleLife.Weapons;
using BattleLife.Zombies;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// md's art delivery wired into the game: first-person arms, walk v2 speeds, weapon holds, team colours,
    /// weapon skins and shop icons.
    public class ArtIntegrationTests
    {
        // ---------------------------------------------------------------- weapon classes

        [TestCase("wpn_pistol_m9", "Pistol", "Pistol", "Pistol")]
        [TestCase("wpn_smg_wasp", "SMG", "SMG", "Smg")]
        [TestCase("wpn_shotgun_breach", "Shotgun", "Shotgun", "Rifle")]
        [TestCase("wpn_ar_vanguard", "AssaultRifle", "Rifle", "Rifle")]
        [TestCase("wpn_sniper_longbow", "Sniper", "Rifle", "Rifle")]
        [TestCase("wpn_lmg_bulwark", "LMG", "Rifle", "Rifle")]
        [TestCase("wpn_energy_arc", "EnergyRifle", "Rifle", "Rifle")]
        public void WeaponClasses_MapToModelsAndClipSets(string id, string model, string arms, string body)
        {
            Assert.AreEqual(model, WeaponViews.ModelKey(id));
            Assert.AreEqual(arms, WeaponViews.ArmsSetName(id));
            Assert.AreEqual(body, WeaponViews.BodySetName(id));
        }

        [Test] public void EveryCatalogWeapon_HasItsOwnModel()
        {
            var v = WeaponViews.Load();
            Assume.That(v != null && v.rifle, "Build Lobby Assets not run");
            foreach (var w in WeaponCatalog.All)
                Assert.AreEqual("SM_Wpn_" + WeaponViews.ModelKey(w.id), v.ModelFor(w.id).name, w.id);
        }

        // ---------------------------------------------------------------- first-person arms

        [Test] public void Arms_HaveAllFourClipSetsWithMdsReloadFrames()
        {
            var v = WeaponViews.Load();
            Assume.That(v != null && v.arms, "md's SK_FP_Arms not built");
            foreach (var set in new[] { "Rifle", "SMG", "Shotgun", "Pistol" })
            {
                var s = v.armsSets.FirstOrDefault(x => x.set == set);
                Assert.IsNotNull(s, set);
                Assert.AreEqual($"A_FP_{set}_Idle", s.idle.name);
                Assert.AreEqual($"A_FP_{set}_Walk", s.walk.name);
                Assert.AreEqual($"A_FP_{set}_Fire", s.fire.name);
                Assert.AreEqual($"A_FP_{set}_Reload", s.reload.name);
                Assert.IsTrue(s.idle.isLooping && s.walk.isLooping, set + " idle/walk loop");
                Assert.IsFalse(s.reload.isLooping, set + " reload plays once");
                if (set == "Pistol") { Assert.AreEqual(12, s.detach); Assert.AreEqual(41, s.attach); Assert.AreEqual(54, s.frames); }
                else if (set == "SMG") { Assert.AreEqual(21, s.detach); Assert.AreEqual(73, s.attach); Assert.AreEqual(108, s.frames); }   // md's SMG reload
                else { Assert.AreEqual(13, s.detach); Assert.AreEqual(46, s.attach); Assert.AreEqual(60, s.frames); }
            }
            Assert.AreEqual(6, v.armsSkins.Count);
            Assert.IsNotNull(v.ArmsMaterial("skin_char_neoncyan"));
            Assert.AreEqual(v.ArmsMaterial("skin_char_recruit"), v.ArmsMaterial("no_such_skin"), "unknown skin falls back to Recruit");
            Assert.IsNotNull(v.armsTeamMask);
            Assert.IsNotNull(v.soldierTeamMask);
        }

        [Test] public void Arms_RigHasMdsSockets()
        {
            var v = WeaponViews.Load();
            Assume.That(v != null && v.arms, "md's SK_FP_Arms not built");
            var names = v.arms.GetComponentsInChildren<Transform>(true).Select(t => t.name).ToList();
            CollectionAssert.IsSubsetOf(new[] { "FP_Root", "Socket_Camera", "Socket_Weapon", "Prop_Mag", "RightHand", "LeftHand" }, names);
        }

        [Test] public void Magazine_RidesTheHandBetweenMdsFrames()
        {
            Assert.IsFalse(ViewModelMath.MagOnHand(0f, 13, 46, 60));
            Assert.IsFalse(ViewModelMath.MagOnHand(12.9f / 60f, 13, 46, 60));
            Assert.IsTrue(ViewModelMath.MagOnHand(13f / 60f, 13, 46, 60));
            Assert.IsTrue(ViewModelMath.MagOnHand(45.9f / 60f, 13, 46, 60));
            Assert.IsFalse(ViewModelMath.MagOnHand(46f / 60f, 13, 46, 60));
            Assert.IsTrue(ViewModelMath.MagOnHand(20f / 54f, 12, 41, 54));
            Assert.IsFalse(ViewModelMath.MagOnHand(1f, 12, 41, 54));
        }

        /// ADS: whatever pose the clip leaves the sight in, the solved pivot puts it on the camera axis at eyeRelief,
        /// looking straight ahead (sight centred, red dot centred).
        [Test] public void Solve_PutsTheSightOnTheCameraAxis()
        {
            var rng = new System.Random(3);
            float R(float a) => (float)(rng.NextDouble() * 2 - 1) * a;
            for (int i = 0; i < 20; i++)
            {
                var sight = Matrix4x4.TRS(new Vector3(R(0.2f), R(0.2f), R(0.4f)), Quaternion.Euler(R(20), R(20), R(20)), Vector3.one);
                var target = new Vector3(0, 0, 0.13f);
                ViewModelMath.Solve(sight, out var pos, out var rot, target);
                var world = Matrix4x4.TRS(pos, rot, Vector3.one) * sight;
                Assert.Less(Vector3.Distance(world.GetColumn(3), target), 1e-4f);
                Assert.Less(Quaternion.Angle(world.rotation, Quaternion.identity), 0.05f);
            }
        }

        [Test] public void ArmsWeights_FollowWeaponState()
        {
            var still = ViewModelMath.Weights(0f, true, 0f, false, 99f, 0.17f, 0f, 0f, 1f);
            Assert.AreEqual(0f, still.walk); Assert.AreEqual(0f, still.fire); Assert.AreEqual(0f, still.reload);
            var walking = ViewModelMath.Weights(5f, true, 0f, false, 99f, 0.17f, 0f, 0f, 1f);
            Assert.AreEqual(1f, walking.walk, 1e-4f);
            Assert.AreEqual(0f, ViewModelMath.Weights(5f, false, 0f, false, 99f, 0.17f, 1f, 0f, 1f).walk, "no walk in the air");
            Assert.AreEqual(1f, ViewModelMath.Weights(0f, true, 0f, false, 0.05f, 0.17f, 0f, 0f, 0.016f).fire, "fire clip up after a shot");
            Assert.AreEqual(1f, ViewModelMath.Weights(0f, true, 0f, true, 99f, 0.17f, 0f, 0f, 1f).reload);
            Assert.Less(ViewModelMath.WalkRate(5f, 4.5f), ViewModelMath.WalkRate(8.5f, 4.5f), "sprint plays the walk faster");
        }

        // ---------------------------------------------------------------- walk v2

        [Test] public void ZombieClipSpeeds_ArePerType()
        {
            Assert.AreEqual(2.0f, CharacterAnimMath.ZombieNaturalSpeed((int)ZombieType.Walker), "md's remade Walker walk (json speed 2.0)");
            Assert.AreEqual(5.2f, CharacterAnimMath.ZombieNaturalSpeed((int)ZombieType.Runner));
            Assert.AreEqual(1.6f, CharacterAnimMath.ZombieNaturalSpeed((int)ZombieType.Tank), "md's remade Tank walk (json speed 1.6)");
            Assert.AreEqual(1.35f, CharacterAnimator.SoldierClipSpeed, "md's walk v2 natural speed");
            Assert.AreEqual(1.2f, CharacterAnimMath.ClipSpeedOr(1.2f, 9f));
            Assert.AreEqual(9f, CharacterAnimMath.ClipSpeedOr(0f, 9f), "unmeasured -> default");
        }

        /// The builder measures each walk clip's planted-foot speed; it must agree with md's numbers.
        [Test] public void MeasuredWalkSpeeds_MatchMdsNumbers()
        {
            var a = LobbyAssets.Load();
            Assume.That(a != null && a.zombieWalkSpeeds.Length == 3 && a.zombieWalkSpeeds.All(s => s > 0f), "walk speeds not measured");
            for (int i = 0; i < 3; i++)
            {
                int type = a.zombies[i].name.Contains("Runner") ? 1 : a.zombies[i].name.Contains("Tank") ? 2 : 0;
                Assert.AreEqual(CharacterAnimMath.ZombieNaturalSpeed(type), a.zombieWalkSpeeds[i], 0.1f * CharacterAnimMath.ZombieNaturalSpeed(type), a.zombies[i].name);
            }
            // md's remade Walker walks at rate 1 at the AI's 2 m/s: its measured walk must say so
            int w = System.Array.FindIndex(a.zombies, z => z.name == "SK_Zombie_Walker");
            Assert.AreEqual(ZombieAI.MoveSpeed(ZombieType.Walker), a.zombieWalkSpeeds[w], 0.2f, "Walker plays at rate ~1");
            int t = System.Array.FindIndex(a.zombies, z => z.name == "SK_Zombie_Tank");
            Assert.AreEqual(ZombieAI.MoveSpeed(ZombieType.Tank), a.zombieWalkSpeeds[t], 0.16f, "remade Tank plays at rate ~1");
            Assert.AreEqual(1.35f, a.soldierWalkSpeed, 0.15f, "soldier walk");
        }

        /// Every zombie type's AI speed is reachable without capping the walk rate, so the feet never skate.
        [Test] public void ZombieMoveSpeeds_NeverOutrunTheirFeet()
        {
            foreach (ZombieType t in System.Enum.GetValues(typeof(ZombieType)))
            {
                float rate = ZombieAI.MoveSpeed(t) / CharacterAnimMath.ZombieNaturalSpeed((int)t);
                Assert.LessOrEqual(rate, CharacterAnimator.ZombieMaxRate, t + " rate");
                Assert.GreaterOrEqual(rate, CharacterAnimator.ZombieMinRate, t + " rate");
                Assert.GreaterOrEqual(ZombieAI.MoveSpeed(t), 1.5f, t + " still a threat");
            }
        }

        [Test] public void Overspeed_LeansOnlyPastTheCap()
        {
            Assert.AreEqual(0f, CharacterAnimMath.OverspeedLean(2f, 1.2f, 2.8f));
            Assert.Greater(CharacterAnimMath.OverspeedLean(8.5f, 1.2f, 2.8f), 0f);
            Assert.LessOrEqual(CharacterAnimMath.OverspeedLean(50f, 1.2f, 2.8f), 0.18f);
        }

        // ---------------------------------------------------------------- third-person holds

        [Test] public void TwoBoneIK_PutsTheHandOnTheGrip()
        {
            var a = new GameObject("upper").transform;
            var b = new GameObject("lower").transform;
            var c = new GameObject("hand").transform;
            try
            {
                b.SetParent(a, false); c.SetParent(b, false);
                a.position = Vector3.zero;
                b.localPosition = new Vector3(0, -0.3f, 0.02f);
                c.localPosition = new Vector3(0, -0.28f, 0.02f);
                var handRot = c.rotation;
                foreach (var target in new[] { new Vector3(0.1f, -0.3f, 0.3f), new Vector3(-0.05f, -0.4f, 0.12f), new Vector3(0.2f, -0.1f, 0.35f) })
                {
                    float miss = CharacterAnimMath.SolveTwoBone(a, b, c, target, 1f, Vector3.down);
                    Assert.Less(miss, 0.002f, "reaches " + target);
                    Assert.Less(Quaternion.Angle(c.rotation, handRot), 0.01f, "hand keeps its rotation");
                }
                Assert.AreEqual(0.3f, Vector3.Distance(a.position, b.position), 1e-3f, "bones keep their length");
            }
            finally { Object.DestroyImmediate(a.gameObject); }
        }

        /// md's rifle grip sits ~6 cm past the left arm's reach: the clavicle swings the shoulder forward first.
        [Test] public void Clavicle_BringsAnOutOfReachGripIntoReach()
        {
            var clav = new GameObject("clav").transform;
            var a = new GameObject("upper").transform;
            var b = new GameObject("lower").transform;
            var c = new GameObject("hand").transform;
            try
            {
                a.SetParent(clav, false); b.SetParent(a, false); c.SetParent(b, false);
                a.localPosition = new Vector3(-0.16f, 0f, 0f);
                b.localPosition = new Vector3(0, -0.3f, 0f);
                c.localPosition = new Vector3(0, -0.3f, 0f);
                var target = a.position + new Vector3(0.05f, -0.2f, 0.6f).normalized * 0.65f;   // 5 cm past the 0.6 m arm
                Assert.Greater(Vector3.Distance(a.position, target), 0.6f);
                CharacterAnimMath.ReachWithClavicle(clav, a, b, c, target);
                CharacterAnimMath.SolveTwoBone(a, b, c, target, 1f, Vector3.down);
                Assert.Less(Vector3.Distance(c.position, target), 0.003f);
            }
            finally { Object.DestroyImmediate(clav.gameObject); }
        }

        [Test] public void Soldier_HoldsTheEquippedWeapon()
        {
            var a = LobbyAssets.Load();
            Assume.That(a != null && a.soldier && a.soldierWalk && WeaponViews.Load()?.rifle, "md's assets not built");
            var root = new GameObject("p");
            try
            {
                var ca = CharacterAnimator.AttachSoldier(root, "skin_char_recruit", false);
                foreach (var w in WeaponCatalog.All)
                {
                    ca.SetWeapon(w.id);
                    Assert.AreEqual(w.id, ca.WeaponId);
                    Assert.IsTrue(ca.Weapon.name.EndsWith(w.id), ca.Weapon.name);
                    Assert.AreEqual("Socket_Weapon_R_" + WeaponViews.BodySetName(w.id), ca.Weapon.parent.name, "md's per-hold socket");
                    Assert.AreEqual(1, root.GetComponentsInChildren<Transform>().Count(t => t.name.StartsWith("Weapon_")), "old gun removed");
                    var expected = a.SoldierSet(WeaponViews.BodySetName(w.id)).set;
                    Assert.AreEqual(expected, ca.ClipSet, w.id);
                }
                ca.ReleaseGraph();
            }
            finally { Object.DestroyImmediate(root); }
        }

        // ---------------------------------------------------------------- team colours

        [Test] public void TeamColours_OnlyInTeamModes()
        {
            Assert.IsFalse(TeamColors.IsTeamMode(GameMode.Zombies, 4));
            Assert.IsFalse(TeamColors.IsTeamMode(GameMode.BattleForLife, 1));
            Assert.IsTrue(TeamColors.IsTeamMode(GameMode.BattleForLife, 2));
            Assert.IsNull(TeamColors.For(false, 3, 3));
            Assert.AreEqual(TeamColors.Friendly, TeamColors.For(true, 3, 3));
            Assert.AreEqual(TeamColors.Enemy, TeamColors.For(true, 4, 3));
        }

        [Test] public void TeamTint_PaintsOnlyTheMaskedPlates()
        {
            var albedo = new Color(0.3f, 0.35f, 0.2f, 1f);
            Assert.AreEqual(albedo, TeamTint.TintAlbedo(albedo, 0f, TeamColors.Enemy), "no mask: skin unchanged");
            var red = TeamTint.TintAlbedo(albedo, 1f, TeamColors.Enemy);
            Assert.Greater(red.r, red.g * 5f, "plates turn red");
            var blue = TeamTint.TintAlbedo(new Color(0.02f, 0.02f, 0.02f), 1f, TeamColors.Friendly);
            Assert.Greater(blue.b, 0.1f, "dark plates still read blue (0.12 floor)");
            var glow = TeamTint.TintEmission(new Color(1f, 0.6f, 0.2f), 1f, TeamColors.Friendly);
            Assert.Greater(glow.b, glow.r, "accent lights take the team colour");
        }

        // ---------------------------------------------------------------- weapon skins and icons

        [Test] public void WeaponSkins_LoadedFromMdsJson()
        {
            var set = WeaponSkinSet.Load();
            Assume.That(set != null, "Build Lobby Assets not run");
            // 9 shared looks for every gun, plus md's baked sets for the remade rifle (one per look, that mesh only)
            Assert.AreEqual(9, set.skins.Count(x => string.IsNullOrEmpty(x.mesh)));
            Assert.IsTrue(set.skins.All(x => string.IsNullOrEmpty(x.mesh) || x.mesh.StartsWith("SM_Wpn_")));
            WeaponSkinSet.Skin Shared(string n) => set.skins.Find(x => x.name == n && string.IsNullOrEmpty(x.mesh));
            foreach (var s in new[] { "CarbonWeave", "TigerStripe", "ArcticCamo", "Riftline", "EmberWasp" })
                Assert.IsNotNull(Shared(s).slots.Find(x => x.slot == "M_Wpn_Body").baseMap, s + " pattern");
            Assert.IsNotNull(Shared("Riftline").slots.Find(x => x.slot == "M_Wpn_Body").emissionMap);
            Assert.AreEqual("TigerStripe", set.SkinFor("wpn_ar_vanguard", "wskin_ar_tiger"));
            Assert.AreEqual("Gunmetal", set.SkinFor("wpn_ar_vanguard", "wskin_smg_neon"), "a skin for another gun does not apply");
            Assert.AreEqual("NeonCyan", set.SkinFor("wpn_energy_arc", null), "base look");
        }

        [Test] public void WeaponSkin_RepaintsTheBody()
        {
            var set = WeaponSkinSet.Load();
            var v = WeaponViews.Load();
            Assume.That(set != null && v != null && v.rifle, "Build Lobby Assets not run");
            var gun = Object.Instantiate(v.rifle);
            try
            {
                set.Apply(gun, "TigerStripe");
                var body = gun.GetComponentsInChildren<Renderer>().SelectMany(r => r.sharedMaterials).First(m => m.name.StartsWith("M_Wpn_Body"));
                Assert.AreEqual("TigerStripe", body.name.Split('_').Last());
                Assert.IsNotNull(body.GetTexture("_BaseColorMap"));
                // the remade rifle wears md's baked set for its own UVs (tiling 1); shared skins tile their pattern (0.45)
                float tiling = WeaponSkinSet.IsRemadeGun(v.rifle) && set.FindSkin("TigerStripe", v.rifle.name)?.mesh == v.rifle.name ? 1f : 0.45f;
                Assert.AreEqual(tiling, body.GetTextureScale("_BaseColorMap").x, 1e-4f);
            }
            finally { Object.DestroyImmediate(gun); }
            Assert.AreEqual("M_Wpn_Body", WeaponSkinSet.SlotName("M_Wpn_Body (Instance)"));
            Assert.AreEqual("M_Wpn_Glow", WeaponSkinSet.SlotName("M_Wpn_Glow_Riftline"));
        }
    }
}
