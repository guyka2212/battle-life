using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

namespace BattleLife.Core
{
    /// <summary>Arena look: late-afternoon golden hour (Halo Infinite: readable, warm, vivid) through a physically
    /// based sky, light haze, ACES and a little bloom. Shadows keep detail: strong sky fill and an exposure that
    /// is clamped so auto exposure never crushes them. Cheap by design: one shadowed light (the sun), street
    /// lights unshadowed, dimmed for daytime and faded out with distance. The trailer sets its own per-shot suns.</summary>
    public static class EnvironmentLighting
    {
        // Tunables (lux, degrees, metres).
        public static float SunLux = 60000f, SunElevation = 22f, SunAzimuth = 30f, SunTemperature = 4700f;
        public static float FogMeanFreePath = 520f, ShadowDistance = 140f;
        public static float BloomScatter = 0.3f;
        /// Auto exposure (EV100) clamped to a daylight band: it can't open up into murk or crush the shadows.
        public static float ExposureCompensation = 0.3f, ExposureMin = 11.6f, ExposureMax = 13.6f;
        /// Sky fill on shadowed surfaces (1 = physically based sky).
        public static float SkyFill = 1.6f;
        /// Street lights stay on but are dimmed in daylight.
        public static float LampScale = 0.45f;

        public static void Apply(Transform parent, bool bigMap)
        {
            // The scene's sun, re-aimed; created if the scene has none.
            Light sun = null;
            foreach (var l in Object.FindObjectsByType<Light>())
                if (l.type == LightType.Directional) { sun = l; break; }
            if (!sun)
            {
                sun = new GameObject("Sun").AddComponent<Light>();
                sun.type = LightType.Directional;
            }
            if (!sun.GetComponent<HDAdditionalLightData>()) sun.gameObject.AddComponent<HDAdditionalLightData>();
            sun.lightUnit = LightUnit.Lux;
            sun.intensity = SunLux;
            sun.useColorTemperature = true;
            sun.colorTemperature = SunTemperature;
            sun.color = new Color(1f, 0.9f, 0.76f);
            sun.shadows = LightShadows.Soft;
            sun.transform.rotation = Quaternion.Euler(SunElevation, SunAzimuth, 0f);
            RenderSettings.sun = sun;
            DimLamps(LampScale);

            var vol = new GameObject("EnvironmentVolume").AddComponent<Volume>();
            vol.transform.SetParent(parent, false);
            vol.isGlobal = true;
            vol.priority = 5;
            var p = vol.profile = ScriptableObject.CreateInstance<VolumeProfile>();

            var env = p.Add<VisualEnvironment>();
            env.skyType.Override((int)SkyType.PhysicallyBased);
            env.skyAmbientMode.Override(SkyAmbientMode.Dynamic);
            var sky = p.Add<PhysicallyBasedSky>();
            sky.aerosolDensity.Override(0.01f);        // light dust on the horizon
            sky.aerosolTint.Override(new Color(0.95f, 0.88f, 0.78f));
            var clouds = p.Add<CloudLayer>();
            clouds.opacity.Override(0.65f);

            var exposure = p.Add<Exposure>();
            exposure.mode.Override(ExposureMode.AutomaticHistogram);
            exposure.limitMin.Override(ExposureMin);
            exposure.limitMax.Override(ExposureMax);
            exposure.compensation.Override(ExposureCompensation);
            exposure.adaptationSpeedDarkToLight.Override(2f);
            exposure.adaptationSpeedLightToDark.Override(1.5f);

            var fog = p.Add<Fog>();
            fog.enabled.Override(true);
            fog.meanFreePath.Override(bigMap ? FogMeanFreePath * 1.4f : FogMeanFreePath);
            fog.baseHeight.Override(0f);
            fog.maximumHeight.Override(bigMap ? 40f : 25f);
            fog.albedo.Override(new Color(0.78f, 0.82f, 0.9f));   // cool haze against the warm sun
            fog.enableVolumetricFog.Override(true);
            fog.anisotropy.Override(0.4f);           // some sun glow without washing out the frame
            fog.depthExtent.Override(bigMap ? 90f : 64f);

            var shadows = p.Add<HDShadowSettings>();
            shadows.maxShadowDistance.Override(bigMap ? ShadowDistance * 1.3f : ShadowDistance);

            // Strong sky fill: shadowed walls and characters keep their detail.
            p.Add<IndirectLightingController>().indirectDiffuseLightingMultiplier.Override(SkyFill);

            var ao = p.Add<ScreenSpaceAmbientOcclusion>();
            ao.intensity.Override(0.9f);
            ao.radius.Override(1.5f);

            var tone = p.Add<Tonemapping>();
            tone.mode.Override(TonemappingMode.ACES);
            var bloom = p.Add<Bloom>();
            bloom.intensity.Override(0.22f);
            // Tight scatter: the low golden-hour sun disk is thousands of times over the threshold, and at 0.7
            // its bloom spread over the whole frame whenever the view swung toward it (the yellow washout).
            bloom.scatter.Override(BloomScatter);
            bloom.threshold.Override(0.9f);
            var color = p.Add<ColorAdjustments>();
            color.contrast.Override(8f);
            color.saturation.Override(10f);           // vivid, not desaturated
            var wb = p.Add<WhiteBalance>();
            wb.temperature.Override(2f);
            var vignette = p.Add<Vignette>();
            vignette.intensity.Override(0.12f);
        }

        /// Scales every street lamp (the builder's "LampLight" spots) once: the scene asset stays at full dusk power.
        static void DimLamps(float scale)
        {
            foreach (var l in Object.FindObjectsByType<Light>())
                if (l.type == LightType.Spot && l.name == "LampLight" && Dimmed.Add(l))
                    l.intensity *= scale;
        }

        static readonly System.Collections.Generic.HashSet<Light> Dimmed = new();
    }
}
