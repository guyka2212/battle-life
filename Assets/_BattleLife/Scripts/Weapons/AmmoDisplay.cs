using UnityEngine;

namespace BattleLife.Weapons
{
    /// <summary>The live ammo counter on md's remade guns: a flat quad with its own material slot
    /// (<see cref="SlotName"/>, UV 0-1, u to the shooter's right, v up) shows the rounds left in the active weapon.
    /// The texture is redrawn only when the number changes, into a reused buffer: no garbage per frame.
    /// Guns without the slot (today's models) get no component and look exactly as before.</summary>
    public sealed class AmmoDisplay : MonoBehaviour
    {
        public const string SlotName = "M_Wpn_Display";
        public const int Width = 64, Height = 32, MaxShown = 999, Blank = -1;
        /// Readout colour and brightness (HDRP emissive, same scale as the weapon skins' glow).
        public static Color Glow = new(0.35f, 0.9f, 1f);
        public static float GlowIntensity = 6f;

        WeaponHolder _holder;
        string _weaponId;
        Texture2D _tex;
        Material _mat;
        Color32[] _buf;
        readonly AmmoReadout _readout = new();

        /// Adds the counter to a gun instance when it has the display slot; null (and nothing changed) otherwise.
        public static AmmoDisplay Attach(GameObject gun, WeaponHolder holder, string weaponId)
        {
            if (!gun) return null;
            foreach (var r in gun.GetComponentsInChildren<Renderer>(true))
            {
                var mats = r.sharedMaterials;
                int i = FindSlot(mats);
                if (i < 0) continue;
                var d = gun.GetComponent<AmmoDisplay>() ?? gun.AddComponent<AmmoDisplay>();
                d.Init(r, i, mats, holder, weaponId);
                return d;
            }
            return null;
        }

        /// Index of the display material among a renderer's materials, or -1.
        public static int FindSlot(Material[] mats)
        {
            if (mats == null) return -1;
            for (int i = 0; i < mats.Length; i++)
                if (mats[i] && mats[i].name.StartsWith(SlotName, System.StringComparison.Ordinal)) return i;
            return -1;
        }

        void Init(Renderer r, int slot, Material[] mats, WeaponHolder holder, string weaponId)
        {
            _holder = holder; _weaponId = weaponId;
            if (!_tex)
            {
                _tex = new Texture2D(Width, Height, TextureFormat.RGBA32, false) { name = "AmmoDisplay", filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp };
                _buf = new Color32[Width * Height];
            }
            if (!_mat)
            {
                _mat = new Material(mats[slot]) { name = SlotName + "_Live" };
                _mat.SetTexture("_EmissiveColorMap", _tex);
                _mat.EnableKeyword("_EMISSIVE_COLOR_MAP");
                _mat.SetColor("_EmissiveColor", Glow * GlowIntensity);
                _mat.SetColor("_EmissiveColorLDR", Glow);
                _mat.SetFloat("_EmissiveIntensity", GlowIntensity);
                UnityEngine.Rendering.HighDefinition.HDMaterial.ValidateMaterial(_mat);
            }
            mats[slot] = _mat;
            r.sharedMaterials = mats;
            _readout.Reset();
            Refresh();
        }

        /// What the counter should show: rounds in the active weapon when it is this gun, otherwise blank.
        public static int ValueFor(WeaponHolder holder, string weaponId)
        {
            var a = holder ? holder.Active : null;
            if (a == null || a.Stats == null || (weaponId != null && a.Stats.id != weaponId)) return Blank;
            return a.Ammo;
        }

        void LateUpdate() => Refresh();

        void Refresh()
        {
            if (!_readout.Changed(ValueFor(_holder, _weaponId))) return;
            Draw(_readout.Shown, _buf, Width, Height);
            _tex.SetPixels32(_buf);
            _tex.Apply(false);
        }

        void OnDestroy()
        {
            Free(_mat);
            Free(_tex);
        }

        static void Free(Object o)
        {
            if (!o) return;
            if (Application.isPlaying) Destroy(o); else DestroyImmediate(o);
        }

        // ------------------------------------------------------------ pixels

        // 3x5 digits, top row first, bit 2 = left column.
        static readonly byte[][] Digits =
        {
            new byte[] { 7, 5, 5, 5, 7 }, new byte[] { 2, 6, 2, 2, 7 }, new byte[] { 7, 1, 7, 4, 7 }, new byte[] { 7, 1, 7, 1, 7 },
            new byte[] { 5, 5, 7, 1, 1 }, new byte[] { 7, 4, 7, 1, 7 }, new byte[] { 7, 4, 7, 5, 7 }, new byte[] { 7, 1, 1, 1, 1 },
            new byte[] { 7, 5, 7, 5, 7 }, new byte[] { 7, 5, 7, 1, 7 },
        };
        static readonly byte[] Dash = { 0, 0, 7, 0, 0 };
        const int Scale = 4, GlyphW = 3 * Scale, GlyphH = 5 * Scale, Gap = Scale;

        /// Draws `value` (0..999, centred; <see cref="Blank"/> shows two dashes) white on black into `buf`
        /// (row 0 = bottom, as Texture2D). No allocations.
        public static void Draw(int value, Color32[] buf, int w, int h)
        {
            var off = new Color32(0, 0, 0, 255);
            for (int i = 0; i < buf.Length; i++) buf[i] = off;
            int n;
            if (value < 0) n = 2;
            else { value = Mathf.Min(value, MaxShown); n = value >= 100 ? 3 : value >= 10 ? 2 : 1; }
            int total = n * GlyphW + (n - 1) * Gap;
            int x0 = (w - total) / 2, yTop = (h + GlyphH) / 2 - 1;
            int div = n == 3 ? 100 : n == 2 ? 10 : 1;
            for (int k = 0; k < n; k++)
            {
                byte[] g = value < 0 ? Dash : Digits[value / div % 10];
                div /= 10;
                Glyph(g, buf, w, h, x0 + k * (GlyphW + Gap), yTop);
            }
        }

        static void Glyph(byte[] rows, Color32[] buf, int w, int h, int x0, int yTop)
        {
            var on = new Color32(255, 255, 255, 255);
            for (int row = 0; row < 5; row++)
                for (int col = 0; col < 3; col++)
                {
                    if ((rows[row] & (4 >> col)) == 0) continue;
                    for (int sy = 0; sy < Scale; sy++)
                        for (int sx = 0; sx < Scale; sx++)
                        {
                            int x = x0 + col * Scale + sx, y = yTop - (row * Scale + sy);
                            if (x >= 0 && x < w && y >= 0 && y < h) buf[y * w + x] = on;
                        }
                }
        }
    }

    /// <summary>Change detector for a numeric readout: true only when the value differs from what is shown.</summary>
    public sealed class AmmoReadout
    {
        bool _any;
        public int Shown { get; private set; }

        public bool Changed(int value)
        {
            if (_any && value == Shown) return false;
            _any = true; Shown = value;
            return true;
        }

        public void Reset() => _any = false;
    }
}
