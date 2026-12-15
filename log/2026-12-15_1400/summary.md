# Battle Life log — 2026-12-15 14:00

**Progress: 43.5%** (unchanged; 47 of 108 weight points done, from `log/progress.json`)

## What changed since the last log (13:31)
- Commits since `log: 2026-12-15 13:31` (`git log 4531d8f..HEAD`): **none**.
- Uncommitted work found in the working tree (committed with this log):
  - md rebuilt all three zombies as **v3**: `SK_Zombie_Walker.fbx`, `SK_Zombie_Runner.fbx`, `SK_Zombie_Tank.fbx` were re-exported, with new BaseColor/Emission/MaskMap textures and **new Normal maps** (`T_Zombie_*_Normal.png`).
  - The Blender generator `tools/blender_scripts/_bl_zombie.py` was heavily reworked (+872 / −406 lines across the four zombie scripts).
  - New review renders in `log/blender/`: `SK_Zombie_{Walker,Runner,Tank}_v3` plus `_face`, `_handsfeet`, `_posed` and `_turntable` views (15 images).

## In plain words
The game code did not change in the last ~29 minutes. The 3D artist (md) worked on the zombies. All three (Walker, Runner, Tank) now have a v3 model with more detail: armour plates, chains, glowing wounds, boots and proper normal maps. These are still Blender exports only. They are not placed in the playable scene yet, which still uses capsule zombies. The Zombies gray-box level still plays with the HUD. In the shots the player is being swarmed, with vitals at 4/100.

## Media
- `game/zombies_1.png`, `zombies_2.png`, `zombies_3.png`: Zombies_Graybox in Play Mode, 1600x900, with the HUD.
- `game/clip_140158.mp4`: 10 s Play Mode clip (~1.3 MB).
- `blender/viewport.png`: 3D viewport of the open Blender session (46 objects, unsaved scene: the outpost building with SK_Zombie_Walker_Rig selected). It was taken through `tools/blender_bridge.py` (port 9876) because the Blender MCP connector timed out for this session.
- UI: there are no UI Toolkit screens under `Assets/_BattleLife/UI`. The UI is IMGUI graybox, and the HUD is visible in the game shots.
- All logger images are under 1 MB, so they were kept as PNG. md's own `_handsfeet` renders are ~1.4 MB each and were left as md made them.

## Code stats (unchanged)
| Folder | C# files | Lines |
|---|---|---|
| Scripts/Backend | 1 | 61 |
| Scripts/BattleRoyale | 5 | 763 |
| Scripts/Core | 11 | 615 |
| Scripts/Debug | 1 | 69 |
| Scripts/Editor | 1 | 165 |
| Scripts/Network | 8 | 507 |
| Scripts/Player | 5 | 420 |
| Scripts/UI | 3 | 1087 |
| Scripts/Weapons | 3 | 236 |
| Scripts/Zombies | 2 | 335 |
| **Scripts total** | **40** | **4258** |
| backend/ | 3 | 295 |

(There are also 2 C# files under `Assets/_BattleLife` outside `Scripts/`.)

## Milestones
No milestone was flipped. The v3 zombie models exist, but they have not been reviewed by mt or integrated into a scene, so there is no evidence that they work in game yet.

## Blocked / issues
- The v3 zombies and the rest of md's art (outpost, environment kit, weapons) are not imported into the playable scenes (this needs gp integration and an mt review).
- Lobby/Relay online play needs the project linked to Unity Cloud. LAN co-op works.
- The backend (Turso + Cloud Code) is not deployed or verified end to end, and the shop and Fight Pass depend on it.
- The Blender MCP connector timed out, so the local bridge was used instead.
- Logger: Zombies_Graybox was already open and clean with Play Mode stopped. `scene open` returned HTTP 400, but this did no harm because the scene was already active. The logger started Play Mode for the capture and stopped it afterwards.
- md was still writing files while this log ran (renders timestamped 14:00–14:03), so the next log may show more zombie changes.
