using System.Collections.Generic;
using System.Linq;
using BattleLife.Backend;
using BattleLife.BattleRoyale;
using BattleLife.Core;
using BattleLife.Player;
using BattleLife.Weapons;
using BattleLife.Zombies;
using UnityEngine;

namespace BattleLife.UI
{
    public enum Panel { None, Pause, Inventory, Upgrade, Map, RunSummary }

    /// <summary>Graybox HUD + Tab inventory, G upgrade menu, M map, Esc pause (with STOP in zombies).
    /// Placeholder IMGUI until ud builds the UI Toolkit versions.</summary>
    public class GameHud : MonoBehaviour
    {
        public GameObject player;
        Panel _panel;
        Health _health; WeaponHolder _weapons; BlinkTeleport _tp; PlayerCameraRig _rig;
        string _summary = "";
        string _summaryTitle = "";
        Vector2 _scroll;
        Combatant _me;
        Interactor _interactor;
        List<WeaponStats> _offers = new();
        readonly List<(string text, float until)> _feed = new();

        void Start()
        {
            if (player) Bind(player);
        }

        /// Called when the local player exists (at once offline, after spawning in a network match).
        public void Bind(GameObject p)
        {
            if (_health) return;
            player = p;
            _health = player.GetComponent<Health>();
            _weapons = player.GetComponent<WeaponHolder>();
            _tp = player.GetComponent<BlinkTeleport>();
            _rig = player.GetComponent<PlayerCameraRig>();
            _me = player.GetComponent<Combatant>();
            _interactor = player.GetComponent<Interactor>();
            var bm = BattleMode.Instance;
            if (bm)
            {
                bm.LocalPlayerOut += (c, placement, left) => ShowBattleSummary(placement, left);
                bm.KillFeed += t => { _feed.Add((t, Time.time + 6f)); if (_feed.Count > 5) _feed.RemoveAt(0); };
            }
        }

        void Update()
        {
            if (UpdateChecker.UpdateAvailable || !player) return;
            var zmode = ZombiesMode.Instance;
            if (zmode && zmode.RunOver && _panel != Panel.RunSummary) ShowRunSummary();
            if (GameInput.Menu.WasPressedThisFrame()) Toggle(_panel == Panel.None ? Panel.Pause : Panel.None);
            if (GameInput.Inventory.WasPressedThisFrame()) Toggle(Panel.Inventory);
            if (GameInput.Upgrade.WasPressedThisFrame()) Toggle(Panel.Upgrade);
            if (GameInput.Map.WasPressedThisFrame()) Toggle(Panel.Map);
        }

        void Toggle(Panel p)
        {
            if (_panel == Panel.RunSummary) return;
            _panel = _panel == p ? Panel.None : p;
            if (_panel == Panel.Upgrade && BattleMode.Instance && _me)
                _offers = WeaponCatalog.BattleOffers(BattleMode.Instance.TeamPoints(_me.team),
                    _weapons.Active?.Stats.tier ?? 0, new System.Random(Time.frameCount));
            bool open = _panel != Panel.None;
            GameInput.UiOpen = open;
            GameInput.SetCursorLocked(!open);
            Time.timeScale = _panel == Panel.Pause ? 0f : 1f;
        }

        void OnGUI()
        {
            if (!player) return;
            DrawHud();
            switch (_panel)
            {
                case Panel.Pause: DrawPause(); break;
                case Panel.Inventory: DrawInventory(); break;
                case Panel.Upgrade: DrawUpgrade(); break;
                case Panel.Map: DrawMap(); break;
                case Panel.RunSummary: DrawSummary(); break;
            }
        }

        void DrawHud()
        {
            float w = Screen.width, h = Screen.height;
            // Crosshair
            if (_rig.Mode != ViewMode.SecondPerson)
            {
                var c = new Vector2(w / 2f, h / 2f);
                GUI.DrawTexture(new Rect(c.x - 9, c.y - 1, 6, 2), UiStyle.AccentTex);
                GUI.DrawTexture(new Rect(c.x + 3, c.y - 1, 6, 2), UiStyle.AccentTex);
                GUI.DrawTexture(new Rect(c.x - 1, c.y - 9, 2, 6), UiStyle.AccentTex);
                GUI.DrawTexture(new Rect(c.x - 1, c.y + 3, 2, 6), UiStyle.AccentTex);
            }
            // Health
            GUI.Label(new Rect(30, h - 92, 200, 24), "HEALTH", UiStyle.Small);
            UiStyle.Bar(new Rect(30, h - 70, 320, 16), _health.Current / _health.max, new Color(0.3f, 0.9f, 1f));
            // Teleport cooldown
            float cd = _tp.CooldownRemaining;
            UiStyle.Bar(new Rect(30, h - 46, 320, 6), 1f - cd / _tp.settings.cooldown, cd > 0 ? new Color(0.2f, 0.4f, 0.8f) : new Color(0.2f, 0.6f, 1f));
            GUI.Label(new Rect(30, h - 38, 320, 20), cd > 0 ? $"TELEPORT {cd:0.0}s" : "TELEPORT READY  (Shift x2)", UiStyle.Small);
            // Ammo
            var wpn = _weapons.Active;
            if (wpn != null)
            {
                GUI.Label(new Rect(w - 330, h - 100, 300, 24), $"{wpn.Stats.name.ToUpper()}  {(wpn.Level > 0 ? "MK" + (wpn.Level + 1) : "")}", UiStyle.Small);
                GUI.Label(new Rect(w - 330, h - 78, 300, 40), _weapons.IsReloading ? "RELOADING" : $"{wpn.Ammo} / {wpn.MagazineSize}", UiStyle.Big);
                if (_weapons.IsReloading) UiStyle.Bar(new Rect(w - 330, h - 34, 200, 4), _weapons.ReloadProgress, UiStyle.Accent);
            }
            // Mode info
            var zm = ZombiesMode.Instance;
            if (zm)
            {
                GUI.Label(new Rect(w / 2f - 150, 16, 300, 40), $"STAGE {zm.Stage}", UiStyle.Title);
                GUI.Label(new Rect(w / 2f - 150, 58, 300, 24),
                    zm.NextStageIn > 0 ? $"next stage in {zm.NextStageIn:0}s" : $"zombies left {zm.ZombiesLeft}", UiStyle.BodyCenter);
                GUI.Label(new Rect(w - 260, 20, 240, 40), $"$ {zm.Money}", UiStyle.Big);
                GUI.Label(new Rect(w - 260, 56, 240, 24), $"kills {zm.Kills}   [G] upgrades", UiStyle.Small);
            }
            var bm = BattleMode.Instance;
            if (bm && _me)
            {
                GUI.Label(new Rect(w / 2f - 200, 14, 400, 40), $"ALIVE {bm.AliveCount}   TEAMS {bm.TeamsAlive}", UiStyle.Title);
                string zone = bm.InGracePeriod ? $"GRACE PERIOD  {bm.GraceRemaining:0}s  - loot up!" : bm.Phase >= BattleRules.Phases.Length ? "FINAL ZONE"
                    : bm.Shrinking ? $"ZONE CLOSING  {bm.PhaseTimer:0}s" : $"ZONE SHRINKS IN  {bm.PhaseTimer:0}s";
                GUI.Label(new Rect(w / 2f - 200, 56, 400, 24), zone, UiStyle.BodyCenter);
                if (!bm.InsideZone(player.transform.position))
                    GUI.Label(new Rect(w / 2f - 200, 84, 400, 24), "OUTSIDE THE ZONE - GET IN!", UiStyle.BodyCenter);
                GUI.Label(new Rect(w - 280, 20, 260, 40), $"{bm.TeamPoints(_me.team)} PTS", UiStyle.Big);
                GUI.Label(new Rect(w - 280, 56, 260, 24), $"kills {_me.kills}   [G] upgrade gun", UiStyle.Small);
                float y = 90;
                foreach (var f in _feed.Where(f => f.until > Time.time))
                {
                    GUI.Label(new Rect(w - 360, y, 340, 22), f.text, UiStyle.Small);
                    y += 22;
                }
            }
            if (_health.IsDead && zm && !zm.RunOver)
                GUI.Label(new Rect(w / 2f - 250, h / 2f - 60, 500, 40), "YOU'RE DOWN - back next stage", UiStyle.Title);
            if (_interactor && _interactor.Current != null && _panel == Panel.None)
                GUI.Label(new Rect(w / 2f - 200, h / 2f + 40, 400, 28), _interactor.Current.Prompt, UiStyle.BodyCenter);
        }

        void DrawPause()
        {
            UiStyle.Dim();
            var r = UiStyle.CenterRect(420, ZombiesMode.Instance ? 360 : 290);
            GUI.Box(r, GUIContent.none, UiStyle.Panel);
            GUI.Label(new Rect(r.x, r.y + 16, r.width, 50), "PAUSED", UiStyle.Title);
            float y = r.y + 90;
            if (GUI.Button(new Rect(r.x + 60, y, 300, 48), "RESUME", UiStyle.Button)) Toggle(Panel.None);
            y += 62;
            var zm = ZombiesMode.Instance;
            if (zm)
            {
                if (GUI.Button(new Rect(r.x + 60, y, 300, 48), $"STOP  (cash out ~${ZombiesRules.PayoutPreview(zm.Stage, zm.Kills)})", UiStyle.Button))
                {
                    Time.timeScale = 1f;
                    ShowRunSummary();
                }
                y += 62;
            }
            if (GUI.Button(new Rect(r.x + 60, y, 300, 48), "SETTINGS (soon)", UiStyle.Button)) { }
            y += 62;
            if (GUI.Button(new Rect(r.x + 60, y, 300, 48), "LEAVE", UiStyle.Button))
            {
                Time.timeScale = 1f;
                GameInput.UiOpen = false;
                BattleLife.Network.NetBootstrap.Leave();
            }
        }

        async void ShowRunSummary()
        {
            var zm = ZombiesMode.Instance;
            if (!zm || _panel == Panel.RunSummary) return;
            zm.EndRun();
            _panel = Panel.RunSummary;
            GameInput.UiOpen = true; GameInput.SetCursorLocked(false);
            _summary = $"Stage reached: {zm.Stage}\nKills: {zm.Kills}\n\nSending results to the server...";
            try
            {
                var r = await BackendService.EndZombiesRun(zm.Stage, zm.Kills);
                _summary = $"Stage reached: {zm.Stage}\nKills: {zm.Kills}\n\n+${r.MoneyAwarded}   +{r.XpAwarded} Fight Pass XP\nTotal money: ${r.Money}";
            }
            catch
            {
                _summary = $"Stage reached: {zm.Stage}\nKills: {zm.Kills}\n\nYou would earn ${ZombiesRules.PayoutPreview(zm.Stage, zm.Kills)}\n(offline - not saved: link Unity services to save rewards)";
            }
        }

        async void ShowBattleSummary(int placement, int playersLeft)
        {
            var bm = BattleMode.Instance;
            if (_panel == Panel.RunSummary) return;
            _panel = Panel.RunSummary;
            GameInput.UiOpen = true; GameInput.SetCursorLocked(false);
            _summaryTitle = placement == 1 ? "VICTORY" : $"#{placement} OF {bm.TotalPlayers}";
            string stats = $"Placement: #{placement}\nKills: {_me.kills}\nDamage: {_me.damageDealt:0}\nPlayers left: {playersLeft}";
            _summary = stats + "\n\nSending results to the server...";
            try
            {
                var r = await BackendService.EndBattleMatch(placement, bm.TotalPlayers, _me.kills, playersLeft);
                _summary = stats + $"\n\n+{r.XpAwarded} Fight Pass XP   +${r.MoneyAwarded}";
            }
            catch
            {
                _summary = stats + "\n\n(offline - XP not saved: link Unity services to save rewards)";
            }
        }

        void DrawSummary()
        {
            UiStyle.Dim();
            var r = UiStyle.CenterRect(480, 380);
            GUI.Box(r, GUIContent.none, UiStyle.Panel);
            GUI.Label(new Rect(r.x, r.y + 16, r.width, 50), !string.IsNullOrEmpty(_summaryTitle) ? _summaryTitle : (_health.IsDead && !BattleLife.Network.NetBootstrap.IsRunning) ? "YOU DIED" : "RUN COMPLETE", UiStyle.Title);
            GUI.Label(new Rect(r.x + 40, r.y + 80, r.width - 80, 180), _summary, UiStyle.BodyCenter);
            bool online = BattleLife.Network.NetBootstrap.IsRunning;
            if (!online && GUI.Button(new Rect(r.x + 20, r.yMax - 70, 210, 48), "PLAY AGAIN", UiStyle.Button))
            {
                GameInput.UiOpen = false;
                UnityEngine.SceneManagement.SceneManager.LoadScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene().buildIndex);
            }
            if (GUI.Button(online ? new Rect(r.x + 90, r.yMax - 70, 300, 48) : new Rect(r.x + 250, r.yMax - 70, 210, 48), "MAIN MENU", UiStyle.Button))
            {
                GameInput.UiOpen = false;
                BattleLife.Network.NetBootstrap.Leave();
            }
        }

        void DrawInventory()
        {
            UiStyle.Dim();
            var r = UiStyle.CenterRect(620, 380);
            GUI.Box(r, GUIContent.none, UiStyle.Panel);
            GUI.Label(new Rect(r.x, r.y + 16, r.width, 50), "INVENTORY", UiStyle.Title);
            float y = r.y + 90;
            for (int i = 0; i < WeaponHolder.MaxSlots; i++)
            {
                var w = i < _weapons.Slots.Count ? _weapons.Slots[i] : null;
                string text = w == null ? $"[{i + 1}]  empty" :
                    $"[{i + 1}]  {w.Stats.name}  MK{w.Level + 1}   dmg {w.Damage:0}   mag {w.MagazineSize}   {(i == _weapons.ActiveIndex ? "<- in hand" : "")}";
                GUI.Label(new Rect(r.x + 40, y, r.width - 80, 30), text, UiStyle.Body);
                y += 40;
            }
            GUI.Label(new Rect(r.x + 40, r.yMax - 60, r.width - 80, 30), "Skins and items from the Shop and Fight Pass show here once online.", UiStyle.Small);
        }

        void DrawUpgrade()
        {
            UiStyle.Dim();
            var zm = ZombiesMode.Instance;
            var r = UiStyle.CenterRect(640, 520);
            GUI.Box(r, GUIContent.none, UiStyle.Panel);
            GUI.Label(new Rect(r.x, r.y + 16, r.width, 50), "UPGRADES", UiStyle.Title);
            var bmode = BattleMode.Instance;
            if (bmode && _me)
            {
                int pts = bmode.TeamPoints(_me.team);
                GUI.Label(new Rect(r.x, r.y + 64, r.width, 24), $"team points {pts}   -   pick one of {_offers.Count} guns", UiStyle.BodyCenter);
                if (_offers.Count == 0)
                    GUI.Label(new Rect(r.x + 40, r.y + 140, r.width - 80, 60), "No better gun you can afford yet.\nGet kills, deal damage, open crates and survive zones to earn points.", UiStyle.BodyCenter);
                float oy = r.y + 110;
                foreach (var o in _offers.ToList())
                {
                    GUI.enabled = pts >= o.matchPrice;
                    if (GUI.Button(new Rect(r.x + 40, oy, r.width - 80, 90),
                        $"{o.name}   (tier {o.tier})\n{o.damage:0} dmg   {o.roundsPerMinute:0} rpm   {o.magazine} mag\n{o.matchPrice} points", UiStyle.Button)
                        && bmode.TryBuyOffer(_me, o))
                    { _offers.Clear(); Toggle(Panel.Upgrade); }
                    GUI.enabled = true;
                    oy += 104;
                }
                return;
            }
            if (!zm) return;
            GUI.Label(new Rect(r.x, r.y + 64, r.width, 24), $"money ${zm.Money}", UiStyle.BodyCenter);

            float y = r.y + 100;
            var w = _weapons.Active;
            if (w != null)
            {
                string label = w.Level >= 5 ? $"{w.Stats.name} is maxed" : $"Upgrade {w.Stats.name} to MK{w.Level + 2}   ${WeaponCatalog.UpgradeCost(w.Level)}";
                GUI.enabled = w.Level < 5 && zm.Money >= WeaponCatalog.UpgradeCost(w.Level);
                if (GUI.Button(new Rect(r.x + 40, y, r.width - 80, 44), label, UiStyle.Button)) zm.TryUpgrade(w);
                GUI.enabled = true;
                y += 56;
            }
            _scroll = GUI.BeginScrollView(new Rect(r.x + 40, y, r.width - 70, r.yMax - y - 20), _scroll, new Rect(0, 0, r.width - 100, WeaponCatalog.All.Count * 52));
            float yy = 0;
            foreach (var stats in WeaponCatalog.All)
            {
                if (stats.matchPrice == 0) continue;
                GUI.enabled = zm.Money >= stats.matchPrice;
                if (GUI.Button(new Rect(0, yy, r.width - 100, 44), $"Buy {stats.name}  (tier {stats.tier})   ${stats.matchPrice}", UiStyle.Button)
                    && zm.TrySpend(stats.matchPrice)) _weapons.Give(stats);
                GUI.enabled = true;
                yy += 52;
            }
            GUI.EndScrollView();
        }

        void DrawMap()
        {
            UiStyle.Dim();
            var bounds = BlinkTeleport.MapBounds ?? new Bounds(Vector3.zero, new Vector3(100, 50, 100));
            float size = Mathf.Min(Screen.width, Screen.height) * 0.75f;
            var r = UiStyle.CenterRect(size, size);
            GUI.Box(r, GUIContent.none, UiStyle.Panel);
            GUI.Label(new Rect(r.x, r.y - 44, r.width, 40), "MAP", UiStyle.Title);
            Vector2 ToMap(Vector3 p) => new(
                r.x + (p.x - bounds.min.x) / bounds.size.x * r.width,
                r.yMax - (p.z - bounds.min.z) / bounds.size.z * r.height);

            foreach (var b in GrayboxBuilder.Buildings)
            {
                var a = ToMap(b.min); var c = ToMap(b.max);
                GUI.color = new Color(0.4f, 0.5f, 0.6f, 0.8f);
                GUI.DrawTexture(Rect.MinMaxRect(a.x, c.y, c.x, a.y), Texture2D.whiteTexture);
            }
            GUI.color = new Color(0.5f, 0.9f, 0.3f);
            var zombies = FindObjectsByType<ZombieAI>().Select(z => z.transform)
                .Concat(FindObjectsByType<BattleLife.Network.NetZombie>().Select(z => z.transform)).Distinct();
            foreach (var zt in zombies)
            {
                var p = ToMap(zt.position);
                GUI.DrawTexture(new Rect(p.x - 3, p.y - 3, 6, 6), Texture2D.whiteTexture);
            }
            var bm = BattleMode.Instance;
            if (bm)
            {
                void Circle(Vector2 c, float rad, Color col)
                {
                    GUI.color = col;
                    for (int i = 0; i < 120; i++)
                    {
                        float a = i / 120f * Mathf.PI * 2f;
                        var q = ToMap(new Vector3(c.x + Mathf.Cos(a) * rad, 0, c.y + Mathf.Sin(a) * rad));
                        GUI.DrawTexture(new Rect(q.x - 1.5f, q.y - 1.5f, 3, 3), Texture2D.whiteTexture);
                    }
                }
                Circle(bm.ZoneCenter, bm.ZoneRadius, new Color(0.3f, 0.7f, 1f));
                if (bm.NextZoneRadius > 0.5f) Circle(bm.NextZoneCenter, bm.NextZoneRadius, Color.white);
                foreach (var c in bm.Combatants)
                {
                    if (!c || c.Health.IsDead || c == _me || c.team != _me.team) continue;
                    GUI.color = new Color(0.4f, 1f, 0.6f);
                    var m = ToMap(c.transform.position);
                    GUI.DrawTexture(new Rect(m.x - 4, m.y - 4, 8, 8), Texture2D.whiteTexture);
                }
            }
            GUI.color = UiStyle.Accent;
            var pp = ToMap(player.transform.position);
            GUI.DrawTexture(new Rect(pp.x - 6, pp.y - 6, 12, 12), Texture2D.whiteTexture);
            GUI.color = Color.white;
        }
    }
}
