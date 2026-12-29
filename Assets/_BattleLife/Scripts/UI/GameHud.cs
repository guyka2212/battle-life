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

    /// <summary>In-match HUD + Tab inventory, G upgrade menu, M map, Esc pause (with STOP in zombies)
    /// and the match results. HUD, inventory, upgrade and map are IMGUI (UiStyle, scaled to 1080p);
    /// pause, settings, results, minimap and the blink ring are UI Toolkit (Assets/_BattleLife/UI).</summary>
    public class GameHud : MonoBehaviour
    {
        public GameObject player;
        Panel _panel;
        Health _health; WeaponHolder _weapons; BlinkTeleport _tp; PlayerCameraRig _rig;
        Vector2 _scroll;
        Combatant _me;
        Interactor _interactor;
        List<WeaponStats> _offers = new();
        readonly List<(string text, float until)> _feed = new();
        HudOverlay _overlay;
        PauseScreen _pause;
        ResultsScreen _results;

        /// The panel that is open now (read-only, for tests and tools).
        public Panel OpenPanel => _panel;

        void Start()
        {
            useGUILayout = false;              // no GUILayout here: skip IMGUI's Layout pass (half the OnGUI calls)
            _ = Fx.HurtOverlay.Texture;        // build the hurt edge now, not on the first hit
            if (player) Bind(player);
            else _waitPlayer = LocalPlayerSlot.WhenReady(p => { if (this) Bind(p); });   // network match: whenever it spawns
        }

        System.Action<GameObject> _waitPlayer;
        void OnDestroy() => LocalPlayerSlot.Cancel(_waitPlayer);

        // Per-frame HUD text, re-made only when its value changes (no garbage on a quiet frame).
        readonly TextCache _tHp = new(), _tHpMax = new(), _tBlink = new(), _tWpnName = new(), _tTier = new(),
            _tAmmo = new(), _tMag = new(), _tStage = new(), _tWave = new(), _tHostiles = new(), _tMoney = new(),
            _tKills = new(), _tAlive = new(), _tTeams = new(), _tMyKills = new(), _tZone = new(), _tPoints = new(),
            _tYaw = new(), _tPrompt = new();
        static readonly string[] CompassNames = { "N", "NE", "E", "SE", "S", "SW", "W", "NW" };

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
            BuildToolkitScreens();
            var bm = BattleMode.Instance;
            if (bm)
            {
                bm.LocalPlayerOut += (c, placement, left) => ShowBattleSummary(placement, left);
                bm.KillFeed += t => { _feed.Add((t, Time.time + 6f)); if (_feed.Count > 5) _feed.RemoveAt(0); };
            }
        }

        void OnEnable() { if (_overlay) _overlay.SetVisible(_panel == Panel.None); }
        void OnDisable() { if (_overlay) _overlay.SetVisible(false); }   // e.g. the trailer director hides the HUD

        void BuildToolkitScreens()
        {
            if (!_overlay) _overlay = HudOverlay.Create(transform, player);
            if (!_pause)
            {
                _pause = PauseScreen.Create(transform);
                if (_pause)
                {
                    _pause.Resume = () => { if (_panel == Panel.Pause) Toggle(Panel.None); };
                    _pause.Stop = () => { Time.timeScale = 1f; _pause.Hide(); Audio.Sfx.UI("ui_cashout"); ShowRunSummary(); };
                    _pause.Leave = LeaveMatch;
                }
            }
            if (!_results)
            {
                _results = ResultsScreen.Create(transform);
                if (_results)
                {
                    _results.PlayAgain = () =>
                    {
                        // Party host: everyone goes into a new match together (gp-12); offline: reload.
                        if (BattleLife.Network.NetBootstrap.IsPartyHost) { BattleLife.Network.NetBootstrap.StartMatch(); return; }
                        UnityEngine.SceneManagement.SceneManager.LoadScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene().buildIndex);
                    };
                    _results.Lobby = BattleLife.Network.NetBootstrap.ReturnPartyToLobby;
                    _results.MainMenu = LeaveMatch;
                }
            }
        }

        /// Offline, or the host of a party (a client waits for the host's choice).
        static bool CanReplay => !BattleLife.Network.NetBootstrap.IsRunning || BattleLife.Network.NetBootstrap.IsPartyHost;

        static void LeaveMatch()
        {
            Time.timeScale = 1f;
            GameInput.UiOpen = false;
            BattleLife.Network.NetBootstrap.Leave();
        }

        void Update()
        {
            if (UpdateChecker.UpdateAvailable || !player) return;
            var zmode = ZombiesMode.Instance;
            if (zmode && zmode.RunOver && _panel != Panel.RunSummary) ShowRunSummary();
            // Esc inside SETTINGS only closes SETTINGS (it handles that key itself).
            if (SettingsScreen.IsOpen || SettingsScreen.ClosedFrame == Time.frameCount) return;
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
            // Only an offline match stops time; networked matches keep running for everyone (gp-7).
            Time.timeScale = _panel == Panel.Pause && BattleLife.Network.NetBootstrap.CanPauseTime ? 0f : 1f;
            if (_pause)
            {
                if (_panel == Panel.Pause) _pause.Show(PauseStatus(), ZombiesMode.Instance ? ZombiesRules.PayoutPreview(ZombiesMode.Instance.Stage, ZombiesMode.Instance.Kills) : null);
                else _pause.Hide();
            }
            if (_overlay) _overlay.SetVisible(!open);
            // G, Tab, M (and Esc) panels click open and closed, a touch lower when closing.
            if (p != Panel.RunSummary) Audio.Sfx.UI("ui_click", open ? 0.9f : 0.6f);
        }

        string PauseStatus()
        {
            var zm = ZombiesMode.Instance;
            string state = BattleLife.Network.NetBootstrap.CanPauseTime ? "PAUSED" : "MATCH KEEPS RUNNING";
            if (zm) return $"ZOMBIES  //  STAGE {zm.Stage}  //  {zm.Kills} KILLS  //  ${zm.Money}  //  {state}";
            var bm = BattleMode.Instance;
            if (bm && _me) return $"BATTLE FOR LIFE  //  {bm.AliveCount} ALIVE  //  {_me.kills} KILLS  //  {state}";
            return "MATCH IN PROGRESS";
        }

        /// Boss health and name across the top, under the stage card (ud can restyle it).
        void BossBar(float w)
        {
            var boss = BattleLife.Zombies.BossBody.Active;
            if (!boss || !boss.Health) return;
            var r = new Rect(w / 2f - 320, 154, 640, 46);
            UiStyle.HudCard(r);
            UiStyle.Text(new Rect(r.x + 16, r.y + 4, r.width - 32, 18), boss.Profile.displayName, UiStyle.TinyCenter, UiStyle.Danger);
            float k = boss.Health.max > 0 ? Mathf.Clamp01(boss.Health.Current / boss.Health.max) : 0f;
            var bar = new Rect(r.x + 16, r.y + 26, r.width - 32, 10);
            UiStyle.Fill(bar, new Color(0, 0, 0, 0.5f));
            UiStyle.Fill(new Rect(bar.x, bar.y, bar.width * k, bar.height), boss.Landed ? UiStyle.Danger : UiStyle.Muted);
            UiStyle.Fill(new Rect(bar.x + bar.width * 0.5f - 1, bar.y - 2, 2, bar.height + 4), new Color(1, 1, 1, 0.35f));   // the Roar mark
        }

        void OnGUI()
        {
            if (!player || UpdateChecker.UpdateAvailable) return;
            UiStyle.BeginScaled();
            // Pause and results are UI Toolkit screens drawn under IMGUI: hide the HUD while they are up.
            if (_panel == Panel.Pause || _panel == Panel.RunSummary) return;
            DrawHud();
            switch (_panel)
            {
                case Panel.Inventory: DrawInventory(); break;
                case Panel.Upgrade: DrawUpgrade(); break;
                case Panel.Map: DrawMap(); break;
            }
        }

        float _shownHealth = -1;
        readonly Fx.HurtOverlay _hurt = new();

        /// Hit marker: four short diagonal ticks around the crosshair for a moment after you hit something.
        /// White = hit, yellow = head shot, red and bigger = kill (state from BattleLife.Fx.HitFeedback).
        void DrawHitMarker(float w, float h)
        {
            float a = Fx.HitFeedback.Alpha(Time.unscaledTime);
            if (a <= 0f || _health.IsDead) return;
            bool kill = Fx.HitFeedback.KillRecent;
            var col = kill ? new Color(1f, 0.25f, 0.2f, a) : Fx.HitFeedback.LastHead ? new Color(1f, 0.85f, 0.25f, a) : new Color(1f, 1f, 1f, a);
            float grow = (1f - a) * 4f;
            float gap = (kill ? 9f : 7f) + grow, len = kill ? 11f : 8f;
            var c = new Vector2(w / 2f, h / 2f);
            var keep = GUI.matrix;
            for (int i = 0; i < 4; i++)
            {
                GUI.matrix = keep;
                GUIUtility.RotateAroundPivot(45f + 90f * i, c);
                UiStyle.Fill(new Rect(c.x + gap, c.y - 1f, len, 2.5f), col);
            }
            GUI.matrix = keep;
        }

        bool _glyphsWarm;

        /// Draws every digit and symbol the HUD can show once, invisibly, in each text style, so their glyphs
        /// are in the font atlas before play. Otherwise the first new number (the first hits on the player)
        /// grew the atlas mid-fight: ~530 KB of garbage and a hitch per new digit (QA perf).
        void WarmGlyphs()
        {
            if (_glyphsWarm || Event.current.type != EventType.Repaint) return;
            _glyphsWarm = true;
            string chars = HudGlyphs.Warm;
            var old = GUI.color; GUI.color = new Color(1f, 1f, 1f, 0f);
            foreach (var st in new[] { UiStyle.Huge, UiStyle.Big, UiStyle.BigRight, UiStyle.Title, UiStyle.Body, UiStyle.Small,
                                       UiStyle.SmallRight, UiStyle.Tiny, UiStyle.TinyCenter,
                                       HudStyles.Derive(UiStyle.Big, TextAnchor.MiddleCenter, 26) })
                GUI.Label(new Rect(0, 0, 4000, 200), chars, st);
            GUI.color = old;
        }

        void DrawHud()
        {
            WarmGlyphs();
            float w = UiStyle.W, h = UiStyle.H;
            var A = UiStyle.Accent;
            float hp01 = _health.max > 0 ? _health.Current / _health.max : 0;

            // ---- damage feedback: red flash on hit, pulsing vignette when low ----
            // (edges only, capped: repeated hits refresh the flash instead of stacking; see Fx.HurtOverlay)
            if (Event.current.type == EventType.Repaint)
            {
                if (_shownHealth >= 0 && _health.Current < _shownHealth - 0.5f) _hurt.Hit(_shownHealth - _health.Current, _health.max);
                _shownHealth = _health.Current;
                _hurt.Tick(Time.unscaledDeltaTime);
            }
            Fx.HurtOverlay.Draw(w, h, _hurt.Alpha(hp01, _health.IsDead, UiStyle.Pulse(5f)));

            // ---- crosshair ----
            var view = _rig.GetComponent<BattleLife.Weapons.ViewModel>();
            if (_rig.Mode != ViewMode.SecondPerson && !_health.IsDead && !(view && view.Aiming))   // aiming: you use the sight instead
            {
                var c = new Vector2(w / 2f, h / 2f);
                float gap = 5 + (_weapons.IsReloading ? 6 : 0);
                var cc = new Color(0.85f, 0.97f, 1f, 0.95f);
                UiStyle.Glow(new Rect(c.x - 22, c.y - 22, 44, 44), new Color(A.r, A.g, A.b, 0.12f));
                UiStyle.Fill(new Rect(c.x - gap - 8, c.y - 1, 8, 2), cc);
                UiStyle.Fill(new Rect(c.x + gap, c.y - 1, 8, 2), cc);
                UiStyle.Fill(new Rect(c.x - 1, c.y + gap, 2, 8), cc);
                UiStyle.Fill(new Rect(c.x - 1, c.y - gap - 8, 2, 8), new Color(cc.r, cc.g, cc.b, 0.5f));
                UiStyle.Fill(new Rect(c.x - 1, c.y - 1, 2, 2), A);
            }
            DrawHitMarker(w, h);

            DrawCompass(w);

            // ---- vitals (bottom-left) ----
            var v = new Rect(28, h - 132, 380, 108);
            UiStyle.HudCard(v);
            Color hpCol = hp01 > 0.5f ? A : hp01 > 0.25f ? UiStyle.Accent2 : UiStyle.Danger;
            GUI.Label(new Rect(v.x + 18, v.y + 8, 200, 16), "VITALS", UiStyle.Tiny);
            UiStyle.GlowText(new Rect(v.x + 18, v.y + 20, 120, 40), _tHp.Get(Mathf.CeilToInt(_health.Current), n => n.ToString()), UiStyle.Big, hpCol);
            UiStyle.Text(new Rect(v.x + 80, v.y + 32, 80, 24), _tHpMax.Get(Mathf.CeilToInt(_health.max), n => "/ " + n), UiStyle.Small, UiStyle.Muted);
            UiStyle.SegBar(new Rect(v.x + 30, v.y + 62, v.width - 52, 12), hp01, hpCol, 20);
            float cd = _tp.CooldownRemaining;
            float tp01 = 1f - cd / _tp.settings.cooldown;
            UiStyle.SegBar(new Rect(v.x + 28, v.y + 86, 150, 5), tp01, cd > 0 ? new Color(0.25f, 0.45f, 0.9f) : new Color(0.35f, 0.75f, 1f), 6, 0.6f);
            UiStyle.Text(new Rect(v.x + 190, v.y + 78, 180, 20), cd > 0 ? _tBlink.Get(Mathf.CeilToInt(cd * 10f), t => $"BLINK  {t / 10f:0.0}s") : "BLINK READY", UiStyle.Tiny, cd > 0 ? UiStyle.Muted : A);
            if (cd <= 0) UiStyle.KeyCap(new Rect(v.xMax - 92, v.y + 76, 74, 22), "SHIFT x2");

            // ---- weapon (bottom-right) ----
            var wpn = _weapons.Active;
            if (wpn != null)
            {
                var wr = new Rect(w - 368, h - 132, 340, 108);
                UiStyle.HudCard(wr);
                int tier = wpn.Stats.tier;
                UiStyle.Fill(new Rect(wr.x + 18, wr.y + 12, 3, 14), UiStyle.TierColor(tier));
                GUI.Label(new Rect(wr.x + 28, wr.y + 8, 220, 22), _tWpnName.Get(Weapons.DualPistol.DisplayName(wpn.Stats.id, wpn.Stats.name), n => n.ToUpper()), UiStyle.Small);
                GUI.Label(new Rect(wr.x + 28, wr.y + 28, 220, 16), _tTier.Get(tier * 100 + wpn.Level, k => UiStyle.TierName(k / 100) + (k % 100 > 0 ? "   MK" + (k % 100 + 1) : "")), UiStyle.Tiny);
                if (_weapons.IsReloading)
                {
                    UiStyle.Text(new Rect(wr.x, wr.y + 40, wr.width - 20, 50), "RELOADING", UiStyle.BigRight, UiStyle.Accent2);
                    UiStyle.SegBar(new Rect(wr.x + 30, wr.yMax - 18, wr.width - 52, 5), _weapons.ReloadProgress, UiStyle.Accent2, 12);
                }
                else
                {
                    float ammo01 = wpn.MagazineSize > 0 ? wpn.Ammo / (float)wpn.MagazineSize : 0;
                    var ammoCol = ammo01 > 0.25f ? Color.white : UiStyle.Danger;
                    UiStyle.Text(new Rect(wr.x, wr.y + 10, wr.width - 92, 82), _tAmmo.Get(wpn.Ammo, n => n.ToString()), UiStyle.Huge, ammoCol);
                    UiStyle.Text(new Rect(wr.xMax - 88, wr.y + 54, 70, 30), _tMag.Get(wpn.MagazineSize, n => "/ " + n), UiStyle.Small, UiStyle.Muted);
                    // ammo pips
                    int pips = Mathf.Min(wpn.MagazineSize, 40);
                    float pw = (wr.width - 52) / pips;
                    for (int i = 0; i < pips; i++)
                    {
                        bool full = i < Mathf.CeilToInt(ammo01 * pips);
                        UiStyle.Fill(new Rect(wr.x + 30 + i * pw, wr.yMax - 16, Mathf.Max(1, pw - 2), 4), full ? new Color(1, 1, 1, 0.85f) : new Color(1, 1, 1, 0.12f));
                    }
                }
            }

            // ---- mode banners ----
            var zm = ZombiesMode.Instance;
            if (zm)
            {
                var b = new Rect(w / 2f - 150, 76, 300, 70);
                UiStyle.HudCard(b);
                UiStyle.GlowText(new Rect(b.x, b.y + 4, b.width, 40), _tStage.Get(zm.Stage, n => $"STAGE {n}"), UiStyle.Title, A, 2f);
                bool between = zm.NextStageIn > 0;
                UiStyle.Text(new Rect(b.x, b.y + 42, b.width, 22), between ? _tWave.Get(Mathf.RoundToInt(zm.NextStageIn), n => $"NEXT WAVE IN  {n}") : _tHostiles.Get(zm.ZombiesLeft, n => $"HOSTILES  {n}"), UiStyle.TinyCenter, between ? UiStyle.Accent2 : UiStyle.Ink);
                Stat(new Rect(w - 248, 24, 220, 70), "CREDITS", _tMoney.Get(zm.Money, n => $"$ {n}"), UiStyle.Good, _tKills.Get(zm.Kills, n => $"KILLS {n}"));
            }
            BossBar(w);
            var bm = BattleMode.Instance;
            if (bm && _me)
            {
                float bx = w / 2f - 190;
                Chip(new Rect(bx, 76, 120, 52), "ALIVE", _tAlive.Get(bm.AliveCount, n => n.ToString()), Color.white);
                Chip(new Rect(bx + 130, 76, 120, 52), "TEAMS", _tTeams.Get(bm.TeamsAlive, n => n.ToString()), Color.white);
                Chip(new Rect(bx + 260, 76, 120, 52), "KILLS", _tMyKills.Get(_me.kills, n => n.ToString()), UiStyle.Accent2);
                string zone; Color zc;
                if (bm.InGracePeriod) { zone = _tZone.Get(Mathf.RoundToInt(bm.GraceRemaining), n => $"GRACE PERIOD  {n}s  -  LOOT UP"); zc = UiStyle.Good; }
                else if (bm.Phase >= BattleRules.Phases.Length) { zone = "FINAL ZONE"; zc = UiStyle.Danger; }
                else if (bm.Shrinking) { zone = _tZone.Get(100000 + Mathf.RoundToInt(bm.PhaseTimer), n => $"ZONE CLOSING  {n - 100000}s"); zc = UiStyle.Accent2; }
                else { zone = _tZone.Get(200000 + Mathf.RoundToInt(bm.PhaseTimer), n => $"ZONE SHRINKS IN  {n - 200000}s"); zc = A; }
                UiStyle.Fill(new Rect(bx, 136, 380, 24), new Color(0, 0, 0, 0.4f));
                UiStyle.Fill(new Rect(bx, 136, 3, 24), zc);
                UiStyle.Text(new Rect(bx, 136, 380, 24), zone, UiStyle.TinyCenter, zc);
                if (!bm.InsideZone(player.transform.position))
                {
                    var wr = new Rect(w / 2f - 190, 168, 380, 30);
                    UiStyle.Fill(wr, new Color(UiStyle.Danger.r, UiStyle.Danger.g, UiStyle.Danger.b, 0.25f + 0.25f * UiStyle.Pulse(6)));
                    UiStyle.Text(wr, "!  OUTSIDE THE ZONE  -  GET IN  !", HudStyles.Derive(UiStyle.TinyCenter, UiStyle.TinyCenter.alignment, 14), Color.white);
                }
                Stat(new Rect(w - 248, 24, 220, 70), "TEAM POINTS", _tPoints.Get(bm.TeamPoints(_me.team), n => n.ToString()), UiStyle.Accent2, "[G] UPGRADE");
                float y = 108;
                foreach (var f in _feed)
                {
                    if (f.until <= Time.time) continue;
                    float age = Mathf.Clamp01((f.until - Time.time) / 1f);
                    var fr = new Rect(w - 388, y, 360, 24);
                    UiStyle.Fill(fr, new Color(0.02f, 0.05f, 0.08f, 0.6f * age));
                    UiStyle.Fill(new Rect(fr.xMax - 3, fr.y, 3, fr.height), new Color(UiStyle.Danger.r, UiStyle.Danger.g, UiStyle.Danger.b, age));
                    UiStyle.Text(new Rect(fr.x, fr.y, fr.width - 12, fr.height), f.text, UiStyle.SmallRight, new Color(1, 1, 1, age));
                    y += 28;
                }
            }

            if (_health.IsDead && zm && !zm.RunOver)
            {
                UiStyle.Fill(new Rect(0, h / 2f - 60, w, 110), new Color(0.1f, 0f, 0.02f, 0.6f));
                UiStyle.GlowText(new Rect(0, h / 2f - 52, w, 56), "YOU'RE DOWN", UiStyle.Title, UiStyle.Danger, 2.5f);
                GUI.Label(new Rect(0, h / 2f + 4, w, 30), "SQUAD REVIVES YOU AT THE NEXT STAGE", UiStyle.TinyCenter);
            }
            if (_interactor && _interactor.Current != null && _panel == Panel.None && !string.IsNullOrEmpty(_interactor.Current.Prompt))
            {
                string p = _tPrompt.Get(_interactor.Current.Prompt, s => s.Replace("[E] ", ""));
                var pr = new Rect(w / 2f - 170, h / 2f + 46, 340, 38);
                UiStyle.HudCard(pr);
                UiStyle.KeyCap(new Rect(pr.x + 10, pr.y + 7, 26, 24), "E");
                GUI.Label(new Rect(pr.x + 46, pr.y, pr.width - 52, pr.height), p, HudStyles.Derive(UiStyle.Small, TextAnchor.MiddleLeft));
            }
        }

        void DrawCompass(float w)
        {
            float cw = 460, cx = w / 2f, top = 14;
            float yaw = player.transform.eulerAngles.y;
            UiStyle.Fill(new Rect(cx - cw / 2f, top + 26, cw, 1), new Color(UiStyle.Accent.r, UiStyle.Accent.g, UiStyle.Accent.b, 0.35f));
            for (int deg = 0; deg < 360; deg += 15)
            {
                float d = Mathf.DeltaAngle(yaw, deg);
                if (Mathf.Abs(d) > 75) continue;
                float x = cx + d / 75f * cw / 2f;
                float a = 1f - Mathf.Abs(d) / 75f;
                bool major = deg % 45 == 0;
                UiStyle.Fill(new Rect(x - 0.5f, top + (major ? 16 : 20), 1, major ? 10 : 6), new Color(1, 1, 1, a * 0.8f));
                if (major)
                {
                    var col = deg == 0 ? UiStyle.Accent2 : new Color(1, 1, 1, a);
                    col.a = a;
                    UiStyle.Text(new Rect(x - 20, top - 4, 40, 20), CompassNames[deg / 45], UiStyle.TinyCenter, col);
                }
            }
            UiStyle.Fill(new Rect(cx - 1, top + 26, 2, 8), UiStyle.Accent);
            UiStyle.Text(new Rect(cx - 30, top + 32, 60, 14), _tYaw.Get(Mathf.RoundToInt((yaw + 360) % 360), n => n.ToString("000")), UiStyle.TinyCenter, UiStyle.Muted);
        }

        static void Stat(Rect r, string label, string value, Color col, string sub)
        {
            UiStyle.HudCard(r);
            UiStyle.Fill(new Rect(r.xMax - 4, r.y + 10, 2, r.height - 20), col);
            GUI.Label(new Rect(r.x, r.y + 6, r.width - 16, 16), label, HudStyles.Derive(UiStyle.Tiny, TextAnchor.MiddleRight));
            UiStyle.GlowText(new Rect(r.x, r.y + 18, r.width - 16, 36), value, UiStyle.BigRight, col);
            UiStyle.Text(new Rect(r.x, r.y + 50, r.width - 16, 16), sub, HudStyles.Derive(UiStyle.Tiny, TextAnchor.MiddleRight), UiStyle.Muted);
        }

        static void Chip(Rect r, string label, string value, Color col)
        {
            UiStyle.HudCard(r);
            GUI.Label(new Rect(r.x, r.y + 4, r.width, 14), label, UiStyle.TinyCenter);
            UiStyle.Text(new Rect(r.x, r.y + 16, r.width, 32), value, HudStyles.Derive(UiStyle.Big, TextAnchor.MiddleCenter, 26), col);
        }

        void OpenResults()
        {
            _panel = Panel.RunSummary;
            Time.timeScale = 1f;
            GameInput.UiOpen = true; GameInput.SetCursorLocked(false);
            if (_pause) _pause.Hide();
            if (_overlay) _overlay.SetVisible(false);
        }

        async void ShowRunSummary()
        {
            var zm = ZombiesMode.Instance;
            if (!zm || _panel == Panel.RunSummary) return;
            zm.EndRun();
            OpenResults();
            bool online = BattleLife.Network.NetBootstrap.IsRunning;
            bool died = _health.IsDead && !online;
            if (!_results) return;
            _results.Show("ZOMBIES", died ? "YOU DIED" : "RUN COMPLETE", died ? ResultsScreen.Outcome.Lose : ResultsScreen.Outcome.Neutral,
                new[] { ("Stage reached", zm.Stage.ToString()), ("Kills", zm.Kills.ToString()), ("Credits banked in match", "$" + zm.Money.ToString("N0")) },
                canPlayAgain: CanReplay, canLobby: BattleLife.Network.NetBootstrap.IsPartyHost);
            try
            {
                var r = await BackendService.EndZombiesRun(zm.Stage, zm.Kills);
                if (!_results) return;
                if (r.Success) _results.SetReward($"+${r.MoneyAwarded:N0}   +{r.XpAwarded:N0} FIGHT PASS XP\nTotal money: ${r.Money:N0}", false);
                else _results.SetReward("No reward: " + r.Message, true);
            }
            catch
            {
                if (_results) _results.SetReward($"You would earn ${ZombiesRules.PayoutPreview(zm.Stage, zm.Kills):N0}\nOffline - not saved: link Unity services to save rewards", true);
            }
        }

        async void ShowBattleSummary(int placement, int playersLeft)
        {
            var bm = BattleMode.Instance;
            if (_panel == Panel.RunSummary) return;
            OpenResults();
            if (!_results) return;
            bool win = placement == 1;
            _results.Show("BATTLE FOR LIFE", win ? "VICTORY" : $"#{placement} OF {bm.TotalPlayers}", win ? ResultsScreen.Outcome.Win : ResultsScreen.Outcome.Lose,
                new[] { ("Placement", $"#{placement}"), ("Kills", _me.kills.ToString()), ("Damage dealt", _me.damageDealt.ToString("0")), ("Players left", playersLeft.ToString()) },
                canPlayAgain: CanReplay, canLobby: BattleLife.Network.NetBootstrap.IsPartyHost);
            try
            {
                var r = await BackendService.EndBattleMatch(placement, bm.TotalPlayers, _me.kills, playersLeft);
                if (!_results) return;
                if (r.Success) _results.SetReward($"+{r.XpAwarded:N0} FIGHT PASS XP   +${r.MoneyAwarded:N0}", false);
                else _results.SetReward("No reward: " + r.Message, true);
            }
            catch
            {
                if (_results) _results.SetReward("Offline - XP not saved: link Unity services to save rewards", true);
            }
        }

        void DrawInventory()
        {
            UiStyle.Dim();
            var r = UiStyle.CenterRect(680, 460);
            var c = UiStyle.Frame(r, "INVENTORY", "LOADOUT");
            float y = c.y;
            for (int i = 0; i < WeaponHolder.MaxSlots; i++)
            {
                var wpn = i < _weapons.Slots.Count ? _weapons.Slots[i] : null;
                var s = new Rect(c.x, y, c.width, 66);
                bool active = wpn != null && i == _weapons.ActiveIndex;
                UiStyle.HudCard(s);
                if (active) UiStyle.Brackets(s, UiStyle.Accent, 12, 2, 3);
                UiStyle.Text(new Rect(s.x + 16, s.y, 40, s.height), (i + 1).ToString(), new GUIStyle(UiStyle.Big) { alignment = TextAnchor.MiddleLeft }, active ? UiStyle.Accent : UiStyle.Muted);
                if (wpn == null)
                {
                    UiStyle.Text(new Rect(s.x + 60, s.y, 300, s.height), "EMPTY SLOT", new GUIStyle(UiStyle.Small) { alignment = TextAnchor.MiddleLeft }, UiStyle.Muted);
                }
                else
                {
                    var tc = UiStyle.TierColor(wpn.Stats.tier);
                    UiStyle.Fill(new Rect(s.x + 52, s.y + 12, 3, s.height - 24), tc);
                    GUI.Label(new Rect(s.x + 66, s.y + 8, 300, 26), Weapons.DualPistol.DisplayName(wpn.Stats.id, wpn.Stats.name).ToUpper() + $"   MK{wpn.Level + 1}", new GUIStyle(UiStyle.Body) { fontStyle = FontStyle.Bold, fontSize = 18 });
                    UiStyle.Text(new Rect(s.x + 66, s.y + 36, 200, 18), UiStyle.TierName(wpn.Stats.tier), UiStyle.Tiny, tc);
                    StatBar(new Rect(s.x + 330, s.y + 12, 150, 18), "DMG", wpn.Damage, 120);
                    StatBar(new Rect(s.x + 330, s.y + 36, 150, 18), "MAG", wpn.MagazineSize, 100);
                    if (active) UiStyle.Text(new Rect(s.xMax - 110, s.y, 96, s.height), "EQUIPPED", new GUIStyle(UiStyle.Tiny) { alignment = TextAnchor.MiddleRight }, UiStyle.Accent);
                }
                y += 76;
            }
            UiStyle.Text(new Rect(c.x, r.yMax - 46, c.width, 20), "EQUIP SKINS AND FIGHT PASS ITEMS IN THE LOCKER, FROM THE MAIN MENU", UiStyle.TinyCenter, UiStyle.Muted);
        }

        static void StatBar(Rect r, string label, float value, float max)
        {
            GUI.Label(new Rect(r.x, r.y, 40, r.height), label, UiStyle.Tiny);
            UiStyle.SegBar(new Rect(r.x + 42, r.y + 5, r.width - 42, 7), value / max, UiStyle.Ink, 10, 0.5f);
            UiStyle.Text(new Rect(r.xMax + 6, r.y, 50, r.height), value.ToString("0"), UiStyle.Tiny, UiStyle.Ink);
        }

        /// Heading of the Battle for Life armory for this many affordable offers.
        public static string UpgradeTitle(int offers) => offers switch
        {
            <= 0 => "NO UPGRADES YET", 1 => "1 UPGRADED WEAPON AVAILABLE", _ => $"CHOOSE 1 OF {offers} UPGRADED WEAPONS",
        };

        void DrawUpgrade()
        {
            UiStyle.Dim();
            var zm = ZombiesMode.Instance;
            var bmode = BattleMode.Instance;
            var r = UiStyle.CenterRect(700, bmode && _offers.Count == 0 ? 300 : 560);
            if (bmode && _me)
            {
                int pts = bmode.TeamPoints(_me.team);
                var c = UiStyle.Frame(r, "ARMORY", $"TEAM POINTS  {pts}");
                GUI.Label(new Rect(c.x, c.y, c.width, 20), UpgradeTitle(_offers.Count), UiStyle.Tiny);
                if (_offers.Count == 0)
                    GUI.Label(new Rect(c.x, c.y + 80, c.width, 80), "No better gun you can afford yet.\nGet kills, deal damage, open crates and survive zones to earn points.", UiStyle.BodyCenter);
                float oy = c.y + 28;
                foreach (var o in _offers.ToList())
                {
                    var s = new Rect(c.x, oy, c.width, 118);
                    bool can = pts >= o.matchPrice;
                    GUI.enabled = can;
                    var tc = UiStyle.TierColor(o.tier);
                    if (UiStyle.Hover(s) && can) UiStyle.Glow(new Rect(s.x - 20, s.y - 20, s.width + 40, s.height + 40), new Color(tc.r, tc.g, tc.b, 0.2f));
                    bool click = GUI.Button(s, GUIContent.none, UiStyle.Button);
                    UiStyle.Fill(new Rect(s.x + 14, s.y + 14, 4, s.height - 28), tc);
                    GUI.Label(new Rect(s.x + 32, s.y + 12, 400, 30), o.name.ToUpper(), new GUIStyle(UiStyle.Big) { fontSize = 24 });
                    UiStyle.Text(new Rect(s.x + 32, s.y + 42, 300, 16), UiStyle.TierName(o.tier) + $"   TIER {o.tier}", UiStyle.Tiny, tc);
                    StatBar(new Rect(s.x + 32, s.y + 66, 190, 18), "DMG", o.damage, 120);
                    StatBar(new Rect(s.x + 32, s.y + 88, 190, 18), "RPM", o.roundsPerMinute, 1000);
                    StatBar(new Rect(s.x + 290, s.y + 66, 160, 18), "MAG", o.magazine, 100);
                    UiStyle.Text(new Rect(s.xMax - 200, s.y + 30, 180, 40), o.matchPrice.ToString(), UiStyle.BigRight, can ? UiStyle.Accent2 : UiStyle.Danger);
                    UiStyle.Text(new Rect(s.xMax - 200, s.y + 68, 180, 16), can ? "POINTS  -  CLICK TO EQUIP" : "NOT ENOUGH POINTS", new GUIStyle(UiStyle.Tiny) { alignment = TextAnchor.MiddleRight }, UiStyle.Muted);
                    if (click && bmode.TryBuyOffer(_me, o)) { Audio.Sfx.UI("ui_purchase"); _offers.Clear(); GUI.enabled = true; Toggle(Panel.Upgrade); return; }
                    if (click) Audio.Sfx.UI("ui_error");
                    GUI.enabled = true;
                    oy += 130;
                }
                return;
            }
            if (!zm) return;
            var cz = UiStyle.Frame(r, "ARMORY", $"CREDITS  ${zm.Money}");
            float y = cz.y;
            var w = _weapons.Active;
            if (w != null)
            {
                string label = w.Level >= 5 ? $"{Weapons.DualPistol.DisplayName(w.Stats.id, w.Stats.name).ToUpper()}  -  MAXED" : $"UPGRADE {Weapons.DualPistol.DisplayName(w.Stats.id, w.Stats.name).ToUpper()} TO MK{w.Level + 2}";
                GUI.enabled = w.Level < 5 && zm.Money >= WeaponCatalog.UpgradeCost(w.Level);
                if (GUI.Button(new Rect(cz.x, y, cz.width, 54), label, UiStyle.ButtonLeft)) Audio.Sfx.UI(zm.TryUpgrade(w) ? "ui_levelup" : "ui_error");
                if (w.Level < 5) UiStyle.Text(new Rect(cz.x, y, cz.width - 20, 54), "$" + WeaponCatalog.UpgradeCost(w.Level), new GUIStyle(UiStyle.Big) { alignment = TextAnchor.MiddleRight, fontSize = 22 }, GUI.enabled ? UiStyle.Good : UiStyle.Danger);
                GUI.enabled = true;
                y += 70;
            }
            GUI.Label(new Rect(cz.x, y, cz.width, 18), "WEAPON SUPPLY", UiStyle.Tiny); y += 22;
            var list = WeaponCatalog.All.Where(s => s.matchPrice > 0).ToList();
            _scroll = GUI.BeginScrollView(new Rect(cz.x, y, cz.width + 14, r.yMax - y - 24), _scroll, new Rect(0, 0, cz.width - 4, list.Count * 58));
            float yy = 0;
            foreach (var stats in list)
            {
                bool owned = _weapons.Owns(stats.id);   // gp-5: never sell a gun you have
                bool can = !owned && zm.Money >= stats.matchPrice;
                GUI.enabled = can;
                var s = new Rect(0, yy, cz.width - 4, 50);
                if (GUI.Button(s, "", UiStyle.Button))
                {
                    if (ZombiesRules.TryBuyGun(_weapons, stats, zm.TrySpend)) Audio.Sfx.UI("ui_purchase");
                    else Audio.Sfx.UI("ui_error");
                }
                UiStyle.Fill(new Rect(s.x + 12, s.y + 12, 3, s.height - 24), UiStyle.TierColor(stats.tier));
                GUI.Label(new Rect(s.x + 26, s.y, 300, s.height), stats.name.ToUpper(), new GUIStyle(UiStyle.Body) { alignment = TextAnchor.MiddleLeft, fontStyle = FontStyle.Bold });
                UiStyle.Text(new Rect(s.x + 250, s.y, 120, s.height), UiStyle.TierName(stats.tier), new GUIStyle(UiStyle.Tiny) { alignment = TextAnchor.MiddleLeft }, UiStyle.TierColor(stats.tier));
                UiStyle.Text(new Rect(s.x, s.y, s.width - 18, s.height), owned ? "OWNED" : "$" + stats.matchPrice, new GUIStyle(UiStyle.Body) { alignment = TextAnchor.MiddleRight, fontStyle = FontStyle.Bold }, owned ? UiStyle.Muted : can ? UiStyle.Good : UiStyle.Danger);
                GUI.enabled = true;
                yy += 58;
            }
            GUI.EndScrollView();
        }

        void DrawMap()
        {
            UiStyle.Dim();
            var bounds = BlinkTeleport.MapBounds ?? new Bounds(Vector3.zero, new Vector3(100, 50, 100));
            float size = Mathf.Min(UiStyle.W, UiStyle.H - 140) * 0.8f;
            var frame = UiStyle.CenterRect(size + 48, size + 96);
            UiStyle.Frame(frame, "TACTICAL MAP", "[M] CLOSE");
            var r = new Rect(frame.x + 24, frame.y + 72, size, size);
            UiStyle.Fill(r, new Color(0.02f, 0.06f, 0.09f, 0.9f));
            for (int i = 1; i < 10; i++)
            {
                var gc = new Color(UiStyle.Accent.r, UiStyle.Accent.g, UiStyle.Accent.b, 0.07f);
                UiStyle.Fill(new Rect(r.x + r.width * i / 10f, r.y, 1, r.height), gc);
                UiStyle.Fill(new Rect(r.x, r.y + r.height * i / 10f, r.width, 1), gc);
            }
            var outer = r;
            GUI.BeginGroup(outer);   // clip everything on the map to its square
            r = new Rect(0, 0, size, size);
            Vector2 ToMap(Vector3 p) => new(
                r.x + (p.x - bounds.min.x) / bounds.size.x * r.width,
                r.yMax - (p.z - bounds.min.z) / bounds.size.z * r.height);

            foreach (var b in GrayboxBuilder.Buildings)
            {
                var a = ToMap(b.min); var c = ToMap(b.max);
                var br = Rect.MinMaxRect(a.x, c.y, c.x, a.y);
                UiStyle.Fill(br, new Color(0.25f, 0.4f, 0.5f, 0.55f));
                UiStyle.Fill(new Rect(br.x, br.y, br.width, 1), new Color(UiStyle.Accent.r, UiStyle.Accent.g, UiStyle.Accent.b, 0.5f));
            }
            var zombies = FindObjectsByType<ZombieAI>().Select(z => z.transform)
                .Concat(FindObjectsByType<BattleLife.Network.NetZombie>().Select(z => z.transform)).Distinct();
            foreach (var zt in zombies)
            {
                var p = ToMap(zt.position);
                UiStyle.Fill(new Rect(p.x - 3, p.y - 3, 6, 6), UiStyle.Danger);
            }
            var bm = BattleMode.Instance;
            if (bm)
            {
                void Circle(Vector2 c, float rad, Color col, float dot)
                {
                    for (int i = 0; i < 160; i++)
                    {
                        float a = i / 160f * Mathf.PI * 2f;
                        var q = ToMap(new Vector3(c.x + Mathf.Cos(a) * rad, 0, c.y + Mathf.Sin(a) * rad));
                        UiStyle.Fill(new Rect(q.x - dot / 2, q.y - dot / 2, dot, dot), col);
                    }
                }
                Circle(bm.ZoneCenter, bm.ZoneRadius, UiStyle.Accent, 3);
                if (bm.NextZoneRadius > 0.5f) Circle(bm.NextZoneCenter, bm.NextZoneRadius, new Color(1, 1, 1, 0.8f), 2);
                foreach (var c in bm.Combatants)
                {
                    if (!c || c.Health.IsDead || c == _me || c.team != _me.team) continue;
                    var m = ToMap(c.transform.position);
                    UiStyle.Fill(new Rect(m.x - 4, m.y - 4, 8, 8), UiStyle.Good);
                }
            }
            var pp = ToMap(player.transform.position);
            float pulse = 10 + 14 * (UiStyle.T * 1.5f % 1f);
            UiStyle.Glow(new Rect(pp.x - pulse, pp.y - pulse, pulse * 2, pulse * 2), new Color(UiStyle.Accent.r, UiStyle.Accent.g, UiStyle.Accent.b, 0.6f));
            UiStyle.Fill(new Rect(pp.x - 5, pp.y - 5, 10, 10), UiStyle.Accent2);
            GUI.EndGroup();
            UiStyle.Brackets(outer, new Color(UiStyle.Accent.r, UiStyle.Accent.g, UiStyle.Accent.b, 0.4f), 12, 1, 2);
        }
    }
}
