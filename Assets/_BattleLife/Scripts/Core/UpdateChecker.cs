using System;
using UnityEngine;
using UnityEngine.Networking;

namespace BattleLife.Core
{
    /// <summary>On game start, compares Application.version with the latest GitHub release and
    /// shows the UPDATE popup if a newer one exists.</summary>
    public class UpdateChecker : MonoBehaviour
    {
        public const string Repo = "guyka2212/battle-life";
        public static string LatestVersion { get; private set; }
        public static bool UpdateAvailable { get; private set; }

        string _releaseUrl;

        [Serializable] class Release { public string tag_name; public string html_url; public bool draft; public bool prerelease; }

        void Start()
        {
            var req = UnityWebRequest.Get($"https://api.github.com/repos/{Repo}/releases/latest");
            req.SetRequestHeader("User-Agent", "BattleLife-Game");
            req.SetRequestHeader("Accept", "application/vnd.github+json");
            req.timeout = 8;
            req.SendWebRequest().completed += _ =>
            {
                if (req.result != UnityWebRequest.Result.Success) { req.Dispose(); return; } // 404 = no releases yet
                var rel = JsonUtility.FromJson<Release>(req.downloadHandler.text);
                req.Dispose();
                if (rel == null || string.IsNullOrEmpty(rel.tag_name)) return;
                LatestVersion = rel.tag_name.TrimStart('v', 'V');
                _releaseUrl = rel.html_url;
                UpdateAvailable = VersionUtil.IsNewer(rel.tag_name, Application.version);
                if (UpdateAvailable) { GameInput.UiOpen = true; GameInput.SetCursorLocked(false); ShowPopup(); }
            };
        }

        void ShowPopup()
        {
            BattleLife.UI.UpdatePopup.Show(transform, LatestVersion,
                onUpdate: () => { if (!string.IsNullOrEmpty(_releaseUrl)) Application.OpenURL(_releaseUrl); Quit(); },
                onExit: Quit);
        }

        static void Quit()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }
    }
}
