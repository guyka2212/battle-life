using System;
using System.Collections;
using UnityEngine;

namespace BattleLife.Core
{
    /// <summary>Runs an action on the next frame (after every Awake and Start of this frame).</summary>
    public class NextFrame : MonoBehaviour
    {
        public static void Run(Action action)
        {
            var go = new GameObject("NextFrame");
            go.AddComponent<NextFrame>().StartCoroutine(Do(go, action));
        }

        static IEnumerator Do(GameObject go, Action action)
        {
            yield return null;
            try { action(); }
            finally { Destroy(go); }
        }
    }
}
