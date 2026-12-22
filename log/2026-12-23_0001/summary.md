# Battle Life log - 2026-12-23 00:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

Nothing has been committed in the last 25 minutes: the latest commit is from 22:02. Since the previous log (21:32) the HUD was made lighter, leftover navigation settings were removed, and drafts of the new soldier and rifle models were saved. All 170 EditMode tests pass.

## What changed since the previous log (2026-12-22 21:32)
- `78b95f8` **HUD performance (unfinished)**: HUD text is rebuilt only when its value changes. The commit reports less memory garbage per frame in the Editor (14.8 to 11.2 KB with 9 zombies). It also says a real build and the "taking hits" case are not measured yet. This log did not re-measure.
- `a22a5c7` **Soldier and assault rifle remake (draft)**: work-in-progress Blender files, scripts and comparison images in `log/blender/remake/`. Not approved, and nothing from it is in the game. The commit says the later clipping fixes in the scripts have not been built or checked.
- `0810850` **Navigation cleanup**: removed the three leftover "New Agent" types that the previous log flagged.

Uncommitted changes: none in code or assets.

## Tests
EditMode, run by this log: 170 passed, 0 failed (167 in the previous log).

Unity console: no new errors in this run. The warning "Deleting invalid font reference." appeared twice; it was also in the console many times earlier in the evening.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg` and `game/clip_000235.mp4` (10 s). Zombies stage 1 with the pistol; the player stands still while zombies approach.
- UI: `ui/main_menu.jpg`. The HUD is visible in the game shots. Settings, pause, results, update popup and debug overlay were not captured.
- Blender: connected, but every object in the open scene is hidden, so the viewport is empty and no image was kept.

Worth a look: in `ui/main_menu.jpg` the soldier's gun looks blurred and partly see-through. It is one frame of a moving character, so this may only be motion smearing.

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

Up 103 lines and 2 files since the 21:32 log.

## Milestones still open
- `lobby` (8): carried over from the previous log: the fixes for the host leaving and pausing need a re-test, and two separate PCs are untested.
- `qa` (6): fixes are not all finished or re-tested.
- `release` (2): no GitHub release yet (checked in this run).

## Blocked / waiting
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked in this run.
