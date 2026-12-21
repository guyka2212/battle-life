using BattleLife.BattleRoyale;
using UnityEngine;

namespace BattleLife.Fx
{
    /// <summary>Unopened loot crate: a soft pulsing blue glow above it and the odd rising sparkle, so crates
    /// read from a distance. Removes itself when the crate is opened.</summary>
    public class LootGlow : MonoBehaviour
    {
        LootCrate _crate;
        Transform _halo;
        Material _mat;
        float _nextSpark, _phase;

        void Start()
        {
            _crate = GetComponent<LootCrate>();
            var q = new GameObject("LootHalo");
            q.AddComponent<MeshFilter>().sharedMesh = FxAssets.Quad;
            q.layer = 2;
            _halo = q.transform;
            _halo.SetParent(transform, false);
            _mat = FxAssets.Additive("dot", 1.6f);
            var r = q.AddComponent<MeshRenderer>();
            r.sharedMaterial = _mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            _phase = Random.value * 6f;
            var art = FxAssets.Art;
            if (art && art.lootBeam && art.lootBeamTex)
            {   // md's loot beam: two crossed quads, 3 m tall, pivot at the base
                var b = new GameObject("LootBeam") { layer = 2 };
                _beam = b.transform;
                _beam.SetParent(transform, false);
                b.AddComponent<MeshFilter>().sharedMesh = art.lootBeam;
                _beamR = b.AddComponent<MeshRenderer>();
                _beamR.sharedMaterial = FxAssets.ArtAdditive(art.lootBeamTex, 1.2f);
                _beamR.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                _mpb = new MaterialPropertyBlock();
            }
        }

        Transform _beam;
        MeshRenderer _beamR;
        MaterialPropertyBlock _mpb;
        static readonly int ColorId = Shader.PropertyToID("_Color");
        static readonly Color BeamTint = new(1f, 0.78f, 0.35f);   // crate gold

        void LateUpdate()
        {
            if (!_crate || _crate.Opened)
            {
                if (_halo) Destroy(_halo.gameObject);
                if (_beam) Destroy(_beam.gameObject);
                Destroy(this); return;
            }
            var cam = Camera.main;
            float pulse = 0.85f + 0.15f * Mathf.Sin(Time.time * 3f + _phase);
            _halo.position = transform.position + Vector3.up * 0.55f;
            if (cam) _halo.rotation = Quaternion.LookRotation(_halo.position - cam.transform.position);
            float s = 1.6f * pulse;
            var ls = transform.lossyScale;
            if (_beam)
            {   // world-sized, upright, slowly turning, gentle ~1 Hz pulse
                _beam.position = transform.position;
                _beam.rotation = Quaternion.Euler(0f, Time.time * 20f + _phase * 30f, 0f);
                _beam.localScale = new Vector3(1f / Mathf.Max(0.01f, ls.x), 1f / Mathf.Max(0.01f, ls.y), 1f / Mathf.Max(0.01f, ls.z));
                var c = BeamTint; c.a = 0.8f + 0.2f * Mathf.Sin(Time.time * 6.28f + _phase);
                _mpb.SetColor(ColorId, c);
                _beamR.SetPropertyBlock(_mpb);
            }
            _halo.localScale = new Vector3(s / Mathf.Max(0.01f, ls.x), s / Mathf.Max(0.01f, ls.y), 1f);
            if (Time.time >= _nextSpark)
            {
                _nextSpark = Time.time + Random.Range(0.25f, 0.6f);
                CombatFx.Instance?.LootSparkle(transform.position + Vector3.up * 0.4f);
            }
        }
    }

    /// <summary>Battle for Life zone wall: a tall open cylinder on the zone edge with scrolling blue bands,
    /// visible from inside and outside, following the zone's centre and radius every frame.</summary>
    public class ZoneWallFx : MonoBehaviour
    {
        const int Segments = 96;
        const float Height = 70f;
        BattleMode _mode;
        Transform _wall;
        Material _mat;

        void Start()
        {
            _mode = GetComponent<BattleMode>();
            var go = new GameObject("ZoneWall") { layer = 2 };
            _wall = go.transform;
            go.AddComponent<MeshFilter>().sharedMesh = Cylinder();
            var r = go.AddComponent<MeshRenderer>();
            _mat = new Material(FxAssets.Additive("zone", 1.2f));
            _mat.SetColor("_Color", new Color(0.25f, 0.55f, 1f, 0.55f));
            _mat.SetTextureScale("_MainTex", new Vector2(18f, 1f));
            r.sharedMaterial = _mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
        }

        void OnDestroy() { if (_wall) Destroy(_wall.gameObject); if (_mat) Destroy(_mat); }

        void LateUpdate()
        {
            if (!_mode || !_wall) return;
            float rad = Mathf.Max(1f, _mode.ZoneRadius);
            _wall.position = new Vector3(_mode.ZoneCenter.x, -2f, _mode.ZoneCenter.y);
            _wall.localScale = new Vector3(rad, Height, rad);
            _mat.SetTextureOffset("_MainTex", new Vector2(Time.time * 0.03f, 0f));
            float shimmer = 0.45f + 0.1f * Mathf.Sin(Time.time * 2.3f) + 0.05f * Mathf.Sin(Time.time * 7.1f);
            _mat.SetColor("_Color", new Color(0.25f, 0.55f, 1f, shimmer));
        }

        /// Unit open cylinder (radius 1, height 1), UV u around, v up.
        static Mesh Cylinder()
        {
            var v = new Vector3[(Segments + 1) * 2];
            var uv = new Vector2[v.Length];
            var tri = new int[Segments * 6];
            for (int i = 0; i <= Segments; i++)
            {
                float a = i / (float)Segments * Mathf.PI * 2f;
                var p = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a));
                v[i * 2] = p; v[i * 2 + 1] = p + Vector3.up;
                uv[i * 2] = new Vector2(i / (float)Segments, 0); uv[i * 2 + 1] = new Vector2(i / (float)Segments, 1);
                if (i < Segments)
                {
                    int k = i * 6, b = i * 2;
                    tri[k] = b; tri[k + 1] = b + 1; tri[k + 2] = b + 2;
                    tri[k + 3] = b + 1; tri[k + 4] = b + 3; tri[k + 5] = b + 2;
                }
            }
            var col = new Color[v.Length];
            for (int i = 0; i < col.Length; i++) col[i] = Color.white;
            var m = new Mesh { name = "ZoneWall", vertices = v, uv = uv, colors = col, triangles = tri };
            m.RecalculateBounds();
            m.bounds = new Bounds(new Vector3(0, 0.5f, 0), new Vector3(2, 1, 2));
            return m;
        }
    }
}
