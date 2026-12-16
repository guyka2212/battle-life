using UnityEngine.UIElements;

namespace BattleLife.Audio
{
    /// <summary>Hover and click sounds for every Button (and slider/toggle click) in a UI Toolkit tree. One
    /// pair of callbacks on the root catches the whole screen, including buttons added later.</summary>
    public static class UiSounds
    {
        static VisualElement _lastHover;

        public static void Attach(VisualElement root)
        {
            if (root == null || root.ClassListContains("bl-ui-sounds")) return;
            root.AddToClassList("bl-ui-sounds");
            root.RegisterCallback<PointerOverEvent>(e =>
            {
                var b = Interactive(e.target as VisualElement);
                if (b != null && b != _lastHover && b.enabledInHierarchy) Sfx.UI("ui_hover", 0.6f);
                _lastHover = b;
            }, TrickleDown.TrickleDown);
            root.RegisterCallback<ClickEvent>(e =>
            {
                var b = Interactive(e.target as VisualElement);
                if (b != null && b.enabledInHierarchy) Sfx.UI("ui_click");
            }, TrickleDown.TrickleDown);
        }

        /// The Button / Toggle the pointer is on (the event target can be a label inside it).
        static VisualElement Interactive(VisualElement ve)
        {
            for (int i = 0; i < 4 && ve != null; i++, ve = ve.parent)
                if (ve is Button || ve is Toggle) return ve;
            return null;
        }
    }
}
