# Battle Life log - 2026-12-23 12:05

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

A short log: the previous one was only a few minutes earlier. The one change is speed work on the main menu, shop and locker, which is still in progress in another session.

## What changed since the previous log (2026-12-23 12:01)
- Commits: none.
- In progress, saved in this log's commit (another session's work, may not be finished): `MainMenu.cs` and `StoreScreen.cs`.
  - The shop and locker build their item groups, counts and price labels once and reuse them, instead of rebuilding them every frame.
  - The menu reuses its text styles and skips a layout step it does not need.
  - No change to how the screens look is intended. The speed gain was not measured by this log.

## Tests
Not run by this log. The newest saved result on this PC (12:06 today, after the last edit to both files) is 200 EditMode tests passed, 0 failed.

## Media
- UI: `ui/main_menu.jpg` and `ui/shop_sniper.jpg` (shop in preview mode, nothing is saved), taken with the edits above in place.
- Game: no gameplay shots or clip. Another session was using Play Mode for the menu and shop, so it was left alone.
- Blender: `blender/assault_rifle_v2_draft.jpg`, the new assault rifle draft (not in the game yet). Rendered from a copy of the draft file in a separate background Blender, with a camera and lights added. The scene open in Blender was not changed; its viewport was empty.

Left out of this commit, still on the PC: `log/2026-12-16_2100/` (old screenshots, over the 1 MB per image limit).

## Code stats (C# files / lines, including uncommitted work)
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
| Scripts/UI | 16 | 3,509 |
| Scripts/Weapons | 7 | 1,028 |
| Scripts/Zombies | 2 | 482 |
| Tests | 20 | 2,365 |
| **Total** | **126** | **20,069** |

Since the previous log: same number of files, +38 lines.

## Milestones still open
- `lobby` (8): carried over from earlier logs: the fixes for the host leaving and pausing need a re-test, and two separate PCs are untested.
- `qa` (6): carried over from earlier logs: fixes are not all finished or re-tested.
- `release` (2): no GitHub release yet (checked in this run).

## Blocked / waiting
- New soldier and assault rifle: drafts are waiting for approval before export into the game.
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked in this run.
