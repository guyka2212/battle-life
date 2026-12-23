# Battle Life log - 2026-12-23 08:05

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

No game work since the previous log (08:00, only a few minutes earlier). The latest game commit is still `78b95f8` from 22:02 on 2026-12-22 (HUD performance, unfinished). The main menu and Zombies mode both start.

## What changed since the previous log (2026-12-23 08:00)
- Commits: none.
- Uncommitted changes: none in code or assets.

## Tests
Not run this time. An earlier log (04:00) reports 170 EditMode tests passed, 0 failed, with no code commits since.

Unity console, read after the Zombies capture: no errors. Warnings include "Deleting invalid font reference."

## Media
- Game: `game/zombies_1.jpg`, `game/zombies_2.jpg` and `game/clip_080657.mp4` (10 s). Zombies stage 1 with the pistol; the player stands still while zombies appear on the minimap.
- UI: `ui/main_menu.jpg` (the first attempt failed with HTTP 400, the retry worked). The HUD is visible in the game shots. Settings, pause, results, update popup and debug overlay were not captured.
- Blender: `blender/zombie_walker.jpg` (Walker zombie, dark lighting), an existing model in the scene file open in Blender, not new work. Rendered from the saved file in a separate background Blender, with a camera and lights added for the picture; the open scene was not changed.

Left out of this commit, still on the PC: `log/2026-12-16_2100/` (old screenshots, over the 1 MB per image limit).

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,003 |
| Scripts/Core | 15 | 1,521 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,497 |
| Scripts/Fx | 13 | 2,442 |
| Scripts/Lobby | 2 | 768 |
| Scripts/Network | 8 | 830 |
| Scripts/Player | 6 | 580 |
| Scripts/UI | 13 | 2,427 |
| Scripts/Weapons | 7 | 1,028 |
| Scripts/Zombies | 2 | 482 |
| Tests | 19 | 2,149 |
| **Total** | **121** | **18,718** |

Unchanged since the previous log (recounted in this run).

## Milestones still open
- `lobby` (8): carried over from earlier logs: the fixes for the host leaving and pausing need a re-test, and two separate PCs are untested.
- `qa` (6): fixes are not all finished or re-tested.
- `release` (2): no GitHub release yet (checked in this run).

## Blocked / waiting
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked in this run.
