using System.Linq;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using BattleLife.Characters;
using BattleLife.Player;
using BattleLife.Weapons;

namespace BattleLife.Tests
{
    /// md's soldier takes with the SMG's own crouch and roll (2026-12-25), the shotgun on the rifle set with its pump grip,
    /// one recoil kick per shot, and no first-person arms in the death view.
    public class SmgShotgunSetTests
    {
        const string Anims = "Assets/_BattleLife/Art/Animations/SK_Player_Soldier_Anims.fbx";

        [Test] public void SoldierAnims_Have23Takes_SmgHasItsOwnCrouchAndRoll()
        {
            var names = AssetDatabase.LoadAllAssetsAtPath(Anims).OfType<AnimationClip>()
                .Where(c => !c.name.StartsWith("__preview__")).Select(c => c.name).ToList();
            Assert.AreEqual(23, names.Count, string.Join(",", names));
            foreach (var n in new[] { "A_Soldier_SmgCrouchIdle", "A_Soldier_SmgCrouchWalk", "A_Soldier_SmgRoll" })
                CollectionAssert.Contains(names, n);
        }

        [TestCase("wpn_shotgun_breach", "Rifle")]
        [TestCase("wpn_smg_wasp", "Smg")]
        [TestCase("wpn_pistol_m9", "Pistol")]
        [TestCase("wpn_sniper_longbow", "Rifle")]
        public void BodySets(string id, string set) => Assert.AreEqual(set, WeaponViews.BodySetName(id));

        [Test] public void PumpGrip_RotationOnlyForTheShotgun()
        {
            Assert.IsTrue(WeaponViews.GripRotationAuthored("wpn_shotgun_breach"));
            foreach (var id in new[] { "wpn_ar_vanguard", "wpn_smg_wasp", "wpn_sniper_longbow", "wpn_lmg_bulwark", "wpn_energy_arc", "wpn_pistol_m9" })
                Assert.IsFalse(WeaponViews.GripRotationAuthored(id), id);
        }

        [Test] public void OneShot_PlaysOneKick()
        {
            // mt: RifleFire is 0.6 s with a kick every 0.2 s, so a slow gun's single shot used to play three kicks
            Assert.AreEqual(0.2f, CharacterAnimMath.FireKickSeconds("Rifle", 0.6f), 1e-4f);
            Assert.AreEqual(0.4f / 6f, CharacterAnimMath.FireKickSeconds("Smg", 0.4f), 1e-4f);
            Assert.AreEqual(0.4f, CharacterAnimMath.FireKickSeconds("Pistol", 0.4f), 1e-4f);
            Assert.IsTrue(CharacterAnimMath.FireClipRuns(0.1f, 0.2f));
            Assert.IsFalse(CharacterAnimMath.FireClipRuns(0.25f, 0.2f), "stops after one kick");
            Assert.Less(CharacterAnimMath.FireKickSeconds("Rifle", 0.6f), CharacterAnimMath.FireHoldSeconds, "the pose still holds after the kick");
        }

        [Test] public void FpArms_HiddenWhenDead()
        {
            Assert.IsTrue(ViewModelMath.ShowArms(ViewMode.FirstPerson, false));
            Assert.IsFalse(ViewModelMath.ShowArms(ViewMode.FirstPerson, true), "death view / spectating");
            Assert.IsFalse(ViewModelMath.ShowArms(ViewMode.ThirdPerson, false));
        }
    }
}
