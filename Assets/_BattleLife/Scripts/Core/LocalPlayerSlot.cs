using System;
using UnityEngine;

namespace BattleLife.Core
{
    /// <summary>The local player's object, whenever it appears. In a network match the player is spawned by the
    /// host at a moment that has nothing to do with when the HUD or the mode are made, so anything that needs the
    /// local player asks here: <see cref="WhenReady"/> runs at once if it exists, otherwise when it is set.</summary>
    public static class LocalPlayerSlot
    {
        static event Action<GameObject> Ready;

        public static GameObject Current { get; private set; }

        public static void Set(GameObject player)
        {
            Current = player;
            if (player) Ready?.Invoke(player);
        }

        /// Clears the slot (only if it still holds this player).
        public static void Clear(GameObject player)
        {
            if (Current == player) Current = null;
        }

        /// Runs <paramref name="bind"/> with the local player now, or once it is set. Returns the subscription
        /// to pass to <see cref="Cancel"/> (null when it ran at once).
        public static Action<GameObject> WhenReady(Action<GameObject> bind)
        {
            if (Current) { bind(Current); return null; }
            Action<GameObject> once = null;
            once = p => { Ready -= once; bind(p); };
            Ready += once;
            return once;
        }

        public static void Cancel(Action<GameObject> subscription)
        {
            if (subscription != null) Ready -= subscription;
        }

        /// Tests and domain reloads: forget everything.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        public static void Reset() { Current = null; Ready = null; }
    }
}
