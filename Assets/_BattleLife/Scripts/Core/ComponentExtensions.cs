using UnityEngine;

namespace BattleLife.Core
{
    public static class ComponentExtensions
    {
        /// Use instead of `GetComponent<T>() ?? AddComponent<T>()`: `??` skips Unity's null check.
        public static T GetOrAdd<T>(this GameObject go) where T : Component
            => go.TryGetComponent<T>(out var c) ? c : go.AddComponent<T>();
    }
}
