using System;
using Unity.Netcode;
using UnityEngine;

namespace BattleLife.Network
{
    /// <summary>Host-side helpers for putting players into a networked match.</summary>
    public static class NetSpawner
    {
        /// Runs `then` once every connected client has finished loading `sceneName` (immediately when hosting alone).
        public static void WhenSceneLoaded(string sceneName, Action then)
        {
            var nm = NetworkManager.Singleton;
            if (nm.ConnectedClientsIds.Count <= 1 && nm.IsHost) { then(); return; }
            void Handler(string scene, UnityEngine.SceneManagement.LoadSceneMode mode,
                System.Collections.Generic.List<ulong> done, System.Collections.Generic.List<ulong> timedOut)
            {
                if (scene != sceneName) return;
                nm.SceneManager.OnLoadEventCompleted -= Handler;
                then();
            }
            nm.SceneManager.OnLoadEventCompleted += Handler;
        }

        /// Spawns a NetPlayer (as that client's player object) for every connected client that has none yet,
        /// and for anyone who joins later.
        public static void SpawnPlayers(Func<int, Vector3> position, Func<int, int> team)
        {
            var nm = NetworkManager.Singleton;
            int index = 0;
            foreach (var id in nm.ConnectedClientsIds) SpawnFor(id, index++, position, team);
            // Late joiners: only into this match scene. The NetworkManager outlives scenes, so an old handler
            // would otherwise spawn players into the lobby (where they fell forever) or into the next match.
            StopLateJoins();
            string scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;
            _lateJoin = id =>
            {
                if (UnityEngine.SceneManagement.SceneManager.GetActiveScene().name != scene) return;
                SpawnFor(id, nm.ConnectedClientsIds.Count - 1, position, team);
            };
            nm.OnClientConnectedCallback += _lateJoin;
        }

        static Action<ulong> _lateJoin;

        public static void StopLateJoins()
        {
            if (_lateJoin != null && NetworkManager.Singleton) NetworkManager.Singleton.OnClientConnectedCallback -= _lateJoin;
            _lateJoin = null;
        }

        static void SpawnFor(ulong clientId, int index, Func<int, Vector3> position, Func<int, int> team)
        {
            var nm = NetworkManager.Singleton;
            if (!nm || !nm.IsServer) return;
            if (nm.ConnectedClients.TryGetValue(clientId, out var cc) && cc.PlayerObject) return;
            var go = UnityEngine.Object.Instantiate(NetBootstrap.Prefab("NetPlayer"), position(index), Quaternion.identity);
            var np = go.GetComponent<NetPlayer>();
            np.Init(team(index), clientId == NetworkManager.ServerClientId ? "Host" : "Player " + clientId);
            np.NetworkObject.SpawnAsPlayerObject(clientId, true);
        }
    }
}
