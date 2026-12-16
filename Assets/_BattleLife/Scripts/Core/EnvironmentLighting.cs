using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

namespace BattleLife.Core
{
    /// <summary>Arena look: a dusk sun just above the horizon through a physically based sky, haze with volumetric
    /// light, ACES and a little bloom (Halo Infinite's crisp sky, Once Human's dusty haze). Cheap by
    /// design: one shadowed light (the sun), street lights unshadowed and faded out with distance.</summary>
    public static class EnvironmentLighting
    {
        // Tunables (lux, degrees, metres).
        public static float SunLux = 30000f, SunElevation = 3f, SunAzimuth = 236f;
        public static float FogMeanFreePath = 420f, ShadowDistance = 140f;
        public static float ExposureCompensation = 0.9f;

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
            sun.colorTemperature = 5600f;
            sun.color = new Color(1f, 0.93f, 0.82f);
            sun.shadows = LightShadows.Soft;
            sun.transform.rotation = Quaternion.Euler(SunElevation, SunAzimuth, 0f);
            RenderSettings.sun = sun;

            var vol = new GameObject("EnvironmentVolume").AddComponent<Volume>();
            vol.transform.SetParent(parent, false);
            vol.isGlobal = true;
            vol.priority = 5;
            var p = vol.profile = ScriptableObject.CreateInstance<VolumeProfile>();

            var env = p.Add<VisualEnvironment>();
            env.skyType.Override((int)SkyType.PhysicallyBased);
            env.skyAmbientMode.Override(SkyAmbientMode.Dynamic);
            var sky = p.Add<PhysicallyBasedSky>();
            sky.aerosolDensity.Override(0.015f);       // dusty horizon
            sky.aerosolTint.Override(new Color(0.95f, 0.88f, 0.78f));
            var clouds = p.Add<CloudLayer>();
            clouds.opacity.Override(0.65f);

            var exposure = p.Add<Exposure>();
            exposure.mode.Override(ExposureMode.AutomaticHistogram);
            exposure.limitMin.Override(8.5f);
            exposure.limitMax.Override(14f);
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
            fog.anisotropy.Override(0.65f);          // forward-scattered sun glow
            fog.depthExtent.Override(bigMap ? 90f : 64f);

            var shadows = p.Add<HDShadowSettings>();
            shadows.maxShadowDistance.Override(bigMap ? ShadowDistance * 1.3f : ShadowDistance);

            // Less sky fill so the street lights' pools read at dusk.
            p.Add<IndirectLightingController>().indirectDiffuseLightingMultiplier.Override(0.65f);

            var ao = p.Add<ScreenSpaceAmbientOcclusion>();
            ao.intensity.Override(1.2f);
            ao.radius.Override(1.5f);

            var tone = p.Add<Tonemapping>();
            tone.mode.Override(TonemappingMode.ACES);
            var bloom = p.Add<Bloom>();
            bloom.intensity.Override(0.22f);
            bloom.scatter.Override(0.7f);
            bloom.threshold.Override(0.9f);
            var color = p.Add<ColorAdjustments>();
            color.contrast.Override(14f);
            color.saturation.Override(-6f);
            var wb = p.Add<WhiteBalance>();
            wb.temperature.Override(2f);
            var vignette = p.Add<Vignette>();
            vignette.intensity.Override(0.18f);
        }
    }
}
