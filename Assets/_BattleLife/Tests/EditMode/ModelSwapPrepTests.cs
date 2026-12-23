using BattleLife.Characters;
using BattleLife.Weapons;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace BattleLife.Tests
{
    /// Code ready for md's remade soldier and rifle (2026-12-23), checked against today's models too.
    public class ModelSwapPrepTests
    {
        // ------------------------------------------------ live ammo display

        [Test] public void AmmoReadout_RedrawsOnlyWhenTheNumberChanges()
        {
            var r = new AmmoReadout();
            Assert.IsTrue(r.Changed(30));
            Assert.IsFalse(r.Changed(30));
            Assert.IsTrue(r.Changed(29));
            Assert.AreEqual(29, r.Shown);
            r.Reset();
            Assert.IsTrue(r.Changed(29), "a re-attached display draws once");
        }

        static int Lit(int value)
        {
            var buf = new Color32[AmmoDisplay.Width * AmmoDisplay.Height];
            AmmoDisplay.Draw(value, buf, AmmoDisplay.Width, AmmoDisplay.Height);
            int n = 0;
            foreach (var c in buf) if (c.r > 0) n++;
            return n;
        }

        [Test] public void AmmoDisplay_DrawsDigitsAndDashes()
        {
            const int cell = 16;   // 4x4 pixels per font cell
            Assert.AreEqual(8 * cell, Lit(1));
            Assert.AreEqual(13 * cell, Lit(8));
            Assert.AreEqual((8 + 12) * cell, Lit(10), "two digits: 1 and 0");
            Assert.AreEqual(2 * 3 * cell, Lit(AmmoDisplay.Blank), "blank shows two dashes");
            Assert.AreEqual(Lit(999), Lit(1500), "clamped to 999");
            Assert.AreEqual(12 * cell, Lit(0));
        }

        [Test] public void AmmoDisplay_DrawAllocatesNothing()
        {
            var buf = new Color32[AmmoDisplay.Width * AmmoDisplay.Height];
            AmmoDisplay.Draw(12, buf, AmmoDisplay.Width, AmmoDisplay.Height);
            long before = System.GC.GetAllocatedBytesForCurrentThread();
            for (int i = 0; i < 200; i++) AmmoDisplay.Draw(i, buf, AmmoDisplay.Width, AmmoDisplay.Height);
            Assert.AreEqual(0, System.GC.GetAllocatedBytesForCurrentThread() - before);
        }

        [Test] public void AmmoDisplay_ShowsBlankWithoutAHolder()
        {
            Assert.AreEqual(AmmoDisplay.Blank, AmmoDisplay.ValueFor(null, "wpn_ar_vanguard"));
        }

        static Material Mat(string name) => new(Shader.Find("HDRP/Lit")) { name = name, hideFlags = HideFlags.HideAndDontSave };

        [Test] public void AmmoDisplay_FindsOnlyTheDisplaySlot()
        {
            var body = Mat("M_Wpn_Body"); var disp = Mat("M_Wpn_Display"); var live = Mat("M_Wpn_Display_Live");
            try
            {
                Assert.AreEqual(1, AmmoDisplay.FindSlot(new[] { body, disp }));
                Assert.AreEqual(0, AmmoDisplay.FindSlot(new[] { live }), "found again after it went live");
                Assert.AreEqual(-1, AmmoDisplay.FindSlot(new[] { body }));
                Assert.AreEqual(-1, AmmoDisplay.FindSlot(null));
            }
            finally { Object.DestroyImmediate(body); Object.DestroyImmediate(disp); Object.DestroyImmediate(live); }
        }

        [Test] public void AmmoDisplay_AttachesOnlyToGunsWithTheSlot()
        {
            var body = Mat("M_Wpn_Body"); var disp = Mat("M_Wpn_Display");
            var oldGun = new GameObject("OldGun") { hideFlags = HideFlags.HideAndDontSave };
            var newGun = new GameObject("NewGun") { hideFlags = HideFlags.HideAndDontSave };
            try
            {
                oldGun.AddComponent<MeshRenderer>().sharedMaterials = new[] { body };
                Assert.IsNull(AmmoDisplay.Attach(oldGun, null, "wpn_ar_vanguard"));
                Assert.IsNull(oldGun.GetComponent<AmmoDisplay>(), "today's guns are left alone");
                Assert.AreSame(body, oldGun.GetComponent<MeshRenderer>().sharedMaterials[0]);

                var r = newGun.AddComponent<MeshRenderer>();
                r.sharedMaterials = new[] { body, disp };
                Assert.IsNotNull(AmmoDisplay.Attach(newGun, null, "wpn_ar_vanguard"));
                var live = r.sharedMaterials[1];
                StringAssert.StartsWith(AmmoDisplay.SlotName, live.name);
                Assert.AreNotSame(disp, live, "the shared display material is not edited");
                var tex = live.GetTexture("_EmissiveColorMap");
                Assert.IsNotNull(tex);
                Assert.AreEqual(AmmoDisplay.Width, tex.width);
                Assert.AreSame(body, r.sharedMaterials[0], "the body slot is untouched");
            }
            finally
            {
                Object.DestroyImmediate(oldGun); Object.DestroyImmediate(newGun);
                Object.DestroyImmediate(body); Object.DestroyImmediate(disp);
            }
        }

        // ------------------------------------------------ pattern skins on UVTile

        [Test] public void PatternSkins_UseUVTileOnlyWhereItIsSafe()
        {
            var auto = WeaponSkinSet.UvSource.Auto;
            Assert.IsTrue(WeaponSkinSet.UseTile(auto, true, true), "remade gun, pattern skin");
            Assert.IsFalse(WeaponSkinSet.UseTile(auto, true, false), "today's guns have no UV1: UV0 as before");
            Assert.IsFalse(WeaponSkinSet.UseTile(auto, false, true), "flat colour skins need no UVs");
            Assert.IsFalse(WeaponSkinSet.UseTile(auto, true, true, srcHasUv0Maps: true), "keeps baked UV0 normal/mask maps in place");
            Assert.IsFalse(WeaponSkinSet.UseTile(WeaponSkinSet.UvSource.UV0, true, true));
            Assert.IsTrue(WeaponSkinSet.UseTile(WeaponSkinSet.UvSource.UVTile, false, true, true));
            Assert.IsFalse(WeaponSkinSet.UseTile(WeaponSkinSet.UvSource.UVTile, true, false), "no UV1: falls back to UV0");
            Assert.AreEqual(new Vector4(0, 1, 0, 0), WeaponSkinSet.Uv1Mask);
        }

        [Test] public void WeaponModels_KeepTheirSecondUvSet_LightmapUvsStayOff()
        {
            // Generating lightmap UVs would overwrite UVTile on md's remade guns.
            int n = 0;
            foreach (var g in AssetDatabase.FindAssets("SM_Wpn_ t:Model"))
            {
                var imp = AssetImporter.GetAtPath(AssetDatabase.GUIDToAssetPath(g)) as ModelImporter;
                if (!imp) continue;
                n++;
                Assert.IsFalse(imp.generateSecondaryUV, imp.assetPath);
            }
            Assert.Greater(n, 0);
        }

        // ------------------------------------------------ soldier LODs

        [Test] public void SoldierLods_FollowMdsNames()
        {
            Assert.AreEqual(0, CharacterRig.LodLevel("SK_Player_Soldier_LOD0"));
            Assert.AreEqual(1, CharacterRig.LodLevel("SK_Player_Soldier_LOD1"));
            Assert.AreEqual(2, CharacterRig.LodLevel("SK_Player_Soldier_LOD2"));
            Assert.AreEqual(0, CharacterRig.LodLevel("SK_Player_Soldier_Crest"), "the crest rides with LOD0");
            Assert.AreEqual(1, CharacterRig.LodLevel("SP_Helmet_LOD1"), "remade soldier in parts");
            Assert.AreEqual(-1, CharacterRig.LodLevel("SK_Zombie_Walker"));
            Assert.AreEqual(-1, CharacterRig.LodLevel(null));
            Assert.AreEqual(3, CharacterRig.LodHeights.Length);
            Assert.Greater(CharacterRig.LodHeights[0], CharacterRig.LodHeights[1]);
            Assert.Greater(CharacterRig.LodHeights[1], CharacterRig.LodHeights[2]);
        }
    }
}
