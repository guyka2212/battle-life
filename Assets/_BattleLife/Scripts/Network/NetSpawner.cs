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
            nm.OnClientConnectedCallback += id => SpawnFor(id, nm.ConnectedClientsIds.Count - 1, position, team);
        }

        static void SpawnFor(ulong clientId, int index, Func<int, Vector3> position, Func<int, int> team)
        {
            var nm = NetworkManager.Singleton;
            if (!nm || !nm.IsServer) return;
            if (nm.ConnectedClients.TryGetValue(clientId, out var cc) && cc.PlayerObject) return;
            var go = UnityEngine.Object.Instantiate(NetBootstrap.Prefab("NetPlayer"), position(index), Quaternion.identity);
            var np = go.GetComponent<NetPlayer>();
            np.Team.Value = team(index);
            np.DisplayName.Value = clientId == NetworkManager.ServerClientId ? "Host" : "Player " + clientId;
            np.NetworkObject.SpawnAsPlayerObject(clientId, true);
        }
    }
}
