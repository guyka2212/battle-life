# Battle Life log — 2026-12-15 14:04

**Progress: 43.5%** (unchanged; 47 of 108 weight points done, from `log/progress.json`)

## What changed since the last log (14:00)
- Commits since `log: 2026-12-15 14:00` (`git log 9e8c3dd..HEAD`): **none**.
- Uncommitted work in the working tree (committed with this log):
  - md made a small tuning pass on the v3 zombies: `tools/blender_scripts/_bl_zombie.py` (+8 / −3), `chr_zombie_runner.py` and `chr_zombie_tank.py`:
    - New `finger_r` setting for finger thickness. The Tank now has thicker fingers (×1.45).
    - The mouth is a little bigger, and a dark mouth cavity was added behind the teeth, so an open mouth now reads as a hole.
    - The Runner's jaw drop was reduced from 0.045 to 0.026.
  - `SK_Zombie_Runner.fbx` and `SK_Zombie_Tank.fbx` were re-exported, with all four textures each (BaseColor/Emission/MaskMap/Normal).
  - The Runner and Tank review renders in `log/blender/` were refreshed (`_v3`, `_face`, `_handsfeet`, `_posed`, `_turntable`).

## In plain words
The game code did not change in these 4 minutes. The 3D artist (md) is fine-tuning the zombie faces and hands. The Tank got chunkier fingers, and the mouths now look like real open mouths instead of flat patches. These models are still only Blender exports. The playable Zombies level still uses gray-box geometry. In this run the shots show the start of Stage 1 (9 hostiles, full health, $500, M9 sidearm 12/12).

## Media
- `game/zombies_1.png`, `zombies_2.png`, `zombies_3.png`: Zombies_Graybox in Play Mode, 1600x900, with the HUD (~0.27 MB each).
- `game/clip_140538.mp4`: 10 s Play Mode clip (~1.3 MB).
- `blender/viewport.png`: 3D viewport of the open Blender session (46 objects, unsaved scene; it shows the sci-fi outpost building with stairs, with `SK_Zombie_Runner_Rig` active). It was taken through `tools/blender_bridge.py` (port 9876) because the Blender MCP connector timed out for this session.
- UI: there are no UI Toolkit screens under `Assets/_BattleLife/UI`. The UI is IMGUI graybox, and the HUD is visible in the game shots.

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
No milestone was flipped. The zombie art is still being iterated. It has not had an mt review and is not integrated into a scene.

## Blocked / issues
- md's art (v3 zombies, outpost, environment kit, weapons) is not in the playable scenes yet. This needs an mt review and gp integration.
- Lobby/Relay online play needs the project linked to Unity Cloud. LAN co-op works.
- The backend (Turso + Cloud Code) is not deployed or verified end to end, and the shop and Fight Pass depend on it.
- The Blender MCP connector timed out, so the local bridge was used instead.
- `tools/__pycache__/` is untracked Python cache. It was left out of the commit and should go in `.gitignore`.
- md was still writing files during this run (the Runner FBX and renders are timestamped 14:06–14:07), so the next log may show more changes.
- Logger: the Editor was ready, the scene was clean and Play Mode was stopped. The logger started Play Mode for the capture and stopped it afterwards.
