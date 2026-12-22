using UnityEngine;

namespace BattleLife.Core
{
    /// <summary>Futuristic holographic IMGUI theme for Battle Life: chamfered glass panels with cyan
    /// edge light, angled segmented bars, corner brackets, glow text, animated grid backgrounds.
    /// Every texture is generated in code, so there are no art assets to import.</summary>
    public static class UiStyle
    {
        public static readonly Color Accent = new(0.25f, 0.85f, 1f);
        public static readonly Color Accent2 = new(1f, 0.62f, 0.15f);   // warm secondary (Halo orange)
        public static readonly Color Danger = new(1f, 0.25f, 0.3f);
        public static readonly Color Good = new(0.35f, 1f, 0.6f);
        public static readonly Color Ink = new(0.86f, 0.95f, 1f);
        public static readonly Color Muted = new(0.55f, 0.68f, 0.78f);

        static Font _font;
        static GUIStyle _panel, _title, _header, _body, _bodyCenter, _button, _buttonLeft, _small, _smallRight,
            _tiny, _tinyCenter, _big, _bigRight, _huge, _field, _card;
        static Texture2D _panelTex, _cardTex, _btnN, _btnH, _btnA, _btnOn, _glow, _vignette, _scan, _grid, _dim;

        public static Font Font { get { Ensure(); return _font; } }

        // ---------- resolution scaling ----------
        // IMGUI screens are laid out at 1080p and scaled through GUI.matrix with the same factor as the
        // UI Toolkit panel (UiKit.Scale), so both look identical at 720p, 1080p and 1440p.
        static float _scale = 1f;

        /// Current IMGUI scale (set by BeginScaled).
        public static float Scale => _scale;
        /// Virtual screen size in layout units after scaling.
        public static float W => Screen.width / _scale;
        public static float H => Screen.height / _scale;

        /// Call at the top of every OnGUI that uses this theme.
        public static void BeginScaled()
        {
            _scale = GameSettings.UiPixelScale(Screen.height, GameSettings.UiScale);
            GUI.matrix = Matrix4x4.Scale(new Vector3(_scale, _scale, 1f));
        }
        public static float T => Time.unscaledTime;
        public static float Pulse(float speed = 3f) => 0.5f + 0.5f * Mathf.Sin(T * speed);

        // ---------- procedural textures ----------

        /// Chamfered rectangle (top-left and bottom-right corners cut), with an edge line and a soft
        /// top highlight. Used 9-sliced so it scales to any panel size.
        static Texture2D Chamfer(int size, int cut, Color fillTop, Color fillBottom, Color edge, float edgeWidth, int accentBar = 0, Color accentBarColor = default)
        {
            var t = new Texture2D(size, size, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            int n = size - 1;
            var px = new Color[size * size];
            for (int y = 0; y < size; y++)
            for (int x = 0; x < size; x++)
            {
                // signed distance to the shape boundary (positive = inside)
                float dTL = (x + (n - y) - cut) / 1.4142f;
                float dBR = ((n - x) + y - cut) / 1.4142f;
                float d = Mathf.Min(Mathf.Min(x + 0.5f, y + 0.5f), Mathf.Min(n - x + 0.5f, n - y + 0.5f));
                d = Mathf.Min(d, Mathf.Min(dTL + 0.5f, dBR + 0.5f));
                if (d <= 0) { px[y * size + x] = Color.clear; continue; }
                float k = y / (float)n;
                var c = Color.Lerp(fillBottom, fillTop, k);
                float edgeK = Mathf.Clamp01(edgeWidth + 0.5f - d);
                c = Color.Lerp(c, edge, edgeK * edge.a);
                c.a = Mathf.Max(c.a, edgeK * edge.a);
                if (accentBar > 0 && x >= 2 && x < 2 + accentBar && d > 1.5f) c = accentBarColor;
                c.a *= Mathf.Clamp01(d);
                px[y * size + x] = c;
            }
            t.SetPixels(px); t.Apply();
            return t;
        }

        static Texture2D Radial(int size, float power, bool invert)
        {
            var t = new Texture2D(size, size, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
            float h = (size - 1) / 2f;
            for (int y = 0; y < size; y++)
            for (int x = 0; x < size; x++)
            {
                float d = Mathf.Clamp01(Mathf.Sqrt((x - h) * (x - h) + (y - h) * (y - h)) / h);
                float a = invert ? Mathf.SmoothStep(0, 1, Mathf.InverseLerp(0.45f, 1.05f, d)) : Mathf.Pow(1 - d, power);
                t.SetPixel(x, y, new Color(1, 1, 1, a));
            }
            t.Apply();
            return t;
        }

        static Texture2D Solid(Color c) { var t = new Texture2D(1, 1); t.SetPixel(0, 0, c); t.Apply(); return t; }

        static void Ensure()
        {
            if (_panel != null && _panelTex) return;
            _font = Font.CreateDynamicFontFromOSFont(new[] { "Bahnschrift", "Agency FB", "Segoe UI", "Arial" }, 16);

            var edge = new Color(Accent.r, Accent.g, Accent.b, 0.75f);
            _panelTex = Chamfer(64, 14, new Color(0.05f, 0.1f, 0.15f, 0.9f), new Color(0.015f, 0.03f, 0.05f, 0.94f), edge, 1.2f);
            _cardTex = Chamfer(48, 9, new Color(0.07f, 0.14f, 0.2f, 0.8f), new Color(0.03f, 0.06f, 0.09f, 0.85f), new Color(Accent.r, Accent.g, Accent.b, 0.3f), 1f);
            _btnN = Chamfer(48, 10, new Color(0.07f, 0.14f, 0.2f, 0.85f), new Color(0.03f, 0.07f, 0.1f, 0.9f), new Color(Accent.r, Accent.g, Accent.b, 0.35f), 1f, 3, new Color(Accent.r, Accent.g, Accent.b, 0.5f));
            _btnH = Chamfer(48, 10, new Color(0.1f, 0.32f, 0.44f, 0.95f), new Color(0.05f, 0.18f, 0.27f, 0.95f), new Color(Accent.r, Accent.g, Accent.b, 1f), 1.5f, 4, Accent);
            _btnA = Chamfer(48, 10, new Color(Accent.r, Accent.g, Accent.b, 1f), new Color(0.15f, 0.6f, 0.8f, 1f), Color.white, 1.5f);
            _btnOn = Chamfer(48, 10, new Color(0.12f, 0.42f, 0.55f, 0.95f), new Color(0.06f, 0.25f, 0.35f, 0.95f), Accent, 1.5f, 4, Accent2);
            _glow = Radial(64, 2.2f, false);
            _vignette = Radial(128, 1, true);
            _dim = Solid(new Color(0.01f, 0.02f, 0.04f, 0.7f));

            _scan = new Texture2D(1, 4, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Point };
            _scan.SetPixels(new[] { new Color(0, 0, 0, 0.18f), Color.clear, Color.clear, Color.clear }); _scan.Apply();

            _grid = new Texture2D(64, 64, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Repeat };
            for (int y = 0; y < 64; y++)
            for (int x = 0; x < 64; x++)
            {
                float a = (x == 0 || y == 0) ? 0.09f : 0f;
                if ((x == 0 || x == 63 || x == 1) && (y < 4 || y > 60) || (y == 0 || y == 1) && (x < 4 || x > 60)) a = 0.3f; // cross marks
                _grid.SetPixel(x, y, new Color(Accent.r, Accent.g, Accent.b, a));
            }
            _grid.Apply();

            var b9 = new RectOffset(16, 16, 16, 16);
            _panel = new GUIStyle(GUI.skin.box) { normal = { background = _panelTex }, border = b9 };
            _card = new GUIStyle(GUI.skin.box) { normal = { background = _cardTex }, border = new RectOffset(12, 12, 12, 12) };
            _title = new GUIStyle(GUI.skin.label) { font = _font, fontSize = 38, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter, normal = { textColor = Color.white } };
            _header = new GUIStyle(_title) { fontSize = 22, alignment = TextAnchor.MiddleLeft, normal = { textColor = Accent } };
            _body = new GUIStyle(GUI.skin.label) { font = _font, fontSize = 16, normal = { textColor = Ink }, wordWrap = true, richText = true };
            _bodyCenter = new GUIStyle(_body) { fontSize = 18, alignment = TextAnchor.MiddleCenter };
            _small = new GUIStyle(_body) { fontSize = 14, wordWrap = false, normal = { textColor = Ink } };
            _smallRight = new GUIStyle(_small) { alignment = TextAnchor.MiddleRight };
            _tiny = new GUIStyle(_small) { fontSize = 11, fontStyle = FontStyle.Bold, normal = { textColor = new Color(Accent.r, Accent.g, Accent.b, 0.85f) } };
            _tinyCenter = new GUIStyle(_tiny) { alignment = TextAnchor.MiddleCenter };
            _big = new GUIStyle(_body) { fontSize = 30, fontStyle = FontStyle.Bold, wordWrap = false, normal = { textColor = Color.white } };
            _bigRight = new GUIStyle(_big) { alignment = TextAnchor.MiddleRight };
            _huge = new GUIStyle(_big) { fontSize = 56, alignment = TextAnchor.LowerRight };
            _button = new GUIStyle(GUI.skin.button)
            {
                font = _font, fontSize = 17, fontStyle = FontStyle.Bold, border = new RectOffset(12, 12, 12, 12),
                padding = new RectOffset(14, 14, 6, 6),
                normal = { background = _btnN, textColor = Ink },
                hover = { background = _btnH, textColor = Color.white },
                active = { background = _btnA, textColor = new Color(0.02f, 0.05f, 0.08f) },
                focused = { background = _btnH, textColor = Color.white },
                onNormal = { background = _btnOn, textColor = Color.white },
                onHover = { background = _btnOn, textColor = Color.white },
                onActive = { background = _btnA, textColor = Color.black },
            };
            _buttonLeft = new GUIStyle(_button) { alignment = TextAnchor.MiddleLeft, padding = new RectOffset(26, 14, 6, 6), fontSize = 19 };
            _field = new GUIStyle(_button) { fontSize = 20, alignment = TextAnchor.MiddleCenter, normal = { background = _cardTex, textColor = Color.white }, focused = { background = _btnH, textColor = Color.white } };
        }

        // ---------- styles ----------
        public static GUIStyle Panel { get { Ensure(); return _panel; } }
        public static GUIStyle Card { get { Ensure(); return _card; } }
        public static GUIStyle Title { get { Ensure(); return _title; } }
        public static GUIStyle Header { get { Ensure(); return _header; } }
        public static GUIStyle Body { get { Ensure(); return _body; } }
        public static GUIStyle BodyCenter { get { Ensure(); return _bodyCenter; } }
        public static GUIStyle Small { get { Ensure(); return _small; } }
        public static GUIStyle SmallRight { get { Ensure(); return _smallRight; } }
        public static GUIStyle Tiny { get { Ensure(); return _tiny; } }
        public static GUIStyle TinyCenter { get { Ensure(); return _tinyCenter; } }
        public static GUIStyle Big { get { Ensure(); return _big; } }
        public static GUIStyle BigRight { get { Ensure(); return _bigRight; } }
        public static GUIStyle Huge { get { Ensure(); return _huge; } }
        public static GUIStyle Button { get { Ensure(); return _button; } }
        public static GUIStyle ButtonLeft { get { Ensure(); return _buttonLeft; } }
        public static GUIStyle Field { get { Ensure(); return _field; } }
        public static Texture2D AccentTex => Texture2D.whiteTexture;

        // ---------- drawing helpers ----------

        public static Rect CenterRect(float w, float h) => new((W - w) / 2f, (H - h) / 2f, w, h);

        public static void Fill(Rect r, Color c)
        {
            var old = GUI.color; GUI.color = c;
            GUI.DrawTexture(r, Texture2D.whiteTexture);
            GUI.color = old;
        }

        public static void Glow(Rect r, Color c)
        {
            Ensure();
            var old = GUI.color; GUI.color = c;
            GUI.DrawTexture(r, _glow);
            GUI.color = old;
        }

        /// Full-screen darkening plus scanlines behind a modal panel.
        public static void Dim()
        {
            Ensure();
            GUI.DrawTexture(new Rect(0, 0, W, H), _dim);
            Scanlines(0.6f);
        }

        public static void Scanlines(float strength = 1f)
        {
            Ensure();
            var old = GUI.color; GUI.color = new Color(1, 1, 1, strength);
            float off = T * 6f % 4f;
            GUI.DrawTextureWithTexCoords(new Rect(0, 0, W, H), _scan, new Rect(0, off / 4f, 1, H / 4f));
            GUI.color = old;
        }

        public static void Vignette(Color c)
        {
            Ensure();
            var old = GUI.color; GUI.color = c;
            GUI.DrawTexture(new Rect(0, 0, W, H), _vignette);
            GUI.color = old;
        }

        /// Animated menu background: deep blue gradient, drifting holo grid, a slow scanning sweep.
        public static void Background()
        {
            Ensure();
            float w = W, h = H;
            Fill(new Rect(0, 0, w, h), new Color(0.015f, 0.03f, 0.05f));
            Glow(new Rect(-w * 0.2f, -h * 0.4f, w * 1.0f, h * 1.3f), new Color(0.1f, 0.4f, 0.6f, 0.35f));
            Glow(new Rect(w * 0.55f, h * 0.3f, w * 0.7f, h * 1.0f), new Color(1f, 0.5f, 0.1f, 0.08f));
            float drift = T * 0.02f;
            GUI.DrawTextureWithTexCoords(new Rect(0, 0, w, h), _grid, new Rect(drift, drift * 0.5f, w / 64f, h / 64f));
            float sweep = (T * 0.12f % 1.3f - 0.15f) * h;
            Fill(new Rect(0, sweep, w, 1), new Color(Accent.r, Accent.g, Accent.b, 0.25f));
            Glow(new Rect(-w * 0.1f, sweep - 40, w * 1.2f, 80), new Color(Accent.r, Accent.g, Accent.b, 0.06f));
            Scanlines(0.7f);
            Vignette(new Color(0, 0, 0, 0.85f));
        }

        /// L-shaped brackets just outside each corner of a rect.
        public static void Brackets(Rect r, Color c, float len = 16, float th = 2, float pad = 5)
        {
            var o = new Rect(r.x - pad, r.y - pad, r.width + pad * 2, r.height + pad * 2);
            Fill(new Rect(o.x, o.y, len, th), c); Fill(new Rect(o.x, o.y, th, len), c);
            Fill(new Rect(o.xMax - len, o.y, len, th), c); Fill(new Rect(o.xMax - th, o.y, th, len), c);
            Fill(new Rect(o.x, o.yMax - th, len, th), c); Fill(new Rect(o.x, o.yMax - len, th, len), c);
            Fill(new Rect(o.xMax - len, o.yMax - th, len, th), c); Fill(new Rect(o.xMax - th, o.yMax - len, th, len), c);
        }

        /// A full holo window: chamfered glass, corner brackets, title bar with a tick strip and a
        /// slow scan line. Returns the content rect below the title.
        public static Rect Frame(Rect r, string title = null, string tag = null)
        {
            Ensure();
            Glow(new Rect(r.x - 60, r.y - 60, r.width + 120, r.height + 120), new Color(Accent.r, Accent.g, Accent.b, 0.07f));
            GUI.Box(r, GUIContent.none, _panel);
            Brackets(r, new Color(Accent.r, Accent.g, Accent.b, 0.55f + 0.3f * Pulse(2f)));
            float scan = r.y + (T * 0.35f % 1f) * r.height;
            Fill(new Rect(r.x + 6, scan, r.width - 12, 1), new Color(Accent.r, Accent.g, Accent.b, 0.07f));
            if (string.IsNullOrEmpty(title)) return new Rect(r.x + 24, r.y + 20, r.width - 48, r.height - 40);

            Fill(new Rect(r.x + 24, r.y + 18, 4, 30), Accent2);
            GlowText(new Rect(r.x + 38, r.y + 14, r.width - 76, 40), title, _header, Accent);
            if (!string.IsNullOrEmpty(tag)) GUI.Label(new Rect(r.x + 38, r.y + 16, r.width - 76, 36), tag, _smallRight);
            float ly = r.y + 58;
            Fill(new Rect(r.x + 24, ly, r.width - 48, 1), new Color(Accent.r, Accent.g, Accent.b, 0.35f));
            for (int i = 0; i < 6; i++) Fill(new Rect(r.xMax - 30 - i * 8, ly - 3, 4, 2), new Color(Accent.r, Accent.g, Accent.b, i == (int)(T * 4) % 6 ? 1f : 0.35f));
            return new Rect(r.x + 24, ly + 14, r.width - 48, r.yMax - ly - 30);
        }

        static readonly GUIContent _glowContent = new();

        /// Text with a soft halo behind it.
        public static void GlowText(Rect r, string text, GUIStyle style, Color glow, float spread = 1.5f)
        {
            var c = _glowContent; c.text = text;   // reused: one GUIContent per draw was garbage every frame
            var old = style.normal.textColor;
            style.normal.textColor = new Color(glow.r, glow.g, glow.b, 0.22f);
            GUI.Label(new Rect(r.x - spread, r.y, r.width, r.height), c, style);
            GUI.Label(new Rect(r.x + spread, r.y, r.width, r.height), c, style);
            GUI.Label(new Rect(r.x, r.y - spread, r.width, r.height), c, style);
            GUI.Label(new Rect(r.x, r.y + spread, r.width, r.height), c, style);
            style.normal.textColor = old;
            GUI.Label(r, c, style);
        }

        /// Text drawn in a given colour without mutating callers' styles permanently.
        public static void Text(Rect r, string text, GUIStyle style, Color color)
        {
            var old = style.normal.textColor;
            style.normal.textColor = color;
            GUI.Label(r, text, style);
            style.normal.textColor = old;
        }

        /// Classic thin bar (kept for older callers).
        public static void Bar(Rect r, float fill, Color c) => SegBar(r, fill, c, 0, 0f);

        /// Angled, segmented energy bar. skew slants the segments like a Halo shield meter.
        public static void SegBar(Rect r, float fill, Color c, int segments = 20, float skew = 0.6f)
        {
            fill = Mathf.Clamp01(fill);
            var oldM = GUI.matrix;
            if (skew != 0f)
            {
                var pivot = new Vector3(r.x, r.yMax, 0);
                var shear = Matrix4x4.identity; shear.m01 = -skew;
                GUI.matrix = oldM * Matrix4x4.Translate(pivot) * shear * Matrix4x4.Translate(-pivot);
            }
            Fill(r, new Color(0.02f, 0.05f, 0.08f, 0.75f));
            if (segments <= 0)
                Fill(new Rect(r.x, r.y, r.width * fill, r.height), c);
            else
            {
                float gap = 2f, sw = (r.width - gap * (segments - 1)) / segments;
                for (int i = 0; i < segments; i++)
                {
                    float x = r.x + i * (sw + gap);
                    float segFill = Mathf.Clamp01(fill * segments - i);
                    Fill(new Rect(x, r.y, sw, r.height), new Color(c.r, c.g, c.b, 0.12f));
                    if (segFill > 0) Fill(new Rect(x, r.y, sw * segFill, r.height), c);
                }
            }
            Fill(new Rect(r.x, r.yMax + 2, r.width, 1), new Color(c.r, c.g, c.b, 0.35f));
            GUI.matrix = oldM;
        }

        /// A keyboard key cap, e.g. [E].
        public static void KeyCap(Rect r, string key)
        {
            Ensure();
            GUI.Box(r, GUIContent.none, _card);
            Fill(new Rect(r.x, r.yMax - 2, r.width, 2), Accent);
            var s = new GUIStyle(_tinyCenter) { fontSize = 13, normal = { textColor = Color.white } };
            GUI.Label(r, key, s);
        }

        /// Background card for a HUD block (smaller, subtler than a Frame).
        public static void HudCard(Rect r)
        {
            Ensure();
            GUI.Box(r, GUIContent.none, _card);
        }

        public static Color TierColor(int tier) => tier switch
        {
            <= 1 => new Color(0.75f, 0.82f, 0.88f),
            2 => new Color(0.3f, 0.7f, 1f),
            3 => new Color(0.75f, 0.45f, 1f),
            _ => new Color(1f, 0.75f, 0.2f),
        };

        public static string TierName(int tier) => tier switch { <= 1 => "STANDARD", 2 => "ADVANCED", 3 => "ELITE", _ => "LEGENDARY" };

        /// True while the mouse is over r (for hover-only decorations).
        public static bool Hover(Rect r) => r.Contains(Event.current.mousePosition);
    }
}
