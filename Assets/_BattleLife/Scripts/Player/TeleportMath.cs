using System;
using UnityEngine;

namespace BattleLife.Player
{
    [Serializable]
    public class TeleportSettings
    {
        [Tooltip("Never teleport closer than this (m).")] public float minDistance = 4f;
        [Tooltip("Never teleport further than this (m).")] public float maxDistance = 10f;
        [Tooltip("Seconds between teleports.")] public float cooldown = 0.7f;
        [Tooltip("Max seconds between the two Shift presses.")] public float doubleTapWindow = 0.25f;
        [Tooltip("Sampling step when searching back from max distance (m).")] public float searchStep = 0.25f;
    }

    /// <summary>Pure teleport destination search, kept free of physics so it can be unit tested.</summary>
    public static class TeleportMath
    {
        /// Walks from <c>max</c> back to <c>min</c> along <paramref name="direction"/> and returns the first
        /// position where <paramref name="isFree"/> is true. Walls in between are ignored on purpose
        /// (players can blink through walls) but the landing spot itself must be empty.
        /// The result is always between min and max distance from the origin, or the call fails.
        public static bool TryFindDestination(Vector3 origin, Vector3 direction, TeleportSettings s,
                                              Func<Vector3, bool> isFree, out Vector3 destination)
        {
            destination = origin;
            if (direction.sqrMagnitude < 1e-6f || s.maxDistance < s.minDistance || s.minDistance < 0f) return false;
            direction.Normalize();
            float step = Mathf.Max(0.05f, s.searchStep);

            for (float d = s.maxDistance; d >= s.minDistance - 1e-4f; d -= step)
            {
                float dist = Mathf.Max(d, s.minDistance);
                var candidate = origin + direction * dist;
                if (isFree(candidate)) { destination = candidate; return true; }
                if (dist <= s.minDistance) break;
            }
            return false;
        }
    }
}
