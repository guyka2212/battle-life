using System.IO;
using BattleLife.UI;
using UnityEditor;
using UnityEngine;
using UnityEngine.UIElements;

namespace BattleLife.EditorTools
{
    /// <summary>Builds the shared PanelSettings and Resources/UI/UiLibrary that point the runtime UI
    /// controllers at the UXML screens under Assets/_BattleLife/UI.</summary>
    public static class UiLibraryBuilder
    {
        const string UiDir = "Assets/_BattleLife/UI";
        const string PanelPath = UiDir + "/Theme/BattleLifePanel.asset";
        const string ThemePath = UiDir + "/Theme/BattleLife.tss";
        const string LibDir = "Assets/_BattleLife/Resources/UI";
        const string LibPath = LibDir + "/UiLibrary.asset";

        [MenuItem("Battle Life/Build UI Library")]
        public static void Build()
        {
            var panel = AssetDatabase.LoadAssetAtPath<PanelSettings>(PanelPath);
            if (!panel)
            {
                panel = ScriptableObject.CreateInstance<PanelSettings>();
                AssetDatabase.CreateAsset(panel, PanelPath);
            }
            panel.themeStyleSheet = AssetDatabase.LoadAssetAtPath<ThemeStyleSheet>(ThemePath);
            panel.scaleMode = PanelScaleMode.ConstantPixelSize;
            panel.scale = 1f;
            panel.sortingOrder = 0;
            panel.clearColor = false;
            EditorUtility.SetDirty(panel);

            Directory.CreateDirectory(LibDir);
            var lib = AssetDatabase.LoadAssetAtPath<UiLibrary>(LibPath);
            if (!lib)
            {
                lib = ScriptableObject.CreateInstance<UiLibrary>();
                AssetDatabase.CreateAsset(lib, LibPath);
            }
            lib.panelSettings = panel;
            lib.settings = Tree("Settings/Settings");
            lib.pause = Tree("Pause/Pause");
            lib.results = Tree("Results/Results");
            lib.updatePopup = Tree("UpdatePopup/UpdatePopup");
            lib.debugOverlay = Tree("DebugOverlay/DebugOverlay");
            lib.hud = Tree("Hud/HudOverlay");
            EditorUtility.SetDirty(lib);
            AssetDatabase.SaveAssets();
            Debug.Log("[BattleLife] UI library built: " + LibPath);
        }

        static VisualTreeAsset Tree(string name)
        {
            var t = AssetDatabase.LoadAssetAtPath<VisualTreeAsset>($"{UiDir}/{name}.uxml");
            if (!t) Debug.LogError("[BattleLife] Missing UXML " + name);
            return t;
        }
    }
}
