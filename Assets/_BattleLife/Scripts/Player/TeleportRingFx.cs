using BattleLife.Core;
using UnityEngine;

namespace BattleLife.Player
{
    /// <summary>The blue circle left where a player teleported from and where they arrived.
    /// Graybox version: glowing line ring + light that expands and fades. md will supply a mesh/VFX later.</summary>
    public class TeleportRingFx : MonoBehaviour
    {
        public static readonly Color Blue = new(0.15f, 0.55f, 1f);
        const int Segments = 48;
        const float Life = 0.9f;

        LineRenderer _line;
        Light _light;
        float _t;
        float _startRadius;

        public static TeleportRingFx Spawn(Vector3 feetPosition, float radius = 0.7f)
        {
            var go = new GameObject("TeleportRing");
            go.transform.position = feetPosition + Vector3.up * 0.05f;
            var fx = go.AddComponent<TeleportRingFx>();
            fx.Init(radius);
            return fx;
        }

        /// World space the effect fills at its largest (the shop preview frames it by this).
        public Bounds FullBounds
        {
            get
            {
                if (!_ring) return new Bounds(transform.position, new Vector3(_startRadius * 3.6f, 0.02f, _startRadius * 3.6f));
                var b = Fx.FxAssets.Art.teleportRing.bounds;
                float s = _startRadius / 0.85f;
                return new Bounds(transform.position + b.center * s, b.size * s);
            }
        }

        MeshRenderer _ring;
        MaterialPropertyBlock _mpb;
        static readonly int ColorId = Shader.PropertyToID("_Color"), StId = Shader.PropertyToID("_MainTex_ST");

        void Init(float radius)
        {
            _startRadius = radius;
            var art = Fx.FxAssets.Art;
            if (art && art.teleportRing && art.teleportRingTex)
            {   // md's ring mesh (1.93 m across, flat, cyan emissive with scrolling runes)
                gameObject.AddComponent<MeshFilter>().sharedMesh = art.teleportRing;
                _ring = gameObject.AddComponent<MeshRenderer>();
                _ring.sharedMaterial = Fx.FxAssets.ArtAdditive(art.teleportRingTex, 2.5f);
                _ring.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                _mpb = new MaterialPropertyBlock();
                gameObject.layer = 2;
                AddLight();
                transform.localScale = Vector3.one * (radius / 0.85f) * 0.6f;
                return;
            }
            _line = gameObject.AddComponent<LineRenderer>();
            _line.loop = true;
            _line.useWorldSpace = false;
            _line.positionCount = Segments;
            _line.widthMultiplier = 0.08f;
            _line.sharedMaterial = GrayboxMaterials.Glow(Blue, 12f);
            _line.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;

            AddLight();
            SetRadius(radius);
        }

        void AddLight()
        {
            var lightGo = new GameObject("Glow");
            lightGo.transform.SetParent(transform, false);
            lightGo.transform.localPosition = Vector3.up * 0.3f;
            _light = lightGo.AddComponent<Light>();
            _light.type = LightType.Point;
            _light.color = Blue;
            _light.range = 4f;
            _light.intensity = 600f; // HDRP uses physical units (lumen-ish)
        }

        void SetRadius(float r)
        {
            for (int i = 0; i < Segments; i++)
            {
                float a = i / (float)Segments * Mathf.PI * 2f;
                _line.SetPosition(i, new Vector3(Mathf.Cos(a) * r, 0f, Mathf.Sin(a) * r));
            }
        }

        void Update()
        {
            _t += Time.deltaTime;
            float k = Mathf.Clamp01(_t / Life);
            if (_ring)
            {   // md's suggested animation: grow 0.6 -> 1.0 in 0.15 s, then fade; runes scroll along U
                float grow = Mathf.Clamp01(_t / 0.15f);
                transform.localScale = Vector3.one * (_startRadius / 0.85f) * Mathf.Lerp(0.6f, 1f, 1f - (1f - grow) * (1f - grow));
                float fade = _t < 0.15f ? 1f : Mathf.Clamp01(1f - (_t - 0.15f) / (Life - 0.15f));
                _mpb.SetColor(ColorId, new Color(1f, 1f, 1f, fade));
                _mpb.SetVector(StId, new Vector4(1f, 1f, _t * 0.2f, 0f));
                _ring.SetPropertyBlock(_mpb);
                _light.intensity = Mathf.Lerp(600f, 0f, k);
                if (_t >= Life) Destroy(gameObject);
                return;
            }
            SetRadius(Mathf.Lerp(_startRadius, _startRadius * 1.8f, k));
            _line.widthMultiplier = Mathf.Lerp(0.1f, 0.01f, k);
            _light.intensity = Mathf.Lerp(600f, 0f, k);
            if (_t >= Life) Destroy(gameObject);
        }
    }
}
