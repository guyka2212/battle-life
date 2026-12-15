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
        enum Screen { Home, Party, Join, Lan, Store }
        readonly StoreScreen _store = new();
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
                if (args[i] == "-bl-store-preview") { Backend.BackendService.Preview = true; OpenStore(StoreScreen.Tab.Shop); }
                if (args[i] == "-bl-mode" && i + 1 < args.Length && System.Enum.TryParse<GameMode>(args[i + 1], out var m)) MatchConfig.Mode = m;
            }
        }

        static readonly string[] ZombieInfo =
        {
            "Hold the line against endless stages of the infected.",
            "Earn cash per kill, buy and upgrade guns with [G].",
            "Press STOP in the pause menu to cash out - the deeper the stage, the bigger the payout.",
        };
        static readonly string[] BattleInfo =
        {
            "16 fighters drop in. One team walks out.",
            "Loot crates, earn points from kills, damage and zones.",
            "Press [G] to pick one of 3 upgraded guns your points can afford.",
        };

        void OnGUI()
        {
            if (UpdateChecker.UpdateAvailable) return;
            float w = UnityEngine.Screen.width, h = UnityEngine.Screen.height;
            if (_screen == Screen.Store)
            {
                if (_store.Draw()) _screen = Screen.Home;
                return;
            }
            UiStyle.Background();

            // ---- Title block (top-left) ----
            float lx = Mathf.Max(48, w * 0.06f);
            var titleStyle = new GUIStyle(UiStyle.Title) { fontSize = Mathf.RoundToInt(Mathf.Clamp(h * 0.085f, 44, 92)), alignment = TextAnchor.UpperLeft };
            UiStyle.Fill(new Rect(lx, h * 0.07f + 8, 6, titleStyle.fontSize * 1.05f), UiStyle.Accent2);
            UiStyle.GlowText(new Rect(lx + 22, h * 0.07f, w, titleStyle.fontSize * 1.3f), "BATTLE LIFE", titleStyle, UiStyle.Accent, 2.5f);
            float ty = h * 0.07f + titleStyle.fontSize * 1.25f;
            GUI.Label(new Rect(lx + 24, ty, 600, 20), "TACTICAL SURVIVAL  //  CO-OP  //  BATTLE ROYALE", UiStyle.Tiny);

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

            var col = new Rect(lx, y, colW, h - y);
            switch (_screen)
            {
                case Screen.Home:
                    GUI.Label(new Rect(lx, y - 20, colW, 18), "MAIN MENU", UiStyle.Tiny);
                    if (Btn(ref y, col, "PLAY SOLO", "01")) SceneManager.LoadScene(MatchConfig.SceneFor(MatchConfig.Mode));
                    if (Btn(ref y, col, "HOST PARTY", "02")) HostParty();
                    if (Btn(ref y, col, "JOIN PARTY", "03")) _screen = Screen.Join;
                    if (Btn(ref y, col, "LAN", "04")) _screen = Screen.Lan;
                    if (Btn(ref y, col, "SHOP", "05")) OpenStore(StoreScreen.Tab.Shop);
                    if (Btn(ref y, col, "FIGHT PASS", "06")) OpenStore(StoreScreen.Tab.FightPass);
                    if (Btn(ref y, col, "LOCKER", "07")) OpenStore(StoreScreen.Tab.Locker);
                    y += 10;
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

            // ---- Right: mode briefing card ----
            float cw = Mathf.Clamp(w * 0.32f, 340, 520);
            if (w > lx + colW + cw + 80)
            {
                var card = new Rect(w - cw - Mathf.Max(48, w * 0.05f), h * 0.3f, cw, 300);
                bool z = MatchConfig.Mode == GameMode.Zombies;
                var c = UiStyle.Frame(card, z ? "ZOMBIES" : "BATTLE FOR LIFE", z ? "PvE  1-4" : "BR  16");
                float iy = c.y;
                foreach (var line in z ? ZombieInfo : BattleInfo)
                {
                    UiStyle.Fill(new Rect(c.x, iy + 9, 6, 6), UiStyle.Accent);
                    GUI.Label(new Rect(c.x + 16, iy, c.width - 16, 50), line, UiStyle.Body);
                    iy += 52;
                }
                GUI.Label(new Rect(c.x, card.yMax - 44, c.width, 18), "SHIFT x2 TELEPORT   CTRL x2 ROLL   F5 VIEW   TAB INVENTORY", UiStyle.Tiny);
            }

            // ---- Footer ----
            UiStyle.Fill(new Rect(0, h - 34, w, 34), new Color(0, 0, 0, 0.45f));
            UiStyle.Fill(new Rect(0, h - 34, w, 1), new Color(UiStyle.Accent.r, UiStyle.Accent.g, UiStyle.Accent.b, 0.3f));
            bool online = NetBootstrap.IsRunning;
            UiStyle.Fill(new Rect(lx, h - 21, 8, 8), online ? UiStyle.Good : new Color(1, 1, 1, 0.25f + 0.25f * UiStyle.Pulse(4)));
            GUI.Label(new Rect(lx + 16, h - 30, 400, 26), online ? (NetBootstrap.IsServer ? "HOSTING" : "CONNECTED") : "READY", UiStyle.Tiny);
            GUI.Label(new Rect(w - 300 - lx, h - 30, 300, 26), "BUILD v" + Application.version, new GUIStyle(UiStyle.Tiny) { alignment = TextAnchor.MiddleRight });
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
                UiStyle.Text(new Rect(s.x, s.y + 22, s.width, 22), filled ? (i == 0 ? "HOST" : "READY") : "OPEN", new GUIStyle(UiStyle.Small) { alignment = TextAnchor.MiddleCenter }, filled ? Color.white : UiStyle.Muted);
            }
            y += 70;
        }

        static void Status(ref float y, Rect r, string text)
        {
            if (string.IsNullOrEmpty(text)) return;
            UiStyle.Fill(new Rect(r.x, y + 6, 3, 16), UiStyle.Accent2);
            GUI.Label(new Rect(r.x + 12, y, r.width - 12, 28), text, UiStyle.Small);
            y += 34;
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
            GUI.Label(new Rect(r.xMax - 50, r.y, 40, r.height), index, new GUIStyle(UiStyle.Tiny) { alignment = TextAnchor.MiddleRight });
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
