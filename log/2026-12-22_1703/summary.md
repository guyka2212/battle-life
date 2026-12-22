# Battle Life log - 2026-12-22 17:03

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

**No new code or art since the previous log** (17:01). The Unity Editor and Blender were both open this time, so this log has fresh captures.

## What changed since the previous log (2026-12-22 17:01)
- Commits: none.
- Uncommitted source changes: none.
- One new untracked file, not made by this run: `log/audio_vfx/audio_vfx_showcase_small.mp4` (6 MB, written 17:04).
- Milestones: none flipped.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg` and a 10 s clip, `game/clip_170405.mp4`. Zombies_Graybox in Play Mode, Stage 1, 9 hostiles. Nobody is playing: the player stands still while the zombies close in on the minimap. No errors or warnings were in the Unity console after the clip.
- UI: only the in-game HUD, visible in the game shots. The other UI Toolkit screens (Pause, Settings, Results, Update popup, F3 overlay) were not captured.
- Blender: `blender/SK_Player_Soldier_Rig.jpg` and `blender/SM_Bld_SciFi_Outpost_2F.jpg`. Every object is hidden in the open Blender scene, so the viewport was blank. These were rendered from the saved .blend (last saved 2026-12-21) in a separate background Blender, with a camera and light added for the shot. The file was not changed.

Left out of this commit, still on the PC: `log/audio_vfx/audio_vfx_showcase.mp4` (34 MB), `log/audio_vfx/audio_vfx_showcase_small.mp4` (6 MB, may belong to other work in progress), `log/audio_vfx/showcase_tiles.png` (3 MB) and `log/2026-12-16_2100/` (three screenshots, 3.8 MB in total).

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 781 |
| Scripts/Backend | 2 | 239 |
| Scripts/BattleRoyale | 5 | 796 |
| Scripts/Characters | 5 | 1,003 |
| Scripts/Core | 15 | 1,466 |
| Scripts/Debug | 3 | 971 |
| Scripts/Editor | 8 | 1,497 |
| Scripts/Fx | 11 | 2,115 |
| Scripts/Lobby | 2 | 755 |
| Scripts/Network | 8 | 664 |
| Scripts/Player | 6 | 567 |
| Scripts/UI | 12 | 2,328 |
| Scripts/Weapons | 6 | 905 |
| Scripts/Zombies | 2 | 352 |
| Tests | 11 | 1,527 |
| **Total** | **108** | **16,907** |

## Milestones still open
- `lobby` (8), `qa` (6), `release` (2).

## Blocked / waiting
- Lobby: online play over Relay still needs a test.
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked live in this run.
- The Blender MCP add-on is outdated (2.7 installed, 2.11 available). It still works.
