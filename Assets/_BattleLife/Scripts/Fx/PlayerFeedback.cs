using System.Collections.Generic;
using BattleLife.Audio;
using BattleLife.Characters;
using BattleLife.Core;
using BattleLife.Player;
using BattleLife.Weapons;
using UnityEngine;

namespace BattleLife.Fx
{
    /// <summary>The local player's own sounds and effects: reload parts synced to md's arm frames, dry fire,
    /// equip, jump / land / roll / slide scrape, teleport whoosh and dissolve, hurt, low-health heartbeat,
    /// death, slide and landing dust. Added to the local player by <see cref="CombatFx"/>.</summary>
    public class PlayerFeedback : MonoBehaviour
    {
        WeaponHolder _holder;
        PlayerMotor _motor;
        Health _health;
        BlinkTeleport _blink;
        CharacterController _cc;
        CameraFeedback _cam;

        ReloadCues.Cue[] _cues;
        string _reloadClass;
        float _lastReloadP;
        readonly List<string> _crossed = new();
        bool _wasGrounded = true, _wasSliding, _wasRolling, _dead;
        float _minVy, _airTime, _stepDist, _nextHurt, _nextSlideDust;
        AudioManager.LoopVoice _slide, _heart;
        Vector3 _lastPos;

        void Start()
        {
            _holder = GetComponent<WeaponHolder>();
            _motor = GetComponent<PlayerMotor>();
            _health = GetComponent<Health>();
            _blink = GetComponent<BlinkTeleport>();
            _cc = GetComponent<CharacterController>();
            if (!TryGetComponent(out _cam)) _cam = gameObject.AddComponent<CameraFeedback>();
            if (_holder)
            {
                _holder.ReloadStarted += OnReload;
                _holder.DryFired += OnDry;
                _holder.WeaponChanged += OnEquip;
            }
            if (_blink) _blink.Teleported += OnTeleported;
            if (_health) { _health.Damaged += OnHurt; _health.Died += OnDied; }
            _lastPos = transform.position;
        }

        void OnDestroy()
        {
            if (_holder) { _holder.ReloadStarted -= OnReload; _holder.DryFired -= OnDry; _holder.WeaponChanged -= OnEquip; }
            if (_blink) _blink.Teleported -= OnTeleported;
            if (_health) { _health.Damaged -= OnHurt; _health.Died -= OnDied; }
            _slide?.Stop(); _heart?.Stop();
        }

        string Cls => FxMath.WeaponClass(_holder ? _holder.Active?.Stats.id : null);

        void OnReload()
        {
            string id = _holder.Active?.Stats.id;
            _reloadClass = FxMath.WeaponClass(id);
            var set = WeaponViews.Load() ? WeaponViews.Load().ArmsFor(id) : null;
            _cues = set != null ? ReloadCues.For(_reloadClass, set.detach, set.attach, set.frames)
                                : ReloadCues.For(_reloadClass, 13, 46, 60);
            _lastReloadP = 0f;
        }

        void OnDry() => Sfx.UI($"wpn_{Cls}_dry", 0.8f);
        void OnEquip() { _cues = null; Sfx.UI($"wpn_{Cls}_equip", 0.7f); }

        void OnTeleported(Vector3 from, Vector3 to) => CombatFx.Instance?.TeleportFx(from, to, true);

        void OnHurt(float amount)
        {
            if (_health.IsDead) return;
            _cam?.Kick(FxMath.HurtKick(amount, _health.max));
            if (Time.time < _nextHurt) return;
            _nextHurt = Time.time + 0.35f;
            Sfx.UI("ply_hurt", 0.8f);
            Sfx.UI("hit_flesh_player", 0.5f);
        }

        void OnDied(GameObject killer)
        {
            _dead = true;
            Sfx.UI("ply_death");
            _heart?.Stop(0.5f); _heart = null;
            _slide?.Stop(); _slide = null;
        }

        void Update()
        {
            if (_dead && _health && !_health.IsDead) _dead = false;   // respawned
            float dt = Time.deltaTime;

            // ---- reload parts on md's frames ----
            if (_cues != null && _holder)
            {
                if (_holder.IsReloading)
                {
                    float p = _holder.ReloadProgress;
                    _crossed.Clear();
                    ReloadCues.Crossed(_cues, _lastReloadP, p, _crossed);
                    foreach (var part in _crossed) Sfx.UI($"wpn_{_reloadClass}_{part}", 0.75f);
                    _lastReloadP = p;
                }
                else _cues = null;
            }

            // ---- movement ----
            if (_motor && _cc && !_dead)
            {
                bool grounded = _motor.IsGrounded;
                var v = _motor.Velocity;
                if (!grounded) { _airTime += dt; _minVy = Mathf.Min(_minVy, v.y); }
                if (_wasGrounded && !grounded && v.y > 2f) Sfx.UI("ply_jump", 0.6f);
                if (!_wasGrounded && grounded && _airTime > 0.25f)
                {
                    float hard = Mathf.InverseLerp(3f, 14f, -_minVy);
                    Sfx.UI("ply_land", Mathf.Lerp(0.35f, 1f, hard));
                    if (hard > 0.15f) CombatFx.Instance?.Dust(transform.position, 4 + (int)(hard * 8), 1f + hard, 0.35f + hard * 0.3f);
                    _cam?.Kick(-Mathf.Lerp(0.4f, 2.5f, hard));
                }
                if (grounded) { _airTime = 0f; _minVy = 0f; }
                _wasGrounded = grounded;

                bool rolling = _motor.State == MoveState.Roll;
                if (rolling && !_wasRolling) { Sfx.UI("ply_roll", 0.8f); CombatFx.Instance?.Dust(transform.position, 3, 0.8f); }
                _wasRolling = rolling;

                bool sliding = _motor.IsSliding;
                if (sliding && !_wasSliding) _slide = AudioManager.Instance?.StartLoop("ply_slide_loop", transform, 0.8f, true, 0.05f);
                if (!sliding && _wasSliding) { _slide?.Stop(0.2f); _slide = null; }
                if (sliding && _slide != null) _slide.Volume = Mathf.Clamp01(new Vector2(v.x, v.z).magnitude / 9f) * 0.9f;
                if (sliding && Time.time >= _nextSlideDust)
                {
                    _nextSlideDust = Time.time + 0.06f;
                    CombatFx.Instance?.Dust(transform.position + transform.forward * 0.3f, 1, 0.6f, 0.3f);
                }
                _wasSliding = sliding;

                // No md body (graybox): footsteps by distance. With a body, its foot plants do it (CombatFx).
                if (!GetComponent<CharacterAnimator>() && grounded && !sliding && !rolling)
                {
                    _stepDist += new Vector2(v.x, v.z).magnitude * dt;
                    float stride = _motor.State == MoveState.Sprint ? 2.1f : _motor.State == MoveState.Sneak ? 1.0f : 1.6f;
                    if (_stepDist > stride)
                    {
                        _stepDist = 0f;
                        var am = AudioManager.Instance;
                        am?.Play(Surfaces.StepKey(Surfaces.Ground(transform.position)), transform.position, _motor.State == MoveState.Sneak ? 0.25f : 0.65f);
                    }
                }
            }

            // ---- heartbeat under 30 % health ----
            if (_health && !_dead)
            {
                float hp = _health.max > 0 ? _health.Current / _health.max : 1f;
                bool low = hp < 0.3f;
                if (low && _heart == null) _heart = AudioManager.Instance?.StartLoop("ply_heartbeat_loop", null, 0f, true, 0.5f);
                if (_heart != null)
                {
                    _heart.Volume = low ? Mathf.Lerp(0.5f, 1f, 1f - hp / 0.3f) : 0f;
                    if (!low) { _heart.Stop(0.6f); _heart = null; }
                }
            }
            _lastPos = transform.position;
        }
    }
}
