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

        public static void Spawn(Vector3 feetPosition, float radius = 0.7f)
        {
            var go = new GameObject("TeleportRing");
            go.transform.position = feetPosition + Vector3.up * 0.05f;
            go.AddComponent<TeleportRingFx>().Init(radius);
        }

        void Init(float radius)
        {
            _startRadius = radius;
            _line = gameObject.AddComponent<LineRenderer>();
            _line.loop = true;
            _line.useWorldSpace = false;
            _line.positionCount = Segments;
            _line.widthMultiplier = 0.08f;
            _line.sharedMaterial = GrayboxMaterials.Glow(Blue, 12f);
            _line.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;

            var lightGo = new GameObject("Glow");
            lightGo.transform.SetParent(transform, false);
            lightGo.transform.localPosition = Vector3.up * 0.3f;
            _light = lightGo.AddComponent<Light>();
            _light.type = LightType.Point;
            _light.color = Blue;
            _light.range = 4f;
            _light.intensity = 600f; // HDRP uses physical units (lumen-ish)
            SetRadius(radius);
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
            SetRadius(Mathf.Lerp(_startRadius, _startRadius * 1.8f, k));
            _line.widthMultiplier = Mathf.Lerp(0.1f, 0.01f, k);
            _light.intensity = Mathf.Lerp(600f, 0f, k);
            if (_t >= Life) Destroy(gameObject);
        }
    }
}
