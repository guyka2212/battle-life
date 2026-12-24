using NUnit.Framework;
using UnityEngine;
using BattleLife.Characters;

namespace BattleLife.Tests
{
    /// The closed left glove shows only around the second pistol; the open one everywhere else.
    public class GloveSwitchTests
    {
        GameObject _root;

        [TearDown] public void Clean() { if (_root) Object.DestroyImmediate(_root); }

        GameObject Child(string name) { var g = new GameObject(name); g.transform.SetParent(_root.transform, false); return g; }

        [Test]
        public void Closed_ShowsClosedAndItsLods_HidesOpen()
        {
            _root = new GameObject("Soldier");
            var open = Child(CharacterRig.GloveOpenLNames[0]); var openLod1 = Child(CharacterRig.GloveOpenLNames[0] + "_LOD1");
            var shut = Child(CharacterRig.GloveClosedLNames[0]); var shutLod1 = Child(CharacterRig.GloveClosedLNames[0] + "_LOD1");
            Assert.IsTrue(CharacterRig.SetLeftGlove(_root.transform, true));
            Assert.IsFalse(open.activeSelf); Assert.IsFalse(openLod1.activeSelf);
            Assert.IsTrue(shut.activeSelf); Assert.IsTrue(shutLod1.activeSelf);
            CharacterRig.SetLeftGlove(_root.transform, false);
            Assert.IsTrue(open.activeSelf); Assert.IsTrue(openLod1.activeSelf);
            Assert.IsFalse(shut.activeSelf); Assert.IsFalse(shutLod1.activeSelf);
        }

        [Test]
        public void ModelWithoutBothVariants_IsUntouched()
        {
            _root = new GameObject("Soldier");
            var open = Child(CharacterRig.GloveOpenLNames[0]);
            Assert.IsFalse(CharacterRig.SetLeftGlove(_root.transform, true));
            Assert.IsTrue(open.activeSelf);
            Assert.IsFalse(CharacterRig.SetLeftGlove(null, true));
        }
    }
}
