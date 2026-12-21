using UnityEngine;

namespace BattleLife.Fx
{
    /// <summary>md's muzzle flash (SM_VFX_MuzzleFlash: a front star quad + two crossed side-cone quads, pivot at
    /// the muzzle, facing +Z) drawn from a small pool. Each class has a 2x2 atlas of four variations per card;
    /// one variation is picked per shot through _MainTex_ST, so the pool needs no per-shot materials.</summary>
    public static class MuzzleCards
    {
        public const int Capacity = 8;
        static Transform _root;
        static MeshRenderer[] _renderers;
        static float[] _born, _life;
        static Color[] _color;
        static RingSlots _slots;
        static MaterialPropertyBlock _mpb;
        static readonly int StId = Shader.PropertyToID("_MainTex_ST"), ColorId = Shader.PropertyToID("_Color");

        /// True when md's flash mesh and atlases are wired (else the particle placeholder is used).
        public static bool Available
        {
            get
            {
                var art = FxAssets.Art;
                return art && art.muzzleFlash && art.FlashAtlas("front", "rifle") && art.FlashAtlas("side", "rifle");
            }
        }

        public static int Live => _slots?.Live(Time.time) ?? 0;

        public static void Show(Vector3 pos, Vector3 fwd, string weaponClass, float scale, Color tint)
        {
            if (!Ensure()) return;
            var art = FxAssets.Art;
            string group = FxArt.FlashGroup(weaponClass);
            var front = art.FlashAtlas("front", group); var side = art.FlashAtlas("side", group);
            if (!front || !side) return;
            float life = Random.Range(0.035f, 0.05f);
            int i = _slots.Take(Time.time, life);
            var r = _renderers[i];
            r.sharedMaterials = new[] { FxAssets.ArtAdditive(front, 1.6f), FxAssets.ArtAdditive(side, 1.4f) };
            int v = Random.Range(0, 4);
            _mpb.SetVector(StId, new Vector4(0.5f, 0.5f, (v % 2) * 0.5f, (v / 2) * 0.5f));
            _mpb.SetColor(ColorId, tint);
            r.SetPropertyBlock(_mpb);
            var t = r.transform;
            t.SetPositionAndRotation(pos, Quaternion.LookRotation(fwd) * Quaternion.Euler(0, 0, Random.Range(0f, 360f)));
            t.localScale = Vector3.one * scale * Random.Range(0.9f, 1.1f);
            _born[i] = Time.time; _life[i] = life; _color[i] = tint;
            r.gameObject.SetActive(true);
        }

        static bool Ensure()
        {
            if (!Application.isPlaying || !Available) return false;
            if (_root) return true;
            _root = new GameObject("Fx_MuzzleCards").transform;
            Object.DontDestroyOnLoad(_root.gameObject);
            _root.gameObject.AddComponent<Driver>();
            _renderers = new MeshRenderer[Capacity];
            _born = new float[Capacity]; _life = new float[Capacity]; _color = new Color[Capacity];
            _slots = new RingSlots(Capacity);
            _mpb = new MaterialPropertyBlock();
            for (int i = 0; i < Capacity; i++)
            {
                var go = new GameObject("MuzzleFlash") { layer = 2 };
                go.transform.SetParent(_root, false);
                go.AddComponent<MeshFilter>().sharedMesh = FxAssets.Art.muzzleFlash;
                var r = _renderers[i] = go.AddComponent<MeshRenderer>();
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                r.receiveShadows = false;
                go.SetActive(false);
            }
            return true;
        }

        sealed class Driver : MonoBehaviour
        {
            void LateUpdate()
            {
                float now = Time.time;
                for (int i = 0; i < Capacity; i++)
                {
                    var r = _renderers[i];
                    if (!r || !r.gameObject.activeSelf) continue;
                    float k = (now - _born[i]) / _life[i];
                    if (k >= 1f) { r.gameObject.SetActive(false); continue; }
                    var c = _color[i]; c.a = 1f - k * k;
                    r.GetPropertyBlock(_mpb);
                    _mpb.SetColor(ColorId, c);
                    r.SetPropertyBlock(_mpb);
                }
            }
            void OnDestroy() { _root = null; }
        }
    }
}
