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
    /// <summary>Plays the audio/VFX showcase in a running Zombies match by pressing keys on its own virtual
    /// keyboard and mouse, so the real paths run (fire, reload, sprint, teleport, weapon switch): rifle at a
    /// wall, reload, sprint, zombies walking in and shot (blood, a kill), a teleport, then the pistol.
    /// The player is made invulnerable. Dev tool only (used by the editor recorder).</summary>
    public class AudioVfxShowcase : MonoBehaviour
    {
        public float Length = 19f;
        public bool Done { get; private set; }
        public string Log => string.Join("; ", _log);

        readonly List<string> _log = new();
        Keyboard _kb;
        Mouse _mouse;
        GameObject _player;
        PlayerCameraRig _rig;
        WeaponHolder _holder;
        readonly HashSet<Key> _keys = new();
        bool _fire;
        Vector3? _aim;
        Transform _aimAt;
        FieldInfo _pitch;
        InputSettings.EditorInputBehaviorInPlayMode _oldBehaviour;
        InputSettings.BackgroundBehavior _oldBackground;
        readonly List<ZombieAI> _zombies = new();

        IEnumerator Start()
        {
            _holder = FindAnyObjectByType<WeaponHolder>();
            if (!_holder) { _log.Add("no player"); Done = true; yield break; }
            _player = _holder.gameObject;
            _rig = _player.GetComponent<PlayerCameraRig>();
            _pitch = typeof(PlayerCameraRig).GetField("_pitch", BindingFlags.NonPublic | BindingFlags.Instance);
            if (_player.TryGetComponent<Health>(out var hp)) hp.ResetHealth(100000);

            _oldBehaviour = InputSystem.settings.editorInputBehaviorInPlayMode;
            _oldBackground = InputSystem.settings.backgroundBehavior;
            InputSystem.settings.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView;
            InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
            _kb = InputSystem.AddDevice<Keyboard>("ShowcaseKeyboard");
            _mouse = InputSystem.AddDevice<Mouse>("ShowcaseMouse");
            GameInput.UiOpen = false;

            // clear the stage: no stray zombies in the first seconds
            foreach (var z in FindObjectsByType<ZombieAI>()) Destroy(z.gameObject);
            _holder.Give(WeaponCatalog.Get("wpn_ar_vanguard"));
            float t0 = Time.time;

            // 1. rifle bursts into the nearest wall (impacts, holes, casings)
            var wall = FindWall();
            _aim = wall; _log.Add(wall.HasValue ? $"wall {Vector3.Distance(wall.Value, Eye):0.0} m" : "no wall");
            for (int b = 0; b < 3; b++) { _fire = true; yield return new WaitForSeconds(0.55f); _fire = false; yield return new WaitForSeconds(0.25f); }

            // 2. reload
            yield return Tap(Key.R);
            yield return new WaitForSeconds(2.3f);

            // 3. sprint (footsteps) along open ground, zombies spawn ahead
            var dir = OpenDirection();
            _aim = Eye + dir * 20f + Vector3.down * 1.2f;
            Hold(Key.W, Key.LeftShift);
            SpawnZombies(_player.transform.position + dir * 22f, dir);
            yield return new WaitForSeconds(2.6f);
            Release(Key.LeftShift, Key.W);
            _log.Add($"zombies {_zombies.Count}");

            // 4. shoot the zombies as they come (blood, kill)
            float until = Time.time + 5f;
            while (Time.time < until)
            {
                _zombies.RemoveAll(z => !z || !z.GetComponent<Health>() || z.GetComponent<Health>().IsDead);
                var target = _zombies.OrderBy(z => Vector3.Distance(z.transform.position, _player.transform.position)).FirstOrDefault();
                _aimAt = target ? target.transform : null;
                _fire = target && Vector3.Distance(target.transform.position, _player.transform.position) < 18f;
                yield return null;
            }
            _fire = false; _aimAt = null;

            // 5. teleport forward (double Shift)
            dir = OpenDirection();
            _aim = Eye + dir * 20f;
            yield return new WaitForSeconds(0.3f);
            yield return Tap(Key.LeftShift);
            yield return new WaitForSeconds(0.08f);
            yield return Tap(Key.LeftShift);
            yield return new WaitForSeconds(1.0f);

            // 6. pistol
            yield return Tap(Key.Digit1);
            yield return new WaitForSeconds(0.6f);
            var w2 = FindWall();
            _aim = w2 ?? Eye + dir * 10f;
            for (int i = 0; i < 4; i++) { _fire = true; yield return null; yield return null; _fire = false; yield return new WaitForSeconds(0.3f); }

            while (Time.time - t0 < Length) yield return null;
            _log.Add($"done after {Time.time - t0:0.0} s");
            Cleanup();
            Done = true;
        }

        Vector3 Eye => _rig && _rig.Eye ? _rig.Eye.position : _player.transform.position + Vector3.up * 1.6f;

        void Update()
        {
            if (!_rig || Done) return;
            Vector3? look = _aimAt ? _aimAt.position + Vector3.up * 1.3f : _aim;
            if (look.HasValue)
            {
                var d = look.Value - Eye;
                float yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
                float pitch = -Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg;
                float cur = _player.transform.eulerAngles.y;
                _rig.SetYaw(Mathf.MoveTowardsAngle(cur, yaw, 200f * Time.deltaTime));
                if (_pitch != null) _pitch.SetValue(_rig, Mathf.MoveTowards((float)_pitch.GetValue(_rig), pitch, 120f * Time.deltaTime));
            }
            var ms = new MouseState();
            if (_fire) ms = ms.WithButton(MouseButton.Left);
            InputSystem.QueueStateEvent(_mouse, ms);
        }

        void Hold(params Key[] k) { foreach (var x in k) _keys.Add(x); PushKeys(); }
        void Release(params Key[] k) { foreach (var x in k) _keys.Remove(x); PushKeys(); }
        void PushKeys() => InputSystem.QueueStateEvent(_kb, new KeyboardState(_keys.ToArray()));

        IEnumerator Tap(Key k)
        {
            Hold(k); yield return null; yield return null;
            Release(k); yield return null;
        }

        Vector3? FindWall()
        {
            Vector3? best = null; float bestD = 99f;
            for (int i = 0; i < 16; i++)
            {
                var d = Quaternion.Euler(0, i * 22.5f, 0) * Vector3.forward;
                if (Physics.Raycast(Eye, d, out var h, 25f, ~(1 << 2), QueryTriggerInteraction.Ignore)
                    && !h.collider.GetComponentInParent<Health>() && h.distance > 3f && h.distance < bestD)
                { bestD = h.distance; best = h.point - Vector3.up * 0.2f; }
            }
            return best;
        }

        Vector3 OpenDirection()
        {
            Vector3 best = _player.transform.forward; float bestD = -1f;
            for (int i = 0; i < 16; i++)
            {
                var d = Quaternion.Euler(0, i * 22.5f, 0) * Vector3.forward;
                float dist = Physics.Raycast(Eye, d, out var h, 40f, ~(1 << 2), QueryTriggerInteraction.Ignore) ? h.distance : 40f;
                if (dist > bestD + 0.5f) { bestD = dist; best = d; }
            }
            return best;
        }

        void SpawnZombies(Vector3 center, Vector3 dir)
        {
            var side = Vector3.Cross(Vector3.up, dir);
            var types = new[] { ZombieType.Walker, ZombieType.Runner, ZombieType.Walker, ZombieType.Tank };
            for (int i = 0; i < types.Length; i++)
            {
                var p = center + side * ((i - 1.5f) * 2.2f) + dir * (i % 2) * 2f;
                if (Physics.Raycast(p + Vector3.up * 10f, Vector3.down, out var g, 30f, ~(1 << 2), QueryTriggerInteraction.Ignore)) p = g.point;
                var go = new GameObject();
                go.transform.SetPositionAndRotation(p, Quaternion.LookRotation(-dir));
                _zombies.Add(ZombieAI.Build(go, types[i], 0.6f, true));
            }
        }

        void Cleanup()
        {
            _fire = false;
            if (_kb != null) { InputSystem.QueueStateEvent(_kb, new KeyboardState()); InputSystem.RemoveDevice(_kb); _kb = null; }
            if (_mouse != null) { InputSystem.RemoveDevice(_mouse); _mouse = null; }
            InputSystem.settings.editorInputBehaviorInPlayMode = _oldBehaviour;
            InputSystem.settings.backgroundBehavior = _oldBackground;
        }

        void OnDestroy() => Cleanup();
    }
}
