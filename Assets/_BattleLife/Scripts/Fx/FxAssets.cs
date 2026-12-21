using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

namespace BattleLife.Fx
{
    /// <summary>Textures and materials for every effect. Placeholders are drawn in code (soft dots, spark
    /// streaks, smoke puffs, star flashes, bullet holes, blood splats); md's art from Art/VFX replaces them
    /// through <see cref="FxArt"/> (Resources/Fx/FxArt, filled by "Battle Life/Fx/Build Fx Art") when present.</summary>
    public static class FxAssets
    {
        static Shader _shader;
        static readonly Dictionary<string, Texture2D> Tex = new();
        static readonly Dictionary<string, Material> Mats = new();
        static FxArt _art; static bool _artLoaded;

        public static FxArt Art
        {
            get
            {
                if (!_artLoaded) { _artLoaded = true; _art = Resources.Load<FxArt>("Fx/FxArt"); }
                return _art;
            }
        }

        static Mesh _quad;
        /// Unit quad facing -Z with white vertex colours (the Fx shader multiplies by vertex colour).
        public static Mesh Quad
        {
            get
            {
                if (_quad) return _quad;
                _quad = new Mesh
                {
                    name = "FxQuad",
                    vertices = new[] { new Vector3(-0.5f, -0.5f), new Vector3(0.5f, -0.5f), new Vector3(-0.5f, 0.5f), new Vector3(0.5f, 0.5f) },
                    uv = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(0, 1), new Vector2(1, 1) },
                    colors = new[] { Color.white, Color.white, Color.white, Color.white },
                    triangles = new[] { 0, 2, 1, 2, 3, 1 },
                };
                _quad.RecalculateBounds();
                return _quad;
            }
        }

        public static Shader Shader => _shader ? _shader : _shader = Resources.Load<Shader>("Fx/FxParticle") ?? Shader.Find("BattleLife/FxParticle");

        // ------------------------------------------------------------ materials

        /// Additive glow (flashes, sparks, tracers, rings). Exposure-independent so it reads in any light.
        public static Material Additive(string texName, float intensity = 2f)
        {
            string key = $"add:{texName}:{intensity}";
            if (Mats.TryGetValue(key, out var m)) return m;
            m = new Material(Shader) { name = key, renderQueue = 3100 };
            m.SetTexture("_MainTex", Texture(texName));
            m.SetFloat("_Intensity", intensity);
            m.SetFloat("_SrcBlend", (float)UnityEngine.Rendering.BlendMode.SrcAlpha);
            m.SetFloat("_DstBlend", (float)UnityEngine.Rendering.BlendMode.One);
            m.SetFloat("_ExposureWeight", 0f);
            m.SetFloat("_AmbientWeight", 0f);
            return Mats[key] = m;
        }

        /// Alpha-blended, lit by the scene ambient (smoke, dust, debris, blood).
        public static Material Alpha(string texName, float intensity = 1f)
        {
            string key = $"alpha:{texName}:{intensity}";
            if (Mats.TryGetValue(key, out var m)) return m;
            m = new Material(Shader) { name = key, renderQueue = 3000 };
            m.SetTexture("_MainTex", Texture(texName));
            m.SetFloat("_Intensity", intensity);
            m.SetFloat("_SrcBlend", (float)UnityEngine.Rendering.BlendMode.SrcAlpha);
            m.SetFloat("_DstBlend", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
            m.SetFloat("_ExposureWeight", 0f);
            m.SetFloat("_AmbientWeight", 1f);
            m.SetFloat("_NearFade", 1.5f);
            return Mats[key] = m;
        }

        /// md's additive art (black background, colour premultiplied): One/One, faded by the particle alpha.
        public static Material ArtAdditive(Texture2D tex, float intensity = 1f)
        {
            string key = $"artadd:{tex.name}:{intensity}";
            if (Mats.TryGetValue(key, out var m)) return m;
            m = new Material(Shader) { name = key, renderQueue = 3100 };
            m.SetTexture("_MainTex", tex);
            m.SetFloat("_Intensity", intensity);
            m.SetFloat("_SrcBlend", (float)UnityEngine.Rendering.BlendMode.One);
            m.SetFloat("_DstBlend", (float)UnityEngine.Rendering.BlendMode.One);
            m.SetFloat("_ExposureWeight", 0f);
            m.SetFloat("_AmbientWeight", 0f);
            m.SetFloat("_AlphaFade", 1f);
            return Mats[key] = m;
        }

        /// md's alpha art (straight alpha: dust, blood spray), lit by the scene ambient.
        public static Material ArtAlpha(Texture2D tex, float intensity = 1f)
        {
            string key = $"artalpha:{tex.name}:{intensity}";
            if (Mats.TryGetValue(key, out var m)) return m;
            m = new Material(Shader) { name = key, renderQueue = 3000 };
            m.SetTexture("_MainTex", tex);
            m.SetFloat("_Intensity", intensity);
            m.SetFloat("_SrcBlend", (float)UnityEngine.Rendering.BlendMode.SrcAlpha);
            m.SetFloat("_DstBlend", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
            m.SetFloat("_ExposureWeight", 0f);
            m.SetFloat("_AmbientWeight", 1f);
            m.SetFloat("_NearFade", 1.5f);
            return Mats[key] = m;
        }

        /// A decal texture for this spawn: one of md's variations if delivered, else the placeholder.
        public static Texture2D DecalVariant(string texName)
        {
            var art = Art ? Art.Pick(texName) : null;
            return art ? art : Texture(texName);
        }

        /// HDRP decal material (bullet holes, blood). Base colour + opacity from the texture's alpha.
        public static Material Decal(string texName) => Decal(Texture(texName));

        public static Material Decal(Texture2D tex)
        {
            if (!tex) return null;
            string key = "decal:" + tex.name;
            if (Mats.TryGetValue(key, out var m)) return m;
            var sh = Shader.Find("HDRP/Decal");
            if (!sh) return null;
            m = new Material(sh) { name = key };
            m.SetTexture("_BaseColorMap", tex);
            m.SetFloat("_DecalBlend", 1f);
            m.SetFloat("_AffectAlbedo", 1f);
            m.SetFloat("_AffectNormal", 0f);
            m.SetFloat("_AffectMetal", 0f);
            m.SetFloat("_AffectAO", 0f);
            m.SetFloat("_AffectSmoothness", 1f);
            m.SetFloat("_AffectEmission", 0f);
            m.enableInstancing = true;
            HDMaterial.ValidateMaterial(m);
            return Mats[key] = m;
        }

        // ------------------------------------------------------------ textures

        public static Texture2D Texture(string name)
        {
            if (Tex.TryGetValue(name, out var t) && t) return t;
            var art = Art ? Art.Find(name) : null;
            t = art ? art : Make(name);
            Tex[name] = t;
            return t;
        }

        /// Names: dot, spark, smoke, flash, flash_side, ring, debris, blood_drop, blood_splat, hole_concrete,
        /// hole_metal, hole_wood, hole_dirt.
        static Texture2D Make(string name)
        {
            int size = name.StartsWith("hole") || name == "blood_splat" ? 128 : 64;
            var rng = new System.Random(StableHash(name));
            var px = new Color[size * size];
            float[] noise = ValueNoise(size, 6, rng);
            for (int y = 0; y < size; y++)
            for (int x = 0; x < size; x++)
            {
                float u = (x + 0.5f) / size * 2f - 1f, v = (y + 0.5f) / size * 2f - 1f;
                float r = Mathf.Sqrt(u * u + v * v), a = Mathf.Atan2(v, u);
                float n = noise[y * size + x];
                px[y * size + x] = Pixel(name, u, v, r, a, n);
            }
            var tex = new Texture2D(size, size, TextureFormat.RGBA32, true) { name = "fx_" + name, wrapMode = TextureWrapMode.Clamp };
            tex.SetPixels(px);
            tex.Apply(true, true);
            return tex;
        }

        static Color Pixel(string name, float u, float v, float r, float a, float n)
        {
            switch (name)
            {
                case "solid":
                    return Color.white;
                case "tracer":   // u along the line (0 tail .. 1 head), v across
                {
                    float across = Mathf.Exp(-v * v * 14f);
                    float along = Mathf.Pow((u + 1f) / 2f, 1.6f);
                    return new Color(1, 1, 1, across * along);
                }
                case "zone":     // the BR wall: vertical bands that scroll, brighter at the base
                {
                    float y = (v + 1f) / 2f;
                    float bands = 0.55f + 0.45f * Mathf.Sin((u + 1f) * Mathf.PI * 6f + n * 4f);
                    return new Color(1, 1, 1, Mathf.Clamp01((1f - y) * 0.8f + 0.2f) * bands);
                }
                case "dot":
                    return new Color(1, 1, 1, Mathf.Exp(-r * r * 5f) * Mathf.Clamp01(1 - r));
                case "spark":   // a streak along v (stretched billboards stretch along their velocity)
                {
                    float k = Mathf.Exp(-u * u * 40f) * Mathf.Clamp01(1 - Mathf.Abs(v)) ;
                    return new Color(1, 1, 1, k);
                }
                case "smoke":
                {
                    float edge = Mathf.Clamp01(1 - r * (0.8f + 0.5f * n));
                    float al = Mathf.SmoothStep(0, 1, edge) * (0.55f + 0.45f * n);
                    float shade = 0.75f + 0.25f * n;
                    return new Color(shade, shade, shade, al);
                }
                case "flash":   // front-on muzzle flash: hot core + 5 petals
                {
                    float petals = Mathf.Pow(Mathf.Abs(Mathf.Cos(a * 2.5f + 0.3f)), 6f);
                    float star = Mathf.Exp(-r * r * 3f) * (0.35f + 0.65f * petals) * Mathf.Clamp01(1.1f - r);
                    float core = Mathf.Exp(-r * r * 30f);
                    float al = Mathf.Clamp01(star * (0.8f + 0.4f * n) + core);
                    return new Color(1, 0.85f + 0.15f * core, 0.6f + 0.4f * core, al);
                }
                case "flash_side":   // side-on flame cone along +v
                {
                    float along = (v + 1f) / 2f;                        // 0 at the muzzle, 1 at the tip
                    float width = Mathf.Lerp(0.55f, 0.08f, along) * (0.8f + 0.4f * n);
                    float k = Mathf.Exp(-(u * u) / (width * width + 1e-4f) * 2f) * Mathf.Clamp01((1 - along) * 1.6f) * Mathf.Clamp01(along * 6f + 0.3f);
                    return new Color(1, 0.8f + 0.2f * (1 - along), 0.55f + 0.3f * (1 - along), Mathf.Clamp01(k * 1.3f));
                }
                case "ring":
                {
                    float k = Mathf.Exp(-Mathf.Pow((r - 0.8f) * 9f, 2));
                    return new Color(1, 1, 1, k);
                }
                case "debris":
                {
                    float shape = Mathf.Max(Mathf.Abs(u), Mathf.Abs(v)) * (0.8f + 0.4f * n);
                    float al = shape < 0.7f ? 1f : 0f;
                    return new Color(0.75f + 0.25f * n, 0.75f + 0.25f * n, 0.75f + 0.25f * n, al);
                }
                case "blood_drop":
                {
                    float al = Mathf.SmoothStep(0, 1, Mathf.Clamp01((0.9f - r * (0.85f + 0.3f * n)) * 4f));
                    return new Color(0.42f, 0.02f, 0.02f, al);
                }
                case "blood_splat":
                {
                    float blob = Mathf.Clamp01((0.55f + 0.45f * n - r) * 5f);
                    float drops = n > 0.78f && r < 0.95f ? 1f : 0f;
                    float al = Mathf.Max(blob, drops) * 0.92f;
                    float dark = 0.6f + 0.4f * n;
                    return new Color(0.32f * dark, 0.015f, 0.015f, al);
                }
                default:
                    if (name.StartsWith("hole")) return Hole(name, r, a, n);
                    return new Color(1, 1, 1, Mathf.Clamp01(1 - r));
            }
        }

        /// Bullet hole: black core, a scorched/chipped ring, surface-specific rim.
        static Color Hole(string name, float r, float a, float n)
        {
            float core = r < 0.13f + 0.03f * n ? 1f : 0f;
            float scorch = Mathf.Exp(-r * r * 9f) * 0.85f;
            float cracks = 0f;
            if (name.EndsWith("concrete"))
            {
                float rays = Mathf.Pow(Mathf.Abs(Mathf.Sin(a * 4.5f + n * 3f)), 30f);
                cracks = rays * Mathf.Clamp01(1 - r * 1.2f) * 0.8f;
                float chips = Mathf.Clamp01((0.42f + 0.25f * n - r) * 6f) * 0.55f;
                float al = Mathf.Clamp01(Mathf.Max(Mathf.Max(core, scorch * 0.6f), Mathf.Max(cracks, chips)));
                float shade = core > 0 ? 0.02f : Mathf.Lerp(0.55f, 0.18f, scorch);
                return new Color(shade, shade, shade * 0.97f, al);
            }
            if (name.EndsWith("metal"))
            {
                float rim = Mathf.Exp(-Mathf.Pow((r - 0.2f) * 18f, 2)) * 0.9f;
                float al = Mathf.Clamp01(Mathf.Max(core, Mathf.Max(rim, scorch * 0.5f)));
                float shade = core > 0 ? 0.02f : rim > 0.4f ? 0.75f : 0.12f;
                return new Color(shade, shade * 0.95f, shade * 0.9f, al);
            }
            if (name.EndsWith("wood"))
            {
                float splinter = Mathf.Pow(Mathf.Abs(Mathf.Sin(a * 3f + n * 2f)), 12f) * Mathf.Clamp01(0.9f - r) ;
                float al = Mathf.Clamp01(Mathf.Max(core, Mathf.Max(splinter * 0.9f, scorch * 0.55f)));
                return new Color(0.16f, 0.1f, 0.05f, al);
            }
            // dirt: a soft dark crater
            float crater = Mathf.Clamp01((0.5f + 0.2f * n - r) * 3f) * 0.75f;
            return new Color(0.1f, 0.08f, 0.06f, Mathf.Max(core, crater));
        }

        public static int StableHash(string s)
        {
            unchecked
            {
                int h = (int)2166136261;
                foreach (char c in s) h = (h ^ c) * 16777619;
                return h & 0x7fffffff;
            }
        }

        static float[] ValueNoise(int size, int cells, System.Random rng)
        {
            var grid = new float[(cells + 1) * (cells + 1)];
            for (int i = 0; i < grid.Length; i++) grid[i] = (float)rng.NextDouble();
            var o = new float[size * size];
            for (int y = 0; y < size; y++)
            for (int x = 0; x < size; x++)
            {
                float fx = x / (float)size * cells, fy = y / (float)size * cells;
                int ix = (int)fx, iy = (int)fy;
                float tx = Mathf.SmoothStep(0, 1, fx - ix), ty = Mathf.SmoothStep(0, 1, fy - iy);
                float a = grid[iy * (cells + 1) + ix], b = grid[iy * (cells + 1) + ix + 1];
                float c = grid[(iy + 1) * (cells + 1) + ix], d = grid[(iy + 1) * (cells + 1) + ix + 1];
                o[y * size + x] = Mathf.Lerp(Mathf.Lerp(a, b, tx), Mathf.Lerp(c, d, tx), ty);
            }
            return o;
        }
    }
}
