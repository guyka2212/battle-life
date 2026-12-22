using BattleLife.Core;
using BattleLife.Network;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace BattleLife.Tests
{
    /// gp-1: the lobby opens the UI; every way into a match must start with working controls.
    public class MatchInputTests
    {
        bool _ui; float _ts;
        [SetUp] public void Save() { _ui = GameInput.UiOpen; _ts = Time.timeScale; }
        [TearDown] public void Restore() { GameInput.UiOpen = _ui; Time.timeScale = _ts; }

        [Test] public void MenuToMatch_ClearsTheLobbyUiState_ForEveryMode()
        {
            foreach (GameMode m in System.Enum.GetValues(typeof(GameMode)))
            {
                GameInput.UiOpen = true;          // what MainMenu.Start sets
                Time.timeScale = 0f;              // e.g. left from a paused match
                GameInput.SceneLoaded(MatchConfig.SceneFor(m), LoadSceneMode.Single);
                Assert.IsFalse(GameInput.UiOpen, $"{m}: controls dead after the menu");
                Assert.AreEqual(1f, Time.timeScale, $"{m}: time frozen");
            }
        }

        [Test] public void BackToMenu_OpensTheUi()
        {
            GameInput.UiOpen = false;
            GameInput.SceneLoaded(GameInput.MenuScene, LoadSceneMode.Single);
            Assert.IsTrue(GameInput.UiOpen);
        }

        [Test] public void PlayAgain_ReloadingTheMatchScene_GivesControls()
        {
            GameInput.UiOpen = true;   // results screen open
            GameInput.SceneLoaded("Zombies_Graybox", LoadSceneMode.Single);
            Assert.IsFalse(GameInput.UiOpen);
        }

        [Test] public void AdditiveLoads_KeepTheCurrentState()
        {
            GameInput.UiOpen = true;
            GameInput.SceneLoaded("Zombies_Graybox", LoadSceneMode.Additive);
            Assert.IsTrue(GameInput.UiOpen);
        }

        [Test] public void MatchScenes_AreNotTheMenu()
        {
            foreach (GameMode m in System.Enum.GetValues(typeof(GameMode)))
                Assert.IsFalse(GameInput.IsMenuScene(MatchConfig.SceneFor(m)));
        }
    }
}
