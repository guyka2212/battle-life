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
        /// Portrait buffer matching md's quad (about 30 x 37 mm on the rifle).
        public const int Width = 64, Height = 80, MaxShown = 999, Blank = -1, Pips = 8;
        /// Readout colour and on-screen brightness: the orange of md's log/blender/remake/final/rifle_display.png.
        /// A screen lights itself, so the glow ignores the camera's exposure (<see cref="ExposureWeight"/> 0, like the
        /// muzzle flashes): the same brightness in a dark room and in noon sun. At exposure weight 1 a value of 6 was
        /// black in daylight.
        public static Color Glow = new(1f, 0.42f, 0.2f);
        public static float GlowIntensity = 1.2f;
        public const float ExposureWeight = 0f;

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
                SetupMaterial(_mat, _tex);
            }
            mats[slot] = _mat;
            r.sharedMaterials = mats;
            _readout.Reset();
            Refresh();
        }

        /// The live readout material: our texture as the emissive map, in <see cref="Glow"/>, exposure independent.
        public static void SetupMaterial(Material m, Texture tex)
        {
            m.SetTexture("_EmissiveColorMap", tex);
            m.EnableKeyword("_EMISSIVE_COLOR_MAP");
            m.SetColor("_EmissiveColor", Glow * GlowIntensity);
            m.SetColor("_EmissiveColorLDR", Glow);
            m.SetFloat("_EmissiveIntensity", GlowIntensity);
            m.SetFloat("_EmissiveExposureWeight", ExposureWeight);
            UnityEngine.Rendering.HighDefinition.HDMaterial.ValidateMaterial(m);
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
            int mag = _readout.Shown >= 0 && _holder && _holder.Active?.Stats != null ? _holder.Active.Stats.magazine : 0;
            Draw(_readout.Shown, mag, _buf, Width, Height);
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

        // Seven-segment digits like md's picture: thin square strokes. Bits a=1 top, b=2 upper right,
        // c=4 lower right, d=8 bottom, e=16 lower left, f=32 upper left, g=64 middle.
        static readonly byte[] Segs = { 63, 6, 91, 79, 102, 109, 125, 7, 127, 111 };
        const byte DashSegs = 64;
        public const int GlyphW = 18, GlyphH = 30, Stroke = 3, Gap = 4;
        /// Top of the digits and of the pip row, in pixels from the top edge.
        public const int DigitTop = 12, PipTop = 50, PipW = 5, PipH = 4, PipGap = 2;
        static readonly Color32 Off = new(0, 0, 0, 255), On = new(255, 255, 255, 255), Dim = new(60, 60, 60, 255);

        /// Draws `value` (0..999, centred; <see cref="Blank"/> shows two dashes) white on black into `buf`
        /// (row 0 = bottom, as Texture2D). With magazine > 0 a row of <see cref="Pips"/> shows how full it is,
        /// empty pips dim. No allocations.
        public static void Draw(int value, int magazine, Color32[] buf, int w, int h)
        {
            for (int i = 0; i < buf.Length; i++) buf[i] = Off;
            int n;
            if (value < 0) n = 2;
            else { value = Mathf.Min(value, MaxShown); n = value >= 100 ? 3 : value >= 10 ? 2 : 1; }
            int total = n * GlyphW + (n - 1) * Gap;
            int x0 = (w - total) / 2;
            int div = n == 3 ? 100 : n == 2 ? 10 : 1;
            for (int k = 0; k < n; k++)
            {
                int segs = value < 0 ? DashSegs : Segs[value / div % 10];
                div /= 10;
                Glyph(segs, buf, w, h, x0 + k * (GlyphW + Gap), DigitTop);
            }
            if (value < 0 || magazine <= 0) return;
            int lit = PipsLit(value, magazine);
            int px = (w - (Pips * PipW + (Pips - 1) * PipGap)) / 2;
            for (int p = 0; p < Pips; p++)
                Rect(buf, w, h, px + p * (PipW + PipGap), PipTop, PipW, PipH, p < lit ? On : Dim);
        }

        public static void Draw(int value, Color32[] buf, int w, int h) => Draw(value, 0, buf, w, h);

        /// Pips lit for `ammo` of `magazine`: any rounds left light at least one, a full magazine lights all.
        public static int PipsLit(int ammo, int magazine)
        {
            if (magazine <= 0 || ammo <= 0) return 0;
            return Mathf.Clamp((ammo * Pips + magazine - 1) / magazine, 1, Pips);
        }

        static void Glyph(int segs, Color32[] buf, int w, int h, int x, int top)
        {
            int mid = top + (GlyphH - Stroke) / 2, half = (GlyphH + Stroke) / 2;
            if ((segs & 1) != 0) Rect(buf, w, h, x, top, GlyphW, Stroke, On);
            if ((segs & 2) != 0) Rect(buf, w, h, x + GlyphW - Stroke, top, Stroke, half, On);
            if ((segs & 4) != 0) Rect(buf, w, h, x + GlyphW - Stroke, mid, Stroke, GlyphH - (mid - top), On);
            if ((segs & 8) != 0) Rect(buf, w, h, x, top + GlyphH - Stroke, GlyphW, Stroke, On);
            if ((segs & 16) != 0) Rect(buf, w, h, x, mid, Stroke, GlyphH - (mid - top), On);
            if ((segs & 32) != 0) Rect(buf, w, h, x, top, Stroke, half, On);
            if ((segs & 64) != 0) Rect(buf, w, h, x, mid, GlyphW, Stroke, On);
        }

        /// Fills a rectangle given from the top-left (y down) into the bottom-up buffer.
        static void Rect(Color32[] buf, int w, int h, int x0, int yTop, int rw, int rh, Color32 c)
        {
            for (int yy = yTop; yy < yTop + rh; yy++)
            {
                int y = h - 1 - yy;
                if (y < 0 || y >= h) continue;
                for (int x = Mathf.Max(0, x0); x < Mathf.Min(w, x0 + rw); x++) buf[y * w + x] = c;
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
