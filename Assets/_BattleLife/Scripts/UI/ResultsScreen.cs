using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace BattleLife.UI
{
    /// <summary>Match end / results screen (UI Toolkit) for both modes: title, stat rows, the reward
    /// line (filled in when the server answers) and PLAY AGAIN / MAIN MENU.</summary>
    public class ResultsScreen : MonoBehaviour
    {
        public enum Outcome { Neutral, Win, Lose }

        public Action PlayAgain, MainMenu, Lobby;
        VisualElement _root, _stats;
        Label _mode, _title, _reward;
        Button _again, _lobby;

        public static ResultsScreen Create(Transform parent)
        {
            var lib = UiKit.Library;
            if (!lib || !lib.results) { Debug.LogError("[UI] Results UXML missing from UiLibrary"); return null; }
            var doc = UiKit.Spawn("ResultsScreen", lib.results, UiKit.MenuOrder, parent);
            var rs = doc.gameObject.AddComponent<ResultsScreen>();
            var r = doc.rootVisualElement;
            rs._root = r.Q("results-root");
            rs._stats = r.Q("stats");
            rs._mode = r.Q<Label>("mode");
            rs._title = r.Q<Label>("title");
            rs._reward = r.Q<Label>("reward");
            rs._again = r.Q<Button>("again");
            rs._again.clicked += () => rs.PlayAgain?.Invoke();
            r.Q<Button>("menu").clicked += () => rs.MainMenu?.Invoke();
            rs._lobby = r.Q<Button>("lobby");   // party host only: back to the lobby with the party
            if (rs._lobby != null) rs._lobby.clicked += () => rs.Lobby?.Invoke();
            UiKit.Show(rs._root, false);
            return rs;
        }

        public bool IsShown { get; private set; }

        public void Show(string mode, string title, Outcome outcome, IEnumerable<(string name, string value)> stats, bool canPlayAgain, bool canLobby = false)
        {
            IsShown = true;
            _mode.text = mode;
            _title.text = title;
            _title.EnableInClassList("results-title--win", outcome == Outcome.Win);
            _title.EnableInClassList("results-title--lose", outcome == Outcome.Lose);
            _stats.Clear();
            foreach (var (name, value) in stats)
            {
                var row = new VisualElement();
                row.AddToClassList("results-stat");
                row.Add(UiKit.Text(name.ToUpperInvariant(), "results-stat__name"));
                row.Add(UiKit.Text(value, "results-stat__value"));
                _stats.Add(row);
            }
            UiKit.Show(_again, canPlayAgain);
            if (_lobby != null) UiKit.Show(_lobby, canLobby);
            SetReward("Sending results to the server...", false);
            UiKit.Show(_root, true);
        }

        /// warn = no reward / offline (orange) instead of a payout (green).
        public void SetReward(string text, bool warn)
        {
            _reward.text = text;
            _reward.EnableInClassList("results-reward-text--warn", warn);
        }

        public void Hide() { IsShown = false; UiKit.Show(_root, false); }
    }
}
