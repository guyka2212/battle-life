# Battle Life log - 2026-12-23 11:05

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

Work on the new soldier and assault rifle models has started again: two Blender scripts are being edited. Nothing in the game itself changed. The main menu and Zombies mode both start.

## What changed since the previous log (2026-12-23 11:00)
- Commit `81710fa`: removed `RuntimePipelineConfig.json`, a remote-control setting that was only meant for local test builds. No game code.
- Uncommitted edits, included in this log's commit as a work-in-progress snapshot. The files changed during this run, so the work may not be finished:
  - `tools/blender_scripts/remake/soldier_parts.py`: reworked cloth folds, chest armour plates, and fewer or changed straps on the arms, legs and boots.
  - `tools/blender_scripts/remake/wpn_assault_rifle_v2.py`: brighter gunmetal colours (marked as a proposal in the code) and less dirt.
  - Both files are valid Python, but the scripts were not run and the new models were not looked at. They are drafts and are not in the game.

## Tests
Not run this time. An earlier log (2026-12-23 04:00) reports 170 EditMode tests passed, 0 failed, with no game code commits since.

Unity console: 0 errors during the captures, 2 "Deleting invalid font reference" warnings.

## Media
- Game: `game/zombies_1.jpg`, `game/zombies_2.jpg`, `game/zombies_3.jpg` and `game/clip_110834.mp4` (10 s). Zombies stage 1 with the pistol; the player stands still. In `zombies_3.jpg` a zombie has reached the player (health 88 / 100).
- UI: `ui/main_menu.jpg`. The HUD is visible in the game shots. Settings, pause, results, update popup and debug overlay were not captured.
- Blender: `blender/energy_rifle.jpg`, an existing model, not the new work above. Rendered in a separate background Blender from the last saved version (2026-12-21) of the file open in Blender, with a camera and lights added for the picture. That file and the open scene were not changed.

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
- `qa` (6): carried over from earlier logs: fixes are not all finished or re-tested.
- `release` (2): no GitHub release yet (checked in this run).

## Blocked / waiting
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked in this run.
