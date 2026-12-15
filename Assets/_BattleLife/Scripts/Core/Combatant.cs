using UnityEngine;

namespace BattleLife.Core
{
    /// <summary>Anything that fights in Battle for Life (players and bots). Same team = no friendly fire.</summary>
    public class Combatant : MonoBehaviour
    {
        public int team;
        public string displayName = "Player";
        public bool isBot;
        public bool isLocalPlayer;
        public int kills;
        public float damageDealt;

        public Health Health { get; private set; }
        void Awake() => Health = GetComponent<Health>();
    }
}
