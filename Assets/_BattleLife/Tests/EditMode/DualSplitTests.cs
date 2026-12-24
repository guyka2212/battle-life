using NUnit.Framework;
using BattleLife.Weapons;

namespace BattleLife.Tests
{
    /// Third person goes dual with md's soldier clips; first person, names and previews wait for the arms' left socket.
    public class DualSplitTests
    {
        const string Pistol = DualPistol.WeaponId;
        DualPistol.Mode _mode; System.Func<bool> _clips, _arms;

        [SetUp] public void Keep() { _mode = DualPistol.Switch; _clips = DualPistol.ClipsDelivered; _arms = DualPistol.ArmsDelivered; }
        [TearDown] public void Restore() { DualPistol.Switch = _mode; DualPistol.ClipsDelivered = _clips; DualPistol.ArmsDelivered = _arms; }

        [Test] public void SoldierClipsOnly_BodiesDual_ViewAndNamesSingle()
        {
            DualPistol.Switch = DualPistol.Mode.Auto;
            DualPistol.ClipsDelivered = () => true; DualPistol.ArmsDelivered = () => false;
            Assert.IsTrue(DualPistol.IsDual(Pistol), "third person: the pair");
            Assert.IsFalse(DualPistol.IsDualView(Pistol), "first person: one pistol");
            Assert.AreEqual("M9 Sidearm", DualPistol.DisplayName(Pistol, "M9 Sidearm"), "name matches the view and the preview");
        }

        [Test] public void BothDelivered_EverythingDual()
        {
            DualPistol.Switch = DualPistol.Mode.Auto;
            DualPistol.ClipsDelivered = () => true; DualPistol.ArmsDelivered = () => true;
            Assert.IsTrue(DualPistol.IsDual(Pistol)); Assert.IsTrue(DualPistol.IsDualView(Pistol));
            Assert.AreEqual(DualPistol.HudName, DualPistol.DisplayName(Pistol, "M9 Sidearm"));
        }

        [Test] public void ArmsWithoutSoldier_StaysSingle()
        {
            DualPistol.Switch = DualPistol.Mode.Auto;
            DualPistol.ClipsDelivered = () => false; DualPistol.ArmsDelivered = () => true;
            Assert.IsFalse(DualPistol.IsDual(Pistol)); Assert.IsFalse(DualPistol.IsDualView(Pistol));
        }

        [Test] public void OneGunView_UsesItForLeftShotsToo()
        {
            Assert.AreEqual(GunHand.Right, DualPistol.ViewHand(GunHand.Left, false));
            Assert.AreEqual(GunHand.Left, DualPistol.ViewHand(GunHand.Left, true));
            Assert.AreEqual(GunHand.Right, DualPistol.ViewHand(GunHand.Right, false));
        }
    }
}
