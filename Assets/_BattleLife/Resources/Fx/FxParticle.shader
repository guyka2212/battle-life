// Battle Life particle / card shader for HDRP: unlit, vertex-coloured, flipbook-friendly, with two blend
// setups (additive glow, alpha-blended smoke/blood) picked by the material's _SrcBlend/_DstBlend.
// _ExposureWeight 0 = brightness independent of the camera exposure (muzzle flashes, sparks read the same in
// a dark room and at noon: values > 1 bloom); 1 = physical (scene-referred) values. _AmbientWeight 1 makes
// alpha particles (smoke, dust, blood) follow the scene's light level (_BL_FxAmbient, set by the game).
Shader "BattleLife/FxParticle"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _Intensity ("Intensity", Float) = 1
        _ExposureWeight ("Exposure weight", Range(0,1)) = 0
        _AmbientWeight ("Ambient weight", Range(0,1)) = 0
        _AlphaFade ("Fade rgb by alpha (One/One art)", Range(0,1)) = 0
        _NearFade ("Fade out closer than (m, 0 = off)", Float) = 0
        [Enum(UnityEngine.Rendering.BlendMode)] _SrcBlend ("Src blend", Float) = 1
        [Enum(UnityEngine.Rendering.BlendMode)] _DstBlend ("Dst blend", Float) = 1
    }
    SubShader
    {
        Tags { "RenderPipeline"="HDRenderPipeline" "RenderType"="Transparent" "Queue"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            Name "ForwardOnly"
            Tags { "LightMode"="ForwardOnly" }
            Blend [_SrcBlend] [_DstBlend]
            ZWrite Off
            ZTest LEqual
            Cull Off

            HLSLPROGRAM
            #pragma target 4.5
            #pragma only_renderers d3d11 playstation xboxone xboxseries vulkan metal switch
            #pragma vertex vert
            #pragma fragment frag

            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Common.hlsl"
            #include "Packages/com.unity.render-pipelines.high-definition/Runtime/ShaderLibrary/ShaderVariables.hlsl"

            TEXTURE2D(_MainTex);
            SAMPLER(sampler_MainTex);
            float4 _MainTex_ST;
            float4 _Color;
            float _Intensity;
            float _ExposureWeight;
            float _AmbientWeight;
            float _AlphaFade;
            float _NearFade;
            float4 _BL_FxAmbient;   // set globally by the game (rgb = scene ambient for alpha particles)

            struct Attributes
            {
                float3 positionOS : POSITION;
                float4 color : COLOR;
                float2 uv : TEXCOORD0;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 color : COLOR;
                float2 uv : TEXCOORD0;
            };

            Varyings vert(Attributes v)
            {
                Varyings o;
                float3 ws = TransformObjectToWorld(v.positionOS);
                o.positionCS = TransformWorldToHClip(ws);
                o.color = v.color;
                // cards and smoke right in front of the lens would fill the screen: fade them out
                float dist = length(GetCameraRelativePositionWS(ws));
                o.color.a *= _NearFade > 0 ? saturate((dist - 0.3 * _NearFade) / (0.7 * _NearFade)) : 1.0;
                o.uv = v.uv * _MainTex_ST.xy + _MainTex_ST.zw;
                return o;
            }

            float4 frag(Varyings i) : SV_Target
            {
                float4 tex = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv);
                float4 c = tex * i.color * _Color;
                float exposure = lerp(1.0, GetCurrentExposureMultiplier(), _ExposureWeight);
                float3 ambient = lerp(float3(1, 1, 1), _BL_FxAmbient.rgb, _AmbientWeight);
                c.rgb *= _Intensity * exposure * ambient * lerp(1.0, i.color.a * _Color.a, _AlphaFade);
                return c;
            }
            ENDHLSL
        }
    }
    Fallback Off
}
