using UnityEngine;

namespace BattleLife.Weapons
{
    /// <summary>md's weapon models for the first-person view, filled by "Battle Life/Build Lobby Assets".
    /// Loaded from Resources/WeaponViews.</summary>
    [CreateAssetMenu(menuName = "Battle Life/Weapon Views")]
    public class WeaponViews : ScriptableObject
    {
        public GameObject pistol, smg, shotgun, rifle;
        /// Height (model space) of the first clear line over each gun: the solid optic blocks below it.
        /// Measured by the builder; the holo sight window is mounted just above this.
        public float pistolClear = 0.055f, smgClear = 0.135f, shotgunClear = 0.125f, rifleClear = 0.155f;

        static WeaponViews _loaded;
        public static WeaponViews Load() => _loaded ? _loaded : _loaded = Resources.Load<WeaponViews>("WeaponViews");

        /// Which model a catalog weapon uses (there are four models so far; the rest share the rifle).
        public GameObject ModelFor(string weaponId)
        {
            if (weaponId == null) return rifle;
            if (weaponId.Contains("pistol")) return pistol ? pistol : rifle;
            if (weaponId.Contains("smg")) return smg ? smg : rifle;
            if (weaponId.Contains("shotgun")) return shotgun ? shotgun : rifle;
            return rifle;
        }

        public float ClearFor(GameObject model) =>
            model == pistol ? pistolClear : model == smg ? smgClear : model == shotgun ? shotgunClear : rifleClear;

        /// Field of view while aiming down sights (hip fire is 78).
        public static float AdsFov(string weaponId)
        {
            if (weaponId == null) return 55f;
            if (weaponId.Contains("sniper")) return 22f;
            if (weaponId.Contains("pistol")) return 62f;
            if (weaponId.Contains("shotgun")) return 64f;
            if (weaponId.Contains("smg")) return 58f;
            return 52f;
        }
    }
}
