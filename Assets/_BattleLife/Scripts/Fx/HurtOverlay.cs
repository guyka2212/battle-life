using UnityEngine;

namespace BattleLife.Fx
{
    /// <summary>The red "you are hurt" screen edge. Pure state (EditMode tested): a hit refreshes the flash,
    /// it never stacks past <see cref="HitCap"/>, the low-health pulse has its own cap, and the texture is
    /// clear in the middle of the screen so you can still aim while a horde is hitting you.</summary>
    public class HurtOverlay
    {
        /// Highest opacity a hit flash reaches at the screen edge, however many hits land.
        public const float HitCap = 0.45f;
        /// Highest opacity of the low-health pulse (stronger than a hit: low health must be obvious).
        public const float LowCap = 0.6f;
        /// Health fraction below which the low-health pulse starts.
        public const float LowStart = 0.35f;
        /// Inside this radius (fraction of the half screen, as an ellipse) the overlay is fully clear.
        public const float ClearRadius = 0.55f;

        float _flash;

        public float Flash => _flash;

        /// A hit: the flash jumps to a level set by how big the hit was, but repeated hits only refresh it.
        public void Hit(float damage, float maxHealth)
        {
            float level = Mathf.Clamp01(0.6f + damage / Mathf.Max(1f, maxHealth) * 4f);
            _flash = Mathf.Max(_flash, level);
        }

        public void Tick(float dt) => _flash = Mathf.Max(0f, _flash - dt * 2.4f);

        /// Edge opacity this frame. pulse 0..1 animates the low-health warning.
        public float Alpha(float health01, bool dead, float pulse)
        {
            float hit = _flash * HitCap;
            float low = dead || health01 >= LowStart ? 0f : (LowStart - health01) / LowStart * (0.8f + 0.2f * pulse) * LowCap;
            return Mathf.Min(Mathf.Max(hit, low), Mathf.Max(HitCap, LowCap));
        }

        /// Opacity of the overlay texture at screen position u, v in -1..1 (0,0 = centre).
        public static float EdgeAlpha(float u, float v)
        {
            float r = Mathf.Sqrt(u * u + v * v);
            float k = Mathf.InverseLerp(ClearRadius, 1.15f, r);
            return k * k * (3f - 2f * k);
        }

        static Texture2D _tex;

        /// Edge texture, stretched over the whole screen.
        public static Texture2D Texture
        {
            get
            {
                if (_tex) return _tex;
                const int w = 128, h = 72;
                _tex = new Texture2D(w, h, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, name = "HurtEdge" };
                var px = new Color[w * h];
                for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++)
                    px[y * w + x] = new Color(1f, 1f, 1f, EdgeAlpha((x + 0.5f) / w * 2f - 1f, (y + 0.5f) / h * 2f - 1f));
                _tex.SetPixels(px);
                _tex.Apply();
                return _tex;
            }
        }

        /// IMGUI draw (inside a scaled OnGUI): w, h = virtual screen size.
        public static void Draw(float w, float h, float alpha)
        {
            if (alpha <= 0.002f) return;
            var old = GUI.color;
            GUI.color = new Color(1f, 0.08f, 0.1f, alpha);
            GUI.DrawTexture(new Rect(0, 0, w, h), Texture);
            GUI.color = old;
        }
    }
}
