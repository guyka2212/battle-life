using BattleLife.Characters;
using BattleLife.Fx;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// Follow-ups to md's remade soldier (2026-12-24): shadow body, blood on boots, lobby grip.
    public class SoldierPolishTests
    {
        [Test] public void ShadowBody_DrawsLod1WhileHidden_AndLod0Again()
        {
            var go = new GameObject("Body") { hideFlags = HideFlags.HideAndDontSave };
            var full = new Mesh { name = "LOD0" }; var shadow = new Mesh { name = "LOD1" };
            try
            {
                var r = go.AddComponent<SkinnedMeshRenderer>();
                r.sharedMesh = full;
                CharacterRig.SetShadowBody(r, full, shadow, true);
                Assert.AreSame(shadow, r.sharedMesh, "first person: the shadow comes from LOD1");
                CharacterRig.SetShadowBody(r, full, shadow, false);
                Assert.AreSame(full, r.sharedMesh, "third person / close camera: full detail");
                CharacterRig.SetShadowBody(r, full, null, true);
                Assert.AreSame(full, r.sharedMesh, "no LOD1: left alone");
            }
            finally { Object.DestroyImmediate(go); Object.DestroyImmediate(full); Object.DestroyImmediate(shadow); }
        }

        [TestCase(0.6f)]
        [TestCase(0.25f)]
        public void Decal_BoxBarelyLeavesTheSurface(float depth)
        {
            // The projector looks along -normal, so local +z goes into the surface from the hit point.
            var p = Decals.Pivot(depth);
            float front = p.z - depth * 0.5f, back = p.z + depth * 0.5f;
            Assert.AreEqual(-Decals.Lift, front, 1e-5f, "reaches only a few cm out of the ground (boots stay clean)");
            Assert.Greater(back, 0.15f, "still deep enough for uneven ground");
            Assert.Less(Decals.Lift, 0.06f);
        }

        [Test] public void GripLeftHand_PullsTheHandOntoTheGrip()
        {
            var root = new GameObject("Arm") { hideFlags = HideFlags.HideAndDontSave };
            try
            {
                Transform Bone(string n, Transform parent, Vector3 local)
                {
                    var t = new GameObject(n).transform; t.SetParent(parent, false); t.localPosition = local; return t;
                }
                var clav = Bone("Clav", root.transform, new Vector3(0f, 1.4f, 0f));
                var upper = Bone("Upper", clav, new Vector3(-0.15f, 0f, 0f));
                var lower = Bone("Lower", upper, new Vector3(-0.28f, 0f, 0f));
                var hand = Bone("Hand", lower, new Vector3(-0.26f, 0f, 0f));
                var grip = Bone("Grip", root.transform, new Vector3(-0.2f, 1.25f, 0.35f));
                grip.rotation = Quaternion.Euler(10f, 40f, 70f);
                var before = hand.rotation;
                float left = CharacterRig.GripLeftHand(clav, upper, lower, hand, grip, false, 1f, Vector3.down);
                Assert.Less(left, 0.005f, "hand on the grip");
                Assert.Less(Quaternion.Angle(before, hand.rotation), 0.5f, "today's guns: hand keeps its rotation");
                CharacterRig.GripLeftHand(clav, upper, lower, hand, grip, true, 1f, Vector3.down);
                Assert.Less(Quaternion.Angle(grip.rotation * CharacterAnimMath.HandFromGrip, hand.rotation), 0.5f, "remade guns: md's convention");
                Assert.AreEqual(-1f, CharacterRig.GripLeftHand(clav, upper, lower, hand, null, true, 1f, Vector3.down));
            }
            finally { Object.DestroyImmediate(root); }
        }
    }
}
