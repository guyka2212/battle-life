using System;
using System.Collections.Generic;
using UnityEngine;

namespace BattleLife.Weapons
{
    /// <summary>md's weapon skins (WeaponSkins.json) as material values per slot, plus which shop item is which
    /// skin on which mesh. Filled by "Battle Life/Build Lobby Assets" into Resources/WeaponSkinSet.
    /// <see cref="Apply"/> repaints any SM_Wpn_* instance (view model or third-person gun).</summary>
    public class WeaponSkinSet : ScriptableObject
    {
        [Serializable]
        public class Slot
        {
            public string slot;                // M_Wpn_Body, M_Wpn_Metal, M_Wpn_Grip, M_Wpn_Accent, M_Wpn_Glow
            public Color baseColor = Color.white;
            public float metallic, smoothness = 0.5f;
            public Color emission = Color.black;
            public float emissionIntensity;
            public Texture2D baseMap, emissionMap;
            public float tiling = 1f;
            /// Which UV set the pattern maps use. Auto: md's remade guns carry a second set (UVTile, the
            /// 8-per-metre box projection) and pattern skins tile on it; guns without one use UV0 as before.
            public UvSource uv;
        }

        public enum UvSource { Auto, UV0, UVTile }

        /// True when this slot's maps go on the second UV set (UVTile). HDRP Lit moves the base, mask and normal
        /// maps together, so Auto keeps UV0 when the gun's own material has UV0 normal/mask maps (baked atlas).
        public static bool UseTile(UvSource uv, bool hasPatternMap, bool meshHasTile, bool srcHasUv0Maps = false) => uv switch
        {
            UvSource.UV0 => false,
            UvSource.UVTile => meshHasTile,
            _ => hasPatternMap && meshHasTile && !srcHasUv0Maps,
        };

        static bool HasUv0Maps(Material m) =>
            (m.HasProperty("_NormalMap") && m.GetTexture("_NormalMap")) || (m.HasProperty("_MaskMap") && m.GetTexture("_MaskMap"));

        static bool MeshHasTile(Renderer r)
        {
            Mesh m = r is SkinnedMeshRenderer sk ? sk.sharedMesh : r.TryGetComponent<MeshFilter>(out var f) ? f.sharedMesh : null;
            return m && m.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord1);
        }

        [Serializable]
        public class Skin
        {
            public string name;
            public List<Slot> slots = new();
        }

        [Serializable]
        public class Item
        {
            public string itemId, mesh, skin;  // e.g. wskin_ar_tiger, SM_Wpn_AssaultRifle, TigerStripe
        }

        public List<Skin> skins = new();
        public List<Item> items = new();

        static WeaponSkinSet _loaded;
        public static WeaponSkinSet Load() => _loaded ? _loaded : _loaded = Resources.Load<WeaponSkinSet>("WeaponSkinSet");

        public Item ItemFor(string itemId) => items.Find(i => i.itemId == itemId);

        /// The skin a catalog weapon shows: the equipped weapon skin for its mesh, else the weapon's own base skin.
        public string SkinFor(string weaponId, string equippedSkinItem)
        {
            string mesh = "SM_Wpn_" + WeaponViews.ModelKey(weaponId);
            var eq = equippedSkinItem != null ? ItemFor(equippedSkinItem) : null;
            if (eq != null && eq.mesh == mesh) return eq.skin;
            return ItemFor(weaponId)?.skin;
        }

        readonly Dictionary<(Material, string, bool), Material> _cache = new();

        /// Repaints every M_Wpn_* slot of `gun` with the skin (no-op for an unknown skin).
        public void Apply(GameObject gun, string skinName)
        {
            var skin = skins.Find(s => s.name == skinName);
            if (skin == null || !gun) return;
            foreach (var r in gun.GetComponentsInChildren<Renderer>(true))
            {
                bool meshTile = MeshHasTile(r);
                var mats = r.sharedMaterials;
                bool changed = false;
                for (int i = 0; i < mats.Length; i++)
                {
                    var src = mats[i];
                    if (!src) continue;
                    string baseName = SlotName(src.name);
                    var slot = skin.slots.Find(s => s.slot == baseName);
                    if (slot == null) continue;
                    bool tile = UseTile(slot.uv, slot.baseMap || slot.emissionMap, meshTile, meshTile && HasUv0Maps(src));
                    var key = (src, skinName, tile);
                    if (!_cache.TryGetValue(key, out var m) || !m)
                        _cache[key] = m = Make(src, slot, skinName, tile);
                    mats[i] = m;
                    changed = true;
                }
                if (changed) r.sharedMaterials = mats;
            }
        }

        /// "M_Wpn_Body (Instance)" / "M_Wpn_Body_Tiger" -> "M_Wpn_Body" (the slot an SM_Wpn_* material belongs to).
        public static string SlotName(string materialName)
        {
            if (string.IsNullOrEmpty(materialName)) return materialName;
            int sp = materialName.IndexOf(' ');
            if (sp > 0) materialName = materialName.Substring(0, sp);
            foreach (var s in new[] { "M_Wpn_Body", "M_Wpn_Metal", "M_Wpn_Grip", "M_Wpn_Accent", "M_Wpn_Glow" })
                if (materialName.StartsWith(s)) return s;
            return materialName;
        }

        /// HDRP Lit UV mapping values: _UVBase / _UVEmissive 1 = UV1, and the matching mapping mask.
        public static readonly Vector4 Uv0Mask = new(1, 0, 0, 0), Uv1Mask = new(0, 1, 0, 0);

        static Material Make(Material src, Slot s, string skinName, bool tile)
        {
            var m = new Material(src) { name = src.name + "_" + skinName };
            m.SetColor("_BaseColor", s.baseColor);
            m.SetFloat("_Metallic", s.metallic);
            m.SetFloat("_Smoothness", s.smoothness);
            if (s.baseMap)
            {
                m.SetTexture("_BaseColorMap", s.baseMap);
                m.SetTextureScale("_BaseColorMap", Vector2.one * s.tiling);
            }
            var em = s.emission * s.emissionIntensity;
            if (s.emissionMap)
            {
                m.SetTexture("_EmissiveColorMap", s.emissionMap);
                m.EnableKeyword("_EMISSIVE_COLOR_MAP");
            }
            if (s.emissionIntensity > 0f)
            {
                m.SetColor("_EmissiveColor", em);
                m.SetColor("_EmissiveColorLDR", s.emission);
                m.SetFloat("_EmissiveIntensity", s.emissionIntensity);
            }
            if (tile)
            {
                m.SetFloat("_UVBase", 1f);
                m.SetVector("_UVMappingMask", Uv1Mask);
                m.SetFloat("_UVEmissive", 1f);
                m.SetVector("_UVMappingMaskEmissive", Uv1Mask);
            }
            UnityEngine.Rendering.HighDefinition.HDMaterial.ValidateMaterial(m);
            return m;
        }
    }

    /// <summary>Which weapon skin the player shows on each weapon model (cosmetic, chosen in the Locker from owned skins).</summary>
    public static class WeaponSkinLoadout
    {
        const string Key = "bl.wskin.";
        public static event Action Changed;

        /// Equipped skin item for a mesh (SM_Wpn_*), or null for the base look.
        public static string Equipped(string mesh) => PlayerPrefs.GetString(Key + mesh, "") is { Length: > 0 } s ? s : null;

        public static string EquippedForWeapon(string weaponId) => Equipped("SM_Wpn_" + WeaponViews.ModelKey(weaponId));

        public static void Equip(string mesh, string skinItemId)
        {
            if (skinItemId == null) PlayerPrefs.DeleteKey(Key + mesh); else PlayerPrefs.SetString(Key + mesh, skinItemId);
            PlayerPrefs.Save();
            Changed?.Invoke();
        }

        /// Skin name for a weapon as the local player sees it.
        public static string LocalSkinFor(string weaponId)
        {
            var set = WeaponSkinSet.Load();
            return set ? set.SkinFor(weaponId, EquippedForWeapon(weaponId)) : null;
        }
    }
}
