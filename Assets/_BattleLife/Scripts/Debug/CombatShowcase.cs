using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using BattleLife.Core;
using BattleLife.Player;
using BattleLife.Weapons;
using BattleLife.Zombies;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;

namespace BattleLife.DebugTools
{
    /// <summary>Scripted close-combat runs for recording and checking (dev tool, used from the editor):
    /// Washout = auto fire point blank into a standing zombie and the ground behind it;
    /// DamageNumbers = rifle body hits, head shot taps, a shotgun blast and a kill while zombies attack.
    /// Presses keys on its own virtual mouse / keyboard so the real weapon code runs.</summary>
    public class CombatShowcase : MonoBehaviour
    {
        public enum Mode { Washout, DamageNumbers }
        public Mode mode;
        /// <summary>Let zombies hurt the player (100k HP) so the hurt overlay shows. Set Backend Preview first.</summary>
        public static bool TakeHits;
        public bool Done { get; private set; }
        public string Log => string.Join("; ", _log);

        readonly List<string> _log = new();
        Keyboard _kb; Mouse _mouse;
        GameObject _player; PlayerCameraRig _rig; WeaponHolder _holder;
        FieldInfo _pitch;
        bool _fire;
        Transform _aimAt; float _aimHeight = 1.3f; Vector3? _aimPoint;
        InputSettings.EditorInputBehaviorInPlayMode _oldBehaviour; InputSettings.BackgroundBehavior _oldBackground;
        readonly List<Health> _zombies = new();

        public static CombatShowcase Run(Mode m)
        {
            var go = new GameObject("CombatShowcase");
            var c = go.AddComponent<CombatShowcase>();
            c.mode = m;
            return c;
        }

        IEnumerator Start()
        {
            _holder = FindAnyObjectByType<WeaponHolder>();
            if (!_holder) { _log.Add("no player"); Done = true; yield break; }
            _player = _holder.gameObject;
            _rig = _player.GetComponent<PlayerCameraRig>();
            _pitch = typeof(PlayerCameraRig).GetField("_pitch", BindingFlags.NonPublic | BindingFlags.Instance);
            var hp = _player.GetComponent<Health>(); hp.Invulnerable = () => true; hp.ResetHealth(100000);
            _oldBehaviour = InputSystem.settings.editorInputBehaviorInPlayMode;
            _oldBackground = InputSystem.settings.backgroundBehavior;
            InputSystem.settings.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView;
            InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
            _kb = InputSystem.AddDevice<Keyboard>("ShowcaseKeyboard2");
            _mouse = InputSystem.AddDevice<Mouse>("ShowcaseMouse2");
            GameInput.UiOpen = false;
            foreach (var z in FindObjectsByType<ZombieAI>()) Destroy(z.gameObject);
            if (ZombiesMode.Instance) ZombiesMode.Instance.enabled = false;   // no waves during the run
            yield return null;
            if (mode == Mode.Washout) yield return Washout(); else yield return DamageNumbersRun();
            _log.Add("done");
            Cleanup();
            Done = true;
        }

        Vector3 Flat => Vector3.ProjectOnPlane(_player.transform.forward, Vector3.up).normalized;

        IEnumerator Washout()
        {
            _holder.Give(WeaponCatalog.Get("wpn_ar_vanguard"));
            var z = Spawn(ZombieType.Walker, _player.transform.position + Flat * 1.4f, false, 1f);
            z.ResetHealth(1000000f);   // keeps standing for the whole burst
            _aimAt = null; _aimPoint = _player.transform.position + Flat * 2.2f;   // the ground just ahead (beside the zombie)
            _aimPoint += Vector3.Cross(Vector3.up, Flat) * 0.6f;
            yield return new WaitForSeconds(0.6f);
            _fire = true; yield return new WaitForSeconds(1.2f); _fire = false;
            _aimAt = z.transform; _aimHeight = 1.25f;                          // then point blank into the body
            yield return new WaitForSeconds(0.3f);
            _fire = true; yield return new WaitForSeconds(0.9f); _fire = false;
            yield return new WaitForSeconds(0.6f);
        }

        IEnumerator DamageNumbersRun()
        {
            var f = Flat; var side = Vector3.Cross(Vector3.up, f);
            var p0 = _player.transform.position;
            var a = Spawn(ZombieType.Walker, p0 + f * 9f - side * 3f, true, 1f);
            var b = Spawn(ZombieType.Walker, p0 + f * 8f + side * 0.5f, false, 1f);   // stands still for the head taps
            var c = Spawn(ZombieType.Runner, p0 + f * 16f + side * 4f, true, 1f);
            var d = Spawn(ZombieType.Tank, p0 + f * 15f + side * 1.5f, true, 1f);
            Spawn(ZombieType.Walker, p0 - f * 4f + side * 2f, true, 1f);               // two from behind: they reach the player
            Spawn(ZombieType.Walker, p0 - f * 4.5f - side * 2f, true, 1f);
            if (TakeHits) _player.GetComponent<Health>().Invulnerable = null;           // hurt overlay on screen (100k HP)
            _holder.Give(WeaponCatalog.Get("wpn_ar_vanguard"));
            yield return new WaitForSeconds(0.6f);
            // body hits with the rifle (auto fire merges into one growing number)
            _aimAt = d.transform; _aimHeight = 1.4f;
            yield return new WaitForSeconds(0.4f);
            _fire = true; yield return new WaitForSeconds(0.9f); _fire = false;
            // head shot taps on the still one (the second one kills)
            _aimAt = b.transform; _aimHeight = HeadHeight(b);
            yield return new WaitForSeconds(0.5f);
            for (int i = 0; i < 3 && !b.IsDead; i++) { _fire = true; yield return null; yield return null; _fire = false; yield return new WaitForSeconds(0.5f); }
            // shotgun blast into whoever is closest, at chest height
            _holder.Give(WeaponCatalog.Get("wpn_shotgun_breach"));
            yield return new WaitForSeconds(0.6f);
            for (int k = 0; k < 2; k++)
            {
                var near = Nearest(); if (near) { _aimAt = near.transform; _aimHeight = 1.1f; }
                yield return new WaitForSeconds(0.35f);
                _fire = true; yield return null; yield return null; _fire = false;
                yield return new WaitForSeconds(0.9f);
            }
            // rifle until something dies
            _holder.Give(WeaponCatalog.Get("wpn_ar_vanguard"));
            yield return new WaitForSeconds(0.5f);
            float until = Time.time + 5.5f;   // keep fighting to the end of the clip
            int alive0 = _zombies.Count(z => z && !z.IsDead);
            while (Time.time < until)
            {
                var near = Nearest();
                _aimAt = near ? near.transform : null; _aimHeight = 1.3f;
                _fire = near;
                if (_zombies.Count(z => z && !z.IsDead) < alive0 && Time.time > until - 0.8f) break;
                yield return null;
            }
            _fire = false;
            yield return new WaitForSeconds(1.0f);
            _log.Add($"alive {_zombies.Count(z => z && !z.IsDead)}/{_zombies.Count}");
        }

        static float HeadHeight(Health z)
        {
            foreach (var c in z.GetComponentsInChildren<Collider>()) if (c.name == "Head") return c.bounds.center.y - z.transform.position.y;
            return 1.65f;
        }

        Health Nearest() => _zombies.Where(z => z && !z.IsDead)
            .OrderBy(z => Vector3.Distance(z.transform.position, _player.transform.position)).FirstOrDefault();

        Health Spawn(ZombieType t, Vector3 p, bool brain, float hpScale)
        {
            if (Physics.Raycast(p + Vector3.up * 10f, Vector3.down, out var g, 30f, ~(1 << 2), QueryTriggerInteraction.Ignore)) p = g.point;
            var go = new GameObject();
            go.transform.SetPositionAndRotation(p, Quaternion.LookRotation(_player.transform.position - p));
            ZombieAI.Build(go, t, hpScale, brain, 0);   // returns null without a brain: keep the root
            var z = go.GetComponent<Health>();
            _zombies.Add(z);
            return z;
        }

        Vector3 Eye => _rig && _rig.Eye ? _rig.Eye.position : _player.transform.position + Vector3.up * 1.6f;

        void Update()
        {
            if (!_rig || Done || _mouse == null) return;
            Vector3? look = _aimAt ? _aimAt.position + Vector3.up * _aimHeight : _aimPoint;
            if (look.HasValue)
            {
                var d = look.Value - Eye;
                float yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
                float pitch = -Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg;
                _rig.SetYaw(Mathf.MoveTowardsAngle(_player.transform.eulerAngles.y, yaw, 300f * Time.deltaTime));
                if (_pitch != null) _pitch.SetValue(_rig, Mathf.MoveTowards((float)_pitch.GetValue(_rig), pitch, 200f * Time.deltaTime));
            }
            var ms = new MouseState();
            if (_fire) ms = ms.WithButton(MouseButton.Left);
            InputSystem.QueueStateEvent(_mouse, ms);
        }

        void Cleanup()
        {
            _fire = false; TakeHits = false;
            if (ZombiesMode.Instance) ZombiesMode.Instance.enabled = true;
            if (_kb != null) { InputSystem.RemoveDevice(_kb); _kb = null; }
            if (_mouse != null) { InputSystem.QueueStateEvent(_mouse, new MouseState()); InputSystem.RemoveDevice(_mouse); _mouse = null; }
            InputSystem.settings.editorInputBehaviorInPlayMode = _oldBehaviour;
            InputSystem.settings.backgroundBehavior = _oldBackground;
        }

        void OnDestroy() => Cleanup();
    }
}
