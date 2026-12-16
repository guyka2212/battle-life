using BattleLife.Core;
using UnityEngine;
using UnityEngine.TextCore.Text;
using UnityEngine.UIElements;

namespace BattleLife.UI
{
    /// <summary>Runtime plumbing for the UI Toolkit screens: loads the <see cref="UiLibrary"/>, owns one
    /// shared panel scaled like the IMGUI screens (1080p design, never below 0.8 at 720p, times the
    /// player's UI scale), applies the Bahnschrift font and paints the chamfered holo panels.</summary>
    public static class UiKit
    {
        // Sort orders: higher draws on top.
        public const int HudOrder = 0, MenuOrder = 10, SettingsOrder = 20, DebugOrder = 30, PopupOrder = 100;

        static UiLibrary _lib;
        static PanelSettings _panel;
        static FontAsset _font;
        static bool _fontTried;

        public static UiLibrary Library => _lib ? _lib : _lib = Resources.Load<UiLibrary>("UI/UiLibrary");

        /// Scale used by both UI Toolkit and IMGUI (see UiStyle.BeginScaled).
        public static float Scale => GameSettings.UiPixelScale(Screen.height, GameSettings.UiScale);

        public static PanelSettings Panel
        {
            get
            {
                if (_panel) return _panel;
                var src = Library ? Library.panelSettings : null;
                // A runtime copy so scaling at play time never dirties the asset.
                _panel = src ? Object.Instantiate(src) : ScriptableObject.CreateInstance<PanelSettings>();
                _panel.name = "BattleLifePanel (runtime)";
                _panel.hideFlags = HideFlags.HideAndDontSave;
                _panel.scaleMode = PanelScaleMode.ConstantPixelSize;
                _panel.scale = Scale;
                var go = new GameObject("UiKitScaler") { hideFlags = HideFlags.HideAndDontSave };
                Object.DontDestroyOnLoad(go);
                go.AddComponent<Scaler>();
                return _panel;
            }
        }

        class Scaler : MonoBehaviour
        {
            void LateUpdate()
            {
                if (!_panel) { Destroy(gameObject); return; }
                float s = Scale;
                if (!Mathf.Approximately(_panel.scale, s)) _panel.scale = s;
            }
        }

        static FontAsset Font
        {
            get
            {
                if (_fontTried) return _font;
                _fontTried = true;
                foreach (var family in new[] { "Bahnschrift", "Segoe UI", "Arial" })
                {
                    try { _font = FontAsset.CreateFontAsset(family, "Regular"); } catch { _font = null; }
                    if (_font) { _font.hideFlags = HideFlags.HideAndDontSave; break; }
                }
                return _font;
            }
        }

        /// Creates a GameObject with a UIDocument showing <paramref name="tree"/> on the shared panel.
        public static UIDocument Spawn(string name, VisualTreeAsset tree, int sortOrder, Transform parent = null)
        {
            var spawned = SpawnInternal(name, tree, sortOrder, parent);
            if (spawned) Audio.UiSounds.Attach(spawned.rootVisualElement);   // hover / click on every button
            return spawned;
        }

        static UIDocument SpawnInternal(string name, VisualTreeAsset tree, int sortOrder, Transform parent)
        {
            var go = new GameObject(name);
            go.SetActive(false);
            if (parent) go.transform.SetParent(parent, false);
            var doc = go.AddComponent<UIDocument>();
            doc.panelSettings = Panel;
            doc.visualTreeAsset = tree;
            doc.sortingOrder = sortOrder;
            go.SetActive(true);
            Prepare(doc.rootVisualElement);
            return doc;
        }

        /// Font, full-screen root that lets clicks through, and chamfer painting for the whole tree.
        public static void Prepare(VisualElement root)
        {
            if (root == null) return;
            if (Font) root.style.unityFontDefinition = FontDefinition.FromSDFFont(Font);
            root.style.position = Position.Absolute;
            root.style.left = 0; root.style.top = 0; root.style.right = 0; root.style.bottom = 0;
            root.pickingMode = PickingMode.Ignore;
            Decorate(root);
        }

        public static void Decorate(VisualElement root)
        {
            root.Query(className: "bl-chamfer").ForEach(Chamfer.Attach);
            root.Query(className: "bl-brackets").ForEach(Brackets.Attach);
        }

        public static void Show(VisualElement e, bool show) { if (e != null) e.style.display = show ? DisplayStyle.Flex : DisplayStyle.None; }

        /// Small helper for code-built rows: a label with classes.
        public static Label Text(string text, params string[] classes)
        {
            var l = new Label(text);
            foreach (var c in classes) l.AddToClassList(c);
            return l;
        }
    }

    /// <summary>Paints a Halo-style panel: top-left and bottom-right corners cut, an edge line and an
    /// optional accent bar down the left side. Colours come from the --chamfer-* USS properties, so
    /// :hover / :active / :disabled restyle it like any other property.</summary>
    public static class Chamfer
    {
        static readonly CustomStyleProperty<Color> FillP = new("--chamfer-fill");
        static readonly CustomStyleProperty<Color> EdgeP = new("--chamfer-edge");
        static readonly CustomStyleProperty<Color> BarP = new("--chamfer-bar");
        static readonly CustomStyleProperty<float> CutP = new("--chamfer-cut");

        class State { public Color fill = new(0.02f, 0.05f, 0.08f, 0.93f), edge = new(0.37f, 0.82f, 1f, 0.75f), bar = Color.clear; public float cut = 16; }

        public static void Attach(VisualElement ve)
        {
            if (ve.userData is State) return;
            var s = new State();
            ve.userData = s;
            ve.RegisterCallback<CustomStyleResolvedEvent>(e =>
            {
                var cs = e.customStyle;
                if (cs.TryGetValue(FillP, out var f)) s.fill = f;
                if (cs.TryGetValue(EdgeP, out var g)) s.edge = g;
                if (cs.TryGetValue(BarP, out var b)) s.bar = b;
                if (cs.TryGetValue(CutP, out var c)) s.cut = c;
                ve.MarkDirtyRepaint();
            });
            ve.RegisterCallback<GeometryChangedEvent>(_ => ve.MarkDirtyRepaint());
            // Prepend so the panel is painted before the element's own content (a Button's text).
            System.Action<MeshGenerationContext> paint = ctx => Draw(ctx, ve.layout.size, s);
            ve.generateVisualContent = paint + ve.generateVisualContent;
        }

        static void Draw(MeshGenerationContext ctx, Vector2 size, State s)
        {
            float w = size.x, h = size.y;
            if (w < 2 || h < 2) return;
            float cut = Mathf.Min(s.cut, Mathf.Min(w, h) * 0.45f);
            var p = ctx.painter2D;
            void Shape()
            {
                p.BeginPath();
                p.MoveTo(new Vector2(cut, 0)); p.LineTo(new Vector2(w, 0)); p.LineTo(new Vector2(w, h - cut));
                p.LineTo(new Vector2(w - cut, h)); p.LineTo(new Vector2(0, h)); p.LineTo(new Vector2(0, cut));
                p.ClosePath();
            }
            if (s.fill.a > 0) { p.fillColor = s.fill; Shape(); p.Fill(); }
            if (s.bar.a > 0)
            {
                p.fillColor = s.bar;
                p.BeginPath();
                p.MoveTo(new Vector2(3, cut + 3)); p.LineTo(new Vector2(6, cut + 3)); p.LineTo(new Vector2(6, h - 5)); p.LineTo(new Vector2(3, h - 5));
                p.ClosePath(); p.Fill();
            }
            if (s.edge.a > 0) { p.strokeColor = s.edge; p.lineWidth = 1.5f; Shape(); p.Stroke(); }
        }
    }

    /// <summary>L-shaped corner brackets just outside an element (the Halo menu frame accent).</summary>
    public static class Brackets
    {
        public static void Attach(VisualElement ve)
        {
            ve.RegisterCallback<GeometryChangedEvent>(_ => ve.MarkDirtyRepaint());
            ve.generateVisualContent += ctx =>
            {
                var r = ve.layout;
                float pad = 6, len = 20, w = r.width, h = r.height;
                var p = ctx.painter2D;
                p.strokeColor = new Color(0.37f, 0.82f, 1f, 0.7f);
                p.lineWidth = 2;
                void L(Vector2 a, Vector2 b, Vector2 c) { p.BeginPath(); p.MoveTo(a); p.LineTo(b); p.LineTo(c); p.Stroke(); }
                L(new(-pad, -pad + len), new(-pad, -pad), new(-pad + len, -pad));
                L(new(w + pad - len, -pad), new(w + pad, -pad), new(w + pad, -pad + len));
                L(new(-pad, h + pad - len), new(-pad, h + pad), new(-pad + len, h + pad));
                L(new(w + pad - len, h + pad), new(w + pad, h + pad), new(w + pad, h + pad - len));
            };
        }
    }
}
