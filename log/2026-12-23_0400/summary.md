# Battle Life log - 2026-12-23 04:00

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

No game work since the previous log (03:31). The latest game commit is still `78b95f8` from 22:02 on 2026-12-22 (HUD performance, unfinished). This run re-checked the project: all 170 EditMode tests pass, and the main menu and Zombies mode start.

## What changed since the previous log (2026-12-23 03:31)
- Commits: none.
- Uncommitted changes: none in code or assets.

## Tests
EditMode, run by this log: 170 passed, 0 failed (same as the previous log).

Unity console: no errors and one warning (text not read in this run) while Zombies mode was running.

## Media
- Game: `game/zombies_1.jpg`, `game/zombies_2.jpg` and `game/clip_040214.mp4` (10 s). Zombies stage 1 with the pistol; the player stands still.
- UI: `ui/main_menu.jpg`. The HUD is visible in the game shots. Settings, pause, results, update popup and debug overlay were not captured.
- Blender: `blender/soldier_v2_wip.jpg` and `blender/rifle_v2_wip.jpg`. These are the unfinished soldier and assault rifle remakes from commit `a22a5c7` (2026-12-22 21:59): not approved, not in the game, and shown in plain grey without textures. They were rendered from the saved files, which were not changed. The scene open in Blender had nothing visible in it, so there is no viewport render.

In `ui/main_menu.jpg` the soldier's gun is sharp this time; earlier logs reported it as blurred. No code changed in between, so this is not a confirmed fix.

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
