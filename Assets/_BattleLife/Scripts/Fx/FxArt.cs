using System.Collections.Generic;
using UnityEngine;

namespace BattleLife.Fx
{
    /// <summary>md's VFX art (Art/VFX) by effect name; any slot left empty falls back to the code placeholder.</summary>
    public class FxArt : ScriptableObject
    {
        [System.Serializable]
        public class Named { public string name; public Texture2D texture; }
        public List<Named> textures = new();
        /// Flipbook atlas (sparks/smoke/dust) and its grid.
        public Texture2D flipbook;
        public int flipbookColumns = 4, flipbookRows = 4;
        public Mesh casingSmall, casingRifle, casingShell;
        public Mesh teleportRing;

        public Texture2D Find(string name)
        {
            foreach (var n in textures) if (n.name == name && n.texture) return n.texture;
            return null;
        }
    }
}
