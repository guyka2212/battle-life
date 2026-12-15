using BattleLife.Core;
using BattleLife.Network;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace BattleLife.UI
{
    /// <summary>Placeholder main menu (ud will replace it with UI Toolkit): pick a mode, play solo,
    /// host a party (Unity Sessions: Lobby + Relay, share the code) or join one, or LAN play.</summary>
    public class MainMenu : MonoBehaviour
    {
        enum Screen { Home, Party, Join, Lan }
        Screen _screen = Screen.Home;
        string _code = "", _ip = "127.0.0.1";
        bool _busy;

        void Start()
        {
            Time.timeScale = 1f;
            GameInput.UiOpen = true;
            GameInput.SetCursorLocked(false);
            if (!FindAnyObjectByType<Camera>())
            {
                var cam = new GameObject("MenuCamera").AddComponent<Camera>();
                cam.clearFlags = CameraClearFlags.SolidColor;
                cam.backgroundColor = new Color(0.04f, 0.06f, 0.09f);
            }
            // Command-line hooks used by automated tests: -bl-lan-join <ip> / -bl-lan-host
            var args = System.Environment.GetCommandLineArgs();
            for (int i = 0; i < args.Length; i++)
            {
                if (args[i] == "-bl-lan-join" && i + 1 < args.Length) { _ip = args[i + 1]; NetBootstrap.DirectJoin(_ip); _screen = Screen.Lan; }
                if (args[i] == "-bl-lan-host") { NetBootstrap.DirectHost(); _screen = Screen.Lan; }
                if (args[i] == "-bl-mode" && i + 1 < args.Length && System.Enum.TryParse<GameMode>(args[i + 1], out var m)) MatchConfig.Mode = m;
            }
        }

        void OnGUI()
        {
            if (UpdateChecker.UpdateAvailable) return;
            float w = UnityEngine.Screen.width, h = UnityEngine.Screen.height;
            GUI.Label(new Rect(0, h * 0.08f, w, 80), "BATTLE LIFE", UiStyle.Title);
            GUI.Label(new Rect(0, h * 0.08f + 56, w, 30), "v" + Application.version, UiStyle.Small);

            var r = UiStyle.CenterRect(520, 470);
            GUI.Box(r, GUIContent.none, UiStyle.Panel);
            float y = r.y + 24;

            // Mode select (host decides; joiners get the host's mode)
            GUI.Label(new Rect(r.x, y, r.width, 28), "MODE", UiStyle.BodyCenter); y += 34;
            GUI.enabled = !NetBootstrap.IsRunning || NetBootstrap.IsServer;
            if (GUI.Toggle(new Rect(r.x + 30, y, 225, 44), MatchConfig.Mode == GameMode.Zombies, "ZOMBIES", UiStyle.Button)) MatchConfig.Mode = GameMode.Zombies;
            if (GUI.Toggle(new Rect(r.x + 265, y, 225, 44), MatchConfig.Mode == GameMode.BattleForLife, "BATTLE FOR LIFE", UiStyle.Button)) MatchConfig.Mode = GameMode.BattleForLife;
            GUI.enabled = !_busy;
            y += 64;

            switch (_screen)
            {
                case Screen.Home:
                    if (Btn(ref y, r, "PLAY SOLO")) SceneManager.LoadScene(MatchConfig.SceneFor(MatchConfig.Mode));
                    if (Btn(ref y, r, "HOST PARTY")) HostParty();
                    if (Btn(ref y, r, "JOIN PARTY")) _screen = Screen.Join;
                    if (Btn(ref y, r, "LAN")) _screen = Screen.Lan;
                    if (Btn(ref y, r, "QUIT")) Application.Quit();
                    break;

                case Screen.Party:
                    GUI.Label(new Rect(r.x, y, r.width, 40), NetBootstrap.JoinCode != null ? "PARTY CODE  " + NetBootstrap.JoinCode : NetBootstrap.Status, UiStyle.Big); y += 50;
                    GUI.Label(new Rect(r.x, y, r.width, 28), $"players {NetBootstrap.PartyCount}/{NetBootstrap.MaxPartySize}   -   friends type this code in JOIN PARTY", UiStyle.Small); y += 40;
                    PartyButtons(ref y, r);
                    break;

                case Screen.Join:
                    GUI.Label(new Rect(r.x, y, r.width, 28), "Party code", UiStyle.BodyCenter); y += 32;
                    _code = GUI.TextField(new Rect(r.x + 110, y, 300, 40), _code, 12, UiStyle.Button).ToUpperInvariant(); y += 56;
                    if (!NetBootstrap.IsRunning && Btn(ref y, r, "JOIN")) JoinParty();
                    GUI.Label(new Rect(r.x, y, r.width, 28), NetBootstrap.Status, UiStyle.Small); y += 36;
                    if (Btn(ref y, r, "BACK")) Back();
                    break;

                case Screen.Lan:
                    GUI.Label(new Rect(r.x, y, r.width, 28), "Host IP (for joining)", UiStyle.BodyCenter); y += 32;
                    _ip = GUI.TextField(new Rect(r.x + 110, y, 300, 40), _ip, 40, UiStyle.Button); y += 56;
                    if (!NetBootstrap.IsRunning)
                    {
                        if (Btn(ref y, r, "HOST ON LAN")) NetBootstrap.DirectHost();
                        if (Btn(ref y, r, "JOIN BY IP")) NetBootstrap.DirectJoin(_ip);
                    }
                    GUI.Label(new Rect(r.x, y, r.width, 28), $"{NetBootstrap.Status}   players {NetBootstrap.PartyCount}", UiStyle.Small); y += 36;
                    PartyButtons(ref y, r);
                    break;
            }
            GUI.enabled = true;
        }

        void PartyButtons(ref float y, Rect r)
        {
            if (NetBootstrap.IsRunning && NetBootstrap.IsServer && Btn(ref y, r, "START MATCH")) NetBootstrap.StartMatch();
            else if (NetBootstrap.IsRunning && !NetBootstrap.IsServer)
            { GUI.Label(new Rect(r.x, y, r.width, 28), "waiting for the host to start...", UiStyle.BodyCenter); y += 56; }
            if (Btn(ref y, r, "LEAVE")) Back();
        }

        static bool Btn(ref float y, Rect r, string label)
        {
            bool b = GUI.Button(new Rect(r.x + 110, y, 300, 46), label, UiStyle.Button);
            y += 56;
            return b;
        }

        async void HostParty()
        {
            _busy = true; _screen = Screen.Party;
            if (!await NetBootstrap.HostParty()) _screen = Screen.Home;
            _busy = false;
        }

        async void JoinParty()
        {
            _busy = true;
            await NetBootstrap.JoinParty(_code);
            _busy = false;
        }

        void Back()
        {
            if (NetBootstrap.IsRunning || NetBootstrap.Session != null) NetBootstrap.Leave();
            _screen = Screen.Home;
        }
    }
}
