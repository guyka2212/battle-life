using System.Collections.Generic;
using BattleLife.Core;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

namespace BattleLife.Zombies
{
    /// <summary>A boss's body on every peer: md's model with its LODs, the clip graph (body clips cross-faded,
    /// the worm loop on its own masked layer), the aim after the animation, and the hitboxes.
    /// The host's BossAI (or NetBoss on clients) decides which clip plays.</summary>
    public class BossBody : MonoBehaviour
    {
        public static readonly List<BossBody> All = new();
        /// The boss the HUD shows: the newest one still alive (a Brood is not a boss: no bar).
        public static BossBody Active
        {
            get
            {
                for (int i = All.Count - 1; i >= 0; i--) if (All[i] && !All[i].Health.IsDead && All[i].Profile && All[i].Profile.isBoss) return All[i];
                return null;
            }
        }

        public BossProfile Profile { get; private set; }
        public Health Health { get; private set; }
        public Transform Model { get; private set; }
        public Transform Head { get; private set; }
        /// Worm chains, bone 1 (in the skull) to the tip.
        public Transform[][] Worms { get; private set; } = System.Array.Empty<Transform[]>();
        public int CurrentClip { get; private set; } = -1;
        public float ClipTime => CurrentClip >= 0 && _clips[CurrentClip].IsValid() ? (float)_clips[CurrentClip].GetTime() : 0f;
        public BossClip Current => CurrentClip >= 0 ? Profile.clips[CurrentClip] : null;
        public float WormWeight { get; private set; } = 1f;
        public bool Landed { get; set; } = true;
        /// Where the head and worms look (null = straight ahead).
        public Vector3? AimAt { get; set; }
        /// (clip index, start offset): every Play, so NetBoss can mirror it.
        public event System.Action<int> ClipStarted;

        PlayableGraph _graph;
        AnimationClipPlayable[] _clips;
        AnimationMixerPlayable _body;
        AnimationLayerMixerPlayable _layers;
        AnimationClipPlayable _worm;
        float[] _w;
        float _fade = 0.25f;
        float _aimYaw, _aimPitch, _aimYawVel, _aimPitchVel;

        public static BossBody Build(GameObject root, BossProfile p)
        {
            var body = root.GetComponent<BossBody>() ? root.GetComponent<BossBody>() : root.AddComponent<BossBody>();
            body.Init(p);
            return body;
        }

        void Init(BossProfile p)
        {
            Profile = p;
            Health = gameObject.GetOrAdd<Health>();
            gameObject.GetOrAdd<BossEntranceFx>();   // roar, thud and shake of the entrance, on every peer
            if (p.sounds.Length > 0) gameObject.GetOrAdd<BossSounds>();   // each attack's own sounds, on every peer
            var rb = gameObject.GetOrAdd<Rigidbody>();
            rb.isKinematic = true; rb.useGravity = false;

            if (p.model)
            {
                var m = Instantiate(p.model, transform, false);
                m.name = "Model";
                Model = m.transform;
                var rends = m.GetComponentsInChildren<SkinnedMeshRenderer>(true);
                foreach (var r in rends)
                {
                    if (p.material) r.sharedMaterial = p.material;
                    r.updateWhenOffscreen = false;
                }
                AddLods(m, rends, p);
                foreach (var t in m.GetComponentsInChildren<Transform>(true))
                    if (t.name == "Head") { Head = t; break; }
                Worms = FindWorms(m.transform, p.wormBonePrefix);
                AddHitboxes(m.transform, p);   // before the graph moves anything: the boxes are placed in the rest pose
                BuildGraph(m, p);
            }
            else
            {
                // graybox stand-in: a long box body and a head
                var b = GameObject.CreatePrimitive(PrimitiveType.Cube);
                b.name = "Body"; b.transform.SetParent(transform, false);
                b.transform.localPosition = new Vector3(0, 2.8f, 0); b.transform.localScale = new Vector3(3.5f, 3f, 5.5f);
                b.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.LitColor(new Color(0.35f, 0.3f, 0.25f));
                Model = transform;
            }
            if (!All.Contains(this)) All.Add(this);
        }

        void OnDestroy()
        {
            All.Remove(this);
            if (_graph.IsValid()) _graph.Destroy();
        }

        // ------------------------------------------------------------------ build

        static void AddLods(GameObject m, SkinnedMeshRenderer[] rends, BossProfile p)
        {
            var lods = new List<LOD>();
            float scale = LodScale(m, rends, p);
            for (int i = 0; i < 3; i++)
            {
                var r = System.Array.Find(rends, x => x.name.EndsWith("_LOD" + i));
                if (!r) continue;
                lods.Add(new LOD(p.lodHeights[Mathf.Min(i, p.lodHeights.Length - 1)] * scale, new Renderer[] { r }));
            }
            if (lods.Count == 0) return;
            var g = m.GetComponent<LODGroup>() ? m.GetComponent<LODGroup>() : m.AddComponent<LODGroup>();
            g.SetLODs(lods.ToArray());
            g.RecalculateBounds();
            g.fadeMode = LODFadeMode.CrossFade;
            g.animateCrossFading = true;
            LODGroup.crossFadeAnimationDuration = p.lodCrossFade;
        }

        /// md's switch heights assume a boss lodReferenceSize metres long; scale them by the real size.
        public static float LodScale(GameObject m, SkinnedMeshRenderer[] rends, BossProfile p)
        {
            float real = 0f;
            foreach (var r in rends) if (r.sharedMesh) { var s = r.sharedMesh.bounds.size; real = Mathf.Max(real, Mathf.Max(s.x, Mathf.Max(s.y, s.z))); }
            return real > 0f ? real / p.lodReferenceSize : 1f;
        }

        public static Transform[][] FindWorms(Transform model, string prefix)
        {
            var map = new SortedDictionary<int, SortedDictionary<int, Transform>>();
            foreach (var t in model.GetComponentsInChildren<Transform>(true))
            {
                if (!t.name.StartsWith(prefix)) continue;
                var parts = t.name.Substring(prefix.Length).Split('_');
                if (parts.Length != 2 || !int.TryParse(parts[0], out int w) || !int.TryParse(parts[1], out int b)) continue;
                if (!map.TryGetValue(w, out var chain)) map[w] = chain = new SortedDictionary<int, Transform>();
                chain[b] = t;
            }
            var list = new List<Transform[]>();
            foreach (var kv in map) list.Add(new List<Transform>(kv.Value.Values).ToArray());
            return list.ToArray();
        }

        void AddHitboxes(Transform model, BossProfile p)
        {
            var bones = new Dictionary<string, Transform>();
            foreach (var t in model.GetComponentsInChildren<Transform>(true)) bones[t.name] = t;
            foreach (var h in p.hitboxes)
            {
                if (!bones.TryGetValue(h.bone, out var bone)) continue;
                var go = new GameObject("Hit_" + h.name);
                go.transform.SetParent(bone, false);
                // model space (rest) -> the bone's space
                Vector3 a = bone.InverseTransformPoint(model.TransformPoint(h.a));
                float s = 1f / Mathf.Max(1e-4f, bone.lossyScale.x / model.lossyScale.x);
                if (h.capsule)
                {
                    Vector3 b = bone.InverseTransformPoint(model.TransformPoint(h.b));
                    var c = go.AddComponent<CapsuleCollider>();
                    var d = b - a;
                    go.transform.localPosition = (a + b) * 0.5f;
                    go.transform.localRotation = d.sqrMagnitude > 1e-8f ? Quaternion.FromToRotation(Vector3.up, d.normalized) : Quaternion.identity;
                    c.direction = 1;
                    c.radius = h.radius * s;
                    c.height = d.magnitude + 2f * h.radius * s;
                }
                else
                {
                    var c = go.AddComponent<SphereCollider>();
                    go.transform.localPosition = a;
                    c.radius = h.radius * s;
                }
                var z = go.AddComponent<HitZone>();
                z.multiplier = h.multiplier;
                z.weakSpot = h.weakSpot;
            }
        }

        void BuildGraph(GameObject m, BossProfile p)
        {
            var anim = m.GetComponent<Animator>() ? m.GetComponent<Animator>() : m.AddComponent<Animator>();
            anim.applyRootMotion = false;
            anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;   // the host's worm hits read the bones
            _graph = PlayableGraph.Create("Boss_" + p.name);
            _graph.SetTimeUpdateMode(DirectorUpdateMode.GameTime);
            var output = AnimationPlayableOutput.Create(_graph, "anim", anim);
            _layers = AnimationLayerMixerPlayable.Create(_graph, 2);
            _body = AnimationMixerPlayable.Create(_graph, p.clips.Length);
            _clips = new AnimationClipPlayable[p.clips.Length];
            _w = new float[p.clips.Length];
            for (int i = 0; i < p.clips.Length; i++)
            {
                if (!p.clips[i].clip || p.clips[i].name == p.wormLoop) continue;
                _clips[i] = AnimationClipPlayable.Create(_graph, p.clips[i].clip);
                _clips[i].SetApplyFootIK(false);
                _graph.Connect(_clips[i], 0, _body, i);
                _body.SetInputWeight(i, 0f);
            }
            _graph.Connect(_body, 0, _layers, 0);
            _layers.SetInputWeight(0, 1f);
            var wl = p.Clip(p.wormLoop);
            if (wl != null && wl.clip)
            {
                _worm = AnimationClipPlayable.Create(_graph, wl.clip);
                _worm.SetApplyFootIK(false);
                _graph.Connect(_worm, 0, _layers, 1);
                _layers.SetLayerMaskFromAvatarMask(1, WormMask(m.transform, p.wormBonePrefix));
                _layers.SetInputWeight(1, 1f);
            }
            output.SetSourcePlayable(_layers);
            _graph.Play();
            int idle = p.ClipIndex("Idle");
            if (idle >= 0) { _w[idle] = 1f; _body.SetInputWeight(idle, 1f); CurrentClip = idle; }
        }

        /// Override mask: only the worm bones (every bone whose name starts with the prefix).
        public static AvatarMask WormMask(Transform root, string prefix)
        {
            var mask = new AvatarMask();
            mask.AddTransformPath(root, true);
            for (int i = 0; i < mask.transformCount; i++)
            {
                var path = mask.GetTransformPath(i);
                var leaf = path.Substring(path.LastIndexOf('/') + 1);
                mask.SetTransformActive(i, leaf.StartsWith(prefix));
            }
            return mask;
        }

        // ------------------------------------------------------------------ play

        public void Play(string clip, float offset = 0f) => Play(Profile.ClipIndex(clip), offset);

        /// Starts a body clip from `offset` seconds, cross-fading over its fade time.
        public void Play(int index, float offset = 0f)
        {
            if (_clips == null || index < 0 || index >= _clips.Length || !_clips[index].IsValid()) return;
            var c = Profile.clips[index];
            _clips[index].SetTime(c.loop && c.Length > 0f ? offset % c.Length : Mathf.Min(offset, c.Length));
            _clips[index].SetSpeed(1f);
            _fade = Mathf.Max(0.01f, c.fade);
            if (offset > _fade) { System.Array.Clear(_w, 0, _w.Length); _w[index] = 1f; }   // joining late: no fade
            CurrentClip = index;
            ClipStarted?.Invoke(index);
        }

        /// Walk clip speed (real speed / the clip's 3 m/s).
        public float WalkRateNow { get; private set; } = 1f;

        public void SetRate(string clip, float rate)
        {
            if (clip == "Walk") WalkRateNow = rate;
            int i = Profile.ClipIndex(clip);
            if (_clips != null && i >= 0 && _clips[i].IsValid()) _clips[i].SetSpeed(rate);
        }

        public bool Finished => Current != null && !Current.loop && ClipTime >= Current.Length;

        void Update()
        {
            if (_clips == null || CurrentClip < 0) return;
            float dt = Time.deltaTime;
            float wc = _w[CurrentClip] = Mathf.Min(1f, _w[CurrentClip] + dt / _fade);
            float others = 0f;
            for (int i = 0; i < _w.Length; i++) if (i != CurrentClip) others += _w[i];
            float scale = others > 1e-5f ? (1f - wc) / others : 0f;
            for (int i = 0; i < _w.Length; i++)
            {
                if (i != CurrentClip) _w[i] *= scale;
                if (_clips[i].IsValid()) _body.SetInputWeight(i, _w[i]);
            }
            // worm layer: off (soft) while a clip moves the worms itself, back on near its end; stays off after death
            bool dead = Health && Health.IsDead;
            var cur = Current;
            float target = BossRules.WormWeight(cur, ClipTime, dead);
            WormWeight = cur != null && cur.wormsOwn ? target : Mathf.MoveTowards(WormWeight, target, dt / 0.3f);
            if (_worm.IsValid()) _layers.SetInputWeight(1, WormWeight);
        }

        void LateUpdate()
        {
            if (!Head || Health.IsDead) return;
            // 1) the head turns toward the target, 2) worm bones _06.._10 bend a little more
            float yaw = 0f, pitch = 0f;
            if (AimAt is { } at)
            {
                var to = at - Head.position;
                var local = transform.InverseTransformDirection(to);
                yaw = Mathf.Clamp(Mathf.Atan2(local.x, local.z) * Mathf.Rad2Deg, -Profile.headYawLimit, Profile.headYawLimit);
                pitch = Mathf.Clamp(-Mathf.Atan2(local.y, new Vector2(local.x, local.z).magnitude) * Mathf.Rad2Deg, -Profile.headPitchLimit, Profile.headPitchLimit);
            }
            _aimYaw = Mathf.SmoothDamp(_aimYaw, yaw, ref _aimYawVel, 0.35f);
            _aimPitch = Mathf.SmoothDamp(_aimPitch, pitch, ref _aimPitchVel, 0.35f);
            Head.rotation = Quaternion.AngleAxis(_aimYaw, transform.up) * Quaternion.AngleAxis(_aimPitch, transform.right) * Head.rotation;

            if (AimAt is not { } target || WormWeight <= 0.01f) return;
            float off = Vector3.Angle(transform.forward, Vector3.ProjectOnPlane(target - Head.position, transform.up));
            float k = WormWeight * Mathf.Clamp01((45f - off) / 20f);   // full up to 25 degrees off the face, none past 45
            if (k <= 0f) return;
            foreach (var chain in Worms)
            {
                if (chain.Length < Profile.wormAimLast) continue;
                var tip = chain[^1];
                for (int b = Profile.wormAimFirst - 1; b < Profile.wormAimLast && b < chain.Length - 1; b++)
                {
                    var bone = chain[b];
                    var have = tip.position - bone.position;
                    var want = target - bone.position;
                    if (have.sqrMagnitude < 1e-6f) continue;
                    var full = Quaternion.FromToRotation(have, want);
                    var step = Quaternion.RotateTowards(Quaternion.identity, full, Profile.wormAimDegPerBone * k);
                    bone.rotation = step * bone.rotation;
                }
            }
        }
    }
}
