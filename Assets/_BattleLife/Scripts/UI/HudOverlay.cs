using System.Collections.Generic;
using System.Linq;
using BattleLife.BattleRoyale;
using BattleLife.Core;
using BattleLife.Player;
using BattleLife.Zombies;
using UnityEngine;
using UnityEngine.UIElements;

namespace BattleLife.UI
{
    /// <summary>UI Toolkit layer of the in-match HUD: minimap (top-left), the teleport cooldown ring
    /// around the crosshair and the zombies kill/credits feed. The rest of the HUD is GameHud (IMGUI).</summary>
    public class HudOverlay : MonoBehaviour
    {
        GameObject _player;
        Health _health;
        BlinkTeleport _tp;
        Combatant _me;
        UIDocument _doc;
        VisualElement _root, _feed;
        Minimap _map;
        CooldownRing _ring;
        Label _ringText;
        float _readyFlash;
        int _lastKills = -1, _lastMoney;
        readonly List<(VisualElement row, float until)> _feedItems = new();

        public static HudOverlay Create(Transform parent, GameObject player)
        {
            var lib = UiKit.Library;
            if (!lib || !lib.hud) { Debug.LogError("[UI] HUD UXML missing from UiLibrary"); return null; }
            var doc = UiKit.Spawn("HudOverlay", lib.hud, UiKit.HudOrder, parent);
            var h = doc.gameObject.AddComponent<HudOverlay>();
            h._doc = doc;
            h._player = player;
            h._health = player.GetComponent<Health>();
            h._tp = player.GetComponent<BlinkTeleport>();
            h._me = player.GetComponent<Combatant>();
            var r = doc.rootVisualElement;
            h._root = r.Q("hud-root");
            h._feed = r.Q("feed");
            h._ringText = r.Q<Label>("ring-text");
            h._map = new Minimap { pickingMode = PickingMode.Ignore };
            h._map.style.flexGrow = 1;
            r.Q("minimap-slot").Add(h._map);
            h._ring = new CooldownRing { pickingMode = PickingMode.Ignore };
            h._ring.style.flexGrow = 1;
            r.Q("ring-slot").Add(h._ring);
            return h;
        }

        /// Hidden while a full-screen menu is up.
        public void SetVisible(bool v) => UiKit.Show(_root, v);

        void Update()
        {
            if (!_player) return;
            bool dead = _health && _health.IsDead;

            // ---- minimap ----
            _map.Player = _player.transform;
            _map.Me = _me;
            _map.MarkDirtyRepaint();

            // ---- blink ring: fills while cooling down, flashes READY, then hides ----
            float cd = _tp ? _tp.CooldownRemaining : 0f;
            float total = _tp ? Mathf.Max(0.01f, _tp.settings.cooldown) : 1f;
            if (cd > 0) _readyFlash = 0.6f; else _readyFlash -= Time.deltaTime;
            bool showRing = !dead && (cd > 0 || _readyFlash > 0);
            UiKit.Show(_ring, showRing);
            UiKit.Show(_ringText, showRing);
            if (showRing)
            {
                _ring.Fill = 1f - cd / total;
                _ring.Ready = cd <= 0;
                _ring.MarkDirtyRepaint();
                _ringText.text = cd > 0 ? $"BLINK {cd:0.0}" : "BLINK READY";
            }

            // ---- zombies feed: one row per kill with the money it paid ----
            var zm = ZombiesMode.Instance;
            if (zm)
            {
                if (_lastKills >= 0 && zm.Kills > _lastKills)
                    AddFeed(ZombiesMode.FeedTitle(zm.LastKill), zm.Money - _lastMoney > 0 ? $"+${zm.Money - _lastMoney}" : "");
                _lastKills = zm.Kills; _lastMoney = zm.Money;
            }
            for (int i = _feedItems.Count - 1; i >= 0; i--)
            {
                float left = _feedItems[i].until - Time.time;
                _feedItems[i].row.style.opacity = Mathf.Clamp01(left);
                if (left <= 0) { _feedItems[i].row.RemoveFromHierarchy(); _feedItems.RemoveAt(i); }
            }
        }

        void AddFeed(string text, string money)
        {
            var row = new VisualElement { pickingMode = PickingMode.Ignore };
            row.AddToClassList("hud-feed__item");
            row.Add(UiKit.Text(text, "hud-feed__text"));
            if (!string.IsNullOrEmpty(money)) row.Add(UiKit.Text(money, "hud-feed__money"));
            _feed.Add(row);
            _feedItems.Add((row, Time.time + 4f));
            while (_feedItems.Count > 5) { _feedItems[0].row.RemoveFromHierarchy(); _feedItems.RemoveAt(0); }
        }
    }

    /// <summary>North-up minimap centred on the player: buildings, zone, zombies, team mates.</summary>
    public class Minimap : VisualElement
    {
        public Transform Player;
        public Combatant Me;
        public float RadiusMeters = 45f;
        static readonly Color Accent = new(0.37f, 0.82f, 1f);
        static readonly Color Warm = new(1f, 0.62f, 0.15f);
        readonly List<Vector3> _hostiles = new();
        float _scan;

        public Minimap() => generateVisualContent += Draw;

        void Draw(MeshGenerationContext ctx)
        {
            var size = layout.size;
            if (!Player || size.x < 4) return;
            var p = ctx.painter2D;
            var c = size / 2f;
            float ppm = size.x / (RadiusMeters * 2f);
            Vector3 me = Player.position;
            Vector2 ToMap(Vector3 w) => new(c.x + (w.x - me.x) * ppm, c.y - (w.z - me.z) * ppm);

            // backdrop + grid every 10 m
            p.fillColor = new Color(0.02f, 0.06f, 0.09f, 0.85f);
            p.BeginPath(); p.MoveTo(Vector2.zero); p.LineTo(new Vector2(size.x, 0)); p.LineTo(size); p.LineTo(new Vector2(0, size.y)); p.ClosePath(); p.Fill();
            p.strokeColor = new Color(Accent.r, Accent.g, Accent.b, 0.08f);
            p.lineWidth = 1;
            for (float g = Mathf.Floor((me.x - RadiusMeters) / 10f) * 10f; g < me.x + RadiusMeters; g += 10f)
            { float x = c.x + (g - me.x) * ppm; p.BeginPath(); p.MoveTo(new Vector2(x, 0)); p.LineTo(new Vector2(x, size.y)); p.Stroke(); }
            for (float g = Mathf.Floor((me.z - RadiusMeters) / 10f) * 10f; g < me.z + RadiusMeters; g += 10f)
            { float y = c.y - (g - me.z) * ppm; p.BeginPath(); p.MoveTo(new Vector2(0, y)); p.LineTo(new Vector2(size.x, y)); p.Stroke(); }

            // buildings
            p.fillColor = new Color(0.25f, 0.42f, 0.52f, 0.6f);
            foreach (var b in GrayboxBuilder.Buildings)
            {
                var a = ToMap(b.min); var d = ToMap(b.max);
                if (Mathf.Max(a.x, d.x) < 0 || Mathf.Min(a.x, d.x) > size.x || Mathf.Max(a.y, d.y) < 0 || Mathf.Min(a.y, d.y) > size.y) continue;
                p.BeginPath(); p.MoveTo(new Vector2(a.x, a.y)); p.LineTo(new Vector2(d.x, a.y)); p.LineTo(new Vector2(d.x, d.y)); p.LineTo(new Vector2(a.x, d.y)); p.ClosePath(); p.Fill();
            }

            // zone (Battle for Life)
            var bm = BattleMode.Instance;
            if (bm)
            {
                Circle(p, ToMap(new Vector3(bm.ZoneCenter.x, 0, bm.ZoneCenter.y)), bm.ZoneRadius * ppm, Accent, 2f);
                if (bm.NextZoneRadius > 0.5f) Circle(p, ToMap(new Vector3(bm.NextZoneCenter.x, 0, bm.NextZoneCenter.y)), bm.NextZoneRadius * ppm, new Color(1, 1, 1, 0.7f), 1.2f);
                p.fillColor = new Color(0.35f, 1f, 0.6f);
                foreach (var t in bm.Combatants)
                {
                    if (!t || t == Me || !Me || t.team != Me.team || t.Health.IsDead) continue;
                    Dot(p, ToMap(t.transform.position), 4f);
                }
            }

            // hostiles (refreshed 5x a second)
            if ((_scan -= Time.unscaledDeltaTime) <= 0)
            {
                _scan = 0.2f;
                _hostiles.Clear();
                _hostiles.AddRange(Object.FindObjectsByType<ZombieAI>().Where(z => z).Select(z => z.transform.position));
                _hostiles.AddRange(Object.FindObjectsByType<Network.NetZombie>().Where(z => z && !z.GetComponent<ZombieAI>()).Select(z => z.transform.position));
            }
            p.fillColor = new Color(1f, 0.3f, 0.34f);
            foreach (var h in _hostiles)
            {
                var m = ToMap(h);
                if (m.x < 0 || m.y < 0 || m.x > size.x || m.y > size.y) continue;
                Dot(p, m, 3f);
            }

            // player arrow, pointing where the player looks
            float yaw = Player.eulerAngles.y * Mathf.Deg2Rad;
            Vector2 Rot(Vector2 v) => new(c.x + v.x * Mathf.Cos(yaw) - v.y * Mathf.Sin(yaw), c.y + v.x * Mathf.Sin(yaw) + v.y * Mathf.Cos(yaw));
            p.fillColor = Warm;
            p.BeginPath(); p.MoveTo(Rot(new Vector2(0, -9))); p.LineTo(Rot(new Vector2(6, 6))); p.LineTo(Rot(new Vector2(0, 3))); p.LineTo(Rot(new Vector2(-6, 6))); p.ClosePath(); p.Fill();

            // north marker
            p.strokeColor = Warm; p.lineWidth = 2;
            p.BeginPath(); p.MoveTo(new Vector2(c.x - 5, 9)); p.LineTo(new Vector2(c.x, 3)); p.LineTo(new Vector2(c.x + 5, 9)); p.Stroke();
            // edge
            p.strokeColor = new Color(Accent.r, Accent.g, Accent.b, 0.35f); p.lineWidth = 1;
            p.BeginPath(); p.MoveTo(new Vector2(0.5f, 0.5f)); p.LineTo(new Vector2(size.x - 0.5f, 0.5f)); p.LineTo(new Vector2(size.x - 0.5f, size.y - 0.5f)); p.LineTo(new Vector2(0.5f, size.y - 0.5f)); p.ClosePath(); p.Stroke();
        }

        static void Dot(Painter2D p, Vector2 at, float r)
        {
            p.BeginPath(); p.Arc(at, r, 0, 360); p.Fill();
        }

        static void Circle(Painter2D p, Vector2 at, float r, Color col, float width)
        {
            if (r < 1) return;
            p.strokeColor = col; p.lineWidth = width;
            p.BeginPath(); p.Arc(at, r, 0, 360); p.ClosePath(); p.Stroke();
        }
    }

    /// <summary>Segmented arc around the crosshair showing the blink (double-Shift teleport) cooldown.</summary>
    public class CooldownRing : VisualElement
    {
        public float Fill;
        public bool Ready;
        const int Segments = 24;

        public CooldownRing() => generateVisualContent += Draw;

        void Draw(MeshGenerationContext ctx)
        {
            var size = layout.size;
            if (size.x < 4) return;
            var p = ctx.painter2D;
            var c = size / 2f;
            float r = Mathf.Min(c.x, c.y) - 4;
            float step = 360f / Segments, gap = 3f;
            p.lineWidth = Ready ? 4f : 3f;
            p.lineCap = LineCap.Butt;
            int lit = Mathf.FloorToInt(Mathf.Clamp01(Fill) * Segments + 0.001f);
            for (int i = 0; i < Segments; i++)
            {
                float a0 = -90f + i * step + gap / 2f, a1 = a0 + step - gap;
                p.strokeColor = i < lit
                    ? (Ready ? new Color(0.37f, 0.82f, 1f, 1f) : new Color(0.37f, 0.82f, 1f, 0.85f))
                    : new Color(0.37f, 0.82f, 1f, 0.15f);
                p.BeginPath(); p.Arc(c, r, a0, a1); p.Stroke();
            }
        }
    }
}
