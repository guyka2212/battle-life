# Battle Life log - 2026-12-23 11:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

The shop now has an item preview page: click an item to see its 3D model on a turntable with its stats, and buying asks for confirmation first. Party error messages are now in plain words. Work on the new soldier model continues. All of this was uncommitted work in progress and is saved with this log's commit.

## What changed since the previous log (2026-12-23 11:05)
No commits since the previous log. Uncommitted edits, included as a work-in-progress snapshot:

- Shop, Fight Pass and Locker (`StoreScreen.cs`, new `StoreScreen.Preview.cs`, `ItemPreview.cs`, `ItemPreviewStage.cs`):
  - Preview page for weapons, weapon skins, characters and teleport effects, with drag to rotate, scroll to zoom and arrow keys to browse. Guns show damage, fire rate and magazine size.
  - "Confirm purchase" box showing the balance now and after.
  - Esc goes back one step at a time. The Locker has a "Zombies starting gun" bar with a way back to the automatic choice.
- Parties (new `PartyErrors.cs`, `NetBootstrap.cs`, `MainMenu.cs`): clear messages for a wrong code, no such party, a full party or no connection. Badly formed codes are refused before asking the server. Long messages wrap.
- Small UI fixes: armory heading when there are no upgrades, screenshot message shortened and moved to the bottom centre, F3 debug overlay row height.
- Tests: new `ShopPreviewTests.cs`.
- Blender scripts: adjusted knee pads and hidden-cloth trimming on the new soldier, more comparison pictures, and three new helper scripts (`clip_check.py`, `icons_staged.py`, `parity.py`). These were not run in this log and the new soldier is not in the game.

## Tests
Not run by this log, because the Editor was in Play Mode. The newest saved result on this PC (11:15 today) is 200 EditMode tests passed, 0 failed, including the new shop tests. `StoreScreen.cs`, `ItemPreview.cs` and `ItemPreviewStage.cs` were edited after that run (11:20 to 11:28), so their latest versions are untested.

Unity: no compile failure, 0 errors in the console.

## Media
- UI: `ui/shop_confirm_purchase.jpg`, the new preview page with the confirm box open (preview mode, nothing is saved). Only this screen was captured.
- Game: no gameplay shots or clip. The Editor was already in Play Mode on the shop screen, so it was left alone.
- Blender: `blender/soldier.jpg`, the existing soldier, not the new one. Rendered in a separate background Blender from the last saved version (2026-12-21) of the file open in Blender, with a camera and lights added. That file and the open scene were not changed.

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
| Scripts/UI | 16 | 3,467 |
| Scripts/Weapons | 7 | 1,028 |
| Scripts/Zombies | 2 | 482 |
| Tests | 20 | 2,365 |
| **Total** | **126** | **20,027** |

Since the previous log: +5 files, +1,309 lines.

## Milestones still open
- `lobby` (8): carried over from earlier logs: the fixes for the host leaving and pausing need a re-test, and two separate PCs are untested.
- `qa` (6): carried over from earlier logs: fixes are not all finished or re-tested.
- `release` (2): no GitHub release yet (checked in this run).

## Blocked / waiting
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked in this run.
