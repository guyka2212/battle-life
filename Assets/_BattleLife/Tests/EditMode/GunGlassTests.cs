using System.Linq;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using BattleLife.EditorTools;

namespace BattleLife.Tests
{
    /// Every gun's sight glass is the one shared clear glass (2026-12-26): transparent, alpha <= 0.05, smooth, no shadow.
    public class GunGlassTests
    {
        [Test] public void EveryGunsGlassSlot_IsTheSharedClearGlass()
        {
            var glass = AssetDatabase.LoadAssetAtPath<Material>(ArtIntegrationBuilder.GunGlassPath);
            Assert.IsNotNull(glass, "M_Wpn_Glass built");
            StringAssert.Contains("Glass", glass.name, "ViewModel finds real sights by this name");
            Assert.AreEqual(1f, glass.GetFloat("_SurfaceType"), "transparent");
            Assert.LessOrEqual(glass.GetColor("_BaseColor").a, 0.05f);
            Assert.AreEqual(0f, glass.GetFloat("_Metallic"));
            Assert.GreaterOrEqual(glass.GetFloat("_Smoothness"), 0.95f);
            Assert.AreEqual(0f, glass.GetFloat("_RefractionModel"));
            Assert.AreEqual(0f, glass.GetFloat("_EnableBlendModePreserveSpecularLighting"));
            Assert.AreEqual(0f, glass.GetFloat("_ReceivesSSRTransparent"));
            Assert.IsFalse(glass.GetShaderPassEnabled("ShadowCaster"), "no shadow from the lens");
            int slots = 0;
            foreach (var p in System.IO.Directory.GetFiles("Assets/_BattleLife/Art/Models/Weapons", "SM_Wpn_*.fbx"))
            {
                var go = AssetDatabase.LoadAssetAtPath<GameObject>(p.Replace('\\', '/'));
                foreach (var r in go.GetComponentsInChildren<Renderer>(true))
                    foreach (var m in r.sharedMaterials.Where(m => m && m.name.Contains("Glass")))
                    { Assert.AreSame(glass, m, go.name); slots++; }
            }
            Assert.GreaterOrEqual(slots, 21, "seven guns x three LODs");
        }
    }
}
