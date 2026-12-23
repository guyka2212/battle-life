# Battle Life log - 2026-12-23 13:07

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

No game changes since the previous log, which was pushed only minutes before this run. This run adds new captures only.

## What changed since the previous log (2026-12-23 13:00)
- Commits: none.
- Uncommitted work: none, apart from the old screenshot folder noted under Media.
- Last change to the game: `d83453f` (12:39 today), the fix for the hitch on the first hits, already covered in the 13:00 log.

## Tests
Not run by this log. The newest saved result on this PC (12:39 today) is 200 EditMode tests passed, 0 failed.

## Media
- Game: `game/shot_1.jpg`, `game/shot_2.jpg` and a 10 s clip with an audio track, `game/clip_130833.mp4`. Zombies mode, Stage 1. Nobody was playing, so the player stands still.
- UI, opened with simulated key presses during a match: `ui/pause.jpg` (with STOP - CASH OUT), `ui/map.jpg`, `ui/debug_overlay.jpg` (F3). `ui/results.jpg` is the "You died" screen, reached when the zombies killed the idle player.
- UI not captured: inventory (the attempt did not get a picture of it), and settings, upgrade menu, update popup, main menu and shop (not attempted).
- Blender: `blender/zombies.jpg` (Walker, Runner, Tank) and `blender/weapons.jpg` (7 guns). These are existing models, not new work. They were rendered from the saved file in a separate background Blender, with models lined up and simple lighting added for the picture, because everything is hidden in the open scene. The file was not changed.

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
| Scripts/Network | 9 | 869 |
| Scripts/Player | 6 | 594 |
| Scripts/UI | 16 | 3,528 |
| Scripts/Weapons | 7 | 1,028 |
| Scripts/Zombies | 2 | 482 |
| Tests | 20 | 2,365 |
| **Total** | **126** | **20,088** |

## Milestones still open
- `lobby` (8): carried over from earlier logs: the fixes for the host leaving and pausing need a re-test, and two separate PCs are untested.
- `qa` (6): carried over from earlier logs: fixes are not all finished or re-tested.
- `release` (2): no GitHub release yet (checked in this run).

## Blocked / waiting
- New soldier and assault rifle: carried over from earlier logs: drafts are waiting for approval before export into the game.
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked in this run.
