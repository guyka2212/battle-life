using System;
using System.Collections.Generic;
using UnityEngine;

namespace BattleLife.Core
{
    /// <summary>md's environment art as game-ready prefabs (LODs, HDRP materials, colliders from
    /// EnvColliders.json), collected by the editor menu "Battle Life/Build Environment" into
    /// Resources/EnvironmentKit.asset. The arenas dress their graybox layout with it; when the asset is
    /// missing they stay graybox.</summary>
    public class EnvironmentKit : ScriptableObject
    {
        [Serializable]
        public class Piece
        {
            public string id;          // model name without the SM_Env_/SM_Fol_/SM_Prop_ prefix, e.g. "Wall_4m"
            public GameObject prefab;
        }

        public List<Piece> pieces = new();

        [Header("World-mapped skins for the graybox boxes that stay (perimeter, roofs, platform)")]
        public Material wallSkin;
        public Material roofSkin;
        public Material groundSkin;

        [Header("md's building kit: M_Bld_Kit and its three other colour sets (_B, _C, _D), picked per building")]
        public Material[] buildingLooks = new Material[0];

        /// The material a building in this look wears instead of M_Bld_Kit, or null to keep it.
        public Material Look(int look) => look > 0 && look < buildingLooks.Length ? buildingLooks[look] : null;

        Dictionary<string, GameObject> _map;

        static EnvironmentKit _loaded;
        static bool _tried;

        /// The kit, or null when it hasn't been built (graybox fallback).
        public static EnvironmentKit Load()
        {
            if (_loaded || _tried) return _loaded;
            _tried = true;
            _loaded = Resources.Load<EnvironmentKit>("EnvironmentKit");
            if (_loaded && _loaded.pieces.Count == 0) _loaded = null;
            return _loaded;
        }

        /// Forget the cached asset (editor rebuilds, tests).
        public static void ResetCache() { _loaded = null; _tried = false; }

        public GameObject Get(string id)
        {
            if (_map == null)
            {
                _map = new Dictionary<string, GameObject>();
                foreach (var p in pieces) if (p.prefab && !string.IsNullOrEmpty(p.id)) _map[p.id] = p.prefab;
            }
            return _map.TryGetValue(id, out var go) ? go : null;
        }

        public bool Has(string id) => Get(id);

        void OnValidate() => _map = null;

        /// "SM_Env_Wall_4m" -> "Wall_4m"
        public static string IdFor(string modelName)
        {
            foreach (var prefix in new[] { "SM_Env_", "SM_Fol_", "SM_Prop_" })
                if (modelName.StartsWith(prefix, StringComparison.Ordinal)) return modelName.Substring(prefix.Length);
            return modelName;
        }
    }
}
