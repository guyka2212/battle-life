using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace BattleLife.UI
{
    /// <summary>Esc pause menu (UI Toolkit): RESUME, STOP - CASH OUT (zombies only), SETTINGS, LEAVE MATCH.
    /// GameHud owns the open/closed state, time scale and cursor; this only shows it.</summary>
    public class PauseScreen : MonoBehaviour
    {
        public Action Resume, Stop, Leave;
        VisualElement _root, _stop, _stopHint;
        Label _status, _payout;

        public static PauseScreen Create(Transform parent)
        {
            var lib = UiKit.Library;
            if (!lib || !lib.pause) { Debug.LogError("[UI] Pause UXML missing from UiLibrary"); return null; }
            var doc = UiKit.Spawn("PauseScreen", lib.pause, UiKit.MenuOrder, parent);
            var pm = doc.gameObject.AddComponent<PauseScreen>();
            var r = doc.rootVisualElement;
            pm._root = r.Q("pause-root");
            pm._stop = r.Q("stop");
            pm._stopHint = r.Q("stop-hint");
            pm._status = r.Q<Label>("status");
            pm._payout = r.Q<Label>("payout");
            r.Q<Button>("resume").clicked += () => pm.Resume?.Invoke();
            r.Q<Button>("stop").clicked += () => pm.Stop?.Invoke();
            r.Q<Button>("leave").clicked += () => pm.Leave?.Invoke();
            r.Q<Button>("settings").clicked += () =>
            {
                UiKit.Show(pm._root, false);
                SettingsScreen.Open(() => UiKit.Show(pm._root, pm.IsShown));
            };
            UiKit.Show(pm._root, false);
            return pm;
        }

        public bool IsShown { get; private set; }

        /// status: one line under the title. payout: null hides the STOP button (Battle for Life, online clients...).
        public void Show(string status, long? payout)
        {
            IsShown = true;
            _status.text = status;
            UiKit.Show(_stop, payout.HasValue);
            UiKit.Show(_stopHint, payout.HasValue);
            if (payout.HasValue) _payout.text = "~$" + payout.Value.ToString("N0");
            UiKit.Show(_root, true);
        }

        public void Hide()
        {
            IsShown = false;
            UiKit.Show(_root, false);
            if (SettingsScreen.IsOpen) SettingsScreen.Close();
        }
    }
}
