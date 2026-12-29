using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using BattleLife.Backend;
using Unity.Netcode;
using Unity.Netcode.Transports.UTP;
using Unity.Services.Multiplayer;
using UnityEngine;

namespace BattleLife.Network
{
    /// <summary>Creates the NetworkManager at runtime and wraps Unity Sessions (Lobby + Relay).
    /// Solo = host on your own machine; party = Relay session with a join code your friends type in.</summary>
    public static class NetBootstrap
    {
        public const int MaxPartySize = 4;
        public static ISession Session { get; private set; }
        public static string Status { get; private set; } = "";
        public static string JoinCode => Session?.Code;

        public static NetworkManager Manager => NetworkManager.Singleton ? NetworkManager.Singleton : Create();
        public static bool IsRunning => NetworkManager.Singleton && NetworkManager.Singleton.IsListening;
        public static bool IsServer => !NetworkManager.Singleton || !NetworkManager.Singleton.IsListening || NetworkManager.Singleton.IsServer;

        /// Only an offline match may stop time: in a networked match the others keep playing (gp-7).
        public static bool CanPauseTime => !IsRunning;

        /// Host of a networked party (LAN or Relay): may take everyone back to the lobby or into another match.
        public static bool IsPartyHost => IsRunning && NetworkManager.Singleton.IsServer;

        /// A message for the menu after an unexpected end (host left, connection dropped). Shown once.
        public static string Notice { get; set; }
        static bool _expectStop;

        static NetworkManager Create()
        {
            var go = new GameObject("NetworkManager");
            UnityEngine.Object.DontDestroyOnLoad(go);
            var transport = go.AddComponent<UnityTransport>();
            UnityTransport.s_DriverConstructor = new LanDriverConstructor();   // qa #2: LAN host stays joinable after a client crash
            var nm = go.AddComponent<NetworkManager>();
            nm.NetworkConfig = new NetworkConfig
            {
                NetworkTransport = transport,
                EnableSceneManagement = true,
                ConnectionApproval = false,
                TickRate = 30,
            };
            nm.OnClientStopped += OnClientStopped;
            nm.OnClientStarted += () => nm.CustomMessagingManager.RegisterNamedMessageHandler(MatchMessage, OnMatchMessage);
            nm.OnClientConnectedCallback += OnClientConnected;
            nm.OnClientDisconnectCallback += OnClientDisconnected;
            foreach (var prefab in Resources.LoadAll<GameObject>("Net"))
                nm.AddNetworkPrefab(prefab);
            return nm;
        }

        public static GameObject Prefab(string name) => Resources.Load<GameObject>("Net/" + name);

        // ---------------- Solo ----------------
        public static bool StartSolo()
        {
            var nm = Manager;
            if (nm.IsListening) return true;
            var t = nm.GetComponent<UnityTransport>();
            t.SetConnectionData("127.0.0.1", (ushort)UnityEngine.Random.Range(20000, 40000), "127.0.0.1");
            Status = "solo";
            return nm.StartHost();
        }

        // ---------------- Party (Unity Sessions: Lobby + Relay) ----------------
        public static async Task<bool> HostParty()
        {
            try
            {
                Status = "creating party...";
                await BackendService.InitAsync();
                Manager.GetType(); // make sure NetworkManager exists before the session starts it
                var options = new SessionOptions
                {
                    MaxPlayers = MaxPartySize,
                    IsPrivate = true,
                    SessionProperties = new Dictionary<string, SessionProperty>
                    {
                        ["mode"] = new SessionProperty(MatchConfig.Mode.ToString()),
                    },
                    PlayerProperties = SkinProperty(),
                }.WithRelayNetwork();
                Session = await MultiplayerService.Instance.CreateSessionAsync(options);
                Status = "party code: " + Session.Code;
                return true;
            }
            catch (Exception e)
            {
                Status = PartyErrors.Friendly(e, joining: false);
                Debug.LogWarning("[Net] " + e);
                return false;
            }
        }

        public static async Task<bool> JoinParty(string code)
        {
            code = (code ?? "").Trim().ToUpperInvariant();
            if (PartyErrors.BadCode(code) is { } bad) { Status = bad; return false; }
            try
            {
                Status = "joining " + code + "...";
                _expectStop = false;
                await BackendService.InitAsync();
                Manager.GetType();
                Session = await MultiplayerService.Instance.JoinSessionByCodeAsync(code,
                    new JoinSessionOptions { PlayerProperties = SkinProperty() });
                if (Session.Properties.TryGetValue("mode", out var m) && Enum.TryParse<GameMode>(m.Value, out var mode))
                    MatchConfig.Mode = mode;
                Status = "in party " + Session.Code + " - waiting for host";
                return true;
            }
            catch (Exception e)
            {
                Status = PartyErrors.Friendly(e, joining: true);
                Debug.LogWarning("[Net] " + e);
                return false;
            }
        }

        // ---------------- Direct IP (LAN / testing without Unity services) ----------------
        public static bool DirectHost(ushort port = 7777)
        {
            var nm = Manager;
            nm.GetComponent<UnityTransport>().SetConnectionData("0.0.0.0", port, "0.0.0.0");
            Status = "hosting on port " + port;
            return nm.StartHost();
        }

        public static bool DirectJoin(string ip, ushort port = 7777)
        {
            var nm = Manager;
            nm.GetComponent<UnityTransport>().SetConnectionData(ip, port);
            _expectStop = false;
            Status = "connecting to " + ip + "...";
            _joinIp = ip;
            return nm.StartClient();
        }

        /// Host only: take everyone into the match scene (also "play again" after a party match).
        public static void StartMatch()
        {
            var nm = Manager;
            if (!nm.IsListening) StartSolo();
            if (!nm.IsServer) return;
            NetSpawner.StopLateJoins();
            MatchConfig.Seed = MatchConfig.NewSeed();
            foreach (var id in nm.ConnectedClientsIds) if (id != nm.LocalClientId) SendMatch(id);   // before the scene load (same ordered channel)
            nm.SceneManager.LoadScene(MatchConfig.SceneFor(MatchConfig.Mode), UnityEngine.SceneManagement.LoadSceneMode.Single);
        }

        // ---------------- Match settings, host -> clients ----------------
        const string MatchMessage = "bl.match";

        /// The seed, mode and squad size, so every client builds the same map (gp-11) with the same teams.
        static void SendMatch(ulong clientId)
        {
            var nm = NetworkManager.Singleton;
            if (!nm || !nm.IsServer) return;
            using var w = new FastBufferWriter(16, Unity.Collections.Allocator.Temp);
            w.WriteValueSafe(MatchConfig.Seed);
            w.WriteValueSafe((int)MatchConfig.Mode);
            w.WriteValueSafe(nm.ConnectedClientsIds.Count);
            nm.CustomMessagingManager.SendNamedMessage(MatchMessage, clientId, w, NetworkDelivery.ReliableSequenced);
        }

        static string _joinIp;

        /// Host: everyone hears the new party size (the lobby shows every player on each client, qa #12).
        /// Client: its own connection is up, so the lobby stops saying "connecting".
        static void OnClientConnected(ulong id)
        {
            var nm = NetworkManager.Singleton;
            if (!nm) return;
            if (nm.IsServer) { foreach (var c in nm.ConnectedClientsIds) if (c != nm.LocalClientId) SendMatch(c); }
            else if (id == nm.LocalClientId && Session == null) Status = JoinedStatus(_joinIp);
        }

        static void OnClientDisconnected(ulong id)
        {
            var nm = NetworkManager.Singleton;
            if (!nm || !nm.IsServer || !nm.IsListening) return;
            foreach (var c in nm.ConnectedClientsIds) if (c != nm.LocalClientId && c != id) SendMatch(c);
        }

        public static string JoinedStatus(string ip) => "in LAN party at " + (string.IsNullOrEmpty(ip) ? "the host" : ip) + " - waiting for the host";

        /// The menu footer: CONNECTED only once the connection is really up.
        public static string FooterState(bool listening, bool server, bool connectedClient) =>
            !listening ? "READY" : server ? "HOSTING" : connectedClient ? "CONNECTED" : "CONNECTING...";

        /// Players in the party as this peer knows it: the host counts, a Relay client asks the session, a LAN
        /// client uses what the host last sent (at least itself and the host).
        public static int PartyCountFor(bool server, int serverCount, int? sessionCount, bool connectedClient, int hostReported) =>
            server ? serverCount : sessionCount ?? (connectedClient ? Math.Max(2, hostReported) : 1);

        static void OnMatchMessage(ulong sender, FastBufferReader r)
        {
            var nm = NetworkManager.Singleton;
            if (!nm || nm.IsServer) return;
            r.ReadValueSafe(out int seed); r.ReadValueSafe(out int mode); r.ReadValueSafe(out int humans);
            MatchConfig.Seed = seed;
            MatchConfig.Mode = (GameMode)mode;
            PartyHumans = humans;
            if (Session == null && nm.IsConnectedClient && (Status ?? "").StartsWith("connecting")) Status = JoinedStatus(_joinIp);
        }

        /// Humans in the party, as the host last reported (clients).
        public static int PartyHumans { get; private set; } = 2;

        /// Host only: take the whole party back to the lobby, keeping the session (gp-12).
        public static void ReturnPartyToLobby()
        {
            var nm = NetworkManager.Singleton;
            if (!nm || !nm.IsListening || !nm.IsServer) return;
            NetSpawner.StopLateJoins();
            nm.SceneManager.LoadScene(Core.GameInput.MenuScene, UnityEngine.SceneManagement.LoadSceneMode.Single);
        }

        /// Battle for Life: the party is one squad, so its size is the team size (team colours, no friendly fire).
        public static int PartyTeamSize()
        {
            var nm = NetworkManager.Singleton;
            if (!nm || !nm.IsListening) return 1;
            int n = nm.IsServer ? nm.ConnectedClientsIds.Count : Math.Max(2, PartyHumans);   // a client is never alone
            return Mathf.Clamp(n, 1, MaxPartySize);
        }

        public static async void Leave()
        {
            var nm = NetworkManager.Singleton;
            if (nm && nm.IsListening && !nm.IsServer) _expectStop = true;   // our own stop: no "host left" notice
            NetSpawner.StopLateJoins();
            try { if (Session != null) await Session.LeaveAsync(); } catch { /* already gone */ }
            Session = null;
            if (NetworkManager.Singleton && NetworkManager.Singleton.IsListening) NetworkManager.Singleton.Shutdown();
            Status = "";
            MatchConfig.TeamSize = 1;
            UnityEngine.SceneManagement.SceneManager.LoadScene(Core.GameInput.MenuScene);
        }

        /// A client stopped without asking to: the host left or the connection dropped. Back to a working menu
        /// with a message (gp-6). The host's own stop and our own Leave() don't come here.
        static void OnClientStopped(bool wasHost)
        {
            if (wasHost) return;
            if (_expectStop) { _expectStop = false; return; }
            var nm = NetworkManager.Singleton;
            string reason = nm ? nm.DisconnectReason : null;
            Notice = DisconnectNotice(reason);
            Debug.Log("[Net] disconnected from the host: " + (string.IsNullOrEmpty(reason) ? "(no reason)" : reason));
            Leave();
        }

        /// NGO's own reasons ("[Disconnect Event][Client-1]...Transport was shutdown.") are diagnostics, not text for
        /// players: a hard host crash shows the plain lost-connection line (the raw reason still goes to the log).
        public static string DisconnectNotice(string reason) =>
            string.IsNullOrEmpty(reason) || reason.TrimStart().StartsWith("[Disconnect Event]", System.StringComparison.OrdinalIgnoreCase)
                ? "THE HOST LEFT OR THE CONNECTION WAS LOST" : "DISCONNECTED: " + reason.ToUpperInvariant();

        /// The local player's equipped character skin, shared with the party so the lobby shows everyone's look.
        public static string LocalSkin { get; private set; } = "skin_char_recruit";
        const string SkinKey = "skin";

        static Dictionary<string, PlayerProperty> SkinProperty() =>
            new() { [SkinKey] = new PlayerProperty(LocalSkin, VisibilityPropertyOptions.Member) };

        public static async void SetLocalSkin(string skin)
        {
            if (string.IsNullOrEmpty(skin) || skin == LocalSkin) return;
            LocalSkin = skin;
            try
            {
                if (Session?.CurrentPlayer == null) return;
                Session.CurrentPlayer.SetProperty(SkinKey, new PlayerProperty(skin, VisibilityPropertyOptions.Member));
                await Session.SaveCurrentPlayerDataAsync();
            }
            catch (Exception e) { Debug.LogWarning("[Net] could not share skin: " + e.Message); }
        }

        /// Skins of everyone in the party, local player first. Without a session (solo / LAN) the
        /// other players' skins aren't known, so they show the default.
        public static List<string> PartySkins()
        {
            var list = new List<string> { LocalSkin };
            if (Session?.Players != null)
            {
                foreach (var p in Session.Players)
                {
                    if (p.Id == Session.CurrentPlayer?.Id) continue;
                    list.Add(p.Properties != null && p.Properties.TryGetValue(SkinKey, out var v) && !string.IsNullOrEmpty(v.Value) ? v.Value : "skin_char_recruit");
                }
                return list;
            }
            for (int i = 1; i < PartyCount; i++) list.Add("skin_char_recruit");
            return list;
        }

        public static int PartyCount
        {
            get
            {
                var nm = NetworkManager.Singleton;
                bool server = nm && nm.IsServer;
                return PartyCountFor(server, server ? nm.ConnectedClientsIds.Count : 0, Session?.PlayerCount,
                                     nm && nm.IsListening && nm.IsConnectedClient, PartyHumans);
            }
        }
    }
}
