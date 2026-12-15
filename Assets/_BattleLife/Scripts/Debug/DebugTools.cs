using System;
using System.IO;
using BattleLife.Backend;
using BattleLife.Core;
using BattleLife.Player;
using BattleLife.Weapons;
using BattleLife.Zombies;
using UnityEngine;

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
        }

        public void TakeScreenshot()
        {
            Directory.CreateDirectory(ScreenshotFolder);
            var file = Path.Combine(ScreenshotFolder, $"BattleLife_{DateTime.Now:yyyyMMdd_HHmmss}.png");
            ScreenCapture.CaptureScreenshot(file);
            _toast = "Screenshot saved: " + file; _toastUntil = Time.unscaledTime + 2.5f;
        }

        void OnGUI()
        {
            if (Time.unscaledTime < _toastUntil)
                GUI.Label(new Rect(20, Screen.height - 40, 900, 30), _toast, UiStyle.Small);
            if (!OverlayOn) return;

            var player = GameObject.FindWithTag("Player");
            var motor = player ? player.GetComponent<PlayerMotor>() : null;
            var tp = player ? player.GetComponent<BlinkTeleport>() : null;
            var rig = player ? player.GetComponent<PlayerCameraRig>() : null;
            var weapons = player ? player.GetComponent<WeaponHolder>() : null;
            var zm = ZombiesMode.Instance;

            var lines =
                $"BATTLE LIFE v{Application.version}  |  Unity {Application.unityVersion}  |  {SystemInfo.graphicsDeviceName}\n" +
                $"FPS {_fps:0}  ({1000f / Mathf.Max(1, _fps):0.0} ms)  |  {Screen.width}x{Screen.height}  |  {DateTime.Now:yyyy-MM-dd HH:mm:ss}\n" +
                (player ? $"Pos {player.transform.position:F1}  Yaw {player.transform.eulerAngles.y:0}  Pitch {rig?.Pitch:0}\n" : "") +
                (motor ? $"State {motor.State}  Grounded {motor.IsGrounded}  Vel {motor.Velocity.magnitude:0.0} m/s\n" : "") +
                (tp ? $"Teleport cd {tp.CooldownRemaining:0.00}s  count {tp.TeleportCount}  last {Vector3.Distance(tp.LastFrom, tp.LastTo):0.0} m\n" : "") +
                (rig ? $"View {rig.Mode}\n" : "") +
                (weapons?.Active != null ? $"Weapon {weapons.Active.Stats.name} L{weapons.Active.Level} ammo {weapons.Active.Ammo}/{weapons.Active.MagazineSize}\n" : "") +
                (zm ? $"Stage {zm.Stage}  Alive {ZombieAI.Alive}  ToSpawn {zm.RemainingToSpawn}  Kills {zm.Kills}  Money {zm.Money}\n" : "") +
                $"Backend {BackendService.Status}  |  Update {(UpdateChecker.UpdateAvailable ? "available " + UpdateChecker.LatestVersion : "none")}";

            var r = new Rect(10, 10, 640, 200);
            GUI.Box(r, GUIContent.none, UiStyle.Panel);
            GUI.Label(new Rect(18, 14, 630, 196), lines, UiStyle.Small);
        }
    }
}
