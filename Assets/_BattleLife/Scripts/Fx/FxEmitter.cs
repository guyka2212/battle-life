using UnityEngine;

namespace BattleLife.Fx
{
    /// <summary>One world-space ParticleSystem per effect kind that never emits by itself: callers place
    /// particles with <see cref="Burst"/>. That is the pool: one draw call per kind, capped by maxParticles,
    /// nothing instantiated per shot.</summary>
    public class FxEmitter
    {
        public readonly ParticleSystem System;
        readonly ParticleSystem.EmitParams _p = new();
        readonly bool _mesh;
        public int MaxParticles => System.main.maxParticles;

        public struct Settings
        {
            public string name;
            public Material material;
            public int max;
            public float gravity;
            public float drag;            // 0..1 velocity damping
            public bool stretch;          // stretched billboard along velocity (sparks)
            public float stretchScale;
            public Gradient color;        // over lifetime (multiplied with the start colour)
            public AnimationCurve size;   // over lifetime
            public bool mesh;             // render debris as small cubes
            public float rotationSpeed;
            public int sheet;             // >1: texture sheet of sheet x sheet tiles
            public bool sheetPlay;        // true: play every tile over the particle's life (flipbook);
                                          // false: one random tile per particle (variations atlas)
        }

        public FxEmitter(Transform parent, Settings s)
        {
            var go = new GameObject("Fx_" + s.name);
            go.transform.SetParent(parent, false);
            go.layer = 0;
            System = go.AddComponent<ParticleSystem>();
            _mesh = s.mesh;
            System.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var main = System.main;
            main.playOnAwake = false;
            main.loop = false;
            main.duration = 1f;
            main.simulationSpace = ParticleSystemSimulationSpace.World;
            main.scalingMode = ParticleSystemScalingMode.Hierarchy;
            main.maxParticles = s.max;
            main.gravityModifier = s.gravity;
            main.startSpeed = 0f;
            main.cullingMode = ParticleSystemCullingMode.Automatic;
            var em = System.emission; em.enabled = false;
            var sh = System.shape; sh.enabled = false;
            if (s.drag > 0f)
            {
                var lv = System.limitVelocityOverLifetime;
                lv.enabled = true;
                lv.limit = 0.01f;
                lv.dampen = s.drag;
            }
            if (s.color != null)
            {
                var col = System.colorOverLifetime;
                col.enabled = true;
                col.color = new ParticleSystem.MinMaxGradient(s.color);
            }
            if (s.size != null)
            {
                var sz = System.sizeOverLifetime;
                sz.enabled = true;
                sz.size = new ParticleSystem.MinMaxCurve(1f, s.size);
            }
            if (s.rotationSpeed > 0f)
            {
                var rot = System.rotationOverLifetime;
                rot.enabled = true;
                rot.z = new ParticleSystem.MinMaxCurve(-s.rotationSpeed, s.rotationSpeed);
            }
            if (s.sheet > 1)
            {
                var ts = System.textureSheetAnimation;
                ts.enabled = true;
                ts.mode = ParticleSystemAnimationMode.Grid;
                ts.numTilesX = s.sheet; ts.numTilesY = s.sheet;
                ts.animation = ParticleSystemAnimationType.WholeSheet;
                if (s.sheetPlay)
                {
                    ts.timeMode = ParticleSystemAnimationTimeMode.Lifetime;
                    ts.frameOverTime = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.Linear(0, 0, 1, 1));
                    ts.startFrame = 0f;
                }
                else
                {
                    ts.frameOverTime = 0f;
                    ts.startFrame = new ParticleSystem.MinMaxCurve(0f, s.sheet * s.sheet - 0.01f);
                }
                ts.cycleCount = 1;
            }
            var r = go.GetComponent<ParticleSystemRenderer>();
            r.sharedMaterial = s.material;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            r.sortMode = ParticleSystemSortMode.None;
            if (s.stretch)
            {
                r.renderMode = ParticleSystemRenderMode.Stretch;
                r.velocityScale = s.stretchScale > 0 ? s.stretchScale : 0.02f;
                r.lengthScale = 1f;
            }
            else if (s.mesh)
            {
                r.renderMode = ParticleSystemRenderMode.Mesh;
                r.mesh = Resources.GetBuiltinResource<Mesh>("Cube.fbx");
                r.alignment = ParticleSystemRenderSpace.Local;
            }
            else r.renderMode = ParticleSystemRenderMode.Billboard;
            System.Play();
        }

        public int Alive => System.particleCount;

        /// count particles at pos, flying along dir inside a cone of `spread` degrees.
        public void Burst(Vector3 pos, Vector3 dir, int count, Vector2 speed, Vector2 size, Vector2 life, Color color,
                          float spread = 180f, float jitter = 0f)
        {
            if (count <= 0) return;
            var p = _p;
            dir = dir.sqrMagnitude > 1e-6f ? dir.normalized : Vector3.up;
            for (int i = 0; i < count; i++)
            {
                var d = RandomInCone(dir, spread);
                p.position = jitter > 0 ? pos + Random.insideUnitSphere * jitter : pos;
                p.velocity = d * Random.Range(speed.x, speed.y);
                p.startSize = Random.Range(size.x, size.y);
                p.startLifetime = Random.Range(life.x, life.y);
                p.startColor = color;
                p.rotation = Random.Range(0f, 360f);
                if (_mesh)
                    p.rotation3D = new Vector3(Random.Range(0, 360f), Random.Range(0, 360f), Random.Range(0, 360f));
                System.Emit(p, 1);
            }
        }

        public static Vector3 RandomInCone(Vector3 dir, float degrees)
        {
            if (degrees >= 179f) return Random.onUnitSphere;
            var q = Quaternion.LookRotation(dir);
            float a = Random.Range(0f, 2f * Mathf.PI);
            float t = Mathf.Tan(degrees * Mathf.Deg2Rad * 0.5f) * Mathf.Sqrt(Random.value);
            return (q * new Vector3(Mathf.Cos(a) * t, Mathf.Sin(a) * t, 1f)).normalized;
        }

        public static Gradient Fade(Color a, Color b, float holdAlpha = 0.2f)
        {
            var g = new Gradient();
            g.SetKeys(new[] { new GradientColorKey(a, 0), new GradientColorKey(b, 1) },
                      new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(1, holdAlpha), new GradientAlphaKey(0, 1) });
            return g;
        }
    }
}
