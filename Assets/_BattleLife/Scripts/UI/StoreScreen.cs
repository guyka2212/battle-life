using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using BattleLife.Backend;
using BattleLife.Core;
using UnityEngine;

namespace BattleLife.UI
{
    /// <summary>Main-menu Shop, Fight Pass and Locker. Everything shown comes from the server
    /// (or from <see cref="PreviewStore"/> when preview is switched on); the screen never decides
    /// prices, ownership or unlocks itself.</summary>
    public partial class StoreScreen
    {
        public enum Tab { Shop, FightPass, Locker }
        static readonly Tab[] Tabs = { Tab.Shop, Tab.FightPass, Tab.Locker };
        public Tab Current = Tab.Shop;

        Profile _profile;
        List<ShopItem> _shop;
        FightPass _pass;
        string _error, _toast;
        bool _toastGood;
        float _toastUntil;
        bool _loading, _busy;
        string _moneyText = "", _xpText = "";
        Vector2 _scroll;
        readonly Dictionary<string, Texture2D> _icons = new();

        public bool Loaded => _profile != null && _shop != null;

        public void Open(Tab tab)
        {
            Current = tab;
            _scroll = Vector2.zero;
            Leave();
            _ = Refresh();
        }

        /// Nothing left running behind another screen: no question, no preview stage.
        void Leave()
        {
            _confirm.Cancel();
            ClosePreview();
        }

        public async Task Refresh()
        {
            if (_loading) return;
            _loading = true;
            _error = null;
            try
            {
                var profile = BackendService.GetProfile();
                var shop = BackendService.GetShop();
                var pass = BackendService.GetFightPass();
                _profile = await profile;
                _shop = await shop;
                _pass = await pass;
                Network.NetBootstrap.SetLocalSkin(_profile.EquippedSkin);
                _moneyText = "$ " + _profile.Money.ToString("N0");
                _xpText = _profile.FightPassXp.ToString("N0");
                RefreshPage();
            }
            catch (Exception e)
            {
                _error = Friendly(e);
                Debug.LogWarning("[Store] " + e.Message);
            }
            finally { _loading = false; }
        }

        static string Friendly(Exception e)
        {
            var m = e.Message ?? "";
            if (m.Contains("Module could not be found") || m.Contains("NotFound")) return "The game server isn't deployed yet (Cloud Code module missing).";
            if (m.Contains("offline") || e is InvalidOperationException) return "Can't reach Unity services. Check the internet connection and the project link.";
            return "Server error: " + m;
        }

        async void Run(Func<Task<BuyResult>> action, Action done = null)
        {
            if (_busy) { done?.Invoke(); return; }
            _busy = true;
            try
            {
                var r = await action();
                Toast(r.Message, r.Success);
                await Refresh();
            }
            catch (Exception e) { Toast(Friendly(e), false); }
            finally { _busy = false; done?.Invoke(); }
        }

        void Toast(string text, bool good)
        {
            _toast = (text ?? "").ToUpperInvariant(); _toastGood = good; _toastUntil = Time.unscaledTime + 3f;
        }

        // ------------------------------------------------------------------ drawing

        /// Draws the whole screen. Returns true when the player asked to go back.
        public bool Draw()
        {
            float w = UiStyle.W, h = UiStyle.H;
            UiStyle.Background();
            // Esc steps back one level at a time: question, item page, shop.
            bool esc = !_confirm.Open && Event.current.type == EventType.KeyDown && Event.current.keyCode == KeyCode.Escape;
            bool back = false;
            GUI.enabled = !_confirm.Open;

            float pad = Mathf.Max(32, w * 0.04f);
            // ---- top bar: back, tabs, wallet ----
            if (GUI.Button(new Rect(pad, 28, 110, 40), "<  BACK", UiStyle.Button)) back = true;
            float tx = pad + 130;
            foreach (Tab t in Tabs)
            {
                var label = t switch { Tab.Shop => "SHOP", Tab.FightPass => "FIGHT PASS", _ => "LOCKER" };
                if (GUI.Toggle(new Rect(tx, 28, 170, 40), Current == t, label, UiStyle.Button) && Current != t) { Leave(); Current = t; _scroll = Vector2.zero; }
                tx += 180;
            }
            if (_profile != null)
            {
                var wallet = new Rect(w - pad - 360, 24, 360, 48);
                UiStyle.HudCard(wallet);
                GUI.Label(new Rect(wallet.x + 16, wallet.y + 4, 160, 16), "CREDITS", UiStyle.Tiny);
                UiStyle.Text(new Rect(wallet.x + 16, wallet.y + 18, 170, 28), _moneyText, UiStyle.Body, UiStyle.Accent2);
                GUI.Label(new Rect(wallet.x + 190, wallet.y + 4, 160, 16), "FIGHT PASS XP", UiStyle.Tiny);
                UiStyle.Text(new Rect(wallet.x + 190, wallet.y + 18, 160, 28), _xpText, UiStyle.Body, UiStyle.Accent);
            }
            UiStyle.Fill(new Rect(pad, 84, w - pad * 2, 1), new Color(UiStyle.Accent.r, UiStyle.Accent.g, UiStyle.Accent.b, 0.35f));

            var body = new Rect(pad, 100, w - pad * 2, h - 100 - 50);
            if (_error != null && !Loaded) DrawError(body);
            else if (!Loaded) GUI.Label(new Rect(body.x, body.y + 20, body.width, 30), "Loading" + new string('.', 1 + (int)(Time.unscaledTime * 3) % 3), UiStyle.Body);
            else
            {
                GUI.enabled = !_busy && !_confirm.Open;
                if (_selected >= 0) DrawPreview(body);
                else switch (Current)
                {
                    case Tab.Shop: DrawShop(body); break;
                    case Tab.FightPass: DrawPass(body); break;
                    case Tab.Locker: DrawLocker(body); break;
                }
            }
            GUI.enabled = !_confirm.Open;

            // ---- footer: connection + preview banner ----
            UiStyle.Fill(new Rect(0, h - 34, w, 34), new Color(0, 0, 0, 0.45f));
            string status = BackendService.Preview ? "PREVIEW MODE - NOTHING IS SAVED" : (_error != null ? "OFFLINE" : "CONNECTED TO GAME SERVER");
            UiStyle.Fill(new Rect(pad, h - 21, 8, 8), BackendService.Preview ? UiStyle.Accent2 : _error != null ? UiStyle.Danger : UiStyle.Good);
            UiStyle.Text(new Rect(pad + 16, h - 30, 600, 26), status, UiStyle.Tiny, BackendService.Preview ? UiStyle.Accent2 : UiStyle.Muted);
            if (BackendService.Preview && GUI.Button(new Rect(w - pad - 200, h - 31, 200, 28), "LEAVE PREVIEW", UiStyle.Button))
            { Leave(); BackendService.Preview = false; _profile = null; _shop = null; _pass = null; _ = Refresh(); }

            if (_toast != null && Time.unscaledTime < _toastUntil)
            {
                var tr = new Rect((w - 420) / 2, h - 96, 420, 44);
                UiStyle.HudCard(tr);
                UiStyle.Fill(new Rect(tr.x, tr.y, 4, tr.height), _toastGood ? UiStyle.Good : UiStyle.Danger);
                UiStyle.Text(tr, _toast, UiStyle.BodyCenter, _toastGood ? UiStyle.Good : UiStyle.Danger);
            }
            GUI.enabled = true;
            if (_confirm.Open) { DrawConfirm(); return false; }
            if (esc) { Event.current.Use(); back = true; }
            if (!back) return false;
            if (_selected >= 0) { ClosePreview(); return false; }
            Leave();
            return true;
        }

        void DrawError(Rect body)
        {
            var c = UiStyle.Frame(new Rect(body.x, body.y + 20, Mathf.Min(640, body.width), 260), "SERVER UNAVAILABLE");
            GUI.Label(new Rect(c.x, c.y, c.width, 60), _error, UiStyle.Body);
            GUI.Label(new Rect(c.x, c.y + 56, c.width, 40), "Purchases and Fight Pass rewards need the game server. You can still look around in preview mode.", UiStyle.Small);
            GUI.enabled = !_loading;
            if (GUI.Button(new Rect(c.x, c.y + 110, 180, 44), _loading ? "..." : "RETRY", UiStyle.Button)) _ = Refresh();
            if (GUI.Button(new Rect(c.x + 196, c.y + 110, 260, 44), "OPEN PREVIEW", UiStyle.Button))
            { BackendService.Preview = true; _error = null; _ = Refresh(); }
            GUI.enabled = true;
        }

        // ---- shop ----

        // Grouping, counts and labels are rebuilt only when the data changes, not on every frame (QA perf).
        sealed class Group<T> { public string Kind, Title, Tag; public List<T> Items; }
        List<Group<ShopItem>> _shopGroups; object _shopGroupsFor;
        List<Group<(string id, (string kind, string name, string rarity) info)>> _lockerGroups; object _lockerFor; int _lockerCount = -1;
        Action<Rect, ShopItem> _drawShopCard;
        Action<Rect, (string id, (string kind, string name, string rarity) info)> _drawLockerCard;
        static readonly Dictionary<long, string> PriceText = new();
        static readonly Dictionary<(string, string), string> SubText = new();

        static string Price(long price)
        {
            if (!PriceText.TryGetValue(price, out var s)) PriceText[price] = s = "$ " + price.ToString("N0");
            return s;
        }

        void DrawShop(Rect body)
        {
            if (_shopGroups == null || !ReferenceEquals(_shopGroupsFor, _shop))
            {
                _shopGroupsFor = _shop;
                _shopGroups = _shop.GroupBy(i => i.Kind).OrderBy(g => KindOrder(g.Key))
                    .Select(g => new Group<ShopItem> { Kind = g.Key, Title = KindTitle(g.Key), Tag = g.Count() + " ITEMS", Items = g.ToList() }).ToList();
            }
            _drawShopCard ??= ShopCard;
            float contentH = 0;
            foreach (var g in _shopGroups) contentH += 40 + Rows(g.Items.Count, body.width - 20, CardW(g.Kind)) * (CardH(g.Kind) + 16);
            _scroll = GUI.BeginScrollView(body, _scroll, new Rect(0, 0, body.width - 20, contentH));
            float y = 0;
            foreach (var g in _shopGroups)
            {
                Section(ref y, body.width - 20, g.Title, g.Tag);
                Grid(ref y, body.width - 20, g.Kind, g.Items, _drawShopCard);
            }
            GUI.EndScrollView();
        }

        void ShopCard(Rect r, ShopItem it)
        {
            bool owned = _profile.OwnedItemIds.Contains(it.Id);
            if (ItemCard(r, it.Id, it.Kind, Weapons.DualPistol.DisplayName(it.Id, it.Name), it.Rarity, it.WeaponId)) Select(it.Id);
            var btn = new Rect(r.x + 10, r.yMax - 46, r.width - 20, 36);
            if (owned) UiStyle.Text(btn, "OWNED", UiStyle.TinyCenter, UiStyle.Good);
            else
            {
                bool afford = _profile.Money >= it.Price;
                var old = GUI.enabled; GUI.enabled = old && afford;
                if (GUI.Button(btn, Price(it.Price), UiStyle.Button)) AskToBuy(it);
                GUI.enabled = old;
            }
        }

        // ---- fight pass ----

        void DrawPass(Rect body)
        {
            if (_pass == null)
            {
                UiStyle.Frame(new Rect(body.x, body.y + 20, 560, 140), "NO ACTIVE SEASON");
                return;
            }
            GUI.BeginGroup(body);
            UiStyle.GlowText(new Rect(0, 0, body.width, 44), _pass.SeasonName.ToUpperInvariant(), UiStyle.Big, UiStyle.Accent);
            GUI.Label(new Rect(0, 44, body.width, 20), "SEASON ENDS " + _pass.Ends + "   //   EARN XP IN ZOMBIES AND BATTLE FOR LIFE", UiStyle.Tiny);

            var tiers = _pass.Tiers;
            long maxXp = tiers.Count > 0 ? tiers[^1].XpRequired : 1;
            float trackY = 92, n = Mathf.Max(1, tiers.Count);
            float gap = 14, cw = Mathf.Min(290, (body.width - gap * (n - 1)) / n), ch = Mathf.Min(420, body.height - 200);
            // XP track: segments line up under each tier card.
            for (int i = 0; i < tiers.Count; i++)
            {
                long prev = i == 0 ? 0 : tiers[i - 1].XpRequired;
                float fill = Mathf.Clamp01((float)(_pass.Xp - prev) / Mathf.Max(1, tiers[i].XpRequired - prev));
                UiStyle.SegBar(new Rect(i * (cw + gap), trackY, cw, 10), fill, UiStyle.Accent, 8, 0f); // no skew: GUI.matrix shear ignores the group offset
            }
            GUI.Label(new Rect(0, trackY + 16, 400, 18), $"{_pass.Xp:N0} / {maxXp:N0} XP", UiStyle.Tiny);

            for (int i = 0; i < tiers.Count; i++)
            {
                var t = tiers[i];
                var r = new Rect(i * (cw + gap), trackY + 48, cw, ch);
                if (ItemCard(r, t.ItemId, t.Kind, t.ItemName, t.Rarity, null, "TIER " + t.Tier)) Select(t.ItemId);
                if (!t.Unlocked)
                {
                    UiStyle.Fill(r, new Color(0, 0, 0, 0.55f));
                    UiStyle.Text(new Rect(r.x + 12, r.y + 10, r.width - 24, 18), "LOCKED", UiStyle.SmallRight, UiStyle.Muted);
                }
                var btn = new Rect(r.x + 10, r.yMax - 46, r.width - 20, 36);
                if (t.Claimed) UiStyle.Text(btn, "CLAIMED", UiStyle.TinyCenter, UiStyle.Good);
                else if (t.Unlocked) { if (GUI.Button(btn, "CLAIM", UiStyle.Button)) Run(() => BackendService.ClaimFightPassTier(t.Tier)); }
                else UiStyle.Text(btn, $"{t.XpRequired - _pass.Xp:N0} XP TO GO", UiStyle.TinyCenter, UiStyle.Muted);
            }

            if (BackendService.Preview && GUI.Button(new Rect(0, trackY + 64 + ch, 280, 36), "+2,000 XP (PREVIEW ONLY)", UiStyle.Button))
            { PreviewStore.AddXp(2000); _ = Refresh(); }
            GUI.EndGroup();
        }

        // ---- locker ----

        void DrawLocker(Rect body)
        {
            if (_lockerGroups == null || !ReferenceEquals(_lockerFor, _profile) || _lockerCount != _profile.OwnedItemIds.Count)
            {
                _lockerFor = _profile; _lockerCount = _profile.OwnedItemIds.Count;
                _lockerGroups = _profile.OwnedItemIds.Select(id => (id, info: Describe(id))).GroupBy(x => x.info.kind).OrderBy(g => KindOrder(g.Key))
                    .Select(g => new Group<(string id, (string kind, string name, string rarity) info)> { Kind = g.Key, Title = KindTitle(g.Key), Tag = g.Count() + " OWNED", Items = g.ToList() }).ToList();
            }
            _drawLockerCard ??= LockerCard;
            float contentH = 0;
            foreach (var g in _lockerGroups) contentH += (g.Kind == "weapon" ? StartGunH : 0) + 40 + Rows(g.Items.Count, body.width - 20, CardW(g.Kind)) * (CardH(g.Kind) + 16);
            _scroll = GUI.BeginScrollView(body, _scroll, new Rect(0, 0, body.width - 20, contentH));
            float y = 0;
            foreach (var g in _lockerGroups)
            {
                Section(ref y, body.width - 20, g.Title, g.Tag);
                if (g.Kind == "weapon") StartGunBar(ref y, body.width - 20);
                Grid(ref y, body.width - 20, g.Kind, g.Items, _drawLockerCard);
            }
            GUI.EndScrollView();
        }

        void LockerCard(Rect r, (string id, (string kind, string name, string rarity) info) x)
        {
                {
                    if (ItemCard(r, x.id, x.info.kind, x.info.name, x.info.rarity, null)) Select(x.id);
                    var btn = new Rect(r.x + 10, r.yMax - 46, r.width - 20, 36);
                    if (x.info.kind == "weapon_skin") { WeaponSkinButton(btn, x.id); return; }
                    if (x.info.kind == "weapon") { StartingGunButton(r, btn, x.id); return; }
                    if (x.info.kind != "character_skin") { UiStyle.Text(btn, "OWNED", UiStyle.TinyCenter, UiStyle.Good); return; }
                    if (_profile.EquippedSkin == x.id) UiStyle.Text(btn, "EQUIPPED", UiStyle.TinyCenter, UiStyle.Good);
                    else if (GUI.Button(btn, "EQUIP", UiStyle.Button)) Run(() => BackendService.EquipSkin(x.id));
                }
        }

        const float StartGunH = 82;

        /// gp-10: which gun Zombies starts with (next to the pistol), why, and the way back to the automatic pick.
        static void StartGunBar(ref float y, float width)
        {
            var r = new Rect(0, y, width, StartGunH - 16);
            y += StartGunH;
            string gun = Weapons.StartingGun.Current;
            bool chosen = gun != null && Weapons.StartingGun.Choice == gun;
            UiStyle.HudCard(r);
            UiStyle.Fill(new Rect(r.x, r.y, 4, r.height), gun != null ? UiStyle.Good : UiStyle.Muted);
            GUI.Label(new Rect(r.x + 20, r.y + 9, 300, 16), "ZOMBIES STARTING GUN", UiStyle.Tiny);
            UiStyle.Text(new Rect(r.x + 20, r.y + 26, 300, 30), gun != null ? Weapons.DualPistol.DisplayName(gun, Weapons.WeaponCatalog.Get(gun).name) : "Pistol only", HudStyles.Derive(UiStyle.Body, TextAnchor.MiddleLeft, 20), gun != null ? UiStyle.Good : UiStyle.Ink);
            string why = gun == null ? "Buy a gun in the Shop to start Zombies with it."
                : chosen ? "Your choice, saved on this PC." : "Picked automatically: your most valuable gun.";
            GUI.Label(new Rect(r.x + 330, r.y + 8, r.width - 560, 24), why, UiStyle.Small);
            UiStyle.Text(new Rect(r.x + 330, r.y + 32, r.width - 560, 24), "Battle for Life always starts with the pistol.", UiStyle.Small, UiStyle.Muted);
            if (chosen && GUI.Button(new Rect(r.xMax - 206, r.y + 13, 190, 40), "USE AUTOMATIC", UiStyle.Button)) Weapons.StartingGun.SetChoice(null);
        }

        static void StartingGunButton(Rect card, Rect btn, string weaponId)
        {
            if (!Weapons.StartingGun.IsShopGun(weaponId)) { UiStyle.Text(btn, "ALWAYS CARRIED", UiStyle.TinyCenter, UiStyle.Muted); return; }
            if (Weapons.StartingGun.Current == weaponId)
            {
                UiStyle.Brackets(card, UiStyle.Good, 16, 2, 2);
                UiStyle.Text(btn, Weapons.StartingGun.Choice == weaponId ? "START GUN" : "START GUN (AUTO)", UiStyle.TinyCenter, UiStyle.Good);
            }
            else if (GUI.Button(btn, "SET AS START GUN", UiStyle.Button)) Weapons.StartingGun.SetChoice(weaponId);
        }

        /// Weapon skins are cosmetic and local: equip shows it on that weapon model (view model and third-person gun).
        static void WeaponSkinButton(Rect btn, string itemId)
        {
            var item = Weapons.WeaponSkinSet.Load()?.ItemFor(itemId);
            if (item == null) return;
            bool on = Weapons.WeaponSkinLoadout.Equipped(item.mesh) == itemId;
            if (on)
            {
                if (GUI.Button(btn, "EQUIPPED - REMOVE", UiStyle.Button)) Weapons.WeaponSkinLoadout.Equip(item.mesh, null);
            }
            else if (GUI.Button(btn, "EQUIP", UiStyle.Button)) Weapons.WeaponSkinLoadout.Equip(item.mesh, itemId);
        }

        /// Name/kind/rarity for an owned id: from the shop or pass when listed there, else derived from the id.
        (string kind, string name, string rarity) Describe(string id)
        {
            var s = _shop?.FirstOrDefault(i => i.Id == id);
            if (s != null) return (s.Kind, Weapons.DualPistol.DisplayName(s.Id, s.Name), s.Rarity);
            var t = _pass?.Tiers.FirstOrDefault(i => i.ItemId == id);
            if (t != null) return (t.Kind, t.ItemName, t.Rarity);
            var p = PreviewStore.Catalog.FirstOrDefault(i => i.Id == id); // names of free defaults (never in the shop)
            if (p != null) return (p.Kind, Weapons.DualPistol.DisplayName(p.Id, p.Name), p.Rarity);
            return (id.StartsWith("wpn_") ? "weapon" : "other", id, "common");
        }

        // ------------------------------------------------------------------ shared pieces

        static int KindOrder(string k) => k switch { "character_skin" => 0, "weapon" => 1, "weapon_skin" => 2, _ => 3 };
        static string KindTitle(string k) => k switch
        {
            "character_skin" => "CHARACTER SKINS", "weapon" => "WEAPONS", "weapon_skin" => "WEAPON SKINS",
            "teleport_effect" => "TELEPORT EFFECTS", "banner" => "BANNERS", _ => "OTHER",
        };
        static float CardW(string kind) => kind == "character_skin" ? 200 : 230;
        static float CardH(string kind) => kind == "character_skin" ? 380 : 190;
        static int Cols(float width, float cw) => Mathf.Max(1, (int)((width + 16) / (cw + 16)));
        static int Rows(int count, float width, float cw) => Mathf.CeilToInt(count / (float)Cols(width, cw));

        static void Section(ref float y, float width, string title, string tag)
        {
            UiStyle.Fill(new Rect(0, y + 8, 4, 18), UiStyle.Accent2);
            GUI.Label(new Rect(14, y + 4, width, 26), title, UiStyle.Body);
            GUI.Label(new Rect(0, y + 6, width, 22), tag, UiStyle.SmallRight);
            y += 40;
        }

        static void Grid<T>(ref float y, float width, string kind, List<T> items, Action<Rect, T> draw)
        {
            float cw = CardW(kind), ch = CardH(kind);
            int cols = Cols(width, cw);
            for (int i = 0; i < items.Count; i++)
                draw(new Rect(i % cols * (cw + 16), y + i / cols * (ch + 16), cw, ch), items[i]);
            y += Rows(items.Count, width, cw) * (ch + 16);
        }

        public static Color RarityColor(string rarity) => rarity switch
        {
            "rare" => new Color(0.3f, 0.7f, 1f),
            "epic" => new Color(0.75f, 0.45f, 1f),
            "legendary" => new Color(1f, 0.75f, 0.2f),
            "mythic" => new Color(1f, 0.3f, 0.4f),
            _ => new Color(0.75f, 0.82f, 0.88f),
        };

        Texture2D Icon(string id)
        {
            if (!_icons.TryGetValue(id, out var tex)) _icons[id] = tex = ShopIconSet.For(id);
            return tex;
        }

        /// Card frame shared by all three tabs: rarity strip, picture (or a kind glyph), name, rarity.
        /// True when the card itself (not the button at its bottom) was clicked: open the preview.
        bool ItemCard(Rect r, string id, string kind, string name, string rarity, string weaponId, string corner = null)
        {
            var rc = RarityColor(rarity);
            bool hover = GUI.enabled && UiStyle.Hover(r);
            if (hover) UiStyle.Glow(new Rect(r.x - 24, r.y - 24, r.width + 48, r.height + 48), new Color(rc.r, rc.g, rc.b, 0.18f));
            UiStyle.HudCard(r);
            UiStyle.Fill(new Rect(r.x, r.y, r.width, 3), rc);
            UiStyle.Glow(new Rect(r.x, r.y - 20, r.width, 120), new Color(rc.r, rc.g, rc.b, 0.12f));

            var pic = new Rect(r.x + 8, r.y + 10, r.width - 16, r.height - 110);
            var tex = Icon(id);
            if (tex != null)
                UiPicture.Draw(tex, pic, kind == "character_skin");   // portraits fill the card, the rest is shown whole
            else
            {
                string glyph = kind switch { "weapon" => "///", "weapon_skin" => "[#]", "teleport_effect" => "( o )", "banner" => "[=]", _ => "?" };
                UiStyle.GlowText(pic, glyph, HudStyles.Derive(UiStyle.Big, TextAnchor.MiddleCenter), rc);
            }
            if (corner != null) UiStyle.Text(new Rect(r.x + 12, r.y + 10, r.width - 24, 18), corner, UiStyle.Tiny, rc);

            float ty = r.yMax - 98;
            GUI.Label(new Rect(r.x + 12, ty, r.width - 24, 26), name, UiStyle.Body);
            if (!SubText.TryGetValue((rarity, weaponId), out var sub))
            {
                sub = rarity.ToUpperInvariant();
                if (!string.IsNullOrEmpty(weaponId)) sub += "  //  " + weaponId.Replace("wpn_", "").Replace('_', ' ').ToUpperInvariant();
                SubText[(rarity, weaponId)] = sub;
            }
            UiStyle.Text(new Rect(r.x + 12, ty + 24, r.width - 24, 20), sub, UiStyle.Tiny, rc);
            if (hover) UiStyle.Text(new Rect(r.x + 12, ty + 24, r.width - 24, 20), "PREVIEW", HudStyles.Derive(UiStyle.Tiny, TextAnchor.MiddleRight), Color.white);
            return GUI.Button(new Rect(r.x, r.y, r.width, r.height - 50), GUIContent.none, GUIStyle.none);
        }
    }
}
