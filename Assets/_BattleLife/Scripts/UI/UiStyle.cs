using UnityEngine;

namespace BattleLife.Core
{
    /// <summary>Shared IMGUI look for the graybox phase (Halo-like cyan on dark). ud will replace these
    /// screens with UI Toolkit; keep gameplay logic out of here.</summary>
    public static class UiStyle
    {
        public static readonly Color Accent = new(0.25f, 0.75f, 1f);
        static GUIStyle _panel, _title, _body, _bodyCenter, _button, _small, _big;
        static Texture2D _dark, _dim, _accentTex, _buttonTex, _buttonHover;

        static Texture2D Tex(Color c) { var t = new Texture2D(1, 1); t.SetPixel(0, 0, c); t.Apply(); return t; }

        static void Ensure()
        {
            if (_panel != null) return;
            _dark = Tex(new Color(0.04f, 0.07f, 0.1f, 0.92f));
            _dim = Tex(new Color(0, 0, 0, 0.55f));
            _accentTex = Tex(Accent);
            _buttonTex = Tex(new Color(0.08f, 0.2f, 0.3f, 0.95f));
            _buttonHover = Tex(new Color(0.12f, 0.45f, 0.65f, 1f));
            _panel = new GUIStyle(GUI.skin.box) { normal = { background = _dark }, border = new RectOffset(2, 2, 2, 2) };
            _title = new GUIStyle(GUI.skin.label) { fontSize = 34, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter, normal = { textColor = Accent } };
            _body = new GUIStyle(GUI.skin.label) { fontSize = 16, normal = { textColor = Color.white }, wordWrap = true };
            _bodyCenter = new GUIStyle(_body) { fontSize = 19, alignment = TextAnchor.MiddleCenter };
            _small = new GUIStyle(_body) { fontSize = 13, wordWrap = false, normal = { textColor = new Color(0.85f, 0.95f, 1f) } };
            _big = new GUIStyle(_body) { fontSize = 28, fontStyle = FontStyle.Bold, wordWrap = false };
            _button = new GUIStyle(GUI.skin.button)
            {
                fontSize = 17, fontStyle = FontStyle.Bold,
                normal = { background = _buttonTex, textColor = Color.white },
                hover = { background = _buttonHover, textColor = Color.white },
                active = { background = _accentTex, textColor = Color.black }
            };
        }

        public static GUIStyle Panel { get { Ensure(); return _panel; } }
        public static GUIStyle Title { get { Ensure(); return _title; } }
        public static GUIStyle Body { get { Ensure(); return _body; } }
        public static GUIStyle BodyCenter { get { Ensure(); return _bodyCenter; } }
        public static GUIStyle Small { get { Ensure(); return _small; } }
        public static GUIStyle Big { get { Ensure(); return _big; } }
        public static GUIStyle Button { get { Ensure(); return _button; } }
        public static Texture2D AccentTex { get { Ensure(); return _accentTex; } }

        public static void Dim() { Ensure(); GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _dim); }
        public static Rect CenterRect(float w, float h) => new((Screen.width - w) / 2f, (Screen.height - h) / 2f, w, h);
        public static void Bar(Rect r, float fill, Color c)
        {
            Ensure();
            GUI.DrawTexture(r, _dark);
            var old = GUI.color; GUI.color = c;
            GUI.DrawTexture(new Rect(r.x, r.y, r.width * Mathf.Clamp01(fill), r.height), Texture2D.whiteTexture);
            GUI.color = old;
        }
    }
}
