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
            // 18x30 seven-segment glyphs, 3 px strokes (pixel counts worked out separately from the segment boxes).
            Assert.AreEqual(90, Lit(1));
            Assert.AreEqual(288, Lit(8));
            Assert.AreEqual(90 + 252, Lit(10), "two digits: 1 and 0");
            Assert.AreEqual(2 * 54, Lit(AmmoDisplay.Blank), "blank shows two dashes");
            Assert.AreEqual(Lit(999), Lit(1500), "clamped to 999");
            Assert.AreEqual(252, Lit(0));
        }

        [Test] public void AmmoDisplay_IsPortraitLikeMdsQuad()
        {
            Assert.Greater(AmmoDisplay.Height, AmmoDisplay.Width, "md's quad is about 30 x 37 mm");
            Assert.AreEqual(30f / 37f, (float)AmmoDisplay.Width / AmmoDisplay.Height, 0.02f);
            Assert.Greater(AmmoDisplay.GlyphH, AmmoDisplay.GlyphW, "digits taller than wide");
            Assert.LessOrEqual(3 * AmmoDisplay.GlyphW + 2 * AmmoDisplay.Gap, AmmoDisplay.Width, "999 fits");
            Assert.LessOrEqual(AmmoDisplay.PipTop + AmmoDisplay.PipH, AmmoDisplay.Height);
            Assert.Greater(AmmoDisplay.PipTop, AmmoDisplay.DigitTop + AmmoDisplay.GlyphH, "pips sit under the digits");
            Assert.Greater(AmmoDisplay.Glow.r, AmmoDisplay.Glow.g, "orange, like md's picture");
            Assert.Greater(AmmoDisplay.Glow.g, AmmoDisplay.Glow.b);
        }

        [Test] public void AmmoDisplay_PipsShowHowFullTheMagazineIs()
        {
            Assert.AreEqual(8, AmmoDisplay.PipsLit(30, 30));
            Assert.AreEqual(1, AmmoDisplay.PipsLit(1, 30), "one round still lights a pip");
            Assert.AreEqual(0, AmmoDisplay.PipsLit(0, 30));
            Assert.AreEqual(4, AmmoDisplay.PipsLit(15, 30));
            Assert.AreEqual(0, AmmoDisplay.PipsLit(5, 0));
            var buf = new Color32[AmmoDisplay.Width * AmmoDisplay.Height];
            AmmoDisplay.Draw(15, 30, buf, AmmoDisplay.Width, AmmoDisplay.Height);
            int bright = 0, dim = 0;
            foreach (var c in buf) { if (c.r == 255) bright++; else if (c.r > 0) dim++; }
            int pip = AmmoDisplay.PipW * AmmoDisplay.PipH;
            Assert.AreEqual(4 * pip, dim, "four empty pips, dim");
            Assert.AreEqual(Lit(15) + 4 * pip, bright, "digits plus four full pips");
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

        // ------------------------------------------------ baked per-mesh skins (SM_Wpn_AssaultRifle_Skins.json)

        static Texture2D Tex(string name) => new(4, 4) { name = name, hideFlags = HideFlags.HideAndDontSave };

        [Test] public void BakedSkin_CoversEveryBodySlotOnUV0WithWhiteBase()
        {
            var bc = Tex("T_Wpn_AssaultRifle_Spartan_BaseColor"); var em = Tex("T_Wpn_AssaultRifle_Spartan_Emission");
            try
            {
                var k = WeaponSkinSet.TextureSetSkin("Spartan", "SM_Wpn_AssaultRifle", bc, em, 6f);
                Assert.AreEqual("SM_Wpn_AssaultRifle", k.mesh);
                CollectionAssert.AreEquivalent(WeaponSkinSet.BodySlots, k.slots.ConvertAll(x => x.slot));
                foreach (var sl in k.slots)
                {
                    Assert.AreEqual(Color.white, sl.baseColor);
                    Assert.AreSame(bc, sl.baseMap); Assert.AreSame(em, sl.emissionMap);
                    Assert.AreEqual(1f, sl.tiling); Assert.AreEqual(6f, sl.emissionIntensity);
                    Assert.AreEqual(WeaponSkinSet.UvSource.UV0, sl.uv);
                }
                Assert.IsFalse(WeaponSkinSet.UseTile(WeaponSkinSet.UvSource.UV0, true, true), "never on UVTile");
            }
            finally { Object.DestroyImmediate(bc); Object.DestroyImmediate(em); }
        }

        [Test] public void BakedSkin_OnlyTheRifleUsesIt_OtherGunsKeepTheSharedSkin()
        {
            var set = ScriptableObject.CreateInstance<WeaponSkinSet>();
            var bc = Tex("bc");
            try
            {
                var shared = new WeaponSkinSet.Skin { name = "Gunmetal" };
                set.skins.Add(shared);
                var baked = WeaponSkinSet.TextureSetSkin("Gunmetal", "SM_Wpn_AssaultRifle", bc, null, 6f);
                set.skins.Add(baked);
                Assert.AreSame(baked, set.FindSkin("Gunmetal", "SM_Wpn_AssaultRifle"));
                Assert.AreSame(shared, set.FindSkin("Gunmetal", "SM_Wpn_LMG"), "the LMG shares the skin name");
                Assert.AreSame(shared, set.FindSkin("Gunmetal", null));
                Assert.IsNull(set.FindSkin("Nope", "SM_Wpn_AssaultRifle"));
                var inst = new GameObject("SM_Wpn_AssaultRifle(Clone)") { hideFlags = HideFlags.HideAndDontSave };
                Assert.AreEqual("SM_Wpn_AssaultRifle", WeaponSkinSet.MeshOf(inst));
                inst.name = "Weapon_wpn_ar_vanguard";
                Assert.IsNull(WeaponSkinSet.MeshOf(inst), "renamed instances need the mesh passed in");
                Object.DestroyImmediate(inst);
            }
            finally { Object.DestroyImmediate(set); Object.DestroyImmediate(bc); }
        }

        [Test] public void BakedSkin_MaterialUsesItsMapsAndTheSharedNormalAndMask()
        {
            var src = Mat("M_Wpn_Body");
            var pattern = Tex("T_WpnSkin_TigerStripe_BaseColor");
            src.SetTexture("_BaseColorMap", pattern);
            src.SetTextureScale("_BaseColorMap", Vector2.one * 4f);
            var bc = Tex("bc"); var em = Tex("em"); var nrm = Tex("n"); var mask = Tex("m");
            Material m = null;
            try
            {
                var k = WeaponSkinSet.TextureSetSkin("TigerStripe", "SM_Wpn_AssaultRifle", bc, em, 6f);
                var maps = new WeaponSkinSet.MeshMaps { mesh = "SM_Wpn_AssaultRifle", normalMap = nrm, maskMap = mask };
                m = WeaponSkinSet.Make(src, k.slots[0], k.name, false, maps);
                Assert.AreSame(bc, m.GetTexture("_BaseColorMap"), "no pattern on top");
                Assert.AreEqual(Vector2.one, m.GetTextureScale("_BaseColorMap"));
                Assert.AreSame(em, m.GetTexture("_EmissiveColorMap"));
                Assert.AreSame(nrm, m.GetTexture("_NormalMap"));
                Assert.AreSame(mask, m.GetTexture("_MaskMap"));
                Assert.AreEqual(Color.white, m.GetColor("_BaseColor"));
                Assert.AreEqual(0f, m.GetFloat("_UVBase"));
                Assert.AreEqual((Vector4)WeaponSkinSet.Uv0Mask, m.GetVector("_UVMappingMask"));
                Assert.AreEqual(1f, m.GetFloat("_MetallicRemapMax"));
            }
            finally
            {
                Object.DestroyImmediate(m); Object.DestroyImmediate(src);
                foreach (var t in new[] { pattern, bc, em, nrm, mask }) Object.DestroyImmediate(t);
            }
        }

        // ------------------------------------------------ left hand on Socket_Grip_L

        [Test] public void GripRotation_AppliedOnlyWhereAuthored()
        {
            var hand = Quaternion.Euler(10, 20, 30); var socket = Quaternion.Euler(-40, 75, 5);
            Assert.AreEqual(hand, CharacterAnimMath.GripHandRotation(hand, socket, false, 1f), "today's guns: unchanged");
            Assert.AreEqual(hand, CharacterAnimMath.GripHandRotation(hand, socket, true, 0f));
            Assert.Less(Quaternion.Angle(socket * CharacterAnimMath.HandFromGrip, CharacterAnimMath.GripHandRotation(hand, socket, true, 1f)), 0.01f);
            var half = CharacterAnimMath.GripHandRotation(hand, socket, true, 0.5f);
            Assert.AreEqual(Quaternion.Angle(hand, socket * CharacterAnimMath.HandFromGrip) * 0.5f, Quaternion.Angle(hand, half), 0.1f);
            // md's convention: socket axes to hand axes is a fixed 90+ degree turn, not identity.
            Assert.AreEqual(1f, Quaternion.Dot(CharacterAnimMath.HandFromGrip, new Quaternion(-0.657152f, 0.261059f, -0.261059f, 0.657151f)), 1e-4f);
        }

        [Test] public void GripRotation_TodaysGunsAreNotRemade()
        {
            // Their Socket_Grip_L already has a (non-hand) rotation, so the marker must not be "rotation != identity".
            foreach (var p in System.IO.Directory.GetFiles("Assets/_BattleLife/Art/Models/Weapons", "SM_Wpn_*.fbx"))
            {
                var go = AssetDatabase.LoadAssetAtPath<GameObject>(p.Replace('\\', '/'));
                bool hasDisplay = false;
                foreach (var r in go.GetComponentsInChildren<Renderer>(true)) hasDisplay |= AmmoDisplay.FindSlot(r.sharedMaterials) >= 0;
                // every gun with md's ammo display is a remade one; the remade pistol (2026-12-24) has no display
                if (hasDisplay) Assert.IsTrue(WeaponSkinSet.IsRemadeGun(go), go.name + ": a display gun carries UVTile");
                else if (go.name.StartsWith("SM_Wpn_Pistol") || go.name.StartsWith("SM_Wpn_Shotgun") || go.name.StartsWith("SM_Wpn_Sniper")
                         || go.name.StartsWith("SM_Wpn_LMG") || go.name.StartsWith("SM_Wpn_EnergyRifle") || go.name.StartsWith("SM_Wpn_SMG"))
                    Assert.IsTrue(WeaponSkinSet.IsRemadeGun(go), go.name + ": md's remade pistol / shotgun / sniper / LMG / energy rifle / SMG");
                else Assert.IsFalse(WeaponSkinSet.IsRemadeGun(go), go.name + ": not remade yet");
            }
        }

        // ------------------------------------------------ remade soldier

        [Test] public void SoldierSkins_AreDoubleSided()
        {
            var a = BattleLife.Lobby.LobbyAssets.Load();
            Assert.IsNotNull(a);
            Assert.Greater(a.skins.Count, 0);
            foreach (var k in a.skins)
            {
                Assert.AreEqual(1f, k.material.GetFloat("_DoubleSidedEnable"), k.material.name + ": md's plates have no inner faces");
                Assert.AreEqual(0f, k.material.GetFloat("_CullMode"), k.material.name);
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
