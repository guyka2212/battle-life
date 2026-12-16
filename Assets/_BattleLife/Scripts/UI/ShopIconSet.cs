using System;
using System.Collections.Generic;
using UnityEngine;

namespace BattleLife.UI
{
    /// <summary>md's shop icons (Art/Icons/&lt;itemId&gt;.png, icons.json) by item id, for the Shop, Locker and Fight Pass.
    /// Built by "Battle Life/Build Lobby Assets" into Resources/ShopIconSet (the textures stay in Art/Icons).</summary>
    public class ShopIconSet : ScriptableObject
    {
        [Serializable]
        public class Entry
        {
            public string itemId;
            public Texture2D texture;
        }

        public List<Entry> icons = new();

        static ShopIconSet _loaded;
        public static ShopIconSet Load() => _loaded ? _loaded : _loaded = Resources.Load<ShopIconSet>("ShopIconSet");

        public Texture2D Get(string itemId) => icons.Find(e => e.itemId == itemId)?.texture;

        /// The icon for an item: md's set first, then the older Resources/ShopIcons pictures.
        public static Texture2D For(string itemId)
        {
            var set = Load();
            var t = set ? set.Get(itemId) : null;
            return t ? t : Resources.Load<Texture2D>("ShopIcons/" + itemId);
        }
    }
}
