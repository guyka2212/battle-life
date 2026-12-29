using BattleLife.Core;
using BattleLife.Lobby;
using BattleLife.Network;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace BattleLife.UI
{
    /// <summary>Placeholder main menu (ud will replace it with UI Toolkit): pick a mode, play solo,
    /// host a party (Unity Sessions: Lobby + Relay, share the code) or join one, or LAN play.</summary>
    public class MainMenu : MonoBehaviour
    {
        enum Screen { Home, Party, Join, Lan, Store }
        readonly StoreScreen _store = new();
        LobbyDiorama _diorama;
        static Texture2D _leftShade;

        /// Puts the player's equipped skin on the lobby soldier (stays Recruit when offline).
        async void ShowEquippedSkin()
        {
            try
            {
                var p = await Backend.BackendService.GetProfile();
                if (p != null) NetBootstrap.SetLocalSkin(p.EquippedSkin);
            }
            catch (System.Exception) { /* offline: keep the default skin */ }
        }

        /// Darkens the left side so the menu reads over the 3D lobby, leaving the soldier clear.
        static void LobbyShade()
        {
            if (!_leftShade)
            {
                _leftShade = new Texture2D(256, 1, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.HideAndDontSave };
                for (int x = 0; x < 256; x++) { float t = x / 255f; _leftShade.SetPixel(x, 0, new Color(0.01f, 0.02f, 0.04f, Mathf.Lerp(0.9f, 0f, Mathf.SmoothStep(0.25f, 0.7f, t)))); }
                _leftShade.Apply();
            }
            GUI.DrawTexture(new Rect(0, 0, UiStyle.W, UiStyle.H), _leftShade);
            UiStyle.Scanlines(0.35f);
        }
        Screen _screen = Screen.Home;
        string _code = "", _ip = "127.0.0.1";
        bool _busy;

        static string BuildLabel;

        void Start()
        {
            useGUILayout = false;   // no GUILayout in the menu or Shop: skip IMGUI's Layout pass
            Time.timeScale = 1f;
            GameInput.UiOpen = true;
            GameInput.SetCursorLocked(false);
            // Back from a party match with the session kept (host chose BACK TO LOBBY): show the party.
            if (NetBootstrap.IsRunning)
                _screen = NetBootstrap.Session != null ? (NetBootstrap.IsServer ? Screen.Party : Screen.Join) : Screen.Lan;
            _diorama = LobbyDiorama.TryCreate("skin_char_recruit");
            if (_diorama) ShowEquippedSkin();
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
                if (args[i] == "-bl-store-preview") { Backend.BackendService.Preview = true; OpenStore(StoreScreen.Tab.Shop); }
                if (args[i] == "-bl-seed" && i + 1 < args.Length && int.TryParse(args[i + 1], out var seed)) MatchConfig.ForcedSeed = seed;
                if (args[i] == "-bl-mode" && i + 1 < args.Length && System.Enum.TryParse<GameMode>(args[i + 1], out var m)) MatchConfig.Mode = m;
            }
        }

        float _squadCheck;

        void Update()
        {
            // Keep the lobby squad in step with the party (and the leader's skin with the locker).
            if (!_diorama || (_squadCheck -= Time.unscaledDeltaTime) > 0) return;
            _squadCheck = 0.5f;
            _diorama.SetSquad(LobbyDiorama.SquadOverride ?? NetBootstrap.PartySkins());
        }

        void OnGUI()
        {
            if (UpdateChecker.UpdateAvailable || SettingsScreen.IsOpen) return;
            UiStyle.BeginScaled();
            float w = UiStyle.W, h = UiStyle.H;
            if (_screen == Screen.Store)
            {
                if (_store.Draw()) _screen = Screen.Home;
                return;
            }
            if (_diorama) LobbyShade(); else UiStyle.Background();

            // ---- Title block (top-left) ----
            float lx = Mathf.Max(48, w * 0.06f);
            var titleStyle = HudStyles.Derive(UiStyle.Title, TextAnchor.UpperLeft, Mathf.RoundToInt(Mathf.Clamp(h * 0.085f, 44, 92)));
            UiStyle.Fill(new Rect(lx, h * 0.07f + 8, 6, titleStyle.fontSize * 1.05f), UiStyle.Accent2);
            UiStyle.GlowText(new Rect(lx + 22, h * 0.07f, w, titleStyle.fontSize * 1.3f), "BATTLE LIFE", titleStyle, UiStyle.Accent, 2.5f);
            float ty = h * 0.07f + titleStyle.fontSize * 1.25f;

            // ---- Left column: mode tabs + menu ----
            float colW = Mathf.Clamp(w * 0.28f, 320, 420);
            float y = Mathf.Max(ty + 50, h * 0.3f);
            GUI.Label(new Rect(lx, y, colW, 18), "SELECT MODE", UiStyle.Tiny); y += 22;
            GUI.enabled = !NetBootstrap.IsRunning || NetBootstrap.IsServer;
            float half = (colW - 10) / 2f;
            if (GUI.Toggle(new Rect(lx, y, half, 46), MatchConfig.Mode == GameMode.Zombies, "ZOMBIES", UiStyle.Button)) MatchConfig.Mode = GameMode.Zombies;
            if (GUI.Toggle(new Rect(lx + half + 10, y, half, 46), MatchConfig.Mode == GameMode.BattleForLife, "BATTLE FOR LIFE", UiStyle.Button)) MatchConfig.Mode = GameMode.BattleForLife;
            GUI.enabled = !_busy;
            y += 84;

            if (!string.IsNullOrEmpty(NetBootstrap.Notice))
            {
                // Why we're back here (host left, connection lost): shown until dismissed.
                var nr = new Rect(lx + colW + 40, y, colW, 56);
                UiStyle.HudCard(nr);
                UiStyle.Fill(new Rect(nr.x, nr.y, 4, nr.height), UiStyle.Danger);
                GUI.Label(new Rect(nr.x + 14, nr.y + 4, nr.width - 90, nr.height - 8), NetBootstrap.Notice, UiStyle.Small);
                if (GUI.Button(new Rect(nr.xMax - 70, nr.y + 12, 58, 32), "OK", UiStyle.Button)) NetBootstrap.Notice = null;
            }

            var col = new Rect(lx, y, colW, h - y);
            switch (_screen)
            {
                case Screen.Home:
                    GUI.Label(new Rect(lx, y - 20, colW, 18), "MAIN MENU", UiStyle.Tiny);
                    if (Btn(ref y, col, "PLAY SOLO", "01")) SceneManager.LoadScene(MatchConfig.SceneFor(MatchConfig.Mode));
                    if (Btn(ref y, col, "HOST PARTY", "02")) HostParty();
                    if (Btn(ref y, col, "JOIN PARTY", "03")) _screen = Screen.Join;
                    if (Btn(ref y, col, "LAN", "04")) _screen = Screen.Lan;
                    {
                        float bw = (colW - 16) / 3f;
                        var small = HudStyles.Derive(UiStyle.Button, UiStyle.Button.alignment, Mathf.Min(UiStyle.Button.fontSize, 15));
                        if (GUI.Button(new Rect(lx, y, bw, 46), "SHOP", small)) OpenStore(StoreScreen.Tab.Shop);
                        if (GUI.Button(new Rect(lx + bw + 8, y, bw, 46), "FIGHT PASS", small)) OpenStore(StoreScreen.Tab.FightPass);
                        if (GUI.Button(new Rect(lx + 2 * (bw + 8), y, bw, 46), "LOCKER", small)) OpenStore(StoreScreen.Tab.Locker);
                        y += 56;
                    }
                    if (Btn(ref y, col, "SETTINGS", "05")) SettingsScreen.Open();
                    if (Btn(ref y, col, "QUIT", "--")) Application.Quit();
                    break;

                case Screen.Party:
                    GUI.Label(new Rect(lx, y - 20, colW, 18), "YOUR PARTY", UiStyle.Tiny);
                    UiStyle.HudCard(new Rect(lx, y, colW, 96));
                    GUI.Label(new Rect(lx + 18, y + 8, colW, 18), "PARTY CODE", UiStyle.Tiny);
                    UiStyle.GlowText(new Rect(lx + 18, y + 24, colW - 36, 44), NetBootstrap.JoinCode ?? "......", UiStyle.Big, UiStyle.Accent);
                    GUI.Label(new Rect(lx + 18, y + 66, colW - 36, 22), NetBootstrap.JoinCode != null ? "friends type this code in JOIN PARTY" : NetBootstrap.Status, UiStyle.Small);
                    y += 112;
                    PartySlots(ref y, col);
                    PartyButtons(ref y, col);
                    break;

                case Screen.Join:
                    GUI.Label(new Rect(lx, y - 20, colW, 18), "JOIN PARTY  -  ENTER CODE", UiStyle.Tiny);
                    _code = GUI.TextField(new Rect(lx, y, colW, 52), _code, 12, UiStyle.Field).ToUpperInvariant(); y += 66;
                    if (!NetBootstrap.IsRunning && Btn(ref y, col, "JOIN", ">>")) JoinParty();
                    Status(ref y, col, NetBootstrap.Status);
                    if (NetBootstrap.IsRunning) PartySlots(ref y, col);
                    if (Btn(ref y, col, "BACK", "<<")) Back();
                    break;

                case Screen.Lan:
                    GUI.Label(new Rect(lx, y - 20, colW, 18), "LAN  -  HOST IP FOR JOINING", UiStyle.Tiny);
                    _ip = GUI.TextField(new Rect(lx, y, colW, 52), _ip, 40, UiStyle.Field); y += 66;
                    if (!NetBootstrap.IsRunning)
                    {
                        if (Btn(ref y, col, "HOST ON LAN", ">>")) NetBootstrap.DirectHost();
                        if (Btn(ref y, col, "JOIN BY IP", ">>")) NetBootstrap.DirectJoin(_ip);
                    }
                    Status(ref y, col, NetBootstrap.Status);
                    if (NetBootstrap.IsRunning) PartySlots(ref y, col);
                    PartyButtons(ref y, col);
                    break;
            }
            GUI.enabled = true;

            // ---- Footer ----
            UiStyle.Fill(new Rect(0, h - 34, w, 34), new Color(0, 0, 0, 0.45f));
            UiStyle.Fill(new Rect(0, h - 34, w, 1), new Color(UiStyle.Accent.r, UiStyle.Accent.g, UiStyle.Accent.b, 0.3f));
            bool online = NetBootstrap.IsRunning;
            UiStyle.Fill(new Rect(lx, h - 21, 8, 8), online ? UiStyle.Good : new Color(1, 1, 1, 0.25f + 0.25f * UiStyle.Pulse(4)));
            GUI.Label(new Rect(lx + 16, h - 30, 400, 26), NetBootstrap.FooterState(online, NetBootstrap.IsServer, online && Unity.Netcode.NetworkManager.Singleton.IsConnectedClient), UiStyle.Tiny);
            GUI.Label(new Rect(w - 300 - lx, h - 30, 300, 26), BuildLabel ??= "BUILD v" + Application.version, HudStyles.Derive(UiStyle.Tiny, TextAnchor.MiddleRight));
            UiStyle.Brackets(new Rect(14, 14, w - 28, h - 28), new Color(UiStyle.Accent.r, UiStyle.Accent.g, UiStyle.Accent.b, 0.25f), 30, 2, 0);
        }

        void PartySlots(ref float y, Rect r)
        {
            int n = Mathf.Max(1, NetBootstrap.PartyCount);
            float sw = (r.width - 3 * 8) / 4f;
            for (int i = 0; i < NetBootstrap.MaxPartySize; i++)
            {
                var s = new Rect(r.x + i * (sw + 8), y, sw, 54);
                UiStyle.HudCard(s);
                bool filled = i < n;
                UiStyle.Fill(new Rect(s.x + 8, s.yMax - 6, s.width - 16, 2), filled ? UiStyle.Good : new Color(1, 1, 1, 0.12f));
                GUI.Label(new Rect(s.x, s.y + 6, s.width, 18), $"P{i + 1}", UiStyle.TinyCenter);
                UiStyle.Text(new Rect(s.x, s.y + 22, s.width, 22), filled ? (i == 0 ? "HOST" : "READY") : "OPEN", HudStyles.Derive(UiStyle.Small, TextAnchor.MiddleCenter), filled ? Color.white : UiStyle.Muted);
            }
            y += 70;
        }

        static readonly GUIContent _statusContent = new();
        static void Status(ref float y, Rect r, string text)
        {
            if (string.IsNullOrEmpty(text)) return;
            UiStyle.Fill(new Rect(r.x, y + 6, 3, 16), UiStyle.Accent2);
            _statusContent.text = text;
            var style = UiStyle.Body;   // wraps: a long message used to run off the column
            float h = Mathf.Max(28, style.CalcHeight(_statusContent, r.width - 12));
            GUI.Label(new Rect(r.x + 12, y, r.width - 12, h), text, style);
            y += h + 10;
        }

        void PartyButtons(ref float y, Rect r)
        {
            if (NetBootstrap.IsRunning && NetBootstrap.IsServer && Btn(ref y, r, "START MATCH", ">>")) NetBootstrap.StartMatch();
            else if (NetBootstrap.IsRunning && !NetBootstrap.IsServer)
            { GUI.Label(new Rect(r.x, y, r.width, 28), "waiting for the host to start" + new string('.', 1 + (int)(Time.unscaledTime * 2) % 3), UiStyle.Body); y += 40; }
            if (Btn(ref y, r, "LEAVE", "<<")) Back();
        }

        static bool Btn(ref float y, Rect col, string label, string index)
        {
            var r = new Rect(col.x, y, col.width, 50);
            bool hover = UiStyle.Hover(r) && GUI.enabled;
            if (hover)
            {
                UiStyle.Glow(new Rect(r.x - 30, r.y - 20, r.width + 60, r.height + 40), new Color(UiStyle.Accent.r, UiStyle.Accent.g, UiStyle.Accent.b, 0.18f));
                UiStyle.Fill(new Rect(r.xMax + 8, r.y + 10, 3, r.height - 20), UiStyle.Accent);
            }
            bool b = GUI.Button(r, label, UiStyle.ButtonLeft);
            GUI.Label(new Rect(r.xMax - 50, r.y, 40, r.height), index, HudStyles.Derive(UiStyle.Tiny, TextAnchor.MiddleRight));
            y += 60;
            return b;
        }

        void OpenStore(StoreScreen.Tab tab)
        {
            _store.Open(tab);
            _screen = Screen.Store;
        }

        async void HostParty()
        {
            _busy = true; _screen = Screen.Party;
            if (!await NetBootstrap.HostParty()) { _screen = Screen.Home; NetBootstrap.Notice = NetBootstrap.Status; }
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
