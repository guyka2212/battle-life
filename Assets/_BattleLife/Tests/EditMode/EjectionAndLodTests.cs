using System.Linq;
using BattleLife.Characters;
using BattleLife.Fx;
using BattleLife.Lobby;
using BattleLife.Weapons;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// md's shell ejection rule, the rifle's LODs and the dual pistols' "both deliveries" rule (2026-12-24).
    public class EjectionAndLodTests
    {
        static readonly Vector3 GunRight = Vector3.right, GunUp = Vector3.up, ViewRight = Vector3.right;

        [Test] public void LongGuns_ThrowLeftOutOfThePort_AndUp()
        {
            foreach (var cls in new[] { "rifle", "smg", "shotgun", "sniper", "lmg" })
            {
                var e = FxMath.Ejection(cls, 1f, GunRight, GunUp, ViewRight, false, false);
                Assert.AreEqual(Vector3.left, e.side, cls);
                Assert.AreEqual(Vector3.up, e.up, cls);
                Assert.AreEqual(1f, e.sideScale); Assert.AreEqual(1f, e.backScale);
            }
            Assert.IsNull(FxMath.CasingKind("energy"), "the Energy Rifle has no shells");
        }

        [Test] public void Pistols_ThrowOutward_RightGunRight_LeftGunLeft()
        {
            Assert.AreEqual(Vector3.right, FxMath.Ejection("pistol", DualPistol.EjectSide(GunHand.Right), GunRight, GunUp, ViewRight, false, false).side);
            Assert.AreEqual(Vector3.left, FxMath.Ejection("pistol", DualPistol.EjectSide(GunHand.Left), GunRight, GunUp, ViewRight, false, false).side);
            // the left gun is the mirror image: its own right axis points the same way, outward still comes from the hand
            Assert.AreEqual(Vector3.left, FxMath.Ejection("pistol", -1f, -GunRight, GunUp, ViewRight, false, false).side);
        }

        [Test] public void FirstPerson_BrassLeavesPastTheCamera_GentlerWhileAiming()
        {
            var hip = FxMath.Ejection("rifle", 1f, GunRight, GunUp, ViewRight, true, false);
            var ads = FxMath.Ejection("rifle", 1f, GunRight, GunUp, ViewRight, true, true);
            Assert.Less(hip.sideScale, 1f); Assert.Less(ads.sideScale, hip.sideScale);
            Assert.Greater(hip.backScale, 1f);
            Assert.Less(hip.up.magnitude, 1f, "a lower arc in first person");
            // worst case of the throw: 2.6 sideways, 1.2 up, 0.3 back (x3): after 0.1 s the case is further back
            // than sideways when aimed, so it goes past the camera instead of across the sight
            Vector3 v = ads.side * 2.6f * ads.sideScale + ads.up * 2.0f - Vector3.forward * 0.3f * ads.backScale;
            Assert.Greater(Mathf.Abs(v.z), Mathf.Abs(v.x));
        }

        [Test] public void RemoteRifle_GetsMdsLods_SkinnedLikeTheGun_SocketsFromTheFullGun()
        {
            var views = WeaponViews.Load();
            if (!views || !views.rifle || views.rifleLods == null || views.rifleLods.Length < 2) Assert.Ignore("rifle LODs not built");
            Assert.AreEqual(2, views.LodsFor(views.rifle).Length);
            Assert.AreEqual(2, views.LodsFor(views.smg).Length, "md's remade SMG has its LODs too (2026-12-25)");
            Assert.AreEqual(0, views.LodsFor(null).Length, "no model, no LODs");
            Assert.AreEqual("SM_Wpn_AssaultRifle_LOD1", views.rifleLods[0].name);
            var gun = Object.Instantiate(views.rifle);
            try
            {
                var g = CharacterAnimator.AddGunLods(gun, views.rifle, "TigerStripe");
                Assert.IsNotNull(g);
                var lods = g.GetLODs();
                Assert.AreEqual(3, lods.Length);
                Assert.IsTrue(lods.All(l => l.renderers.Length > 0));
                int Tris(LOD l) => l.renderers.Sum(r => r.GetComponent<MeshFilter>() ? r.GetComponent<MeshFilter>().sharedMesh.triangles.Length / 3 : 0);
                Assert.Greater(Tris(lods[0]), Tris(lods[1])); Assert.Greater(Tris(lods[1]), Tris(lods[2]));
                var body1 = lods[1].renderers.SelectMany(r => r.sharedMaterials).First(m => m.name.StartsWith("M_Wpn_Body"));
                StringAssert.EndsWith("TigerStripe", body1.name, "the LOD wears the same skin");
                Assert.AreEqual(1, gun.GetComponentsInChildren<Transform>(true).Count(t => t.name == "Socket_Muzzle"), "one muzzle: the full gun's");
            }
            finally { Object.DestroyImmediate(gun); }
        }

        [Test] public void DualPistol_AutoNeedsBothDeliveries()
        {
            var a = LobbyAssets.Load();
            var v = WeaponViews.Load();
            if (!a || !v) Assert.Ignore("assets not built");
            // today: neither the left fire clip nor the arms' left socket are in
            if (!DualPistol.ArmsHaveLeftSocket(v)) Assert.IsFalse(DualPistol.Delivered(a, v));
            var clip = new AnimationClip { name = DualPistol.TpFireL, hideFlags = HideFlags.HideAndDontSave };
            var pistol = a.soldierSets.FirstOrDefault(s => s.set == "Pistol");
            if (pistol == null) Assert.Ignore("no pistol set");
            var keep = pistol.fireL;
            try
            {
                pistol.fireL = clip;   // the soldier's half alone is not enough while the arms lack Socket_Weapon_L
                Assert.AreEqual(DualPistol.ArmsHaveLeftSocket(v), DualPistol.Delivered(a, v));
            }
            finally { pistol.fireL = keep; Object.DestroyImmediate(clip); }
        }
    }
}
