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
        /// Ground speed (m/s) at which md's in-place walk clips look right at rate 1. Tunable live.
        public static float SoldierClipSpeed = 3f, ZombieClipSpeed = 1.6f;
        public static float SoldierMinRate = 0.7f, SoldierMaxRate = 2.4f, ZombieMinRate = 0.6f, ZombieMaxRate = 2.4f;
        /// md's soldier is about 2 m tall; scaled to the 1.8 m character controller.
        public const float SoldierScale = 0.9f;
        /// Pose offsets for Sneak (crouch) and Slide, over the clips.
        public static CharacterRig.PoseOffset CrouchPose = new() { thigh = 0.42f, knee = -0.55f, foot = 0.32f, lean = 0.22f, drop = 0.3f };
        public static CharacterRig.PoseOffset SlidePose = new() { thigh = 0.6f, knee = -0.45f, foot = 0.1f, lean = -0.12f, drop = 0.5f };

        public CharacterKind Kind { get; private set; }
        public Animator Animator => _anim;
        public Transform Model { get; private set; }
        public Transform Rifle { get; private set; }
        public SphereCollider HeadHitbox { get; private set; }
        public CapsuleCollider BodyHitbox { get; private set; }
        public Renderer[] Renderers { get; private set; } = Array.Empty<Renderer>();
        public string Skin { get; private set; }
        public bool Dead => _dead;
        public float WalkWeight { get; private set; }
        public float FireWeight { get; private set; }
        public float WalkRate { get; private set; }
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
        /// Look pitch in degrees (+ = down, camera convention): the upper body follows a part of it.
        public float Pitch;

        Animator _anim;
        PlayableGraph _graph;
        AnimationLayerMixerPlayable _layers;
        AnimationMixerPlayable _loco;
        AnimationClipPlayable _walk, _idle, _fire, _death;
        AnimationClip _walkClip, _deathClip;
        HumanPoseHandler _poseHandler;
        HumanPose _hp;
        Health _health;
        Vector3 _lastPos, _vel;
        float _walkTime, _lastShot = -99f, _crouchW, _slideW, _bodyHeight;
        bool _dead, _hasLastPos, _lod0Only;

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
            if (a.rifle)
            {
                var rifle = Instantiate(a.rifle);
                rifle.name = "Rifle";
                foreach (var c in rifle.GetComponentsInChildren<Collider>()) CharacterRig.SafeDestroy(c);
                var socket = CharacterRig.RifleSocket(ca.Model);
                rifle.transform.SetParent(socket ? socket : ca.Model, false);
                ca.Rifle = rifle.transform;
            }
            ca._lod0Only = local;   // no LODGroup on your own body: only LOD0 renders
            ca.SetSkin(skinId);
            if (local) SetLayer(ca.Model, 2);
            else
            {
                ca.AddHitboxes(0.3f, 0.15f);
                ca.AddLods();
            }
            ca._anim.cullingMode = local ? AnimatorCullingMode.AlwaysAnimate : AnimatorCullingMode.CullUpdateTransforms;
            ca.BuildGraph(a.soldierWalk, a.soldierIdle, a.soldierFire, a.zombieDeath);   // humanoid: the zombie fall retargets
            if (a.soldier.GetComponentInChildren<Animator>().avatar is { isHuman: true } av)
                ca._poseHandler = new HumanPoseHandler(av, ca._anim.transform);
            return ca;
        }

        /// md's zombie for the type, with its material and clips.
        public static CharacterAnimator AttachZombie(GameObject root, ZombieType type)
        {
            var a = LobbyAssets.Load();
            if (a == null || !a.zombieWalk || a.zombies.Length == 0) return null;
            int i = Array.FindIndex(a.zombies, z => z && z.name.EndsWith(type.ToString()));
            if (i < 0) i = Mathf.Min((int)type, a.zombies.Length - 1);
            var ca = root.GetOrAdd<CharacterAnimator>();
            ca.Kind = CharacterKind.Zombie;
            ca.Spawn(a.zombies[i], 1f);
            if (i < a.zombieMaterials.Length && a.zombieMaterials[i])
                foreach (var r in ca.Renderers) r.sharedMaterial = a.zombieMaterials[i];
            ca.AddHitboxes(type == ZombieType.Tank ? 0.5f : 0.32f, type == ZombieType.Tank ? 0.24f : 0.17f);
            ca.AddLods();
            ca._anim.cullingMode = AnimatorCullingMode.CullUpdateTransforms;
            ca.BuildGraph(a.ZombieWalk(i), null, null, a.ZombieDeath(i));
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
            CharacterRig.ApplySoldierSkin(Model.gameObject, LobbyAssets.Load()?.SkinFor(skinId), _lod0Only);
            if (Model.GetComponent<LODGroup>() is { } lg) lg.RecalculateBounds();
        }

        /// A capsule from the floor to the neck and a sphere on the head bone, named for WeaponFire's head shot check.
        void AddHitboxes(float bodyRadius, float headRadius)
        {
            var headBone = _anim.GetBoneTransform(HumanBodyBones.Head);
            float neckY = headBone ? transform.InverseTransformPoint(headBone.position).y : 1.6f;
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
            bool hasLods = Array.Exists(Renderers, r => r.name.EndsWith("LOD1"));
            LOD[] lods = hasLods
                ? new[]
                {
                    new LOD(0.25f, Where(r => r.name.EndsWith("LOD0") || r.name.EndsWith("Crest"))),
                    new LOD(0.08f, Where(r => r.name.EndsWith("LOD1"))),
                    new LOD(0.012f, Where(r => r.name.EndsWith("LOD2"))),
                }
                : new[] { new LOD(0.012f, Renderers) };
            lg.SetLODs(lods);
            lg.RecalculateBounds();
        }

        static void SetLayer(Transform t, int layer)
        {
            t.gameObject.layer = layer;
            foreach (Transform c in t) SetLayer(c, layer);
        }

        void BuildGraph(AnimationClip walk, AnimationClip idle, AnimationClip fire, AnimationClip death)
        {
            _walkClip = walk;
            _deathClip = death;
            _graph = PlayableGraph.Create(name + "_Anim");
            _graph.SetTimeUpdateMode(DirectorUpdateMode.GameTime);
            var output = AnimationPlayableOutput.Create(_graph, "anim", _anim);
            _layers = AnimationLayerMixerPlayable.Create(_graph, 3);   // 0 locomotion, 1 fire (upper body), 2 death
            _loco = AnimationMixerPlayable.Create(_graph, 2);
            _walk = AnimationClipPlayable.Create(_graph, walk);
            _walk.SetSpeed(0);   // time driven by hand so it can run backwards
            _walk.SetApplyFootIK(true);
            _graph.Connect(_walk, 0, _loco, 0);
            if (idle)
            {
                _idle = AnimationClipPlayable.Create(_graph, idle);
                _graph.Connect(_idle, 0, _loco, 1);
            }
            _loco.SetInputWeight(0, 1f);
            _graph.Connect(_loco, 0, _layers, 0);
            _layers.SetInputWeight(0, 1f);
            if (fire)
            {
                _fire = AnimationClipPlayable.Create(_graph, fire);
                _graph.Connect(_fire, 0, _layers, 1);
                _layers.SetLayerMaskFromAvatarMask(1, CharacterRig.UpperBodyMask());
                _layers.SetInputWeight(1, 0f);
            }
            output.SetSourcePlayable(_layers);
            _walkTime = UnityEngine.Random.value * walk.length;   // crowds don't walk in step
            _graph.Play();
            if (!Application.isPlaying) _graph.Evaluate(0f);
        }

        // Builders may add the Health after the model (ZombieAI.Build), so look again once everything exists.
        void Start() { if (!_health) _health = GetComponentInParent<Health>(); }

        void OnEnable() => WeaponFire.Shot += OnShot;
        void OnDisable() => WeaponFire.Shot -= OnShot;

        void OnDestroy() => ReleaseGraph();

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
        public void NotifyShot() => _lastShot = Time.time;

        // ------------------------------------------------------------------ run

        void Update()
        {
            if (!_graph.IsValid()) return;
            float dt = Time.deltaTime;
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
                ? CharacterAnimMath.WalkRate(signed, SoldierClipSpeed, SoldierMinRate, SoldierMaxRate)
                : CharacterAnimMath.WalkRate(signed, ZombieClipSpeed, ZombieMinRate, ZombieMaxRate);
            if (!soldier && speed < CharacterAnimMath.IdleSpeed) WalkRate = 0.35f;   // no zombie idle: a slow sway
            _walkTime += WalkRate * dt;
            _walk.SetTime(Mathf.Repeat(_walkTime, _walkClip.length));
            if (_idle.IsValid())
            {
                _loco.SetInputWeight(0, WalkWeight);
                _loco.SetInputWeight(1, 1f - WalkWeight);
            }

            if (_fire.IsValid())
            {
                float since = Time.time - _lastShot;
                bool aim = Aiming || (AimingSource != null && AimingSource());
                FireWeight = CharacterAnimMath.Approach(FireWeight, CharacterAnimMath.FireTarget(aim, since), 8f, dt);
                _layers.SetInputWeight(1, FireWeight);
                _fire.SetSpeed(since < CharacterAnimMath.FireHoldSeconds ? 1f : 0f);   // aiming alone holds the pose still
            }
            _crouchW = CharacterAnimMath.Approach(_crouchW, Mathf.Clamp01(Crouch), 5f, dt);
            _slideW = CharacterAnimMath.Approach(_slideW, Mathf.Clamp01(Slide), 6f, dt);
            if (BodyHitbox) SetBodyHeight(_bodyHeight * (1f - 0.35f * _crouchW - 0.45f * _slideW));
        }

        void LateUpdate()
        {
            if (!_graph.IsValid() || _dead || Kind != CharacterKind.Soldier || !Visible()) return;
            if (_poseHandler != null && (_crouchW > 0.01f || _slideW > 0.01f))
            {
                var o = CharacterRig.PoseOffset.Lerp(CrouchPose * _crouchW, SlidePose, _slideW);
                CharacterRig.ApplyPoseOffset(_poseHandler, ref _hp, _anim.transform, o);
            }
            CharacterRig.TurnUpperBody(_anim, transform.right, Mathf.Clamp(Pitch, -70f, 70f) * 0.8f);
        }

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
            var list = new System.Collections.Generic.List<Renderer>(Renderers);
            if (Rifle) list.AddRange(Rifle.GetComponentsInChildren<Renderer>(true));
            return list.ToArray();
        }

        /// Shadows-only switch for everything this character draws (used for the local body in first person).
        public void SetShadowsOnly(bool on)
        {
            foreach (var r in FirstPersonHidden()) r.shadowCastingMode = on ? ShadowCastingMode.ShadowsOnly : ShadowCastingMode.On;
        }
    }
}
