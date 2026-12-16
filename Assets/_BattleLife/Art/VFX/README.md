# Battle Life - VFX art (milestone audio_vfx)

Made by md in Blender 5.2. Every texture is procedurally generated in Blender (numpy) or rendered by Cycles
from procedural volumes / simulated particle geometry; every mesh is built in code. Nothing is downloaded.
Build scripts (re-run headless to regenerate):
`"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python tools/blender_scripts/_headless.py -- tools/blender_scripts/<script>.py [args]`

| Folder | Script |
|---|---|
| MuzzleFlash | `vfx_muzzle_flash.py` |
| Flipbooks | `vfx_flipbooks.py <Sparks\|DustPuff\|SmokeWisp\|BloodSpray\|Explosion>` |
| Decals | `vfx_decals.py` |
| Casings | `vfx_casings.py` |
| Teleport | `vfx_teleport_ring.py` |
| Loot | `vfx_loot_beam.py` |
| (checks + renders) | `vfx_mesh_review.py`, `vfx_contact_sheet.py` |

Conventions: 1 unit = 1 m. FBX are Y-up, -Z forward on export (Blender -Y = Unity +Z), transforms baked
(identity in Unity), Scale Factor 1. Review renders: `log/blender/vfx_sheet.png` (dark + light backgrounds),
per-mesh beauty + turntable in `log/blender/SM_VFX_*.png`.

## Texture import settings (Unity)

| Kind | sRGB | Alpha | Notes |
|---|---|---|---|
| Muzzle flash, flipbooks, beam, teleport emissive | on | Input Texture Alpha, *Alpha Is Transparency* on | Wrap Clamp (flipbooks, muzzle). Teleport and beam: Wrap **Repeat** on U |
| Decal BaseColor | on | yes | Wrap Clamp |
| Decal / casing Normal | n/a | - | Texture Type = **Normal map** (OpenGL, +Y up, Unity default) |
| Decal / casing Mask, LootBeam TintMask | **off** (linear) | yes | data textures |

Additive textures have a **black background**: RGB = colour already multiplied by intensity, A = intensity.
They work with Additive blending (ignore A) or with premultiplied alpha (One, OneMinusSrcAlpha).
Alpha textures have straight (non-premultiplied) RGB plus opacity in A.

---

## 1. Muzzle flashes - `MuzzleFlash/`

40 textures, 512x512 RGBA, **additive**. Class x 4 variations (pick one at random per shot):

| File pattern | Class / weapons | Look |
|---|---|---|
| `T_VFX_MuzzleFlash_Pistol_{Front,Side}_0[1-4].png` | pistol | small 4-5 point star, short cone |
| `T_VFX_MuzzleFlash_Rifle_{Front,Side}_0[1-4].png` | SMG, assault rifle | 5-6 point star + ring, flash-hider side petals |
| `T_VFX_MuzzleFlash_Shotgun_{Front,Side}_0[1-4].png` | shotgun | wide ragged 8-10 point star, burning sparks |
| `T_VFX_MuzzleFlash_Heavy_{Front,Side}_0[1-4].png` | sniper, LMG | large 4-point star + pressure ring, muzzle-brake side jets |
| `T_VFX_MuzzleFlash_Energy_{Front,Side}_0[1-4].png` | energy rifle | cyan/blue plasma, hex shock ring, shock diamonds |

- **Front** = star seen down the barrel, centred on the card.
- **Side** = cone seen from the side; muzzle at the **left edge (U = 0)**, flame towards U = 1.

`SM_VFX_MuzzleFlash.fbx` - 3 quads / 6 tris, pivot = the muzzle point, faces **+Z** (fire direction).
- Material slot 0 `M_VFX_MuzzleFlash_Front`: the 0.20 x 0.20 m quad in the XY plane at z = 0 (front star).
- Material slot 1 `M_VFX_MuzzleFlash_Side`: 2 quads crossed at 90 degrees along +Z, 0.30 m long x 0.30 m wide (side cone, U = 0 at the muzzle).
- Suggested scale (mesh is authored for the rifle): pistol 0.6, SMG 0.8, rifle 1.0, shotgun 1.2, sniper / LMG 1.4, energy 1.0.
  Show for 1-2 frames (~0.03-0.05 s), random roll around Z, optional point light (orange, cyan for energy).

## 2. Flipbooks - `Flipbooks/`

All 2048x2048 RGBA, **8x8 = 64 frames** of 256x256, row-major from the **top-left** (Unity Texture Sheet
Animation / VFX Graph default: Tiles 8 x 8, Animation = Whole Sheet). Each frame has a clean transparent border.

| File | Rendered from | Blend | Loop | Frames / playback | Suggested size | Pivot in frame |
|---|---|---|---|---|---|---|
| `T_VFX_Sparks_Flipbook8x8.png` | 70 simulated ballistic sparks (gravity, cooling white > yellow > orange), emissive streak geometry, Cycles | additive | no | 64 @ 80 fps = 0.8 s | 1.4 m | impact point at bottom-centre (50% x, 18% from bottom); face the surface normal "up" the card |
| `T_VFX_DustPuff_Flipbook8x8.png` | procedural 4D-noise volume (concrete/dirt dust), sun-lit, Cycles | alpha | no | 64 @ 30 fps = 2.1 s | 2.0 m | impact at bottom-centre (50%, 10% from bottom) |
| `T_VFX_SmokeWisp_Flipbook8x8.png` | procedural curling volume column, Cycles; last 16 frames cross-faded into the first 16 | alpha | **yes, seamless** | 64 @ 24 fps = 2.7 s | 2.4 m tall | source at bottom-centre (50%, 4% from bottom) |
| `T_VFX_BloodSpray_Flipbook8x8.png` | 90 simulated droplets (glossy dark red, stretched by velocity) + thin red mist volume, Cycles | alpha | no | 64 @ 80 fps = 0.8 s | 1.6 m | hit point at 50% x, 30% from bottom |
| `T_VFX_Explosion_Flipbook8x8.png` | volume fireball (temperature ramp emission) turning to rising dark smoke + 22 ballistic debris chunks with cooling embers, Cycles | alpha (premultiplied-friendly); fire is baked bright, add HDRP emissive x2-5 on the first ~30 frames if wanted | no | 64 @ 30 fps = 2.1 s | 3.0 m | blast origin at bottom-centre (50%, 10% from bottom) |

## 3. Decals - `Decals/`

HDRP Decal Projector material (`HDRP/Decal`), every decal = three 512x512 maps:

- `T_VFX_Decal_<Name>_BaseColor.png` - sRGB colour, **A = opacity** (Affect BaseColor, Blend uses this alpha)
- `T_VFX_Decal_<Name>_Normal.png` - tangent-space normal, OpenGL (import as Normal map)
- `T_VFX_Decal_<Name>_Mask.png` - linear: **R metallic, G ambient occlusion, B mask opacity, A smoothness**
  (HDRP decal mask layout; set *Mask Opacity Channel* = Mask Map Blue)

| Name | Count | Suggested projector size (W x H, depth) |
|---|---|---|
| `BulletHole_Concrete_01/02` | 2 | 0.12 x 0.12 m, depth 0.05 |
| `BulletHole_Metal_01/02` | 2 | 0.10 x 0.10 m, depth 0.05 (bare steel lip is metallic in Mask R) |
| `BulletHole_Wood_01/02` | 2 | 0.12 x 0.12 m, depth 0.05 (splinters run along +V = wood grain; align V to the grain) |
| `BulletHole_Dirt_01/02` | 2 | 0.18 x 0.18 m, depth 0.10 |
| `Blood_01` .. `Blood_04` | 4 | 0.6-1.2 m square, depth 0.3 (wet: smoothness up to 0.85 in thick areas). 02 and 04 are directional: rotate to the shot direction |
| `Scorch_01/02` | 2 | 1.5-2.5 m square, depth 0.5 (explosions) |

Random roll around the projector axis per spawn; fade out with the projector *Fade Factor*.

## 4. Shell casings - `Casings/`

Pivot at the centre of the casing, long axis along **+Z** (mouth points +Z, base -Z), real dimensions.

| File | Tris | Size (diameter x length) | Notes |
|---|---|---|---|
| `SM_VFX_Casing_9mm.fbx` | 124 | 9.96 x 19.2 mm | pistol, SMG |
| `SM_VFX_Casing_556.fbx` | 140 | 9.56 x 44.7 mm | assault rifle, LMG (bottlenecked) |
| `SM_VFX_Casing_12Gauge.fbx` | 110 | 22.4 x 70.0 mm | shotgun: red ribbed hull + brass head, star crimp |
| `SM_VFX_Casing_Sniper.fbx` | 140 | 15.0 x 69.3 mm | sniper (.338-class magnum) |

Shared material `M_VFX_Casing` (HDRP/Lit, opaque):
- `T_VFX_Casing_BaseColor.png` 512x512 sRGB - atlas: brass body / red hull / head stamp + primer / sooty interior
- `T_VFX_Casing_Mask.png` 512x512 linear - HDRP Lit mask map (R metallic, G AO, B detail mask 0, A smoothness)
Scale 1. Eject with ~1.5-3 m/s sideways + spin; use GPU instancing or a pooled mesh particle system.

## 5. Teleport ring - `Teleport/`

`SM_VFX_TeleportRing.fbx` (replaces the earlier version; same GUID, moved from `Art/Models/VFX/`):
2720 tris, 1.93 m across, lies flat on the ground (Unity XZ plane), pivot at the centre, 12 mm tall.
- Thin bright outer ring (r 0.86-0.89 m), very thin inner ring (r 0.55 m), 8 Forerunner-style arc segments (r 0.93-0.97 m)
- Inner rune band: flat annulus r 0.60-0.78 m.

`T_VFX_TeleportRing_Emissive.png` 2048x512 RGBA in the game cyan **#5fd0ff** (white-hot peaks):
- V 0.0-0.5: glow band (rings and arcs use it)
- V 0.5-1.0: rune strip, U runs 0..2 around the band (wrap Repeat). Scroll U over time to spin the runes.
- Blend: **additive** (or alpha + emissive intensity ~10-20). Scale 0.7-1.0 for a player (radius 0.6-0.9 m).
  Suggested anim: scale 0.6 > 1.0 over 0.15 s, then fade over 0.6 s; rune U scroll 0.2 /s.

## 6. Loot glow beam - `Loot/`

- `T_VFX_LootBeam.png` 256x1024 RGBA, neutral white, **additive**: hot core + soft halo with vertical streaks, fades to 0 at the top, base flare at the bottom.
- `T_VFX_LootBeam_TintMask.png` 256x1024 linear: R = rarity tint amount (halo 1, core ~0.15), G = core mask, B = base flare mask, A = 1.
  Shader: `colour = beam.rgb * lerp(white, rarityColour, mask.r) * intensity` - the core stays white-hot for every rarity.
- `SM_VFX_LootBeam.fbx` - 2 crossed quads (4 tris), 0.6 m wide x 3.0 m tall, pivot at the base centre, V 0 bottom > 1 top.
  Scale 1 (y-scale 0.6-1.3 by rarity if wanted). Gentle pulse of intensity 0.8-1.0 at ~1 Hz.
