using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

namespace BattleLife.Fx
{
    /// <summary>Fixed-size round-robin slot picker: the oldest slot is reused once all are taken (decals,
    /// casings, tracers, lights). Pure, EditMode tested.</summary>
    public sealed class RingSlots
    {
        readonly float[] _until;
        int _next;
        public int Capacity => _until.Length;
        public RingSlots(int capacity) => _until = new float[Mathf.Max(1, capacity)];

        /// A free slot if any (expired), else the oldest one.
        public int Take(float now, float lifetime)
        {
            int n = _until.Length;
            for (int k = 0; k < n; k++)
            {
                int i = (_next + k) % n;
                if (_until[i] <= now) { Use(i, now, lifetime); return i; }
            }
            int oldest = _next;   // round robin = oldest first
            Use(oldest, now, lifetime);
            return oldest;
        }

        void Use(int i, float now, float lifetime)
        {
            _until[i] = now + lifetime;
            _next = (i + 1) % _until.Length;
        }

        public int Live(float now) { int c = 0; foreach (var u in _until) if (u > now) c++; return c; }
    }

    // ================================================================ tracers

    /// <summary>Pooled tracer streaks: a bright head flies from muzzle to hit at bullet speed with a short tail.</summary>
    public static class Tracers
    {
        public const int Capacity = 48;
        const float Speed = 650f, TailLength = 6f;
        static LineRenderer[] _lines;
        static Vector3[] _a, _b;
        static float[] _t0;
        static RingSlots _slots;
        static Transform _root;

        public static void Spawn(Vector3 a, Vector3 b, Color c)
        {
            if (!Application.isPlaying) return;
            Ensure();
            int i = _slots.Take(Time.time, Lifetime(a, b));
            var lr = _lines[i];
            _a[i] = a; _b[i] = b; _t0[i] = Time.time;
            lr.startColor = lr.endColor = c;
            lr.gameObject.SetActive(true);
            Place(i, 0f);
        }

        public static float Lifetime(Vector3 a, Vector3 b) => Mathf.Max(0.045f, (Vector3.Distance(a, b) + TailLength) / Speed);

        /// Build the pool now (scene load) instead of on the first shot of the match.
        public static void Prewarm() { if (Application.isPlaying) Ensure(); }

        static void Ensure()
        {
            if (_root) return;
            _root = new GameObject("Fx_Tracers").transform;
            Object.DontDestroyOnLoad(_root.gameObject);
            _root.gameObject.AddComponent<TracerDriver>();
            _lines = new LineRenderer[Capacity];
            _a = new Vector3[Capacity]; _b = new Vector3[Capacity]; _t0 = new float[Capacity];
            _slots = new RingSlots(Capacity);
            var mat = FxAssets.Additive("tracer", 3.5f);
            for (int i = 0; i < Capacity; i++)
            {
                var go = new GameObject("Tracer");
                go.transform.SetParent(_root, false);
                var lr = go.AddComponent<LineRenderer>();
                lr.positionCount = 2;
                lr.useWorldSpace = true;
                lr.sharedMaterial = mat;
                lr.textureMode = LineTextureMode.Stretch;
                lr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                lr.receiveShadows = false;
                lr.widthCurve = new AnimationCurve(new Keyframe(0, 0.004f), new Keyframe(1, 0.03f));
                lr.alignment = LineAlignment.View;
                go.SetActive(false);
                _lines[i] = lr;
            }
        }

        static void Place(int i, float age)
        {
            float len = Vector3.Distance(_a[i], _b[i]);
            float head = Mathf.Min(len, age * Speed + 1.5f);          // starts 1.5 m out so it leaves the barrel at once
            float tail = Mathf.Max(0f, head - TailLength);
            var dir = len > 0.001f ? (_b[i] - _a[i]) / len : Vector3.forward;
            _lines[i].SetPosition(0, _a[i] + dir * tail);
            _lines[i].SetPosition(1, _a[i] + dir * head);
            float fadeOut = head >= len ? Mathf.Clamp01(1f - (tail - (len - TailLength)) / TailLength) : 1f;
            _lines[i].widthMultiplier = Mathf.Lerp(0.3f, 1f, fadeOut);
        }

        internal static void Tick()
        {
            if (_lines == null) return;
            float now = Time.time;
            for (int i = 0; i < Capacity; i++)
            {
                var lr = _lines[i];
                if (!lr.gameObject.activeSelf) continue;
                float age = now - _t0[i];
                if (age >= Lifetime(_a[i], _b[i])) { lr.gameObject.SetActive(false); continue; }
                Place(i, age);
            }
        }

        sealed class TracerDriver : MonoBehaviour { void LateUpdate() => Tick(); }
    }

    // ================================================================ decals

    /// <summary>Bullet holes and blood on the ground: pooled HDRP Decal Projectors, capped (the oldest is
    /// reused), fading out at the end of their life.</summary>
    public static class Decals
    {
        public const int HoleCap = 64, BloodCap = 24;
        const float HoleLife = 25f, BloodLife = 30f;
        static DecalProjector[] _holes, _blood;
        static float[] _holeT, _bloodT;
        static RingSlots _holeSlots, _bloodSlots;
        static Transform _root;

        public static int LiveHoles => _holeSlots?.Live(Time.time) ?? 0;

        /// Every decal texture these pools place (their materials are built by <see cref="Prewarm"/>).
        public static readonly string[] TextureNames = { "hole_metal", "hole_wood", "hole_dirt", "hole_concrete", "blood_splat" };

        public static string HoleTexture(SurfaceKind surface) => surface switch
        {
            SurfaceKind.Metal => "hole_metal", SurfaceKind.Wood => "hole_wood",
            SurfaceKind.Dirt or SurfaceKind.Grass => "hole_dirt", _ => "hole_concrete",
        };

        /// Pools and every decal material (each art variant) at scene load: the first bullet hole of a match used to
        /// build all 88 projectors and HDRP's decal set mid-fight (~1.6 MB of garbage in one frame).
        public static void Prewarm()
        {
            if (!Ensure()) return;
            var art = FxAssets.Art;
            foreach (var name in TextureNames)
            {
                var variants = art ? art.Variants(name) : null;
                if (variants != null && variants.Count > 0) foreach (var t in variants) FxAssets.Decal(t);
                else FxAssets.Decal(name);
            }
        }

        public static void BulletHole(Vector3 point, Vector3 normal, SurfaceKind surface, float size)
        {
            if (!Ensure()) return;
            string tex = HoleTexture(surface);
            int i = _holeSlots.Take(Time.time, HoleLife);
            Place(_holes[i], tex, point, normal, size, 0.25f);
            _holeT[i] = Time.time;
        }

        public static void Blood(Vector3 point, Vector3 normal, float size)
        {
            if (!Ensure()) return;
            int i = _bloodSlots.Take(Time.time, BloodLife);
            Place(_blood[i], "blood_splat", point, normal, size, 0.6f);
            _bloodT[i] = Time.time;
        }

        /// How far the projector box reaches out of the surface. A box centred on the hit (the old pivot) reached
        /// half its depth into the air and painted blood on boots standing in it.
        public const float Lift = 0.04f;

        /// Box from `Lift` above the surface to depth - Lift into it (the projector looks along -normal).
        public static Vector3 Pivot(float depth) => new(0f, 0f, depth * 0.5f - Lift);

        static void Place(DecalProjector d, string tex, Vector3 point, Vector3 normal, float size, float depth)
        {
            var mat = FxAssets.Decal(FxAssets.DecalVariant(tex));
            if (!mat) return;
            d.material = mat;
            d.size = new Vector3(size, size, depth);
            d.pivot = Pivot(depth);
            d.fadeFactor = 1f;
            var up = Mathf.Abs(Vector3.Dot(normal, Vector3.up)) > 0.9f ? Vector3.forward : Vector3.up;
            d.transform.SetPositionAndRotation(point, Quaternion.LookRotation(-normal, Quaternion.AngleAxis(Random.Range(0f, 360f), normal) * up));
            d.gameObject.SetActive(true);
        }

        static bool Ensure()
        {
            if (!Application.isPlaying) return false;
            if (_root) return true;
            _root = new GameObject("Fx_Decals").transform;
            _root.gameObject.AddComponent<DecalDriver>();
            _holes = Make("Hole", HoleCap); _blood = Make("Blood", BloodCap);
            _holeT = new float[HoleCap]; _bloodT = new float[BloodCap];
            _holeSlots = new RingSlots(HoleCap); _bloodSlots = new RingSlots(BloodCap);
            return true;
        }

        static DecalProjector[] Make(string name, int n)
        {
            var a = new DecalProjector[n];
            for (int i = 0; i < n; i++)
            {
                var go = new GameObject(name);
                go.SetActive(false);   // inactive before the projector is added: no HDRP registration per pooled slot
                go.transform.SetParent(_root, false);
                a[i] = go.AddComponent<DecalProjector>();
                a[i].drawDistance = 60f;
                a[i].fadeScale = 0.9f;
            }
            return a;
        }

        static void Fade(DecalProjector[] d, float[] t, float life)
        {
            float now = Time.time;
            for (int i = 0; i < d.Length; i++)
            {
                if (!d[i] || !d[i].gameObject.activeSelf) continue;
                float age = now - t[i];
                if (age > life) { d[i].gameObject.SetActive(false); continue; }
                d[i].fadeFactor = Mathf.Clamp01((life - age) / 3f);
            }
        }

        sealed class DecalDriver : MonoBehaviour
        {
            float _next;
            void Update()
            {
                if (Time.time < _next) return;
                _next = Time.time + 0.25f;
                Fade(_holes, _holeT, HoleLife);
                Fade(_blood, _bloodT, BloodLife);
            }
            void OnDestroy() { _root = null; }
        }
    }

    // ================================================================ casings

    /// <summary>Physics shell casings: pooled rigidbodies thrown out of the ejection port, gone after 3 s.</summary>
    public static class Casings
    {
        public const int Capacity = 40;
        const float Life = 3f;
        static Rigidbody[] _bodies;
        static MeshRenderer[] _renderers;
        static MeshFilter[] _filters;
        static float[] _born;
        static RingSlots _slots;
        static Transform _root;
        static Material _brass, _shell, _steel, _artMat;
        static CapsuleCollider[] _colliders;

        public static void Prewarm() => Ensure();

        public static int Live => _slots?.Live(Time.time) ?? 0;

        /// kind: "pistol", "rifle", "shell" (shotgun), "big" (sniper / LMG).
        public static void Eject(Vector3 port, Vector3 forward, Vector3 right, string kind, Vector3 up = default, float sideScale = 1f, float backScale = 1f)
        {
            if (up.sqrMagnitude < 0.01f) up = Vector3.up;
            if (!Ensure()) return;
            int i = _slots.Take(Time.time, Life);
            var rb = _bodies[i];
            var t = rb.transform;
            var art = FxAssets.Art;
            Mesh mesh = !art ? null : kind switch
            {
                "shell" => art.casingShell, "pistol" => art.casingSmall, "big" => art.casingBig ? art.casingBig : art.casingRifle,
                _ => art.casingRifle,
            };
            _filters[i].sharedMesh = mesh ? mesh : CylinderMesh;
            var col = _colliders[i];
            if (mesh)
            {   // md's casings: real size, long axis +Z
                var b = mesh.bounds;
                col.direction = 2; col.center = b.center;
                col.radius = Mathf.Max(0.002f, Mathf.Min(b.extents.x, b.extents.y)); col.height = b.size.z;
            }
            else { col.direction = 1; col.center = Vector3.zero; col.radius = 0.5f; col.height = 2f; }
            t.localScale = mesh ? Vector3.one : kind switch
            {
                "pistol" => new Vector3(0.009f, 0.0095f, 0.009f),
                "shell" => new Vector3(0.019f, 0.03f, 0.019f),
                "big" => new Vector3(0.012f, 0.026f, 0.012f),
                _ => new Vector3(0.01f, 0.02f, 0.01f),
            };
            _renderers[i].sharedMaterial = mesh && _artMat ? _artMat : kind == "shell" ? _shell : _brass;
            rb.gameObject.SetActive(true);
            t.SetPositionAndRotation(port, Quaternion.LookRotation(forward) * Quaternion.Euler(90f, 0, 0));
            rb.linearVelocity = right * (Random.Range(1.6f, 2.6f) * sideScale) + up * Random.Range(1.2f, 2.0f) - forward * (Random.Range(0.1f, 0.6f) * backScale);
            rb.angularVelocity = Random.insideUnitSphere * 25f;
            _born[i] = Time.time;
        }

        static Mesh _cyl;
        static Mesh CylinderMesh
        {
            get
            {
                if (_cyl) return _cyl;
                var tmp = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                _cyl = tmp.GetComponent<MeshFilter>().sharedMesh;
                Object.Destroy(tmp);
                return _cyl;
            }
        }

        static bool Ensure()
        {
            if (!Application.isPlaying) return false;
            if (_root) return true;
            _root = new GameObject("Fx_Casings").transform;
            _root.gameObject.AddComponent<CasingDriver>();
            _brass = Metal(new Color(0.78f, 0.58f, 0.25f));
            _shell = Metal(new Color(0.6f, 0.08f, 0.06f), 0.2f);
            var art = FxAssets.Art;
            if (art && art.casingBaseColor)
            {   // md's shared casing atlas (brass body, red hull, head stamp)
                _artMat = Metal(Color.white, 0.7f);
                _artMat.SetTexture("_BaseColorMap", art.casingBaseColor);
            }
            _colliders = new CapsuleCollider[Capacity];
            _bodies = new Rigidbody[Capacity]; _renderers = new MeshRenderer[Capacity]; _filters = new MeshFilter[Capacity];
            _born = new float[Capacity];
            _slots = new RingSlots(Capacity);
            for (int i = 0; i < Capacity; i++)
            {
                var go = new GameObject("Casing") { layer = 2 };   // Ignore Raycast: never blocks interaction / camera rays
                go.transform.SetParent(_root, false);
                _filters[i] = go.AddComponent<MeshFilter>();
                _renderers[i] = go.AddComponent<MeshRenderer>();
                _renderers[i].shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                var col = _colliders[i] = go.AddComponent<CapsuleCollider>();
                col.radius = 0.5f; col.height = 2f;
                var rb = go.AddComponent<Rigidbody>();
                rb.mass = 0.01f;
                rb.linearDamping = 0.1f; rb.angularDamping = 0.5f;
                rb.collisionDetectionMode = CollisionDetectionMode.Discrete;
                rb.interpolation = RigidbodyInterpolation.None;
                _bodies[i] = rb;
                go.SetActive(false);
            }
            return true;
        }

        static Material Metal(Color c, float metal = 1f)
        {
            var m = new Material(Shader.Find("HDRP/Lit")) { name = "Casing" };
            m.SetColor("_BaseColor", c);
            m.SetFloat("_Metallic", metal);
            m.SetFloat("_Smoothness", 0.75f);
            return m;
        }

        sealed class CasingDriver : MonoBehaviour
        {
            float _next;
            void Update()
            {
                if (Time.time < _next) return;
                _next = Time.time + 0.2f;
                for (int i = 0; i < Capacity; i++)
                    if (_bodies[i] && _bodies[i].gameObject.activeSelf && Time.time - _born[i] > Life) _bodies[i].gameObject.SetActive(false);
            }
            void OnDestroy() { _root = null; }
        }
    }

    // ================================================================ flash lights

    /// <summary>A few pooled point lights for muzzle flashes and energy impacts: on for 1-3 frames, flickering.</summary>
    public static class FlashLights
    {
        public const int Capacity = 6;
        static Light[] _lights;
        static float[] _until, _peak;
        static RingSlots _slots;
        static Transform _root;

        /// Global switch (A/B checks and a possible graphics option).
        public static bool Enabled = true;

        public static void Flash(Vector3 pos, Color c, float intensity, float range, float duration = 0.05f)
        {
            if (!Application.isPlaying || !Enabled) return;
            Ensure();
            int k = _slots.Take(Time.time, duration);
            var light = _lights[k];
            light.transform.position = pos;
            light.color = c;
            light.range = range;
            _peak[k] = intensity;
            light.intensity = intensity * Random.Range(0.75f, 1.1f);
            _until[k] = Time.time + duration;
            light.gameObject.SetActive(true);
        }

        public static void Prewarm() { if (Application.isPlaying) Ensure(); }

        static void Ensure()
        {
            if (_root) return;
            _root = new GameObject("Fx_FlashLights").transform;
            _root.gameObject.AddComponent<LightDriver>();
            _lights = new Light[Capacity]; _until = new float[Capacity]; _peak = new float[Capacity];
            _slots = new RingSlots(Capacity);
            for (int i = 0; i < Capacity; i++)
            {
                var go = new GameObject("FlashLight");
                go.transform.SetParent(_root, false);
                var l = go.AddComponent<Light>();
                l.type = LightType.Point;
                l.shadows = LightShadows.None;
                if (!go.TryGetComponent<HDAdditionalLightData>(out _)) go.AddComponent<HDAdditionalLightData>();   // HDRP adds it lazily on first sight otherwise
                go.SetActive(false);
                _lights[i] = l;
            }
        }

        sealed class LightDriver : MonoBehaviour
        {
            void LateUpdate()
            {
                for (int i = 0; i < Capacity; i++)
                {
                    var l = _lights[i];
                    if (!l.gameObject.activeSelf) continue;
                    if (Time.time >= _until[i]) { l.gameObject.SetActive(false); continue; }
                    l.intensity = _peak[i] * Random.Range(0.5f, 1.05f);   // flicker
                }
            }
            void OnDestroy() { _root = null; }
        }
    }

    // ================================================================ prewarm

    /// <summary>Builds every pooled effect when a match scene loads, so the first shot, hole and flash of a match
    /// cost nothing extra (measured: the first bot engagement used to allocate ~1.6 MB in one frame).</summary>
    public static class FxPrewarm
    {
        public static bool ShouldPrewarm(string sceneName) =>
            !string.IsNullOrEmpty(sceneName) && !Core.GameInput.IsMenuScene(sceneName);

        /// Development builds only: launch with this to skip the prewarm (A/B performance checks).
        public const string SkipArg = "-bl-noprewarm";
        static readonly bool Skip = Debug.isDebugBuild && !Application.isEditor &&
                                    System.Array.IndexOf(System.Environment.GetCommandLineArgs(), SkipArg) >= 0;

        public static void All()
        {
            if (!Application.isPlaying || Skip) return;
            Tracers.Prewarm();
            Decals.Prewarm();
            Casings.Prewarm();
            FlashLights.Prewarm();
        }
    }
}
