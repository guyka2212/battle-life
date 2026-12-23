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

        public static bool MeshHasTile(Renderer r)
        {
            Mesh m = r is SkinnedMeshRenderer sk ? sk.sharedMesh : r.TryGetComponent<MeshFilter>(out var f) ? f.sharedMesh : null;
            return m && m.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord1);
        }

        [Serializable]
        public class Skin
        {
            public string name;
            /// Empty: the shared WeaponSkins.json look for any gun. SM_Wpn_*: a baked texture set for that mesh only
            /// (md's SM_Wpn_&lt;X&gt;_Skins.json), chosen over the shared skin of the same name.
            public string mesh;
            public List<Slot> slots = new();
        }

        /// One normal and mask map shared by every skin of a mesh with baked texture sets (UV0).
        [Serializable]
        public class MeshMaps
        {
            public string mesh;
            public Texture2D normalMap, maskMap;
        }

        /// The body slots a baked texture set covers. Glass and M_Wpn_Display keep their own materials.
        public static readonly string[] BodySlots = { "M_Wpn_Body", "M_Wpn_Metal", "M_Wpn_Grip", "M_Wpn_Accent", "M_Wpn_Glow" };

        /// A mesh-only skin from a baked texture set: every body slot gets the skin's BaseColor and Emission on UV0,
        /// white base colour, tiling 1, no pattern on top (metallic and smoothness come from the mesh's mask map).
        public static Skin TextureSetSkin(string name, string mesh, Texture2D baseMap, Texture2D emissionMap, float emissionIntensity)
        {
            var skin = new Skin { name = name, mesh = mesh };
            foreach (var slot in BodySlots)
                skin.slots.Add(new Slot
                {
                    slot = slot, baseColor = Color.white, metallic = 0f, smoothness = 0.5f, baseMap = baseMap, emissionMap = emissionMap,
                    emission = emissionMap ? Color.white : Color.black, emissionIntensity = emissionMap ? emissionIntensity : 0f,
                    tiling = 1f, uv = UvSource.UV0,
                });
            return skin;
        }

        /// The skin `name` for `mesh`: its own baked set when it has one, else the shared skin.
        public Skin FindSkin(string name, string mesh)
        {
            if (string.IsNullOrEmpty(name)) return null;
            if (!string.IsNullOrEmpty(mesh))
            {
                var own = skins.Find(s => s.name == name && s.mesh == mesh);
                if (own != null) return own;
            }
            return skins.Find(s => s.name == name && string.IsNullOrEmpty(s.mesh));
        }

        public MeshMaps MapsFor(string mesh) => string.IsNullOrEmpty(mesh) ? null : meshMaps.Find(m => m.mesh == mesh);

        /// md's remade guns (2026-12) carry the second UV set (UVTile); today's guns do not.
        public static bool IsRemadeGun(GameObject gun)
        {
            if (!gun) return false;
            foreach (var r in gun.GetComponentsInChildren<Renderer>(true))
                if (MeshHasTile(r)) return true;
            return false;
        }

        /// "SM_Wpn_AssaultRifle(Clone)" -> "SM_Wpn_AssaultRifle"; anything else null.
        public static string MeshOf(GameObject gun)
        {
            if (!gun) return null;
            var n = gun.name;
            int c = n.IndexOf("(Clone)", StringComparison.Ordinal);
            if (c >= 0) n = n.Substring(0, c);
            n = n.Trim();
            return n.StartsWith("SM_Wpn_", StringComparison.Ordinal) ? n : null;
        }

        [Serializable]
        public class Item
        {
            public string itemId, mesh, skin;  // e.g. wskin_ar_tiger, SM_Wpn_AssaultRifle, TigerStripe
        }

        public List<Skin> skins = new();
        public List<Item> items = new();
        public List<MeshMaps> meshMaps = new();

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

        readonly Dictionary<(Material, Skin, bool), Material> _cache = new();

        /// Repaints every M_Wpn_* slot of `gun` with the skin (no-op for an unknown skin). `mesh` (SM_Wpn_*) picks
        /// that mesh's own baked skins; when null it is read from the instance name.
        public void Apply(GameObject gun, string skinName, string mesh = null)
        {
            if (!gun) return;
            mesh ??= MeshOf(gun);
            var skin = FindSkin(skinName, mesh);
            if (skin == null) return;
            var maps = string.IsNullOrEmpty(skin.mesh) ? null : MapsFor(skin.mesh);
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
                    var key = (src, skin, tile);
                    if (!_cache.TryGetValue(key, out var m) || !m)
                        _cache[key] = m = Make(src, slot, skinName, tile, maps);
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
            foreach (var s in BodySlots)
                if (materialName.StartsWith(s)) return s;
            return materialName;
        }

        /// HDRP Lit UV mapping values: _UVBase / _UVEmissive 1 = UV1, and the matching mapping mask.
        public static readonly Vector4 Uv0Mask = new(1, 0, 0, 0), Uv1Mask = new(0, 1, 0, 0);

        public static Material Make(Material src, Slot s, string skinName, bool tile, MeshMaps maps = null)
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
            if (maps != null)
            {
                if (maps.normalMap) m.SetTexture("_NormalMap", maps.normalMap);
                if (maps.maskMap)
                {
                    m.SetTexture("_MaskMap", maps.maskMap);
                    m.SetFloat("_MetallicRemapMin", 0f); m.SetFloat("_MetallicRemapMax", 1f);
                    m.SetFloat("_SmoothnessRemapMin", 0f); m.SetFloat("_SmoothnessRemapMax", 1f);
                    m.SetFloat("_AORemapMin", 0f); m.SetFloat("_AORemapMax", 1f);
                }
            }
            if (s.uv == UvSource.UV0 && !tile)
            {
                m.SetFloat("_UVBase", 0f);
                m.SetVector("_UVMappingMask", Uv0Mask);
                m.SetFloat("_UVEmissive", 0f);
                m.SetVector("_UVMappingMaskEmissive", Uv0Mask);
                m.SetTextureScale("_BaseColorMap", Vector2.one);
                m.SetTextureOffset("_BaseColorMap", Vector2.zero);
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
