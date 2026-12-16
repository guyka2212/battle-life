using BattleLife.Core;
using UnityEngine;

namespace BattleLife.Fx
{
    public enum SurfaceKind { Concrete, Metal, Dirt, Wood, Grass, Flesh }

    /// <summary>What a collider is made of, for impact effects and footsteps: the PhysicMaterial name first,
    /// then the object (and two parents) and its render material. Pure string rules, EditMode tested.</summary>
    public static class Surfaces
    {
        static readonly string[] Metal = { "metal", "steel", "iron", "container", "car", "truck", "bus", "barrel", "pipe", "rail",
            "vent", "sign", "streetlight", "lamp", "plate", "scaffold", "shutter", "dumpster", "wreck", "grate", "ladder", "scifi",
            "locker", "generator", "tower", "chainlink", "fence_metal", "hatch", "girder", "beam" };
        static readonly string[] Wood = { "wood", "crate", "plank", "pallet", "tree", "trunk", "log", "bench", "table", "door",
            "barricade", "shelf", "branch", "fence_wood" };
        static readonly string[] Grass = { "grass", "foliage", "fol_", "bush", "hedge", "lawn", "meadow", "fern", "weed", "leaf" };
        static readonly string[] Dirt = { "dirt", "sand", "mud", "soil", "terrain", "gravel", "debris", "rubble" };

        public static SurfaceKind Classify(string physicMaterial, string objectName, string materialName = null)
        {
            foreach (var n in new[] { physicMaterial, objectName, materialName })
            {
                if (string.IsNullOrEmpty(n)) continue;
                var k = FromName(n.ToLowerInvariant());
                if (k.HasValue) return k.Value;
            }
            return SurfaceKind.Concrete;
        }

        public static SurfaceKind? FromName(string lower)
        {
            if (lower.Contains("flesh") || lower.Contains("zombie") || lower.Contains("soldier")) return SurfaceKind.Flesh;
            if (Has(lower, Grass)) return SurfaceKind.Grass;
            if (Has(lower, Dirt)) return SurfaceKind.Dirt;
            if (Has(lower, Wood) && !lower.Contains("crate_scifi") && !lower.Contains("crate_sci")) return SurfaceKind.Wood;
            if (Has(lower, Metal)) return SurfaceKind.Metal;
            if (lower.Contains("concrete") || lower.Contains("wall") || lower.Contains("brick") || lower.Contains("asphalt")
                || lower.Contains("road") || lower.Contains("stone") || lower.Contains("rock")) return SurfaceKind.Concrete;
            return null;
        }

        static bool Has(string s, string[] keys)
        {
            foreach (var k in keys) if (s.Contains(k)) return true;
            return false;
        }

        /// Full lookup on a collider (cached per collider instance).
        static readonly System.Collections.Generic.Dictionary<Collider, SurfaceKind> Cache = new();

        public static SurfaceKind Of(Collider c)
        {
            if (!c) return SurfaceKind.Concrete;
            if (Cache.TryGetValue(c, out var k)) return k;
            if (c.GetComponentInParent<Health>()) k = SurfaceKind.Flesh;
            else
            {
                string pm = c.sharedMaterial ? c.sharedMaterial.name : null;
                var r = c.GetComponent<Renderer>();
                string mat = r && r.sharedMaterial ? r.sharedMaterial.name : null;
                var t = c.transform;
                string names = t.name + (t.parent ? "/" + t.parent.name + (t.parent.parent ? "/" + t.parent.parent.name : "") : "");
                k = Classify(pm, names, mat);
            }
            if (Cache.Count > 4096) Cache.Clear();
            Cache[c] = k;
            return k;
        }

        /// The ground under a point (footsteps), Concrete if nothing is hit.
        public static SurfaceKind Ground(Vector3 at)
        {
            return Physics.Raycast(at + Vector3.up * 0.4f, Vector3.down, out var hit, 1.2f, ~(1 << 2), QueryTriggerInteraction.Ignore)
                ? Of(hit.collider) : SurfaceKind.Concrete;
        }

        public static string StepKey(SurfaceKind k) => k switch
        {
            SurfaceKind.Metal => "step_metal",
            SurfaceKind.Dirt => "step_dirt",
            SurfaceKind.Grass => "step_grass",
            _ => "step_concrete",
        };

        public static string ImpactKey(SurfaceKind k) => k switch
        {
            SurfaceKind.Metal => "imp_metal",
            SurfaceKind.Dirt or SurfaceKind.Grass => "imp_dirt",
            SurfaceKind.Wood => "imp_wood",
            SurfaceKind.Flesh => "hit_flesh",
            _ => "imp_concrete",
        };
    }
}
