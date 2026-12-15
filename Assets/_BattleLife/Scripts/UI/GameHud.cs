using System.Collections.Generic;
using BattleLife.Backend;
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
        Vector2 _scroll;

        void Start()
        {
            _health = player.GetComponent<Health>();
            _weapons = player.GetComponent<WeaponHolder>();
            _tp = player.GetComponent<BlinkTeleport>();
            _rig = player.GetComponent<PlayerCameraRig>();
            _health.Died += _ => ShowRunSummary();
        }

        void Update()
        {
            if (UpdateChecker.UpdateAvailable) return;
            if (GameInput.Menu.WasPressedThisFrame()) Toggle(_panel == Panel.None ? Panel.Pause : Panel.None);
            if (GameInput.Inventory.WasPressedThisFrame()) Toggle(Panel.Inventory);
            if (GameInput.Upgrade.WasPressedThisFrame()) Toggle(Panel.Upgrade);
            if (GameInput.Map.WasPressedThisFrame()) Toggle(Panel.Map);
        }

        void Toggle(Panel p)
        {
            if (_panel == Panel.RunSummary) return;
            _panel = _panel == p ? Panel.None : p;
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
                    zm.NextStageIn > 0 ? $"next stage in {zm.NextStageIn:0}s" : $"zombies left {ZombieAI.Alive + zm.RemainingToSpawn}", UiStyle.BodyCenter);
                GUI.Label(new Rect(w - 260, 20, 240, 40), $"$ {zm.Money}", UiStyle.Big);
                GUI.Label(new Rect(w - 260, 56, 240, 24), $"kills {zm.Kills}   [G] upgrades", UiStyle.Small);
            }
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
                UnityEngine.SceneManagement.SceneManager.LoadScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene().buildIndex);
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

        void DrawSummary()
        {
            UiStyle.Dim();
            var r = UiStyle.CenterRect(480, 340);
            GUI.Box(r, GUIContent.none, UiStyle.Panel);
            GUI.Label(new Rect(r.x, r.y + 16, r.width, 50), _health.IsDead ? "YOU DIED" : "RUN COMPLETE", UiStyle.Title);
            GUI.Label(new Rect(r.x + 40, r.y + 80, r.width - 80, 180), _summary, UiStyle.BodyCenter);
            if (GUI.Button(new Rect(r.x + 90, r.yMax - 70, 300, 48), "PLAY AGAIN", UiStyle.Button))
            {
                GameInput.UiOpen = false;
                UnityEngine.SceneManagement.SceneManager.LoadScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene().buildIndex);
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
            if (!zm) { GUI.Label(new Rect(r.x, r.y + 100, r.width, 30), "Battle for Life upgrades arrive with that mode.", UiStyle.BodyCenter); return; }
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

            foreach (var b in GrayboxArena.Buildings)
            {
                var a = ToMap(b.min); var c = ToMap(b.max);
                GUI.color = new Color(0.4f, 0.5f, 0.6f, 0.8f);
                GUI.DrawTexture(Rect.MinMaxRect(a.x, c.y, c.x, a.y), Texture2D.whiteTexture);
            }
            GUI.color = new Color(0.5f, 0.9f, 0.3f);
            foreach (var z in FindObjectsByType<ZombieAI>())
            {
                var p = ToMap(z.transform.position);
                GUI.DrawTexture(new Rect(p.x - 3, p.y - 3, 6, 6), Texture2D.whiteTexture);
            }
            GUI.color = UiStyle.Accent;
            var pp = ToMap(player.transform.position);
            GUI.DrawTexture(new Rect(pp.x - 6, pp.y - 6, 12, 12), Texture2D.whiteTexture);
            GUI.color = Color.white;
        }
    }
}
