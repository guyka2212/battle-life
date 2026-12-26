using UnityEngine;

namespace BattleLife.Core
{
    /// <summary>A hitbox with its own damage multiplier (boss boils x2, worms x1.5, mask x0.5, hands and feet x0.6).
    /// A shot through several counts once, with the highest multiplier within 0.6 m behind the first box it touches.</summary>
    public class HitZone : MonoBehaviour
    {
        public float multiplier = 1f;
        /// Boils: a hit here is sent as a critical hit (head flag), which the host's boss counts toward its Stagger.
        public bool weakSpot;
    }
}
