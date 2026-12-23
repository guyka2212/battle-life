# Battle Life log - 2026-12-23 13:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

No game changes were committed since the previous log. A multiplayer test appeared to be running on this PC during this run, so Unity was left alone and only screenshots were taken.

## What changed since the previous log (2026-12-23 13:07)
- Commits: none.
- Uncommitted work (appeared while this log was being saved): a fix in `NetBootstrap.cs` that shows "THE HOST LEFT OR THE CONNECTION WAS LOST" instead of raw technical text when the host crashes, plus a new test in `PartyFlowTests.cs`. It is still being worked on, so it was left out of this commit. This log did not run the new test.
- Last change to the game: `d83453f` (12:39 today), already covered in the 13:00 log.

## Seen during this run
- Unity was already in Play Mode at the main menu, and the separate QA build (`Builds/QA`, last built 12:54 today) had been started at 13:30. This log started neither.
- The menu first showed "CONNECTED", then a "DISCONNECTED" message. The Unity log says the network connection was shut down. This log did not cause it. A comment in the uncommitted test describes the same message as seen in a "hard-drop retest" where the host process is killed, so it was most likely a planned test step. No overall test result was found, so `lobby` stays open.
- UI issue: the disconnect message shows raw technical text ("[DISCONNECT EVENT][CLIENT-1]...") and is cut off by the OK button. See `ui/main_menu_disconnected.jpg`. The uncommitted fix above targets this.

## Tests
Not run by this log. The newest saved result on this PC (12:39 today) is 200 EditMode tests passed, 0 failed.

## Media
- UI: `ui/main_menu.jpg` and `ui/main_menu_disconnected.jpg`. Other screens were not captured, because opening them would have interfered with the running session.
- Game: `game/menu_scene.jpg`, the 3D scene behind the main menu. No match gameplay and no clip this time, for the same reason.
- Blender: `blender/soldier.jpg` and `blender/outpost.jpg`. These are existing models, not new work and not the soldier remake that is waiting for approval. They were rendered from the saved file in a separate background Blender with simple lighting added. The file was not changed.

Left out of this commit, still on the PC: `log/2026-12-16_2100/` (old screenshots, left out by earlier logs for being over the 1 MB per image limit).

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
