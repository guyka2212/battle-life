using System;
using BattleLife.Core;
using BattleLife.Lobby;
using BattleLife.Weapons;
using BattleLife.Zombies;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;
using UnityEngine.Rendering;

namespace BattleLife.Characters
{
    public enum CharacterKind { Soldier, Zombie }

    /// <summary>md's animated model on a match character (player, remote player, bot, zombie).
    /// One PlayableGraph per character: idle/walk blend driven by ground speed (rate follows the speed,
    /// reversed when walking backwards), md's fire clip on an upper-body layer while shooting or aiming,
    /// crouch / slide posed over the clips, and the death clip when the Health dies (undone on revive).
    /// Also owns the hit colliders ("Body" capsule, "Head" sphere riding the head bone) so head shots
    /// keep working. Build with <see cref="AttachSoldier"/> / <see cref="AttachZombie"/>; both return null
    /// when md's assets are missing so callers keep their graybox.</summary>
    [DisallowMultipleComponent]
    public class CharacterAnimator : MonoBehaviour
    {
        /// Ground speed (m/s, model at scale 1) at which md's in-place walk clips keep the planted foot still at rate 1.
        /// Defaults for md's walk v2; the builder's measurement of the actual clip wins when present. Tunable live.
        public static float SoldierClipSpeed = CharacterAnimMath.SoldierWalkV2Speed;
        /// Per zombie type (Walker, Runner, Tank).
        public static float[] ZombieClipSpeed = (float[])CharacterAnimMath.ZombieNaturalSpeeds.Clone();
        /// Rate caps. Zombies are never capped at their AI speeds (no skating); the soldier walk caps at
        /// SoldierMaxRate and leans forward past it (sprint) until md delivers a run clip.
        public static float SoldierMinRate = 0.7f, SoldierMaxRate = 2.8f, ZombieMinRate = 0.5f, ZombieMaxRate = 3.2f;
        /// Natural speed of md's run clip (m/s at scale 1); the builder's measurement wins when present.
        public static float SoldierRunClipSpeed = CharacterAnimMath.SoldierRunSpeed;
        /// Left hand pulled onto the gun's Socket_Grip_L (md: rifle hold is ~6 cm off the handguard).
        public static float GripIKWeight = 1f;
        /// md's soldier is about 2 m tall; scaled to the 1.8 m character controller.
        public const float SoldierScale = 0.9f;
        /// Pose offsets for Sneak (crouch) and Slide, over the clips.
        public static CharacterRig.PoseOffset CrouchPose = new() { thigh = 0.42f, knee = -0.55f, foot = 0.32f, lean = 0.22f, drop = 0.3f };
        public static CharacterRig.PoseOffset SlidePose = new() { thigh = 0.6f, knee = -0.45f, foot = 0.1f, lean = -0.12f, drop = 0.5f };

        public CharacterKind Kind { get; private set; }
        public Animator Animator => _anim;
        public Transform Model { get; private set; }
        /// The gun in the right hand (md's SM_Wpn_* for the equipped weapon).
        public Transform Weapon { get; private set; }
        /// The left gun of the dual pistols (DualPistol), null otherwise.
        public Transform WeaponL { get; private set; }
        /// The gun a shot from this hand leaves from (the right one when there is no left gun).
        public Transform WeaponFor(GunHand hand) => hand == GunHand.Left && WeaponL ? WeaponL : Weapon;
        bool _leftOnSocket, _dualMirror;
        AnimationClip _fireClip, _fireRClip, _fireLClip;
        public Transform Rifle => Weapon;
        public string WeaponId { get; private set; }
        /// Clip set in use: Rifle, Smg or Pistol (soldier).
        public string ClipSet { get; private set; }
        public float ClipSpeed => _clipSpeed;
        public int Team => _team;
        public Color? TeamTintColor => _tint;
        public SphereCollider HeadHitbox { get; private set; }
        public CapsuleCollider BodyHitbox { get; private set; }
        public Renderer[] Renderers { get; private set; } = Array.Empty<Renderer>();
        public string Skin { get; private set; }
        /// Zombie look: 0 = base, 1.. = md's variants.
        public int Variant { get; private set; }
        public bool Dead => _dead;
        public float WalkWeight { get; private set; }
        /// Shared walk/run cycle position, 0..1 (foot plants at about 0 and 0.5).
        public float Phase => _phase;
        /// A foot hit the ground (walk/run phase crossed a plant). Footstep sounds; works on every client
        /// because each one animates its own copy.
        public static event Action<CharacterAnimator, int> FootPlant;
        public float FireWeight { get; private set; }
        public float WalkRate { get; private set; }
        /// Share of the moving pose that is the run (0 walk .. 1 run), and the run clip's rate.
        public float RunWeight { get; private set; }
        public float RunRate { get; private set; }
        public float RunClipSpeed => _runClipSpeed;
        public bool HasRun => _run.IsValid();
        public float CrouchWeight => _crouchW;
        public float SlideWeight => _slideW;

        // ---- inputs (set by whoever drives this character) ----
        /// Ground velocity; when null it comes from the position change (network copies, NavMesh agents).
        public Func<Vector3> VelocitySource;
        /// True while the character aims; combined with <see cref="Aiming"/>.
        public Func<bool> AimingSource;
        public bool Aiming;
        /// 0..1 targets for the crouch (Sneak) and slide poses.
        public float Crouch, Slide;
        /// When the current roll started (Time.time; the local motor / the network roll flag) and how long the motor's roll
        /// lasts. Only md's roll clip uses it; without one the roll keeps showing the crouch pose (Crouch = 1).
        public float RollStart = -99f, RollDuration = 0.45f;
        /// Weight of the roll clip right now (0 = none): the aim layer, the look pitch and the left-hand IK step aside for it.
        public float RollWeight { get; private set; }
        public bool HasCrouchClips => _crouchWalk.IsValid() && _crouchIdle.IsValid();
        public bool HasRollClip => _roll.IsValid();
        /// Look pitch in degrees (+ = down, camera convention): the upper body follows a part of it.
        public float Pitch;

        Animator _anim;
        Transform _gripL, _lClav, _lUpper, _lLower, _lHand;
        bool _gripRot;   // Socket_Grip_L's rotation is authored for the hand (md's remade guns, the shotgun)
        /// One recoil kick of the current fire clip (see CharacterAnimMath.FireKickSeconds).
        public float FireKick => _fireClip ? CharacterAnimMath.FireKickSeconds(ClipSet, _fireClip.length) : CharacterAnimMath.FireHoldSeconds;
        float _clipSpeed = 1f, _runClipSpeed = 4.5f, _phase;
        int _team = -1;
        Color? _tint;
        Renderer[] _fpHidden;
        PlayableGraph _graph;
        AnimationLayerMixerPlayable _layers;
        AnimationMixerPlayable _loco;
        AnimationClipPlayable _walk, _idle, _fire, _death, _run, _crouchWalk, _crouchIdle, _roll;
        AnimationClip _walkClip, _deathClip, _runClip, _crouchWalkClip, _rollClip;
        float _baseClipSpeed = 1f, _baseRunClipSpeed = 4.5f, _crouchClipSpeed = CharacterAnimMath.SoldierCrouchWalkSpeed * SoldierScale;
        /// Locomotion mixer inputs.
        const int InWalk = 0, InIdle = 1, InRun = 2, InCrouchWalk = 3, InCrouchIdle = 4, InRoll = 5, InCount = 6;
        HumanPoseHandler _poseHandler;
        HumanPose _hp;
        Health _health;
        Vector3 _lastPos, _vel;
        float _lean, _lastShot = -99f, _crouchW, _slideW, _bodyHeight;
        bool _dead, _hasLastPos, _lod0Only;
        // zombie actions: md's attack swing and hit flinch on the upper body (layer 1, zombies have no fire layer)
        AnimationMixerPlayable _actMix;
        AnimationClipPlayable _attack, _hit;
        float _attackT = 99f, _hitT = 99f, _attackHit;
        bool _fullBodyAttack;
        /// Length of md's attack clip (0 without one): the AI holds still this long on a full-body strike.
        public float AttackLength => _attack.IsValid() ? _attack.GetAnimationClip().length : 0f;
        public bool FullBodyAttack => _fullBodyAttack;
        Health _hurtFrom;
        /// md's attack / hit clips are on this zombie.
        public bool HasAttackClip => _attack.IsValid();
        public bool HasHitClip => _hit.IsValid();
        public bool HasIdleClip => _idle.IsValid();
        public float AttackWeight { get; private set; }
        public float HitWeight { get; private set; }
        /// Seconds from the start of the swing to the claw landing (md's hit_second); 0 without an attack clip.
        public float AttackHitSeconds => _attack.IsValid() ? _attackHit : 0f;

        // ------------------------------------------------------------------ build

        /// md's soldier with the given skin on `root` (players, remote players, bots).
        /// local: the player's own body (always animates, no LOD culling, Ignore Raycast layer, no hit colliders:
        /// the CharacterController is what gets hit).
        public static CharacterAnimator AttachSoldier(GameObject root, string skinId, bool local)
        {
            var a = LobbyAssets.Load();
            if (a == null || !a.soldier || !a.soldierWalk) return null;
            var ca = root.GetOrAdd<CharacterAnimator>();
            ca.Kind = CharacterKind.Soldier;
            ca.Spawn(a.soldier, SoldierScale);
            CharacterRig.SetLeftGlove(ca.Model, false);   // open glove until a weapon says otherwise (no weapon, death)
            ca._clipSpeed = ca._baseClipSpeed = CharacterAnimMath.ClipSpeedOr(a.soldierWalkSpeed, SoldierClipSpeed) * SoldierScale;
            ca._runClipSpeed = ca._baseRunClipSpeed = CharacterAnimMath.ClipSpeedOr(a.soldierRunSpeed, SoldierRunClipSpeed) * SoldierScale;
            ca._lod0Only = local;   // no LODGroup on your own body: only LOD0 renders
            ca.SetSkin(skinId);
            if (local) SetLayer(ca.Model, 2);
            else
            {
                ca.AddHitboxes(0.3f, 0.15f);
                ca.AddLods();
            }
            ca._anim.cullingMode = local ? AnimatorCullingMode.AlwaysAnimate : AnimatorCullingMode.CullUpdateTransforms;
            var rifleSet = a.SoldierSet("Rifle");
            ca.ClipSet = rifleSet.set;
            ca.BuildGraph(rifleSet.walk, rifleSet.idle, rifleSet.fire, a.zombieDeath, rifleSet.run);   // humanoid: the zombie fall retargets
            ca.UseSetExtras(rifleSet);
            if (a.soldier.GetComponentInChildren<Animator>().avatar is { isHuman: true } av)
                ca._poseHandler = new HumanPoseHandler(av, ca._anim.transform);
            ca._lClav = ca._anim.GetBoneTransform(HumanBodyBones.LeftShoulder);
            ca._lUpper = ca._anim.GetBoneTransform(HumanBodyBones.LeftUpperArm);
            ca._lLower = ca._anim.GetBoneTransform(HumanBodyBones.LeftLowerArm);
            ca._lHand = ca._anim.GetBoneTransform(HumanBodyBones.LeftHand);
            ca.SetWeapon("wpn_ar_vanguard");
            return ca;
        }

        /// md's zombie for the type, with its material and clips.
        /// variant: 0 = base look, 1.. = md's variants (ZombieVariants.json), -1 = random.
        public static CharacterAnimator AttachZombie(GameObject root, ZombieType type, int variant = -1)
        {
            var a = LobbyAssets.Load();
            if (a == null || !a.zombieWalk || a.zombies.Length == 0) return null;
            int i = Array.FindIndex(a.zombies, z => z && z.name.EndsWith(type.ToString()));
            if (i < 0) i = Mathf.Min((int)type, a.zombies.Length - 1);
            var ca = root.GetOrAdd<CharacterAnimator>();
            ca.Kind = CharacterKind.Zombie;
            ca.Spawn(a.zombies[i], 1f);
            ca._clipSpeed = CharacterAnimMath.ClipSpeedOr(a.ZombieWalkSpeed(i),
                (int)type < ZombieClipSpeed.Length ? ZombieClipSpeed[(int)type] : CharacterAnimMath.ZombieNaturalSpeed((int)type));
            int n = a.ZombieVariantCount(i);
            ca.Variant = variant < 0 ? UnityEngine.Random.Range(0, n) : Mathf.Min(variant, n - 1);
            var mat = a.ZombieMaterial(i, ca.Variant);
            if (mat)
                foreach (var r in ca.Renderers) r.sharedMaterial = mat;
            ca.AddHitboxes(type == ZombieType.Tank ? 0.5f : 0.32f, type == ZombieType.Tank ? 0.24f : 0.17f,
                CharacterAnimMath.RemadeZombie((int)type) ? a.ZombieHead(i) : Vector4.zero,   // md's remade zombies: the sphere on the skull
                CharacterAnimMath.ZombieBodyHeight((int)type));
            ca.AddLods();
            ca._anim.cullingMode = AnimatorCullingMode.CullUpdateTransforms;
            // md's idle (only types that have one; the others keep the slow walk sway), attack swing and hit flinch
            ca.BuildGraph(a.ZombieWalk(i), a.ZombieIdle(i), null, a.ZombieDeath(i));
            ca.AddZombieActions(a.ZombieAttack(i), a.ZombieHit(i), a.ZombieAttackHit(i), CharacterAnimMath.FullBodyAttack((int)type));
            return ca;
        }

        void Spawn(GameObject prefab, float scale)
        {
            var go = Instantiate(prefab, transform, false);
            go.name = "Model";
            Model = go.transform;
            Model.localPosition = Vector3.zero;
            Model.localRotation = Quaternion.identity;
            Model.localScale = Vector3.one * scale;
            foreach (var c in go.GetComponentsInChildren<Collider>()) CharacterRig.SafeDestroy(c);
            _anim = go.GetComponentInChildren<Animator>();
            _anim.applyRootMotion = false;
            _anim.runtimeAnimatorController = null;
            Renderers = go.GetComponentsInChildren<SkinnedMeshRenderer>(true);
            foreach (var r in Renderers) ((SkinnedMeshRenderer)r).updateWhenOffscreen = false;
            _health = GetComponentInParent<Health>();
        }

        /// Swap the soldier's skin (equip, or a remote player's skin arriving over the network).
        public void SetSkin(string skinId)
        {
            if (Kind != CharacterKind.Soldier || !Model || skinId == Skin) return;
            Skin = skinId;
            ApplyLook();
        }

        /// The character's team: in team modes its armour plates and accent lights take the team colour
        /// (your team blue, others red); in other modes the skin shows as it is.
        public void SetTeam(int team)
        {
            _team = team;
            RefreshTeamTint();
        }

        void RefreshTeamTint()
        {
            if (Kind != CharacterKind.Soldier || _team < 0) return;
            var c = TeamColors.For(_team);
            if (c == _tint) return;
            _tint = c;
            ApplyLook();
        }

        void ApplyLook()
        {
            var skin = LobbyAssets.Load()?.SkinFor(Skin);
            var mat = TeamTint.Variant(skin?.material, WeaponViews.Load()?.soldierTeamMask, _tint);
            CharacterRig.ApplySoldierSkin(Model.gameObject, skin, _lod0Only, mat);
            if (Model.GetComponent<LODGroup>() is { } lg) lg.RecalculateBounds();
        }

        /// Puts md's model of the weapon in the right hand (on its hold socket) and switches to the matching
        /// clip set: pistol, SMG (also the shotgun) or rifle (also sniper, LMG and energy rifle).
        /// weaponSkin: a WeaponSkins.json skin name, null for the weapon's base look.
        public void SetWeapon(string weaponId, string weaponSkin = null, bool force = false)
        {
            if (Kind != CharacterKind.Soldier || !Model) return;
            if (!force && weaponId == WeaponId && Weapon) return;
            WeaponId = weaponId;
            if (Weapon) CharacterRig.SafeDestroy(Weapon.gameObject);
            if (WeaponL) CharacterRig.SafeDestroy(WeaponL.gameObject);
            Weapon = WeaponL = null; _gripL = null; _gripRot = false; _leftOnSocket = _dualMirror = false;
            string set = WeaponViews.BodySetName(weaponId);
            var views = WeaponViews.Load();
            var prefab = views ? views.ModelFor(weaponId) : LobbyAssets.Load()?.rifle;
            if (prefab)
            {
                var gun = Instantiate(prefab);
                gun.name = "Weapon_" + weaponId;
                foreach (var c in gun.GetComponentsInChildren<Collider>()) CharacterRig.SafeDestroy(c);
                var skins = WeaponSkinSet.Load();
                if (skins) skins.Apply(gun, weaponSkin ?? skins.SkinFor(weaponId, null), prefab.name);
                // Live ammo counter on your own body only: remote players' ammo is not synced, their display stays dark.
                if (_lod0Only) AmmoDisplay.Attach(gun, GetComponentInParent<WeaponHolder>(), weaponId);
                else AddGunLods(gun, prefab, weaponSkin ?? (skins ? skins.SkinFor(weaponId, null) : null));
                var socket = CharacterRig.WeaponSocket(Model, set);
                // No socket yet: ride the left hand bone (so the gun follows death and culled frames), placed in LateUpdate.
            var hand = _anim && _anim.isHuman ? _anim.GetBoneTransform(HumanBodyBones.LeftHand) : null;
            gun.transform.SetParent(socket ? socket : hand ? hand : Model, false);
                gun.transform.localPosition = Vector3.zero;
                gun.transform.localRotation = Quaternion.identity;
                if (Model.gameObject.layer == 2) SetLayer(gun.transform, 2);
                foreach (var r in gun.GetComponentsInChildren<Renderer>(true))
                    r.shadowCastingMode = Renderers.Length > 0 && Renderers[0] ? Renderers[0].shadowCastingMode : ShadowCastingMode.On;
                Weapon = gun.transform;
                _gripL = CharacterRig.FindDeep(Weapon, "Socket_Grip_L");
                _gripRot = _gripL && (WeaponSkinSet.IsRemadeGun(gun) || WeaponViews.GripRotationAuthored(weaponId));
                if (DualPistol.IsDual(weaponId)) SpawnLeftGun(prefab, weaponSkin);
            }
            CharacterRig.SetLeftGlove(Model, DualPistol.IsDual(weaponId));   // closed glove only around the second pistol
            _fpHidden = null;
            var a = LobbyAssets.Load();
            if (a != null && _graph.IsValid() && set != ClipSet)
            {
                var cs = a.SoldierSet(set);
                if (cs.set != ClipSet) { ClipSet = cs.set; SwapClips(cs.walk, cs.idle, cs.fire, cs.run); UseSetExtras(cs); }
            }
            // Dual pistols before md's dual clips: the left arm mirrors the right one (stop-gap, behind DualPistol.Switch).
            _dualMirror = WeaponL && !_fireLClip;
        }

        /// The dual pistols' left gun: md's left hold socket when the soldier has one, else placed every frame as
        /// the mirror image of the right gun (the left arm mirrors the right arm then, see LateUpdate).
        void SpawnLeftGun(GameObject prefab, string weaponSkin)
        {
            var gun = Instantiate(prefab);
            gun.name = "WeaponL_" + WeaponId;
            foreach (var c in gun.GetComponentsInChildren<Collider>()) CharacterRig.SafeDestroy(c);
            var skins = WeaponSkinSet.Load();
            if (skins) skins.Apply(gun, weaponSkin ?? skins.SkinFor(WeaponId, null), prefab.name);   // the skin covers both guns
            if (!_lod0Only) AddGunLods(gun, prefab, weaponSkin ?? (skins ? skins.SkinFor(WeaponId, null) : null));   // like the right gun
            var socket = CharacterRig.FindDeep(Model, DualPistol.HoldSocketL) ?? CharacterRig.FindDeep(Model, DualPistol.HoldSocketLFallback);
            _leftOnSocket = socket;
            // No socket yet: ride the left hand bone (so the gun follows death and culled frames), placed in LateUpdate.
            var hand = _anim && _anim.isHuman ? _anim.GetBoneTransform(HumanBodyBones.LeftHand) : null;
            gun.transform.SetParent(socket ? socket : hand ? hand : Model, false);
            gun.transform.localPosition = Vector3.zero;
            gun.transform.localRotation = Quaternion.identity;
            if (Model.gameObject.layer == 2) SetLayer(gun.transform, 2);
            foreach (var r in gun.GetComponentsInChildren<Renderer>(true))
                r.shadowCastingMode = Renderers.Length > 0 && Renderers[0] ? Renderers[0].shadowCastingMode : ShadowCastingMode.On;
            WeaponL = gun.transform;
            PlaceLeftGun();
        }

        /// Screen heights for a held gun's LODs (about half a body's size: the body's 0.25 / 0.08 / 0.012, halved).
        public static readonly float[] GunLodHeights = { 0.10f, 0.035f, 0.004f };

        /// Other players' and bots' guns: md's lighter meshes (SM_Wpn_*_LOD1/2) in a LODGroup, same skin. Their
        /// sockets are dropped so muzzle and grip lookups keep finding the full gun's.
        public static LODGroup AddGunLods(GameObject gun, GameObject prefab, string skin)
        {
            var views = WeaponViews.Load();
            var lods = views ? views.LodsFor(prefab) : Array.Empty<GameObject>();
            if (!gun || lods.Length == 0) return null;
            var levels = new System.Collections.Generic.List<LOD> { new(GunLodHeights[0], gun.GetComponentsInChildren<Renderer>(true)) };
            var skins = WeaponSkinSet.Load();
            for (int i = 0; i < lods.Length && i + 1 < GunLodHeights.Length; i++)
            {
                if (!lods[i]) continue;
                var l = Instantiate(lods[i], gun.transform, false);
                l.name = "LOD" + (i + 1);
                foreach (var c in l.GetComponentsInChildren<Collider>(true)) CharacterRig.SafeDestroy(c);
                foreach (var t in l.GetComponentsInChildren<Transform>(true))
                    if (t.name.StartsWith("Socket_")) { t.name = "lod_" + t.name; }
                if (skins) skins.Apply(l, skin, prefab.name);
                levels.Add(new LOD(GunLodHeights[i + 1], l.GetComponentsInChildren<Renderer>(true)));
            }
            var g = gun.GetComponent<LODGroup>() ? gun.GetComponent<LODGroup>() : gun.AddComponent<LODGroup>();
            g.SetLODs(levels.ToArray());
            g.RecalculateBounds();
            return g;
        }

        /// Stop-gap placement: the right gun mirrored across the body's centre plane.
        void PlaceLeftGun()
        {
            if (!WeaponL || _leftOnSocket || !Weapon) return;
            var lp = transform.InverseTransformPoint(Weapon.position);
            var lr = Quaternion.Inverse(transform.rotation) * Weapon.rotation;
            DualPistol.MirrorX(lp, lr, out var mp, out var mr);
            WeaponL.SetPositionAndRotation(transform.TransformPoint(mp), transform.rotation * mr);
        }

        /// Dual pistols: the shot's hand picks md's per-hand fire clip (with only one clip, it plays for both).
        void PlayFireFor(GunHand hand)
        {
            if (!_graph.IsValid() || !_fire.IsValid() || !_fireLClip || !WeaponL) return;
            var want = hand == GunHand.Left ? _fireLClip : _fireRClip;
            if (want && want != _fireClip)
            {
                _graph.Disconnect(_layers, 1);
                _fire.Destroy();
                _fire = AnimationClipPlayable.Create(_graph, want);
                _graph.Connect(_fire, 0, _layers, 1);
                _fireClip = want;
            }
            _fire.SetTime(0);
        }

        /// (Re)plugs one locomotion input: the old playable goes, `clip` (if any) comes in. manualTime: time set by hand.
        void Slot(ref AnimationClipPlayable p, int input, AnimationClip clip, bool manualTime)
        {
            if (p.IsValid()) { _graph.Disconnect(_loco, input); p.Destroy(); }
            p = default;
            _loco.SetInputWeight(input, 0f);
            if (!clip) return;
            p = AnimationClipPlayable.Create(_graph, clip);
            if (manualTime) p.SetSpeed(0);
            p.SetApplyFootIK(true);
            _graph.Connect(p, 0, _loco, input);
        }

        /// md's crouch idle / walk and roll for this clip set (null clips = the code fallbacks), and its clip speeds.
        /// Per set: the rifle can have the new clips while the pistol and SMG still use the CrouchPose offsets.
        public void UseSetExtras(LobbyAssets.ClipSet cs)
        {
            if (!_graph.IsValid() || cs == null) return;
            bool crouch = cs.HasCrouch;
            Slot(ref _crouchWalk, InCrouchWalk, crouch ? cs.crouchWalk : null, true);
            Slot(ref _crouchIdle, InCrouchIdle, crouch ? cs.crouchIdle : null, false);
            Slot(ref _roll, InRoll, cs.roll, true);
            _crouchWalkClip = crouch ? cs.crouchWalk : null;
            _rollClip = cs.roll;
            _fireRClip = cs.fire;
            _fireLClip = cs.fireL;
            _dualMirror = WeaponL && !_fireLClip;
            _clipSpeed = cs.walkSpeed > 0f ? CharacterAnimMath.ClipSpeedOr(cs.walkSpeed, SoldierClipSpeed) * SoldierScale : _baseClipSpeed;
            _runClipSpeed = cs.runSpeed > 0f ? CharacterAnimMath.ClipSpeedOr(cs.runSpeed, SoldierRunClipSpeed) * SoldierScale : _baseRunClipSpeed;
            _crouchClipSpeed = CharacterAnimMath.ClipSpeedOr(cs.crouchWalkSpeed, CharacterAnimMath.SoldierCrouchWalkSpeed) * SoldierScale;
        }

        /// Replaces the locomotion / fire clips in the running graph (weapon hold change).
        void SwapClips(AnimationClip walk, AnimationClip idle, AnimationClip fire, AnimationClip run = null)
        {
            if (run && _run.IsValid())
            {
                _graph.Disconnect(_loco, 2);
                _run.Destroy();
                _run = AnimationClipPlayable.Create(_graph, run);
                _run.SetSpeed(0);
                _run.SetApplyFootIK(true);
                _graph.Connect(_run, 0, _loco, 2);
                _runClip = run;
            }
            if (walk && _walk.IsValid())
            {
                _graph.Disconnect(_loco, 0);
                _walk.Destroy();
                _walk = AnimationClipPlayable.Create(_graph, walk);
                _walk.SetSpeed(0);
                _walk.SetApplyFootIK(true);
                _graph.Connect(_walk, 0, _loco, 0);
                _walkClip = walk;
            }
            if (idle && _idle.IsValid())
            {
                _graph.Disconnect(_loco, 1);
                _idle.Destroy();
                _idle = AnimationClipPlayable.Create(_graph, idle);
                _graph.Connect(_idle, 0, _loco, 1);
            }
            if (fire && _fire.IsValid())
            {
                _graph.Disconnect(_layers, 1);
                _fire.Destroy();
                _fire = AnimationClipPlayable.Create(_graph, fire);
                _graph.Connect(_fire, 0, _layers, 1);
                _fireClip = fire;
            }
        }

        /// A capsule from the floor to the neck and a sphere on the head bone, named for WeaponFire's head shot check.
        /// headFit: the head sphere measured from the model (centre in the head bone's space, radius; LobbyAssets.zombieHeads),
        /// or zero for the generic placement (sphere centre 0.8 radius above the head bone).
        void AddHitboxes(float bodyRadius, float headRadius, Vector4 headFit = default, float bodyHeight = 0f)
        {
            var headBone = _anim.GetBoneTransform(HumanBodyBones.Head);
            float neckY = headBone ? transform.InverseTransformPoint(headBone.position).y : 1.6f;
            if (bodyHeight > 0f) neckY = bodyHeight;
            var body = new GameObject("Body") { layer = gameObject.layer };
            body.transform.SetParent(transform, false);
            BodyHitbox = body.AddComponent<CapsuleCollider>();
            BodyHitbox.radius = bodyRadius;
            _bodyHeight = neckY;
            SetBodyHeight(neckY);

            var head = new GameObject("Head") { layer = gameObject.layer };
            var parent = headBone ? headBone : transform;
            head.transform.SetParent(parent, false);
            head.transform.position = (headBone ? headBone.position : transform.position + Vector3.up * neckY) + transform.up * headRadius * 0.8f;
            HeadHitbox = head.AddComponent<SphereCollider>();
            HeadHitbox.radius = headRadius / Mathf.Max(0.01f, parent.lossyScale.x);
            if (headBone && headFit.w > 0f)
            {
                head.transform.localPosition = headFit;   // bone space: follows the hunched, nodding head
                head.transform.localRotation = Quaternion.identity;
                HeadHitbox.radius = headFit.w;
            }
        }

        void SetBodyHeight(float h)
        {
            if (!BodyHitbox) return;
            BodyHitbox.height = Mathf.Max(h, BodyHitbox.radius * 2f);
            BodyHitbox.center = new Vector3(0, BodyHitbox.height / 2f, 0);
        }

        /// LOD0..2 (soldier) or the single mesh (zombie), culled when tiny on screen.
        void AddLods()
        {
            var lg = Model.gameObject.GetOrAdd<LODGroup>();
            Renderer[] Where(Func<Renderer, bool> f) => Array.FindAll(Renderers, r => f(r));
            var h = CharacterRig.LodHeights;
            bool hasLods = Array.Exists(Renderers, r => CharacterRig.LodLevel(r.name) == 1);
            LOD[] lods = hasLods
                ? new[]
                {
                    new LOD(h[0], Where(r => CharacterRig.LodLevel(r.name) == 0)),
                    new LOD(h[1], Where(r => CharacterRig.LodLevel(r.name) == 1)),
                    new LOD(h[2], Where(r => CharacterRig.LodLevel(r.name) == 2)),
                }
                : new[] { new LOD(h[2], Renderers) };
            lg.SetLODs(lods);
            lg.RecalculateBounds();
        }

        static void SetLayer(Transform t, int layer)
        {
            t.gameObject.layer = layer;
            foreach (Transform c in t) SetLayer(c, layer);
        }

        void BuildGraph(AnimationClip walk, AnimationClip idle, AnimationClip fire, AnimationClip death, AnimationClip run = null)
        {
            _walkClip = walk;
            _deathClip = death;
            _graph = PlayableGraph.Create(name + "_Anim");
            _graph.SetTimeUpdateMode(DirectorUpdateMode.GameTime);
            var output = AnimationPlayableOutput.Create(_graph, "anim", _anim);
            _layers = AnimationLayerMixerPlayable.Create(_graph, 3);   // 0 locomotion, 1 fire (upper body), 2 death
            _loco = AnimationMixerPlayable.Create(_graph, InCount);   // walk, idle, run, crouch walk, crouch idle, roll
            _walk = AnimationClipPlayable.Create(_graph, walk);
            _walk.SetSpeed(0);   // time driven by hand so it can run backwards
            _walk.SetApplyFootIK(true);
            _graph.Connect(_walk, 0, _loco, 0);
            if (idle)
            {
                _idle = AnimationClipPlayable.Create(_graph, idle);
                _graph.Connect(_idle, 0, _loco, 1);
            }
            if (run)
            {
                _runClip = run;
                _run = AnimationClipPlayable.Create(_graph, run);
                _run.SetSpeed(0);   // time driven by hand, phase-locked to the walk
                _run.SetApplyFootIK(true);
                _graph.Connect(_run, 0, _loco, 2);
            }
            _loco.SetInputWeight(0, 1f);
            _graph.Connect(_loco, 0, _layers, 0);
            _layers.SetInputWeight(0, 1f);
            if (fire)
            {
                _fire = AnimationClipPlayable.Create(_graph, fire);
                _fireClip = fire;
                _graph.Connect(_fire, 0, _layers, 1);
                _layers.SetLayerMaskFromAvatarMask(1, CharacterRig.UpperBodyMask());
                _layers.SetInputWeight(1, 0f);
            }
            output.SetSourcePlayable(_layers);
            _phase = UnityEngine.Random.value;   // crowds don't walk in step
            _graph.Play();
            if (!Application.isPlaying) _graph.Evaluate(0f);
        }

        // Builders may add the Health after the model (ZombieAI.Build), so look again once everything exists.
        void Start()
        {
            if (!_health) _health = GetComponentInParent<Health>();
            if (_health && _hit.IsValid()) { _hurtFrom = _health; _hurtFrom.Damaged += OnHurt; }   // host and network copies alike
        }

        void OnHurt(float amount) => PlayHit();

        /// md's attack swing and hit flinch on the upper body, over the walk / idle.
        void AddZombieActions(AnimationClip attack, AnimationClip hit, float hitSecond, bool fullBodyAttack = false)
        {
            if (!_graph.IsValid() || (!attack && !hit)) return;
            _actMix = AnimationMixerPlayable.Create(_graph, 2);
            if (attack)
            {
                _attack = AnimationClipPlayable.Create(_graph, attack);
                _attack.SetSpeed(0);   // time set by hand
                if (fullBodyAttack)
                {
                    // the Tank: the strike owns the legs too, on its own layer over everything but the death
                    _fullBodyAttack = true;
                    _layers.SetInputCount(4);
                    _graph.Connect(_attack, 0, _layers, 3);
                    _layers.SetInputWeight(3, 0f);
                }
                else _graph.Connect(_attack, 0, _actMix, 0);
                _attackHit = Mathf.Clamp(hitSecond, 0f, attack.length);
            }
            if (hit)
            {
                _hit = AnimationClipPlayable.Create(_graph, hit);
                _hit.SetSpeed(0);
                _graph.Connect(_hit, 0, _actMix, 1);
            }
            _graph.Connect(_actMix, 0, _layers, 1);
            _layers.SetLayerMaskFromAvatarMask(1, CharacterRig.UpperBodyMask());
            _layers.SetInputWeight(1, 0f);
        }

        /// The swing starts now (the AI on the host, the network on clients).
        public void PlayAttack() { if (_attack.IsValid() && !_dead) _attackT = 0f; }

        /// The flinch, unless one just started.
        public void PlayHit() { if (_hit.IsValid() && !_dead && _hitT >= CharacterAnimMath.HitRestartSeconds) _hitT = 0f; }

        /// A zombie root's swing, when it has md's model.
        public static void PlayZombieAttack(GameObject root)
        {
            if (root && root.TryGetComponent<CharacterAnimator>(out var ca)) ca.PlayAttack();
        }

        void TickActions(float dt)
        {
            if (!_actMix.IsValid()) return;
            if (_dead) { _layers.SetInputWeight(1, 0f); if (_fullBodyAttack) _layers.SetInputWeight(3, 0f); return; }
            _attackT += dt; _hitT += dt;
            float aLen = _attack.IsValid() ? _attack.GetAnimationClip().length : 0f;
            float hLen = _hit.IsValid() ? _hit.GetAnimationClip().length : 0f;
            AttackWeight = CharacterAnimMath.ActionWeight(_attackT, aLen);
            HitWeight = CharacterAnimMath.ActionWeight(_hitT, hLen);
            if (_attack.IsValid()) _attack.SetTime(Mathf.Min(_attackT, aLen));
            if (_hit.IsValid()) _hit.SetTime(Mathf.Min(_hitT, hLen));
            if (_fullBodyAttack)
            {
                _actMix.SetInputWeight(0, 0f);
                _actMix.SetInputWeight(1, 1f);
                _layers.SetInputWeight(1, HitWeight * (1f - AttackWeight));   // no flinch over the strike
                _layers.SetInputWeight(3, AttackWeight);
                return;
            }
            float sum = AttackWeight + HitWeight;
            float hitShare = sum > 0f ? HitWeight / sum : 0f;
            _actMix.SetInputWeight(0, 1f - hitShare);
            _actMix.SetInputWeight(1, hitShare);
            _layers.SetInputWeight(1, Mathf.Max(AttackWeight, HitWeight));
        }

        void OnEnable() => WeaponFire.Shot += OnShot;
        void OnDisable() => WeaponFire.Shot -= OnShot;

        void OnDestroy()
        {
            if (_hurtFrom) _hurtFrom.Damaged -= OnHurt;
            ReleaseGraph();
        }

        /// Frees the playable graph and pose handler (OnDestroy does this; EditMode code calls it directly).
        public void ReleaseGraph()
        {
            if (_graph.IsValid()) _graph.Destroy();
            _poseHandler?.Dispose();
            _poseHandler = null;
        }

        void OnShot(GameObject shooter, Vector3 from, Vector3 to)
        {
            if (shooter == gameObject) NotifyShot();
        }

        /// This character just fired (remote players get this from the network).
        public void NotifyShot()
        {
            // the clip had stopped after the last kick: this shot's kick starts from the top of the take
            if (_fire.IsValid() && _fireClip && !CharacterAnimMath.FireClipRuns(Time.time - _lastShot, FireKick))
                _fire.SetTime(0);
            _lastShot = Time.time;
            if (WeaponL) PlayFireFor(DualPistol.Last(gameObject));
        }

        // ------------------------------------------------------------------ run

        void Update() => Tick(Time.deltaTime);

        /// One frame of the animation logic (Update; EditMode tests step it directly).
        public void Tick(float dt)
        {
            if (!_graph.IsValid()) return;
            if (_health && _health.IsDead != _dead)
            {
                if (_health.IsDead) Die(); else Revive();
            }
            if (_dead)
            {
                if (_death.IsValid() && _death.GetTime() >= _deathClip.length) { _death.SetTime(_deathClip.length); _death.Pause(); }
                return;
            }

            Vector3 v;
            var p = transform.position;
            if (VelocitySource != null) v = VelocitySource();
            else
            {
                var d = p - _lastPos;
                v = _hasLastPos && dt > 0f && d.sqrMagnitude < 9f ? d / dt : Vector3.zero;   // a teleport is not a walk
            }
            _lastPos = p; _hasLastPos = true;
            v.y = 0f;
            _vel = Vector3.Lerp(_vel, v, 1f - Mathf.Exp(-12f * dt));

            float signed = CharacterAnimMath.SignedSpeed(_vel, transform.forward);
            float speed = Mathf.Abs(signed);
            bool soldier = Kind == CharacterKind.Soldier;
            WalkWeight = _idle.IsValid() ? CharacterAnimMath.WalkBlend(speed) : 1f;
            WalkRate = soldier
                ? CharacterAnimMath.WalkRate(signed, _clipSpeed, SoldierMinRate, SoldierMaxRate)
                : CharacterAnimMath.WalkRate(signed, _clipSpeed, ZombieMinRate, ZombieMaxRate);
            // Sprint: crossfade walk -> run around 2.5 m/s, the run at speed / its natural speed. Backwards too, played in
            // reverse: the 5 m/s back-pedal is far past what the walk clip can follow (feet would slide at the rate cap).
            RunWeight = _run.IsValid() ? CharacterAnimMath.RunBlend(speed) : 0f;
            RunRate = _run.IsValid() ? CharacterAnimMath.SignedRunRate(signed, _runClipSpeed) : 0f;
            _crouchW = CharacterAnimMath.Approach(_crouchW, Mathf.Clamp01(Crouch), 5f, dt);
            _slideW = CharacterAnimMath.Approach(_slideW, Mathf.Clamp01(Slide), 6f, dt);
            bool crouchClips = HasCrouchClips;
            float lowW = crouchClips ? _crouchW : 0f;
            float crouchRate = CharacterAnimMath.WalkRate(signed, _crouchClipSpeed, SoldierMinRate, SoldierMaxRate);
            // Roll: md's clip once, its travel stretched over the motor's roll, then the settle (or straight back to the walk).
            float rollLen = _rollClip ? _rollClip.length : 0f;
            float rollSince = _roll.IsValid() ? CharacterAnimMath.RollSince(Time.time, RollStart, RollDuration, rollLen) : -1f;
            RollWeight = rollSince >= 0f ? CharacterAnimMath.RollWeight(rollSince, RollDuration, rollLen, speed > 0.5f) : 0f;
            if (rollSince >= 0f) _roll.SetTime(CharacterAnimMath.RollClipTime(rollSince, RollDuration, rollLen));
            // No run clip: lean into the over-speed walk instead.
            _lean = soldier && !_run.IsValid() ? CharacterAnimMath.OverspeedLean(speed, _clipSpeed, SoldierMaxRate) * WalkWeight : 0f;
            if (soldier && Time.frameCount % 30 == 0) RefreshTeamTint();
            if (!soldier && speed < CharacterAnimMath.IdleSpeed && !_idle.IsValid()) WalkRate = 0.35f;   // no zombie idle: a slow sway
            // One shared normalized phase: walk and run stay on the same foot through the crossfade.
            float runLen = _runClip ? _runClip.length : 1f;
            float crouchLen = _crouchWalkClip ? _crouchWalkClip.length : 1f;
            float before = _phase;
            _phase += dt * ((1f - lowW) * ((1f - RunWeight) * WalkRate / _walkClip.length + RunWeight * RunRate / runLen) + lowW * crouchRate / crouchLen);
            _phase = Mathf.Repeat(_phase, 1f);
            int foot = CharacterAnimMath.FootPlantCrossed(before, _phase, CharacterAnimMath.FootPlantPhase);
            if (foot >= 0 && WalkWeight > 0.35f && speed > CharacterAnimMath.IdleSpeed && RollWeight < 0.5f) FootPlant?.Invoke(this, foot);
            _walk.SetTime(_phase * _walkClip.length);
            if (_run.IsValid()) _run.SetTime(_phase * runLen);
            if (_crouchWalk.IsValid()) _crouchWalk.SetTime(_phase * crouchLen);
            var mix = CharacterAnimMath.Mix(WalkWeight, RunWeight, _crouchW, RollWeight, _idle.IsValid(), _run.IsValid(), crouchClips, _roll.IsValid());
            _loco.SetInputWeight(InWalk, mix.walk);
            _loco.SetInputWeight(InRun, _run.IsValid() ? mix.run : 0f);
            _loco.SetInputWeight(InIdle, _idle.IsValid() ? mix.idle : 0f);
            _loco.SetInputWeight(InCrouchWalk, crouchClips ? mix.crouchWalk : 0f);
            _loco.SetInputWeight(InCrouchIdle, crouchClips ? mix.crouchIdle : 0f);
            _loco.SetInputWeight(InRoll, _roll.IsValid() ? mix.roll : 0f);

            if (_fire.IsValid())
            {
                float since = Time.time - _lastShot;
                bool aim = Aiming || (AimingSource != null && AimingSource());
                float fireTarget = CharacterAnimMath.FireTarget(aim, since);
                FireWeight = CharacterAnimMath.Approach(FireWeight, fireTarget, CharacterAnimMath.FireWeightRate(FireWeight, fireTarget, since), dt);
                _layers.SetInputWeight(1, FireWeight * (1f - RollWeight));
                // one kick per shot; aiming alone holds the pose still
                _fire.SetSpeed(CharacterAnimMath.FireClipRuns(since, FireKick) ? 1f : 0f);
            }
            if (BodyHitbox) SetBodyHeight(_bodyHeight * (1f - 0.35f * _crouchW - 0.45f * _slideW));
            TickActions(dt);
        }

        void LateUpdate()
        {
            if (!_graph.IsValid() || _dead || Kind != CharacterKind.Soldier || !Visible()) return;
            float crouchOff = CharacterAnimMath.CrouchOffsetWeight(_crouchW, HasCrouchClips, RollWeight, _roll.IsValid());
            if (_poseHandler != null && (crouchOff > 0.01f || _slideW > 0.01f || _lean > 0.005f || _dualMirror))
            {
                var o = CharacterRig.PoseOffset.Lerp(CrouchPose * crouchOff, SlidePose, _slideW);
                o.lean += _lean;
                CharacterRig.ApplyPoseOffset(_poseHandler, ref _hp, _anim.transform, o, _dualMirror);
            }
            float upper = 1f - RollWeight;   // the roll owns the whole body; aim and grip ease back in after it
            CharacterRig.TurnUpperBody(_anim, transform.right, Mathf.Clamp(Pitch, -70f, 70f) * 0.8f * upper);
            AimWhileFiring(FireWeight * upper);
            // Rifle-class holds: left hand onto the handguard grip (after everything else moved the arms and gun).
            if (_gripL && ClipSet == "Rifle" && GripIKWeight * upper > 0f)
            {
                CharacterRig.GripLeftHand(_lClav, _lUpper, _lLower, _lHand, _gripL, _gripRot, GripIKWeight * upper, -transform.up);
            }
            PlaceLeftGun();   // dual pistols: the left hand holds its own gun, no grip IK
        }

        /// Firing on the move: md's walk and run sway the spine, so the rifle pointed up to ~12 deg sideways and ~15 deg low
        /// at the walk / run peaks (measured in Play Mode). While the fire layer is up the spine turns the barrel back onto the
        /// aim line (Pitch). Visual only: shots come from the camera ray (local) and the server (remote).
        /// 40 (was 25): at 60 deg camera pitch the barrel still sat 10-12.6 deg off the aim line (pistol and rifle,
        /// measured 2026-12-25); 40 covers +-60, leaves ~4 deg at the +-70 extreme.
        public const float FireAimMaxDegrees = 40f;
        Transform _aimMuzzle, _aimMuzzleOf;

        void AimWhileFiring(float weight)
        {
            if (weight <= 0.01f || !Weapon) return;
            if (_aimMuzzleOf != Weapon)
            {
                _aimMuzzleOf = Weapon; _aimMuzzle = null;
                foreach (var t in Weapon.GetComponentsInChildren<Transform>(true))
                    if (t.name.StartsWith("Socket_Muzzle") || t.name == "Muzzle") { _aimMuzzle = t; break; }
            }
            var spine = _anim.GetBoneTransform(HumanBodyBones.Spine);
            if (!_aimMuzzle || !spine) return;
            var aim = CharacterRig.AimDirection(transform.forward, transform.right, Mathf.Clamp(Pitch, -70f, 70f));
            spine.rotation = CharacterRig.AimCorrection(_aimMuzzle.forward, aim, weight, FireAimMaxDegrees) * spine.rotation;
            // Dual pistols: the spine lines up the right gun; the left one still pointed ~4.5 deg sideways and ~9 deg high
            // walking and running (measured). Its own wrist turns it onto the same line (small: the hand stays on the grip).
            if (!WeaponL) return;
            if (_aimMuzzleLOf != WeaponL)
            {
                _aimMuzzleLOf = WeaponL; _aimMuzzleL = null;
                foreach (var t in WeaponL.GetComponentsInChildren<Transform>(true))
                    if (t.name.StartsWith("Socket_Muzzle") || t.name == "Muzzle") { _aimMuzzleL = t; break; }
            }
            var leftHand = _anim.GetBoneTransform(HumanBodyBones.LeftHand);
            if (_aimMuzzleL && leftHand && WeaponL.IsChildOf(leftHand))
                leftHand.rotation = CharacterRig.AimCorrection(_aimMuzzleL.forward, aim, weight, FireAimLeftMaxDegrees) * leftHand.rotation;
        }

        public const float FireAimLeftMaxDegrees = 15f;
        Transform _aimMuzzleL, _aimMuzzleLOf;

        bool Visible()
        {
            if (_anim.cullingMode == AnimatorCullingMode.AlwaysAnimate) return true;
            foreach (var r in Renderers) if (r && r.isVisible) return true;
            return false;
        }

        /// Death clip over everything (idempotent). Colliders are switched off by the game code that owns them.
        public void Die()
        {
            if (_dead) return;
            _dead = true;
            if (!_graph.IsValid() || !_deathClip) return;
            if (!_death.IsValid())
            {
                _death = AnimationClipPlayable.Create(_graph, _deathClip);
                _graph.Connect(_death, 0, _layers, 2);
            }
            _death.SetTime(0);
            _death.SetSpeed(1);
            _death.Play();
            _layers.SetInputWeight(1, 0f);
            _layers.SetInputWeight(2, 1f);
        }

        /// Back on its feet (co-op players revived at the next stage).
        public void Revive()
        {
            if (!_dead) return;
            _dead = false;
            if (_layers.IsValid()) _layers.SetInputWeight(2, 0f);
            if (HeadHitbox) HeadHitbox.enabled = true;
            if (BodyHitbox) BodyHitbox.enabled = true;
        }

        /// The death look for any character root: md's clip when it has a model, else the graybox topple.
        public static void PlayDeath(GameObject root)
        {
            foreach (var c in root.GetComponentsInChildren<Collider>()) if (c is not CharacterController) c.enabled = false;
            if (root.TryGetComponent<CharacterAnimator>(out var ca) && ca._graph.IsValid()) ca.Die();
            else root.transform.Rotate(80f, 0, 0);
        }

        /// Renderers to hide (shadows only) in first person.
        public Renderer[] FirstPersonHidden()
        {
            if (_fpHidden != null) return _fpHidden;
            var list = new System.Collections.Generic.List<Renderer>(Renderers);
            if (Weapon) list.AddRange(Weapon.GetComponentsInChildren<Renderer>(true));
            if (WeaponL) list.AddRange(WeaponL.GetComponentsInChildren<Renderer>(true));
            return _fpHidden = list.ToArray();
        }

        System.Collections.Generic.List<(SkinnedMeshRenderer lod0, Mesh full, Mesh shadow)> _shadowPairs;

        /// While your own body only casts a shadow (first person), LOD0 draws LOD1's mesh: same bones and bind poses,
        /// a third of the triangles in every shadow cascade, and nobody sees the difference in a shadow.
        public void UseShadowBody(bool hidden)
        {
            if (!Model) return;
            // Body and each glove: LOD0 swaps to the LOD1 mesh of the same name (never another part's).
            _shadowPairs ??= CharacterRig.ShadowPairs(Model.GetComponentsInChildren<SkinnedMeshRenderer>(true));
            foreach (var (lod0, full, shadow) in _shadowPairs) CharacterRig.SetShadowBody(lod0, full, shadow, hidden);
        }

        /// Shadows-only switch for everything this character draws (used for the local body in first person).
        public void SetShadowsOnly(bool on)
        {
            foreach (var r in FirstPersonHidden()) r.shadowCastingMode = on ? ShadowCastingMode.ShadowsOnly : ShadowCastingMode.On;
        }
    }
}
