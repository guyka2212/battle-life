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

        Renderer Child(string name) { var g = new GameObject(name, typeof(SkinnedMeshRenderer)); g.transform.SetParent(_root.transform, false); return g.GetComponent<Renderer>(); }

        [Test]
        public void Closed_ShowsClosedAndItsLods_HidesOpen()
        {
            _root = new GameObject("Soldier");
            var open = Child(CharacterRig.GloveOpenLNames[0]); var openLod1 = Child(CharacterRig.GloveOpenLNames[0] + "_LOD1");
            var shut = Child(CharacterRig.GloveClosedLNames[0]); var shutLod1 = Child(CharacterRig.GloveClosedLNames[0] + "_LOD1");
            Assert.IsTrue(CharacterRig.SetLeftGlove(_root.transform, true));
            Assert.IsTrue(open.gameObject.activeSelf, "SetActive belongs to the skin / LOD rule");
            Assert.IsFalse(open.enabled); Assert.IsFalse(openLod1.enabled);
            Assert.IsTrue(shut.enabled); Assert.IsTrue(shutLod1.enabled);
            CharacterRig.SetLeftGlove(_root.transform, false);
            Assert.IsTrue(open.enabled); Assert.IsTrue(openLod1.enabled);
            Assert.IsFalse(shut.enabled); Assert.IsFalse(shutLod1.enabled);
        }

        [Test]
        public void ModelWithoutBothVariants_IsUntouched()
        {
            _root = new GameObject("Soldier");
            var open = Child(CharacterRig.GloveOpenLNames[0]);
            Assert.IsFalse(CharacterRig.SetLeftGlove(_root.transform, true));
            Assert.IsTrue(open.enabled);
            Assert.IsFalse(CharacterRig.SetLeftGlove(null, true));
        }
            [Test]
        public void ShadowBody_PairsEachLod0WithItsOwnLod1()
        {
            _root = new GameObject("Soldier");
            Mesh M(string n) => new Mesh { name = n, hideFlags = HideFlags.HideAndDontSave };
            SkinnedMeshRenderer R(string n) { var r = (SkinnedMeshRenderer)Child(n); r.sharedMesh = M(n); return r; }
            var body0 = R("SK_Player_Soldier_LOD0"); var glove0 = R("SK_Player_Soldier_GloveL_Open_LOD0");
            var glove1 = R("SK_Player_Soldier_GloveL_Open_LOD1"); var body1 = R("SK_Player_Soldier_LOD1");
            var pairs = CharacterRig.ShadowPairs(_root.GetComponentsInChildren<SkinnedMeshRenderer>());
            Assert.AreEqual(2, pairs.Count);
            foreach (var (lod0, full, shadow) in pairs)
                Assert.AreEqual(lod0 == body0 ? body1.sharedMesh : glove1.sharedMesh, shadow, lod0.name);
            foreach (var r in _root.GetComponentsInChildren<SkinnedMeshRenderer>()) Object.DestroyImmediate(r.sharedMesh);
        }
    }
}
