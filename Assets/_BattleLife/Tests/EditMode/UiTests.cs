using BattleLife.Core;
using BattleLife.UI;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.UIElements;

namespace BattleLife.Tests
{
    public class UiTests
    {
        [Test]
        public void UiScale_FollowsHeight_WithReadableFloor()
        {
            Assert.AreEqual(1f, GameSettings.UiPixelScale(1080, 1f), 1e-4);
            Assert.AreEqual(1440f / 1080f, GameSettings.UiPixelScale(1440, 1f), 1e-4);
            Assert.AreEqual(0.8f, GameSettings.UiPixelScale(720, 1f), 1e-4);    // 720p keeps text readable
            Assert.AreEqual(1.25f, GameSettings.UiPixelScale(1080, 5f), 1e-4);  // user scale is clamped
        }

        [Test]
        public void UpdatePopup_UsesTheRequiredWording()
        {
            Assert.AreEqual("we have a new update version 1.2.3", UpdatePopup.Message("1.2.3"));
        }

        [Test]
        public void UiLibrary_HasEveryScreen_WithTheElementsItsControllerUses()
        {
            var lib = Resources.Load<UiLibrary>("UI/UiLibrary");
            Assert.IsNotNull(lib, "Resources/UI/UiLibrary missing - run Battle Life/Build UI Library");
            Assert.IsNotNull(lib.panelSettings);
            Assert.IsNotNull(lib.panelSettings.themeStyleSheet);
            Check(lib.settings, "settings-root", "sens", "fov", "volume", "uiscale", "quality-prev", "quality-next", "vsync", "fullscreen", "reset", "back");
            Check(lib.pause, "pause-root", "status", "resume", "stop", "payout", "settings", "leave");
            Check(lib.results, "results-root", "mode", "title", "stats", "reward", "again", "menu");
            Check(lib.updatePopup, "update-root", "message", "update", "exit");
            Check(lib.debugOverlay, "debug-root", "debug-panel", "rows", "fps", "toast");
            Check(lib.hud, "hud-root", "minimap-slot", "ring-slot", "ring-text", "feed");
        }

        static void Check(VisualTreeAsset tree, params string[] names)
        {
            Assert.IsNotNull(tree);
            var root = tree.CloneTree();
            foreach (var n in names) Assert.IsNotNull(root.Q(n), $"{tree.name}: missing #{n}");
        }
    }
}
