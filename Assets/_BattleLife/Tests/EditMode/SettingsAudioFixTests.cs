using BattleLife.Audio;
using BattleLife.Core;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// QA 2026-12-22 group D: one AudioListener, sensible RESET DEFAULTS, no keys bound to nothing.
    public class SettingsAudioFixTests
    {
        [Test] public void Listener_KeepsTheMainCamerasOne_ElseAnyOther_ElseTheFallback()
        {
            var a = new GameObject("A").AddComponent<AudioListener>();
            var cam = new GameObject("Cam").AddComponent<AudioListener>();
            var fb = new GameObject("Fallback").AddComponent<AudioListener>();
            try
            {
                Assert.AreEqual(1, AudioManager.ListenerToKeep(new[] { a, cam, fb }, cam, fb), "main camera wins");
                Assert.AreEqual(0, AudioManager.ListenerToKeep(new[] { a, fb }, null, fb), "a real listener beats the fallback");
                Assert.AreEqual(0, AudioManager.ListenerToKeep(new[] { fb }, null, fb), "only the fallback");
                Assert.AreEqual(-1, AudioManager.ListenerToKeep(new AudioListener[0], null, null), "none: make one");
            }
            finally { Object.DestroyImmediate(a.gameObject); Object.DestroyImmediate(cam.gameObject); Object.DestroyImmediate(fb.gameObject); }
        }

        [Test] public void ResetDefaults_PicksQualityForTheGpu_NeverJustTheLowest()
        {
            var names = new[] { "High Fidelity", "Balanced", "Performant" };
            Assert.AreEqual(0, GameSettings.RecommendedQuality(names, 8192));
            Assert.AreEqual(1, GameSettings.RecommendedQuality(names, 4096));
            Assert.AreEqual(2, GameSettings.RecommendedQuality(names, 2048));
            Assert.AreEqual(1, GameSettings.RecommendedQuality(new[] { "Low", "Mid", "Ultra" }, 8192), "unknown names: the middle");
        }

        [Test] public void ResetDefaults_KeepsTheDisplayMode()
        {
            bool before = GameSettings.Fullscreen;
            GameSettings.Fullscreen = !before;
            GameSettings.ResetToDefaults();
            Assert.AreEqual(!before, GameSettings.Fullscreen, "the editor keeps whatever was set; a build keeps the current screen mode");
            GameSettings.Fullscreen = before;
        }

        [Test] public void PlannedKeys_AreNotEnabled()
        {
            foreach (var planned in new[] { "Grenade", "Melee", "Ping", "Chat" })
                Assert.IsFalse(GameInput.IsBound(planned), planned + " is bound to nothing yet");
            Assert.IsTrue(GameInput.IsBound("Interact"));
        }
    }
}
