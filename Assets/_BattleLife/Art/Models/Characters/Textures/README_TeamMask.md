# Team colour masks

Files
- `T_Player_Soldier_TeamMask.png` - third-person soldier (same UVs as every `T_Player_Soldier_<Skin>_*` texture).
- `T_FP_Arms_TeamMask.png` - first-person arms (same UVs as every `T_FP_Arms_*` texture).

Import as a linear texture: sRGB OFF, no compression artefacts on hard edges (BC7 or uncompressed).

Channels
- R = primary armour plates ("ArmorA" slot). Tint the albedo here.
- G = accent lights ("Light" slot; the visor is NOT included). Tint the emission here.
- B = 0, A = 1 (unused).

The soldier MaskMap's B channel is the HDRP detail mask, which is why the team mask is a separate texture.

Suggested shader (HDRP Lit Shader Graph, `_TeamColor` per renderer through a MaterialPropertyBlock):

    lum      = dot(albedo.rgb, float3(0.2126, 0.7152, 0.0722))
    albedo   = lerp(albedo, _TeamColor * max(lum * 2.2, 0.12), mask.r)
    elum     = dot(emission.rgb, float3(0.2126, 0.7152, 0.0722))
    emission = lerp(emission, _TeamColor * elum * 1.6, mask.g)

Reference colours (linear): blue (0.05, 0.28, 1.0), red (1.0, 0.06, 0.04).
Preview: `log/blender/SK_Player_Soldier_team_blue_red.png` (Recruit skin, blue and red, front and back).
Built by `tools/blender_scripts/chr_soldier_teammask.py` and `chr_fp_arms.py`.
