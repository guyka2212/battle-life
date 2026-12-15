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
        bool _show;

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
                if (UpdateAvailable) { _show = true; GameInput.UiOpen = true; GameInput.SetCursorLocked(false); }
            };
        }

        void OnGUI()
        {
            if (!_show) return;
            GUI.depth = -1000;
            UiStyle.Dim();
            var r = UiStyle.CenterRect(520, 240);
            GUI.Box(r, GUIContent.none, UiStyle.Panel);
            GUI.Label(new Rect(r.x, r.y + 24, r.width, 50), "UPDATE", UiStyle.Title);
            GUI.Label(new Rect(r.x + 30, r.y + 90, r.width - 60, 40), $"we have a new update version {LatestVersion}", UiStyle.BodyCenter);
            if (GUI.Button(new Rect(r.x + 60, r.y + 160, 180, 50), "UPDATE", UiStyle.Button))
            {
                Application.OpenURL(_releaseUrl);
                Quit();
            }
            if (GUI.Button(new Rect(r.xMax - 240, r.y + 160, 180, 50), "EXIT", UiStyle.Button)) Quit();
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
