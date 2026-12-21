using System.Collections.Generic;
using UnityEngine;

namespace BattleLife.Fx
{
    /// <summary>md's VFX art (Art/VFX) wired by "Battle Life/Fx/Build Fx Art" into Resources/Fx/FxArt.
    /// Any slot left empty falls back to the code placeholder, so the game works with or without it.</summary>
    public class FxArt : ScriptableObject
    {
        [System.Serializable]
        public class Named { public string name; public Texture2D texture; }

        /// Textures by effect name. A name may appear several times: those are variations
        /// (hole_concrete x2, blood_splat x4) and <see cref="Pick"/> chooses one at random.
        public List<Named> textures = new();

        /// Muzzle flash atlases, 2x2 = four variations each, by class: flash_front_rifle, flash_side_energy...
        public List<Named> flashAtlases = new();

        /// 8x8 flipbooks played over a particle's life (md: Sparks, DustPuff, BloodSpray).
        public Texture2D sparksSheet, dustSheet, bloodSheet;
        public int sheetTiles = 8;

        public Mesh casingSmall, casingRifle, casingShell, casingBig;
        public Texture2D casingBaseColor;
        /// md's muzzle flash mesh (submesh 0 front star, 1 side cones), copied with white vertex colours.
        public Mesh muzzleFlash;
        public Mesh teleportRing;
        public Texture2D teleportRingTex;
        public Mesh lootBeam;
        public Texture2D lootBeamTex;

        public Texture2D Find(string name)
        {
            foreach (var n in textures) if (n.name == name && n.texture) return n.texture;
            return null;
        }

        readonly Dictionary<string, List<Texture2D>> _variants = new();

        public List<Texture2D> Variants(string name)
        {
            if (_variants.TryGetValue(name, out var l)) return l;
            l = new List<Texture2D>();
            foreach (var n in textures) if (n.name == name && n.texture) l.Add(n.texture);
            return _variants[name] = l;
        }

        public Texture2D Pick(string name)
        {
            var l = Variants(name);
            return l.Count == 0 ? null : l[Random.Range(0, l.Count)];
        }

        public Texture2D FlashAtlas(string side, string group)
        {
            string key = $"flash_{side}_{group}";
            foreach (var n in flashAtlases) if (n.name == key && n.texture) return n.texture;
            return null;
        }

        /// md's flash art groups: pistol, rifle (SMG + AR), shotgun, heavy (sniper + LMG), energy.
        public static string FlashGroup(string weaponClass) => weaponClass switch
        {
            "pistol" => "pistol",
            "shotgun" => "shotgun",
            "sniper" or "lmg" => "heavy",
            "energy" => "energy",
            _ => "rifle",
        };

        public static readonly string[] FlashGroups = { "pistol", "rifle", "shotgun", "heavy", "energy" };
    }
}
