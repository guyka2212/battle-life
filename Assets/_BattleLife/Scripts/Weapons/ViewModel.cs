using BattleLife.Characters;
using BattleLife.Core;
using BattleLife.Player;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;
using UnityEngine.Rendering;

namespace BattleLife.Weapons
{
    /// <summary>What you see in first person: md's arms (SK_FP_Arms, in the equipped character skin) holding the gun
    /// in hand on Socket_Weapon, animated from the weapon state (idle / walk by speed, fire on every shot, reload
    /// timed to the reload with the magazine riding the Prop_Mag bone). Right mouse = aim down sights: the whole
    /// arms rig moves so the gun's sight (Socket_ADS) sits on the camera axis at eyeRelief, the view zooms in
    /// and a red dot lights up. Without md's arms it falls back to the bare gun under the camera.
    /// In third person, aiming switches to the sight view while the button is held.</summary>
    [RequireComponent(typeof(PlayerCameraRig), typeof(WeaponHolder))]
    public class ViewModel : MonoBehaviour
    {
        public const float HipFov = 78f;
        /// Bare-gun hip placement (no arms model).
        public Vector3 hipOffset = new(0.15f, -0.16f, 0.30f);
        /// Arms rig nudge at the hip, camera space (md's rig already puts FP_Root at the eye).
        public Vector3 armsHipOffset = new(0f, 0f, 0f);
        public float eyeRelief = 0.13f;     // sight window distance in front of the eye when aiming
        public float adsTime = 0.14f;       // seconds to raise the sight
        public float adsSensitivity = 0.6f; // mouse speed while aiming
        /// Ground speed at which the arms' walk clip plays at rate 1 (md's A_FP_*_Walk: one 1 s cycle).
        public float armsWalkClipSpeed = 4.5f;
        /// A soft fill on the arms and gun only (its own rendering layer), so they don't go black against a low sun.
        public float viewModelFillLumen = 15000f;   // tuned by eye at sunset: readable, still darker than sunlit parts
        public const int ViewModelLightLayer = 1 << 7;

        /// 0 = hip, 1 = fully aimed.
        public float Ads { get; private set; }
        public bool Aiming => Ads > 0.5f;
        public Vector3 MuzzlePosition => _muzzle ? _muzzle.position : _rig.Cam.transform.position + _rig.Cam.transform.forward * 0.4f;
        /// Dual pistols: the left gun's muzzle for left-hand shots (the right one while md's arms have no left socket).
        public Vector3 MuzzlePositionFor(GunHand hand) => hand == GunHand.Left && _muzzleL ? _muzzleL.position : MuzzlePosition;
        /// The dual pistols' left gun in first person (needs md's Socket_Weapon_L on the arms).
        public Transform GunL => _gunL;
        /// For tests and the debug overlay.
        public bool HasArms => _arms;
        public Transform Gun => _gun;
        public Transform Pivot => _pivot;
        public Transform SightPoint => _sightT;
        public bool MagOnHand => _magOnHand;
        public float WalkWeight => _walkW;
        public string ArmsClipSet => _set?.set;
        /// For tests, probes and the debug overlay: a layer of the arms graph (0 idle/walk, 1 aimed hold, 2 fire, 3 reload, 4 draw).
        public float ArmsLayerWeight(int layer) => _layers.IsValid() && layer < _layers.GetInputCount() ? _layers.GetInputWeight(layer) : 0f;
        /// The shot clips on the fire layer now (hip, aimed).
        public string FireClip => _fire.IsValid() ? _fire.GetAnimationClip().name : null;
        public string AdsFireClip => _adsFire.IsValid() ? _adsFire.GetAnimationClip().name : null;

        PlayerCameraRig _rig;
        WeaponHolder _holder;
        PlayerMotor _motor;
        Transform _pivot, _arms, _socketCam, _socketWpn, _propMag;
        Transform _gun, _ads, _muzzle, _dot, _sightT, _mag;
        Transform _socketWpnL, _propMagL, _gunL, _muzzleL, _magL;
        Vector3 _magLPos; Quaternion _magLRot;
        bool _magLOnHand;
        float _kickSide = 1f;
        Vector3 _sight;   // gun space: centre of the sight window, the point that lines up with the eye
        Vector3 _magPos; Quaternion _magRot;
        bool _magOnHand;
        string _shownId, _shownSkin, _shownWpnSkin;
        float _kick, _bob, _fireT = 99f, _walkW, _walkTime, _reloadW;
        Color? _shownTint;

        PlayableGraph _graph;
        AnimationLayerMixerPlayable _layers;
        AnimationMixerPlayable _loco;
        AnimationClipPlayable _idle, _walk, _fire, _reload, _fireR, _fireL;
        /// md's aimed clips: the held sight pose, the aimed shots (per hand) and the draw.
        AnimationClipPlayable _adsHold, _adsFire, _adsFireR, _adsFireL, _equip;
        /// Fire layer: input 0 the hip shot, input 1 the aimed shot, blended by the aim.
        AnimationMixerPlayable _fireMix;
        Transform _pump; Vector3 _pumpRest;   // md's moving part (SM_Wpn_Shotgun_Pump), driven by the fire clip's pump_mm
        Transform _cover; Quaternion _coverRest;   // md's LMG feed cover (SM_Wpn_LMG_Cover), opened by the reload's cover_deg
        float _equipT = 99f;
        WeaponViews.ArmsSet _set;
        // layer order of the arms graph
        const int LayerLoco = 0, LayerAds = 1, LayerFire = 2, LayerReload = 3, LayerEquip = 4, LayerCount = 5;

        void Awake()
        {
            _rig = GetComponent<PlayerCameraRig>();
            _holder = GetComponent<WeaponHolder>();
            _motor = GetComponent<PlayerMotor>();
        }

        void OnEnable()
        {
            _holder.Fired += OnFired;
            WeaponSkinLoadout.Changed += OnSkinsChanged;
        }

        void OnDisable()
        {
            _holder.Fired -= OnFired;
            WeaponSkinLoadout.Changed -= OnSkinsChanged;
        }

        void OnDestroy() => DestroyGraph();

        void OnFired()
        {
            _fireT = 0f;
            // a shot cuts the draw short (its fade starts now), so the recoil shows
            if (_equip.IsValid()) _equipT = Mathf.Max(_equipT, _equip.GetAnimationClip().length);
        }
        void OnSkinsChanged() => _shownId = null;   // rebuild with the new look

        public void Kick() => Kick(GunHand.Right);

        /// A shot: recoil (the left gun's kicks the other way) and, with md's per-hand clips, that hand's fire clip.
        public void Kick(GunHand hand)
        {
            _kick = 1f;
            hand = DualPistol.ViewHand(hand, _gunL);
            _kickSide = _gunL ? DualPistol.EjectSide(hand) : 0f;
            if (!_graph.IsValid()) return;
            if (_fireL.IsValid() && _fireR.IsValid()) _fire = SwapFire(_fire, hand == GunHand.Left ? _fireL : _fireR, 0);
            if (_adsFireL.IsValid() && _adsFireR.IsValid()) _adsFire = SwapFire(_adsFire, hand == GunHand.Left ? _adsFireL : _adsFireR, 1);
        }

        /// Puts that hand's shot clip on the fire mixer's input (0 hip, 1 aimed).
        AnimationClipPlayable SwapFire(AnimationClipPlayable current, AnimationClipPlayable want, int input)
        {
            if (current.Equals(want)) return current;
            float w = _fireMix.GetInputWeight(input);
            _graph.Disconnect(_fireMix, input);
            _graph.Connect(want, 0, _fireMix, input);
            _fireMix.SetInputWeight(input, w);
            return want;
        }

        void Update()
        {
            bool wants = !GameInput.UiOpen && !DeadCheck.IsDead(gameObject) && GameInput.Aim.IsPressed()
                         && !_holder.IsReloading && _rig.Mode != ViewMode.SecondPerson && (_motor == null || !_motor.IsSliding);
            Ads = Mathf.MoveTowards(Ads, wants ? 1f : 0f, Time.deltaTime / adsTime);
            _rig.ForceFirstPerson = Ads > 0.5f && _rig.Mode == ViewMode.ThirdPerson;
            _rig.SensitivityScale = Mathf.Lerp(1f, adsSensitivity, Ads);
            string id = _holder.Active?.Stats.id;
            _rig.Cam.fieldOfView = Mathf.Lerp(GameSettings.FieldOfView, WeaponViews.AdsFov(id), ViewModelMath.AdsBlend(Ads));
            DriveAnimation(Time.deltaTime);
        }

        /// Sets this frame's clip weights and times; the graph evaluates before LateUpdate.
        void DriveAnimation(float dt)
        {
            if (!_graph.IsValid() || _set == null) return;
            float speed = _motor ? new Vector2(_motor.Velocity.x, _motor.Velocity.z).magnitude : 0f;
            bool grounded = !_motor || _motor.IsGrounded;
            float fireLen = _fire.IsValid() ? _fire.GetAnimationClip().length : 0f;
            var w = ViewModelMath.Weights(speed, grounded, Ads, _holder.IsReloading, _fireT, fireLen, _walkW, _reloadW, dt);
            _walkW = w.walk; _reloadW = w.reload;
            _loco.SetInputWeight(0, 1f - _walkW);
            _loco.SetInputWeight(1, _walkW);
            _walkTime += dt * ViewModelMath.WalkRate(speed, armsWalkClipSpeed);
            if (_set.walk) _walk.SetTime(Mathf.Repeat(_walkTime, _set.walk.length));

            // Aimed hold: in on the camera's own curve (SmoothStep of Ads over adsTime), so arms and zoom move together.
            float aim = ViewModelMath.AdsBlend(Ads);
            if (_adsHold.IsValid()) _layers.SetInputWeight(LayerAds, aim);

            _fireT += dt;
            if (_fire.IsValid())
            {
                _fire.SetTime(Mathf.Min(_fireT, fireLen));
                float aimedShot = _adsFire.IsValid() ? aim : 0f;
                if (_adsFire.IsValid()) _adsFire.SetTime(Mathf.Min(_fireT, _adsFire.GetAnimationClip().length));
                _fireMix.SetInputWeight(0, 1f - aimedShot);
                _fireMix.SetInputWeight(1, aimedShot);
                _layers.SetInputWeight(LayerFire, w.fire);
            }
            if (_pump)
            {
                // md's pump_mm for the hip fire clip, at the clip's own time, scaled by the fire layer and out during a reload
                var curve = _fire.IsValid() ? WeaponViews.Load()?.PumpFor(_fire.GetAnimationClip().name) : null;
                _pump.localPosition = ViewModelMath.PumpPosition(_pumpRest, curve, Mathf.Min(_fireT, fireLen), w.fire, _reloadW);
            }
            if (_cover)
            {
                // closed the moment the reload ends or is cancelled (and when dead); a weapon switch rebuilds the gun at rest
                bool reloading = _holder.IsReloading && !DeadCheck.IsDead(gameObject);
                var cover = _set.reload ? WeaponViews.Load()?.CoverFor(_set.reload.name) : null;
                _cover.localRotation = ViewModelMath.CoverRotation(_coverRest, cover, reloading ? _holder.ReloadProgress : -1f);
            }
            if (_reload.IsValid())
            {
                float p = _holder.IsReloading ? _holder.ReloadProgress : 1f;
                _reload.SetTime(p * _set.reload.length);
                _layers.SetInputWeight(LayerReload, _reloadW);
            }
            if (_equip.IsValid())
            {
                float len = _equip.GetAnimationClip().length;
                if (_holder.IsReloading) _equipT = Mathf.Max(_equipT, len);   // a reload takes over from the draw
                _equipT += dt;
                _equip.SetTime(Mathf.Min(_equipT, len));
                _layers.SetInputWeight(LayerEquip, ViewModelMath.EquipWeight(_equipT, len));
            }
        }

        void LateUpdate()
        {
            string id = _holder.Active?.Stats.id;
            string skin = Network.NetBootstrap.LocalSkin;
            var tint = TeamColors.For(TeamColors.LocalTeam);
            if (id != _shownId || skin != _shownSkin || tint != _shownTint) Rebuild(id, skin, tint);
            if (!_gun) return;
            // dead (downed, eliminated, spectating): no arms or guns in the death view; back on revive / respawn
            bool firstPerson = ViewModelMath.ShowArms(_rig.EffectiveMode, DeadCheck.IsDead(gameObject));
            _pivot.gameObject.SetActive(firstPerson);
            if (!firstPerson) return;

            float dt = Time.deltaTime;
            _kick = Mathf.MoveTowards(_kick, 0f, dt * 9f);
            float speed = _motor ? new Vector2(_motor.Velocity.x, _motor.Velocity.z).magnitude : 0f;
            if (_motor && _motor.IsGrounded) _bob += dt * speed * 1.6f;
            float bobAmt = Mathf.Lerp(_arms ? 0.5f : 1f, 0.08f, Ads) * Mathf.Clamp01(speed / 6f);   // the arms' walk clip already sways
            var bob = new Vector3(Mathf.Sin(_bob) * 0.012f, -Mathf.Abs(Mathf.Cos(_bob)) * 0.010f, 0f) * bobAmt;
            float k = ViewModelMath.AdsBlend(Ads);

            UpdateMagazine();

            Vector3 pos; Quaternion rot;
            if (_arms)
            {
                // Hip: md's Socket_Camera on the eye. Aimed: the sight point on the camera axis, eyeRelief ahead.
                // Both are solved from this frame's animated pose, so the sight stays centred whatever the clip does.
                var pivotInv = _pivot.worldToLocalMatrix;
                var cam = pivotInv * _socketCam.localToWorldMatrix;
                var sight = pivotInv * _sightT.localToWorldMatrix;
                ViewModelMath.Solve(cam, out var hipPos, out var hipRot);
                hipPos += armsHipOffset + ViewModelMath.HipNudge(_set.set);
                ViewModelMath.Solve(sight, out var adsPos, out var adsRot, new Vector3(0, 0, eyeRelief));
                pos = Vector3.Lerp(hipPos, adsPos, k);
                rot = Quaternion.Slerp(hipRot, adsRot, k);
                float kickAmt = Mathf.Lerp(0.35f, 1f, k);   // the fire clip already recoils at the hip
                pos += bob + new Vector3(0, 0, -0.04f * _kick * kickAmt);
                float tilt = ViewModelMath.KickTilt(k, kickAmt);
                rot = Quaternion.Euler(-4f * _kick * tilt, 1.5f * _kick * tilt * _kickSide, 0) * rot;
            }
            else
            {
                var adsPos = new Vector3(0, 0, eyeRelief) - _sight;
                pos = Vector3.Lerp(hipOffset, adsPos, k) + bob + new Vector3(0, 0, -0.04f * _kick);
                rot = Quaternion.Slerp(Quaternion.Euler(1.5f, -3f, 0f), Quaternion.identity, k) * Quaternion.Euler(-4f * _kick * ViewModelMath.KickTilt(k, 1f), 0, 0);
            }
            _pivot.localPosition = pos;
            _pivot.localRotation = rot;
            if (_dot) _dot.gameObject.SetActive(Ads > 0.85f);
        }

        /// Reload: the gun's *_Mag rides md's Prop_Mag bone between the detach and attach frames.
        void UpdateMagazine()
        {
            // Dual pistols: the left gun's magazine rides md's Prop_Mag_L the same way (both drop on one reload).
            if (_magL && _propMagL && _set != null)
            {
                bool onL = _holder.IsReloading && ViewModelMath.MagOnHand(_holder.ReloadProgress, _set.detach, _set.attach, _set.frames);
                if (onL != _magLOnHand)
                {
                    _magLOnHand = onL;
                    if (onL) _magL.SetParent(_propMagL, true);
                    else { _magL.SetParent(_gunL, false); _magL.localPosition = _magLPos; _magL.localRotation = _magLRot; }
                }
            }
            if (!_mag || !_propMag || _set == null) return;
            bool onHand = _holder.IsReloading && !DeadCheck.IsDead(gameObject)
                          && ViewModelMath.MagOnHand(_holder.ReloadProgress, _set.detach, _set.attach, _set.frames);
            if (onHand == _magOnHand) return;
            _magOnHand = onHand;
            if (onHand) _mag.SetParent(_propMag, true);
            else
            {
                _mag.SetParent(_gun, false);
                _mag.localPosition = _magPos;
                _mag.localRotation = _magRot;
            }
        }

        void Rebuild(string id, string skin, Color? tint)
        {
            bool newGun = id != _shownId;   // the draw plays on a weapon change, not on a new skin or team colour
            if (newGun) _fireT = 99f;       // no leftover shot (or pump stroke) from the gun before
            _shownId = id; _shownSkin = skin; _shownTint = tint;
            DestroyGraph();
            if (_pivot) Destroy(_pivot.gameObject);
            _pivot = _arms = _socketCam = _socketWpn = _propMag = null;
            _socketWpnL = _propMagL = _gunL = _muzzleL = _magL = null; _magLOnHand = false;
            _gun = _ads = _muzzle = _dot = _sightT = _mag = _pump = _cover = null;
            _set = null; _magOnHand = false;
            var views = WeaponViews.Load();
            var prefab = views ? views.ModelFor(id) : null;
            if (!prefab || id == null) return;

            _pivot = new GameObject("ViewModel").transform;
            _pivot.SetParent(_rig.Cam.transform, false);
            _pivot.gameObject.layer = 2;
            _set = views.arms ? views.ArmsFor(id) : null;
            if (_set != null) BuildArms(views, skin, tint);

            var go = Instantiate(prefab, _socketWpn ? _socketWpn : _pivot, false);
            go.name = "ViewModel_" + id;
            _gun = go.transform;
            _gun.localPosition = Vector3.zero;
            _gun.localRotation = Quaternion.identity;
            WeaponSkinSet.Load()?.Apply(go, WeaponSkinLoadout.LocalSkinFor(id), prefab.name);
            AmmoDisplay.Attach(go, _holder, id);   // md's live counter (no-op on guns without M_Wpn_Display)
            foreach (var t in go.GetComponentsInChildren<Transform>(true))
            {
                if (t.name.StartsWith("Socket_ADS")) _ads = t;
                else if (t.name.StartsWith("Socket_Muzzle") || (t.name == "Muzzle" && !_muzzle)) _muzzle = t;
                else if (t.name.EndsWith("_Mag") && t.parent == _gun) _mag = t;
                else if (t.name.EndsWith("_Pump") && t.parent == _gun) { _pump = t; _pumpRest = t.localPosition; }
                else if (t.name.EndsWith("_Cover") && t.parent == _gun) { _cover = t; _coverRest = t.localRotation; }
            }
            if (_mag) { _magPos = _mag.localPosition; _magRot = _mag.localRotation; }
            if (DualPistol.IsDualView(id) && _socketWpnL) BuildLeftGun(prefab, id);

            float adsZ = _ads ? _ads.localPosition.z : 0.05f;
            // A model with a real open sight (md gives its lens a material named "Glass") is aimed through
            // its own Socket_ADS. Older solid optics get an open holo frame mounted on top instead.
            bool realSight = _ads && System.Array.Exists(go.GetComponentsInChildren<Renderer>(true),
                r => System.Array.Exists(r.sharedMaterials, m => m && m.name.Contains("Glass")));
            if (realSight) _sight = _ads.localPosition;
            else BuildHoloFrame(views.ClearFor(prefab), adsZ);
            _sightT = new GameObject("SightPoint").transform;
            _sightT.SetParent(_gun, false);
            _sightT.localPosition = _sight;
            AddRedDot(ViewModelMath.RedDotScale(id));
            PrepareRenderers(_pivot.gameObject);
            AddFill();
            if (_set != null) BuildGraph(newGun);
        }

        /// The dual pistols' left gun on md's Socket_Weapon_L, same skin, its magazine on Prop_Mag_L for reloads.
        void BuildLeftGun(GameObject prefab, string id)
        {
            var go = Instantiate(prefab, _socketWpnL, false);
            go.name = "ViewModelL_" + id;
            _gunL = go.transform;
            _gunL.localPosition = Vector3.zero;
            _gunL.localRotation = Quaternion.identity;
            WeaponSkinSet.Load()?.Apply(go, WeaponSkinLoadout.LocalSkinFor(id), prefab.name);
            foreach (var t in go.GetComponentsInChildren<Transform>(true))
            {
                if (t.name.StartsWith("Socket_Muzzle") || (t.name == "Muzzle" && !_muzzleL)) _muzzleL = t;
                else if (t.name.EndsWith("_Mag") && t.parent == _gunL) _magL = t;
            }
            if (_magL) { _magLPos = _magL.localPosition; _magLRot = _magL.localRotation; }
        }

        void BuildArms(WeaponViews views, string skin, Color? tint)
        {
            var arms = Instantiate(views.arms, _pivot, false);
            arms.name = "FP_Arms";
            _arms = arms.transform;
            foreach (var t in arms.GetComponentsInChildren<Transform>(true))
            {
                if (t.name == "Socket_Camera") _socketCam = t;
                else if (t.name == "Socket_Weapon") _socketWpn = t;
                else if (t.name == "Prop_Mag") _propMag = t;
                else if (t.name == DualPistol.FpSocketL) _socketWpnL = t;
                else if (t.name == DualPistol.FpMagL) _propMagL = t;
            }
            if (!_socketCam || !_socketWpn) { Destroy(arms); _arms = null; _set = null; return; }
            var mat = TeamTint.Variant(views.ArmsMaterial(skin), views.armsTeamMask, tint);
            foreach (var r in arms.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                if (mat) r.sharedMaterial = mat;
                r.updateWhenOffscreen = true;   // right at the near plane: never culled by stale bounds
            }
        }

        void BuildGraph(bool draw)
        {
            var anim = _arms.GetComponent<Animator>();
            if (!anim) anim = _arms.gameObject.AddComponent<Animator>();   // (Unity null: no ?? on components)
            anim.applyRootMotion = false;
            anim.runtimeAnimatorController = null;
            anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            _graph = PlayableGraph.Create("FP_Arms");
            _graph.SetTimeUpdateMode(DirectorUpdateMode.GameTime);
            var output = AnimationPlayableOutput.Create(_graph, "arms", anim);
            // 0 idle/walk, 1 aimed hold, 2 fire (hip/aimed), 3 reload, 4 draw
            _layers = AnimationLayerMixerPlayable.Create(_graph, LayerCount);
            _loco = AnimationMixerPlayable.Create(_graph, 2);
            _idle = Clip(_set.idle, true);
            _walk = Clip(_set.walk ? _set.walk : _set.idle, false);
            _graph.Connect(_idle, 0, _loco, 0);
            _graph.Connect(_walk, 0, _loco, 1);
            _loco.SetInputWeight(0, 1f);
            _graph.Connect(_loco, 0, _layers, LayerLoco);
            _layers.SetInputWeight(LayerLoco, 1f);
            _adsHold = _adsFire = _adsFireR = _adsFireL = _equip = default;
            _fire = _fireR = _fireL = default;
            if (_set.ads)
            {
                _adsHold = Clip(_set.ads, true);
                _graph.Connect(_adsHold, 0, _layers, LayerAds);
            }
            if (_set.fire)
            {
                // The pair (left gun built) uses md's per-hand shots; one pistol keeps the single-gun clip.
                bool pair = _gunL && _set.fireL;
                _fireMix = AnimationMixerPlayable.Create(_graph, 2);
                _fire = _fireR = Clip(pair && _set.fireR ? _set.fireR : _set.fire, false);
                _graph.Connect(_fire, 0, _fireMix, 0);
                // the other hand's clip waits unconnected until that hand shoots
                if (pair) _fireL = Clip(_set.fireL, false);
                if (_set.adsFire)
                {
                    _adsFire = _adsFireR = Clip(_set.adsFire, false);
                    _graph.Connect(_adsFire, 0, _fireMix, 1);
                    if (pair && _set.adsFireL) _adsFireL = Clip(_set.adsFireL, false);
                }
                _fireMix.SetInputWeight(0, 1f);
                _graph.Connect(_fireMix, 0, _layers, LayerFire);
            }
            if (_set.reload)
            {
                _reload = Clip(_set.reload, false);
                _graph.Connect(_reload, 0, _layers, LayerReload);
            }
            if (_set.equip)
            {
                _equip = Clip(_set.equip, false);
                _graph.Connect(_equip, 0, _layers, LayerEquip);
                _equipT = draw ? 0f : 99f;
                _layers.SetInputWeight(LayerEquip, ViewModelMath.EquipWeight(_equipT, _set.equip.length));
            }
            output.SetSourcePlayable(_layers);
            _graph.Play();
            _graph.Evaluate(0f);
        }

        AnimationClipPlayable Clip(AnimationClip c, bool runs)
        {
            var p = AnimationClipPlayable.Create(_graph, c);
            if (!runs) p.SetSpeed(0);   // time set by hand from the weapon state
            return p;
        }

        void DestroyGraph()
        {
            if (_graph.IsValid()) _graph.Destroy();
        }

        /// Ignore Raycast (never blocks our own shots or interaction rays), no shadows, no colliders.
        static void PrepareRenderers(GameObject root)
        {
            foreach (var t in root.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = 2;
            foreach (var c in root.GetComponentsInChildren<Collider>(true)) Destroy(c);
            foreach (var r in root.GetComponentsInChildren<Renderer>(true))
            {
                r.shadowCastingMode = ShadowCastingMode.Off;
                r.receiveShadows = true;
                r.renderingLayerMask |= ViewModelLightLayer;   // also lit by the view model's own fill
            }
            foreach (var lg in root.GetComponentsInChildren<LODGroup>(true)) lg.enabled = false;
        }

        void BuildHoloFrame(float clear, float adsZ)
        {
            const float w = 0.036f, h = 0.028f, bar = 0.0018f, depth = 0.005f;
            float z = adsZ + 0.03f;
            _sight = new Vector3(0, clear + 0.002f + bar + h / 2f, z);
            var frameMat = GrayboxMaterials.LitColor(new Color(0.07f, 0.075f, 0.08f));
            void Box(string n, Vector3 c, Vector3 size, Material m)
            {
                var b = GameObject.CreatePrimitive(PrimitiveType.Cube);
                Destroy(b.GetComponent<Collider>());
                b.name = n;
                b.transform.SetParent(_gun, false);
                b.transform.localPosition = c;
                b.transform.localScale = size;
                b.GetComponent<MeshRenderer>().sharedMaterial = m;
            }
            Box("Holo_Base", new Vector3(0, clear + 0.001f, z - 0.01f), new Vector3(w + 2 * bar, 0.004f, 0.03f), frameMat);
            Box("Holo_Bottom", new Vector3(0, _sight.y - h / 2f - bar / 2f, z), new Vector3(w + 2 * bar, bar, depth), frameMat);
            Box("Holo_Top", new Vector3(0, _sight.y + h / 2f + bar / 2f, z), new Vector3(w + 2 * bar, bar, depth * 2f), frameMat);
            Box("Holo_Left", new Vector3(-w / 2f - bar / 2f, _sight.y, z), new Vector3(bar, h, depth), frameMat);
            Box("Holo_Right", new Vector3(w / 2f + bar / 2f, _sight.y, z), new Vector3(bar, h, depth), frameMat);
        }

        void AddFill()
        {
            var l = new GameObject("ViewModelFill").AddComponent<Light>();
            l.transform.SetParent(_pivot.parent, false);              // the camera; removed with the view model
            l.transform.localPosition = new Vector3(-0.25f, 0.3f, -0.1f);
            l.type = LightType.Point;
            var hd = l.gameObject.AddComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>();
            l.lightUnit = LightUnit.Lumen;
            l.intensity = viewModelFillLumen;
            l.range = 1.6f;
            l.color = new Color(1f, 0.93f, 0.85f);
            l.shadows = LightShadows.None;
            // lights the view model only, never the world (HDRP reads the layers from its light data)
            hd.lightlayersMask = (UnityEngine.Rendering.HighDefinition.RenderingLayerMask)ViewModelLightLayer;
            l.renderingLayerMask = ViewModelLightLayer;
            l.transform.SetParent(_pivot, true);
        }

        void AddRedDot(float scale)
        {
            // The red dot sits in the window, on the sight line.
            var dot = GameObject.CreatePrimitive(PrimitiveType.Quad);
            Destroy(dot.GetComponent<Collider>());
            dot.name = "RedDot";
            dot.transform.SetParent(_gun, false);
            dot.transform.localPosition = _sight + new Vector3(0, 0, -0.003f);   // just behind the glass, no z-fighting
            dot.transform.localScale = Vector3.one * scale;
            dot.GetComponent<MeshRenderer>().sharedMaterial = GrayboxMaterials.Glow(new Color(1f, 0.12f, 0.08f), 14f);
            _dot = dot.transform;
            _dot.gameObject.SetActive(false);
        }
    }

    /// <summary>Pure math behind <see cref="ViewModel"/> (rig placement, clip weights, magazine frames) for EditMode tests.</summary>
    public static class ViewModelMath
    {
        /// md's pump travel for one clip: millimetres toward the stock, one value per frame at fps (model scale 1).
        public sealed class PumpCurve
        {
            public float fps, seconds;
            public float[] mm;
            public int Frames => mm?.Length ?? 0;
            /// Travel at clip time t, linear between frames; before 0 the first value, after the end the last.
            public float MmAt(float t)
            {
                if (mm == null || mm.Length == 0 || fps <= 0f) return 0f;
                float f = Mathf.Clamp(t * fps, 0f, mm.Length - 1);
                int i = Mathf.Min((int)f, mm.Length - 1);
                return i >= mm.Length - 1 ? mm[mm.Length - 1] : Mathf.Lerp(mm[i], mm[i + 1], f - i);
            }

            /// Value at a fraction of the clip (0 = first frame, 1 = last), linear between frames: for clips stretched to
            /// the weapon's real reload time.
            public float AtFraction(float p)
            {
                if (mm == null || mm.Length == 0) return 0f;
                float f = Mathf.Clamp01(p) * (mm.Length - 1);
                int i = Mathf.Min((int)f, mm.Length - 1);
                return i >= mm.Length - 1 ? mm[mm.Length - 1] : Mathf.Lerp(mm[i], mm[i + 1], f - i);
            }
        }

        /// md's LMG feed cover: turned about its own pivot on the gun's left-right axis (rear edge up) by cover_deg at the
        /// reload's progress. reloadProgress below 0 (no reload: ended, cancelled, weapon switch, death) = closed.
        public static Quaternion CoverRotation(Quaternion rest, PumpCurve coverDeg, float reloadProgress)
        {
            if (coverDeg == null || reloadProgress < 0f) return rest;
            return Quaternion.AngleAxis(coverDeg.AtFraction(reloadProgress), Vector3.right) * rest;
        }

        /// Reads clips.<clip>.pump_mm (and fps / seconds, the clip's own or the file's) from md's anims JSON. Frame count
        /// comes from the array, nothing is assumed about the length. Null when the clip has no pump travel.
        public static PumpCurve ParsePump(string json, string clip) => ParseSeries(json, clip, "pump_mm");

        /// One per-frame series (key: pump_mm, cover_deg, ...) inside the object md keys by the clip's name, wherever it
        /// sits in the file (clips.<clip>, reloads.<clip>); a mention of the clip as a plain value is skipped. fps from the
        /// clip's object, else the file's. Null when missing.
        public static PumpCurve ParseSeries(string json, string clip, string key)
        {
            if (string.IsNullOrEmpty(json) || string.IsNullOrEmpty(clip) || string.IsNullOrEmpty(key)) return null;
            var head = System.Text.RegularExpressions.Regex.Match(json, "\"" + System.Text.RegularExpressions.Regex.Escape(clip) + "\"\\s*:\\s*\\{");
            if (!head.Success) return null;
            int open = head.Index + head.Length - 1;
            int depth = 0, close = -1;
            for (int i = open; i < json.Length && close < 0; i++)
            {
                if (json[i] == '{') depth++;
                else if (json[i] == '}' && --depth == 0) close = i;
            }
            if (close < 0) return null;
            string block = json.Substring(open, close - open + 1);
            var arr = System.Text.RegularExpressions.Regex.Match(block, "\"" + System.Text.RegularExpressions.Regex.Escape(key) + "\"\\s*:\\s*\\[([^\\]]*)\\]");
            if (!arr.Success) return null;
            var parts = arr.Groups[1].Value.Split(new[] { ',' }, System.StringSplitOptions.RemoveEmptyEntries);
            var mm = new float[parts.Length];
            for (int i = 0; i < parts.Length; i++) mm[i] = float.Parse(parts[i].Trim(), System.Globalization.CultureInfo.InvariantCulture);
            string outside = json.Remove(open, close - open + 1);
            float fps = Number(block, "fps") ?? Number(outside, "fps") ?? 0f;
            if (fps <= 0f || mm.Length == 0) return null;
            return new PumpCurve { fps = fps, mm = mm, seconds = Number(block, "seconds") ?? (mm.Length - 1) / fps };
        }

        static float? Number(string json, string key)
        {
            var m = System.Text.RegularExpressions.Regex.Match(json, "\"" + key + "\"\\s*:\\s*(-?[0-9.]+)");
            return m.Success ? float.Parse(m.Groups[1].Value, System.Globalization.CultureInfo.InvariantCulture) : (float?)null;
        }

        /// The pump's local position: rest, moved toward the stock (-Z, model metres) by the curve at clip time, times
        /// the fire layer's weight and (1 - reload weight). No curve: rest.
        public static Vector3 PumpPosition(Vector3 rest, PumpCurve curve, float clipTime, float fireWeight, float reloadWeight)
        {
            if (curve == null) return rest;
            float m = curve.MmAt(clipTime) * 0.001f * Mathf.Clamp01(fireWeight) * (1f - Mathf.Clamp01(reloadWeight));
            return rest + Vector3.back * m;
        }

        /// Local pose for the rig pivot so that `point` (a pose given in pivot space) lands on `target` (camera space,
        /// looking along the camera): pivot = target * point^-1.
        public static void Solve(Matrix4x4 point, out Vector3 pos, out Quaternion rot, Vector3 target = default)
        {
            var m = Matrix4x4.TRS(target, Quaternion.identity, Vector3.one) * point.inverse;
            pos = m.GetColumn(3);
            rot = m.rotation;
        }

        /// Per clip set lift at the hip (camera space): md's pistol sits low enough that the hands drop out of the
        /// 78 degree view, so it comes up and in a little to keep both hands on screen.
        public static Vector3 HipNudge(string set) => set switch
        {
            "Pistol" => new Vector3(0f, 0.055f, -0.03f),
            "Shotgun" => new Vector3(0f, 0.02f, 0.05f),   // md's remade shotgun (mt, 2026-12-25)
            "Rifle" => new Vector3(0f, 0.03f, 0.10f),   // rifle, LMG, sniper: right hand out of the view's corner
            _ => Vector3.zero,
        };

        /// The sniper's 22 degree scope magnifies the dot: a fine one, so it doesn't cover a head at 50 m.
        public static float RedDotScale(string weaponId) => weaponId == "wpn_sniper_longbow" ? 0.0004f : 0.0012f;

        /// True while the magazine is in the hand: between md's detach and attach frames of the reload clip.
        public static bool MagOnHand(float reloadProgress, int detach, int attach, int frames)
        {
            float f = Mathf.Clamp01(reloadProgress) * frames;
            return f >= detach && f < attach;
        }

        /// The first-person arms and guns show only in first person and while alive.
        public static bool ShowArms(ViewMode effectiveMode, bool dead) => effectiveMode == ViewMode.FirstPerson && !dead;

        /// The aim curve shared by the zoom, the rig's move onto the sight and md's aimed clips (Ads runs 0..1 over adsTime).
        public static float AdsBlend(float ads) => Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(ads));

        /// How much of the view gun's recoil tilt is left when fully aimed: the tilt swings the sight off the eye (the
        /// sniper's scope jumped a quarter of the screen), so aimed it is mostly the push back plus the camera's own kick.
        public const float AimedKickTilt = 0.2f;

        /// The recoil tilt scale at aim blend `k` (0 hip, 1 aimed), times the hip / aimed kick amount.
        public static float KickTilt(float k, float kickAmt) => kickAmt * Mathf.Lerp(1f, AimedKickTilt, Mathf.Clamp01(k));

        /// The draw: full while it plays, then hands back to idle over 0.1 s.
        public static float EquipWeight(float sinceDraw, float length) =>
            length <= 0f ? 0f : sinceDraw < length ? 1f : Mathf.Clamp01(1f - (sinceDraw - length) / 0.1f);

        public static float WalkRate(float speed, float clipSpeed) => Mathf.Clamp(speed / Mathf.Max(0.1f, clipSpeed), 0.6f, 1.9f);

        public struct ClipWeights { public float walk, fire, reload; }

        /// Walk follows the ground speed (none in the air, little while aimed), fire is up for the clip and fades
        /// out over 0.08 s, reload fades in/out in 0.12 s.
        public static ClipWeights Weights(float speed, bool grounded, float ads, bool reloading, float sinceShot, float fireLen,
            float walk, float reload, float dt)
        {
            float walkTarget = grounded ? CharacterAnimMath.WalkBlend(speed) * Mathf.Lerp(1f, 0.3f, ads) : 0f;
            return new ClipWeights
            {
                walk = Mathf.MoveTowards(walk, walkTarget, dt * 5f),
                fire = fireLen <= 0f ? 0f : sinceShot < fireLen ? 1f : Mathf.Clamp01(1f - (sinceShot - fireLen) / 0.08f),
                reload = Mathf.MoveTowards(reload, reloading ? 1f : 0f, dt / 0.12f),
            };
        }
    }
}
