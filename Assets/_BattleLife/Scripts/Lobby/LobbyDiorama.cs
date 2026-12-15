using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

namespace BattleLife.Lobby
{
    /// <summary>Main-menu backdrop: the player's squad (equipped skins, party members beside the
    /// leader) walks toward the camera with rifles while zombies close in from the flanks and get
    /// shot. The ground scrolls (treadmill) so the camera moves with the squad. Uses md's clips
    /// from <see cref="LobbyAssets"/> when present, otherwise code-driven humanoid poses.</summary>
    public class LobbyDiorama : MonoBehaviour
    {
        public const float WalkSpeed = 1.3f;
        public const int MaxSquad = 4;
        // Framing (tunable live). The camera walks backwards ahead of the squad, offset so the
        // leader sits right of the menu column (screen right is world -X: the camera looks down -Z).
        public static Vector3 CamPos = new(1.7f, 1.5f, 4.4f), CamLook = new(1.1f, 1.05f, 0f);
        public static float LensShiftX = 0f, ExposureEV = 7.6f, KeyLux = 6000f, RimLumen = 20000f;
        /// Live overrides for the code-driven poses (muscle name -> value), for tuning from the editor.
        /// Testing/preview only: forces the squad's skins instead of the real party.
        public static List<string> SquadOverride;
        /// Zombies further ahead than this are still off the right edge of the frame.
        public static float OnScreenZ = 1.6f;
        /// Crouched walk applied over the clips: muscle offsets and hip drop (knee about 138 degrees).
        public static float CrouchKnee = -0.26f, CrouchThigh = 0.20f, CrouchFoot = 0.22f, CrouchLean = 0.18f, CrouchDrop = 0.07f;   // measured: planted knee 138-140
        public static readonly Dictionary<string, float> SoldierTweaks = new(), ZombieTweaks = new();
        /// Squad slots: leader first, then left/right of him and a step behind.
        static readonly Vector3[] Slots = { new(0, 0, 0), new(-1.5f, 0, -0.9f), new(1.5f, 0, -0.9f), new(-3f, 0, -1.8f) };
        const float TrackStart = -30f, TrackEnd = 26f, Tile = 4f;

        LobbyAssets _a;
        Camera _cam;
        Exposure _exposure;
        Light _key, _rim;
        Transform _world;                      // everything that scrolls
        readonly List<Transform> _scrolling = new();
        readonly List<Trooper> _squad = new();
        readonly List<Zombie> _zombies = new();
        float _spawnTimer = 3f, _move = 1f;   // _move: 1 walking, 0 halted to fight a wave
        readonly System.Random _rng = new(7);

        public static LobbyDiorama Instance { get; private set; }
        public Camera Camera => _cam;
        public int SquadSize => _squad.Count;

        /// Builds the diorama when the lobby assets exist. Returns null otherwise (menu keeps its flat background).
        public static LobbyDiorama TryCreate(string equippedSkin)
        {
            var a = LobbyAssets.Load();
            if (a == null || a.soldier == null) return null;
            var d = new GameObject("LobbyDiorama").AddComponent<LobbyDiorama>();
            d._a = a;
            d.Build(equippedSkin);
            return Instance = d;
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
            foreach (var t in _squad) t.actor.Dispose();
            foreach (var z in _zombies) z.actor.Dispose();
        }

        class Trooper
        {
            public Actor actor;
            public Transform rifle, muzzle, chest;
            public string skin;
            public Vector3 slot;
            public Zombie target;
            public LineRenderer tracer;
            public Light flash;
            public float cooldown, flashTime;
            public int burst;
        }

        // ------------------------------------------------------------------ build

        void Build(string skin)
        {
            BuildCameraAndLight();
            _world = new GameObject("ScrollingWorld").transform;
            _world.SetParent(transform);
            BuildGround();
            SetSquad(new List<string> { skin });
        }

        void BuildCameraAndLight()
        {
            _cam = new GameObject("LobbyCamera").AddComponent<Camera>();
            _cam.transform.SetParent(transform);
            _cam.fieldOfView = 40f;
            _cam.nearClipPlane = 0.1f;
            _cam.farClipPlane = 200f;
            _cam.tag = "MainCamera";
            _cam.transform.position = CamPos;

            _key = new GameObject("Moon").AddComponent<Light>();
            _key.transform.SetParent(transform);
            _key.type = LightType.Directional;
            _key.gameObject.AddComponent<HDAdditionalLightData>();
            _key.lightUnit = LightUnit.Lux;
            _key.intensity = KeyLux;
            _key.color = new Color(0.62f, 0.74f, 1f);
            _key.shadows = LightShadows.Soft;
            _key.transform.rotation = Quaternion.Euler(40f, 200f, 0f); // from in front of the squad, upper left

            _rim = new GameObject("RimLight").AddComponent<Light>();
            _rim.transform.SetParent(transform);
            _rim.type = LightType.Spot;
            _rim.gameObject.AddComponent<HDAdditionalLightData>();
            _rim.lightUnit = LightUnit.Lumen;
            _rim.intensity = RimLumen;
            _rim.range = 30f;
            _rim.spotAngle = 70f;
            _rim.color = new Color(1f, 0.55f, 0.2f);
            _rim.transform.position = new Vector3(2f, 4.5f, -6f);    // behind the squad: warm edge light
            _rim.transform.LookAt(new Vector3(0, 1.2f, 0));

            // Night mood: gradient sky, fixed exposure, height fog.
            var vol = new GameObject("LobbyVolume").AddComponent<Volume>();
            vol.transform.SetParent(transform);
            vol.isGlobal = true;
            vol.priority = 10;
            var p = vol.profile = ScriptableObject.CreateInstance<VolumeProfile>();
            p.Add<VisualEnvironment>().skyType.Override((int)SkyType.Gradient);
            var sky = p.Add<GradientSky>();
            sky.top.Override(new Color(0.01f, 0.02f, 0.05f));
            sky.middle.Override(new Color(0.05f, 0.1f, 0.16f));
            sky.bottom.Override(new Color(0.02f, 0.03f, 0.04f));
            _exposure = p.Add<Exposure>();
            _exposure.mode.Override(ExposureMode.Fixed);
            _exposure.fixedExposure.Override(ExposureEV);
            var fog = p.Add<Fog>();
            fog.enabled.Override(true);
            fog.meanFreePath.Override(30f);
            fog.baseHeight.Override(0f);
            fog.maximumHeight.Override(6f);
            fog.albedo.Override(new Color(0.35f, 0.45f, 0.55f));
        }

        void BuildGround()
        {
            if (_a.floorTile)
            {
                for (float z = TrackStart; z < TrackEnd; z += Tile)
                    for (float x = -14f; x <= 14f; x += Tile)
                        AddScrolling(_a.floorTile, new Vector3(x, 0, z), Quaternion.identity);
            }
            else
            {
                var plane = GameObject.CreatePrimitive(PrimitiveType.Plane);
                plane.transform.SetParent(transform);
                plane.transform.localScale = new Vector3(10, 1, 10);
                plane.GetComponent<Renderer>().sharedMaterial = Lit(new Color(0.08f, 0.09f, 0.1f));
            }
            if (_a.props.Length == 0) return;
            for (float z = TrackStart; z < TrackEnd; z += 5f)
                foreach (var side in new[] { -1f, 1f })
                {
                    if (_rng.NextDouble() < 0.4) continue;
                    var prefab = _a.props[_rng.Next(_a.props.Length)];
                    float x = side * (6.5f + (float)_rng.NextDouble() * 4f); // clear of the zombies' approach
                    AddScrolling(prefab, new Vector3(x, 0, z + (float)_rng.NextDouble() * 2f), Quaternion.Euler(0, _rng.Next(4) * 90f, 0));
                }
        }

        void AddScrolling(GameObject prefab, Vector3 pos, Quaternion rot)
        {
            var t = Instantiate(prefab, pos, rot, _world).transform;
            foreach (var c in t.GetComponentsInChildren<Collider>()) Destroy(c);
            _scrolling.Add(t);
        }

        /// The leader's skin (called when the player equips one). Party members keep theirs.
        public void SetSkin(string itemId)
        {
            if (_squad.Count == 0) { SetSquad(new List<string> { itemId }); return; }
            ApplySkin(_squad[0], itemId);
        }

        /// One trooper per party member, leader first. Extra slots are added or removed to match.
        public void SetSquad(IList<string> skins)
        {
            int n = Mathf.Clamp(skins.Count, 1, MaxSquad);
            while (_squad.Count > n)
            {
                var t = _squad[^1];
                t.actor.Dispose();
                Destroy(t.actor.root);
                if (t.rifle) Destroy(t.rifle.gameObject);
                Destroy(t.tracer.gameObject);
                Destroy(t.flash.gameObject);
                _squad.RemoveAt(_squad.Count - 1);
            }
            while (_squad.Count < n) _squad.Add(NewTrooper(Slots[_squad.Count], _squad.Count));
            for (int i = 0; i < n; i++) ApplySkin(_squad[i], skins[i]);
        }

        Trooper NewTrooper(Vector3 slot, int index)
        {
            var go = Instantiate(_a.soldier, transform);
            go.name = index == 0 ? "LobbyLeader" : "LobbyPartyMember" + index;
            go.transform.SetPositionAndRotation(slot, Quaternion.identity);
            var t = new Trooper
            {
                actor = new Actor(go, _a.soldierWalk, _a.soldierFire ?? _a.soldierIdle, true, _a.soldierIdle) { phase = index * 1.7f },
                slot = slot,
                chest = FindDeep(go.transform, "Chest"),
                cooldown = 0.4f * index,
            };
            if (_a.rifle)
            {
                t.rifle = Instantiate(_a.rifle).transform;
                t.rifle.name = go.name + "_Rifle";
                t.muzzle = FindDeep(t.rifle, "Socket_Muzzle") ?? t.rifle;
                // md's mount: the exact rifle placement the clips were solved with.
                var socket = FindDeep(go.transform, "Socket_Weapon_R_Rifle") ?? FindDeep(go.transform, "Socket_Weapon_R");
                if (t.actor.clipDriven && socket) t.rifle.SetParent(socket, false);
                else t.rifle.SetParent(transform);
            }
            t.tracer = new GameObject(go.name + "_Tracer").AddComponent<LineRenderer>();
            t.tracer.transform.SetParent(transform);
            t.tracer.widthMultiplier = 0.025f;
            t.tracer.positionCount = 2;
            t.tracer.material = Unlit(new Color(1f, 0.75f, 0.35f) * 6f);
            t.tracer.enabled = false;
            t.flash = new GameObject(go.name + "_Flash").AddComponent<Light>();
            t.flash.transform.SetParent(transform);
            t.flash.type = LightType.Point;
            t.flash.gameObject.AddComponent<HDAdditionalLightData>();
            t.flash.lightUnit = LightUnit.Lumen;
            t.flash.intensity = 0f;
            t.flash.range = 8f;
            t.flash.color = new Color(1f, 0.7f, 0.35f);
            return t;
        }

        void ApplySkin(Trooper t, string itemId)
        {
            if (t.skin == itemId) return;
            t.skin = itemId;
            var skin = _a.SkinFor(itemId);
            foreach (var r in t.actor.root.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                bool lod0 = r.name.EndsWith("LOD0"), crest = r.name.EndsWith("Crest");
                r.gameObject.SetActive(lod0 || (crest && skin != null && skin.showCrest));
                if (skin?.material) r.sharedMaterial = skin.material;
            }
        }

        /// Zombies come from ahead of the squad, entering on screen right (world -X; the menu covers +X).
        void SpawnZombie()
        {
            if (_a.zombies.Length == 0) return;
            int type = _rng.Next(_a.zombies.Length);
            var go = Instantiate(_a.zombies[type], transform);
            if (type < _a.zombieMaterials.Length && _a.zombieMaterials[type])
                foreach (var r in go.GetComponentsInChildren<Renderer>()) r.sharedMaterial = _a.zombieMaterials[type];
            // Just past the right edge of the frame, ahead of the squad: the scrolling ground carries them into view.
            go.transform.position = new Vector3(-3.6f - (float)_rng.NextDouble() * 1.8f, 0, 2.2f + (float)_rng.NextDouble() * 1.8f);
            var look = -go.transform.position; look.y = 0;
            go.transform.rotation = Quaternion.LookRotation(look);
            float speed = go.name.Contains("Runner") ? 2.2f : go.name.Contains("Tank") ? 1.1f : 1.5f;
            _zombies.Add(new Zombie
            {
                actor = new Actor(go, _a.zombieWalk, _a.zombieDeath, false) { phase = (float)_rng.NextDouble() * 6f },
                speed = speed,
                hp = go.name.Contains("Tank") ? 4 : 2,
                chest = FindDeep(go.transform, "Chest") ?? go.transform,
            });
        }

        // ------------------------------------------------------------------ run

        void Update()
        {
            float dt = Time.deltaTime;
            // The squad never stops: it shoots on the move at zombies coming from ahead.
            _move = 1f;
            float shift = WalkSpeed * _move * dt;   // treadmill: the world slides back past the squad
            foreach (var t in _scrolling)
            {
                t.position += Vector3.back * shift;
                if (t.position.z < TrackStart) t.position += Vector3.forward * (TrackEnd - TrackStart);
            }

            for (int i = _zombies.Count - 1; i >= 0; i--)
            {
                var z = _zombies[i];
                var tr = z.actor.root.transform;
                if (z.dead)
                {
                    z.deadTime += dt;
                    tr.position += Vector3.back * shift;
                    if (z.deadTime > 2.2f) tr.position += Vector3.down * dt * 0.6f;
                    if (z.deadTime > 4f || tr.position.z < TrackStart) { z.actor.Dispose(); Destroy(tr.gameObject); _zombies.RemoveAt(i); }
                    continue;
                }
                var near = Nearest(tr.position);
                var to = near - tr.position; to.y = 0;
                if (to.sqrMagnitude > 0.01f) tr.rotation = Quaternion.Slerp(tr.rotation, Quaternion.LookRotation(to), dt * 2f);
                tr.position += tr.forward * z.speed * dt + Vector3.back * shift; // they stand on the scrolling ground
                if (to.magnitude < 1.5f || tr.position.z < -2.5f) Kill(z); // never reaches or gets past the squad
            }
            _spawnTimer -= dt;
            if (_spawnTimer <= 0 && _zombies.FindAll(z => !z.dead).Count < 1 + _squad.Count)
            {
                SpawnZombie();
                _spawnTimer = 1.4f + (float)_rng.NextDouble() * 1.6f;
            }

            foreach (var t in _squad) TickTrooper(t, dt);
            foreach (var z in _zombies) z.actor.Tick(dt, !z.dead);
            UpdateCamera(dt);
            if (_exposure) _exposure.fixedExposure.value = ExposureEV;
            if (_key) _key.intensity = KeyLux;
            if (_rim) _rim.intensity = RimLumen;
        }

        Vector3 Nearest(Vector3 p)
        {
            Vector3 best = _squad.Count > 0 ? _squad[0].slot : Vector3.zero;
            foreach (var t in _squad) if ((t.slot - p).sqrMagnitude < (best - p).sqrMagnitude) best = t.slot;
            return best;
        }

        void TickTrooper(Trooper t, float dt)
        {
            if (t.target == null || t.target.dead || (t.target.chest.position - t.slot).magnitude > 14f || t.target.chest.position.z < t.slot.z + 0.2f)
            {
                t.target = null;
                float best = 14f;
                foreach (var z in _zombies)
                {
                    var zp = z.actor.root.transform.position;
                    if (z.dead || zp.z > OnScreenZ || zp.z < t.slot.z + 0.4f) continue;   // only what the camera sees, and only ahead
                    float d = (z.actor.root.transform.position - t.slot).magnitude;
                    if (d < best) { best = d; t.target = z; }
                }
            }
            var root = t.actor.root.transform;
            // Feet keep walking straight at the camera; only the upper body, head and rifle turn to the target.
            // Steer by the barrel itself, which also cancels the angle the clip holds the rifle at.
            root.rotation = Quaternion.identity;
            float err = 0f;
            if (t.target != null && t.muzzle && t.rifle)
            {
                var to = t.target.chest.position - t.muzzle.position; to.y = 0;
                var barrel = t.rifle.forward; barrel.y = 0;
                err = Vector3.SignedAngle(barrel, to, Vector3.up);
                t.actor.twist = Mathf.Clamp(t.actor.twist + Mathf.Clamp(err, -200f * dt, 200f * dt), -85f, 85f);
            }
            else t.actor.twist = Mathf.MoveTowards(t.actor.twist, 0f, dt * 120f);
            t.actor.moving = _move;
            bool onTarget = t.target != null && Mathf.Abs(err) < 8f;
            t.actor.aim = Mathf.MoveTowards(t.actor.aim, t.target != null ? 1f : 0f, dt * 3f);

            t.cooldown -= dt;
            if (onTarget && t.actor.aim > 0.9f && t.cooldown <= 0)
            {
                Fire(t);
                t.burst++;
                t.cooldown = t.burst % 3 == 0 ? 0.6f + (float)_rng.NextDouble() * 0.4f : 0.1f;
            }
            t.flashTime -= dt;
            t.flash.intensity = t.flashTime > 0 ? 25000f : 0f;
            t.tracer.enabled = t.flashTime > 0.02f;
            t.actor.Tick(dt, true);
        }

        void LateUpdate()
        {
            foreach (var t in _squad)
            {
                t.actor.LatePose();
                if (!t.rifle || t.actor.clipDriven || !t.chest) continue;
                // Code-driven fallback: rifle held at the shoulder, pointing where the trooper aims.
                var root = t.actor.root.transform;
                var fwd = Quaternion.AngleAxis(Mathf.Lerp(14f, 0f, t.actor.aim), root.right) * root.forward;
                t.rifle.position = t.chest.position + root.right * 0.16f + fwd * 0.4f + Vector3.up * Mathf.Lerp(-0.14f, 0.06f, t.actor.aim) - fwd * 0.05f * t.actor.kick;
                t.rifle.rotation = Quaternion.LookRotation(fwd, Vector3.up);
            }
            foreach (var z in _zombies) z.actor.LatePose(z.dead ? z.deadTime : -1f);
        }

        void Fire(Trooper t)
        {
            var z = t.target;
            var from = t.muzzle ? t.muzzle.position : t.actor.root.transform.position + Vector3.up * 1.4f;
            var to = z.chest.position + Random.insideUnitSphere * 0.15f;
            t.tracer.SetPosition(0, from);
            t.tracer.SetPosition(1, to);
            t.flash.transform.position = from;
            t.flashTime = 0.06f;
            t.actor.Kick();
            z.actor.Kick();
            if (--z.hp <= 0) Kill(z);
        }

        static void Kill(Zombie z)
        {
            if (z.dead) return;
            z.dead = true;
            z.actor.Die();
        }

        void UpdateCamera(float dt)
        {
            // The camera backs away at the squad's pace (the world scrolls), with a slow handheld drift.
            float tm = Time.time;
            var pos = CamPos + new Vector3(Mathf.Sin(tm * 0.21f) * 0.15f, Mathf.Sin(tm * 2f * Mathf.PI / 1.0f) * 0.015f, Mathf.Sin(tm * 0.13f) * 0.2f);
            _cam.transform.position = Vector3.Lerp(_cam.transform.position, pos, dt * 3f);
            _cam.transform.rotation = Quaternion.LookRotation(CamLook - _cam.transform.position);
            _cam.usePhysicalProperties = LensShiftX != 0f;
            _cam.lensShift = new Vector2(LensShiftX, 0);
            _cam.fieldOfView = 40f;
        }

        // ------------------------------------------------------------------ helpers

        static Transform FindDeep(Transform t, string name)
        {
            if (t.name == name) return t;
            foreach (Transform c in t) { var f = FindDeep(c, name); if (f) return f; }
            return null;
        }

        static Material Lit(Color c)
        {
            var m = new Material(Shader.Find("HDRP/Lit"));
            m.SetColor("_BaseColor", c);
            return m;
        }

        static Material Unlit(Color hdr)
        {
            var m = new Material(Shader.Find("HDRP/Unlit"));
            m.SetColor("_UnlitColor", hdr);
            return m;
        }

        class Zombie
        {
            public Actor actor;
            public Transform chest;
            public float speed, deadTime;
            public int hp;
            public bool dead;
        }

        /// One animated character: plays md's clips through a playable graph when they exist,
        /// otherwise poses the humanoid muscles from code.
        class Actor
        {
            public readonly GameObject root;
            public readonly bool clipDriven;
            public float phase, aim, kick, moving = 1f;
            public float twist;   // degrees the upper body turns away from the walking direction (same sign as root yaw)
            AnimationMixerPlayable _legs;   // soldier: walk / idle blend
            readonly bool _soldier;
            readonly Animator _anim;
            PlayableGraph _graph;
            AnimationLayerMixerPlayable _mixer;
            readonly AnimationClip _death;
            readonly HumanPoseHandler _pose;
            readonly HumanPoseHandler _crouch;   // soldier with clips: crouch layered on top
            HumanPose _hp;
            Vector3 _bodyPos;
            Quaternion _bodyRot;
            bool _dying;
            readonly Dictionary<string, int> _m = new();

            public Actor(GameObject go, AnimationClip loop, AnimationClip second, bool soldier, AnimationClip idle = null)
            {
                root = go;
                _soldier = soldier;
                _anim = go.GetComponentInChildren<Animator>();
                foreach (var c in go.GetComponentsInChildren<Collider>()) Object.Destroy(c);
                if (_anim && loop)
                {
                    clipDriven = true;
                    _death = soldier ? null : second;
                    _graph = PlayableGraph.Create(go.name);
                    var output = AnimationPlayableOutput.Create(_graph, "anim", _anim);
                    // Layer 0: the walk (or zombie loop). Layer 1: firing on the upper body only, so legs keep walking.
                    _mixer = AnimationLayerMixerPlayable.Create(_graph, 2);
                    if (soldier && idle)
                    {
                        _legs = AnimationMixerPlayable.Create(_graph, 2);
                        _graph.Connect(AnimationClipPlayable.Create(_graph, loop), 0, _legs, 0);
                        _graph.Connect(AnimationClipPlayable.Create(_graph, idle), 0, _legs, 1);
                        _legs.SetInputWeight(0, 1);
                        _graph.Connect(_legs, 0, _mixer, 0);
                    }
                    else _graph.Connect(AnimationClipPlayable.Create(_graph, loop), 0, _mixer, 0);
                    _mixer.SetInputWeight(0, 1);
                    if (soldier && second)
                    {
                        _graph.Connect(AnimationClipPlayable.Create(_graph, second), 0, _mixer, 1);
                        _mixer.SetLayerMaskFromAvatarMask(1, UpperBody());
                        _mixer.SetInputWeight(1, 0);
                    }
                    output.SetSourcePlayable(_mixer);
                    _graph.Play();
                    if (soldier && _anim.avatar && _anim.avatar.isHuman)
                    {
                        _crouch = new HumanPoseHandler(_anim.avatar, _anim.transform);
                        for (int i = 0; i < HumanTrait.MuscleCount; i++) _m[HumanTrait.MuscleName[i]] = i;
                    }
                }
                else if (_anim && _anim.avatar && _anim.avatar.isHuman)
                {
                    _anim.enabled = false;
                    _pose = new HumanPoseHandler(_anim.avatar, _anim.transform);
                    for (int i = 0; i < HumanTrait.MuscleCount; i++) _m[HumanTrait.MuscleName[i]] = i;
                    _pose.GetHumanPose(ref _hp);
                    // Body placement is world-space: keep it as an offset from the root so the body
                    // follows the root's movement and turning (re-reading it every frame drifts).
                    var rt = go.transform;
                    _bodyPos = Quaternion.Inverse(rt.rotation) * (_hp.bodyPosition - rt.position);
                    _bodyRot = Quaternion.Inverse(rt.rotation) * _hp.bodyRotation;
                }
            }

            public void Kick() => kick = 1f;

            static AvatarMask _upper;
            static AvatarMask UpperBody()
            {
                if (_upper) return _upper;
                _upper = new AvatarMask();
                for (var p = AvatarMaskBodyPart.Root; p < AvatarMaskBodyPart.LastBodyPart; p++)
                    _upper.SetHumanoidBodyPartActive(p, p is not (AvatarMaskBodyPart.Root or AvatarMaskBodyPart.LeftLeg or AvatarMaskBodyPart.RightLeg
                        or AvatarMaskBodyPart.LeftFootIK or AvatarMaskBodyPart.RightFootIK));
                return _upper;
            }

            public void Die()
            {
                _dying = true;
                if (!clipDriven || !_death) return;
                var d = AnimationClipPlayable.Create(_graph, _death);
                d.SetDuration(_death.length);
                _graph.Disconnect(_mixer, 0);
                _graph.Connect(d, 0, _mixer, 0);
                _mixer.SetInputWeight(0, 1);
            }

            public void Tick(float dt, bool walking)
            {
                if (walking) phase += moving * dt * (_soldier ? 2f * Mathf.PI / 1.0f : 2f * Mathf.PI / 1.4f);
                kick = Mathf.MoveTowards(kick, 0, dt * 8f);
                if (clipDriven && _soldier && _mixer.IsValid() && _mixer.GetInputCount() > 1 && _mixer.GetInput(1).IsValid())
                {
                    _mixer.SetInputWeight(1, aim);
                    if (_legs.IsValid()) { _legs.SetInputWeight(0, moving); _legs.SetInputWeight(1, 1 - moving); }
                }
            }

            public void LatePose(float deadTime = -1f)
            {
                if (_crouch != null)
                {
                    // Get/SetHumanPose disagree about the root's own rotation (the turn got applied twice),
                    // so pose the crouch with the root briefly unrotated and put it back after.
                    var at = _anim.transform;
                    var keep = at.rotation;
                    at.rotation = Quaternion.identity;
                    _crouch.GetHumanPose(ref _hp);
                    void Add(string n, float v) { if (_m.TryGetValue(n, out var i)) _hp.muscles[i] = Mathf.Clamp(_hp.muscles[i] + v, -1f, 1f); }
                    foreach (var side in new[] { "Left ", "Right " })
                    {
                        Add(side + "Upper Leg Front-Back", CrouchThigh);
                        Add(side + "Lower Leg Stretch", CrouchKnee);
                        Add(side + "Foot Up-Down", CrouchFoot);
                    }
                    Add("Spine Front-Back", CrouchLean);

                    Add("Head Nod Down-Up", -CrouchLean * 0.8f);   // eyes stay level
                    _hp.bodyPosition += Vector3.down * CrouchDrop;
                    _crouch.SetHumanPose(ref _hp);
                    at.rotation = keep;
                    // Upper-body aim: turn spine and chest about the vertical (arms and rifle follow), head a bit more.
                    if (Mathf.Abs(twist) > 0.1f)
                    {
                        var spine = _anim.GetBoneTransform(HumanBodyBones.Spine);
                        var chest = _anim.GetBoneTransform(HumanBodyBones.Chest);
                        var head = _anim.GetBoneTransform(HumanBodyBones.Head);
                        if (spine) spine.rotation = Quaternion.AngleAxis(twist * 0.5f, Vector3.up) * spine.rotation;
                        if (chest) chest.rotation = Quaternion.AngleAxis(twist * 0.5f, Vector3.up) * chest.rotation;
                        if (head) head.rotation = Quaternion.AngleAxis(twist * 0.15f, Vector3.up) * head.rotation;
                    }
                }
                if (_pose == null)
                {
                    if (!clipDriven || _death || deadTime < 0) return;
                    FallOver(deadTime);
                    return;
                }
                _pose.GetHumanPose(ref _hp);
                for (int i = 0; i < _hp.muscles.Length; i++) _hp.muscles[i] = 0f;
                float s = Mathf.Sin(phase), c = Mathf.Cos(phase);
                if (_soldier) SoldierPose(s, c); else ZombiePose(s, c);
                foreach (var kv in _soldier ? SoldierTweaks : ZombieTweaks) M(kv.Key, kv.Value);
                var rt = root.transform;
                _hp.bodyPosition = rt.position + rt.rotation * _bodyPos + Vector3.up * (0.03f * Mathf.Abs(c) - 0.02f);
                _hp.bodyRotation = rt.rotation * _bodyRot;
                _pose.SetHumanPose(ref _hp);
                if (_dying && deadTime >= 0) FallOver(deadTime);
            }

            void FallOver(float t)
            {
                float k = Mathf.SmoothStep(0, 1, Mathf.Clamp01(t / 0.7f));
                root.transform.rotation = Quaternion.Euler(-85f * k, root.transform.eulerAngles.y, 0);
            }

            void M(string name, float v) { if (_m.TryGetValue(name, out var i)) _hp.muscles[i] = Mathf.Clamp(v, -1f, 1f); }

            void Legs(float s, float c, float stride, float knee)
            {
                M("Left Upper Leg Front-Back", stride * s);
                M("Right Upper Leg Front-Back", -stride * s);
                M("Left Lower Leg Stretch", 1f - knee * Mathf.Max(0, -c) - 0.1f);
                M("Right Lower Leg Stretch", 1f - knee * Mathf.Max(0, c) - 0.1f);
                M("Left Foot Up-Down", 0.15f * s);
                M("Right Foot Up-Down", -0.15f * s);
            }

            void SoldierPose(float s, float c)
            {
                Legs(s, c, 0.45f, 0.9f);
                float a = aim;
                M("Spine Front-Back", 0.08f + 0.05f * kick);
                M("Chest Front-Back", 0.05f);
                M("Spine Twist Left-Right", 0.04f * s);
                M("Head Nod Down-Up", -0.05f);
                // Rifle hold: right hand at the grip by the chest, left arm reaching for the handguard.
                M("Right Arm Down-Up", Mathf.Lerp(-0.45f, -0.25f, a));
                M("Right Arm Front-Back", Mathf.Lerp(0.55f, 0.75f, a));
                M("Right Forearm Stretch", Mathf.Lerp(-0.2f, -0.35f, a) - 0.1f * kick);
                M("Right Forearm Twist In-Out", 0.4f);
                M("Right Hand Down-Up", 0.1f);
                M("Left Arm Down-Up", Mathf.Lerp(-0.35f, -0.15f, a));
                M("Left Arm Front-Back", Mathf.Lerp(0.75f, 0.95f, a));
                M("Left Forearm Stretch", Mathf.Lerp(0.2f, 0.35f, a));
                M("Left Forearm Twist In-Out", 0.4f);
                M("Left Shoulder Front-Back", 0.3f);
                M("Right Shoulder Front-Back", 0.2f);
            }

            void ZombiePose(float s, float c)
            {
                Legs(s, c, 0.3f, 0.6f);
                M("Spine Front-Back", 0.35f + 0.2f * kick);
                M("Spine Left-Right", 0.12f * s);
                M("Chest Front-Back", 0.2f);
                M("Head Nod Down-Up", 0.3f);
                M("Head Tilt Left-Right", 0.2f);
                // Classic arms-out lurch, swaying out of step with the legs.
                M("Left Arm Down-Up", 0.05f + 0.1f * c);
                M("Right Arm Down-Up", 0.0f - 0.1f * c);
                M("Left Arm Front-Back", 0.9f);
                M("Right Arm Front-Back", 0.85f);
                M("Left Forearm Stretch", 0.6f);
                M("Right Forearm Stretch", 0.5f);
                M("Left Hand Down-Up", -0.4f);
                M("Right Hand Down-Up", -0.4f);
            }

            public void Dispose()
            {
                if (_graph.IsValid()) _graph.Destroy();
                _pose?.Dispose();
                _crouch?.Dispose();
            }
        }
    }
}
