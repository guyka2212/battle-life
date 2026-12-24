using System.Linq;
using BattleLife.Characters;
using BattleLife.Lobby;
using BattleLife.Zombies;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// md's soldier re-export (per-hold sets with a run) and zombie variety.
    public class SoldierRunAndZombieVariantTests
    {
        [Test] public void RunBlend_WalkBelow2_RunAbove3()
        {
            Assert.AreEqual(0f, CharacterAnimMath.RunBlend(1.35f));
            Assert.AreEqual(0f, CharacterAnimMath.RunBlend(2.0f));
            Assert.AreEqual(0.5f, CharacterAnimMath.RunBlend(2.5f), 1e-4f);
            Assert.AreEqual(1f, CharacterAnimMath.RunBlend(5f));
            Assert.AreEqual(1f, CharacterAnimMath.RunBlend(8.5f));
        }

        [Test] public void RunRate_IsSpeedOverClipSpeed()
        {
            Assert.AreEqual(1.7f, CharacterAnimMath.RunRate(8.5f, 5f), 1e-4f);
            Assert.AreEqual(1f, CharacterAnimMath.RunRate(5f, 5f), 1e-4f);
        }

        [Test] public void EveryHold_HasIdleWalkFireRun()
        {
            var a = LobbyAssets.Load();
            Assume.That(a != null && a.soldierSets.Length > 0, "md's assets not built");
            foreach (var set in new[] { "Rifle", "Smg", "Pistol" })
            {
                var cs = a.soldierSets.FirstOrDefault(s => s.set == set);
                Assert.IsNotNull(cs, set);
                Assert.IsTrue(cs.idle && cs.walk && cs.fire && cs.run, set);
                Assert.IsTrue(cs.run.isLooping, set + " run loops");
            }
            // The soldier run speed is the rifle set's: md's json value (5.6 m/s for the 60 fps clips), else measured ~5.0.
            var rifle = a.soldierSets.First(s => s.set == "Rifle");
            Assert.AreEqual(rifle.runSpeed, a.soldierRunSpeed, 0.01f, "soldier run speed is the rifle set's");
            Assert.That(a.soldierRunSpeed, Is.InRange(4.5f, 6.5f), "a sprint, not a walk");
        }

        [Test] public void Soldier_HasEveryHoldSocket()
        {
            var a = LobbyAssets.Load();
            Assume.That(a != null && a.soldier, "md's assets not built");
            foreach (var set in new[] { "Rifle", "Smg", "Pistol" })
                Assert.IsNotNull(CharacterRig.FindDeep(a.soldier.transform, "Socket_Weapon_R_" + set), set);
        }

        [Test] public void Soldier_GraphHasTheRun()
        {
            var a = LobbyAssets.Load();
            Assume.That(a != null && a.soldier && a.soldierWalk, "md's assets not built");
            var root = new GameObject("p");
            try
            {
                var ca = CharacterAnimator.AttachSoldier(root, "skin_char_recruit", false);
                Assert.IsTrue(ca.HasRun);
                Assert.AreEqual(a.soldierRunSpeed * CharacterAnimator.SoldierScale, ca.RunClipSpeed, 0.01f);
                ca.SetWeapon("wpn_pistol_m9");
                Assert.AreEqual("Pistol", ca.ClipSet);
                Assert.IsTrue(ca.HasRun);
                ca.ReleaseGraph();
            }
            finally { Object.DestroyImmediate(root); }
        }

        [Test] public void Zombies_HaveTwoVariantsEach_SharedMaterials()
        {
            var a = LobbyAssets.Load();
            Assume.That(a != null && a.zombies.Length == 3 && a.zombieVariants.Length == 3, "md's assets not built");
            for (int i = 0; i < 3; i++)
            {
                Assert.AreEqual(3, a.ZombieVariantCount(i), a.zombies[i].name);
                var mats = Enumerable.Range(0, 3).Select(v => a.ZombieMaterial(i, v)).ToArray();
                Assert.IsTrue(mats.All(m => m), a.zombies[i].name);
                Assert.AreEqual(3, mats.Select(m => m.GetTexture("_BaseColorMap")).Distinct().Count(), "different BaseColor per look");
                Assert.AreEqual(1, mats.Select(m => m.GetTexture("_MaskMap")).Distinct().Count(), "shared MaskMap");
                Assert.AreEqual(1, mats.Select(m => m.GetTexture("_NormalMap")).Distinct().Count(), "shared Normal");
            }

            var r1 = new GameObject("z1"); var r2 = new GameObject("z2");
            try
            {
                var z1 = CharacterAnimator.AttachZombie(r1, ZombieType.Walker, 2);
                var z2 = CharacterAnimator.AttachZombie(r2, ZombieType.Walker, 2);
                Assert.AreEqual(2, z1.Variant);
                Assert.AreSame(z1.Renderers[0].sharedMaterial, z2.Renderers[0].sharedMaterial, "one material per variant, not per zombie");
                // The variant's material asset. Compared by asset, not by object: right after a LobbyAssets rebuild the
                // asset's array still holds the previous object for the same .mat until the next domain reload.
                var expected = UnityEditor.AssetDatabase.GetAssetPath(a.ZombieMaterial(0, 2));
                Assert.IsNotEmpty(expected);
                Assert.AreEqual(expected, UnityEditor.AssetDatabase.GetAssetPath(z1.Renderers[0].sharedMaterial));
                z1.ReleaseGraph(); z2.ReleaseGraph();
            }
            finally { Object.DestroyImmediate(r1); Object.DestroyImmediate(r2); }
        }

        [Test] public void NetworkedVariant_IsDeterministic_AndUsesEveryLook()
        {
            var seen = new int[3];
            for (ulong id = 1; id < 300; id++)
            {
                int v = LobbyAssets.PickVariant(id, 3);
                Assert.AreEqual(v, LobbyAssets.PickVariant(id, 3), "same id, same look on every client");
                seen[v]++;
            }
            Assert.IsTrue(seen.All(n => n > 60), string.Join(",", seen));
            Assert.AreEqual(0, LobbyAssets.PickVariant(42, 1));
        }
    }
}
