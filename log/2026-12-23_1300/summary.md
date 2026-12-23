# Battle Life log - 2026-12-23 13:00

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

One speed fix landed: the game no longer hitches on the first hits you take in a fight.

## What changed since the previous log (2026-12-23 12:32)
- `d83453f` gp: the HUD now loads all its digits and symbols before play starts (`GameHud.cs`, +19 lines). Before, the first two hits on the player each made one heavy frame (about 533 KB of garbage). The commit reports no frame over 105 KB from zombie hits after the fix; this log did not re-measure it.
- Uncommitted work: none, apart from the old screenshot folder noted under Media.

## Tests
Not run by this log. The newest saved result on this PC (12:39 today, seconds before that commit) is 200 EditMode tests passed, 0 failed.

## Media
- Game: `game/shot_1.jpg`, `game/shot_2.jpg` and a 10 s clip with an audio track, `game/clip_130234.mp4`. Zombies mode, Stage 1. Nobody was playing, so the player stands still.
- UI: `ui/settings.jpg` (Settings, opened by a command during a match). The HUD's stage box and crosshair draw on top of the panel there; the screen was not opened through the pause menu as a player would, so this may not happen in normal play.
- UI not captured: the pause menu (the command to open it timed out), and the results, update popup, debug overlay and main menu screens (not attempted).
- Blender: connected, but no image was saved because the open viewport was empty. The scene was not changed.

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
