// Bakes md's team colour into a skin texture (README_TeamMask.md): R of the mask tints the albedo
// (armour plates), G tints the emission (accent lights). Used by BattleLife.Characters.TeamTint with Graphics.Blit.
Shader "Hidden/BattleLife/TeamTint"
{
    Properties
    {
        _MainTex ("Source", 2D) = "white" {}
        _MaskTex ("Team mask", 2D) = "black" {}
        _TeamColor ("Team colour (linear)", Color) = (1, 1, 1, 1)
        _Mode ("0 albedo, 1 emission", Float) = 0
    }
    SubShader
    {
        ZTest Always Cull Off ZWrite Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex, _MaskTex;
            float4 _TeamColor;
            float _Mode;

            float4 frag (v2f_img i) : SV_Target
            {
                float4 c = tex2D(_MainTex, i.uv);
                float4 m = tex2D(_MaskTex, i.uv);
                float lum = dot(c.rgb, float3(0.2126, 0.7152, 0.0722));
                float3 albedo = lerp(c.rgb, _TeamColor.rgb * max(lum * 2.2, 0.12), m.r);
                float3 emission = lerp(c.rgb, _TeamColor.rgb * lum * 1.6, m.g);
                return float4(_Mode < 0.5 ? albedo : emission, c.a);
            }
            ENDCG
        }
    }
}
