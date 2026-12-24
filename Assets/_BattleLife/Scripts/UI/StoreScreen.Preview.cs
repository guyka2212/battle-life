using System.Collections.Generic;
using System.Linq;
using BattleLife.Backend;
using BattleLife.Core;
using BattleLife.Weapons;
using UnityEngine;

namespace BattleLife.UI
{
    /// <summary>The Shop's item page: a big turning model (or picture), the item's facts and the one thing the
    /// player can do with it, and a strip to browse the rest of the tab. Selecting never spends anything:
    /// BUY only opens the question in <see cref="DrawConfirm"/>.</summary>
    public partial class StoreScreen
    {
        /// One selectable item of the current tab.
        public class Entry
        {
            public string Id, Kind, Name, Rarity;
            public ShopItem Shop;
            public FightPassTier Tier;
        }

        /// Everything the page prints, made once per selection or profile change (drawing allocates nothing).
        class Page
        {
            public PreviewSubject subject;
            public ItemAction action;
            public string title, rarity, kind, status, price, note, tier;
            public GunStat[] stats;
        }

        readonly List<Entry> _entries = new();
        readonly BuyConfirm _confirm = new();
        ItemPreviewStage _stage;
        int _selected = -1;
        Page _page;
        bool _hasModel;
        static GUIStyle _lit;

        public ItemPreviewStage Stage => _stage;
        public BuyConfirm Confirm => _confirm;
        public string SelectedId => _selected >= 0 ? _entries[_selected].Id : null;
        public IReadOnlyList<Entry> Entries => _entries;

        /// The items of the current tab in the order the grid shows them.
        void CollectEntries()
        {
            _entries.Clear();
            if (!Loaded) return;
            switch (Current)
            {
                case Tab.Shop:
                    foreach (var i in _shop.GroupBy(i => i.Kind).OrderBy(g => KindOrder(g.Key)).SelectMany(g => g))
                        _entries.Add(new Entry { Id = i.Id, Kind = i.Kind, Name = Weapons.DualPistol.DisplayName(i.Id, i.Name), Rarity = i.Rarity });
                    break;
                case Tab.FightPass:
                    if (_pass != null)
                        foreach (var t in _pass.Tiers) _entries.Add(new Entry { Id = t.ItemId, Kind = t.Kind, Name = t.ItemName, Rarity = t.Rarity });
                    break;
                case Tab.Locker:
                    foreach (var x in _profile.OwnedItemIds.Select(id => (id, info: Describe(id))).GroupBy(x => x.info.kind).OrderBy(g => KindOrder(g.Key)).SelectMany(g => g))
                        _entries.Add(new Entry { Id = x.id, Kind = x.info.kind, Name = x.info.name, Rarity = x.info.rarity });
                    break;
            }
            foreach (var e in _entries)
            {
                e.Shop = _shop.FirstOrDefault(i => i.Id == e.Id);
                e.Tier = _pass?.Tiers.FirstOrDefault(t => t.ItemId == e.Id);
            }
        }

        /// Opens the item page (or moves it to another item). Never buys, claims or equips.
        public void Select(string id)
        {
            Confirm.Cancel();                              // a question about another item must not stay open
            CollectEntries();
            SelectIndex(_entries.FindIndex(e => e.Id == id));
        }

        void SelectIndex(int index)
        {
            if (index < 0 || index >= _entries.Count) return;
            _selected = index;
            BuildPage();
            _hasModel = _page.subject.Kind != PreviewKind.Picture;
            if (_hasModel)
            {
                if (!_stage) _stage = ItemPreviewStage.Create();
                _hasModel = _stage.Show(_page.subject);
            }
            if (!_hasModel) CloseStage();
        }

        /// Back to the grid; frees the stage and its texture.
        public void ClosePreview()
        {
            _selected = -1;
            _page = null;
            CloseStage();
        }

        void CloseStage()
        {
            if (_stage) _stage.Close();
            _stage = null;
        }

        /// After a refresh: same item, new facts, and the view left as the player turned it.
        void RefreshPage()
        {
            if (_selected < 0) return;
            var id = SelectedId;
            CollectEntries();
            _selected = _entries.FindIndex(e => e.Id == id);
            if (_selected < 0) ClosePreview(); else BuildPage();
        }

        void BuildPage()
        {
            var e = _entries[_selected];
            var p = new Page
            {
                subject = PreviewSubject.For(e.Kind, e.Id),
                action = ItemActions.Resolve(e.Id, e.Kind, _profile, e.Shop, e.Tier, out var status),
                status = status,
                title = e.Name.ToUpperInvariant(),
                rarity = e.Rarity.ToUpperInvariant(),
                kind = KindSingle(e.Kind),
                price = e.Shop != null && !_profile.OwnedItemIds.Contains(e.Id) ? "$ " + e.Shop.Price.ToString("N0") : null,
                tier = e.Tier == null ? null : e.Tier.Unlocked ? "FIGHT PASS TIER " + e.Tier.Tier : $"FIGHT PASS TIER {e.Tier.Tier}   -   {e.Tier.XpRequired - _pass.Xp:N0} XP TO GO",
            };
            p.stats = e.Kind == "weapon" ? GunStat.For(e.Id) : System.Array.Empty<GunStat>();
            var gun = p.subject.WeaponId != null ? WeaponCatalog.Get(p.subject.WeaponId) : null;
            p.note = e.Kind switch
            {
                "weapon" when gun != null => (gun.automatic ? "Fully automatic." : "One shot per click.") + (StartingGun.IsShopGun(e.Id) ? " Own it to start Zombies with it." : " You always carry it."),
                "weapon_skin" when gun != null => "A look for the " + gun.name + ". It does not change the gun's numbers.",
                "character_skin" => "A look for your soldier, in the lobby and in matches.",
                "teleport_effect" => "The ring you leave and arrive in when you blink.",
                _ => "",
            };
            _page = p;
        }

        static string KindSingle(string k) => k switch
        {
            "character_skin" => "CHARACTER SKIN", "weapon" => "WEAPON", "weapon_skin" => "WEAPON SKIN",
            "teleport_effect" => "TELEPORT EFFECT", "banner" => "BANNER", _ => "ITEM",
        };

        // ------------------------------------------------------------------ drawing

        void DrawPreview(Rect body)
        {
            var e = _entries[_selected];
            var rc = RarityColor(e.Rarity);
            const float infoW = 400, stripH = 78, gap = 14;
            var view = new Rect(body.x, body.y, body.width - infoW - gap, body.height - stripH - gap);
            var info = new Rect(view.xMax + gap, body.y, infoW, view.height);

            // ---- arrow keys browse ----
            var ev = Event.current;
            if (GUI.enabled && ev.type == EventType.KeyDown && ev.keyCode is KeyCode.LeftArrow or KeyCode.RightArrow)
            {
                int step = ev.keyCode == KeyCode.LeftArrow ? -1 : 1;
                ev.Use();
                SelectIndex((_selected + step + _entries.Count) % _entries.Count);
                return;
            }

            // ---- the item ----
            int go = -1;
            bool close = false;
            if (_hasModel && _stage) _stage.Draw(view);
            else
            {
                UiStyle.Fill(view, new Color(0.012f, 0.028f, 0.045f, 1f));
                UiStyle.Glow(new Rect(view.center.x - view.height * 0.6f, view.y, view.height * 1.2f, view.height), new Color(rc.r, rc.g, rc.b, 0.16f));
                var tex = Icon(e.Id);
                if (tex) UiPicture.Draw(tex, new Rect(view.x + 70, view.y + 40, view.width - 140, view.height - 80), false);
            }
            UiStyle.Fill(new Rect(view.x, view.y, view.width, 3), rc);
            UiStyle.Brackets(view, new Color(UiStyle.Accent.r, UiStyle.Accent.g, UiStyle.Accent.b, 0.5f), 18, 2, 3);
            if (_hasModel) UiStyle.Text(new Rect(view.xMax - 400, view.y + 23, 390, 20), "DRAG TO ROTATE     SCROLL TO ZOOM     ARROW KEYS TO BROWSE", UiStyle.TinyCenter, UiStyle.Muted);
            if (GUI.Button(new Rect(view.x + 14, view.y + 14, 150, 38), "<  ALL ITEMS", UiStyle.Button)) close = true;
            if (_entries.Count > 1)
            {
                if (GUI.Button(new Rect(view.x + 14, view.center.y - 36, 44, 72), "<", UiStyle.Button)) go = (_selected - 1 + _entries.Count) % _entries.Count;
                if (GUI.Button(new Rect(view.xMax - 58, view.center.y - 36, 44, 72), ">", UiStyle.Button)) go = (_selected + 1) % _entries.Count;
            }
            if (_hasModel && _stage) _stage.HandleInput(view);

            DrawInfo(info, rc);

            // ---- browse strip ----
            float tg = 8, tw = Mathf.Min(120, (body.width - tg * (_entries.Count - 1)) / _entries.Count);
            float x = body.x + (body.width - (tw + tg) * _entries.Count + tg) / 2f;
            for (int i = 0; i < _entries.Count; i++, x += tw + tg)
            {
                var r = new Rect(x, body.yMax - stripH, tw, stripH);
                var ic = RarityColor(_entries[i].Rarity);
                UiStyle.HudCard(r);
                UiStyle.Fill(new Rect(r.x, r.yMax - 3, r.width, 3), i == _selected ? ic : new Color(ic.r, ic.g, ic.b, 0.35f));
                var tex = Icon(_entries[i].Id);
                if (tex) UiPicture.Draw(tex, new Rect(r.x + 5, r.y + 5, r.width - 10, r.height - 12), false);
                if (i == _selected) UiStyle.Brackets(r, UiStyle.Accent, 12, 2, 1);
                else if (GUI.enabled && UiStyle.Hover(r)) UiStyle.Fill(r, new Color(UiStyle.Accent.r, UiStyle.Accent.g, UiStyle.Accent.b, 0.12f));
                if (GUI.Button(r, GUIContent.none, GUIStyle.none) && i != _selected) go = i;
            }
            if (close) ClosePreview();
            else if (go >= 0) SelectIndex(go);
        }

        void DrawInfo(Rect r, Color rc)
        {
            var p = _page;
            UiStyle.HudCard(r);
            UiStyle.Fill(new Rect(r.x, r.y, r.width, 3), rc);
            float x = r.x + 24, w = r.width - 48, y = r.y + 22;
            GUI.Label(new Rect(x, y, w, 18), p.kind, UiStyle.Tiny); y += 20;
            UiStyle.GlowText(new Rect(x, y, w, 42), p.title, UiStyle.Big, rc); y += 46;
            UiStyle.Fill(new Rect(x, y + 3, 10, 10), rc);
            UiStyle.Text(new Rect(x + 18, y - 2, w, 20), p.rarity, HudStyles.Derive(UiStyle.Tiny, TextAnchor.MiddleLeft, 14), rc); y += 32;
            if (p.tier != null) { UiStyle.Text(new Rect(x, y, w, 20), p.tier, HudStyles.Derive(UiStyle.Tiny, TextAnchor.MiddleLeft, 13), UiStyle.Accent2); y += 28; }
            UiStyle.Fill(new Rect(x, y, w, 1), new Color(UiStyle.Accent.r, UiStyle.Accent.g, UiStyle.Accent.b, 0.3f)); y += 18;
            for (int i = 0; i < p.stats.Length; i++)
            {
                GUI.Label(new Rect(x, y, w, 22), p.stats[i].Label, HudStyles.Derive(UiStyle.Tiny, TextAnchor.MiddleLeft, 13));
                UiStyle.Text(new Rect(x, y - 3, w, 26), p.stats[i].Value, HudStyles.Derive(UiStyle.Body, TextAnchor.MiddleRight, 20), Color.white);
                UiStyle.SegBar(new Rect(x + 6, y + 28, w - 6, 9), p.stats[i].Fill, UiStyle.Accent, 20);
                y += 58;
            }
            GUI.Label(new Rect(x, y, w, 70), p.note, UiStyle.Body);

            // ---- price and the action, at the bottom ----
            var btn = new Rect(x, r.yMax - 76, w, 54);
            if (p.price != null)
            {
                GUI.Label(new Rect(x, btn.y - 58, w, 16), "PRICE", UiStyle.Tiny);
                UiStyle.Text(new Rect(x, btn.y - 44, w, 40), p.price, UiStyle.Big, UiStyle.Accent2);
            }
            DrawAction(btn, p);
        }

        void DrawAction(Rect btn, Page p)
        {
            var e = _entries[_selected];
            switch (p.action)
            {
                case ItemAction.Buy:
                    if (GUI.Button(btn, "BUY", UiStyle.Button)) AskToBuy(e.Shop);
                    return;
                case ItemAction.CannotAfford:
                    var old = GUI.enabled; GUI.enabled = false;
                    GUI.Button(btn, p.status, UiStyle.Button);
                    GUI.enabled = old;
                    return;
                case ItemAction.Claim:
                    if (GUI.Button(btn, "CLAIM", UiStyle.Button)) { int tier = e.Tier.Tier; Run(() => BackendService.ClaimFightPassTier(tier)); }
                    return;
                case ItemAction.EquipSkin:
                    if (GUI.Button(btn, "EQUIP", UiStyle.Button)) { var id = e.Id; Run(() => BackendService.EquipSkin(id)); }
                    return;
                case ItemAction.EquipWeaponSkin:
                case ItemAction.RemoveWeaponSkin:
                    bool on = p.action == ItemAction.RemoveWeaponSkin;
                    if (on) UiStyle.Text(new Rect(btn.x, btn.y - 28, btn.width, 22), p.status, HudStyles.Derive(UiStyle.TinyCenter, TextAnchor.MiddleCenter, 14), UiStyle.Good);
                    if (GUI.Button(btn, on ? "REMOVE" : "EQUIP", UiStyle.Button))
                    {
                        WeaponSkinLoadout.Equip(WeaponSkinSet.Load().ItemFor(e.Id).mesh, on ? null : e.Id);
                        BuildPage();
                    }
                    return;
                case ItemAction.SetStartGun:
                    if (GUI.Button(btn, "SET AS ZOMBIES START GUN", UiStyle.Button)) { StartingGun.SetChoice(e.Id); BuildPage(); }
                    return;
                default:
                    bool good = _profile.OwnedItemIds.Contains(e.Id);
                    UiStyle.Fill(btn, good ? new Color(UiStyle.Good.r, UiStyle.Good.g, UiStyle.Good.b, 0.1f) : new Color(1, 1, 1, 0.05f));
                    UiStyle.Text(btn, p.status, HudStyles.Derive(UiStyle.TinyCenter, TextAnchor.MiddleCenter, 15), good ? UiStyle.Good : UiStyle.Muted);
                    return;
            }
        }

        // ------------------------------------------------------------------ buying

        void AskToBuy(ShopItem item)
        {
            if (_busy) return;
            _confirm.Ask(item, _profile, Time.unscaledTime);
        }

        /// "Buy X for $Y?" Esc, Enter and the highlighted button all mean no.
        void DrawConfirm()
        {
            var ev = Event.current;
            if (ev.type == EventType.KeyDown && ev.keyCode is KeyCode.Escape or KeyCode.Return or KeyCode.KeypadEnter)
            { _confirm.Cancel(); ev.Use(); return; }

            UiStyle.Dim();
            var c = UiStyle.Frame(UiStyle.CenterRect(560, 330), "CONFIRM PURCHASE");
            GUI.Label(new Rect(c.x, c.y + 2, c.width, 56), _confirm.Question, HudStyles.Derive(UiStyle.BodyCenter, TextAnchor.MiddleCenter, 22));
            Row(c.y + 70, "BALANCE NOW", _confirm.BalanceText, UiStyle.Ink);
            Row(c.y + 104, "BALANCE AFTER", _confirm.AfterText, UiStyle.Accent2);

            float bw = (c.width - 16) / 2f, by = c.yMax - 62;
            var no = new Rect(c.x, by, bw, 54);
            var yes = new Rect(c.x + bw + 16, by, bw, 54);
            bool old = GUI.enabled;
            GUI.enabled = !_confirm.Running;
            _lit ??= new GUIStyle(UiStyle.Button) { normal = UiStyle.Button.onNormal };   // the safe choice stands out
            if (GUI.Button(no, "CANCEL", _lit)) _confirm.Cancel();
            UiStyle.Brackets(no, UiStyle.Accent, 12, 2, 3);
            GUI.enabled = _confirm.Armed(Time.unscaledTime);   // greyed for the moment a double click would hit it
            if (GUI.Button(yes, _confirm.Running ? "BUYING..." : "BUY", UiStyle.Button) && !_busy && _confirm.Confirm(Time.unscaledTime, out var id))
                Run(() => BackendService.BuyItem(id), _confirm.Finish);
            GUI.enabled = old;

            void Row(float y, string label, string value, Color col)
            {
                GUI.Label(new Rect(c.x + 40, y, 240, 28), label, HudStyles.Derive(UiStyle.Tiny, TextAnchor.MiddleLeft, 14));
                UiStyle.Text(new Rect(c.x, y, c.width - 40, 28), value, HudStyles.Derive(UiStyle.Body, TextAnchor.MiddleRight, 20), col);
                UiStyle.Fill(new Rect(c.x + 40, y + 30, c.width - 80, 1), new Color(UiStyle.Accent.r, UiStyle.Accent.g, UiStyle.Accent.b, 0.15f));
            }
        }
    }
}
