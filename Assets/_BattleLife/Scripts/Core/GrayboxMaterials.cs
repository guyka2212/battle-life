using System.Collections.Generic;
using UnityEngine;

namespace BattleLife.Core
{
    /// <summary>HDRP materials for graybox geometry and simple glowing effects.</summary>
    public static class GrayboxMaterials
    {
        static readonly Dictionary<Color, Material> Lit = new();
        static readonly Dictionary<Color, Material> Unlit = new();

        public static Material LitColor(Color c)
        {
            if (Lit.TryGetValue(c, out var m)) return m;
            var shader = Shader.Find("HDRP/Lit") ?? Shader.Find("Standard");
            m = new Material(shader) { color = c };
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.2f);
            Lit[c] = m;
            return m;
        }

        /// Unlit, HDR-bright colour for rings, tracers and markers.
        public static Material Glow(Color c, float intensity = 8f)
        {
            var key = c * intensity;
            if (Unlit.TryGetValue(key, out var m)) return m;
            var shader = Shader.Find("HDRP/Unlit") ?? Shader.Find("Unlit/Color");
            m = new Material(shader);
            var hdr = new Color(c.r * intensity, c.g * intensity, c.b * intensity, 1f);
            if (m.HasProperty("_UnlitColor")) m.SetColor("_UnlitColor", hdr);
            m.color = hdr;
            Unlit[key] = m;
            return m;
        }
    }
}
