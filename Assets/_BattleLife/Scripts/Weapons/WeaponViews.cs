using System;
using System.Collections.Generic;
using UnityEngine;

namespace BattleLife.Weapons
{
    /// <summary>md's weapon models and first-person arms, filled by "Battle Life/Build Lobby Assets".
    /// Loaded from Resources/WeaponViews.</summary>
    [CreateAssetMenu(menuName = "Battle Life/Weapon Views")]
    public class WeaponViews : ScriptableObject
    {
        public GameObject pistol, smg, shotgun, rifle, sniper, lmg, energy;
        /// md's lighter rifles (SM_Wpn_AssaultRifle_LOD1 / _LOD2): same objects, materials and sockets, fewer triangles.
        public GameObject[] rifleLods = Array.Empty<GameObject>();
        /// md's lighter pistols (SM_Wpn_Pistol_LOD1 / _LOD2), for both guns of the pair.
        public GameObject[] pistolLods = Array.Empty<GameObject>();
        /// md's lighter shotguns (SM_Wpn_Shotgun_LOD1 / _LOD2), pump included.
        public GameObject[] shotgunLods = Array.Empty<GameObject>();
        /// md's lighter snipers (SM_Wpn_Sniper_LOD1 / _LOD2), bolt included.
        public GameObject[] sniperLods = Array.Empty<GameObject>();
        /// md's lighter LMGs, energy rifles and SMGs (SM_Wpn_<X>_LOD1 / _LOD2), moving parts included.
        public GameObject[] lmgLods = Array.Empty<GameObject>(), energyLods = Array.Empty<GameObject>(), smgLods = Array.Empty<GameObject>();
        /// md's SK_FP_Arms_Anims.json (per-clip extras such as the shotgun's pump travel). Read at run time, so md can
        /// replace the file (longer clip, more frames) without a code change.
        public TextAsset armsAnimsJson;
        [NonSerialized] Dictionary<string, ViewModelMath.PumpCurve> _pumps;
        [NonSerialized] TextAsset _pumpsFrom;

        [NonSerialized] Dictionary<string, ViewModelMath.PumpCurve> _covers;
        [NonSerialized] TextAsset _coversFrom;

        /// md's LMG feed-cover opening (reloads.<clip>.cover_deg, degrees per frame) for a reload clip, or null.
        public ViewModelMath.PumpCurve CoverFor(string reloadClip)
        {
            if (!armsAnimsJson || string.IsNullOrEmpty(reloadClip)) return null;
            if (_covers == null || _coversFrom != armsAnimsJson) { _covers = new Dictionary<string, ViewModelMath.PumpCurve>(); _coversFrom = armsAnimsJson; }
            if (!_covers.TryGetValue(reloadClip, out var c)) _covers[reloadClip] = c = ViewModelMath.ParseSeries(armsAnimsJson.text, reloadClip, "cover_deg");
            return c;
        }

        /// The pump travel curve md gave a first-person clip, or null.
        public ViewModelMath.PumpCurve PumpFor(string clip)
        {
            if (!armsAnimsJson || string.IsNullOrEmpty(clip)) return null;
            if (_pumps == null || _pumpsFrom != armsAnimsJson) { _pumps = new Dictionary<string, ViewModelMath.PumpCurve>(); _pumpsFrom = armsAnimsJson; }
            if (!_pumps.TryGetValue(clip, out var c)) _pumps[clip] = c = ViewModelMath.ParsePump(armsAnimsJson.text, clip);
            return c;
        }

        /// Lower LODs for a gun model (other players' and bots' guns), empty when md made none.
        public GameObject[] LodsFor(GameObject model)
        {
            if (!model) return Array.Empty<GameObject>();
            if (model == rifle && rifleLods != null) return rifleLods;
            if (model == pistol && pistolLods != null) return pistolLods;
            if (model == shotgun && shotgunLods != null) return shotgunLods;
            if (model == sniper && sniperLods != null) return sniperLods;
            if (model == lmg && lmgLods != null) return lmgLods;
            if (model == energy && energyLods != null) return energyLods;
            if (model == smg && smgLods != null) return smgLods;
            return Array.Empty<GameObject>();
        }
        /// Height (model space) of the first clear line over each gun: the solid optic blocks below it.
        /// Measured by the builder; only used for guns without an open sight (the holo frame sits above it).
        public float pistolClear = 0.055f, smgClear = 0.135f, shotgunClear = 0.125f, rifleClear = 0.155f;

        // ---- first-person arms (SK_FP_Arms) ----

        /// One weapon class of md's arm clips (A_FP_<set>_Idle/Walk/Fire/Reload) with the reload's magazine frames.
        [Serializable]
        public class ArmsSet
        {
            public string set;                 // Rifle, SMG, Shotgun, Pistol
            public AnimationClip idle, walk, fire, reload;
            /// md's left-gun shot for the dual pistols (A_FP_Pistol_Fire_L); `fire` is then the right-gun one.
            public AnimationClip fireL;
            /// md's right-gun shot of the pair (A_FP_Pistol_Fire_R); `fire` stays the single-gun shot.
            public AnimationClip fireR;
            /// md's draw (A_FP_<set>_Equip), aimed hold (A_FP_<set>_ADS, looped) and aimed shots (A_FP_<set>_ADSFire[_R|_L]).
            public AnimationClip equip, ads, adsFire, adsFireL;
            public int detach = 13, attach = 46, frames = 60;   // reload: mag leaves the gun / goes back in (FPArms.json frames; only the ratio is used)

            /// The same set with another reload clip and its magazine frames (a weapon with its own reload).
            public ArmsSet WithReload(AnimationClip clip, int detachFrame, int attachFrame, int totalFrames)
            {
                var c = (ArmsSet)MemberwiseClone();
                c.reload = clip; c.detach = detachFrame; c.attach = attachFrame; c.frames = totalFrames;
                return c;
            }
        }

        /// A weapon whose first-person reload is its own clip, not its set's (md's reload_clip_per_weapon: the LMG and the
        /// energy rifle hold like the rifle but reload their box / cell). Frames from md's reloads.<clip>.
        [Serializable]
        public class WeaponReload
        {
            /// md's key in reload_clip_per_weapon: a catalog weapon id (wpn_lmg_bulwark), or a class key (ReloadKey).
            public string weaponClass;
            public AnimationClip clip;
            public int detach, attach, frames;
        }

        public List<WeaponReload> weaponReloads = new();
        [NonSerialized] Dictionary<string, (ArmsSet src, ArmsSet set)> _withReload;

        [Serializable]
        public class ArmsSkin
        {
            public string itemId;              // skin_char_<id>, same ids as the soldier skins
            public Material material;
        }

        public GameObject arms;
        public ArmsSet[] armsSets = Array.Empty<ArmsSet>();
        public List<ArmsSkin> armsSkins = new();
        /// md's team masks (R armour plates, G accent lights), linear.
        public Texture2D armsTeamMask, soldierTeamMask;

        static WeaponViews _loaded;
        public static WeaponViews Load() => _loaded ? _loaded : _loaded = Resources.Load<WeaponViews>("WeaponViews");

        /// Which model a catalog weapon uses (falls back to the rifle when md's model is missing).
        public GameObject ModelFor(string weaponId)
        {
            GameObject Or(GameObject g) => g ? g : rifle;
            return ModelKey(weaponId) switch
            {
                "Pistol" => Or(pistol), "SMG" => Or(smg), "Shotgun" => Or(shotgun),
                "Sniper" => Or(sniper), "LMG" => Or(lmg), "EnergyRifle" => Or(energy),
                _ => rifle,
            };
        }

        /// md's mesh name suffix for a catalog weapon: SM_Wpn_&lt;key&gt;.
        public static string ModelKey(string weaponId)
        {
            if (weaponId == null) return "AssaultRifle";
            if (weaponId.Contains("pistol")) return "Pistol";
            if (weaponId.Contains("smg")) return "SMG";
            if (weaponId.Contains("shotgun")) return "Shotgun";
            if (weaponId.Contains("sniper")) return "Sniper";
            if (weaponId.Contains("lmg")) return "LMG";
            if (weaponId.Contains("energy")) return "EnergyRifle";
            return "AssaultRifle";
        }

        /// First-person clip set for a weapon: sniper, LMG and energy rifle hold like the rifle.
        public static string ArmsSetName(string weaponId) => ModelKey(weaponId) switch
        {
            "Pistol" => "Pistol", "SMG" => "SMG", "Shotgun" => "Shotgun", _ => "Rifle",
        };

        /// Third-person soldier clip set (A_Soldier_&lt;set&gt;Idle/Walk/Fire): the shotgun uses the SMG hold.
        public static string BodySetName(string weaponId) => ModelKey(weaponId) switch
        {
            "Pistol" => "Pistol", "SMG" => "Smg", _ => "Rifle",   // shotgun on the rifle set (mt, 2026-12-25)
        };

        /// Guns whose Socket_Grip_L rotation is authored for the left hand although the model isn't remade yet:
        /// the shotgun's pump grip (mt) - without it the thumb comes out through the pump.
        public static bool GripRotationAuthored(string weaponId) => ModelKey(weaponId) == "Shotgun";

        /// The arms clip set for a weapon: its class's set (ArmsSetName), with the weapon's own reload clip when md gave one.
        public ArmsSet ArmsFor(string weaponId)
        {
            string n = ArmsSetName(weaponId);
            var s = Array.Find(armsSets, x => x.set == n && x.idle) ?? Array.Find(armsSets, x => x.set == "Rifle" && x.idle);
            string k = ReloadKey(weaponId);
            var r = s != null && weaponReloads != null
                ? weaponReloads.Find(x => x.clip && x.weaponClass == weaponId) ?? weaponReloads.Find(x => x.clip && x.weaponClass == k) : null;
            if (r == null || (r.clip == s.reload && r.detach == s.detach && r.attach == s.attach && r.frames == s.frames)) return s;
            _withReload ??= new Dictionary<string, (ArmsSet, ArmsSet)>();
            if (!_withReload.TryGetValue(r.weaponClass, out var c) || c.src != s || c.set.reload != r.clip)
                _withReload[r.weaponClass] = c = (s, s.WithReload(r.clip, r.detach, r.attach, r.frames));
            return c.set;
        }

        /// md's weapon class key in SK_FP_Arms_Anims.json (reload_clip_per_weapon) for a catalog weapon.
        public static string ReloadKey(string weaponId) => ModelKey(weaponId) switch
        {
            "Pistol" => "pistol", "SMG" => "smg", "Shotgun" => "shotgun", "Sniper" => "sniper",
            "LMG" => "lmg", "EnergyRifle" => "energy", _ => "ar",
        };

        public Material ArmsMaterial(string skinItemId) =>
            (armsSkins.Find(s => s.itemId == skinItemId) ?? armsSkins.Find(s => s.itemId == "skin_char_recruit")
             ?? (armsSkins.Count > 0 ? armsSkins[0] : null))?.material;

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
