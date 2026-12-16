using UnityEngine;
using UnityEngine.UIElements;

namespace BattleLife.UI
{
    /// <summary>References to every UI Toolkit screen (UXML) and the shared PanelSettings, so the
    /// controllers can load them at runtime with no scene wiring. Lives at Resources/UI/UiLibrary;
    /// rebuilt by the "Battle Life/Build UI Library" menu.</summary>
    public class UiLibrary : ScriptableObject
    {
        public PanelSettings panelSettings;
        public VisualTreeAsset settings;
        public VisualTreeAsset pause;
        public VisualTreeAsset results;
        public VisualTreeAsset updatePopup;
        public VisualTreeAsset debugOverlay;
        public VisualTreeAsset hud;
    }
}
