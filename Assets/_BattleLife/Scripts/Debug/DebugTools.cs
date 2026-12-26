using System;
using System.IO;
using BattleLife.Backend;
using BattleLife.Core;
using BattleLife.Player;
using BattleLife.Weapons;
using BattleLife.Zombies;
using UnityEngine;
using UnityEngine.UIElements;

namespace BattleLife.DebugTools
{
    /// <summary>F3 = debug data overlay, F2 = screenshot (the overlay is in the shot when it is on).</summary>
    public class DebugTools : MonoBehaviour
    {
        public static bool OverlayOn { get; private set; }
        public static string ScreenshotFolder =>
            Application.isEditor ? Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Screenshots"))
                                 : Path.Combine(Application.persistentDataPath, "Screenshots");

        float _fps, _fpsTimer; int _frames;
        string _toast; float _toastUntil;

        void Update()
        {
            _frames++; _fpsTimer += Time.unscaledDeltaTime;
            if (_fpsTimer >= 0.5f) { _fps = _frames / _fpsTimer; _frames = 0; _fpsTimer = 0; }

            if (GameInput.DebugData.WasPressedThisFrame()) OverlayOn = !OverlayOn;
            if (GameInput.Screenshot.WasPressedThisFrame()) TakeScreenshot();
#if UNITY_EDITOR || DEVELOPMENT_BUILD
            // F3 tools (debug builds only): B = the next wave is a boss wave (host / offline)
            if (OverlayOn && UnityEngine.InputSystem.Keyboard.current is { } kb && kb.bKey.wasPressedThisFrame && ZombiesMode.Instance)
            {
                ZombiesMode.Instance.DebugNextWaveBoss();
                _toast = "DEBUG: NEXT WAVE IS A BOSS WAVE"; _toastUntil = Time.unscaledTime + 2.5f;
            }
#endif
        }

        public void TakeScreenshot()
        {
            Directory.CreateDirectory(ScreenshotFolder);
            var file = Path.Combine(ScreenshotFolder, $"BattleLife_{DateTime.Now:yyyyMMdd_HHmmss}.png");
            ScreenCapture.CaptureScreenshot(file);
            _toast = "SCREENSHOT SAVED   " + Path.GetFileName(Path.GetDirectoryName(file)) + "/" + Path.GetFileName(file); _toastUntil = Time.unscaledTime + 2.5f;
        }

        // ---- UI Toolkit overlay ----
        UIDocument _doc;
        VisualElement _panel, _rows;
        Label _fpsLabel, _toastLabel;
        float _refresh;

        void OnDisable()
        {
            if (!_doc) return;
            BattleLife.UI.UiKit.Show(_panel, false);
            BattleLife.UI.UiKit.Show(_toastLabel, false);
        }

        void EnsureUi()
        {
            if (_doc) return;
            var lib = BattleLife.UI.UiKit.Library;
            if (!lib || !lib.debugOverlay) return;
            _doc = BattleLife.UI.UiKit.Spawn("DebugOverlay", lib.debugOverlay, BattleLife.UI.UiKit.DebugOrder, transform);
            var r = _doc.rootVisualElement;
            _panel = r.Q("debug-panel");
            _rows = r.Q("rows");
            _fpsLabel = r.Q<Label>("fps");
            _toastLabel = r.Q<Label>("toast");
        }

        void LateUpdate()
        {
            EnsureUi();
            if (!_doc) return;
            bool toast = Time.unscaledTime < _toastUntil;
            BattleLife.UI.UiKit.Show(_toastLabel, toast);
            if (toast) _toastLabel.text = _toast;
            BattleLife.UI.UiKit.Show(_panel, OverlayOn);
            if (!OverlayOn || (_refresh -= Time.unscaledDeltaTime) > 0) return;
            _refresh = 0.2f;

            _fpsLabel.text = $"{_fps:0} FPS  {1000f / Mathf.Max(1, _fps):0.0} ms";
            _fpsLabel.EnableInClassList("debug-fps--warn", _fps < 50 && _fps >= 30);
            _fpsLabel.EnableInClassList("debug-fps--bad", _fps < 30);
            var rows = new System.Collections.Generic.List<(string, string)>();
            foreach (var row in Lines()) rows.Add(row);
            while (_rows.childCount < rows.Count)
            {
                var line = new VisualElement();
                line.AddToClassList("debug-row");
                line.pickingMode = PickingMode.Ignore;
                line.Add(BattleLife.UI.UiKit.Text("", "debug-key"));
                line.Add(BattleLife.UI.UiKit.Text("", "debug-val"));
                _rows.Add(line);
            }
            for (int i = 0; i < _rows.childCount; i++)
            {
                var line = _rows[i];
                BattleLife.UI.UiKit.Show(line, i < rows.Count);
                if (i >= rows.Count) continue;
                ((Label)line[0]).text = rows[i].Item1;
                ((Label)line[1]).text = rows[i].Item2;
            }
        }

        /// The overlay's rows (label, value); also used by tests through the screenshots.
        System.Collections.Generic.IEnumerable<(string, string)> Lines()
        {
            var player = GameObject.FindWithTag("Player");
            var motor = player ? player.GetComponent<PlayerMotor>() : null;
            var tp = player ? player.GetComponent<BlinkTeleport>() : null;
            var rig = player ? player.GetComponent<PlayerCameraRig>() : null;
            var weapons = player ? player.GetComponent<WeaponHolder>() : null;
            var zm = ZombiesMode.Instance;
            var bm = BattleLife.BattleRoyale.BattleMode.Instance;

            yield return ("BUILD", $"v{Application.version}  |  Unity {Application.unityVersion}");
            yield return ("GPU", SystemInfo.graphicsDeviceName);
            yield return ("SCREEN", $"{Screen.width}x{Screen.height}  UI x{BattleLife.UI.UiKit.Scale:0.00}  |  {DateTime.Now:yyyy-MM-dd HH:mm:ss}");
            if (player) yield return ("POSITION", $"{player.transform.position:F1}  yaw {player.transform.eulerAngles.y:0}  pitch {rig?.Pitch:0}");
            if (motor) yield return ("MOTOR", $"{motor.State}  grounded {motor.IsGrounded}  {motor.Velocity.magnitude:0.0} m/s");
            if (tp) yield return ("TELEPORT", $"cd {tp.CooldownRemaining:0.00}s  count {tp.TeleportCount}  last {Vector3.Distance(tp.LastFrom, tp.LastTo):0.0} m");
            if (rig) yield return ("VIEW", rig.Mode.ToString());
            if (weapons?.Active != null) yield return ("WEAPON", $"{weapons.Active.Stats.name} L{weapons.Active.Level}  ammo {weapons.Active.Ammo}/{weapons.Active.MagazineSize}");
            if (zm) yield return ("ZOMBIES", $"stage {zm.Stage}  alive {ZombieAI.Alive}  to spawn {zm.RemainingToSpawn}  kills {zm.Kills}  ${zm.Money}");
            if (BossBody.Active is { } boss) yield return ("BOSS", $"{boss.Profile.displayName}  {boss.Health.Current:0}/{boss.Health.max:0}  {boss.Current?.name}  {boss.ClipTime:0.0}s");
#if UNITY_EDITOR || DEVELOPMENT_BUILD
            if (zm) yield return ("DEBUG", "B = next wave is a boss wave");
#endif
            if (bm) yield return ("BATTLE", $"alive {bm.AliveCount}  teams {bm.TeamsAlive}  phase {bm.Phase}  zone r {bm.ZoneRadius:0}");
            yield return ("BACKEND", $"{BackendService.Status}");
            yield return ("UPDATE", UpdateChecker.UpdateAvailable ? "available " + UpdateChecker.LatestVersion : "none");
        }
    }
}
