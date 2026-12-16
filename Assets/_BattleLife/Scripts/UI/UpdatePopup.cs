using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace BattleLife.UI
{
    /// <summary>The UPDATE popup (UI Toolkit): title "UPDATE", "we have a new update version X",
    /// buttons UPDATE and EXIT. Drawn above every other screen.</summary>
    public static class UpdatePopup
    {
        public static string Message(string version) => $"we have a new update version {version}";

        public static UIDocument Show(Transform parent, string version, Action onUpdate, Action onExit)
        {
            var lib = UiKit.Library;
            if (!lib || !lib.updatePopup) { Debug.LogError("[UI] UpdatePopup UXML missing from UiLibrary"); return null; }
            var doc = UiKit.Spawn("UpdatePopup", lib.updatePopup, UiKit.PopupOrder, parent);
            var r = doc.rootVisualElement;
            r.Q<Label>("message").text = Message(version);
            r.Q<Button>("update").clicked += () => onUpdate?.Invoke();
            r.Q<Button>("exit").clicked += () => onExit?.Invoke();
            return doc;
        }
    }
}
