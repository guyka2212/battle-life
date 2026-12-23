# Battle Life log - 2026-12-23 03:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

No game work since the previous log (02:31). The latest game commit is still `78b95f8` from 22:02 on 2026-12-22 (HUD performance, unfinished). This run re-checked the project: all 170 EditMode tests pass, and the main menu and Zombies mode start.

## What changed since the previous log (2026-12-23 02:31)
- Commits: none.
- Uncommitted changes: none in code or assets.

## Tests
EditMode, run by this log: 170 passed, 0 failed (same as the previous log).

Unity console: no errors while Zombies mode was running. The known warning "Deleting invalid font reference." is still there.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg` and `game/clip_030257.mp4` (10 s). Zombies stage 1 with the pistol; the player stands still.
- UI: `ui/main_menu.jpg`. The HUD is visible in the game shots. Settings, pause, results, update popup and debug overlay were not captured.
- Blender: `blender/soldier.jpg` and `blender/zombie_walker.jpg`. These are existing models, not new work. The open Blender view looks empty because the models are not shown in it; the file does contain them. The renders were made from a copy of the file as last saved (2026-12-21 11:56), so later unsaved changes would not appear. The open Blender session was not changed.

Worth a look: in `ui/main_menu.jpg` the soldier's gun is still blurred and hard to make out, as in earlier logs. The cause has not been checked.

Left out of this commit, still on the PC: `log/2026-12-16_2100/` (old screenshots, over the 1 MB per image limit).

## Notes
- The test run removed four tracked files again (`Assets/Resources/PerformanceTestRun*`). This log restored them.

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
